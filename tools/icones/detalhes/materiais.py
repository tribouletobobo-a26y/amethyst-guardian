"""Ícones dos materiais das criaturas e dos itens feitos com eles (1.9.18). Pixel art 32x32, ampliada para 128x128.
Uso: python tools/icones/detalhes/materiais.py"""
import math, os, random
from PIL import Image
AQUI = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(AQUI, '..', '..', '..', 'src/main/resources/assets/amethystguardian/textures/item')
N = 32
def H(h, a=255): h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

class Tela:
    def __init__(self): self.img = Image.new('RGBA', (N, N), (0, 0, 0, 0)); self.px = self.img.load()
    def p(self, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < N and 0 <= y < N: self.px[x, y] = c
    def disco(self, cx, cy, r, claro, medio, escuro, luz=(-0.6, -0.7)):
        for y in range(N):
            for x in range(N):
                dx, dy = x + 0.5 - cx, y + 0.5 - cy; d = math.hypot(dx, dy)
                if d <= r:
                    l = -(dx * luz[0] + dy * luz[1]) / max(r, 0.01)
                    self.px[x, y] = claro if l > 0.35 else escuro if l < -0.3 else medio
    def linha(self, x0, y0, x1, y1, larg, claro, medio, escuro):
        dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L
        for y in range(N):
            for x in range(N):
                px, py = x + 0.5 - x0, y + 0.5 - y0
                t = (px * dx + py * dy) / (L * L); v = px * nx + py * ny
                if 0 <= t <= 1 and abs(v) <= larg:
                    self.px[x, y] = claro if v < -larg * 0.35 else escuro if v > larg * 0.45 else medio
    def contorno(self, cor):
        out = self.img.copy(); po = out.load()
        for y in range(N):
            for x in range(N):
                if self.px[x, y][3]: continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < N and 0 <= yy < N and self.px[xx, yy][3] > 200: po[x, y] = cor; break
        self.img = out; self.px = out.load(); return self

OSSO = (H('f4ecd8'), H('d8ccae'), H('a8987a'))
AME = (H('f0c8ff'), H('b46cf0'), H('6e2fae'))

def cristal(t, x, y, alt, larg=1.6):
    """ponta de cristal para cima"""
    for i in range(int(alt)):
        w = larg * (1 - i / alt) + 0.4
        for dx in range(-int(w), int(w) + 1):
            t.p(x + dx, y - i, AME[0] if dx < 0 else AME[2] if dx > 0 else AME[1])

def osso_cristalizado():
    t = Tela()
    t.linha(8, 24, 24, 8, 2.0, *OSSO)
    for (cx, cy) in ((6.5, 23), (9, 25.5), (23, 6.5), (25.5, 9)): t.disco(cx, cy, 2.6, *OSSO)
    cristal(t, 14, 15, 6, 1.6); cristal(t, 18, 13, 5, 1.2); cristal(t, 11, 19, 4, 1.0)
    return t.contorno(H('2a1a1a'))

def seda():
    t = Tela()
    t.disco(16, 17, 10, H('e9dcff'), H('b79be8'), H('7a5bb0'))
    for k in range(5):                                   # voltas de linha
        r = 9.5 - k * 1.8
        for a in range(0, 360, 6):
            x = 16 + r * math.cos(math.radians(a)) * 1.0; y = 17 + r * math.sin(math.radians(a)) * 0.55 + (k - 2) * 1.6
            if (x - 16) ** 2 + (y - 17) ** 2 < 95: t.p(x, y, H('fbf6ff') if a < 180 else H('9b7bd0'))
    for (x, y) in ((25, 6), (27, 9), (24, 4)): t.p(x, y, H('fff4ff'))
    t.linha(22, 12, 27, 5, 0.6, H('f4ecff'), H('d9c6ff'), H('b79be8'))
    return t.contorno(H('2a1640'))

def po():
    t = Tela(); rnd = random.Random(5)
    for y in range(N):
        for x in range(N):
            dx, dy = x + 0.5 - 16, y + 0.5 - 22
            if dy <= 0 and (dx / 11) ** 2 + (dy / 8) ** 2 <= 1 or (0 < dy <= 3 and abs(dx) <= 11 - dy):
                l = -dx * 0.5 - dy
                c = AME[0] if l > 5 else AME[2] if l < -1 else AME[1]
                if rnd.random() < 0.12: c = H('ffe8ff')
                t.p(x, y, c)
    for (x, y) in ((10, 9), (21, 7), (16, 5), (25, 12)):
        for d in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): t.p(x + d[0], y + d[1], H('fff2ff') if d == (0, 0) else H('e3b6ff', 180))
    return t.contorno(H('2a1240'))

def essencia():
    t = Tela()
    for y in range(N):
        for x in range(N):
            dx, dy = x + 0.5 - 16, y + 0.5 - 19
            r = 8.5 + (dy < 0) * dy * 0.45                # gota de chama
            ond = math.sin(y * 0.9) * 1.2 if dy < -3 else 0
            if dy > -15 and abs(dx - ond) <= max(0, r * math.sqrt(max(0, 1 - (dy / 9) ** 2)) if dy > 0 else r):
                d = math.hypot(dx, dy) / 9
                t.p(x, y, H('ffffff') if d < 0.3 else H('c8f2ff') if d < 0.55 else H('8fb8ff') if d < 0.8 else H('8a64e0'))
    for (x, y) in ((13, 18), (19, 18)): t.p(x, y, H('3a2a6a')); t.p(x, y + 1, H('3a2a6a'))
    return t.contorno(H('231a48'))

def nucleo():
    t = Tela()
    t.disco(16, 16, 12, H('b8b2a8'), H('8a847a'), H('5a554e'))      # casca de pedra
    t.disco(16, 16, 8.5, H('3a1a5a'), H('2a1040'), H('1e0a30'))
    cristal(t, 16, 21, 10, 2.4); cristal(t, 11, 21, 7, 1.6); cristal(t, 21, 22, 7, 1.6); cristal(t, 13, 14, 4, 1.0)
    for (x, y) in ((16, 12), (12, 15)): t.p(x, y, H('ffffff'))
    return t.contorno(H('1e1a18'))

def apito():
    t = Tela()
    t.linha(7, 25, 24, 8, 3.2, *OSSO)
    t.disco(24.5, 7.5, 3.6, *OSSO)
    t.linha(5, 27, 9, 23, 2.4, *AME)                    # bocal de ametista
    for (x, y) in ((14, 17), (18, 13)): t.disco(x + 0.5, y + 0.5, 1.2, H('3a2a20'), H('3a2a20'), H('3a2a20'))
    t.p(23, 6, H('ffffff'))
    return t.contorno(H('2a1a12'))

def martelo():
    t = Tela()
    t.linha(5, 28, 19, 14, 1.6, *OSSO)                  # cabo de osso
    t.disco(4.5, 28.5, 2.0, *AME)
    # cabeça: bloco de pedra com cristais, girado 45°
    cx, cy = 20.5, 12.5
    for y in range(N):
        for x in range(N):
            u = ((x + 0.5 - cx) + (y + 0.5 - cy)) / math.sqrt(2); v = ((x + 0.5 - cx) - (y + 0.5 - cy)) / math.sqrt(2)
            if abs(u) <= 9.5 and abs(v) <= 4.6:          # u: ao longo da cabeça (perpendicular ao cabo)
                l = -v * 0.9 - u * 0.2
                c = H('9a9488') if l > 1.8 else H('5a554e') if l < -1.8 else H('7a7468')
                if abs(u) > 7.6: c = H('e0b85a') if l > 0 else H('8a6a24')   # faixas de ouro nas pontas
                t.p(x, y, c)
    cristal(t, 20, 11, 6, 1.6); cristal(t, 16, 9, 4, 1.0); cristal(t, 24, 15, 4, 1.0)
    return t.contorno(H('1a1612'))

def elixir():
    t = Tela()
    t.disco(16, 20, 9, H('d6f4ff'), H('86b8ff'), H('5a3ac0'))       # líquido
    for y in range(N):                                   # vidro: topo vazio
        for x in range(N):
            if math.hypot(x + 0.5 - 16, y + 0.5 - 20) <= 9 and y < 15: t.p(x, y, H('dfe6f0', 150) if x < 14 else H('b8c4d6', 150))
    for y in range(5, 12):
        for x in range(13, 19): t.p(x, y, H('dfe6f0', 170) if x < 16 else H('a8b4c6', 170))
    for x in range(12, 20): t.p(x, 4, H('8a5a30')); t.p(x, 5, H('6a4020'))      # rolha
    for (x, y) in ((12, 22), (19, 19), (16, 25)): t.p(x, y, H('ffffff'))
    t.p(11, 15, H('ffffff', 220))
    return t.contorno(H('20183a'))

ICONES = {'crystallized_bone': osso_cristalizado, 'crystal_silk': seda, 'amethyst_dust': po, 'phantom_essence': essencia,
          'geode_core': nucleo, 'guardian_whistle': apito, 'geode_hammer': martelo, 'phantom_elixir': elixir}

if __name__ == '__main__':
    for nome, f in ICONES.items(): f().img.resize((128, 128), Image.NEAREST).save(os.path.join(TEX, nome + '.png'))
    print('ícones:', ', '.join(ICONES))
