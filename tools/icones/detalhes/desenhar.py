"""Redesenha os 4 ícones que ainda estavam simples (1.9.15): Montante Abissal, Gume Estelar, Botas Régias e Livro de Ametista.
Desenho em 32x32 (pixel art com luz, sombra e contorno), ampliado para 128x128 como os outros ícones do mod.
Uso: python tools/icones/detalhes/desenhar.py"""
import math, os
from PIL import Image
AQUI = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(AQUI, '..', '..', '..', 'src/main/resources/assets/amethystguardian/textures/item')
N = 32

def hexa(h, a=255): h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def contorno(img, cor):
    px = img.load(); out = img.copy(); po = out.load()
    for y in range(N):
        for x in range(N):
            if px[x, y][3]: continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < N and 0 <= yy < N and px[xx, yy][3] and px[xx, yy] != cor:
                    po[x, y] = cor; break
    return out

def espada(blade, guarda, cabo, pomo, u_tip, u_base, larg_base, larg_ponta, guarda_w, runas=None, estrelas=None, brilho_borda=None):
    """Espada na diagonal (cabo embaixo à esquerda, ponta em cima à direita), em coordenadas u (ao longo) e v (de lado)."""
    img = Image.new('RGBA', (N, N), (0, 0, 0, 0)); px = img.load()
    c = math.sqrt(0.5)
    for y in range(N):
        for x in range(N):
            X, Y = x + 0.5 - 2.0, (N - y - 0.5) - 2.0        # origem perto do canto de baixo à esquerda
            u = (X + Y) * c; v = (Y - X) * c
            # lâmina
            if u_base <= u <= u_tip:
                t = (u - u_base) / (u_tip - u_base)
                w = larg_base + (larg_ponta - larg_base) * t
                if t > 0.82: w *= max(0.0, (1 - t) / 0.18)      # ponta
                if abs(v) <= w:
                    lado = v / max(w, 0.01)
                    if abs(v) < 0.55: cor = blade[0]            # fio central claro
                    elif lado < 0: cor = blade[1]
                    else: cor = blade[2]
                    if brilho_borda and abs(v) > w - 0.9: cor = brilho_borda
                    if runas and abs(v) < 0.9 and int(u) % 3 == 0 and 0.15 < t < 0.75: cor = runas
                    px[x, y] = cor; continue
            # guarda
            if u_base - 2.2 <= u < u_base and abs(v) <= guarda_w:
                px[x, y] = guarda[0] if v < 0 else guarda[1]
                if abs(v) > guarda_w - 1.1: px[x, y] = guarda[2]
                continue
            # cabo
            if u_base - 7.5 <= u < u_base - 2.2 and abs(v) <= 1.05:
                px[x, y] = cabo[0] if int(u * 1.4) % 2 else cabo[1]; continue
            # pomo
            if (u - (u_base - 8.6)) ** 2 + v ** 2 <= 2.6:
                px[x, y] = pomo[0] if v < 0.2 else pomo[1]
    if estrelas:
        for (x, y) in estrelas:
            if px[x, y][3]: px[x, y] = hexa('fffbe8')
    return img

def montante():
    img = espada(blade=(hexa('b98cff'), hexa('4a2a78'), hexa('2a1546')),
                 guarda=(hexa('5d3a8a'), hexa('3b2160'), hexa('c58bff')),
                 cabo=(hexa('2b1d3a'), hexa('442c5c')), pomo=(hexa('d7a6ff'), hexa('7a4cb2')),
                 u_tip=40.0, u_base=13.5, larg_base=4.3, larg_ponta=3.4, guarda_w=6.2,
                 runas=hexa('e6c2ff'), brilho_borda=hexa('8f5bd6'))
    return contorno(img, hexa('140a22'))

def gume():
    img = espada(blade=(hexa('e7f0ff'), hexa('6f86e8'), hexa('3a3f9e')),
                 guarda=(hexa('ffd66b'), hexa('c48a1f'), hexa('fff1b8')),
                 cabo=(hexa('2b2a5a'), hexa('474690')), pomo=(hexa('fff3b0'), hexa('d9a23a')),
                 u_tip=39.0, u_base=13.0, larg_base=2.9, larg_ponta=2.2, guarda_w=5.2,
                 estrelas=[(14, 17), (18, 13), (22, 9), (25, 6), (16, 14)])
    img = contorno(img, hexa('15133a'))
    px = img.load()
    for (x, y) in ((29, 4), (27, 1), (30, 7)):                 # brilho de estrela perto da ponta
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= x + dx < N and 0 <= y + dy < N and not px[x + dx, y + dy][3]:
                px[x + dx, y + dy] = hexa('fff4c2') if (dx, dy) == (0, 0) else hexa('ffe08a', 200)
    return img

def de_texto(linhas, paleta):
    img = Image.new('RGBA', (N, N), (0, 0, 0, 0)); px = img.load()
    for y, l in enumerate(linhas):
        for x, ch in enumerate(l):
            if ch in paleta: px[x, y] = hexa(paleta[ch])
    return img

BOTAS = [
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "....kkkkkkkk........kkkkkkkk....",
    "...kGGgGGgGGk......kGGgGGgGGk...",
    "...kGYYYYYYGk......kGYYYYYYGk...",
    "...kGGgGGgGGk......kGGgGGgGGk...",
    "...kPPPPPPLPk......kPPPPPPLPk...",
    "...kPpPPPPLPk......kPpPPPPLPk...",
    "...kPpPPPPLPk......kPpPPPPLPk...",
    "...kPpPPGPLPk......kPpPPGPLPk...",
    "...kPpPGEGLPk......kPpPGEGLPk...",
    "...kPpPPGPLPk......kPpPPGPLPk...",
    "...kPpPPPPLPk......kPpPPPPLPk...",
    "...kPpPPPPLPk......kPpPPPPLPk...",
    "...kPpPPPPLPkk.....kPpPPPPLPkk..",
    "...kPpPPPPPLPPk....kPpPPPPPLPPk.",
    "...kPpPPPPPPLPPk...kPpPPPPPPLPPk",
    "...kPppPPPPPPLPk...kPppPPPPPPLPk",
    "...kGGGGGGGGGGGk...kGGGGGGGGGGGk",
    "...kgggggggggggk...kgggggggggggk",
    "...kkkkkkkkkkkkk...kkkkkkkkkkkkk",
    "................................",
]
PAL_BOTAS = {'k': '1a0b2a', 'G': 'f2c14e', 'g': 'b07a1c', 'Y': 'fff0a8', 'P': '6a2aa8', 'p': '45197a', 'L': '9b5ad8', 'E': 'd46bff'}

LIVRO = [
    "................................",
    "................................",
    "................................",
    "......kkkkkkkkkkkkkkkkkkkk......",
    ".....kGGPPPPPPPPPPPPPPPPGGk.....",
    ".....kGPPPPPPPPPPPPPPPPPPGkw....",
    ".....kPPLLLLLLLLLLLLLLLLPPkww...",
    ".....kPPLPPPPPPPPPPPPPPLPPkwww..",
    ".....kPPLPPPPPPGGPPPPPPLPPkwwW..",
    ".....kPPLPPPPPGEEGPPPPPLPPkwwW..",
    ".....kPPLPPPPGEeEEGPPPPLPPkwwW..",
    ".....kPPLPPPGEeEEEEGPPPLPPkwwW..",
    ".....kPPLPPPGEEEEEEGPPPLPPkwwW..",
    ".....kPPLPPPPGEEEEGPPPPLPPkwwW..",
    ".....kPPLPPPPPGEEGPPPPPLPPkwwW..",
    ".....kPPLPPPPPPGGPPPPPPLPPkwwW..",
    ".....kPPLPPPPPPPPPPPPPPLPPkwwW..",
    ".....kPPLPPPPPPPPPPPPPPLPPkwwW..",
    ".....kPPLPPPPPPPPPPPPPPLPPkwwW..",
    ".....kPPLLLLLLLLLLLLLLLLPPkwwW..",
    ".....kpPPPPPPPPPPPPPPPPPPpkwwW..",
    ".....kGpppPPPPPPPPPPPPpppGkww...",
    ".....kGGpppppppppppppppGGkw.....",
    "......kkkkkkkkkkkkkkkkkkkk......",
    "................................",
]
PAL_LIVRO = {'k': '160a26', 'G': 'f2c14e', 'P': '5b2196', 'p': '3a1366', 'L': 'b58cf0', 'E': 'b44dff', 'e': 'f4d6ff',
             'w': 'efe4d0', 'W': 'c9b89a'}

def ampliar(img): return img.resize((128, 128), Image.NEAREST)

if __name__ == '__main__':
    feitos = {'abyssal_greatsword': montante(), 'stellar_edge': gume(),
              'regalia_boots': de_texto(BOTAS, PAL_BOTAS), 'amethyst_tome': de_texto(LIVRO, PAL_LIVRO)}
    px = feitos['amethyst_tome'].load()
    for y in range(N):
        for x in range(N):
            if px[x, y] == hexa(PAL_LIVRO['P']) and x + y < 22: px[x, y] = hexa('7433b8')
    for nome, img in feitos.items():
        ampliar(img).save(os.path.join(TEX, nome + '.png'))
    print('ícones redesenhados:', ', '.join(feitos))
