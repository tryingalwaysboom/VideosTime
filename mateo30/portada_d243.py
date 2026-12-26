"""Portada «Maestro Mateo» · Día 2 (versión nueva): pizarrón de la serie con otra composición: la hoja dormida grande, cinta morada y oro, Mateo asomado."""
import sys, os, math; sys.argv = [sys.argv[0], "info"]
import render_d243 as V
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920; HERE = os.path.dirname(os.path.abspath(__file__))
def main(out):
    import random
    fondo = Image.new("RGBA", (W, H), (150, 100, 60, 255)); d = ImageDraw.Draw(fondo); r = random.Random(3)                 # el pizarrón verde con marco de madera de la serie
    for y in range(0, H, 46): d.line((0, y, W, y + r.randint(-6, 6)), fill=(132, 86, 50), width=5)
    d.rounded_rectangle((44, 44, W - 44, H - 44), 40, fill=(38, 96, 74), outline=(96, 60, 34), width=14)
    sm = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sm)
    for i in range(26): x, y = r.randint(80, 1000), r.randint(80, 1840); ds.ellipse((x - 160, y - 50, x + 160, y + 50), fill=(255, 255, 255, 14))
    fondo.alpha_composite(sm.filter(ImageFilter.GaussianBlur(40)))
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    # cinta morada y oro con el título y el día
    d.rounded_rectangle((120, 330, 960, 500), 60, fill=V.R_MOR, outline=V.R_ORO, width=10); d.text((470, 415), "MAESTRO MATEO", font=V.font(V.F_ANTON, 92), fill=V.R_ORO_C, anchor="mm")
    d.ellipse((770, 300, 1000, 530), fill=V.R_CREMA, outline=V.R_ORO, width=10); d.text((885, 372), "DÍA", font=V.font(V.PB, 44), fill=V.R_MOR, anchor="mm"); d.text((885, 446), "2", font=V.font(V.F_ANTON, 120), fill=(214, 40, 60), anchor="mm")
    # la hoja dormida, grande y al centro
    V.hoja2(c, 470, 1010, .86, -5, u=1, fuerte=False, cara="dormida", T=.4)
    # Mateo asomado abajo a la derecha, con el dedo de «shhh»
    V.nav(c, "travieso", 800, 1120, .78, .4); d = ImageDraw.Draw(c); V._dedo(d, [(850, 1480), (826, 1380), (812, 1300), (806, 1236)], 54, 42, (240, 196, 160), (214, 164, 128))
    V.rotulo(c, "¡SHHH!", 300, 640, 96, V.ROJO_N, V.CREMA, -8)
    V.rotulo(c, "¿QUÉ LE DIJO PAPÁ BAJITO?", 540, 1560, 62, V.ORO, V.OL, -2)
    c = c.crop((0, 0, W, 1640)); bb = c.getbbox(); c = c.crop(bb); k = min(820 / c.width, 1060 / c.height); c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS)
    fondo.alpha_composite(c, ((W - c.width) // 2, (H - c.height) // 2)); fondo.convert("RGB").save(out, quality=93)
if __name__ == "__main__": main(os.path.join(HERE, "portada_maestro_mateo_dia2.jpg"))
