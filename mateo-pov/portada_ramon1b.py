import os
import render_ramon1b as V
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920
bg = V.R.layer("bg_estudio_ramon").resize((W, H), Image.BILINEAR).convert("RGBA").filter(ImageFilter.GaussianBlur(5))
bg.alpha_composite(Image.new("RGBA", (W, H), (20, 20, 50, 70)))
c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
d.rounded_rectangle((120, 330, 960, 680), 50, fill=(30, 42, 92, 255), outline=(255, 255, 255), width=10)
V.R.text(d, (540, 440), "LA PALABRA", 130, (255, 214, 70), stroke=10, sfill=(10, 14, 40))
V.R.text(d, (540, 590), "QUE TIRABA", 130, (255, 255, 255), stroke=8, sfill=(10, 14, 40))
d.rounded_rectangle((280, 196, 800, 336), 70, fill=(255, 120, 150), outline=(255, 255, 255), width=10)
V.R.text(d, (540, 268), "PARTE 1", 104, (255, 255, 255), stroke=6, sfill=(120, 20, 50))
V.ch(c, "ramon", 400, 1040, 1.0, 0, None, "triste", look=(.5, .5), mano_d=(120, 560), grip_d=.4)
V.ch(c, "tomas", 800, 1200, .66, 0, None, "feliz", look=(-.6, .1))
V.bola(c, 560, 1470, 120, .3, True, 5); V.bola(c, 400, 1520, 80, 1, False, 3); V.bola(c, 720, 1540, 90, 2, False, 8)
k = .8; sm = c.resize((int(W * k), int(H * k)), Image.LANCZOS)
out = bg.copy(); out.alpha_composite(sm, ((W - sm.width) // 2, (H - sm.height) // 2 + 10))
yb = (H - sm.height) // 2 + 10 + sm.height
ImageDraw.Draw(out).rectangle((0, yb - 2, W, H), fill=(112, 76, 54)); ImageDraw.Draw(out).line((0, yb - 2, W, yb - 2), fill=(40, 30, 44), width=6)
out.convert("RGB").save("portada_la_palabra_que_tiraba.jpg", quality=92)
