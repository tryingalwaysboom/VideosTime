import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = [sys.argv[0]]
import render_dn13 as D
from PIL import ImageDraw
from art import font, F_ANTON
c = D.room(False); D.oscuro(c, .08)
D.tag(c, "MI HIJO DE 4 AÑOS", 540, 400, (226, 72, 74), -3, 78)
D.mat(c, 0.5, "N1_hook", "feliz", 430, 815, .82, bob=False)
D.sock(c, 840, 990, .78, 16)
dr = ImageDraw.Draw(c, "RGBA")
dr.rounded_rectangle((150, 1160, 930, 1500), 40, fill=(29, 22, 48, 235))
for txt, y, sz in (("«SE LO REGALÉ»", 1260, 104), ("¿DE VERDAD?", 1396, 104)):
    dr.text((540, y), txt, font=font(F_ANTON, sz), fill=(255, 255, 255), anchor="mm", stroke_width=12, stroke_fill=(29, 22, 48))
c.convert("RGB").save("portada_hugo.jpg", quality=92); print("ok")
