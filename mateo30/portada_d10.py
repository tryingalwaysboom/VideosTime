"""Portada del Día 10: el espejo del baño con MA escrito con labial y la A de cabeza (guía)."""
import os
from portada_d2 import *
def espejo_labial(c):
    cx, cy = 742, 640; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); L = (214, 40, 70, 255)
    d.rounded_rectangle((cx - 330, cy - 260, cx + 330, cy + 260), 40, fill=(236, 190, 120, 255), outline=(29, 22, 48, 255), width=10)
    d.rounded_rectangle((cx - 300, cy - 230, cx + 300, cy + 230), 26, fill=(214, 236, 246, 255), outline=(29, 22, 48, 255), width=7)
    d.polygon([(cx - 190, cy - 226), (cx - 130, cy - 226), (cx - 260, cy + 226), (cx - 296, cy + 226)], fill=(240, 250, 255, 255))
    d.line([(cx - 250, cy + 120), (cx - 244, cy - 120), (cx - 150, cy + 20), (cx - 56, cy - 124), (cx - 50, cy + 122)], fill=L, width=30, joint="curve")
    d.line([(cx + 40, cy - 122), (cx + 140, cy + 124), (cx + 240, cy - 122)], fill=L, width=30, joint="curve"); d.line((cx + 84, cy - 30, cx + 196, cy - 30), fill=L, width=28)
    c.alpha_composite(lay.rotate(4, center=(cx, cy), resample=Image.BICUBIC))
base(10, espejo_labial, "feliz", "Escribió MA en el espejo…", "¡con MI LABIAL!").convert("RGB").save(os.path.join(HERE, "portada_mateo_dia10_9x16.jpg"), quality=93)
