"""Portada Día 9: el parque, Mateo bajando por la resbaladilla tras su carta que vuela; «DÍA 9». Todo centrado en x 90–990, y 300–1620."""
import os
import render_d220 as V
c = V.parque9()
V.nav(c, "susto", 400, 760, .82, 0.4)
V.carta_mini(c, 790, 700, .34, 18, arr=.6)
c = V.view(c, 560, 1000, 1.02)
V.rotulo(c, "DÍA 9", 540, 360, 100, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¡SE LE VOLÓ LA CARTA!", 540, 1560, 80, V.ORO, V.OL, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia9.jpg"), quality=93)
