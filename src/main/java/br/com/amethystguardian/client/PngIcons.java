package br.com.amethystguardian.client;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.resources.Identifier;

import java.io.ByteArrayOutputStream;
import java.io.DataInputStream;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Map;
import java.util.zip.Inflater;

/**
 * Lê texturas PNG dos resource packs (do mod e do Minecraft) e desenha como pixel art com fill().
 * Decodificador PNG próprio (8 bits RGBA/RGB/cinza e paleta 1–8 bits), sem depender de AWT nem de APIs de textura.
 */
public final class PngIcons {
    private PngIcons() {}

    private record Img(int w, int h, int[] argb) {}
    private static final Map<String, Img> CACHE = new HashMap<>();
    private static final Img MISSING = new Img(0, 0, new int[0]);

    private static Img load(String id) {
        return CACHE.computeIfAbsent(id, k -> {
            try {
                var res = Minecraft.getInstance().getResourceManager().getResource(Identifier.parse(k));
                if (res.isEmpty()) return MISSING;
                try (InputStream in = res.get().open()) { return decode(in.readAllBytes()); }
            } catch (Throwable t) {
                return MISSING;
            }
        });
    }

    /** Desenha a textura (primeiro quadro, se for animada) ocupando size x size pixels. */
    public static void draw(GuiGraphicsExtractor g, String id, int x, int y, int size) {
        if (id == null) return;
        Img img = load(id);
        if (img.w() == 0) { g.fill(x + 2, y + 2, x + size - 2, y + size - 2, 0x40FF00FF); return; }
        int src = Math.min(img.w(), img.h());
        for (int ty = 0; ty < size; ty++) {
            int sy = ty * src / size;
            int tx = 0;
            while (tx < size) {
                int c = img.argb()[sy * img.w() + tx * src / size];
                int end = tx + 1;
                while (end < size && img.argb()[sy * img.w() + end * src / size] == c) end++;
                if ((c >>> 24) > 16) g.fill(x + tx, y + ty, x + end, y + ty + 1, c);
                tx = end;
            }
        }
    }

    // ------------------------------------------------------------------ PNG
    private static Img decode(byte[] data) throws Exception {
        DataInputStream in = new DataInputStream(new java.io.ByteArrayInputStream(data));
        in.skipBytes(8);
        int w = 0, h = 0, depth = 0, type = 0;
        int[] palette = null; int[] alpha = null;
        ByteArrayOutputStream idat = new ByteArrayOutputStream();
        while (in.available() > 0) {
            int len = in.readInt();
            byte[] t = new byte[4]; in.readFully(t);
            String tag = new String(t, java.nio.charset.StandardCharsets.US_ASCII);
            byte[] body = new byte[len]; in.readFully(body);
            in.readInt();
            switch (tag) {
                case "IHDR" -> {
                    w = ((body[0] & 255) << 24) | ((body[1] & 255) << 16) | ((body[2] & 255) << 8) | (body[3] & 255);
                    h = ((body[4] & 255) << 24) | ((body[5] & 255) << 16) | ((body[6] & 255) << 8) | (body[7] & 255);
                    depth = body[8] & 255; type = body[9] & 255;
                    if (body[12] != 0) throw new IllegalStateException("PNG entrelaçado");
                }
                case "PLTE" -> {
                    palette = new int[len / 3];
                    for (int i = 0; i < palette.length; i++)
                        palette[i] = ((body[i * 3] & 255) << 16) | ((body[i * 3 + 1] & 255) << 8) | (body[i * 3 + 2] & 255);
                }
                case "tRNS" -> { alpha = new int[len]; for (int i = 0; i < len; i++) alpha[i] = body[i] & 255; }
                case "IDAT" -> idat.write(body);
                case "IEND" -> { }
                default -> { }
            }
        }
        int channels = switch (type) { case 0 -> 1; case 2 -> 3; case 3 -> 1; case 4 -> 2; case 6 -> 4; default -> throw new IllegalStateException(); };
        int bitsPerPixel = channels * depth;
        int stride = (w * bitsPerPixel + 7) / 8, bpp = Math.max(1, bitsPerPixel / 8);
        Inflater inf = new Inflater();
        inf.setInput(idat.toByteArray());
        byte[] raw = new byte[(stride + 1) * h];
        int off = 0;
        while (off < raw.length && !inf.finished()) { int n = inf.inflate(raw, off, raw.length - off); if (n == 0 && inf.needsInput()) break; off += n; }
        inf.end();
        byte[] prev = new byte[stride], cur = new byte[stride];
        int[] out = new int[w * h];
        for (int y = 0; y < h; y++) {
            int f = raw[y * (stride + 1)] & 255;
            System.arraycopy(raw, y * (stride + 1) + 1, cur, 0, stride);
            for (int i = 0; i < stride; i++) {
                int a = i >= bpp ? cur[i - bpp] & 255 : 0, b = prev[i] & 255, c = i >= bpp ? prev[i - bpp] & 255 : 0;
                int v = cur[i] & 255;
                v += switch (f) {
                    case 1 -> a; case 2 -> b; case 3 -> (a + b) >> 1;
                    case 4 -> { int p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c);
                                yield pa <= pb && pa <= pc ? a : pb <= pc ? b : c; }
                    default -> 0;
                };
                cur[i] = (byte) v;
            }
            for (int x = 0; x < w; x++) {
                int argb;
                if (depth == 8) {
                    int i = x * channels;
                    argb = switch (type) {
                        case 6 -> ((cur[i + 3] & 255) << 24) | ((cur[i] & 255) << 16) | ((cur[i + 1] & 255) << 8) | (cur[i + 2] & 255);
                        case 2 -> 0xFF000000 | ((cur[i] & 255) << 16) | ((cur[i + 1] & 255) << 8) | (cur[i + 2] & 255);
                        case 4 -> ((cur[i + 1] & 255) << 24) | ((cur[i] & 255) * 0x010101);
                        case 0 -> 0xFF000000 | ((cur[i] & 255) * 0x010101);
                        default -> paletteColor(palette, alpha, cur[i] & 255);
                    };
                } else if (type == 3) {
                    int bit = x * depth, val = ((cur[bit >> 3] & 255) >> (8 - depth - (bit & 7))) & ((1 << depth) - 1);
                    argb = paletteColor(palette, alpha, val);
                } else argb = 0;
                out[y * w + x] = argb;
            }
            byte[] t = prev; prev = cur; cur = t;
        }
        return new Img(w, h, out);
    }

    private static int paletteColor(int[] palette, int[] alpha, int i) {
        if (palette == null || i >= palette.length) return 0;
        int a = alpha != null && i < alpha.length ? alpha[i] : 255;
        return (a << 24) | palette[i];
    }
}
