"""Portada Día 8 v2: la carta de cerca, TRA dentro de la hoja y la E colgando fuera, sobre la mesa; la estrella dorada; «DÍA 8». Todo en x 90–990, y 300–1620."""
import os
from PIL import ImageDraw
import render_d219 as V
c = V.carta11(1.0, tra2=1, e_out=1, ang=-32, star_xy=(600, 1236), brillo=.0)
c = V.vx(c, 770, 1004, 1.15)
d = ImageDraw.Draw(c)
V.rotulo(c, "DÍA 8", 540, 350, 100, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¡SE SALIÓ DE LA HOJA!", 540, 1480, 80, V.ORO, V.OL, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia8_v2.jpg"), quality=93)
