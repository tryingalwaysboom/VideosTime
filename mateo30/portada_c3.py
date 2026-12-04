"""Portada del Día 3 de «La carta de Mateo»: la pregunta que busca una mamá («¿Tu hijo separa la D en dos letras?») con el error a la vista:
la «IO» tachada y la D bien hecha, en el papel de estraza, junto al nacimiento. Distinta a las del Día 1 y 2. Todo dentro de la zona 3:4."""
import os
from PIL import Image
import render_d103 as V
W, H = V.W, V.H
def g(c): V.calido(c, .7); V.nav(c, "travieso", 860, 640, .9, 0)
c = V.sala3(0, 6, g)
p = V._estraza().copy(); V.crayon(p, [(st, 1) for st in V.IO(185, 1080, 300, 130, 3101)]); V.crayon(p, [(st, 1) for st in V.Dd(700, 1080, 300, 170, 3120)])
V.cruz(p, 330, 1160, .8, 20); V.palomita(p, 785, 1160, .9, 22)
V.paste_rot(c, p.crop((V.EX0 - 20, V.EY0 - 30, V.EX1 + 30, V.EY1 + 40)), 520, 1060, .88, -3)
V.motas(c, 1.0, 26)
V.rotulo(c, "DÍA 3", 300, 420, 110, V.ROJO_N, V.CREMA, -5)
V.rotulo(c, "¿TU HIJO SEPARA LA D", 556, 1470, 70, V.ORO, V.OL, -3)
V.rotulo(c, "EN DOS LETRAS?", 556, 1580, 70, V.CREMA, V.OL, 3)
c.convert("RGB").save(os.path.join(V.HERE, "portada_carta_dia3_9x16.jpg"), quality=93)
c.convert("RGB").crop((0, 240, 1080, 1680)).save("/tmp/portada_c3_grid.jpg", quality=80)
