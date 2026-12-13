import os, sys; sys.argv = [sys.argv[0]]
import render_dn17 as D
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920; HERE = os.path.dirname(os.path.abspath(__file__))
bg = D.bg_sala().filter(ImageFilter.GaussianBlur(9)); bg.alpha_composite(Image.new("RGBA", (W, H), (10, 8, 40, 90)))
gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((120, 560, 960, 1400), fill=(255, 200, 130, 150)); bg.alpha_composite(gl.filter(ImageFilter.GaussianBlur(90)))
c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
d.rounded_rectangle((90, 330, 990, 650), 44, fill=(0, 0, 0, 90)); d.rounded_rectangle((80, 320, 980, 640), 44, fill=(46, 22, 54, 245), outline=(255, 214, 120, 255), width=8)
d.text((530, 420), "PAPÁ NOEL", font=D.font(D.F_ANTON, 120), fill=(255, 255, 255, 255), anchor="mm")
d.text((530, 540), "escribe la d al revés", font=D.font(D.F_AND, 64), fill=(255, 214, 120, 255), anchor="mm")
D.spr(c, D.mimg("mateo_enojado"), 330, 1330, .78, -2)
D.put(c, D.note_img(560, 720, hl=True), 790, 1020, .72, 9, key=("cov_note",), off=16, blur=16)
d.ellipse((650, 1330, 740, 1420), fill=(214, 64, 70, 255), outline=(29, 22, 48, 255), width=6); d.text((695, 1377), "?", font=D.font(D.F_ANTON, 70), fill=(255, 255, 255, 255), anchor="mm")
d.rectangle((0, 1540, W, H), fill=(92, 58, 44, 255)); d.rectangle((0, 1540, W, 1556), fill=(60, 36, 30, 255))
SC = .82; c2 = c.resize((int(W * SC), int(H * SC)), Image.LANCZOS); bg.alpha_composite(c2, ((W - c2.width) // 2, (H - c2.height) // 2))
bg.convert("RGB").save(os.path.join(HERE, "portada_mateo_oyo_a_papa_noel.jpg"), quality=92); print("ok")
