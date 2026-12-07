"""Portada del Día 4 (episodio 209), estilo cartel de los Días 1–3: la ventana de noche con la primera estrella,
la abuela con la bufanda espiando con un ojo, Mateo con el crayón naranja, «DÍA 4» y título en dos líneas. Todo en x 90–990, y 300–1620."""
import os
from PIL import Image, ImageDraw, ImageFilter
import render_d209 as V
W, H = V.W, V.H
c = V._cuarto4(6).copy(); V.foquitos(c, 0); V.estrella_v(c, 1.0, 1, 860, 380); V.oscuro(c, .15)
V.abuela(c, "sorpresa", 300, 700, .46, 0); V.venda(c, 300, 700, .46, 0, peek=1.0)
V.nav(c, "travieso", 690, 760, .92, 0); V.manita(c, 900, 1120, .9, True, -14)
V.calido(c, .6)
p = V.carta4(1.0, (1, 1, 1), 1); car = p.crop((V.CX0 - 10, V.CY0 - 10, V.CX1 + 10, V.CY0 + 420))
V.paste_rot(c, car, 560, 1150, .62, 3)
V.motas(c, 1.0, 26)
V.rotulo(c, "DÍA 4", 300, 430, 88, V.ROJO_N, V.CREMA, -3)
d = ImageDraw.Draw(c); f = V.font(V.F_BAL, 124)
for txt, y, col in (("¿NADA PARA…", 1410, V.ORO), ("…QUIÉN?", 1530, V.CREMA)):
    d.text((540, y), txt, font=f, fill=col, anchor="mm", stroke_width=14, stroke_fill=V.OL)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia4.jpg"), quality=93)
