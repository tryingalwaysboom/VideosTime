"""Fondos nuevos de la Parte 6: patio del cole (mañana gris) y puerta del cole con la verja y las madres. 2160x3840."""
import os, random
from PIL import Image, ImageDraw, ImageFilter
K = 2; W, H = 1080 * K, 1920 * K; HERE = os.path.dirname(os.path.abspath(__file__)); OL = (30, 26, 44)
def R(*a): return [v * K for v in a]
rnd = random.Random(6)

def cielo(d, top, bot, h=1100):
    for y in range(h):
        t = y / h; d.line((0, y * K, W, y * K), fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)), width=K)

# ---------- patio ----------
im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
def rr(b, r, f, w=4): d.rounded_rectangle(R(*b), r * K, fill=f, outline=OL, width=w * K)
cielo(d, (170, 184, 200), (214, 220, 226))
for cx, cy in ((180, 220), (760, 160), (980, 300)):
    for dx, dy, r in ((0, 0, 60), (55, 10, 48), (-55, 12, 46)): d.ellipse(R(cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r), fill=(236, 238, 242))
rr((-20, 420, 1100, 1060), 0, (214, 140, 96), 7)                                     # pared del cole
for x in range(0, 1100, 60):
    for y in range(440, 1060, 34): d.line(R(x + (30 if (y // 34) % 2 else 0), y, x + (30 if (y // 34) % 2 else 0), y + 34), fill=(190, 118, 80), width=2 * K)
for y in range(440, 1060, 34): d.line(R(0, y, 1080, y), fill=(190, 118, 80), width=2 * K)
for x in (70, 330, 590, 850):
    rr((x, 520, x + 180, 760), 8, (196, 222, 240), 6); d.line(R(x + 90, 520, x + 90, 760), fill=OL, width=5 * K); d.line(R(x, 640, x + 180, 640), fill=OL, width=5 * K)
    for k in range(3): d.ellipse(R(x + 20 + k * 52, 790, x + 56 + k * 52, 826), fill=(250, 214, 90) if k % 2 else (120, 190, 240), outline=OL, width=2 * K)
rr((420, 840, 660, 1060), 6, (110, 70, 50), 6); d.line(R(540, 840, 540, 1060), fill=OL, width=5 * K)
rr((330, 400, 750, 470), 12, (250, 244, 226), 5)
d.rectangle(R(0, 1060, 1080, 1920), fill=(176, 172, 168))                            # suelo del patio
for i in range(14):
    x = rnd.randint(0, 1080); y = rnd.randint(1100, 1900); d.ellipse(R(x, y, x + 6, y + 4), fill=(150, 146, 144))
d.line(R(-50, 1500, 1130, 1380), fill=(250, 250, 250), width=7 * K); d.arc(R(240, 1300, 840, 1700), 200, 340, fill=(250, 250, 250), width=7 * K)
for k, x in enumerate((60, 200, 340)):                                               # rayuela
    d.rectangle(R(x, 1700 - k * 0, x + 120, 1820), outline=(240, 220, 120), width=6 * K); d.text(R(x + 50, 1740), str(k + 1), fill=(240, 220, 120))
for tx in (-40, 1000):                                                               # árboles
    d.rectangle(R(tx + 40, 760, tx + 90, 1080), fill=(110, 76, 54), outline=OL, width=4 * K)
    for dx, dy, r in ((65, 700, 140), (10, 760, 100), (120, 770, 100)): d.ellipse(R(tx + dx - r, dy - r, tx + dx + r, dy + r), fill=(96, 150, 90), outline=OL, width=4 * K)
g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rectangle(R(0, 0, 1080, 1920), fill=(40, 50, 70, 40)); im.alpha_composite(g)
im.save(os.path.join(HERE, "layers", "bg_patio_nina.png"))

# ---------- puerta del cole con madres ----------
im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
cielo(d, (186, 196, 212), (226, 228, 232))
d.rounded_rectangle(R(-20, 380, 1100, 1120), 0, fill=(206, 186, 150), outline=OL, width=7 * K)       # edificio
d.polygon(R(-20, 380, 540, 200, 1100, 380), fill=(160, 70, 60), outline=OL)
for x in (60, 260, 720, 920):
    d.rounded_rectangle(R(x, 480, x + 120, 660), 8 * K, fill=(196, 222, 240), outline=OL, width=5 * K)
    d.rounded_rectangle(R(x, 780, x + 120, 960), 8 * K, fill=(196, 222, 240), outline=OL, width=5 * K)
d.rounded_rectangle(R(400, 560, 680, 1120), 20 * K, fill=(130, 84, 56), outline=OL, width=7 * K); d.line(R(540, 560, 540, 1120), fill=OL, width=6 * K)
d.rounded_rectangle(R(360, 430, 720, 510), 14 * K, fill=(250, 244, 226), outline=OL, width=5 * K)
d.rectangle(R(0, 1120, 1080, 1920), fill=(150, 150, 156))
for x in range(-20, 1100, 46):                                                       # verja
    d.line(R(x, 1000, x, 1400), fill=(46, 50, 62), width=9 * K); d.polygon(R(x - 12, 1000, x, 970, x + 12, 1000), fill=(46, 50, 62))
d.rectangle(R(-20, 1030, 1100, 1050), fill=(46, 50, 62)); d.rectangle(R(-20, 1340, 1100, 1360), fill=(46, 50, 62))
cols = [(214, 112, 146), (90, 130, 200), (240, 190, 90), (120, 170, 120), (180, 120, 200), (230, 120, 90), (110, 110, 130)]
for row, (yb, sc) in enumerate(((1560, .8), (1760, 1.0), (1990, 1.2))):             # madres de espaldas
    for k in range(7):
        x = -60 + k * 180 + (90 if row % 2 else 0) + rnd.randint(-20, 20); s = sc
        col = cols[(k + row * 3) % len(cols)]
        d.rounded_rectangle(R(x - 75 * s, yb - 210 * s, x + 75 * s, yb + 200), int(60 * s) * K, fill=col, outline=OL, width=4 * K)
        hc = rnd.choice([(70, 46, 36), (120, 80, 50), (40, 30, 30), (200, 160, 90)])
        d.ellipse(R(x - 52 * s, yb - 330 * s, x + 52 * s, yb - 210 * s), fill=hc, outline=OL, width=4 * K)
        if k % 3 == 0: d.rounded_rectangle(R(x + 40 * s, yb - 290 * s, x + 70 * s, yb - 230 * s), 6 * K, fill=(30, 30, 36), outline=OL, width=2 * K)  # móvil en la oreja
g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rectangle(R(0, 0, 1080, 1920), fill=(30, 40, 60, 45)); im.alpha_composite(g)
im.save(os.path.join(HERE, "layers", "bg_puerta_cole_nina.png")); print("ok")
