"""Sonidos propios de la serie de la niña (todo sintético): colchón de piano triste, glitch, parón de cinta, estática, latido, página."""
import numpy as np, wave, os
SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "descargas", "nina_sfx"); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(11)
def save(n, x, peak=.9):
    x = x / (np.max(np.abs(x)) + 1e-9) * peak
    with wave.open(os.path.join(OUT, n + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
def env(n, a=.01, r=.2):
    e = np.ones(n); na, nr = int(a * SR), int(r * SR); e[:na] = np.linspace(0, 1, na); e[-nr:] = np.linspace(1, 0, nr); return e
def lp(x, k):
    k = max(1, k); return np.convolve(x, np.ones(k) / k, mode="same")
# colchón: acordes lentos Am - F - C - G, notas de piano suaves (sinus + armónicos, decaimiento largo)
def nota(f, d, v=1.0):
    t = np.arange(int(d * SR)) / SR; x = sum(a * np.sin(2 * np.pi * f * h * t) for h, a in ((1, 1), (2, .4), (3, .15), (4, .06)))
    return x * np.exp(-t * 1.1) * v * np.minimum(1, t / .01)
def musica(dur=100):
    n = int(dur * SR); m = np.zeros(n)
    prog = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (261.6, 329.6, 392.0), (196.0, 246.9, 293.7)]
    t0 = 0.0; k = 0
    while t0 < dur - 3:
        ch = prog[k % 4]
        for j, f in enumerate(ch):
            for rep in range(2):
                s = int((t0 + j * .5 + rep * 2.0) * SR); x = nota(f, 3.0, .8)
                if s < n: m[s:s + len(x)] += x[: n - s]
        s = int(t0 * SR); x = nota(ch[0] / 2, 4.0, .9); m[s:s + len(x)] += x[: n - s]
        t0 += 4.0; k += 1
    for d_ in (.23, .41): m += np.roll(m, int(d_ * SR)) * .3
    return m
save("musica", musica(), .6)
# glitch digital: ráfaga de ruido troceado + tono roto
n = int(.55 * SR); t = np.arange(n) / SR; g = np.zeros(n)
for i in range(14):
    a = int(rng.random() * n * .85); l = int(rng.uniform(.012, .05) * SR); g[a:a + l] += rng.uniform(-1, 1, l) * rng.uniform(.4, 1)
g += .5 * np.sign(np.sin(2 * np.pi * (180 + 900 * np.sin(t * 40)) * t)) * (rng.random(n) > .4)
g = np.round(g * 6) / 6; save("glitch", g * env(n, .002, .05))
# parón de cinta: tono que cae
n = int(1.0 * SR); t = np.arange(n) / SR; f = 380 * np.exp(-t * 4.2); ph = 2 * np.pi * np.cumsum(f) / SR
x = np.sin(ph) + .4 * np.sin(2 * ph) + .2 * rng.standard_normal(n) * np.exp(-t * 3); save("tapestop", x * np.exp(-t * 2.2))
# estática / nieve
n = int(.7 * SR); x = rng.standard_normal(n); x = x - lp(x, 4); save("estatica", x * env(n, .003, .12))
# latido grave
def lat(n_=int(.45 * SR)):
    t = np.arange(n_) / SR; return np.sin(2 * np.pi * 52 * t) * np.exp(-t * 14) + .5 * np.sin(2 * np.pi * 38 * t) * np.exp(-t * 9)
n = int(1.4 * SR); x = np.zeros(n); x[:int(.45 * SR)] += lat(); x[int(.28 * SR):int(.28 * SR) + int(.45 * SR)] += .7 * lat(); save("latido", x)
# golpe sordo (impacto)
n = int(.9 * SR); t = np.arange(n) / SR; save("golpe", (np.sin(2 * np.pi * 70 * np.exp(-t * 3) * t * 2) * np.exp(-t * 6) + .2 * lp(rng.standard_normal(n), 30) * np.exp(-t * 12)))
# pasar páginas
n = int(.35 * SR); x = lp(rng.standard_normal(n), 3) - lp(rng.standard_normal(n), 40); save("pagina", x * np.exp(-np.arange(n) / SR * 11) * np.minimum(1, np.arange(n) / SR / .01))
# silencio corto con 'zumbido' justo antes del giro (sube y se corta)
n = int(1.0 * SR); t = np.arange(n) / SR; save("zumbido", np.sin(2 * np.pi * 110 * t) * np.minimum(1, t / .8) * (t < .97), .5)
print("ok", os.listdir(OUT))
