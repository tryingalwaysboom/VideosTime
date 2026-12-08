import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import art_n5 as AN
from art import font, F_ANTON, W, H
c = AN.entrada().copy(); t = AN.teo("hope", 0); q = t.info.get("q", 1); k = .72 / q; t = t.resize((int(t.width * k), int(t.height * k)), Image.BILINEAR); c.alpha_composite(t, (int(540 - t.width / 2), int(900 - t.height / 2)))
b = AN.bota(1); b = b.resize((int(b.width * .5), int(b.height * .5)), Image.BILINEAR); c.alpha_composite(b, (735, 900))
d = ImageDraw.Draw(c)
for txt, y in (("LAS NOTAS", 1340), ("DE TEO", 1460)): d.text((540, y), txt, font=font(F_ANTON, 130), fill=(255, 255, 255), anchor="mm", stroke_width=14, stroke_fill=(29, 22, 48))
c.convert("RGB").save("portada_las_notas_de_teo.jpg", quality=92); print("ok")
