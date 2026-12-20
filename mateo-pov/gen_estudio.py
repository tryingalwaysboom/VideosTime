"""Fondo propio: el cuartito del abuelo Ramón (noche, lámpara, mesa). 2160x3840."""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
K = 2; W, H = 1080 * K, 1920 * K; HERE = os.path.dirname(os.path.abspath(__file__)); OL = (34, 26, 46)
def R(*a): return [v * K for v in a]
im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
for y in range(0, 1500):
    t = y / 1500; d.line((0, y * K, W, y * K), fill=(int(70 + 20 * t), int(92 + 18 * t), int(96 + 12 * t)), width=K)
for x in range(0, 1080, 120): d.line(R(x, 0, x, 1500), fill=(64, 86, 90), width=2 * K)
d.rectangle(R(0, 1500, 1080, 1920), fill=(112, 76, 54)); d.rectangle(R(0, 1490, 1080, 1516), fill=(232, 220, 196), outline=OL, width=3 * K)
for x in range(-300, 1400, 130): d.line(R(x, 1516, x - 170, 1920), fill=(92, 62, 44), width=3 * K)
def rr(b, r, f, w=4): d.rounded_rectangle(R(*b), r * K, fill=f, outline=OL, width=w * K)
# ventana con luna
rr((90, 300, 400, 760), 14, (232, 220, 196), 5); rr((112, 322, 378, 738), 8, (16, 22, 64), 4)
d.line(R(245, 322, 245, 738), fill=OL, width=4 * K); d.line(R(112, 530, 378, 530), fill=OL, width=4 * K)
d.ellipse(R(150, 360, 224, 434), fill=(252, 244, 200)); random.seed(2)
for _ in range(12): x, y = random.randint(124, 366), random.randint(334, 720); d.ellipse(R(x, y, x + 6, y + 6), fill=(255, 250, 222))
# retrato de Carmen
rr((520, 330, 720, 560), 8, (96, 64, 44), 6); rr((538, 348, 702, 542), 4, (240, 230, 206), 3)
d.ellipse(R(584, 392, 656, 476), fill=(236, 192, 160), outline=OL, width=3 * K); d.ellipse(R(580, 374, 660, 428), fill=(200, 200, 208), outline=OL, width=3 * K)
d.ellipse(R(606, 360, 634, 386), fill=(200, 200, 208), outline=OL, width=3 * K)
d.polygon(R(560, 542, 600, 470, 640, 470, 680, 542), fill=(214, 112, 146), outline=OL)
d.ellipse(R(604, 424, 612, 432), fill=OL); d.ellipse(R(628, 424, 636, 432), fill=OL); d.arc(R(606, 436, 634, 456), 20, 160, fill=OL, width=3 * K)
# calendario
rr((800, 330, 960, 520), 10, (250, 246, 232), 5); d.rectangle(R(800, 330, 960, 380), fill=(200, 60, 60), outline=OL, width=5 * K)
for r_ in range(3):
    for c_ in range(4): d.ellipse(R(822 + c_ * 34, 404 + r_ * 36, 840 + c_ * 34, 422 + r_ * 36), outline=(120, 110, 100), width=2 * K)
d.ellipse(R(890, 440, 928, 478), outline=(210, 50, 70), width=5 * K)
# estantería
rr((780, 640, 1060, 1000), 8, (130, 86, 56), 5)
for y in (760, 880): d.line(R(780, y, 1060, y), fill=OL, width=5 * K)
cols = [(200, 70, 70), (70, 120, 190), (230, 190, 70), (90, 160, 110), (170, 90, 160)]
for r_, y0 in enumerate((640, 760, 880)):
    x = 796
    for i in range(7):
        w_ = 26 + (i * 7 + r_ * 5) % 14; h_ = 90 + (i * 13 + r_ * 7) % 22
        if x + w_ > 1046: break
        rr((x, y0 + 118 - h_, x + w_, y0 + 118), 3, cols[(i + r_) % 5], 3); x += w_ + 6
# mesa
rr((20, 1230, 1060, 1290), 14, (150, 100, 66), 6)
d.rectangle(R(60, 1290, 100, 1500), fill=(120, 80, 54), outline=OL, width=5 * K); d.rectangle(R(980, 1290, 1020, 1500), fill=(120, 80, 54), outline=OL, width=5 * K)
rr((700, 1180, 1010, 1232), 8, (210, 196, 170), 4)                                   # libreta cerrada
# lámpara de mesa
d.rectangle(R(116, 1130, 128, 1232), fill=OL); d.polygon(R(60, 1130, 190, 1130, 160, 1040, 90, 1040), fill=(255, 222, 140), outline=OL)
d.line(R(60, 1130, 190, 1130, 160, 1040, 90, 1040, 60, 1130), fill=OL, width=4 * K)
g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse(R(-240, 760, 520, 1520), fill=(255, 206, 120, 120))
im.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
im.save(os.path.join(HERE, "layers", "bg_estudio_ramon.png")); print("ok")
