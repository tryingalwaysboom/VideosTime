"""Fondo nuevo de la Parte 5: mesa de la comisaría (fluorescente frío, tablón de pruebas, lámpara). 2160x3840."""
import os
from PIL import Image, ImageDraw, ImageFilter
K = 2; W, H = 1080 * K, 1920 * K; HERE = os.path.dirname(os.path.abspath(__file__)); OL = (30, 26, 44)
def R(*a): return [v * K for v in a]
im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
def rr(b, r, f, w=4): d.rounded_rectangle(R(*b), r * K, fill=f, outline=OL, width=w * K)
for y in range(0, 1300):
    t = y / 1300; d.line((0, y * K, W, y * K), fill=(int(120 - 25 * t), int(140 - 25 * t), int(150 - 20 * t)), width=K)
rr((80, 180, 1000, 860), 10, (176, 136, 96), 8)                                   # tablón de pruebas
for (x, y, c) in ((140, 240, (250, 248, 240)), (420, 220, (240, 240, 250)), (700, 260, (250, 240, 220)), (220, 560, (248, 248, 240)), (560, 540, (240, 248, 240)), (820, 580, (250, 250, 250))):
    d.rectangle(R(x, y, x + 170, y + 210), fill=c, outline=OL, width=3 * K)
    for k in range(4): d.line(R(x + 18, y + 40 + k * 36, x + 150, y + 40 + k * 36), fill=(150, 150, 170), width=3 * K)
    d.ellipse(R(x + 75, y - 12, x + 95, y + 8), fill=(220, 40, 50), outline=OL, width=2 * K)
for a, b in (((225, 240), (505, 220)), ((505, 220), (785, 260)), ((305, 560), (645, 540)), ((645, 540), (905, 580)), ((505, 220), (645, 540))):
    d.line(R(*a, *b), fill=(200, 30, 40), width=4 * K)
d.rectangle(R(0, 1240, 1080, 1920), fill=(70, 74, 86)); rr((-20, 1180, 1100, 1270), 10, (96, 100, 112), 7)   # mesa metálica
d.polygon(R(820, 980, 980, 980, 940, 900, 860, 900), fill=(40, 44, 52), outline=OL); d.line(R(900, 980, 900, 1180), fill=OL, width=8 * K)
rr((100, 1080, 360, 1180), 6, (220, 210, 170), 5)                                   # carpeta
g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).polygon(R(700, 980, 1080, 980, 1080, 1900, 400, 1900), fill=(255, 240, 190, 70))
im.alpha_composite(g.filter(ImageFilter.GaussianBlur(80)))
g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rectangle(R(0, 0, 1080, 1920), fill=(20, 40, 60, 50)); im.alpha_composite(g)
im.save(os.path.join(HERE, "layers", "bg_comisaria.png")); print("ok")
