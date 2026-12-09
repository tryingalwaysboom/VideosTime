import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = [sys.argv[0]]
import render_dn12 as D
from PIL import ImageDraw
from art import font, F_ANTON
c = D.room(False); D.oscuro(c, .1)
D.tag(c, "MI HIJO ME ESCRIBIÓ…", 540, 370, (226, 72, 74), -3, 78)
D.spr(c, D.nota_im(circ=1.0), 540, 790, .78, -3)
dr = ImageDraw.Draw(c, "RGBA")
dr.rounded_rectangle((170, 1180, 910, 1520), 40, fill=(29, 22, 48, 235))
for txt, y, sz in (("¿LA CORRIGES", 1280, 110), ("O LA DEJAS?", 1418, 110)):
    dr.text((540, y), txt, font=font(F_ANTON, sz), fill=(255, 255, 255), anchor="mm", stroke_width=12, stroke_fill=(29, 22, 48))
c.convert("RGB").save("portada_donita.jpg", quality=92); print("ok")
