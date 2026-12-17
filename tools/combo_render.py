# Pré-visualização do Colosso + Foice: desenha o item preso ao osso scythe_socket, como a ScytheInHandLayer no jogo.
import importlib.util, sys, os, numpy as np
from PIL import Image, ImageFilter
H_ = os.path.dirname(os.path.abspath(__file__))
def load(name, path, extra=None):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    if extra: sys.modules.update(extra)
    sys.modules[name] = m; spec.loader.exec_module(m); return m
# Colosso
sys.path.insert(0, os.path.join(H_, 'colosso'))
import model as bm, anim as ba, render as br
for k in ('model', 'anim', 'render'): sys.modules.pop(k)
sys.path.pop(0)
# Foice
sys.path.insert(0, os.path.join(H_, 'foice'))
import model as fm, anim as fa, render as fr
sys.path.pop(0)
SCALE = 1.0      # mesmo valor de ScytheInHandLayer.SCALE
YAW = -90.0      # ScytheInHandLayer.YAW = 90 (no jogo o eixo X é espelhado, por isso o sinal inverte)

def bone_mats(mod, anims, anim, t):
    mats = {}
    for b in mod.BONES:
        ch = anims[anim]['bones'].get(b['name'], {}) if anim else {}
        rot = np.array(b['rot'], float); pos = np.zeros(3); sc = np.ones(3)
        if 'rotation' in ch: rot = rot + br.sample(ch['rotation'], t)
        if 'position' in ch: pos = br.sample(ch['position'], t)
        if 'scale' in ch: sc = br.sample(ch['scale'], t)
        p = np.array(b['pivot'], float)
        m = br.M(p + pos) @ br.M(A=br.R(*rot)) @ br.M(A=np.diag(sc)) @ br.M(-p)
        if b['parent']: m = mats[b['parent']] @ m
        mats[b['name']] = m
    return mats

def render(boss_anim, t, scythe_anim=None, ts=None, yaw=30, pitch=10, size=(480, 540), scale=5.4, center=(0, 22, -2), bg=(120, 165, 215)):
    W, H = size; ss = 2; W *= ss; H *= ss; scale *= ss
    img = np.zeros((H, W, 3)) + bg; zb = np.full((H, W), -1e9); em = np.zeros((H, W, 3))
    V = br.R(pitch, 0, 0) @ br.R(0, 180 + yaw, 0)
    L = np.array([0.35, 0.8, 0.5]); L /= np.linalg.norm(L)
    sock = bone_mats(bm, ba.ANIMS, boss_anim, t)['scythe_socket']
    piv = np.array(bm.B['scythe_socket']['pivot'], float)
    toW = sock @ br.M(piv) @ br.M(A=br.R(0, YAW, 0) * SCALE)
    jobs = [(q, br.TEX, br.GLOW) for q in br.quads(boss_anim, t)]
    for pts, fn, uv in fr.quads(scythe_anim, ts if ts is not None else t):
        P = np.c_[pts, np.ones(len(pts))] @ toW.T
        jobs.append(((P[:, :3], fn, uv), fr.TEX, fr.GLOW))
    for (pts, fn, (u, v, uw, vh)), TEX, GLOW in jobs:
        P = (pts - np.array(center)) @ V.T
        sx = W / 2 + P[:, 0] * scale; sy = H / 2 - P[:, 1] * scale; sz = P[:, 2]
        n = np.cross(P[1] - P[0], P[3] - P[0]); ln = np.linalg.norm(n)
        if ln < 1e-9: continue
        shade = 0.62 + 0.42 * abs(np.dot(n / ln, L))
        uvs = np.array([(u, v), (u + uw, v), (u + uw, v + vh), (u, v + vh)], float)
        for tri in ((0, 1, 2), (0, 2, 3)):
            xs, ys, zs = sx[list(tri)], sy[list(tri)], sz[list(tri)]; q = uvs[list(tri)]
            x0, x1 = max(0, int(xs.min())), min(W - 1, int(xs.max()) + 1); y0, y1 = max(0, int(ys.min())), min(H - 1, int(ys.max()) + 1)
            if x1 < x0 or y1 < y0: continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
            den = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
            if abs(den) < 1e-6: continue
            a = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / den
            b = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / den
            c = 1 - a - b; ins = (a >= -1e-4) & (b >= -1e-4) & (c >= -1e-4)
            if not ins.any(): continue
            z = a * zs[0] + b * zs[1] + c * zs[2]
            tu = np.clip((a * q[0, 0] + b * q[1, 0] + c * q[2, 0]).astype(int), u, u + uw - 1)
            tv = np.clip((a * q[0, 1] + b * q[1, 1] + c * q[2, 1]).astype(int), v, v + vh - 1)
            col = TEX[tv, tu]; reg = zb[y0:y1 + 1, x0:x1 + 1]
            m = ins & (col[..., 3] > 10) & (z > reg)
            reg[m] = z[m]
            gl = GLOW[tv, tu]; ga = gl[..., 3:] / 255
            img[y0:y1 + 1, x0:x1 + 1][m] = (col[..., :3] * shade * (1 - ga) + col[..., :3] * ga)[m]
            em[y0:y1 + 1, x0:x1 + 1][m] = (gl[..., :3] * ga)[m]
    bloom = np.array(Image.fromarray(em.astype(np.uint8)).filter(ImageFilter.GaussianBlur(9 * ss))).astype(float)
    img = 255 - (255 - np.clip(img, 0, 255)) * (255 - bloom * 0.5) / 255
    return Image.fromarray(img.astype(np.uint8)).resize(size, Image.LANCZOS)
