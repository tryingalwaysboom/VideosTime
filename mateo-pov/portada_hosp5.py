"""Portada «La lista del hospital» P5 (segura para la cuadrícula de TikTok)."""
import os, sys, math
sys.argv = ["x", "info"]
import render_hosp5 as V
from PIL import Image, ImageDraw, ImageFilter
W, H = V.W, V.H
c = V.sala_nicu(0, 1.2, (540, 1000)).filter(ImageFilter.GaussianBlur(8))
gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((90, 520, 990, 1300), fill=(255, 240, 160, 170))
c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(50)))
V.nino(c, "feliz", 540, 1010, .82, 0)
V.cartel(c, 540, 690, 92)
V.brillos(c, 540, 690, 430, 1.0, 10)
d = ImageDraw.Draw(c)
# etiqueta roja PARTE 5
d.rounded_rectangle((300, 300, 780, 420), 30, fill=V.ROJO, outline=V.WHITE, width=8)
d.text((540, 362), "PARTE 5", font=V.font(V.F_BAL, 88), fill=V.WHITE, anchor="mm")
# caja blanca del gancho
d.rounded_rectangle((110, 1180, 970, 1410), 34, fill=V.WHITE, outline=V.NAVY, width=8)
V.text(d, (540, 1240), "ELIGIÓ EL NOMBRE", 86, V.NAVY)
V.text(d, (540, 1345), "Y LA ENFERMERA LLORÓ", 66, V.ROJO)
out = "/mnt/user-data/outputs/La_lista_del_hospital_P5_portada.jpg"
c.convert("RGB").save(out, quality=92)
g = c.convert("RGB").crop((0, 240, W, 1680)).resize((270, 360)); g.save("/tmp/grid5.jpg")
print(out)
