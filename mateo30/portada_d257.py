"""Portada «Maestro Mateo» · Día 7 (El trompo): pizarrón de la serie; Mateo con su gorro de lana (MATEO), el trompo con la T de puntas caídas y la pregunta."""
import sys, os, math; sys.argv = [sys.argv[0], "info"]
import render_d257 as V
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920; HERE = os.path.dirname(os.path.abspath(__file__))
def main(out):
    import random
    fondo = Image.new("RGBA", (W, H), (150, 100, 60, 255)); d = ImageDraw.Draw(fondo); r = random.Random(5)
    for y in range(0, H, 46): d.line((0, y, W, y + r.randint(-6, 6)), fill=(132, 86, 50), width=5)
    d.rounded_rectangle((44, 44, W - 44, H - 44), 40, fill=(38, 96, 74), outline=(96, 60, 34), width=14)
    sm = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sm)
    for i in range(26): x, y = r.randint(80, 1000), r.randint(80, 1840); ds.ellipse((x - 160, y - 50, x + 160, y + 50), fill=(255, 255, 255, 14))
    fondo.alpha_composite(sm.filter(ImageFilter.GaussianBlur(40)))
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.ellipse((90, 300, 320, 530), fill=V.R_CREMA, outline=V.R_ORO, width=10); d.text((205, 372), "DÍA", font=V.font(V.PB, 44), fill=V.R_MOR, anchor="mm"); d.text((205, 446), "8", font=V.font(V.F_ANTON, 120), fill=(214, 40, 60), anchor="mm")
    d.rounded_rectangle((270, 340, 990, 500), 60, fill=V.R_MOR, outline=V.R_ORO, width=10); d.text((640, 420), "MAESTRO MATEO", font=V.font(V.F_ANTON, 88), fill=V.R_ORO_C, anchor="mm")
    d.ellipse((90, 300, 320, 530), fill=V.R_CREMA, outline=V.R_ORO, width=10); d.text((205, 372), "DÍA", font=V.font(V.PB, 44), fill=V.R_MOR, anchor="mm"); d.text((205, 446), "8", font=V.font(V.F_ANTON, 120), fill=(214, 40, 60), anchor="mm")
    V.mateo(c, "travieso", 300, 1010, .6, .4)
    d = ImageDraw.Draw(c); d.rounded_rectangle((498, 588, 982, 912), 40, fill=(18, 20, 28)); d.rounded_rectangle((510, 600, 970, 900), 32, fill=V.VAHO); q = lambda pt: (740 + (pt[0] - 550) * .56, 750 + (pt[1] - 890) * .56)
    for P_ in (V.dens(V.T_PALO), V.dens(V.T_TECHO), V.BOLA, V.dens(V.EME)): V.rastro(c, [q(pt) for pt in P_], 24)
    V.punt(c, [q(pt) for pt in V.dens(V.MANGO, 10)], (226, 44, 60), 12, 1)
    V.lupa(c, 800, 1090, 84)
    V.rotulo(c, "¿Q… O UNA O?", 740, 1370, 62, (226, 44, 60), (255, 250, 236), 3)
    V.rotulo(c, "¿LO APUNTO A LA ESCUELA?", 540, 1640, 56, V.ORO, V.OL, -2)
    c = c.crop((0, 0, W, 1720)); bb = c.getbbox(); c = c.crop(bb); k = min(820 / c.width, 1060 / c.height); c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS)
    fondo.alpha_composite(c, ((W - c.width) // 2, (H - c.height) // 2)); fondo.convert("RGB").save(out, quality=93)
if __name__ == "__main__": main(os.path.join(HERE, "portada_maestro_mateo_dia8.jpg"))
