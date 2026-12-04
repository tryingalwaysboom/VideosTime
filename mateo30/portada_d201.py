"""Portada del Día 1 (cuenta nueva): dentro del fuerte de sábanas, Mateo travieso con la linterna; en la hoja, la И tachada y la N bien.
Pregunta que buscaría una mamá. Todo dentro de la zona 3:4 (x 90–990, y 300–1620)."""
import os
from PIL import Image, ImageDraw
import render_d201 as V
W, H = V.W, V.H
def g(c): V.calido(c, .8); V.nav(c, "travieso", 720, 640, 1.0, 0)
c = V.tienda(0, g, 6)
p = V._practica().copy(); V.lapiz_az(p, [(st, 1) for st in V.Ninv(390, 1040, 280, 170, 2141)], 18); V.lapiz_az(p, [(st, 1) for st in V.Nn(700, 1040, 280, 170, 2151)], 18)
V.cruz(p, 390, 900, .7, 20)
d = ImageDraw.Draw(p); d.line((640, 1120, 690, 1165, 790, 1075), fill=(36, 160, 80), width=24, joint="curve")
V.paste_rot(c, p.crop((V.PX0 - 20, V.PY0 - 30, V.PX1 + 30, V.PY1 + 40)), 470, 1060, .86, -4)
V.motas(c, 1.0, 20)
V.rotulo(c, "DÍA 1", 300, 420, 120, V.ROJO_N, V.CREMA, -5)
V.rotulo(c, "¿TU HIJO ESCRIBE", 540, 1440, 74, V.ORO, V.OL, -3)
V.rotulo(c, "LA N AL REVÉS?", 540, 1556, 74, V.CREMA, V.OL, 3)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia1.jpg"), quality=93)
c.convert("RGB").crop((0, 240, 1080, 1680)).save("/tmp/portada_d201_grid.jpg", quality=80)
