"""Portada Día 6 v2: pastorela, papá con gorro y Mateo borrego con la carta «NADA / PARA MI» sin tilde; «DÍA 6». Todo en x 90–990, y 300–1620."""
import os
from PIL import ImageDraw
import render_d213 as V
c = V.telon(1.0, 4, estrella_k=.9); V.oscuro(c, .12)
V.papa_g(c, 330, 800, .86, 0, None, "sorpresa", -8)
V.oveja(c, "susto", 730, 880, .64, 0, orejas=.9)
V.carta_sost(c, 690, 880, .92, 0, mi="MI", yc=1130)
V.calido(c, .6); V.motas(c, 1.0, 26)
V.rotulo(c, "DÍA 6", 760, 430, 88, V.ROJO_N, V.CREMA, -3)
d = ImageDraw.Draw(c)
for txt, y, sz, col in (("«PARA MI»…", 1465, 112, V.ORO), ("¿MI QUÉ?", 1585, 104, V.CREMA)):
    d.text((540, y), txt, font=V.font(V.F_BAL, sz), fill=col, anchor="mm", stroke_width=14, stroke_fill=V.OL)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia6_v2.jpg"), quality=93)
