import numpy as np, wave, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); WK = sys.argv[1]
T = json.load(open(os.path.join(HERE, 'tiempos.json'))); SR = 44100; END = T['end']; N = int(END * SR)
rng = np.random.default_rng(7)
def env(n, a=0.005, d=0.3):
    t = np.arange(n) / SR; return np.minimum(t / a, 1) * np.exp(-t / d)
def pluck(f, dur=1.4, d=0.45):
    n = int(dur * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.15) + 0.12 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / 0.06)
    return y * env(n, 0.004, d)
def add(buf, y, t, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= len(buf): return
    y = y[:len(buf) - i]; buf[i:i + len(y)] += y * g
def nf(n): return 261.63 * 2 ** (n / 12)
# ---- música: marimba suave, 92 bpm
mus = np.zeros(N); beat = 60 / 92
prog = [(0, [0, 4, 7]), (-3, [-3, 0, 4]), (-7, [-7, -3, 0]), (-5, [-5, -1, 2])]   # C Am F G
pat = [0, 2, 1, 2, 0, 2, 1, 2]
b = 0; tt = 0.0
while tt < END:
    root, ch = prog[(b // 8) % 4]
    if b % 8 == 0: add(mus, pluck(nf(root - 12), 2.4, 0.9), tt, 0.5)
    add(mus, pluck(nf(ch[pat[b % 8]] + (12 if b % 8 in (3, 7) else 0)), 1.2, 0.4), tt, 0.33)
    if b % 4 == 2: add(mus, pluck(nf(ch[2] + 12), 1.0, 0.3), tt + beat / 4, 0.16)
    b += 1; tt += beat / 2
fade = np.ones(N); k = int(1.2 * SR); fade[-k:] = np.linspace(1, 0.0, k) ** 1.5; mus *= fade
# ---- efectos
sfx = np.zeros(N)
def popf(f0=520, f1=900, dur=0.09):
    n = int(dur * SR); t = np.arange(n) / SR; f = np.linspace(f0, f1, n)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.hanning(n)
def whoosh(dur=0.34):
    n = int(dur * SR); x = rng.standard_normal(n); y = np.zeros(n); a = 0.0
    for i in range(n):
        c = 0.04 + 0.25 * np.sin(np.pi * i / n) ** 2; a += c * (x[i] - a); y[i] = a
    return y * np.hanning(n) * 2.2
def ding(f=1318, dur=0.9):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.5 * t) + 0.25 * np.sin(2 * np.pi * f * 2 * t)) * env(n, 0.003, 0.25)
def buzz(dur=0.16):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.sign(np.sin(2 * np.pi * 150 * t)) * 0.5 * np.hanning(n) + whoosh(dur)[:n] * 0.5
def thump(dur=0.22):
    n = int(dur * SR); t = np.arange(n) / SR; f = 140 * np.exp(-t * 14) + 50
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.07)
def creak(dur=0.45):
    n = int(dur * SR); t = np.arange(n) / SR; f = 300 + 160 * t / dur + 20 * np.sin(2 * np.pi * 9 * t)
    y = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.25 + rng.standard_normal(n) * 0.05
    a = 0.0; o = np.zeros(n)
    for i in range(n): a += 0.18 * (y[i] - a); o[i] = a
    return o * np.hanning(n) * 1.6
P, WH, DG, BZ = 0.5, 0.5, 0.32, 0.4
for key in ('L04', 'L06', 'L07', 'L08', 'L10', 'L11', 'L13', 'cierre'): add(sfx, whoosh(), T[key] - 0.04, WH)
add(sfx, creak(), T['abrir'], 0.55); add(sfx, thump(), T['abrir'] + 0.4, 0.5)
for key, dt in (('pesado', -0.5), ('vigila', -0.6), ('medido', -0.15), ('n51', -0.2), ('bebes', -0.4), ('L04', 0.5), ('L05', 1.2), ('salia', 0), ('base', -0.2),
                ('juguete', -0.3), ('rendian', -0.1), ('persona', 0), ('oxi', -0.15), ('miedo', -0.5), ('dile', 0), ('llora', -0.15), ('rompe', -0.15), ('vet', -0.6), ('rompe', 1.2), ('cierre', 0)):
    add(sfx, popf(), T[key] + dt, P)
for key, dt in (('pesado', 0.25), ('vigila', 0.3), ('noserv', -0.1)): add(sfx, buzz(), T[key] + dt, BZ)
add(sfx, buzz(), T['L11'] + 1.6, BZ)
add(sfx, popf(300, 700, 0.3), T['L07'] + 0.45, 0.5)
for key, dt in (('L03', 0.1), ('persona', 0.15), ('contigo', 0.2), ('volver', -0.5), ('cierre', 1.9)):
    add(sfx, ding(1318), T[key] + dt, DG); add(sfx, ding(1760), T[key] + dt + 0.12, DG * 0.8)
add(sfx, creak(), T['salir'], 0.5)
n = int(2.2 * SR); t = np.arange(n) / SR                       # subida de la oxitocina
add(sfx, np.sin(2 * np.pi * np.cumsum(np.linspace(300, 760, n)) / SR) * np.hanning(n), T['sube'] - 0.3, 0.14)
# ---- voz
w = wave.open(os.path.join(WK, 'voz_fin.wav')); v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
voz = np.zeros(N); voz[:min(N, len(v))] = v[:N]
voz *= 0.095 / (np.sqrt((voz[np.abs(voz) > 0.01] ** 2).mean()) + 1e-9)        # RMS de voz fijo
def rms(x): return np.sqrt((x ** 2).mean()) + 1e-9
mus *= 0.0105 / rms(mus)                                   # música ~19 dB bajo la voz
sfx *= 0.5 * 0.095
mixm = voz + mus + sfx
pk = np.abs(mixm).max(); mixm *= min(1.0, 0.94 / pk)
print('pico voz', np.abs(voz).max().round(2), 'pico sfx', np.abs(sfx).max().round(3), 'rms mus', rms(mus).round(4))
st = np.stack([mixm, mixm], 1)
ww = wave.open(os.path.join(WK, 'mix.wav'), 'w'); ww.setnchannels(2); ww.setsampwidth(2); ww.setframerate(SR); ww.writeframes((st * 32767).astype(np.int16).tobytes())
