# Motor dos ícones 32x32 (padrão aprovado pelo usuário): regiões por letra + sombreamento automático.
import math, numpy as np
from PIL import Image

def hx(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def R(*c): return [hx(x) for x in c]   # rampa: contorno, escuro, médio-escuro, médio, claro, brilho

ROXO   = R('#3a0a6e', '#6a14c4', '#9a2cf0', '#c45cff', '#e39cff', '#fbe0ff')
ROXO_E = R('#1e0640', '#3a0c7a', '#5a16ad', '#7a26d6', '#9c48ee', '#c48af8')
CREME  = R('#4a3626', '#7c6650', '#a8937a', '#cbb89e', '#e6d8c2', '#fff6e8')
OURO   = R('#5a3500', '#9a6200', '#d09210', '#f2c03a', '#ffe27a', '#fff6c8')
PRATA  = R('#3c3a48', '#6e6a80', '#a3a0b5', '#cdcade', '#ebe9f7', '#ffffff')
ABISMO = R('#0b0812', '#1a1326', '#2a2040', '#3b2e58', '#53407a', '#7158a0')
ROSA   = R('#4a0f3a', '#8a1f6e', '#c93ba3', '#ec6cc8', '#fba6e2', '#ffe2f6')
CIANO  = R('#0b3340', '#16607a', '#2596b5', '#4cc6de', '#93e8f5', '#e2fbff')
AZUL   = R('#0b0f40', '#16207a', '#2537b5', '#3f5be0', '#7f95f5', '#d2dcff')
PRETO  = R('#060409', '#120c18', '#1e1528', '#2c203a', '#3d2e50', '#56446c')
CALC   = R('#4c4a46', '#7e7a74', '#aaa6a0', '#cfccc5', '#ebe9e3', '#ffffff')
MADEIRA= R('#2a1608', '#4a2a10', '#6e4420', '#8e5f32', '#ad7c48', '#c99a64')
CORDA  = R('#e8e0f5', '#e8e0f5', '#e8e0f5', '#e8e0f5', '#ffffff', '#ffffff')
VERMELHO=R('#3a0608', '#6e0e14', '#a81c22', '#d83a34', '#f57a62', '#ffc9b5')

class Desenho:
    def __init__(self, n=32):
        self.n = n; self.reg = np.full((n, n), '.', dtype='<U1')
    def p(self, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < self.n and 0 <= y < self.n: self.reg[y, x] = c
    def forma(self, f, c, so_vazio=False):
        """f(x, y) -> bool, avaliado no centro de cada pixel"""
        for y in range(self.n):
            for x in range(self.n):
                if f(x + 0.5, y + 0.5) and (not so_vazio or self.reg[y, x] == '.'): self.reg[y, x] = c
    def ascii(self, txt, espelhar=False, dx=0, dy=0):
        ls = [l.rstrip() for l in txt.strip('\n').split('\n')]
        for y, l in enumerate(ls):
            row = l + (l[::-1] if espelhar else '')
            for x, c in enumerate(row):
                if c not in '. ': self.p(x + dx, y + dy, c)

def diag(x, y, ox, oy):
    """coordenadas ao longo de uma peça diagonal (de baixo/esq. para cima/dir.) a partir da origem (ox, oy)"""
    s = ((x - ox) - (y - oy)) / math.sqrt(2)      # ao longo
    t = ((x - ox) + (y - oy)) / math.sqrt(2)      # perpendicular
    return s, t

CONTORNO_EXTRA = True
SEM_CONTORNO = 'S'   # corda fica fina

def render(d, mats, facetas='', brilho=None):
    """mats: letra -> rampa. facetas: letras que ganham faixas de cristal. brilho: lista de (x, y) com brilho branco"""
    n = d.n; reg = d.reg
    img = np.zeros((n, n, 4), np.uint8)
    cheio = reg != '.'
    for y in range(n):
        for x in range(n):
            c = reg[y, x]
            if c == '.': continue
            ramp = mats[c]
            viz = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            borda_fora = any(not (0 <= a < n and 0 <= b < n) or not cheio[b, a] for a, b in viz)
            if borda_fora and not CONTORNO_EXTRA:
                img[y, x, :3] = ramp[0]; img[y, x, 3] = 255; continue
            # distância até a borda da própria região, para cima/esquerda e para baixo/direita
            def dist(dx, dy):
                k = 0
                while True:
                    a, b = x + dx * (k + 1), y + dy * (k + 1)
                    if not (0 <= a < n and 0 <= b < n) or reg[b, a] != c: return k
                    k += 1
            d1 = min(dist(-1, -1), dist(0, -1) * 1.4, dist(-1, 0) * 1.4)
            d2 = min(dist(1, 1), dist(0, 1) * 1.4, dist(1, 0) * 1.4)
            r = d1 / (d1 + d2 + 1e-6)
            tom = 4 if d1 < 1 else (3 if r < 0.4 else (2 if r < 0.75 else 1))
            if d2 < 1 and d1 >= 1: tom = 1
            if c in facetas and 1 <= tom <= 3:
                # xadrez de cristal (como na referência): blocos 2x2 alternando claro/escuro
                if ((x // 2) + (y // 2)) % 2 == 0: tom = 4 if tom >= 2 else 3
                else: tom = 2 if tom >= 2 else 1
            # divisa entre regiões diferentes: linha escura
            if any(0 <= a < n and 0 <= b < n and cheio[b, a] and reg[b, a] != c and (a > x or b > y) for a, b in viz):
                tom = min(tom, 1)
            img[y, x, :3] = ramp[tom]; img[y, x, 3] = 255
    if CONTORNO_EXTRA:
        anel = []
        for y in range(n):
            for x in range(n):
                if cheio[y, x]: continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    a, b = x + dx, y + dy
                    if 0 <= a < n and 0 <= b < n and cheio[b, a] and reg[b, a] not in SEM_CONTORNO:
                        anel.append((x, y, mats[reg[b, a]][0])); break
        for x, y, c in anel: img[y, x, :3] = c; img[y, x, 3] = 255
    for (x, y) in (brilho or []):
        if img[y, x, 3]: img[y, x, :3] = (255, 255, 255)
    return Image.fromarray(img, 'RGBA').copy()
