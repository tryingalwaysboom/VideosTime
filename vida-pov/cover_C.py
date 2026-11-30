import os
os.environ["THEME"] = "C"
import make_vida_f as m
from PIL import Image, ImageDraw
import math
W, H = m.W, m.H
fr = m.theme_bg(0, 540, 1000, 0.6, 560)

d = ImageDraw.Draw(fr, "RGBA")
import numpy as np
r2 = np.random.RandomState(4)
for i in range(46):
    x = r2.uniform(0, W); y = r2.uniform(120, 1700); rr = r2.uniform(3, 8)
    d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 245, 210, int(r2.uniform(110, 230))))
m.pb(fr, "happy", 540, 940, 0.8, 0, 3.0)
m.place(fr, m.heart3d(110, (110, 170, 255)), 280, 1000, 1.0, rot=-12, shadow=False)
m.place(fr, m.heart3d(110, (255, 120, 170)), 800, 1000, 1.0, rot=12, shadow=False)
# titulo
f = m.fred(118, 700)
for i, (txt, y) in enumerate([("¿NIÑO", 500), ("O NIÑA?", 620)]):
    lay = Image.new("RGBA", (W, 220), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.text((W / 2, 110), txt, font=f, fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=(36, 22, 76))
    sp, o = m.shadowed(lay, blur=12, off=(0, 10), op=90)
    fr.alpha_composite(sp, (-o, y - 110 - o))
p = m.glass_panel(560, 90, r=45, fill=(255, 196, 120, 255))
pd = ImageDraw.Draw(p)
pd.text((280, 45), "Tú decides su vida", font=m.fred(44, 700), fill=m.INK, anchor="mm")
m.place(fr, p, 540, 1400, 1.0)
fr.alpha_composite(m.vignette())
fr.convert("RGB").save("portada_ep1_tierno_C.jpg", quality=92)
