import os, sys; sys.argv = [sys.argv[0]]
import render_dn19 as D
from PIL import Image, ImageDraw
W, H = 1080, 1920; HERE = os.path.dirname(os.path.abspath(__file__))
bg = D.table_bg().convert("RGBA"); D.tint(bg, (255, 226, 170), 20); D.glow(bg, 540, 1050, 620, (255, 226, 170), 140)
c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
d.rounded_rectangle((90, 330, 990, 650), 44, fill=(0, 0, 0, 90)); d.rounded_rectangle((80, 320, 980, 640), 44, fill=(46, 22, 54, 245), outline=(255, 214, 120, 255), width=8)
d.text((530, 420), "IBA A TIRARLO…", font=D.font(D.F_ANTON, 112), fill=(255, 255, 255, 255), anchor="mm")
d.text((530, 540), "hasta que lo giré", font=D.font(D.F_AND, 66), fill=(255, 214, 120, 255), anchor="mm")
D.put(c, D.paper_back(1.0), 540, 1050, .98, -3, key=("cov",), off=18, blur=18)
SC = .82; c2 = c.resize((int(W * SC), int(H * SC)), Image.LANCZOS); bg.alpha_composite(c2, ((W - c2.width) // 2, (H - c2.height) // 2))
bg.convert("RGB").save(os.path.join(HERE, "portada_para_ti_te_kiero.jpg"), quality=92); print("ok")
