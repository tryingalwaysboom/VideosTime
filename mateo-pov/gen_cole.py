"""Fondo propio del cole de «El abuelo Ramón» (ladrillo, torre con reloj): 2160x3840."""
import math, os
from PIL import Image, ImageDraw, ImageFont
K = 2; W, H = 1080 * K, 1920 * K
im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
def R(*a): return [v * K for v in a]
OL = (40, 30, 44)
for y in range(0, 1500):
    t = y / 1500; d.line((0, y * K, W, y * K), fill=(int(120 + 100 * t), int(186 + 50 * t), int(240 + 8 * t)), width=K)
d.rectangle(R(0, 1380, 1080, 1560), fill=(122, 176, 104))
def cloud(x, y, s):
    for dx, dy, r in ((0, 0, 50), (60, 10, 60), (125, 0, 48), (60, -30, 46)):
        d.ellipse(R(x + dx * s - r * s, y + dy * s - r * s, x + dx * s + r * s, y + dy * s + r * s), fill=(255, 255, 255))
cloud(90, 430, 1.0); cloud(760, 370, .8); cloud(880, 600, .6)
for x, s in ((20, 1.0), (1020, 1.1)):  # árboles de fondo
    d.rectangle(R(x - 18, 1050, x + 18, 1500), fill=(110, 78, 52)); d.ellipse(R(x - 150 * s, 760, x + 150 * s, 1130), fill=(72, 158, 96), outline=OL, width=4 * K)
# edificio
d.rectangle(R(40, 600, 1040, 1470), fill=(176, 82, 64), outline=OL, width=5 * K)
for y in range(620, 1470, 26):
    d.line(R(40, y, 1040, y), fill=(150, 66, 52), width=2 * K)
    for x in range(40 + (13 if (y // 26) % 2 else 0), 1040, 52): d.line(R(x, y, x, y + 26), fill=(150, 66, 52), width=2 * K)
d.rectangle(R(20, 560, 1060, 612), fill=(238, 226, 196), outline=OL, width=5 * K)       # cornisa
d.rectangle(R(20, 1440, 1060, 1484), fill=(214, 204, 180), outline=OL, width=5 * K)     # zócalo
# torre del reloj
d.rectangle(R(400, 330, 680, 566), fill=(168, 76, 60), outline=OL, width=5 * K)
d.polygon(R(380, 336, 540, 220, 700, 336), fill=(64, 74, 104), outline=OL)
d.line(R(380, 336, 540, 220, 700, 336, 380, 336), fill=OL, width=5 * K)
d.ellipse(R(460, 360, 620, 520), fill=(250, 244, 226), outline=OL, width=6 * K)
for a in range(12):
    ang = math.radians(a * 30); d.line(R(540 + 62 * math.sin(ang), 440 - 62 * math.cos(ang), 540 + 70 * math.sin(ang), 440 - 70 * math.cos(ang)), fill=OL, width=3 * K)
d.line(R(540, 440, 540, 392), fill=OL, width=6 * K); d.line(R(540, 440, 576, 456), fill=OL, width=6 * K)
# letrero
d.rounded_rectangle(R(250, 626, 830, 712), 20 * K, fill=(246, 238, 214), outline=OL, width=5 * K)
f = ImageFont.truetype(os.path.join(os.path.dirname(__file__), "fonts", [x for x in os.listdir(os.path.join(os.path.dirname(__file__), "fonts")) if x.lower().endswith(".ttf")][0]), 46 * K)
d.text(R(540, 670), "COLEGIO LA ENCINA", font=f, fill=(40, 90, 66), anchor="mm")
# ventanas
for x0 in (84, 264, 696, 876):
    d.rounded_rectangle(R(x0, 790, x0 + 120, 1030), 52 * K, fill=(238, 226, 196), outline=OL, width=5 * K)
    d.rounded_rectangle(R(x0 + 12, 804, x0 + 108, 1018), 44 * K, fill=(150, 205, 235), outline=OL, width=4 * K)
    d.line(R(x0 + 60, 804, x0 + 60, 1018), fill=OL, width=4 * K); d.line(R(x0 + 12, 910, x0 + 108, 910), fill=OL, width=4 * K)
    d.polygon(R(x0 + 18, 1010, x0 + 54, 920, x0 + 54, 1010), fill=(240, 240, 250))
# puerta de madera con arco
d.rounded_rectangle(R(420, 900, 660, 1470), 110 * K, fill=(238, 226, 196), outline=OL, width=6 * K)
d.rounded_rectangle(R(440, 922, 640, 1470), 96 * K, fill=(126, 82, 52), outline=OL, width=5 * K)
d.line(R(540, 922, 540, 1470), fill=OL, width=5 * K)
for x0 in (456, 556):
    d.rounded_rectangle(R(x0, 1000, x0 + 68, 1220), 10 * K, outline=(92, 58, 36), width=5 * K)
    d.rounded_rectangle(R(x0, 1260, x0 + 68, 1440), 10 * K, outline=(92, 58, 36), width=5 * K)
d.ellipse(R(516, 1200, 530, 1214), fill=(240, 200, 80)); d.ellipse(R(550, 1200, 564, 1214), fill=(240, 200, 80))
# escalones y acera
for i, (x0, x1) in enumerate(((380, 700), (350, 730), (320, 760))):
    y0 = 1470 + i * 26; d.rectangle(R(x0, y0, x1, y0 + 26), fill=(206 - 8 * i, 198 - 8 * i, 182 - 8 * i), outline=OL, width=3 * K)
d.rectangle(R(0, 1548, 1080, 1920), fill=(198, 192, 180))
for x in range(-200, 1300, 160): d.line(R(x, 1548, x - 140, 1920), fill=(176, 170, 158), width=3 * K)
d.line(R(0, 1700, 1080, 1700), fill=(176, 170, 158), width=3 * K)
# arbustos
for x in (180, 900):
    d.ellipse(R(x - 90, 1390, x + 90, 1500), fill=(70, 150, 90), outline=OL, width=4 * K)
im.save(os.path.join(os.path.dirname(__file__), "layers", "bg_cole_ramon.png"))
print("ok")
