"""Fondos nuevos de la Parte 4: puerta de casa (exterior, mañana gris) y cocina de noche. 2160x3840."""
import os, random
from PIL import Image, ImageDraw, ImageFilter
K = 2; W, H = 1080 * K, 1920 * K; HERE = os.path.dirname(os.path.abspath(__file__)); OL = (30, 26, 44)
def R(*a): return [v * K for v in a]
def puerta():
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    def rr(b, r, f, w=4): d.rounded_rectangle(R(*b), r * K, fill=f, outline=OL, width=w * K)
    d.rectangle(R(0, 0, 1080, 1920), fill=(214, 196, 170))                      # fachada
    for y in range(40, 1500, 60):
        for x in range(-60 if (y // 60) % 2 else 0, 1080, 120): d.rectangle(R(x, y, x + 116, y + 56), outline=(196, 176, 150), width=2 * K)
    rr((200, 260, 880, 1520), 14, (120, 70, 52), 10)                               # marco
    rr((240, 300, 840, 1500), 8, (156, 92, 66), 8)                                 # puerta
    for b in ((290, 360, 790, 760), (290, 840, 790, 1440)): rr(b, 10, (144, 84, 60), 5)
    d.ellipse(R(760, 900, 800, 940), fill=(230, 190, 90), outline=OL, width=4 * K)
    rr((560, 1100, 760, 1170), 6, (200, 200, 206), 5); d.line(R(580, 1135, 740, 1135), fill=(60, 60, 70), width=6 * K)  # ranura buzón
    rr((40, 900, 180, 1060), 10, (40, 90, 70), 6)                                  # buzón verde lateral
    d.rectangle(R(0, 1520, 1080, 1920), fill=(150, 146, 140)); d.rectangle(R(160, 1520, 920, 1580), fill=(120, 116, 110), outline=OL, width=4 * K)
    rr((330, 1600, 750, 1720), 16, (170, 60, 60), 5)                               # felpudo
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rectangle(R(0, 0, 1080, 1920), fill=(60, 70, 90, 60))
    im.alpha_composite(g); im.save(os.path.join(HERE, "layers", "bg_puerta_casa.png"))
def cocina():
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    def rr(b, r, f, w=4): d.rounded_rectangle(R(*b), r * K, fill=f, outline=OL, width=w * K)
    d.rectangle(R(0, 0, 1080, 1300), fill=(196, 210, 200))
    for x in range(0, 1080, 60):
        for y in range(520, 860, 60): d.rectangle(R(x, y, x + 58, y + 58), fill=(230, 236, 232), outline=(200, 210, 206), width=K)
    rr((40, 160, 1040, 500), 10, (220, 200, 160), 6)                               # armarios
    for x in (40, 290, 540, 790): d.line(R(x + 250, 160, x + 250, 500), fill=OL, width=4 * K); d.ellipse(R(x + 220, 320, x + 236, 336), fill=OL)
    rr((700, 560, 1000, 840), 8, (40, 50, 80), 6); d.ellipse(R(900, 600, 950, 650), fill=(240, 240, 220))  # ventana noche + luna
    rr((-20, 860, 1100, 960), 6, (170, 150, 130), 6)                               # encimera
    d.rectangle(R(0, 1240, 1080, 1920), fill=(178, 130, 90)); rr((-20, 1180, 1100, 1270), 10, (200, 150, 104), 7)  # mesa
    d.ellipse(R(820, 1060, 960, 1200), fill=(250, 250, 250), outline=OL, width=5 * K)   # plato
    rr((120, 1060, 220, 1190), 10, (230, 120, 110), 5)                             # taza
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse(R(100, -200, 980, 700), fill=(255, 220, 150, 110))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(140)))
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rectangle(R(0, 0, 1080, 1920), fill=(20, 20, 50, 60)); im.alpha_composite(g)
    im.save(os.path.join(HERE, "layers", "bg_cocina_noche.png"))
puerta(); cocina(); print("ok")
