"""Portada Día 6 v3: la cocina de noche, papá panadero y Mateo con la carta tapada por un sombrero de charro gigante; «DÍA 6». Todo en x 90–990, y 300–1620."""
import os
from PIL import ImageDraw
import render_d214 as V
c = V.cocina(1.0, 6); V.oscuro(c, .1)
V.papa_g(c, 330, 820, .84, 0, None, "risa", -8)
V.nav(c, "travieso", 730, 880, .66, 0)
V.carta_hat(c, 720, 880, .92, 0, 1150)
V.calido(c, .6); V.motas(c, 1.0, 26)
V.rotulo(c, "DÍA 6", 760, 430, 88, V.ROJO_N, V.CREMA, -3)
d = ImageDraw.Draw(c)
for txt, y, sz, col in (("¿SOMBRERO DE CHARRO", 1470, 76, V.ORO), ("EN LA I?", 1585, 104, V.CREMA)):
    d.text((540, y), txt, font=V.font(V.F_BAL, sz), fill=col, anchor="mm", stroke_width=14, stroke_fill=V.OL)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia6_v3.jpg"), quality=93)
