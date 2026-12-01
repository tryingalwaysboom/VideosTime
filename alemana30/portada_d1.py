import os, sys; sys.argv = [sys.argv[0]]
import render_d1 as D, art as A
from PIL import Image, ImageDraw
c = A.bg_fenster().convert("RGBA"); c = D.cam(A.bg_stube(True), 0, 0, 1, 0, .5, .5, (1.25, 1.25))
c.alpha_composite(Image.new("RGBA", (1080, 1920), (10, 40, 40, 60)))
p, _ = A.papier("PONI", seed=1, jit=1.8); D.spr(c, p, 540, 1020, .78, -4)
D.char(c, "lena", 0, 330, 1330, .62, "sad"); D.char(c, "finn", 0, 770, 1330, .62, "laugh")
d = ImageDraw.Draw(c)
d.rounded_rectangle((170, 330, 910, 520), 40, fill=(22, 96, 76, 255), outline=(255, 255, 255), width=6)
d.text((540, 425), "NUR EIN P?", font=A.font(A.F_ANTON, 110), fill=(255, 255, 255), anchor="mm")
d.text((540, 1580), "TAG 1 VON 30", font=A.font(A.F_ANTON, 84), fill=(255, 224, 92), anchor="mm", stroke_width=8, stroke_fill=(10, 52, 44))
c.convert("RGB").save(os.path.join(D.HERE, "portada_tag1.jpg"), quality=90)
