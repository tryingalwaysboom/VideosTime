import os, sys, math
import render_nina1 as V
from PIL import Image, ImageDraw
W, H = V.W, V.H
c = V.mesa(0, (44, 38, 60)); V.tinte(c, (10, 8, 24), 70)
V.hoja_diario(c, 540, 930, 760, 600, -3, 5, True, dias="Día 40", sz=52)
d = ImageDraw.Draw(c)
d.rounded_rectangle((250, 380, 830, 540), 40, fill=V.ROSA, outline=V.WHITE, width=8)
V.text(d, (540, 462), "PARTE 1", 130, V.WHITE, stroke=0)
V.text(d, (540, 1370), "LA NIÑA QUE", 104, V.WHITE, stroke=9)
V.text(d, (540, 1485), "ESCRIBÍA", 128, V.YEL, stroke=10)
c.convert("RGB").save("portada_la_nina_que_escribia.jpg", quality=92)
