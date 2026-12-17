# Motor de pixel art: cada ícone é desenhado à mão como 16 linhas de 16 caracteres.
#   '.'        transparente
#   '0'..'4'   rampa principal  (P)     0 = contorno escuro, 4 = brilho
#   'a'..'e'   rampa secundária (S)
#   'h'..'l'   rampa terciária  (T)     padrão: madeira (graveto vanilla)
#   'v'..'z'   rampa extra      (Q)
#   qualquer outro caractere pode ser definido em `extra`
from PIL import Image
from paleta import MADEIRA, FERRO

def sprite(linhas, P, S=None, T=MADEIRA, Q=FERRO, extra=None):
    linhas = [l for l in linhas.strip('\n').split('\n')]
    assert len(linhas) == 16, f'{len(linhas)} linhas'
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    for y, l in enumerate(linhas):
        l = l.strip()
        assert len(l) == 16, f'linha {y}: {len(l)} colunas: {l!r}'
        for x, c in enumerate(l):
            if c == '.': continue
            if extra and c in extra: col = extra[c]
            elif c in '01234': col = P[int(c)]
            elif c in 'abcde': col = S['abcde'.index(c)]
            elif c in 'hijkl': col = T['hijkl'.index(c)]
            elif c in 'vwxyz': col = Q['vwxyz'.index(c)]
            else: raise ValueError(f'caractere desconhecido {c!r} na linha {y}')
            im.putpixel((x, y), col)
    return im

def sombrear(mascara):
    """Transforma uma máscara ('#' = cheio) em tons vanilla: contorno 0, borda de cima/esquerda clara, de baixo/direita escura."""
    g = [list(l.strip()) for l in mascara.strip('\n').split('\n')]
    assert len(g) == 16 and all(len(l) == 16 for l in g)
    cheio = lambda x, y: 0 <= x < 16 and 0 <= y < 16 and g[y][x] == '#'
    out = [['.'] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            if not cheio(x, y): continue
            if not all(cheio(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out[y][x] = '0'; continue
            up, lf = not cheio(x, y - 2), not cheio(x - 2, y)
            dn, rt = not cheio(x, y + 2), not cheio(x + 2, y)
            if up and lf: t = '4'
            elif up or lf: t = '3'
            elif dn or rt: t = '1'
            else: t = '2'
            out[y][x] = t
    return '\n'.join(''.join(l) for l in out)

class Tela:
    """Grade 16x16 de caracteres para desenhar por código (linhas, curvas) antes de virar sprite."""
    def __init__(self, base=None):
        self.g = [['.'] * 16 for _ in range(16)]
        if base:
            for y, l in enumerate(base.strip('\n').split('\n')):
                for x, c in enumerate(l.strip()): self.g[y][x] = c
    def p(self, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < 16 and 0 <= y < 16: self.g[y][x] = c
    def linha(self, x0, y0, x1, y1, c):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) or 1
        for i in range(n + 1):
            t = i / n; self.p(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, c)
    def curva(self, a, ctrl, b, cor, passos=60):
        pts = []
        for i in range(passos + 1):
            t = i / passos
            x = (1 - t) ** 2 * a[0] + 2 * (1 - t) * t * ctrl[0] + t * t * b[0]
            y = (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * ctrl[1] + t * t * b[1]
            pts.append((int(round(x)), int(round(y)), t))
        for x, y, t in pts: self.p(x, y, cor(t) if callable(cor) else cor)
        return pts
    def por(self, txt):
        for y, l in enumerate(txt.strip('\n').split('\n')):
            for x, c in enumerate(l.strip()):
                if c != '.': self.g[y][x] = c
        return self
    def txt(self): return '\n'.join(''.join(l) for l in self.g)
