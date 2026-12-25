"""Sonidos nuevos de la Parte 5 (sintéticos): pulso de suspense en Re menor con piano grave, lupa, tic-tac, sirena lejana, sello de expediente."""
import numpy as np, wave, os
SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "descargas", "nina5_sfx"); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(55)
def save(n, x, peak=.9):
    x = x / (np.max(np.abs(x)) + 1e-9) * peak
    with wave.open(os.path.join(OUT, n + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
def lp(x, k): return np.convolve(x, np.ones(max(1, k)) / max(1, k), mode="same")
dur = 80; n = int(dur * SR); t = np.arange(n) / SR; m = np.zeros(n)
# pad grave continuo (Re menor -> Sib -> Fa -> La)
bajos = [73.4, 58.3, 87.3, 55.0]
for k in range(int(dur / 4) + 1):
    a = int(k * 4 * SR); L = min(int(4.4 * SR), n - a)
    if L <= 0: break
    tt = np.arange(L) / SR; env = np.minimum(1, tt / .6) * np.minimum(1, (4.4 - tt) / .8)
    f = bajos[k % 4]
    m[a:a + L] += env * (np.sin(2*np.pi*f*tt) + .5*np.sin(2*np.pi*1.5*f*tt) + .3*np.sin(2*np.pi*2*f*tt)) * .35
# pulso tipo latido-reloj cada 0.5 s (tempo 120)
for k in range(int(dur / .5)):
    a = int(k * .5 * SR); L = min(int(.18 * SR), n - a)
    if L <= 0: break
    tt = np.arange(L) / SR; m[a:a + L] += np.sin(2*np.pi*55*tt) * np.exp(-tt * 22) * (.6 if k % 2 == 0 else .35)
# notas de piano agudas sueltas
mel = [587.3, 698.5, 659.3, 554.4, 587.3, 523.3, 466.2, 440.0]
for k in range(int(dur / 2)):
    a = int((k * 2 + 1) * SR); L = min(int(1.8 * SR), n - a)
    if L <= 0: break
    tt = np.arange(L) / SR; f = mel[k % len(mel)]
    m[a:a + L] += (np.sin(2*np.pi*f*tt) + .3*np.sin(2*np.pi*2*f*tt)) * np.exp(-tt * 3) * .18
save("musica", lp(m, 2), .55)
l = int(.9 * SR); tt = np.arange(l) / SR
save("lupa", np.sin(2*np.pi*(400 + 1400*tt)*tt) * np.exp(-tt * 3) * .5 + lp(rng.standard_normal(l), 6) * np.exp(-tt * 6) * .3)
l = int(.12 * SR); tt = np.arange(l) / SR
save("tic", np.sin(2*np.pi*2600*tt) * np.exp(-tt * 90) + lp(rng.standard_normal(l), 2) * np.exp(-tt * 120) * .5)
l = int(3.0 * SR); tt = np.arange(l) / SR
sir = np.sin(2*np.pi*np.cumsum(700 + 250*np.sin(2*np.pi*.8*tt)) / SR); save("sirena", lp(sir, 8) * np.minimum(1, tt / .8) * np.minimum(1, (3 - tt) / .8))
l = int(.4 * SR); tt = np.arange(l) / SR
save("sello", lp(rng.standard_normal(l), 4) * np.exp(-tt * 30) + np.sin(2*np.pi*90*tt) * np.exp(-tt * 18))
print("ok")
