"""Logo / foto de perfil de la cuenta de Mateo, general (sirve para esta serie y las siguientes):
Mateo sonriente con camiseta lisa, un lápiz amarillo y fondo cálido de día. Sin texto, pensado para el círculo de TikTok."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render_d103 as V
W, H = V.W, V.H
c = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(c)
for y in range(H):
    k = y / H; d.line((0, y, W, y), fill=(int(255 - 10 * k), int(214 - 60 * k), int(120 - 50 * k)))
g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(g)
dg.ellipse((140, 300, 940, 1100), fill=(255, 250, 220, 170))
c.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
b = Image.new("RGBA", (W, H), (0, 0, 0, 0)); db = ImageDraw.Draw(b)
for x, y, r, col in ((150, 470, 26, (80, 170, 230)), (930, 860, 30, (90, 190, 120)), (120, 930, 22, (240, 90, 90)),
                     (560, 330, 18, (150, 110, 220)), (230, 1200, 20, (90, 190, 120)), (880, 1210, 22, (80, 170, 230))):
    db.ellipse((x - r, y - r, x + r, y + r), fill=col + (200,))
c.alpha_composite(b.filter(ImageFilter.GaussianBlur(2)))
pl = Image.new("RGBA", (900, 160), (0, 0, 0, 0)); dp = ImageDraw.Draw(pl)
dp.rectangle((120, 30, 740, 130), fill=(255, 200, 40), outline=(40, 26, 40), width=10)
dp.line((130, 80, 735, 80), fill=(235, 170, 20), width=8)
dp.rectangle((740, 30, 800, 130), fill=(190, 190, 200), outline=(40, 26, 40), width=10)
dp.rounded_rectangle((790, 30, 880, 130), 24, fill=(240, 120, 140), outline=(40, 26, 40), width=10)
dp.polygon([(120, 30), (120, 130), (10, 80)], fill=(240, 210, 160)); dp.line([(120, 30), (10, 80), (120, 130)], fill=(40, 26, 40), width=10)
dp.polygon([(48, 63), (48, 97), (10, 80)], fill=(40, 26, 40))
V.paste_rot(c, pl, 770, 680, .55, 50)
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); V.nav(lay, "feliz", 540, 760, 1.25, 0)
a = np.array(lay).astype(int); R_, G_, B_ = a[..., 0], a[..., 1], a[..., 2]
cuerpo = np.zeros(R_.shape, bool); cuerpo[1080:, :] = True
rojo = (R_ > 120) & (G_ < 90) & (B_ < 100); verde = (G_ > R_ + 30) & (B_ < 140)
blanco = (R_ > 225) & (G_ > 225) & (B_ > 225); franja = np.zeros(R_.shape, bool); franja[1270:, :] = True
for m, col in ((rojo & cuerpo, (40, 170, 170)), (rojo & cuerpo & (R_ < 190), (28, 140, 142)), (verde & cuerpo, (40, 170, 170)), (blanco & franja, (40, 170, 170))):
    a[m, 0], a[m, 1], a[m, 2] = col
c.alpha_composite(Image.fromarray(a.clip(0, 255).astype("uint8"), "RGBA"))
sq = c.crop((0, 240, 1080, 1320)).convert("RGB")
sq.save(os.path.join(V.HERE, "logo_mateo.png"))
m = Image.new("L", sq.size, 0); ImageDraw.Draw(m).ellipse((0, 0, 1080, 1080), fill=255)
pv = Image.new("RGB", sq.size, (255, 255, 255)); pv.paste(sq, (0, 0), m); pv.resize((360, 360)).save("/tmp/logo_circulo.png")
