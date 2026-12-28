"""Genera layers/preg_*.png: las poses nav_* con la camiseta amarilla de Mateo Pregunta."""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
H_ = os.path.dirname(os.path.abspath(__file__)); L = os.path.join(H_, "layers"); F = os.path.join(H_, "..", "mateo-pregunta", "Anton-Regular.ttf")
AM, AMO = np.array((250, 196, 40.)), np.array((212, 158, 26.))
for k in sys.argv[1:] or ("neutral", "neutral_hab", "timido", "timido_hab", "feliz", "feliz_hab", "susto", "susto_hab"):
    p = os.path.join(L, f"nav_{k}.png")
    if not os.path.exists(p): print("no hay", k); continue
    a = np.asarray(Image.open(p).convert("RGBA")).astype("float32").copy(); r, g, b = a[..., 0], a[..., 1], a[..., 2]; y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    cuerpo = y > 1400; rojo = cuerpo & (r > 110) & (g < 95) & (b < 100) & (r - g > 70); verde = cuerpo & (g > r + 25) & (g > 70); banda = cuerpo & (y > 1715) & (y < np.where((x > 395) & (x < 1205), 2110, 2048)) & (r > 170) & (g > 160) & (b > 130)
    gris = cuerpo & (y > 1715) & (y < np.where((x > 395) & (x < 1205), 2110, 2048)) & (abs(r - g) < 22) & (r > 95) & (b > 80)
    somb = (x > 1215) & (x < 1400); osc = rojo & (r < 185) & somb | (banda & (r < 225) & somb) | (gris & (r < 225) & somb)
    m = rojo | verde | banda | gris; a[m, :3] = AM; a[osc, :3] = AMO
    im = Image.fromarray(a.astype("uint8"), "RGBA"); d = ImageDraw.Draw(im); cx = 800
    d.text((cx, 1690), "@MateoPregunta", font=ImageFont.truetype(F, 58), fill=(214, 160, 30), anchor="mm"); d.text((cx, 1960), "?", font=ImageFont.truetype(F, 400), fill=(38, 26, 50), anchor="mm")
    im.save(os.path.join(L, f"preg_{k}.png"))
