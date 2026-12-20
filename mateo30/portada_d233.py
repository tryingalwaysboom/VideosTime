"""Portada Día 18 (EP 233): «TEESPERO» escrito con cera en el suelo, Mateo encima; «DÍA 18» y «¿LO ESPERA DESPIERTO?». Centrado y reducido para la cuadrícula."""
import os
from PIL import ImageDraw
import render_d233 as V
T = 0.4
c = V.pasillo(T, 9); V.nav(c, "timido", 540, 900, 1.0, T)
b = V._banda(T).resize((760, 236)); c.paste(b, (160, 1150)); ImageDraw.Draw(c).rounded_rectangle((154, 1144, 926, 1392), 22, outline=(150, 104, 66), width=10)
V.rotulo(c, "DÍA 18", 540, 420, 132, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¿LO ESPERA DESPIERTO?", 540, 1500, 76, V.ORO, V.OL, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia18_te_espero.jpg"), quality=93)
