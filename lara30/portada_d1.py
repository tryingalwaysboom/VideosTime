import os, sys; sys.argv=[sys.argv[0]]
import render_d1 as D, lara_art as A
from PIL import Image, ImageDraw
c = A.cam(A.bg_sala(True), 0, 0, 1.22, 1.22, .5, .5, .5, .5, dur=1).convert("RGBA")
c.alpha_composite(Image.new("RGBA", (1080, 1920), (40, 10, 20, 50)))
D.char(c, "lara", 0, 650, 1150, .78, "sad"); D.char(c, "caio", 0, 290, 1290, .48, "laugh"); D.mesa(c, 1400)
d = ImageDraw.Draw(c)
d.rounded_rectangle((170, 420, 910, 590), 40, fill=(196, 40, 48, 255), outline=(255, 255, 255), width=6)
d.text((540, 505), "FALTA O I…", font=A.font(A.F_ANTON, 110), fill=(255, 255, 255), anchor="mm")
d.text((540, 1510), "DIA 1 DE 30", font=A.font(A.F_ANTON, 84), fill=(255, 222, 72), anchor="mm", stroke_width=8, stroke_fill=(52, 14, 22))
c.convert("RGB").save(os.path.join(D.HERE, "portada_lara_dia1.jpg"), quality=90)
