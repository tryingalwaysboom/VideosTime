"""Portada Día 20 (EP 238): todo dentro de la zona central (la cuadrícula de TikTok recorta arriba, abajo y a los lados)."""
import os
import render_d238 as V
T = 0.4
c = V._mesa20().copy()
V.paste_rot(c, V._mini20("A"), 540, 1010, .78, -5)
V.rotulo(c, "DÍA 20", 540, 560, 112, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¿SE LE VAN PARA ABAJO?", 540, 1400, 56, V.ORO, V.OL, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia20_lugar_de_papa.jpg"), quality=93)
