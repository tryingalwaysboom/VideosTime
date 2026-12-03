"""Portada del Día 2 de «La carta de Mateo»: Mateo en el camión de noche, con las luces de Navidad de la ciudad en la ventana,
enseñando el boleto con la «И» al revés. Estilo de la serie de Navidad (etiquetas de regalo, motas doradas), nada de la temporada anterior.
Todo dentro de la zona 3:4 (x 90-990, y 300-1620)."""
import os
from PIL import Image
import render_d102 as V
W, H = V.W, V.H
def g(c): V.sentado(c, "susto", 540, 760, 1.25, 0)
c = V.bus(1.3, 0, g)
b, _ = V.boleto(0, [(st, 1) for st in V.INV]); V.cruz(b, 860, 720, 1, 22)
tk = b.crop((V.BX0 - 20, V.BY0 - 20, V.BX1 + 30, V.BY1 + 40)); V.paste_rot(c, tk, 560, 1300, .62, 6)
V.motas(c, 1.0, 26)
V.rotulo(c, "DÍA 2", 300, 420, 110, V.ROJO_N, V.CREMA, -5)
V.rotulo(c, "¡LA N AL REVÉS!", 556, 1530, 92, V.ORO, V.OL, -3)
c.convert("RGB").save(os.path.join(V.HERE, "portada_carta_dia2_9x16.jpg"), quality=93)
c.convert("RGB").crop((0, 240, 1080, 1680)).save("/tmp/portada_c2_grid.jpg", quality=80)
