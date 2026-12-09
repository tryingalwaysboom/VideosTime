import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = [sys.argv[0]]
import render_dn10 as D
from PIL import ImageDraw
from art import font, F_ANTON
c = D.room(False)
D.mat(c, 0.5, "M1_hook", "timido", 540, 700, .9, bob=False)
dr = ImageDraw.Draw(c, "RGBA")
dr.rounded_rectangle((210, 1060, 870, 1420), 40, fill=(29, 22, 48, 235))
D.tag(c, "TODO EL DÍA", 540, 330, (226, 72, 74), -3, 90)
for txt, y, sz in (("DIJE", 1150, 100), ("«AHORITA»", 1290, 120)):
    dr.text((540, y), txt, font=font(F_ANTON, sz), fill=(255, 255, 255), anchor="mm", stroke_width=12, stroke_fill=(29, 22, 48))
c.convert("RGB").save("portada_ahorita.jpg", quality=92); print("ok")
