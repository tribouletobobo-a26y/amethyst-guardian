from motor import sprite, Tela
from paleta import *
from lote1 import compor

CORDA = {'s': (88, 78, 104, 255)}
FLECHA = '''
................
................
................
................
................
................
................
................
................
................
................
................
................
................
................
................'''

def arco(puxada):
    """puxada: None (parado), 0, 1, 2"""
    t = Tela()
    A, B, C = (2, 3), (12, 13), (15, 0)
    # corda primeiro (fica atrás do arco)
    if puxada is None:
        t.linha(A[0], A[1], B[0], B[1], 's')
    else:
        k = [1.5, 2.5, 3.5][puxada]
        M = (7 - k, 8 + k)
        t.linha(A[0], A[1], M[0], M[1], 's'); t.linha(M[0], M[1], B[0], B[1], 's')
        # flecha da mão até a frente do arco (aponta para cima/direita)
        L = [8, 9, 10][puxada]
        x0, y0 = int(round(M[0])), int(round(M[1]))
        for i in range(L): t.p(x0 + i, y0 - i, 'w' if i < 2 else 'k')
        t.p(x0 + L, y0 - L, '4'); t.p(x0 + L - 1, y0 - L, '3'); t.p(x0 + L, y0 - L + 1, '2')
    # arco: duas passadas (contorno escuro por fora, tom claro por dentro), cabo de madeira no meio
    def cor_fora(u): return 'j' if 0.4 < u < 0.6 else '1'
    def cor_dentro(u): return 'k' if 0.4 < u < 0.6 else ('3' if u < 0.25 or u > 0.75 else '2')
    t.curva((A[0] + 1, A[1] - 1), (C[0], C[1]), (B[0] + 1, B[1] - 1), cor_fora)
    t.curva(A, (C[0] - 1.5, C[1] + 1.5), B, cor_dentro)
    t.p(A[0], A[1], '0'); t.p(B[0], B[1], '0'); t.p(A[0] + 1, A[1] - 1, '0'); t.p(B[0] + 1, B[1] - 1, '0')
    return sprite(t.txt(), AMETISTA, T=MADEIRA, Q=PENA, extra=CORDA)

def besta(estado):
    """estado: 'standby', 'pulling_0..2', 'arrow', 'firework'"""
    t = Tela()
    A, B, C = (4, 3), (12, 11), (14, 1)
    pux = {'standby': 0, 'pulling_0': 1, 'pulling_1': 2, 'pulling_2': 3, 'arrow': 3, 'firework': 3}[estado]
    M = (8 - pux * 0.8, 7 + pux * 0.8)
    # coronha (madeira, 2 px)
    for i in range(12):
        x, y = 1 + i, 14 - i
        t.p(x, y, 'i'); t.p(x + 1, y, 'k')
    t.p(1, 14, 'h'); t.p(2, 14, 'i'); t.p(4, 12, 'h'); t.p(4, 13, 'h')   # coice e gatilho
    # corda
    if pux == 0: t.linha(A[0], A[1], B[0], B[1], 's')
    else: t.linha(A[0], A[1], M[0], M[1], 's'); t.linha(M[0], M[1], B[0], B[1], 's')
    # braços de ametista (2 px: contorno escuro por fora, claro por dentro)
    t.curva((A[0] + 1, A[1] - 1), C, (B[0] + 1, B[1] - 1), lambda u: '0' if u < 0.08 or u > 0.92 else '1')
    t.curva(A, (C[0] - 1.5, C[1] + 1.5), B, lambda u: '0' if u < 0.05 or u > 0.95 else ('4' if 0.3 < u < 0.45 else '3' if u < 0.6 else '2'))
    t.p(10, 4, 'k'); t.p(11, 4, 'j')       # ponta da coronha atravessando o arco
    if estado == 'arrow':
        for i in range(7): t.p(M[0] + 1 + i, M[1] - 1 - i, 'w' if i < 2 else 'k')
        t.p(M[0] + 8, M[1] - 8, '4'); t.p(M[0] + 7, M[1] - 8, '3'); t.p(M[0] + 8, M[1] - 7, '2')
    if estado == 'firework':
        for i in range(6): t.p(M[0] + 1 + i, M[1] - 1 - i, 'r')
        t.p(M[0] + 7, M[1] - 7, 'e'); t.p(M[0] + 7, M[1] - 8, 'd'); t.p(M[0] + 8, M[1] - 7, 'd')
    return sprite(t.txt(), AMETISTA, VERMELHO, T=MADEIRA, Q=PENA, extra={**CORDA, 'r': (196, 52, 52, 255)})

FLECHA_ICONE = '''
................
..........0000..
...........4430.
..........kk340.
.........k...30.
.........k....0.
........k.......
.......k........
......k.........
.....k..........
....k...........
.vwk............
.xv.............
vwx.............
.v..............
................'''

ICONES = {
    'amethyst_bow': arco(None), 'amethyst_bow_pulling_0': arco(0), 'amethyst_bow_pulling_1': arco(1), 'amethyst_bow_pulling_2': arco(2),
    'amethyst_crossbow_standby': besta('standby'), 'amethyst_crossbow': besta('standby'),
    'amethyst_crossbow_pulling_0': besta('pulling_0'), 'amethyst_crossbow_pulling_1': besta('pulling_1'), 'amethyst_crossbow_pulling_2': besta('pulling_2'),
    'amethyst_crossbow_arrow': besta('arrow'), 'amethyst_crossbow_firework': besta('firework'),
    'amethyst_arrow': sprite(FLECHA_ICONE, AMETISTA, T=MADEIRA, Q=PENA),
}
