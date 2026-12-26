import render_nina6 as V
from PIL import Image, ImageDraw
# Mismo estilo que las portadas de la P4 y la P5: escena de fondo, caja roja «PARTE N» arriba, 2 líneas abajo (blanca + amarilla)
c = V.patio(0, 0, 1.3, 1.3, .5, .6, 1); V.tinte(c, (10, 10, 30), 90)
V.ch(c, "otra", 700, 900, .8, 0, None, "llora", look=(-.3, .3))
V.ch(c, "nina", 460, 980, .95, 0, None, "o", look=(0, 0), abre=.8, brow_l=(-.4, -.6), brow_r=(-.4, -.6), mano_i=(-430, 240), mano_d=(430, 240), grip_i=0, grip_d=0)
d = ImageDraw.Draw(c)
d.rounded_rectangle((250, 380, 830, 540), 40, fill=(206, 22, 36), outline=V.WHITE, width=8)
V.text(d, (540, 462), "PARTE 6", 130, V.WHITE, stroke=0)
V.text(d, (540, 1380), "SU PRIMERA", 130, V.WHITE, stroke=11)
V.text(d, (540, 1530), "PALABRA", 150, V.YEL, stroke=11)
c.convert("RGB").save("portada_la_nina_que_escribia_P6.jpg", quality=92)
