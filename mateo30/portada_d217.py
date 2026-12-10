"""Portada Día 7: la lavandería de noche, calcetines volando, Mateo con la carta «NADA PARA MÍ.» (con su punto) y papá con su gorro; «DÍA 7». Todo en x 90–990, y 300–1620."""
import os
from PIL import ImageDraw
import render_d217 as V
c = V.lava(1.0, 5); V.oscuro(c, .08)
V.papa_g(c, 320, 820, .82, 0, None, "emocion", -6)
V.nav(c, "feliz", 740, 880, .66, 0)
V.carta_sost(c, 740, 880, .9, 0, mi="MÍ", yc=1140)
for i, (x, y, r) in enumerate(((950, 640, 25), (140, 1500, 40), (950, 1500, -20))): V.calcetin(c, x, y, .6, r, V.SOCKS[i])
V.calido(c, .6); V.motas(c, 1.0, 26)
V.rotulo(c, "DÍA 7", 760, 430, 88, V.ROJO_N, V.CREMA, -3)
d = ImageDraw.Draw(c)
for txt, y, sz, col in (("¿QUÉ PIDIÓ", 1470, 92, V.ORO), ("EL NIÑO?", 1585, 104, V.CREMA)):
    d.text((540, y), txt, font=V.font(V.F_BAL, sz), fill=col, anchor="mm", stroke_width=14, stroke_fill=V.OL)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia7.jpg"), quality=93)
