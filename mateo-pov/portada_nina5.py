import render_nina5 as V
from PIL import Image, ImageDraw
c = V.comi(0, 0, 1.15, 1.15, .5, .45, 1); V.tinte(c, (8, 10, 30), 120)
V.examen(c, 540, 800, 1.15, -6, 1.0, True)
V.lupa(c, 590, 1060, 210, c.copy(), 1.6)
d = ImageDraw.Draw(c)
d.rounded_rectangle((250, 120, 830, 280), 40, fill=(40, 90, 200), outline=V.WHITE, width=8)
V.text(d, (540, 202), "PARTE 5", 130, V.WHITE, stroke=0)
V.text(d, (540, 1480), "NO LO ESCRIBIÓ", 112, V.WHITE, stroke=11)
V.text(d, (540, 1625), "UNA NIÑA", 150, V.YEL, stroke=11)
c.convert("RGB").save("portada_la_nina_que_escribia_P5.jpg", quality=92)
