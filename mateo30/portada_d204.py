"""Portada del aviso «¡Toc, toc! Soy Mateo» (primera cuenta): Mateo con la camiseta verde detrás del cristal, mano apoyada,
«¡MATEO SE MUDÓ!» y @mateo.escribe. Distinta a la del otro aviso. Todo dentro de la zona 3:4."""
import os
from PIL import ImageDraw
import render_d204 as V
c = V.escena(0, "feliz", None, hy=700, s=1.2); V.vaho(c, 540, 1180, 380, 150, .7); V.palma(c, 810, 1080, .8); V.cristal(c, 0)
V.rotulo(c, "¡TOC, TOC!", 400, 430, 90, V.VERDE_N, V.CREMA, -5)
d = ImageDraw.Draw(c); f = V.font(V.F_BAL, 112)
for txt, y, col in (("¡ME CAMBIÉ", 1330, V.ORO), ("DE CASA!", 1440, V.CREMA)):
    d.text((540, y), txt, font=f, fill=col, anchor="mm", stroke_width=13, stroke_fill=V.OL)
V.pastilla(c, V.CUENTA, 1560, .78)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_toc_toc.jpg"), quality=93)
c.convert("RGB").crop((90, 300, 990, 1620)).save("/tmp/p204.jpg", quality=80)
