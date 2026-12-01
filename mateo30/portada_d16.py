"""Portada del Día 16: la E con cinco palitos, tachada."""
import os, random
from portada_d2 import *
def e_fea_p(c):
    cx, cy = 742, 640; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); OLc = (29, 22, 48, 255); VD = (63, 174, 74, 255); VT = (30, 112, 52, 255)
    d.rounded_rectangle((cx - 300, cy - 250, cx + 300, cy + 250), 24, fill=(252, 251, 246, 255), outline=OLc, width=9)
    d.line((cx - 260, cy + 190, cx + 260, cy + 190), fill=(120, 140, 180, 255), width=8)
    x0, y0, y1 = cx - 110, cy - 180, cy + 170
    d.line([(x0, y0), (x0, y1)], fill=VD, width=26)
    for i in range(5):
        y = y0 + i * (y1 - y0) / 4; d.line([(x0, y), (x0 + 210, y)], fill=VD, width=24); d.ellipse((x0 + 198, y - 12, x0 + 222, y + 12), fill=VD)
    d.line([(cx - 190, cy - 210), (cx + 190, cy - 110), (cx - 180, cy - 10), (cx + 190, cy + 90), (cx - 170, cy + 190)], fill=VT, width=22, joint="curve")
    c.alpha_composite(lay.rotate(5, center=(cx, cy), resample=Image.BICUBIC))
base(16, e_fea_p, "enojado", "Le puso 5 palitos a la E…", "¡y la tachó!").convert("RGB").save(os.path.join(HERE, "portada_mateo_dia16_9x16.jpg"), quality=93)
