"""Portada del Día 3 de «La carta de Mateo»: la abuela, sorprendida junto al nacimiento, y la carta que ya dice «NADA».
Distinta a las del Día 1 (la hoja con la firma) y del Día 2 (Mateo en el camión). Todo dentro de la zona 3:4 (x 90-990, y 300-1620)."""
import os
from PIL import Image
import render_d103 as V
W, H = V.W, V.H
def g(c): V.calido(c, .8); V.abuela(c, "sorpresa", 720, 640, 1.2, 0)
c = V.sala3(0, 3, g)
k, _ = V.carta_piso(0, V.da_items(), brillo=.8)
V.paste_rot(c, k.crop((V.CX0 - 20, V.CY0 - 20, V.CX1 + 30, V.CY1 + 40)), 400, 1180, .5, -6)
V.motas(c, 1.0, 26)
V.rotulo(c, "DÍA 3", 300, 420, 110, V.ROJO_N, V.CREMA, -5)
V.rotulo(c, "¿LE PIDIÓ «NADA» A SANTA?", 556, 1560, 64, V.ORO, V.OL, -3)
c.convert("RGB").save(os.path.join(V.HERE, "portada_carta_dia3_9x16.jpg"), quality=93)
c.convert("RGB").crop((0, 240, 1080, 1680)).save("/tmp/portada_c3_grid.jpg", quality=80)
