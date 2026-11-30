import os
os.environ["THEME"] = "C"
import make_vida_f as m
from PIL import Image, ImageDraw
import numpy as np
W, H = m.W, m.H
y = np.linspace(0, 1, H)[:, None, None]
def grad(a, b):
    return (np.array(a, np.float32) * (1 - y) + np.array(b, np.float32) * y) * np.ones((H, W, 3), np.float32)
L = grad((24, 24, 80), (70, 60, 150)); R = grad((255, 214, 196), (255, 140, 176))
X = np.arange(W)[None, :, None] * np.ones((H, W, 1))
Yp = np.arange(H)[:, None, None] * np.ones((H, W, 1))
mask = (X < 540 + (Yp - 960) * 0.12).astype(np.float32)
img = (L * mask + R * (1 - mask)).astype(np.uint8)
fr = Image.fromarray(img).convert("RGBA")
d = ImageDraw.Draw(fr, "RGBA")
rs = np.random.RandomState(4)
for i in range(40):
    x = rs.uniform(60, 500); yy = rs.uniform(300, 1500); r = rs.uniform(3, 8)
    d.ellipse((x - r, yy - r, x + r, yy + r), fill=(255, 245, 210, int(rs.uniform(120, 230))))
S = 400
mi = Image.new("RGBA", (S, S), (0, 0, 0, 0)); ImageDraw.Draw(mi).ellipse((S*.1, S*.1, S*.9, S*.9), fill=(255, 214, 110, 255))
cut = Image.new("L", (S, S), 0); ImageDraw.Draw(cut).ellipse((S*.32, S*.02, S*1.0, S*.78), fill=255)
mi.paste((0, 0, 0, 0), (0, 0), cut); mi = mi.resize((220, 220), Image.LANCZOS)
m.place(fr, mi, 330, 520, 1.0, rot=-10, shadow=True)
m.place(fr, m.heart3d(230, (255, 100, 150)), 750, 520, 1.0, rot=10, shadow=True)
def word(txt, cx, cy, col):
    f = m.fred(128, 700)
    lay = Image.new("RGBA", (W, 240), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((cx, 120), txt, font=f, fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=col)
    sp, o = m.shadowed(lay, blur=12, off=(0, 10), op=90)
    fr.alpha_composite(sp, (-o, cy - 120 - o))
word("LUNA", 330, 760, (36, 22, 90)); word("ALMA", 750, 760, (190, 50, 100))
d = ImageDraw.Draw(fr)
d.ellipse((470, 900, 610, 1040), fill=(255, 255, 255, 255), outline=(255, 196, 120, 255), width=10)
d.text((540, 970), "O", font=m.fred(86, 700), fill=m.INK, anchor="mm")
m.place(fr, m.baby_s("happy", 640), 540, 1295, 0.95, shadow=True)
p = m.glass_panel(560, 90, r=45, fill=(255, 196, 120, 255))
ImageDraw.Draw(p).text((280, 45), "Tú decides · Parte 2", font=m.fred(44, 700), fill=m.INK, anchor="mm")
m.place(fr, p, 540, 1545, 1.0)
fr.convert("RGB").save("portada_ep2_B.jpg", quality=92)
