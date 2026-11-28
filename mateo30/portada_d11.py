"""Portada del Día 11: la hoja con MAT y las dos fichas que faltan."""
import os
from portada_d2 import *
def hoja_mat(c):
    cx, cy = 742, 640; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); G = (60, 160, 90, 255); OLc = (29, 22, 48, 255)
    d.rounded_rectangle((cx - 310, cy - 250, cx + 310, cy + 250), 18, fill=(252, 251, 246, 255), outline=OLc, width=9)
    for y in range(int(cy - 170), int(cy + 240), 84): d.line((cx - 300, y, cx + 300, y), fill=(190, 214, 236, 255), width=4)
    x = cx - 190; d.line([(x - 62, cy + 60), (x - 60, cy - 150), (x, cy - 30), (x + 60, cy - 152), (x + 62, cy + 60)], fill=G, width=26, joint="curve")
    x = cx - 20; d.line([(x - 58, cy + 60), (x, cy - 152), (x + 58, cy + 60)], fill=G, width=26, joint="curve"); d.line((x - 32, cy - 10, x + 32, cy - 10), fill=G, width=24)
    x = cx + 150; d.line((x, cy - 140, x, cy + 60), fill=G, width=26); d.line((x - 70, cy - 150, x + 70, cy - 150), fill=G, width=26)
    for i in range(2):
        x = cx - 60 + i * 150; d.rounded_rectangle((x - 56, cy + 110, x + 56, cy + 222), 16, fill=(150, 154, 168, 255), outline=OLc, width=8); d.text((x, cy + 162), "?", font=font(F_BAL, 80), fill=(240, 240, 246, 255), anchor="mm")
    c.alpha_composite(lay.rotate(4, center=(cx, cy), resample=Image.BICUBIC))
base(11, hoja_mat, "feliz", "Escribió MAT y preguntó:", "«¿ya se lo ENSEÑAMOS?»").convert("RGB").save(os.path.join(HERE, "portada_mateo_dia11_9x16.jpg"), quality=93)
