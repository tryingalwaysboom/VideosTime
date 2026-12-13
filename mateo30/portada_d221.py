"""Portada Día 10: Mateo dormido en el coche dentro del autolavado; «DÍA 10» y «¿P DE QUÉ?». Centrado en x 90–990, y 300–1620."""
import os
import render_d221 as V
c = V.asiento(0.3); V.mateo_dorm(c, "neutral", 540, 960, .95, 0.3, 1, 6); V.zzz(c, 780, 760, .2, .9)
c = V.view(c, 540, 1000, 1.02)
V.rotulo(c, "DÍA 10", 540, 360, 100, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¿P DE QUÉ?", 540, 1520, 110, V.ORO, V.OL, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia10.jpg"), quality=93)
