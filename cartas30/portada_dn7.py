import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import art_n7 as AN
from art import font, F_ANTON, W, H
c = AN.mesa().copy()
def put(im, cx, cy, s):
    q = im.info.get("q", 1); k = s / q; im = im.resize((int(im.width * k), int(im.height * k)), Image.BILINEAR); c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
m = Image.open(os.path.join("..", "mateo30", "layers", "mateo_travieso.png")).convert("RGBA"); m.info["q"] = 2; put(m, 340, 960, .46); c.alpha_composite(AN.mesa().crop((0, 1200, W, H)), (0, 1200))
e = AN.enie_saluda(0.4); k = 1.35; e = e.resize((int(e.width * k), int(e.height * k)), Image.BILINEAR); c.alpha_composite(e, (int(740 - e.width / 2), int(800 - e.height / 2)))
d = ImageDraw.Draw(c)
for txt, y in (("LA Ñ", 1380), ("DE MATEO", 1510)): d.text((540, y), txt, font=font(F_ANTON, 118), fill=(255, 255, 255), anchor="mm", stroke_width=14, stroke_fill=(29, 22, 48))
c.convert("RGB").save("portada_la_enie_de_mateo.jpg", quality=92); print("ok")
