import os, sys; sys.argv = [sys.argv[0]]
import render_dn18 as D
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920; HERE = os.path.dirname(os.path.abspath(__file__))
bg = D.table_bg().convert("RGBA"); D.tint(bg, (255, 226, 170), 20); D.glow(bg, 540, 1000, 600, (255, 226, 170), 120)
c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
d.rounded_rectangle((90, 330, 990, 650), 44, fill=(0, 0, 0, 90)); d.rounded_rectangle((80, 320, 980, 640), 44, fill=(46, 22, 54, 245), outline=(255, 214, 120, 255), width=8)
d.text((530, 420), "EL GARABATO", font=D.font(D.F_ANTON, 120), fill=(255, 255, 255, 255), anchor="mm")
d.text((530, 540), "que casi tiro a la basura", font=D.font(D.F_AND, 64), fill=(255, 214, 120, 255), anchor="mm")
D.put(c, D.paper_garabato(1.0, ball=True), 540, 930, .9, -4, key=("cov",), off=18, blur=18)
D.bin_(c, 540, 1530, .8)
SC = .82; c2 = c.resize((int(W * SC), int(H * SC)), Image.LANCZOS); bg.alpha_composite(c2, ((W - c2.width) // 2, (H - c2.height) // 2))
bg.convert("RGB").save(os.path.join(HERE, "portada_garabato_que_casi_tiro.jpg"), quality=92); print("ok")
