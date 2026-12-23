import render_nina4 as V
from PIL import Image, ImageDraw
c = V.puerta(0, 0, 1.25, 1.25, .5, .42, 1); V.tinte(c, (10, 6, 20), 110)
V.pintada(c, 1.0, 170, 880, 150, -8)
V.estrella(c, 820, 1110, 110, 12)
d = ImageDraw.Draw(c)
d.rounded_rectangle((250, 380, 830, 540), 40, fill=(206, 22, 36), outline=V.WHITE, width=8)
V.text(d, (540, 462), "PARTE 4", 130, V.WHITE, stroke=0)
V.text(d, (540, 1380), "HAY OTRA", 130, V.WHITE, stroke=11)
V.text(d, (540, 1530), "NIÑA", 150, V.YEL, stroke=11)
c.convert("RGB").save("portada_la_nina_que_escribia_P4.jpg", quality=92)
