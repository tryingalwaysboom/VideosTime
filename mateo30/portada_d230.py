"""Portada Día 17: la nota «POR FAVOR» con la F sin brazos, delante de la puerta del jefe; «DÍA 17» y «¿QUÉ DICE?»."""
import os
import render_d230 as V
T = 0.4
c = V.puerta(T, 8); c.alpha_composite(V.nota_vista(T, rot=-3, arruga=.5))
c = V.view(c, 540, 1000, 1.0)
V.rotulo(c, "DÍA 17", 540, 520, 104, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¿QUÉ DICE AQUÍ?", 540, 1530, 92, V.MORADO, V.CREMA, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia17.jpg"), quality=93)
