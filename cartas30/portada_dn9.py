import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = [sys.argv[0]]
import render_dn9 as D
from PIL import ImageDraw
from art import font, F_ANTON
c = D.room(True, .12)
D.mat(c, 0.5, "L1_hook", "triste", 540, 760, .86, bob=False)
D.lagrimas(c, 0.5, 540, 760, .86, 0)
dr = ImageDraw.Draw(c, "RGBA")
dr.rounded_rectangle((200, 1090, 880, 1420), 40, fill=(29, 22, 48, 235))
D.tag(c, "DÍA 1", 540, 340, (226, 72, 74), -3, 150)
for txt, y, sz in (("¡MAMÁ ME", 1160, 110), ("GRITÓ!", 1315, 150)):
    dr.text((540, y), txt, font=font(F_ANTON, sz), fill=(255, 255, 255), anchor="mm", stroke_width=14, stroke_fill=(29, 22, 48))
c.convert("RGB").save("portada_la_tarea_a_las_9.jpg", quality=92); print("ok")
