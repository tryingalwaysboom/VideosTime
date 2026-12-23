"""Sonidos nuevos de la Parte 4 (sintéticos): música de cuerdas tristes en La menor, spray, sobre por la ranura, aviso de móvil, latido doble."""
import numpy as np, wave, os
SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "descargas", "nina4_sfx"); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(44)
def save(n, x, peak=.9):
    x = x / (np.max(np.abs(x)) + 1e-9) * peak
    with wave.open(os.path.join(OUT, n + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
def lp(x, k): return np.convolve(x, np.ones(max(1, k)) / max(1, k), mode="same")
dur = 80; n = int(dur * SR); t = np.arange(n) / SR; m = np.zeros(n)
acordes = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7), (164.8, 207.7, 246.9)]
for k in range(int(dur / 4) + 1):
    a = int(k * 4 * SR); L = min(int(4.6 * SR), n - a)
    if L <= 0: break
    tt = np.arange(L) / SR; env = np.minimum(1, tt / 1.2) * np.minimum(1, (4.6 - tt) / 1.0)
    for f in acordes[k % 4]:
        vib = 1 + .003 * np.sin(2 * np.pi * 5 * tt)
        m[a:a + L] += env * (np.sin(2*np.pi*f*vib*tt) + .4*np.sin(2*np.pi*2*f*vib*tt) + .2*np.sin(2*np.pi*3*f*vib*tt)) * .3
    for j, f in enumerate((659.3, 587.3, 523.3)):
        b = a + int((1 + j * 1.0) * SR); l2 = min(int(1.6 * SR), n - b)
        if l2 > 0: t2 = np.arange(l2) / SR; m[b:b + l2] += np.sin(2*np.pi*f*t2) * np.exp(-t2 * 2.5) * .25
save("musica", lp(m, 3), .55)
l = int(1.2 * SR); tt = np.arange(l) / SR
save("spray", lp(rng.standard_normal(l), 2) * (np.minimum(1, tt / .05)) * (tt < 1.0) * (.7 + .3 * np.sin(2*np.pi*3*tt)))
l = int(.8 * SR); x = lp(rng.standard_normal(l), 10) * np.exp(-np.arange(l) / SR * 3); x[int(.6 * SR):int(.62 * SR)] += .8
save("sobre", x)
l = int(.5 * SR); tt = np.arange(l) / SR
save("aviso", (np.sin(2*np.pi*1320*tt) * (tt < .12) + np.sin(2*np.pi*990*tt) * ((tt > .15) & (tt < .3))) * np.exp(-tt * 4))
print("ok")
