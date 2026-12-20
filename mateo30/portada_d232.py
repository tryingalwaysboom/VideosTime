"""Portada Día 17 (rehecho, EP 232): la nota «POR FAVOR» con la F sin brazos en el portal de noche del jefe; «DÍA 17» y «¿Y SI DICE QUE NO?». Todo centrado y reducido para la cuadrícula."""
import os
import render_d232 as V
T = 0.4
c = V.portal(T, 9)
n = V.nota_vista(T, rot=0).crop((V.NOTA_BOX[0] - 30, V.NOTA_BOX[1] - 30, V.NOTA_BOX[2] + 50, V.NOTA_BOX[3] + 50))
V.paste_rot(c, n, 540, 1010, .8, -4)
V.rotulo(c, "DÍA 17", 540, 560, 132, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¿Y SI DICE QUE NO?", 540, 1470, 88, V.ORO, V.OL, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia17_dos_palabras.jpg"), quality=93)
