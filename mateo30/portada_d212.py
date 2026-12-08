"""Portada del Día 5 v2 (episodio 212): la panadería de papá de noche, papá con gorro, Mateo con su mandilito y la carta
«NADAP / ARAM» toda pegada, etiqueta «DÍA 5» y título en dos líneas. Todo en x 90–990, y 300–1620."""
import os
from PIL import ImageDraw
import render_d212 as V
c = V.panaderia(1.0, 4); V.oscuro(c, .12)
V.papa_g(c, 330, 800, .82, 0, None, "risa", -8)
V.nino(c, "feliz", 730, 870, .64, 0)
V.carta_sost(c, 660, 870, .82, 0, yc=1200)
V.calido(c, .6); V.motas(c, 1.0, 26)
V.rotulo(c, "DÍA 5", 780, 440, 88, V.ROJO_N, V.CREMA, -3)
d = ImageDraw.Draw(c)
for txt, y, col, sz in (("«NADAPARAM»", 1430, V.ORO, 112), ("¿Y ESA M… ES DE MAMÁ?", 1550, V.CREMA, 80)):
    d.text((540, y), txt, font=V.font(V.F_BAL, sz), fill=col, anchor="mm", stroke_width=14, stroke_fill=V.OL)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia5_v2.jpg"), quality=93)
