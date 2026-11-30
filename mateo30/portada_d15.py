"""Portada del Día 15: el examen de prueba con MAT y dos rayitas vacías."""
import os, random
from portada_d2 import *
def examen_p(c):
    cx, cy = 742, 640; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); OLc = (29, 22, 48, 255); VD = (63, 174, 74, 255)
    d.rounded_rectangle((cx - 300, cy - 250, cx + 300, cy + 250), 24, fill=(252, 251, 246, 255), outline=OLc, width=9)
    d.rounded_rectangle((cx - 270, cy - 222, cx + 150, cy - 142), 14, fill=(226, 72, 59, 255), outline=OLc, width=6); d.text((cx - 60, cy - 184), "EXAMEN DE PRUEBA", font=font(F_BAL, 40), fill=(255, 253, 244, 255), anchor="mm")
    y0, y1 = cy - 70, cy + 110; xs = [cx - 232 + i * 116 for i in range(5)]
    for pts in ([(xs[0] - 42, y1), (xs[0] - 40, y0), (xs[0], y0 + 110), (xs[0] + 40, y0), (xs[0] + 42, y1)], [(xs[1] - 42, y1), (xs[1], y0), (xs[1] + 42, y1)], [(xs[1] - 24, y1 - 60), (xs[1] + 24, y1 - 60)], [(xs[2] - 46, y0), (xs[2] + 46, y0)], [(xs[2], y0), (xs[2], y1)]):
        d.line(pts, fill=VD, width=22, joint="curve")
        for p in (pts[0], pts[-1]): d.ellipse((p[0] - 11, p[1] - 11, p[0] + 11, p[1] + 11), fill=VD)
    for i, x in enumerate(xs): d.line((x - 46, y1 + 40, x + 46, y1 + 40), fill=(120, 140, 180, 255), width=8)
    for x in xs[3:]: d.text((x, (y0 + y1) / 2 + 6), "?", font=font(F_BAL, 150), fill=(226, 72, 59, 255), anchor="mm")
    c.alpha_composite(lay.rotate(5, center=(cx, cy), resample=Image.BICUBIC))
base(15, examen_p, "timido", "Examen de prueba…", "y se bloqueó en «MAT»").convert("RGB").save(os.path.join(HERE, "portada_mateo_dia15_9x16.jpg"), quality=93)
