import math
from base import *

def espada(L=22, W=2.6, ponta=5, curva=0.0, G=6.0, H=6, pomo=2.0, largura_var=0.0, origem=(9.5, 22.5), fio=False, tsuba=0):
    d = Desenho(); ox, oy = origem
    def c(s): return curva * (max(s, 0) / L) ** 2
    def w(s):
        base = W + largura_var * (s / L)
        return base if s < L - ponta else base * max(0.0, (L - s) / ponta)
    # cabo e pomo
    d.forma(lambda x, y: (lambda s, t: -H <= s < -1 and abs(t) <= 1.2)(*diag(x, y, ox, oy)), 'H')
    d.forma(lambda x, y: (lambda s, t: abs(s + H + pomo * 0.6) + abs(t) <= pomo)(*diag(x, y, ox, oy)), 'O')
    # lâmina
    d.forma(lambda x, y: (lambda s, t: 0 <= s <= L and abs(t - c(s)) <= w(s) + 0.15)(*diag(x, y, ox, oy)), 'P')
    if fio:
        d.forma(lambda x, y: (lambda s, t: 0.5 <= s <= L - 1 and (t - c(s)) <= -(w(s) - 1.1) and abs(t - c(s)) <= w(s) + 0.15)(*diag(x, y, ox, oy)), 'E')
    # guarda
    if tsuba:
        d.forma(lambda x, y: (lambda s, t: s * s + t * t <= tsuba * tsuba)(*diag(x, y, ox, oy)), 'G')
    else:
        d.forma(lambda x, y: (lambda s, t: abs(s + 0.2) <= 1.3 + 0.25 * abs(t) / G and abs(t) <= G)(*diag(x, y, ox, oy)), 'G')
    return d

def gerar():
    I = {}
    # Espada de Ametista (cristal roxo, guarda e pomo de osso/creme, cabo roxo)
    d = espada(); I['amethyst_sword'] = render(d, {'P': ROXO, 'G': CREME, 'H': ROXO_E, 'O': CREME}, facetas='P', brilho=[(24, 7), (25, 6)])
    d = espada(L=23, G=6.5); I['amethyst_blade'] = render(d, {'P': ROXO, 'G': OURO, 'H': MADEIRA, 'O': OURO}, facetas='P', brilho=[(25, 6), (26, 5)])
    d = espada(L=23.5, W=1.7, ponta=6, curva=-1.6, G=4.5, H=6); I['prismatic_saber'] = render(d, {'P': ROSA, 'G': PRATA, 'H': PRETO, 'O': PRATA}, facetas='P', brilho=[(26, 5)])
    d = espada(L=22, W=3.8, ponta=4, G=8, H=8, pomo=2.3, origem=(10, 22)); I['abyssal_greatsword'] = render(d, {'P': ABISMO, 'G': ROXO_E, 'H': PRETO, 'O': ROXO}, facetas='')
    # brilho roxo no meio do montante
    a = I['abyssal_greatsword'].load()
    for k in range(1, 20):
        x, y = 10 + k * 0.7071 + 0.0, 22 - k * 0.7071
        for (xx, yy) in ((int(x + 0.5), int(y + 0.5)),):
            if 0 <= xx < 32 and 0 <= yy < 32 and a[xx, yy][3] and a[xx, yy][:3] != ABISMO[0]: a[xx, yy] = ROXO[4 if k % 3 else 5] + (255,)
    d = espada(L=24, W=1.5, ponta=7, curva=-2.2, H=9, pomo=1.4, tsuba=2.4); I['crystal_katana'] = render(d, {'P': CALC, 'G': OURO, 'H': PRETO, 'O': ROXO}, facetas='', brilho=[(27, 4)])
    a = I['crystal_katana'].load()
    for k in range(-8, -2, 2):     # amarração roxa do cabo
        x, y = 9.5 + k * 0.7071, 22.5 - k * 0.7071
        if a[int(x), int(y)][3]: a[int(x), int(y)] = ROXO[3] + (255,)
    d = espada(L=21, W=1.6, ponta=4, curva=-3.0, largura_var=2.4, G=5, H=6, fio=True); I['geode_scimitar'] = render(d, {'P': ROXO, 'E': CALC, 'G': ABISMO, 'H': MADEIRA, 'O': CALC}, facetas='P')
    d = espada(L=22, W=2.5, G=6.5); est = render(d, {'P': AZUL, 'G': OURO, 'H': ROXO_E, 'O': OURO}, facetas='P')
    a = est.load()
    for (x, y) in ((20, 10), (23, 8), (17, 14), (25, 5), (14, 17)):
        if a[x, y][3]: a[x, y] = (255, 246, 170, 255)
    I['stellar_edge'] = est
    I['amethyst_scythe_icon'] = foice()
    I['amethyst_arrow'] = flecha()
    I['amethyst_shield'] = escudo()
    I['amethyst_bow'] = arco(None)
    for i, k in enumerate((2.5, 4.0, 5.5)): I[f'amethyst_bow_pulling_{i}'] = arco(k)
    I['amethyst_crossbow_standby'] = besta(0); I['amethyst_crossbow'] = besta(0)
    for i, k in enumerate((2, 3.5, 5)): I[f'amethyst_crossbow_pulling_{i}'] = besta(k)
    I['amethyst_crossbow_arrow'] = besta(5, 'flecha'); I['amethyst_crossbow_firework'] = besta(5, 'fogos')
    return I

def foice():
    d = Desenho()
    cx, cy = 17.0, 17.5
    def lamina(x, y):
        r = math.hypot(x - cx, y - cy); th = math.degrees(math.atan2(-(y - cy), x - cx))
        if not (-25 <= th <= 150): return False
        u = (150 - th) / 175.0                 # 0 na base, 1 na ponta
        rin, rout = 9.0 + 3.6 * u, 13.6
        return rin <= r <= rout
    d.forma(lambda x, y: (lambda s, t: -2 <= s <= 26 and abs(t) <= 1.1)(*diag(x, y, 3, 29)), 'H')
    d.forma(lambda x, y: (lambda s, t: abs(s - 22.5) <= 1.4 and abs(t) <= 2.2)(*diag(x, y, 3, 29)), 'G')
    d.forma(lambda x, y: (lambda s, t: abs(s + 0.5) + abs(t) <= 1.8)(*diag(x, y, 3, 29)), 'O')
    d.forma(lamina, 'P')
    return render(d, {'P': ROXO, 'H': CREME, 'G': ROXO_E, 'O': ROXO}, facetas='P', brilho=[(14, 5), (15, 5)])

def flecha():
    d = Desenho()
    d.forma(lambda x, y: (lambda s, t: 0 <= s <= 22 and abs(t) <= 0.75)(*diag(x, y, 5, 27)), 'H')
    d.forma(lambda x, y: (lambda s, t: 20 <= s <= 30 and abs(t) <= 2.6 * min(1, (30 - s) / 6.5) * min(1, (s - 19.5) / 1.6))(*diag(x, y, 5, 27)), 'P')
    d.forma(lambda x, y: (lambda s, t: -1.5 <= s <= 5 and 0.8 <= abs(t) <= 3.2 - 0.35 * max(0, s - 1))(*diag(x, y, 5, 27)), 'F')
    return render(d, {'P': ROXO, 'H': CREME, 'F': ROXO}, facetas='P', brilho=[(25, 6)])

def escudo():
    d = Desenho()
    def meia(y):
        if y < 4: return 0
        if y < 6: return 9 + (y - 4) * 1.5
        if y < 15: return 12.2
        return max(0, 12.2 * (1 - ((y - 15) / 14.5) ** 1.6))
    d.forma(lambda x, y: abs(x - 16) <= meia(y), 'C')
    d.forma(lambda x, y: abs(x - 16) <= meia(y) - 2.1 and y > 6.2 and y < 26.5, 'D')
    d.forma(lambda x, y: abs(x - 16) + abs(y - 15.5) * 0.8 <= 5.2, 'P')
    d.forma(lambda x, y: abs(x - 16) <= 1.3 and 3 <= y <= 7, 'C')
    return render(d, {'C': CREME, 'D': ROXO_E, 'P': ROXO}, facetas='P', brilho=[(14, 12), (15, 11)])

# --------------------------------------------------------------- arco (abre para cima/esquerda, como na referência)
def arco(puxada):
    d = Desenho()
    c, R = 24.3, 21.6
    lim = lambda x, y: R - 2.3 <= math.hypot(x - c, y - c) <= R + 1.3 and x + y < 31.5
    # corda
    if puxada is None:
        d.forma(lambda x, y: abs(x + y - 31) <= 0.55 and 3 <= x <= 28.5, 'S')
        meio = None
    else:
        m = 15.5 + puxada * 0.7071
        meio = (m, m)
        for (a, b) in (((28, 3), meio), ((3, 28), meio)):
            n = 40
            for i in range(n + 1):
                u = i / n; d.p(a[0] + (b[0] - a[0]) * u - 0.5, a[1] + (b[1] - a[1]) * u - 0.5, 'S')
    d.forma(lim, 'P')
    d.forma(lambda x, y: lim(x, y) and abs(x - y) <= 3.2, 'G')                      # empunhadura
    d.forma(lambda x, y: lim(x, y) and (x + y) >= 26 and abs(x - y) >= 20, 'C')    # pontas
    if meio:
        mx, my = meio
        comp = 17
        d.forma(lambda x, y: (lambda s: 0 <= s <= comp and abs((x - mx) - (y - my)) / math.sqrt(2) <= 0.7)(((mx - x) + (my - y)) / math.sqrt(2)), 'H')
        hx_, hy_ = mx - (comp + 1) * 0.7071, my - (comp + 1) * 0.7071
        d.forma(lambda x, y: abs(x - hx_) + abs(y - hy_) <= 2.6, 'A')
        d.forma(lambda x, y: (lambda s: -1 <= s <= 3 and 0.7 < abs((x - mx) - (y - my)) / math.sqrt(2) <= 2.4)(((mx - x) + (my - y)) / math.sqrt(2)), 'F')
    return render(d, {'P': ROXO, 'G': CREME, 'C': CREME, 'S': CORDA, 'H': CREME, 'A': ROXO, 'F': ROXO}, facetas='P')

# --------------------------------------------------------------- besta (coronha na diagonal, arco na frente)
def besta(puxada, carga=None):
    d = Desenho()
    T1, T2 = (11, 4), (28, 21)
    mid = (19.5, 12.5); cx, cy, R = 8.14, 23.86, 20.06
    frente = lambda x, y: ((x - mid[0]) - (y - mid[1])) / math.sqrt(2) >= -0.6
    N = (mid[0] - puxada * 0.7071, mid[1] + puxada * 0.7071)
    # coronha
    d.forma(lambda x, y: (lambda s, t: -1 <= s <= 27.5 and abs(t) <= 1.3)(*diag(x, y, 3, 28.5)), 'M')
    d.forma(lambda x, y: (lambda s, t: -1 <= s <= 4 and abs(t) <= 2.6)(*diag(x, y, 3, 28.5)), 'C')
    d.forma(lambda x, y: (lambda s, t: 9 <= s <= 11 and 1.5 <= t <= 4)(*diag(x, y, 3, 28.5)), 'C')   # gatilho
    # corda
    for (a, b) in ((T1, N), (T2, N)):
        for i in range(41):
            u = i / 40; d.p(a[0] + (b[0] - a[0]) * u - 0.5, a[1] + (b[1] - a[1]) * u - 0.5, 'S')
    # braços
    d.forma(lambda x, y: R - 2.0 <= math.hypot(x - cx, y - cy) <= R + 1.6 and frente(x, y), 'P')
    d.forma(lambda x, y: R - 2.0 <= math.hypot(x - cx, y - cy) <= R + 1.6 and frente(x, y) and math.hypot(x - mid[0] - 2.8, y - mid[1] + 2.8) <= 3.4, 'C')
    if carga == 'flecha':
        d.forma(lambda x, y: (lambda s, t: 0 <= s <= 9 and abs(t) <= 0.7)(*diag(x, y, N[0], N[1])), 'H')
        d.forma(lambda x, y: (lambda s, t: abs(s - 10.5) + abs(t) <= 2.3)(*diag(x, y, N[0], N[1])), 'A')
    if carga == 'fogos':
        d.forma(lambda x, y: (lambda s, t: 0 <= s <= 8 and abs(t) <= 1.3)(*diag(x, y, N[0], N[1])), 'V')
        d.forma(lambda x, y: (lambda s, t: abs(s - 9.5) + abs(t) <= 1.8)(*diag(x, y, N[0], N[1])), 'C')
    return render(d, {'M': MADEIRA, 'C': CREME, 'S': CORDA, 'P': ROXO, 'H': CREME, 'A': ROXO, 'V': VERMELHO}, facetas='P')
