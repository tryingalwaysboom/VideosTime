import render_nina5 as V
from PIL import Image, ImageDraw
# Mismo estilo que la portada de la Parte 4: escena de fondo, caja roja «PARTE N» arriba, 2 líneas abajo (blanca + amarilla)
c = V.comi(0, 0, 1.15, 1.15, .5, .45, 1); V.tinte(c, (8, 10, 30), 110)
V.examen(c, 540, 860, .85, -6, 1.0, True)
V.lupa(c, 575, 1055, 150, c.copy(), 1.6)
d = ImageDraw.Draw(c)
d.rounded_rectangle((250, 380, 830, 540), 40, fill=(206, 22, 36), outline=V.WHITE, width=8)
V.text(d, (540, 462), "PARTE 5", 130, V.WHITE, stroke=0)
V.text(d, (540, 1380), "LETRA DE", 130, V.WHITE, stroke=11)
V.text(d, (540, 1530), "ADULTO", 150, V.YEL, stroke=11)
c.convert("RGB").save("portada_la_nina_que_escribia_P5.jpg", quality=92)
