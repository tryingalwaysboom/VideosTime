import os
os.environ.setdefault("GUION", "guion_ramon1"); os.environ.setdefault("VOZDIR", "voz_ramon1")
import render_ramon1 as V
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920
bg = V.R.layer("bg_cole_ramon").resize((W, H), Image.BILINEAR).convert("RGBA").filter(ImageFilter.GaussianBlur(5))
bg.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, 70)))
c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
d.rounded_rectangle((150, 330, 930, 640), 50, fill=(30, 42, 92, 255), outline=(255, 255, 255), width=10)
V.R.text(d, (540, 440), "LA X", 190, (255, 214, 70), stroke=10, sfill=(10, 14, 40))
V.R.text(d, (540, 575), "DEL ABUELO", 110, (255, 255, 255), stroke=8, sfill=(10, 14, 40))
d.rounded_rectangle((280, 196, 800, 336), 70, fill=(255, 120, 150), outline=(255, 255, 255), width=10)
V.R.text(d, (540, 268), "PARTE 1", 104, (255, 255, 255), stroke=6, sfill=(120, 20, 50))
V.ch(c, "ramon", 420, 1010, 1.0, 0, None, "feliz", mano_d=(120, 560), grip_d=.4)
V.ch(c, "tomas", 790, 1190, .66, 0, None, "feliz")
V.papel(c, 540, 1380, 520, 320, -4, titulo="FIRMA")
d = ImageDraw.Draw(c)
for a, b in (((380, 1330), (560, 1460)), ((560, 1330), (380, 1460))): d.line((a, b), fill=(214, 40, 56), width=34)
for a, b in (((380, 1330), (560, 1460)), ((560, 1330), (380, 1460))): d.ellipse((a[0] - 17, a[1] - 17, a[0] + 17, a[1] + 17), fill=(214, 40, 56))
k = .8; sm = c.resize((int(W * k), int(H * k)), Image.LANCZOS)
out = bg.copy(); out.alpha_composite(sm, ((W - sm.width) // 2, (H - sm.height) // 2 + 10))
yb = (H - sm.height) // 2 + 10 + sm.height
ImageDraw.Draw(out).rectangle((0, yb - 2, W, H), fill=(198, 192, 180)); ImageDraw.Draw(out).line((0, yb - 2, W, yb - 2), fill=(40, 30, 44), width=6)
out.convert("RGB").save("portada_la_x_del_abuelo_v4.jpg", quality=92)
