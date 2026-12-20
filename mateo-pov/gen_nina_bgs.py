"""Fondos propios de «La niña que escribía en vez de hablar»: clase gris con lluvia y cuarto nocturno. 2160x3840."""
import os, random
from PIL import Image, ImageDraw, ImageFilter
K = 2; W, H = 1080 * K, 1920 * K; HERE = os.path.dirname(os.path.abspath(__file__)); OL = (30, 26, 44)
def R(*a): return [v * K for v in a]

def clase():
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    for y in range(0, 1400):
        t = y / 1400; d.line((0, y * K, W, y * K), fill=(int(132 + 14 * t), int(146 + 12 * t), int(150 + 8 * t)), width=K)
    d.rectangle(R(0, 1400, 1080, 1920), fill=(150, 124, 98))
    for x in range(-300, 1500, 150): d.line(R(x, 1400, x - 220, 1920), fill=(126, 102, 80), width=3 * K)
    d.rectangle(R(0, 1390, 1080, 1416), fill=(216, 210, 196), outline=OL, width=3 * K)
    def rr(b, r, f, w=4): d.rounded_rectangle(R(*b), r * K, fill=f, outline=OL, width=w * K)
    # pizarra
    rr((120, 250, 960, 620), 14, (44, 70, 64), 8); d.rectangle(R(110, 620, 970, 640), fill=(170, 140, 100), outline=OL, width=4 * K)
    random.seed(4)
    for i in range(6):
        y = 310 + i * 44; x = 170
        for j in range(random.randint(4, 9)):
            w_ = random.randint(30, 90); d.line(R(x, y, x + w_, y + random.randint(-4, 4)), fill=(220, 226, 218), width=4 * K); x += w_ + 20
            if x > 880: break
    # ventana con lluvia
    rr((20, 700, 320, 1180), 10, (200, 204, 196), 6); rr((40, 720, 300, 1160), 6, (110, 128, 150), 4)
    d.line(R(170, 720, 170, 1160), fill=OL, width=4 * K); d.line(R(40, 940, 300, 940), fill=OL, width=4 * K)
    for _ in range(60):
        x = random.randint(48, 292); y = random.randint(728, 1150); d.line(R(x, y, x - 4, y + 26), fill=(190, 208, 232), width=2 * K)
    # reloj
    d.ellipse(R(700, 690, 860, 850), fill=(244, 240, 228), outline=OL, width=6 * K); d.line(R(780, 770, 780, 710), fill=OL, width=5 * K); d.line(R(780, 770, 826, 790), fill=OL, width=5 * K)
    # dibujos en la pared (uno sin cara)
    for i, (x, y) in enumerate(((420, 700), (560, 720), (990 - 160, 960))):
        d.rectangle(R(x, y, x + 110, y + 140), fill=(246, 240, 226), outline=OL, width=4 * K)
        d.ellipse(R(x + 30, y + 30, x + 80, y + 80), outline=OL, width=3 * K)
        if i < 2: d.ellipse(R(x + 42, y + 44, x + 48, y + 50), fill=OL); d.ellipse(R(x + 62, y + 44, x + 68, y + 50), fill=OL); d.arc(R(x + 42, y + 52, x + 68, y + 70), 20, 160, fill=OL, width=3 * K)
    # pupitres (fila de abajo)
    for k, x0 in enumerate((-60, 420, 900)):
        rr((x0, 1520, x0 + 300, 1580), 10, (196, 150, 98), 6)
        d.rectangle(R(x0 + 30, 1580, x0 + 52, 1740), fill=(120, 124, 140), outline=OL, width=4 * K); d.rectangle(R(x0 + 250, 1580, x0 + 272, 1740), fill=(120, 124, 140), outline=OL, width=4 * K)
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rectangle(R(0, 0, 1080, 1920), fill=(30, 40, 70, 60))
    im.alpha_composite(g); im.save(os.path.join(HERE, "layers", "bg_clase_nina.png"))

def cuarto():
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    for y in range(0, 1500):
        t = y / 1500; d.line((0, y * K, W, y * K), fill=(int(48 + 14 * t), int(44 + 12 * t), int(84 + 18 * t)), width=K)
    d.rectangle(R(0, 1500, 1080, 1920), fill=(88, 66, 74))
    for x in range(-300, 1400, 130): d.line(R(x, 1500, x - 170, 1920), fill=(72, 54, 62), width=3 * K)
    d.rectangle(R(0, 1490, 1080, 1514), fill=(200, 190, 210), outline=OL, width=3 * K)
    def rr(b, r, f, w=4): d.rounded_rectangle(R(*b), r * K, fill=f, outline=OL, width=w * K)
    # ventana con luna
    rr((660, 280, 1000, 760), 14, (214, 206, 224), 6); rr((682, 302, 978, 738), 8, (18, 22, 70), 4)
    d.line(R(830, 302, 830, 738), fill=OL, width=4 * K); d.line(R(682, 520, 978, 520), fill=OL, width=4 * K)
    d.ellipse(R(716, 340, 790, 414), fill=(252, 244, 204)); random.seed(7)
    for _ in range(14): x, y = random.randint(694, 966), random.randint(314, 720); d.ellipse(R(x, y, x + 6, y + 6), fill=(255, 250, 224))
    # dibujos en la pared: una niña sin boca
    for i, x in enumerate((70, 230, 390)):
        y = 330 + (i % 2) * 40
        d.rectangle(R(x, y, x + 130, y + 170), fill=(244, 238, 226), outline=OL, width=4 * K)
        d.ellipse(R(x + 38, y + 36, x + 92, y + 90), fill=(242, 198, 162), outline=OL, width=3 * K)
        d.ellipse(R(x + 52, y + 54, x + 58, y + 60), fill=OL); d.ellipse(R(x + 72, y + 54, x + 78, y + 60), fill=OL)
        if i == 1: pass   # sin boca a propósito
        else: d.arc(R(x + 52, y + 62, x + 78, y + 80), 20, 160, fill=OL, width=3 * K)
    # estantería pequeña
    rr((60, 640, 420, 700), 6, (160, 116, 84), 5)
    for i, c_ in enumerate(((200, 90, 110), (90, 130, 200), (240, 200, 90), (110, 170, 130))):
        rr((80 + i * 42, 560, 112 + i * 42, 640), 3, c_, 3)
    # conejo de peluche
    d.ellipse(R(300, 590, 380, 650), fill=(236, 226, 232), outline=OL, width=4 * K)
    for dx in (-18, 12): d.ellipse(R(318 + dx, 530, 338 + dx, 600), fill=(236, 226, 232), outline=OL, width=4 * K)
    # cama
    rr((300, 1180, 1100, 1560), 28, (110, 100, 170), 7); rr((320, 1130, 700, 1260), 40, (244, 238, 246), 6)
    d.rectangle(R(280, 1560, 320, 1680), fill=(100, 76, 66), outline=OL, width=4 * K)
    # escritorio con lámpara
    rr((-20, 1180, 300, 1230), 10, (170, 120, 84), 5); d.rectangle(R(20, 1230, 50, 1520), fill=(140, 96, 68), outline=OL, width=4 * K)
    d.rectangle(R(130, 1100, 142, 1180), fill=OL); d.polygon(R(80, 1100, 200, 1100, 176, 1030, 104, 1030), fill=(255, 218, 150), outline=OL)
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse(R(-300, 760, 560, 1560), fill=(255, 206, 130, 110))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(120))); im.save(os.path.join(HERE, "layers", "bg_cuarto_nina.png"))

clase(); cuarto(); print("ok")
