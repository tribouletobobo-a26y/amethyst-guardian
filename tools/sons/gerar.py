"""Sons próprios das criaturas do Santuário do Geodo (1.9.15), sintetizados do zero (nada copiado do Minecraft).

Cada som é montado com peças simples: sino de cristal (parciais inarmônicos), estalo de vidro, estalo de osso, chiado de
inseto, sopro (ruído filtrado), batida de pedra e zumbido fantasma. Sai em .ogg mono 44,1 kHz (o Minecraft só posiciona
sons mono) em assets/amethystguardian/sounds/criaturas/, e o sounds.json ganha as entradas com legenda.
Uso: python tools/sons/gerar.py   (precisa de numpy, scipy e ffmpeg)"""
import json, os, subprocess, tempfile
import numpy as np
from scipy import signal

SR = 44100
AQUI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(AQUI, '..', '..', 'src/main/resources/assets/amethystguardian')
SAIDA = os.path.join(ASSETS, 'sounds', 'criaturas')
rng = np.random.default_rng(1915)          # semente fixa: gerar de novo dá os mesmos arquivos


def t(seg): return np.arange(int(SR * seg)) / SR
def env(n, ataque=0.003, queda=0.2):
    x = np.arange(n) / SR
    return np.minimum(1, x / max(ataque, 1e-4)) * np.exp(-x / max(queda, 1e-4))
def banda(x, f1, f2, ordem=4):
    sos = signal.butter(ordem, [f1, min(f2, SR / 2 - 100)], 'bandpass', fs=SR, output='sos'); return signal.sosfilt(sos, x)
def passa_baixa(x, f, ordem=4):
    sos = signal.butter(ordem, f, 'lowpass', fs=SR, output='sos'); return signal.sosfilt(sos, x)
def passa_alta(x, f, ordem=4):
    sos = signal.butter(ordem, f, 'highpass', fs=SR, output='sos'); return signal.sosfilt(sos, x)
def ruido(seg): return rng.standard_normal(int(SR * seg))
def mix(total, *partes):
    """partes: (inicio_em_segundos, sinal)"""
    out = np.zeros(int(SR * total))
    for ini, s in partes:
        a = int(SR * ini); b = min(len(out), a + len(s)); out[a:b] += s[:b - a]
    return fade(out, 0.06)


# ------------------------------------------------------------------ peças
def sino(f, seg=1.2, queda=0.5, brilho=1.0):
    """sino de cristal: parciais inarmônicos com decaimento próprio"""
    x = t(seg); s = np.zeros_like(x)
    for k, (m, a, q) in enumerate(((1, 1.0, 1.0), (2.76, 0.55, 0.6), (5.40, 0.35 * brilho, 0.35), (8.93, 0.2 * brilho, 0.2))):
        fd = f * m * (1 + rng.uniform(-0.004, 0.004))
        s += a * np.sin(2 * np.pi * fd * x + rng.uniform(0, 6)) * np.exp(-x / (queda * q))
    return fade(s * np.minimum(1, x / 0.002), 0.25)

def fade(s, frac=0.1):
    """some suavemente no fim (sem estalo de corte)"""
    n = max(1, int(len(s) * frac)); s = s.copy(); s[-n:] *= np.linspace(1, 0, n) ** 2; return s

def estalo_vidro(seg=0.5, n=14, f0=2500, f1=7000):
    """cacos: grãos curtos de sino agudo + ruído chiado"""
    out = np.zeros(int(SR * seg))
    for _ in range(n):
        ini = rng.uniform(0, seg * 0.45) ** 1.6 / (seg * 0.45) ** 0.6
        g = sino(rng.uniform(f0, f1), 0.25, rng.uniform(0.02, 0.07), 0.6) * rng.uniform(0.2, 0.6)
        a = int(SR * ini); b = min(len(out), a + len(g)); out[a:b] += g[:b - a]
    rui = passa_alta(ruido(seg), 3000) * env(int(SR * seg), 0.001, 0.05) * 0.5
    return out + rui

def osso(f=900):
    """estalo seco de osso"""
    n = int(SR * 0.09)
    clique = banda(ruido(0.09), 1200, 4500) * env(n, 0.0005, 0.012)
    corpo = np.sin(2 * np.pi * f * t(0.09)) * env(n, 0.0005, 0.025) * 0.6
    return clique + corpo

def chocalho(seg=0.6, n=7, f=(700, 1300)):
    out = np.zeros(int(SR * seg))
    for _ in range(n):
        ini = rng.uniform(0, seg - 0.1); g = osso(rng.uniform(*f)) * rng.uniform(0.4, 1)
        a = int(SR * ini); out[a:a + len(g)] += g[:len(out) - a]
    return out

def chiado_inseto(seg=0.5, taxa=38, f=(3000, 6500)):
    """estalidos rápidos de inseto (quelíceras)"""
    out = np.zeros(int(SR * seg)); p = 0.0
    while p < seg - 0.02:
        g = banda(ruido(0.012), *f) * env(int(SR * 0.012), 0.0003, 0.003)
        a = int(SR * p); out[a:a + len(g)] += g * rng.uniform(0.4, 1)
        p += rng.uniform(0.6, 1.4) / taxa
    am = 0.5 + 0.5 * np.sin(2 * np.pi * rng.uniform(5, 9) * t(seg) + rng.uniform(0, 6))
    return out * am

def sopro(seg, f_ini, f_fim, q=3.0, ataque=0.05, queda=None):
    """ruído com filtro passa-banda varrendo a frequência (assobio de vento / teleporte)"""
    x = ruido(seg); out = np.zeros_like(x); passo = 512
    fs = np.geomspace(f_ini, f_fim, len(x) // passo + 1)
    zi = None
    for i in range(0, len(x), passo):
        fc = fs[i // passo]; bw = fc / q
        sos = signal.butter(2, [max(30, fc - bw / 2), min(SR / 2 - 100, fc + bw / 2)], 'bandpass', fs=SR, output='sos')
        if zi is None: zi = np.zeros((sos.shape[0], 2))
        out[i:i + passo], zi = signal.sosfilt(sos, x[i:i + passo], zi=zi)
    n = len(out); e = np.minimum(1, np.arange(n) / (SR * ataque))
    e *= np.exp(-np.arange(n) / (SR * queda)) if queda else np.minimum(1, (n - np.arange(n)) / (SR * 0.08))
    return out * e

def batida_pedra(f=60, seg=0.6, peso=1.0):
    """impacto grave: seno com queda de tom + ruído grave de pedra"""
    x = t(seg); fq = f * (1 + 1.5 * np.exp(-x / 0.03))
    corpo = np.sin(2 * np.pi * np.cumsum(fq) / SR) * np.exp(-x / (0.18 * peso))
    pedra = passa_baixa(ruido(seg), 900) * env(len(x), 0.001, 0.09 * peso) * 0.8
    return corpo + pedra

def moagem(seg, f=400):
    """pedra raspando: ruído marrom com variação lenta"""
    br = np.cumsum(ruido(seg)); br -= passa_baixa(br, 2); br /= (np.abs(br).max() + 1e-9)
    br = passa_baixa(br, f)
    am = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * rng.uniform(2, 4) * t(seg)))
    return br * am

def fantasma(seg, f=220, vibrato=5.0):
    """zumbido oco: senos desafinados com vibrato + sopro"""
    x = t(seg); s = np.zeros_like(x)
    vib = 1 + 0.012 * np.sin(2 * np.pi * vibrato * x)
    for m, a in ((1, 1.0), (1.5, 0.45), (2.01, 0.35), (3.02, 0.15)):
        s += a * np.sin(2 * np.pi * np.cumsum(f * m * vib * (1 + rng.uniform(-0.006, 0.006))) / SR)
    s += 0.5 * banda(ruido(seg), f * 2, f * 6)
    return s

def envelope(s, ataque=0.05, soltura=0.15):
    n = len(s); e = np.ones(n)
    a = int(SR * ataque); r = int(SR * soltura)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r)
    return s * e


# ------------------------------------------------------------------ sons
def sons():
    S = {}
    # Esqueleto de Ametista: ossos + cristal
    S['skeleton_ambient'] = [mix(0.9, (0, chocalho(0.6, 6) * 0.8), (0.12, sino(rng.uniform(1300, 1700), 0.8, 0.35) * 0.35)) for _ in range(3)]
    S['skeleton_hurt'] = [mix(0.5, (0, chocalho(0.25, 4, (900, 1600))), (0.0, estalo_vidro(0.4, 8) * 0.6)) for _ in range(2)]
    S['skeleton_death'] = [mix(1.3, (0, estalo_vidro(0.7, 22) * 0.8), (0.05, chocalho(1.1, 16, (500, 1200))), (0.3, sino(880, 1.0, 0.6) * 0.3))]
    S['skeleton_shoot'] = [mix(0.6, (0, osso(300) * 0.6), (0.0, sopro(0.35, 2500, 600, 4, 0.005, 0.12) * 1.4), (0.02, sino(rng.uniform(2200, 2800), 0.4, 0.12) * 0.4)) for _ in range(2)]
    # Aranha de Cristal: chiado de inseto + cristal
    S['spider_ambient'] = [mix(0.9, (0, chiado_inseto(0.6, rng.uniform(30, 45))), (0.2, sino(rng.uniform(1900, 2400), 0.6, 0.2) * 0.25)) for _ in range(3)]
    S['spider_hurt'] = [mix(0.5, (0, chiado_inseto(0.3, 60, (2500, 5500)) * 1.2), (0.0, estalo_vidro(0.4, 6) * 0.5)) for _ in range(2)]
    S['spider_death'] = [mix(1.2, (0, chiado_inseto(0.7, 70, (2000, 5000)) * envelope(np.ones(int(SR * 0.7)), 0.0, 0.6)), (0.2, estalo_vidro(0.8, 24) * 0.8))]
    S['spider_bite'] = [mix(0.4, (0, banda(ruido(0.06), 800, 3000) * env(int(SR * 0.06), 0.0005, 0.015) * 1.4), (0.01, sino(rng.uniform(2600, 3200), 0.3, 0.06) * 0.5)) for _ in range(2)]
    S['spider_leap'] = [mix(0.5, (0, sopro(0.4, 500, 2600, 3, 0.02, 0.15)), (0.0, chiado_inseto(0.2, 80) * 0.5))]
    # Traça de Ametista: piados de vidro bem pequenos
    S['mite_ambient'] = [mix(0.5, *[(i * 0.07, sino(rng.uniform(4200, 5600), 0.12, 0.03, 0.4) * 0.5) for i in range(rng.integers(2, 5))]) for _ in range(3)]
    S['mite_hurt'] = [mix(0.3, (0, estalo_vidro(0.25, 5, 4000, 8000) * 0.7), (0, chiado_inseto(0.12, 90, (5000, 9000)) * 0.6))]
    S['mite_death'] = [mix(0.6, (0, estalo_vidro(0.5, 12, 3500, 8000)), (0.05, sino(3000, 0.4, 0.1) * 0.3))]
    # Sentinela Fantasma: zumbido oco + cristal
    S['sentinel_ambient'] = [envelope(fantasma(1.6, rng.uniform(190, 260)), 0.35, 0.6) * 0.45 for _ in range(3)]
    S['sentinel_hurt'] = [mix(0.6, (0, envelope(fantasma(0.45, 330, 11), 0.01, 0.3) * 0.5), (0, estalo_vidro(0.4, 8) * 0.5)) for _ in range(2)]
    S['sentinel_death'] = [mix(1.8, (0, envelope(fantasma(1.6, 260, 7) * np.linspace(1, 0.2, int(SR * 1.6)), 0.01, 0.8) * 0.5),
                               (0.1, sopro(1.4, 3000, 200, 3, 0.05, 0.6) * 0.6), (0.0, estalo_vidro(0.8, 18) * 0.6))]
    S['sentinel_blink'] = [mix(0.6, (0, sopro(0.45, 300, 5000, 4, 0.02, 0.18) * 1.2), (0.25, sino(1760, 0.4, 0.15) * 0.35))]
    S['sentinel_cast'] = [mix(1.0, *[(i * 0.06, sino(880 * 2 ** (i / 5), 0.7, 0.3) * 0.3) for i in range(6)],
                              (0.0, sopro(0.6, 800, 4000, 5, 0.2, 0.3) * 0.4))]
    # Guardião de Geodo: pedra pesada + cristal grave
    S['golem_ambient'] = [mix(1.6, (0, envelope(moagem(1.2, 300), 0.3, 0.5) * 0.7), (0.4, sino(rng.uniform(330, 440), 1.1, 0.6) * 0.35)) for _ in range(3)]
    S['golem_hurt'] = [mix(0.7, (0, batida_pedra(90, 0.5, 0.6) * 0.7), (0.0, estalo_vidro(0.5, 10, 1500, 5000) * 0.6)) for _ in range(2)]
    S['golem_death'] = [mix(2.4, (0, batida_pedra(45, 1.2, 1.6)), (0.15, envelope(moagem(1.4, 250), 0.05, 0.9) * 0.9),
                            (0.3, estalo_vidro(1.2, 30, 1200, 6000) * 0.8), (0.5, sino(220, 1.8, 0.9) * 0.4))]
    S['golem_step'] = [batida_pedra(rng.uniform(55, 75), 0.35, 0.45) * 0.8 for _ in range(3)]
    S['golem_smash'] = [mix(1.3, (0, batida_pedra(40, 1.0, 1.3) * 1.1), (0.0, estalo_vidro(0.9, 26, 1500, 7000) * 0.7), (0.0, passa_baixa(ruido(0.8), 400) * env(int(SR * 0.8), 0.002, 0.25) * 0.8))]
    return S


LEGENDAS = {
    'skeleton_ambient': ('Esqueleto de Ametista chacoalha', 'Amethyst Skeleton rattles'),
    'skeleton_hurt': ('Esqueleto de Ametista se fere', 'Amethyst Skeleton hurts'),
    'skeleton_death': ('Esqueleto de Ametista morre', 'Amethyst Skeleton dies'),
    'skeleton_shoot': ('Esqueleto de Ametista atira', 'Amethyst Skeleton shoots'),
    'spider_ambient': ('Aranha de Cristal chia', 'Crystal Spider hisses'),
    'spider_hurt': ('Aranha de Cristal se fere', 'Crystal Spider hurts'),
    'spider_death': ('Aranha de Cristal morre', 'Crystal Spider dies'),
    'spider_bite': ('Aranha de Cristal morde', 'Crystal Spider bites'),
    'spider_leap': ('Aranha de Cristal salta', 'Crystal Spider leaps'),
    'mite_ambient': ('Traça de Ametista tilinta', 'Amethyst Mite tinkles'),
    'mite_hurt': ('Traça de Ametista se fere', 'Amethyst Mite hurts'),
    'mite_death': ('Traça de Ametista morre', 'Amethyst Mite dies'),
    'sentinel_ambient': ('Sentinela Fantasma murmura', 'Phantom Sentinel murmurs'),
    'sentinel_hurt': ('Sentinela Fantasma se fere', 'Phantom Sentinel hurts'),
    'sentinel_death': ('Sentinela Fantasma se desfaz', 'Phantom Sentinel fades'),
    'sentinel_blink': ('Sentinela Fantasma se teleporta', 'Phantom Sentinel blinks'),
    'sentinel_cast': ('Sentinela Fantasma conjura', 'Phantom Sentinel casts'),
    'golem_ambient': ('Guardião de Geodo range', 'Geode Guardian grinds'),
    'golem_hurt': ('Guardião de Geodo se fere', 'Geode Guardian hurts'),
    'golem_death': ('Guardião de Geodo desmorona', 'Geode Guardian crumbles'),
    'golem_step': ('Passos pesados', 'Heavy footsteps'),
    'golem_smash': ('Guardião de Geodo martela', 'Geode Guardian smashes'),
}
DISTANCIA = {'golem_smash': 24, 'golem_death': 24, 'golem_step': 12}


def gravar_ogg(sinal, caminho):
    s = sinal / (np.abs(sinal).max() + 1e-9) * 0.89
    viva = np.nonzero(np.abs(s) > 0.003)[0]               # corta o silêncio do fim
    if len(viva): s = fade(s[:min(len(s), viva[-1] + int(SR * 0.03))], 0.04)
    s = np.concatenate([s, np.zeros(int(SR * 0.02))])
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f: wav = f.name
    from scipy.io import wavfile
    wavfile.write(wav, SR, (s * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-ac', '1', '-ar', str(SR), '-c:a', 'libvorbis', '-q:a', '5', caminho], check=True)
    os.remove(wav)


if __name__ == '__main__':
    os.makedirs(SAIDA, exist_ok=True)
    js_path = os.path.join(ASSETS, 'sounds.json')
    js = json.load(open(js_path, encoding='utf-8'))
    for nome, variantes in sons().items():
        arquivos = []
        for i, s in enumerate(variantes):
            arq = f'{nome}{i + 1}' if len(variantes) > 1 else nome
            gravar_ogg(s, os.path.join(SAIDA, arq + '.ogg'))
            arquivos.append({'name': 'amethystguardian:criaturas/' + arq, 'attenuation_distance': DISTANCIA.get(nome, 16)})
        js[nome] = {'subtitle': 'subtitles.amethystguardian.' + nome, 'sounds': arquivos}
    json.dump(js, open(js_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    # legendas (pt_br e en_us; as outras línguas ficam em tools/dados/traducoes)
    for lingua, i in (('pt_br', 0), ('en_us', 1)):
        p = os.path.join(ASSETS, 'lang', lingua + '.json'); d = json.load(open(p, encoding='utf-8'))
        for nome, leg in LEGENDAS.items(): d['subtitles.amethystguardian.' + nome] = leg[i]
        json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2); open(p, 'a').write('\n')
    print(len(LEGENDAS), 'sons gerados em', SAIDA)
