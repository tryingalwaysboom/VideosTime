"""Fondos nuevos de la Parte 2: mesa de la maestra (con foto de su hija), pasillo del cole y coche de noche. 2160x3840."""
import os, random
from PIL import Image, ImageDraw, ImageFilter
K = 2; W, H = 1080 * K, 1920 * K; HERE = os.path.dirname(os.path.abspath(__file__)); OL = (30, 26, 44)
def R(*a): return [v * K for v in a]

def grad(d, y0, y1, c0, c1):
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0); d.line((0, y * K, W, y * K), fill=tuple(int(a + (b - a) * t) for a, b in zip(c0, c1)), width=K)

def mesa_maestra():
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    def rr(b, r, f, w=4): d.rounded_rectangle(R(*b), r * K, fill=f, outline=OL, width=w * K)
    grad(d, 0, 1300, (214, 206, 176), (196, 186, 156))           # pared amarillenta, luz fría de mañana
    for x in range(0, 1080, 90): d.line(R(x, 0, x, 1300), fill=(204, 196, 166), width=2 * K)
    # ventana grande con sol pálido
    rr((600, 160, 1040, 760), 12, (236, 232, 220), 7); rr((624, 184, 1016, 736), 6, (178, 206, 226), 4)
    d.line(R(820, 184, 820, 736), fill=OL, width=5 * K); d.line(R(624, 460, 1016, 460), fill=OL, width=5 * K)
    d.ellipse(R(870, 220, 960, 310), fill=(250, 246, 220))
    # tablón de corcho con estrellas doradas
    rr((60, 200, 520, 640), 10, (190, 142, 96), 7); random.seed(11)
    for i in range(7):
        x, y = 90 + (i % 4) * 106, 230 + (i // 4) * 190
        d.rectangle(R(x, y, x + 86, y + 120), fill=(250, 248, 240), outline=OL, width=3 * K)
        for j in range(3): d.line(R(x + 12, y + 30 + j * 26, x + 74, y + 30 + j * 26), fill=(150, 160, 190), width=3 * K)
        if i != 5: d.regular_polygon((K * (x + 70), K * (y + 14), 16 * K), 5, fill=(246, 196, 60), outline=OL)
    d.text(R(290, 600), "ALUMNOS ESTRELLA", fill=(250, 240, 210), anchor="mm")
    # mesa de la maestra
    d.rectangle(R(0, 1240, 1080, 1920), fill=(150, 104, 70))
    rr((-20, 1180, 1100, 1270), 10, (176, 124, 84), 7)
    for x in range(-200, 1300, 160): d.line(R(x, 1270, x - 120, 1920), fill=(132, 92, 62), width=3 * K)
    # manzana, taza, foto enmarcada (niña rubia)
    d.ellipse(R(120, 1080, 230, 1190), fill=(214, 48, 54), outline=OL, width=5 * K); d.line(R(176, 1084, 186, 1046), fill=(90, 60, 40), width=6 * K)
    d.ellipse(R(186, 1040, 236, 1066), fill=(90, 170, 90), outline=OL, width=3 * K)
    rr((300, 1060, 400, 1190), 10, (240, 240, 246), 5); d.arc(R(380, 1090, 430, 1150), 270, 90, fill=OL, width=6 * K)
    rr((700, 960, 920, 1200), 8, (120, 84, 60), 8); rr((722, 982, 898, 1178), 4, (200, 228, 240), 3)
    d.ellipse(R(770, 1010, 850, 1090), fill=(248, 208, 172), outline=OL, width=3 * K)
    d.pieslice(R(760, 998, 860, 1080), 180, 360, fill=(226, 184, 86), outline=OL)
    d.ellipse(R(744, 1040, 774, 1080), fill=(226, 184, 86), outline=OL, width=2 * K); d.ellipse(R(846, 1040, 876, 1080), fill=(226, 184, 86), outline=OL, width=2 * K)
    d.ellipse(R(792, 1042, 800, 1050), fill=OL); d.ellipse(R(820, 1042, 828, 1050), fill=OL); d.arc(R(796, 1052, 824, 1072), 20, 160, fill=OL, width=3 * K)
    d.rectangle(R(760, 1096, 860, 1178), fill=(226, 84, 96))
    d.polygon(R(780, 1200, 840, 1200, 870, 1250, 750, 1250), fill=(120, 84, 60), outline=OL)
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse(R(560, 0, 1300, 900), fill=(255, 250, 220, 90))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(140))); im.save(os.path.join(HERE, "layers", "bg_mesa_maestra.png"))

def pasillo():
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    def rr(b, r, f, w=4): d.rounded_rectangle(R(*b), r * K, fill=f, outline=OL, width=w * K)
    grad(d, 0, 1300, (176, 200, 196), (150, 176, 172))
    d.rectangle(R(0, 820, 1080, 1300), fill=(120, 160, 170)); d.line(R(0, 820, 1080, 820), fill=OL, width=5 * K)
    # suelo en perspectiva
    d.polygon(R(0, 1300, 1080, 1300, 1080, 1920, 0, 1920), fill=(206, 196, 170))
    for i in range(9): d.line(R(540, 1300, -1400 + i * 480, 1920), fill=(188, 176, 150), width=3 * K)
    for y in (1380, 1500, 1680): d.line(R(0, y, 1080, y), fill=(188, 176, 150), width=3 * K)
    # puerta de clase con ventanita
    rr((380, 300, 700, 1300), 8, (110, 140, 190), 8); rr((450, 380, 630, 620), 6, (220, 236, 246), 5)
    d.ellipse(R(640, 800, 670, 830), fill=(240, 200, 80), outline=OL, width=4 * K)
    rr((420, 220, 660, 290), 8, (250, 246, 232), 5); d.text(R(540, 255), "1º B", fill=OL, anchor="mm")
    # perchas con mochilas
    random.seed(3); cols = [(230, 90, 100), (90, 150, 220), (250, 200, 80), (120, 190, 130), (180, 130, 220), (240, 150, 90)]
    for side, xs in ((0, (40, 160, 280)), (1, (780, 900, 1020))):
        for i, x in enumerate(xs):
            d.ellipse(R(x - 10, 700, x + 10, 720), fill=(200, 200, 210), outline=OL, width=3 * K)
            if (side, i) != (1, 1):
                c_ = cols[(i + side * 3) % 6]; rr((x - 48, 720, x + 48, 880), 26, c_, 5); rr((x - 30, 800, x + 30, 860), 12, tuple(int(v * .85) for v in c_), 3)
    # dibujos de la clase en la pared
    for i, x in enumerate((60, 200, 800, 940)):
        d.rectangle(R(x, 360, x + 100, 480), fill=(250, 246, 236), outline=OL, width=3 * K)
        d.ellipse(R(x + 30, 390, x + 70, 430), outline=(220, 90, 90), width=4 * K)
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rectangle(R(0, 0, 1080, 1920), fill=(20, 40, 60, 40))
    im.alpha_composite(g); im.save(os.path.join(HERE, "layers", "bg_pasillo_nina.png"))

def coche():
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    def rr(b, r, f, w=4): d.rounded_rectangle(R(*b), r * K, fill=f, outline=OL, width=w * K)
    grad(d, 0, 1920, (40, 36, 60), (20, 18, 34))
    # ventanilla trasera con lluvia y farolas desenfocadas
    rr((80, 240, 1000, 900), 80, (70, 66, 96), 10); rr((110, 270, 970, 870), 64, (34, 44, 78), 5)
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g); random.seed(9)
    for _ in range(14):
        x, y, r = random.randint(160, 920), random.randint(330, 820), random.randint(18, 50)
        gd.ellipse(R(x - r, y - r, x + r, y + r), fill=random.choice([(255, 196, 110, 170), (255, 150, 90, 140), (180, 200, 255, 120)]))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(14 * K)))
    for _ in range(90):
        x, y = random.randint(120, 960), random.randint(280, 860); d.line(R(x, y, x - 3, y + random.randint(14, 34)), fill=(170, 190, 230), width=2 * K)
    # asiento trasero
    rr((20, 860, 1060, 1500), 90, (74, 62, 86), 9)
    for x in (360, 720): d.line(R(x, 900, x, 1460), fill=(58, 48, 70), width=6 * K)
    rr((0, 1420, 1080, 1920), 60, (62, 52, 74), 9)
    # cinturón
    d.line(R(980, 820, 700, 1500), fill=(36, 34, 46), width=34 * K)
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse(R(-200, 200, 900, 1200), fill=(255, 170, 90, 50))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(160))); im.save(os.path.join(HERE, "layers", "bg_coche_nina.png"))

mesa_maestra(); pasillo(); coche(); print("ok")
