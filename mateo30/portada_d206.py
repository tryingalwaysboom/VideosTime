"""Portada del Día 2 (cuenta nueva): Mateo en su silla del carro, de noche, con la nariz morada, enseñando la carta con su
primera palabra, «NADA», trazada con el plumón. Título «SU PRIMERA PALABRA A SANTA: ¿NADA?». Paleta morada (el Día 1 era cálida/sábana).
Todo dentro de la zona 3:4 (x 90–990, y 300–1620)."""
import os
from PIL import Image, ImageDraw, ImageFilter
import render_d206 as V
W, H = V.W, V.H
c = V.atras(1.37, "feliz", hy=700, s=1.08, nariz=True)
g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).rectangle((0, 0, W, H), fill=(70, 30, 110, 40)); c.alpha_composite(g)
# la carta con NADA (los trazos reales del vídeo), sostenida delante
p, _ = V.regazo(9.0, 1, 1, 1, a2=(1, 1)); car = p.crop((V.CX0 - 10, V.CY0 - 10, V.CX1 + 10, V.CY0 + 330))
gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((200, 950, 880, 1330), fill=(190, 140, 255, 130)); c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(60)))
V.paste_rot(c, car, 540, 1170, .78, -3)
V.chispas(c, 540, 1160, 0.6, 0.0, 8, 520, 9)
for x, y, rr in ((210, 1000, 28), (880, 1040, 24), (840, 880, 18)): V.estrella(c, x, y, rr, V.ORO, .2)
d = ImageDraw.Draw(c)
V.rotulo(c, "DÍA 2", 250, 350, 80, V.MOR_D, V.CREMA, -3)
d.text((540, 1395), "SU PRIMERA PALABRA A SANTA:", font=V.font(V.F_BAL, 56), fill=V.CREMA, anchor="mm", stroke_width=10, stroke_fill=V.OL)
d.text((540, 1520), "¿«NADA»?", font=V.font(V.F_BAL, 150), fill=V.ORO, anchor="mm", stroke_width=16, stroke_fill=V.OL)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia2.jpg"), quality=93)
c.convert("RGB").crop((90, 300, 990, 1620)).save("/tmp/portada_d206_grid.jpg", quality=80)
