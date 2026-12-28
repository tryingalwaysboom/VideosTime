"""Portada de suspense P9, mismo estilo que la de P4 (caja blanca arriba, píldora azul PARTE N)."""
import sys
sys.argv = ["x", "info"]
import render_hosp9 as V
from PIL import Image, ImageDraw, ImageFilter
W, H = V.W, V.H
c = V.sala_nicu(0, 1.35, (700, 950)).filter(ImageFilter.GaussianBlur(9))
c.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, 40)))
V.nino(c, "neutral", 380, 1060, .72, 1.0)
V.telefono(c, 770, 1010, .5, V.pantalla_nicu(1.0), rot=-8, glow=.8)
dd = ImageDraw.Draw(c)
for x, y, r in ((150, 980, 40), (960, 1240, 30)): V.corazon(dd, x, y, r, (255, 90, 120))
d = ImageDraw.Draw(c)
def estrella(x, y, s):
    d.polygon([(x, y - s), (x + s * .3, y - s * .3), (x + s, y), (x + s * .3, y + s * .3), (x, y + s), (x - s * .3, y + s * .3), (x - s, y), (x - s * .3, y - s * .3)], fill=(255, 205, 80))
for x, y, s in ((300, 780, 16), (860, 760, 20), (110, 1250, 22), (980, 1200, 16)): estrella(x, y, s)
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((100, 316, 1000, 716), 56, fill=(30, 30, 60, 60))
c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); d = ImageDraw.Draw(c)
d.rounded_rectangle((90, 300, 990, 700), 56, fill=V.WHITE)
V.text(d, (540, 410), "¿QUÉ LE PASÓ", 124, V.ROJO)
V.text(d, (540, 560), "A SU CORAZÓN?", 120, V.NAVY)
d.rounded_rectangle((272, 1332, 808, 1498), 83, fill=V.WHITE)
d.rounded_rectangle((282, 1342, 798, 1488), 73, fill=(70, 140, 200))
d.text((540, 1415), "PARTE 9", font=V.font(V.F_BAL, 112), fill=V.WHITE, anchor="mm")
out = "/mnt/user-data/outputs/La_lista_del_hospital_P9_portada.jpg"
c.convert("RGB").save(out, quality=92)
