"""Sonidos nuevos de la Parte 6 (sintéticos): piano en Do mayor que va creciendo con cuerdas (tierno y triste), murmullo de patio, notificaciones en cascada, tono de llamada."""
import numpy as np, wave, os
SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "descargas", "nina6_sfx"); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(66)
def save(n, x, peak=.9):
    x = x / (np.max(np.abs(x)) + 1e-9) * peak
    with wave.open(os.path.join(OUT, n + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
def lp(x, k): return np.convolve(x, np.ones(max(1, k)) / max(1, k), mode="same")
def piano(f, L, dec=2.2):
    t = np.arange(L) / SR; return (np.sin(2*np.pi*f*t) + .45*np.sin(2*np.pi*2*f*t) + .2*np.sin(2*np.pi*3*f*t)) * np.exp(-t * dec) * np.minimum(1, t / .005)
dur = 80; n = int(dur * SR); m = np.zeros(n)
prog = [(130.8, 164.8, 196.0), (110.0, 130.8, 164.8), (87.3, 110.0, 130.8), (98.0, 123.5, 146.8)]   # C Am F G
arp = [0, 1, 2, 1]
for k in range(int(dur / .5)):
    a = int(k * .5 * SR); L = min(int(1.6 * SR), n - a)
    if L <= 0: break
    ch = prog[(k // 8) % 4]; f = ch[arp[k % 4]] * 2
    m[a:a + L] += piano(f, L) * .35
    if k % 8 == 0: m[a:a + L] += piano(ch[0], L, 1.2) * .5
mel = [659.3, 587.3, 523.3, 587.3, 659.3, 659.3, 783.9, 659.3]
for k in range(int(dur / 2)):
    a = int((k * 2 + 1) * SR); L = min(int(1.8 * SR), n - a)
    if L > 0: m[a:a + L] += piano(mel[k % 8], L, 2.8) * .22
t = np.arange(n) / SR; cuerdas = np.zeros(n)
for k in range(int(dur / 4)):
    a = int(k * 4 * SR); L = min(int(4.4 * SR), n - a); tt = np.arange(L) / SR
    env = np.minimum(1, tt / 1.0) * np.minimum(1, (4.4 - tt) / 1.0)
    for f in prog[k % 4]: cuerdas[a:a + L] += env * np.sin(2*np.pi*f*2*(1 + .003*np.sin(2*np.pi*5*tt))*tt) * .18
cuerdas *= np.clip((t - 30) / 10, 0, 1)            # las cuerdas entran en la segunda mitad
save("musica", lp(m + cuerdas, 2), .55)
l = int(4 * SR); x = lp(rng.standard_normal(l), 40) * (.6 + .4 * np.sin(2*np.pi*.7*np.arange(l)/SR))
for k in range(10):
    a = rng.integers(0, l - SR // 2); tt = np.arange(SR // 3) / SR; x[a:a + len(tt)] += np.sin(2*np.pi*(500 + 300*rng.random())*tt) * np.exp(-tt*12) * .3
save("patio", x, .5)
l = int(2.2 * SR); x = np.zeros(l)
for k in range(14):
    a = int(k * .14 * SR); tt = np.arange(int(.12 * SR)) / SR
    if a + len(tt) < l: x[a:a + len(tt)] += np.sin(2*np.pi*(1400 + 80*(k % 3))*tt) * np.exp(-tt*30)
save("notis", x)
l = int(2.4 * SR); tt = np.arange(l) / SR
save("tono", (np.sin(2*np.pi*425*tt)) * ((tt % 1.2) < .5) * .7)
print("ok")
