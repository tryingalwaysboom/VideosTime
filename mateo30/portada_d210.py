"""Portada del Día 5 (episodio 210), estilo cartel: el puesto de piñatas de noche, papá con cara, Mateo con la piñata de sombrero
y la carta «NADA | P / ARA M», etiqueta «DÍA 5» y título en dos líneas. Todo en x 90–990, y 300–1620."""
import os
from PIL import ImageDraw
import render_d210 as V
c = V.mercado(1.0, 4); V.oscuro(c, .15)
V.papa_cara(c, 330, 760, .78, 0, None, "risa")
V.nav(c, "feliz", 700, 760, .9, 0); V.sombrero(c, 700, 760, .9, 0)
V.carta_sost(c, 640, 760, .9, 0, True, True, yc=1180)
V.calido(c, .6); V.motas(c, 1.0, 26)
V.rotulo(c, "DÍA 5", 300, 430, 88, V.ROJO_N, V.CREMA, -3)
d = ImageDraw.Draw(c); f = V.font(V.F_BAL, 130)
for txt, y, col in (("¿M DE…", 1420, V.ORO), ("…MAMÁ?", 1545, V.CREMA)):
    d.text((540, y), txt, font=f, fill=col, anchor="mm", stroke_width=14, stroke_fill=V.OL)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia5.jpg"), quality=93)
