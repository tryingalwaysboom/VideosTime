"""Fondos propios de «El abuelo Ramón»: cuarto de Tomás (noche) y salón del abuelo. 2160x3840."""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter
K = 2; W, H = 1080 * K, 1920 * K
OL = (34, 26, 46); HERE = os.path.dirname(os.path.abspath(__file__))
def R(*a): return [v * K for v in a]
def grad(d, y0, y1, c0, c1):
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0); d.line((0, y * K, W, y * K), fill=tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3)), width=K)
def glow(im, cx, cy, r, col, a=150):
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse(R(cx - r, cy - r, cx + r, cy + r), fill=col + (a,))
    g = g.filter(ImageFilter.GaussianBlur(r * K * .45)); im.alpha_composite(g)
def rr(d, b, r, fill, w=4): d.rounded_rectangle(R(*b), r * K, fill=fill, outline=OL, width=w * K)

# ------------------------------------------------------------ cuarto de Tomás (noche)
im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
grad(d, 0, 1400, (44, 52, 112), (70, 80, 150))
for x in range(0, 1080, 90): d.line(R(x, 0, x, 1400), fill=(52, 62, 126), width=2 * K)          # rayas de papel
d.rectangle(R(0, 1180, 1080, 1920), fill=(92, 62, 50)); d.rectangle(R(0, 1170, 1080, 1196), fill=(236, 226, 206), outline=OL, width=3 * K)  # suelo y rodapié
for x in range(-300, 1400, 130): d.line(R(x, 1196, x - 160, 1920), fill=(74, 48, 40), width=3 * K)
# ventana con luna
rr(d, (690, 330, 1000, 780), 14, (236, 226, 206), 5)
rr(d, (712, 352, 978, 758), 8, (18, 24, 70), 4)
d.line(R(845, 352, 845, 758), fill=OL, width=4 * K); d.line(R(712, 555, 978, 555), fill=OL, width=4 * K)
d.ellipse(R(760, 400, 830, 470), fill=(250, 240, 190)); d.ellipse(R(778, 396, 846, 464), fill=(18, 24, 70))
d.ellipse(R(766, 406, 826, 466), fill=(252, 244, 200))
random.seed(5)
for _ in range(14):
    x, y = random.randint(724, 966), random.randint(366, 740); d.ellipse(R(x, y, x + 6, y + 6), fill=(255, 250, 220))
d.polygon(R(690, 330, 690, 800, 760, 730, 760, 330), fill=(214, 120, 96), outline=OL); d.polygon(R(1000, 330, 1000, 800, 930, 730, 930, 330), fill=(214, 120, 96), outline=OL)
d.rectangle(R(680, 790, 1010, 812), fill=(236, 226, 206), outline=OL, width=4 * K)
# estante con juguetes
rr(d, (50, 520, 470, 546), 6, (170, 120, 80), 4)
for x, c in ((80, (240, 90, 80)), (140, (250, 200, 70)), (200, (80, 170, 230))): rr(d, (x, 450, x + 52, 520), 6, c, 4)
d.ellipse(R(300, 440, 390, 520), fill=(96, 190, 120), outline=OL, width=4 * K); d.polygon(R(380, 470, 440, 440, 430, 510), fill=(96, 190, 120), outline=OL)  # dino
d.ellipse(R(318, 462, 330, 474), fill=OL)
rr(d, (60, 700, 440, 726), 6, (170, 120, 80), 4)
rr(d, (100, 600, 200, 700), 6, (250, 244, 228), 4); rr(d, (230, 610, 330, 700), 6, (250, 244, 228), 4)
d.text(R(150, 660), "R", fill=(200, 50, 70), anchor="mm", font=__import__("PIL.ImageFont", fromlist=["x"]).truetype(os.path.join(HERE, "fonts", "Anton-Regular.ttf"), 70 * K))
d.ellipse(R(262, 636, 298, 672), outline=(70, 110, 220), width=5 * K)
# cabecero y almohada
rr(d, (110, 640, 970, 1240), 40, (160, 110, 72), 6)
rr(d, (150, 680, 930, 1200), 30, (180, 128, 86), 4)
rr(d, (300, 1010, 780, 1180), 60, (250, 248, 240), 5)
# mesilla con lámpara
rr(d, (850, 1060, 1060, 1300), 10, (170, 120, 80), 5); d.line(R(850, 1150, 1060, 1150), fill=OL, width=4 * K)
d.rectangle(R(950, 960, 962, 1060), fill=OL)
d.polygon(R(900, 960, 1010, 960, 990, 880, 920, 880), fill=(255, 216, 130), outline=OL); d.line(R(900, 960, 1010, 960, 990, 880, 920, 880, 900, 960), fill=OL, width=4 * K)
glow(im, 955, 930, 330, (255, 200, 110), 120)
im.save(os.path.join(HERE, "layers", "bg_cuarto_tomas.png"))

# ------------------------------------------------------------ salón del abuelo (tarde)
im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
grad(d, 0, 1300, (236, 196, 150), (222, 170, 128))
d.rectangle(R(0, 1130, 1080, 1920), fill=(150, 104, 70)); d.rectangle(R(0, 1120, 1080, 1146), fill=(246, 236, 214), outline=OL, width=3 * K)
for x in range(-300, 1400, 140): d.line(R(x, 1146, x - 170, 1920), fill=(128, 88, 58), width=3 * K)
# ventana con cortinas
rr(d, (60, 330, 380, 880), 12, (246, 236, 214), 5); rr(d, (84, 354, 356, 856), 6, (190, 224, 244), 4)
d.line(R(220, 354, 220, 856), fill=OL, width=4 * K); d.line(R(84, 605, 356, 605), fill=OL, width=4 * K)
d.polygon(R(60, 330, 60, 900, 130, 840, 130, 330), fill=(190, 96, 80), outline=OL); d.polygon(R(380, 330, 380, 900, 310, 840, 310, 330), fill=(190, 96, 80), outline=OL)
# cuadros
rr(d, (500, 380, 700, 540), 8, (110, 74, 50), 5); rr(d, (516, 396, 684, 524), 4, (250, 244, 228), 3)
d.ellipse(R(570, 420, 614, 464), fill=(228, 180, 140), outline=OL, width=3 * K); d.ellipse(R(625, 440, 660, 475), fill=(228, 180, 140), outline=OL, width=3 * K); d.ellipse(R(536, 444, 568, 476), fill=(228, 180, 140), outline=OL, width=3 * K)
d.rectangle(R(560, 464, 620, 520), fill=(90, 130, 190)); d.rectangle(R(628, 475, 656, 520), fill=(210, 110, 130))
rr(d, (760, 360, 920, 480), 8, (110, 74, 50), 5); rr(d, (774, 374, 906, 466), 4, (170, 200, 150), 3)
d.polygon(R(774, 466, 830, 410, 870, 450, 890, 430, 906, 466), fill=(100, 150, 100))
# estantería
rr(d, (790, 560, 1060, 1100), 8, (130, 86, 56), 5)
for y in (680, 820, 960): d.line(R(790, y, 1060, y), fill=OL, width=5 * K)
cols = [(200, 70, 70), (70, 120, 190), (230, 190, 70), (90, 160, 110), (170, 90, 160)]
for r_, y0 in enumerate((560, 680, 820, 960)):
    x = 806
    for i in range(7):
        w_ = 28 + (i * 7 + r_ * 5) % 14; h_ = 100 + (i * 13 + r_ * 7) % 22
        if x + w_ > 1050: break
        rr(d, (x, y0 + 118 - h_ + (0 if y0 < 960 else 20), x + w_, y0 + 118 + (0 if y0 < 960 else 20)), 3, cols[(i + r_) % 5], 3); x += w_ + 6
# sofá
rr(d, (40, 1040, 780, 1380), 60, (122, 78, 60), 6)
rr(d, (20, 1180, 130, 1580), 50, (110, 70, 54), 6); rr(d, (700, 1180, 810, 1580), 50, (110, 70, 54), 6)
rr(d, (110, 1240, 720, 1600), 40, (146, 96, 72), 6)
rr(d, (150, 1100, 330, 1250), 30, (230, 180, 90), 4); rr(d, (500, 1110, 680, 1260), 30, (90, 150, 170), 4)
# lámpara de pie
d.rectangle(R(905, 1100, 917, 1620), fill=OL); d.ellipse(R(850, 1590, 972, 1640), fill=OL)
d.polygon(R(840, 1000, 982, 1000, 950, 890, 872, 890), fill=(255, 226, 150), outline=OL)
glow(im, 910, 990, 380, (255, 214, 140), 110)
# alfombra
d.ellipse(R(120, 1640, 960, 1880), fill=(176, 80, 70), outline=OL, width=5 * K); d.ellipse(R(220, 1680, 860, 1840), outline=(240, 200, 120), width=4 * K)
im.save(os.path.join(HERE, "layers", "bg_salon_ramon.png"))
print("ok")
