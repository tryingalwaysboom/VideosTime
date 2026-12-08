"""Portada del Día 6 (episodio 211), estilo cartel: detrás del telón rojo, papá con su gorro de panadero, Mateo disfrazado de borrego
con la carta «NADA / PARA MÍ», etiqueta «DÍA 6» y título en dos líneas. Todo en x 90–990, y 300–1620."""
import os
from PIL import ImageDraw
import render_d211 as V
c = V.telon(1.0, 4, estrella_k=.9); V.oscuro(c, .12)
V.papa_g(c, 340, 780, .84, 0, None, "risa", -10)
V.oveja(c, "feliz", 730, 860, .64, 0, orejas=.6)
V.carta_sost(c, 660, 860, .82, 0, mi=True, yc=1200)
V.calido(c, .6); V.motas(c, 1.0, 26)
V.rotulo(c, "DÍA 6", 780, 440, 88, V.ROJO_N, V.CREMA, -3)
d = ImageDraw.Draw(c); f = V.font(V.F_BAL, 118)
for txt, y, col in (("¿NADA PARA ÉL…?", 1430, V.ORO), ("¿ENTONCES QUÉ PIDE?", 1550, V.CREMA)):
    d.text((540, y), txt, font=V.font(V.F_BAL, 86 if y > 1500 else 108), fill=col, anchor="mm", stroke_width=14, stroke_fill=V.OL)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia6.jpg"), quality=93)
