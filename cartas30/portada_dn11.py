import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = [sys.argv[0]]
import render_dn11 as D
from PIL import ImageDraw
from art import font, F_ANTON
c = D.bg_juego(1.0, 0)
D.spr(c, D.duck(3, 0.3, "happy"), 620, 640, .95, 4)
D.mat(c, 0.5, "K1_pato", "susto", 330, 900, .62, bob=False)
dr = ImageDraw.Draw(c, "RGBA")
dr.rounded_rectangle((190, 1250, 890, 1500), 40, fill=(29, 22, 48, 235))
D.tag(c, "¡MI B SE VOLVIÓ…", 540, 300, (226, 72, 74), -3, 84)
dr.text((540, 1375), "¡UN PATO!", font=font(F_ANTON, 150), fill=(255, 255, 255), anchor="mm", stroke_width=12, stroke_fill=(29, 22, 48))
c.convert("RGB").save("portada_pato.jpg", quality=92); print("ok")
