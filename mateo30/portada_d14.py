"""Portada del Día 14: la tarjeta de cumpleaños con MAT escrito en betún."""
import os, random
from portada_d2 import *
def tarjeta_p(c):
    cx, cy = 742, 640; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); OLc = (29, 22, 48, 255); RS = (240, 120, 165, 255); r = random.Random(14)
    d.rounded_rectangle((cx - 300, cy - 250, cx + 300, cy + 250), 24, fill=(255, 250, 236, 255), outline=OLc, width=9)
    for i in range(22):
        x, y = r.choice((r.randint(cx - 286, cx - 250), r.randint(cx + 250, cx + 286))), r.randint(cy - 236, cy + 236); d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=((226, 72, 59, 255), (255, 200, 60, 255), (63, 127, 208, 255), RS)[i % 4])
    d.text((cx, cy - 186), "¡FELIZ CUMPLE!", font=font(F_BAL, 60), fill=(226, 72, 59, 255), anchor="mm")
    y0, y1 = cy - 80, cy + 170
    for pts in ([(cx - 230, y1), (cx - 226, y0), (cx - 160, y0 + 150), (cx - 96, y0), (cx - 90, y1)], [(cx - 60, y1), (cx + 6, y0), (cx + 72, y1)], [(cx - 34, y1 - 86), (cx + 46, y1 - 86)], [(cx + 110, y0), (cx + 250, y0)], [(cx + 180, y0), (cx + 180, y1)]):
        d.line(pts, fill=RS, width=30, joint="curve")
        for p in (pts[0], pts[-1]): d.ellipse((p[0] - 15, p[1] - 15, p[0] + 15, p[1] + 15), fill=RS)
    c.alpha_composite(lay.rotate(5, center=(cx, cy), resample=Image.BICUBIC))
base(14, tarjeta_p, "timido", "Todos firmaron la tarjeta…", "él solo puso «MAT»").convert("RGB").save(os.path.join(HERE, "portada_mateo_dia14_9x16.jpg"), quality=93)
