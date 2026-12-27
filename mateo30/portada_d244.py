"""Portada «Maestro Mateo» · Día 3: pizarrón de la serie con otra composición: la hoja dormida grande, cinta morada y oro, Mateo asomado."""
import sys, os, math; sys.argv = [sys.argv[0], "info"]
import render_d244 as V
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
    d.ellipse((770, 300, 1000, 530), fill=V.R_CREMA, outline=V.R_ORO, width=10); d.text((885, 372), "DÍA", font=V.font(V.PB, 44), fill=V.R_MOR, anchor="mm"); d.text((885, 446), "3", font=V.font(V.F_ANTON, 120), fill=(214, 40, 60), anchor="mm")
    # la tabla del repartidor con el recuadro de la firma y el garabato tachado
    d.rounded_rectangle((150, 600, 720, 1330), 22, fill=(255, 253, 246), outline=(120, 110, 100), width=6); d.rounded_rectangle((350, 560, 520, 640), 20, fill=(170, 176, 190), outline=V.OL, width=6)
    d.text((190, 700), "ENTREGA Nº 0412", font=V.font(V.F_ANTON, 44), fill=(90, 90, 104), anchor="lm"); d.rounded_rectangle((190, 760, 680, 1200), 18, outline=(240, 130, 50), width=9); d.text((214, 796), "FIRMA:", font=V.font(V.PB, 34), fill=(240, 130, 50), anchor="lm"); d.line((230, 1140, 640, 1140), fill=(170, 176, 190), width=6)
    d.line([(400 + 22 * math.sin(i * .62) + i * 1.4, 1140 - i * 9.5) for i in range(31)], fill=(150, 150, 164), width=18, joint="curve")
    for a_, b_ in (((330, 880), (540, 1090)), ((540, 880), (330, 1090))): d.line((a_, b_), fill=(255, 250, 236), width=40); d.line((a_, b_), fill=(226, 44, 60), width=26)
    V.reloj(c, 250, 1300, .5, 1.1)
    # Mateo abajo a la derecha, asustado
    V.nav(c, "susto", 800, 1120, .78, .4)
    V.rotulo(c, "¿FIRMÓ A TIEMPO?", 540, 1560, 74, V.ORO, V.OL, -2)
    c = c.crop((0, 0, W, 1640)); bb = c.getbbox(); c = c.crop(bb); k = min(820 / c.width, 1060 / c.height); c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS)
    fondo.alpha_composite(c, ((W - c.width) // 2, (H - c.height) // 2)); fondo.convert("RGB").save(out, quality=93)
if __name__ == "__main__": main(os.path.join(HERE, "portada_maestro_mateo_dia3.jpg"))
