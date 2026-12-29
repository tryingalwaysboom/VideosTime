"""Portada «Maestro Mateo» · Día 6 (El permiso): pizarrón de la serie; el permiso con la P al revés, Mateo y la pregunta."""
import sys, os, math; sys.argv = [sys.argv[0], "info"]
import render_d253 as V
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
    d.ellipse((90, 300, 320, 530), fill=V.R_CREMA, outline=V.R_ORO, width=10); d.text((205, 372), "DÍA", font=V.font(V.PB, 44), fill=V.R_MOR, anchor="mm"); d.text((205, 446), "6", font=V.font(V.F_ANTON, 120), fill=(214, 40, 60), anchor="mm")
    d.rounded_rectangle((270, 340, 990, 500), 60, fill=V.R_MOR, outline=V.R_ORO, width=10); d.text((640, 420), "MAESTRO MATEO", font=V.font(V.F_ANTON, 88), fill=V.R_ORO_C, anchor="mm")
    d.ellipse((90, 300, 320, 530), fill=V.R_CREMA, outline=V.R_ORO, width=10); d.text((205, 372), "DÍA", font=V.font(V.PB, 44), fill=V.R_MOR, anchor="mm"); d.text((205, 446), "6", font=V.font(V.F_ANTON, 120), fill=(214, 40, 60), anchor="mm")
    hj = Image.new("RGBA", (460, 600), (0, 0, 0, 0)); dh = ImageDraw.Draw(hj); dh.rounded_rectangle((10, 10, 450, 590), 22, fill=V.PAPEL, outline=V.OL, width=10); dh.rectangle((40, 50, 420, 84), fill=(60, 110, 200))
    V.pez(hj, 320, 160, .3, 1.0, wd=9); dh.line((200, 250, 200, 520), fill=V.TINTA, width=30); pts = [(200 - 130 * math.cos(-math.pi / 2 + math.pi * i_ / 30), 318 + 68 * math.sin(-math.pi / 2 + math.pi * i_ / 30)) for i_ in range(31)]; dh.line(pts, fill=V.TINTA, width=30, joint="curve")
    [dh.ellipse((x - 15, y - 15, x + 15, y + 15), fill=V.TINTA) for x, y in ((200, 250), (200, 520))]; dh.text((350, 430), "9?", font=V.font(V.F_ANTON, 150), fill=(226, 44, 60), anchor="mm")
    hj = hj.rotate(6, resample=Image.BICUBIC, expand=True); c.alpha_composite(hj, (110, 580))
    V.nav(c, "timido", 790, 900, .62, .4)
    V.rotulo(c, "¿P… O 9?", 330, 1330, 76, (226, 44, 60), (255, 250, 236), -3)
    V.rotulo(c, "¿QUIÉN FIRMÓ MIS BOLETAS?", 540, 1640, 58, V.ORO, V.OL, 2)
    c = c.crop((0, 0, W, 1720)); bb = c.getbbox(); c = c.crop(bb); k = min(820 / c.width, 1060 / c.height); c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS)
    fondo.alpha_composite(c, ((W - c.width) // 2, (H - c.height) // 2)); fondo.convert("RGB").save(out, quality=93)
if __name__ == "__main__": main(os.path.join(HERE, "portada_maestro_mateo_dia6.jpg"))
