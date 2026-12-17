package br.com.amethystguardian.client;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.minecraft.resources.Identifier;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

/**
 * Modelos 3D das armaduras (1.8.8), gerados por tools/armaduras/armaduras.py: para cada conjunto e peça, a lista de
 * faces já giradas no espaço de cada parte do modelo do jogador, com UV na textura textures/entity/armor/&lt;conjunto&gt;.png.
 */
public final class ArmorModels {
    private ArmorModels() {}

    public static final String[] SETS = {"amethyst", "prismatic", "abyssal", "regalia"};
    private static final String[] SLOTS = {"head", "chest", "legs", "feet"};

    /** Uma face: parte do corpo (0 cabeça, 1 tronco, 2 braço dir., 3 braço esq., 4 perna dir., 5 perna esq.), brilho, 4 vértices, UV e normal. */
    public static final class Face {
        public int part;
        public boolean glow;
        public final float[] v = new float[12];
        public float u0, v0, u1, v1, nx, ny, nz;
    }

    public static final class Set {
        public final Identifier texture;
        public final List<List<Face>> slots = new ArrayList<>();
        Set(Identifier texture) { this.texture = texture; }
    }

    private static final Set[] CACHE = new Set[SETS.length];

    public static synchronized Set get(int set) {
        if (CACHE[set] == null) CACHE[set] = load(SETS[set]);
        return CACHE[set];
    }

    private static Set load(String name) {
        try (InputStream in = ArmorModels.class.getResourceAsStream("/assets/amethystguardian/armor/" + name + ".json")) {
            JsonObject root = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            String tex = root.get("texture").getAsString();
            Set out = new Set(Identifier.parse(tex));
            JsonObject slots = root.getAsJsonObject("slots");
            for (String s : SLOTS) {
                List<Face> faces = new ArrayList<>();
                JsonArray arr = slots.getAsJsonArray(s);
                if (arr != null) for (JsonElement e : arr) {
                    JsonObject o = e.getAsJsonObject();
                    Face f = new Face();
                    f.part = o.get("p").getAsInt();
                    f.glow = o.get("g").getAsBoolean();
                    JsonArray v = o.getAsJsonArray("v");
                    for (int i = 0; i < 12; i++) f.v[i] = v.get(i).getAsFloat();
                    JsonArray uv = o.getAsJsonArray("uv");
                    f.u0 = uv.get(0).getAsFloat(); f.v0 = uv.get(1).getAsFloat(); f.u1 = uv.get(2).getAsFloat(); f.v1 = uv.get(3).getAsFloat();
                    JsonArray n = o.getAsJsonArray("n");
                    f.nx = n.get(0).getAsFloat(); f.ny = n.get(1).getAsFloat(); f.nz = n.get(2).getAsFloat();
                    faces.add(f);
                }
                out.slots.add(faces);
            }
            return out;
        } catch (Exception ex) {
            throw new IllegalStateException("Armadura " + name + ": modelo não encontrado", ex);
        }
    }
}
