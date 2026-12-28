"""Portada «Maestro Mateo» · Día 4: pizarrón de la serie; el balón con la letra a medias, Mateo con su gorra y la pregunta."""
import sys, os, math; sys.argv = [sys.argv[0], "info"]
import render_d246 as V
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
    d.ellipse((90, 300, 320, 530), fill=V.R_CREMA, outline=V.R_ORO, width=10); d.text((205, 372), "DÍA", font=V.font(V.PB, 44), fill=V.R_MOR, anchor="mm"); d.text((205, 446), "4", font=V.font(V.F_ANTON, 120), fill=(214, 40, 60), anchor="mm")
    d.rounded_rectangle((270, 340, 990, 500), 60, fill=V.R_MOR, outline=V.R_ORO, width=10); d.text((640, 420), "MAESTRO MATEO", font=V.font(V.F_ANTON, 88), fill=V.R_ORO_C, anchor="mm")
    d.ellipse((90, 300, 320, 530), fill=V.R_CREMA, outline=V.R_ORO, width=10); d.text((205, 372), "DÍA", font=V.font(V.PB, 44), fill=V.R_MOR, anchor="mm"); d.text((205, 446), "4", font=V.font(V.F_ANTON, 120), fill=(214, 40, 60), anchor="mm")
    V.nav(c, "travieso", 300, 900, .8, .4)
    V.vasito(c, 760, 930, 1.25, letra=2, rot=5)
    V.rotulo(c, "¿M… O W?", 760, 1270, 80, (226, 44, 60), (255, 250, 236), 4)
    V.rotulo(c, "¿QUÉ SECRETO TRAEN LOS DOS?", 540, 1480, 62, V.ORO, V.OL, -2)
    c = c.crop((0, 0, W, 1580)); bb = c.getbbox(); c = c.crop(bb); k = min(820 / c.width, 1060 / c.height); c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS)
    fondo.alpha_composite(c, ((W - c.width) // 2, (H - c.height) // 2)); fondo.convert("RGB").save(out, quality=93)
if __name__ == "__main__": main(os.path.join(HERE, "portada_maestro_mateo_dia4.jpg"))
