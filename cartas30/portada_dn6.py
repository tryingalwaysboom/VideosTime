import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import art_n6 as AN
from art import font, F_ANTON, W, H
c = AN.interior().copy()
def put(im, cx, cy, s):
    q = im.info.get("q", 1); k = s / q; im = im.resize((int(im.width * k), int(im.height * k)), Image.BILINEAR); c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
r = AN.ramon("smile", 0); put(r, 740, 880, .56)
cnt = AN.interior().crop((0, 1120, W, H)); c.alpha_composite(cnt.crop((0, 0, W, 220)), (0, 1120)) if False else None
m = Image.open(os.path.join("..", "mateo30", "layers", "mateo_travieso.png")).convert("RGBA"); m.info["q"] = 2; put(m, 330, 870, .44)
AN.trazo(c, "M", 410, 300, 260, 190, 1.0, (255, 226, 120), 22, True, 1.0)
d = ImageDraw.Draw(c)
for txt, y in (("MATEO Y EL", 1340), ("SEÑOR RAMÓN", 1470)): d.text((540, y), txt, font=font(F_ANTON, 118), fill=(255, 255, 255), anchor="mm", stroke_width=14, stroke_fill=(29, 22, 48))
c.convert("RGB").save("portada_mateo_y_el_senor_ramon.jpg", quality=92); print("ok")
