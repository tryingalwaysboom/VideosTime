"""Story CTA tierna para avisar de la Parte 4 de La lista del hospital (sin enseñar escenas)."""
import math, subprocess, random
from PIL import Image, ImageDraw, ImageFilter
import render_hosp4 as V
W, H, FPS, DUR = 1080, 1920, 30, 11
font, text, ease, clamp = V.font, V.text, V.ease, V.clamp
def pop(T, t0, d=.35):
    u = clamp((T - t0) / d)
    return 0 if u <= 0 else (u + .25 * math.sin(u * math.pi) if u < 1 else 1)
# fondo: cielo de atardecer rosado con estrellitas (nuevo, no sale en el episodio)
bg = Image.new("RGBA", (W, H))
d = ImageDraw.Draw(bg)
for y in range(H):
    u = y / H; c = (int(255 - 70 * u), int(214 - 90 * u), int(226 - 40 * u))
    d.line((0, y, W, y), fill=c)
rnd = random.Random(5); STARS = [(rnd.uniform(40, W - 40), rnd.uniform(60, 1100), rnd.uniform(3, 8), rnd.uniform(0, 6)) for _ in range(40)]
LINEAS = [("HOLA", True), ("VIVE", True), ("FUERTE", True), ("?", False)]
def frame(T):
    c = bg.copy(); d = ImageDraw.Draw(c)
    for x, y, r, ph in STARS:
        a = .5 + .5 * math.sin(T * 2 + ph); d.ellipse((x - r * a, y - r * a, x + r * a, y + r * a), fill=(255, 250, 235))
    # hoja de libreta que entra flotando
    k = ease(clamp(T / .6)); fy = 6 * math.sin(T * 1.6)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = 220, 450 + 300 * (1 - k) + fy, 860, 1170 + 300 * (1 - k) + fy
    dl.rounded_rectangle((x0 + 14, y0 + 18, x1 + 14, y1 + 18), 26, fill=(120, 60, 90, 60))
    dl.rounded_rectangle((x0, y0, x1, y1), 26, fill=(255, 253, 246))
    for i in range(7): dl.line((x0 + 30, y0 + 150 + i * 88, x1 - 30, y0 + 150 + i * 88), fill=(200, 220, 240), width=3)
    dl.line((x0 + 90, y0 + 20, x0 + 90, y1 - 20), fill=(250, 170, 180), width=3)
    dl.text(((x0 + x1) / 2, y0 + 80), "mi lista", font=font(V.F_ESC, 64), fill=(220, 90, 120), anchor="mm")
    for i, (w, ok) in enumerate(LINEAS):
        t0 = .8 + i * .55; kk = pop(T, t0)
        if kk <= 0: continue
        yy = y0 + 215 + i * 132
        if ok:
            dl.text((x0 + 130, yy), w, font=font(V.F_ESC, int(78 * kk)), fill=(60, 70, 120), anchor="lm")
            cx_, r = x1 - 70, 26 * kk
            dl.line([(cx_ - r, yy), (cx_ - r * .3, yy + r * .7), (cx_ + r, yy - r * .8)], fill=(90, 190, 130), width=max(3, int(12 * kk)), joint="curve")
        else:
            blink = (T * 2) % 1 < .6
            if blink: dl.text((x0 + 130, yy), "?", font=font(V.F_BAL, int(90 * kk)), fill=(230, 120, 150), anchor="lm")
    rot = -4 + 1.5 * math.sin(T * 1.2)
    lay = lay.rotate(rot, center=(W / 2, (y0 + y1) / 2), resample=Image.BICUBIC)
    c.alpha_composite(lay)
    d = ImageDraw.Draw(c)
    # corazoncitos que suben
    for i in range(6):
        ph = (T * .25 + i / 6) % 1
        V.corazon(d, 160 + i * 150 + 30 * math.sin(T + i), 1500 - ph * 1100, 16 * (1 - ph) + 6, (255, 255, 255))
    # textos
    k1 = pop(T, .3, .4)
    if k1 > 0: text(d, (540, 330), "PARTE 4", int(120 * k1), (255, 255, 255), stroke=9)
    k2 = pop(T, 3.0, .4)
    if k2 > 0 and T < 5.2:
        text(d, (540, 1420), "¿qué pasó cuando", int(70 * k2), (255, 255, 255), "mm", V.F_BAL, stroke=8)
        text(d, (540, 1510), "por fin entró? 🥹" if False else "por fin entró?", int(70 * k2), (255, 255, 255), "mm", V.F_BAL, stroke=8)
    k3 = pop(T, 5.2, .4)
    if k3 > 0:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle((90, 1240, 990, 1600), 50, fill=(255, 255, 255, 240), outline=(230, 80, 110), width=8)
        dl.text((540, 1305), "Si gana la A (que lo elija él)...", font=font(V.F_BAL, 48), fill=(230, 80, 110), anchor="mm")
        dl.text((540, 1395), "el nombre con más", font=font(V.F_BAL, 60), fill=(60, 70, 120), anchor="mm")
        V.corazon(dl, 860, 1395, 30, (230, 60, 90))
        dl.text((540, 1485), "en comentarios", font=font(V.F_BAL, 60), fill=(60, 70, 120), anchor="mm")
        dl.text((540, 1560), "¡será el elegido!", font=font(V.F_BAL, 56), fill=(230, 80, 110), anchor="mm")
        sc = k3; lay = lay.resize((int(W * sc), int(H * sc))) if sc != 1 else lay
        c.alpha_composite(lay, (int((W - lay.width) / 2), int(1420 - 1420 * sc)))
        d = ImageDraw.Draw(c)
    k4 = pop(T, 8.6, .4)
    if k4 > 0:
        d.rounded_rectangle((540 - 300 * k4, 1650, 540 + 300 * k4, 1740), 45, fill=(230, 80, 110))
        if k4 > .7: d.text((540, 1695), "ya está en mi perfil", font=font(V.F_BAL, 50), fill=(255, 255, 255), anchor="mm")
    return c.convert("RGB")
import sys
if "still" in sys.argv:
    for t in (3.5, 5.5, 8.0, 10.0): frame(t).resize((270, 480)).save(f"/tmp/st_{t}.jpg")
    sys.exit()
p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-i", "../descargas/nina_sfx/musica.wav", "-filter_complex", f"[1:a]atrim=0:{DUR},loudnorm=I=-20,afade=t=out:st={DUR-1}:d=1[a]",
                      "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                      "-c:a", "aac", "-b:a", "128k", "-t", str(DUR), "/mnt/user-data/outputs/Story_CTA_hospital_P4.mp4"], stdin=subprocess.PIPE)
import sys
if "still" in sys.argv:
    for t in (3.5, 5.5, 8.0, 10.0): frame(t).resize((270, 480)).save(f"/tmp/st_{t}.jpg")
    sys.exit()
for f in range(DUR * FPS): p.stdin.write(frame(f / FPS).tobytes())
p.stdin.close(); p.wait()
for t in (3.5, 5.5, 8.0, 10.0): frame(t).resize((270, 480)).save(f"/tmp/st_{t}.jpg")
