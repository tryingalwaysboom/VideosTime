import render_nina5 as V
from PIL import Image, ImageDraw
c = V.comi(0, 0, 1.15, 1.15, .5, .45, 1); V.tinte(c, (8, 10, 30), 120)
V.examen(c, 540, 900, .85, -6, 1.0, True)
V.lupa(c, 575, 1095, 150, c.copy(), 1.6)
d = ImageDraw.Draw(c)
d.rounded_rectangle((320, 360, 760, 480), 34, fill=(40, 90, 200), outline=V.WHITE, width=7)
V.text(d, (540, 422), "PARTE 5", 100, V.WHITE, stroke=0)
V.text(d, (540, 1445), "NO LO ESCRIBIÓ", 100, V.WHITE, stroke=10)
V.text(d, (540, 1595), "UNA NIÑA", 130, V.YEL, stroke=10)
c.convert("RGB").save("portada_la_nina_que_escribia_P5.jpg", quality=92)
