"""Portada Día 14: la fila del buzón de Santa; Mateo con la carta en el pecho junto al buzón abierto y el reno gigante saludando; «DÍA 14» y «¿POR QUÉ NO LA MANDA?»."""
import os
import render_d225 as V
T = 0.5
c = V.mall(T, 3); V.reno(c, 260, 820, .5, T); V.buzon(c, 800, 1000, .72, T, abierto=1)
V.nav(c, "timido", 480, 900, .85, T); V.mano_carta(c, 500, 1420, .62, -4)
c = V.view(c, 540, 1000, 1.04)
V.rotulo(c, "DÍA 14", 540, 360, 104, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¿POR QUÉ NO LA MANDA?", 540, 1560, 76, V.ORO, V.OL, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia14.jpg"), quality=93)
