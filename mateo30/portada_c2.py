"""Portada del Día 2 de «La carta de Mateo»: la «И» al revés en el boleto del camión, tachada, y la N bien hecha al lado.
Distinta a la del Día 1 (naranja de la mochila, el boleto, sin la carta). Todo dentro de la zona 3:4 (x 90-990, y 300-1620)."""
import os
from PIL import Image, ImageDraw
import render_d102 as V
W, H = V.W, V.H
c, _ = V.boleto(0, [(st, 1) for st in V.Ninv(400, 1060, 260, 190, 2130)])
V.plumon(c, [(st, 1) for st in V.Nn(780, 1060, 260, 190, 2140)])
V.cruz(c, 400, 1200, .85, 20); V.palomita(c, 790, 1200, 1.0, 22)
c = V.view(c, 560, 930, 1.04)
V.rotulo(c, "DÍA 2", 560, 420, 130, V.ROJO_N, V.CREMA, -4)
d = ImageDraw.Draw(c); d.rectangle((0, 1300, W, H), fill=(14, 20, 54)); d.line((0, 1300, W, 1300), fill=V.ORO, width=8)
d.text((540, 1400), "¿Tu hijo escribe", font=V.font(V.F_BAL, 88), fill=V.CREMA, anchor="mm", stroke_width=8, stroke_fill=V.OL)
d.text((540, 1515), "la N al revés?", font=V.font(V.F_BAL, 100), fill=V.ORO, anchor="mm", stroke_width=9, stroke_fill=V.OL)
c.convert("RGB").save(os.path.join(V.HERE, "portada_carta_dia2_9x16.jpg"), quality=93)
c.convert("RGB").crop((0, 240, 1080, 1680)).save("/tmp/portada_c2_grid.jpg", quality=80)
