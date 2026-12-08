import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import art_n8 as AN
from art import font, F_ANTON, W, H
c = AN.fondo("amarillo", 4).copy()
b = AN.letra("b", "feliz", 0, False, "arriba"); d = AN.letra("d", "duda", 0, False, "abajo")
k = .66; b = b.resize((int(b.width * k), int(b.height * k))); d = d.resize((int(d.width * k), int(d.height * k)))
c.alpha_composite(b, (110, 470)); c.alpha_composite(d, (574, 470))
dr = ImageDraw.Draw(c)
for txt, y, sz in (("¿B o D?", 1290, 150), ("MATEO", 1440, 110)): dr.text((540, y), txt, font=font(F_ANTON, sz), fill=(255, 255, 255), anchor="mm", stroke_width=14, stroke_fill=(29, 22, 48))
c.convert("RGB").save("portada_la_b_y_la_d.jpg", quality=92); print("ok")
