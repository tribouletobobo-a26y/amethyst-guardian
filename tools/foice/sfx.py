# Sons da Foice de Ametista, sintetizados (numpy -> wav -> ogg vorbis). Rode: python3 sfx.py <pasta de saída>
import numpy as np, wave, subprocess, sys, os
SR = 44100
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/scythe_sfx'; os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)
def T(d): return np.arange(int(SR * d)) / SR
def env(t, a, d): return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)
def lp(x, k):                       # passa-baixa simples (média exponencial)
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x): acc += k * (v - acc); y[i] = acc
    return y
def bp_noise(n, f0, f1):            # ruído com banda que varre de f0 a f1 (via FFT por blocos)
    out = np.zeros(n); blk = 2048
    for s in range(0, n, blk // 2):
        seg = rng.standard_normal(blk) * np.hanning(blk)
        f = f0 + (f1 - f0) * min(1, s / n)
        F = np.fft.rfft(seg); fr = np.fft.rfftfreq(blk, 1 / SR)
        F *= np.exp(-((fr - f) / (f * 0.5 + 60)) ** 2)
        seg = np.fft.irfft(F)
        e = min(n, s + blk); out[s:e] += seg[:e - s]
    return out
def chime(t, f, d, partials=((1, 1), (2.76, 0.4), (5.4, 0.2), (8.93, 0.08))):
    return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / (d / (1 + m * 0.4))) for m, a in partials)
def save(name, x):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
    w = os.path.join(OUT, name + '.wav')
    with wave.open(w, 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype(np.int16).tobytes())
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-c:a', 'libvorbis', '-q:a', '5', os.path.join(OUT, name + '.ogg')], check=True)
    os.remove(w)

# corte: sopro que varre do grave ao agudo + tilintar de cristal no fim
t = T(0.55); x = bp_noise(len(t), 350, 2600) * np.sin(np.pi * np.clip(t / 0.4, 0, 1)) ** 2 * 1.2
x += 0.35 * chime(np.maximum(0, t - 0.18), 1760, 0.25) * (t > 0.18)
save('scythe_swing', x)
# giro: dois sopros encadeados, cada vez mais agudos, com brilho cristalino
t = T(1.3); x = np.zeros(len(t))
for i, t0 in enumerate((0.0, 0.42, 0.8)):
    n = int(SR * 0.5); s = int(SR * t0); seg = bp_noise(n, 300 + i * 200, 2200 + i * 500) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    x[s:s + n] += seg[:len(x) - s]
x += 0.18 * np.sin(2 * np.pi * (880 + 300 * t) * t) * np.sin(np.pi * t / 1.3)
save('scythe_spin', x)
# zumbido: acorde de ametista com batimento lento (ambiente da foice)
t = T(1.8); x = sum(a * np.sin(2 * np.pi * f * t) * (1 + 0.3 * np.sin(2 * np.pi * b * t)) for f, a, b in ((523.3, 1, 1.3), (659.3, 0.7, 1.7), (784, 0.5, 2.1), (1046.5, 0.25, 0.9)))
x *= np.sin(np.pi * t / 1.8) ** 1.5
save('scythe_hum', x * 0.6)
# impacto: baque grave + estalo cristalino + estilhaços
t = T(1.1); x = np.sin(2 * np.pi * (70 - 30 * t) * t) * env(t, 0.005, 0.18) * 1.4
x += lp(rng.standard_normal(len(t)), 0.35) * env(t, 0.002, 0.06)
for k in range(9):
    t0 = 0.03 + rng.random() * 0.4; f = 1400 + rng.random() * 2600
    x += 0.25 * chime(np.maximum(0, t - t0), f, 0.12) * (t > t0)
save('scythe_impact', x)
# ressonância: sino grave de cristal com harmônicos (rugido / cravar a foice)
t = T(2.6); x = chime(t, 196, 1.8, ((1, 1), (2.0, 0.6), (2.76, 0.5), (4.1, 0.3), (5.4, 0.2), (6.8, 0.1)))
x *= (1 + 0.25 * np.sin(2 * np.pi * 4.5 * t)); x += 0.3 * chime(t, 392, 1.2)
save('scythe_resonance', x)
# montagem: tilintares subindo de tom e um "ping" final
t = T(1.6); x = np.zeros(len(t))
for i in range(9):
    t0 = i * 0.11 + rng.random() * 0.03; x += 0.5 * chime(np.maximum(0, t - t0), 700 * 2 ** (i / 8), 0.18) * (t > t0)
x += 1.2 * chime(np.maximum(0, t - 1.05), 1568, 0.6) * (t > 1.05)
save('scythe_assemble', x)
# quebra: vidro estilhaçando + cacos caindo
t = T(1.8); x = lp(rng.standard_normal(len(t)), 0.6) * env(t, 0.002, 0.15) * 0.9
for k in range(22):
    t0 = 0.02 + (rng.random() ** 1.6) * 1.3; f = 1200 + rng.random() * 3800
    x += 0.3 * chime(np.maximum(0, t - t0), f, 0.08 + rng.random() * 0.1) * (t > t0)
x += 0.6 * np.sin(2 * np.pi * (110 - 40 * t) * t) * env(t, 0.003, 0.25)
save('scythe_break', x)
print('ok')
