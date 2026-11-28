"""Portada del Día 10: el espejo del baño con MAMA escrito con labial y el hueco de la tilde en rojo (guía)."""
import os
from portada_d2 import *
def espejo_labial(c):
    cx, cy = 742, 640; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); L = (214, 40, 70, 255)
    d.rounded_rectangle((cx - 330, cy - 260, cx + 330, cy + 260), 40, fill=(236, 190, 120, 255), outline=(29, 22, 48, 255), width=10)
    d.rounded_rectangle((cx - 300, cy - 230, cx + 300, cy + 230), 26, fill=(214, 236, 246, 255), outline=(29, 22, 48, 255), width=7)
    d.polygon([(cx - 190, cy - 226), (cx - 130, cy - 226), (cx - 260, cy + 226), (cx - 296, cy + 226)], fill=(240, 250, 255, 255))
    for i, x in enumerate((cx - 205, cx - 70, cx + 65, cx + 200)):
        if i % 2 == 0: d.line([(x - 52, cy + 100), (x - 50, cy - 90), (x, cy + 20), (x + 50, cy - 92), (x + 52, cy + 100)], fill=L, width=24, joint="curve")
        else: d.line([(x - 50, cy + 100), (x, cy - 92), (x + 50, cy + 100)], fill=L, width=24, joint="curve"); d.line((x - 28, cy + 36, x + 28, cy + 36), fill=L, width=22)
    d.ellipse((cx + 170, cy - 200, cx + 290, cy - 110), outline=(226, 72, 59, 255), width=12)
    c.alpha_composite(lay.rotate(4, center=(cx, cy), resample=Image.BICUBIC))
base(10, espejo_labial, "feliz", "Escribió MAMÁ en el espejo…", "¡con MI LABIAL!").convert("RGB").save(os.path.join(HERE, "portada_mateo_dia10_9x16.jpg"), quality=93)
