"""Portada del Día 12: el calendario con las cruces y un dino en el día de hoy."""
import os, random
from portada_d2 import *
def calendario(c):
    cx, cy = 742, 640; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); OLc = (29, 22, 48, 255); RO = (226, 72, 59, 255); r = random.Random(12)
    d.rounded_rectangle((cx - 300, cy - 290, cx + 300, cy + 290), 22, fill=(252, 251, 246, 255), outline=OLc, width=9)
    d.rounded_rectangle((cx - 300, cy - 290, cx + 300, cy - 170), 22, fill=RO, outline=OLc, width=9); d.text((cx, cy - 228), "30 DÍAS", font=font(F_BAL, 76), fill=(255, 253, 244, 255), anchor="mm")
    for i in range(20):
        x, y = cx - 240 + (i % 5) * 120, cy - 100 + (i // 5) * 110
        d.rectangle((x - 60, y - 55, x + 60, y + 55), fill=(255, 240, 180, 255) if i == 11 else (252, 251, 246, 255), outline=(170, 176, 196, 255), width=4)
        if i < 11: j = lambda: r.uniform(-6, 6); d.line((x - 34 + j(), y - 30 + j(), x + 34 + j(), y + 32 + j()), fill=RO, width=13); d.line((x + 34 + j(), y - 30 + j(), x - 34 + j(), y + 32 + j()), fill=RO, width=13)
        elif i > 11: d.text((x, y), "?", font=font(F_BAL, 60), fill=(190, 194, 208, 255), anchor="mm")
    c.alpha_composite(lay.rotate(4, center=(cx, cy), resample=Image.BICUBIC))
base(12, calendario, "timido", "Vio el calendario y preguntó:", "«¿cuántos días me QUEDAN?»").convert("RGB").save(os.path.join(HERE, "portada_mateo_dia12_9x16.jpg"), quality=93)
