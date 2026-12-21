"""Sonidos nuevos de la Parte 2 (sintéticos): música de caja de música en Re menor, lluvia de coche, puerta, carrera, papel arrugado, 'lag'."""
import numpy as np, wave, os
SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "descargas", "nina2_sfx"); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(23)
def save(n, x, peak=.9):
    x = x / (np.max(np.abs(x)) + 1e-9) * peak
    with wave.open(os.path.join(OUT, n + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
def lp(x, k): return np.convolve(x, np.ones(max(1, k)) / max(1, k), mode="same")
def campana(f, d, v=1.0):
    t = np.arange(int(d * SR)) / SR
    x = np.sin(2*np.pi*f*t) + .5*np.sin(2*np.pi*f*2.01*t)*np.exp(-t*3) + .25*np.sin(2*np.pi*f*3.98*t)*np.exp(-t*6)
    return x * np.exp(-t * 2.2) * v * np.minimum(1, t / .004)
def musica(dur=90):
    n = int(dur * SR); m = np.zeros(n)
    mel = [587.3, 523.3, 440.0, 466.2, 440.0, 392.0, 349.2, 440.0, 293.7, 349.2, 392.0, 440.0, 466.2, 440.0, 392.0, 329.6]
    bas = [146.8, 116.5, 130.8, 110.0]
    t0 = 0.0; k = 0
    while t0 < dur - 3:
        s = int(t0 * SR); x = campana(mel[k % 16], 2.2, .7 + .2 * (k % 3 == 0)); m[s:s + len(x)] += x[: n - s]
        if k % 4 == 0:
            t = np.arange(int(3.4 * SR)) / SR; b = np.sin(2*np.pi*bas[(k // 4) % 4]*t) * np.minimum(1, t / .3) * np.exp(-t * .6) * .55
            m[s:s + len(b)] += b[: n - s]
        t0 += .75; k += 1
    m += np.roll(m, int(.33 * SR)) * .25
    return m
save("musica", musica(), .55)
# lluvia de coche (ruido filtrado con gotas)
n = int(20 * SR); x = lp(rng.standard_normal(n), 6) * .3
for _ in range(900):
    a = int(rng.random() * (n - 800)); x[a:a + 400] += rng.uniform(-1, 1, 400) * np.exp(-np.arange(400) / 60) * rng.uniform(.2, .8)
save("lluvia", x, .6)
# portazo
n = int(.8 * SR); t = np.arange(n) / SR
save("puerta", np.sin(2*np.pi*90*t)*np.exp(-t*9) + .6*lp(rng.standard_normal(n), 8)*np.exp(-t*25) + .3*np.sin(2*np.pi*180*t)*np.exp(-t*14))
# pasos corriendo (8 pasos)
n = int(1.6 * SR); x = np.zeros(n)
for i in range(8):
    a = int(i * .18 * SR); l = int(.06 * SR); tt = np.arange(l) / SR
    x[a:a + l] += (np.sin(2*np.pi*120*tt) + .5 * rng.standard_normal(l)) * np.exp(-tt * 60) * (.6 + .4 * (i % 2))
save("pasos", x)
# papel arrugado
n = int(.7 * SR); x = np.zeros(n)
for _ in range(120):
    a = int(rng.random() * (n - 300)); x[a:a + 200] += rng.uniform(-1, 1, 200) * np.exp(-np.arange(200) / 25) * rng.uniform(.3, 1)
save("arruga", lp(x, 2))
# 'lag': clic + zumbido digital que se corta
n = int(.9 * SR); t = np.arange(n) / SR
x = .5 * np.sign(np.sin(2*np.pi*60*t)) * (t < .85) * .3 + np.sin(2*np.pi*1000*t) * (t < .03)
save("lag", x, .5)
# golpe de revelación (impacto grave con cola)
n = int(2.0 * SR); t = np.arange(n) / SR
save("impacto", np.sin(2*np.pi*48*t*(1 + .5*np.exp(-t*4))) * np.exp(-t * 2.4) + .3 * lp(rng.standard_normal(n), 20) * np.exp(-t * 8))
print("ok", sorted(os.listdir(OUT)))
