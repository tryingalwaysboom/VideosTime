"""Fondo nuevo de la Parte 3: despacho del director (persianas, estantería, placa). 2160x3840."""
import os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
K = 2; W, H = 1080 * K, 1920 * K; HERE = os.path.dirname(os.path.abspath(__file__)); OL = (30, 26, 44)
def R(*a): return [v * K for v in a]
im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
def rr(b, r, f, w=4): d.rounded_rectangle(R(*b), r * K, fill=f, outline=OL, width=w * K)
for y in range(0, 1300):
    t = y / 1300; d.line((0, y * K, W, y * K), fill=(int(150 - 20 * t), int(160 - 20 * t), int(176 - 18 * t)), width=K)
# persianas con luz en franjas
rr((560, 140, 1040, 820), 10, (230, 226, 210), 7)
for k in range(17): d.rectangle(R(580, 160 + k * 38, 1020, 160 + k * 38 + 26), fill=(204, 198, 180), outline=(170, 164, 150))
# estantería con archivadores
rr((40, 160, 500, 980), 8, (110, 78, 54), 7)
random.seed(5)
for row in range(4):
    y = 180 + row * 200; d.rectangle(R(56, y + 180, 484, y + 192), fill=(86, 60, 40))
    x = 64
    while x < 460:
        w_ = random.randint(34, 56); col = random.choice([(180, 60, 60), (60, 90, 160), (200, 170, 70), (80, 130, 90), (120, 120, 130)])
        d.rectangle(R(x, y + 30 + random.randint(0, 30), x + w_, y + 180), fill=col, outline=OL, width=2 * K); x += w_ + 4
# diploma
rr((580, 880, 800, 1060), 6, (150, 110, 60), 6); rr((598, 898, 782, 1042), 2, (246, 240, 220), 2)
# mesa grande
d.rectangle(R(0, 1240, 1080, 1920), fill=(92, 58, 38)); rr((-20, 1180, 1100, 1270), 10, (120, 78, 50), 7)
for x in range(-200, 1300, 160): d.line(R(x, 1270, x - 120, 1920), fill=(80, 50, 32), width=3 * K)
# placa DIRECTOR
rr((360, 1090, 720, 1190), 8, (60, 50, 40), 6); rr((376, 1104, 704, 1176), 4, (214, 176, 90), 3)
try: f = ImageFont.truetype(os.path.join(HERE, "..", "taller-pov", "fonts", "Anton-Regular.ttf"), 52 * K)
except Exception: f = None
if f: d.text((540 * K, 1140 * K), "DIRECTOR", font=f, fill=(60, 44, 20), anchor="mm")
# lámpara y teléfono
d.polygon(R(860, 1000, 980, 1000, 950, 920, 890, 920), fill=(40, 90, 70), outline=OL); d.line(R(920, 1000, 920, 1180), fill=OL, width=8 * K)
d.ellipse(R(870, 1160, 970, 1190), fill=(40, 40, 50))
g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rectangle(R(560, 140, 1040, 1300), fill=(255, 240, 200, 60))
im.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
im.save(os.path.join(HERE, "layers", "bg_despacho_dir.png")); print("ok")
