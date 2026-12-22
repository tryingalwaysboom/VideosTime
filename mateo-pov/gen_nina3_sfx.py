"""Sonidos nuevos de la Parte 3 (sintéticos): música de tensión con reloj, cremallera, rotulador, sello."""
import numpy as np, wave, os
SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "descargas", "nina3_sfx"); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(31)
def save(n, x, peak=.9):
    x = x / (np.max(np.abs(x)) + 1e-9) * peak
    with wave.open(os.path.join(OUT, n + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
def lp(x, k): return np.convolve(x, np.ones(max(1, k)) / max(1, k), mode="same")
def piano(f, d, v=1.0):
    t = np.arange(int(d * SR)) / SR
    x = sum(np.sin(2*np.pi*f*h*t) * a * np.exp(-t * (1.5 + h)) for h, a in ((1, 1), (2, .4), (3, .2), (4, .1)))
    return x * v * np.minimum(1, t / .005)
dur = 90; n = int(dur * SR); t = np.arange(n) / SR
m = .25 * np.sin(2*np.pi*55*t) * (.7 + .3 * np.sin(2*np.pi*.1*t)) + .12 * np.sin(2*np.pi*82.4*t) * (.5 + .5 * np.sin(2*np.pi*.07*t))
for k in range(int(dur / .5)):                       # reloj
    a = int(k * .5 * SR); l = int(.02 * SR); tt = np.arange(l) / SR
    m[a:a + l] += (.35 if k % 2 else .22) * np.sin(2*np.pi*(2400 if k % 2 else 1800)*tt) * np.exp(-tt * 300)
notas = [220.0, 207.7, 196.0, 174.6, 164.8, 174.6, 196.0, 207.7]
for k in range(int(dur / 2)):
    a = int(k * 2 * SR); x = piano(notas[k % 8], 3.0, .55); m[a:a + len(x)] += x[: n - a]
save("musica", m, .55)
# cremallera
l = int(.7 * SR); x = np.zeros(l)
for i in range(70):
    a = int(i / 70 * (l - 400)); x[a:a + 300] += rng.uniform(-1, 1, 300) * np.exp(-np.arange(300) / 40)
save("cremallera", lp(x, 2))
# rotulador (chirrido)
l = int(.6 * SR); tt = np.arange(l) / SR
save("rotulador", (lp(rng.standard_normal(l), 3) * (.6 + .4 * np.sin(2*np.pi*14*tt)) + .2 * np.sin(2*np.pi*900*tt)) * np.minimum(1, tt / .05) * np.exp(-tt * 2))
# sello
l = int(.5 * SR); tt = np.arange(l) / SR
save("sello", np.sin(2*np.pi*70*tt) * np.exp(-tt * 18) + .5 * lp(rng.standard_normal(l), 6) * np.exp(-tt * 40))
print("ok")
