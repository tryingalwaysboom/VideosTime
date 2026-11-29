"""Portada del Día 13: el termómetro con 38,5° y un dino."""
import os
from portada_d2 import *
def termometro(c):
    cx, cy = 742, 640; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); OLc = (29, 22, 48, 255)
    d.rounded_rectangle((cx - 300, cy - 110, cx + 230, cy + 110), 100, fill=(246, 248, 252, 255), outline=OLc, width=10)
    d.rounded_rectangle((cx + 210, cy - 30, cx + 330, cy + 30), 28, fill=(190, 196, 214, 255), outline=OLc, width=8)
    d.rounded_rectangle((cx - 250, cy - 72, cx + 70, cy + 72), 22, fill=(236, 80, 66, 255), outline=OLc, width=8)
    d.text((cx - 90, cy), "38,5°", font=font(F_BAL, 104), fill=(255, 253, 244, 255), anchor="mm")
    d.ellipse((cx + 100, cy - 40, cx + 180, cy + 40), fill=(63, 127, 208, 255), outline=OLc, width=7)
    c.alpha_composite(lay.rotate(-12, center=(cx, cy), resample=Image.BICUBIC))
base(13, termometro, "timido", "Tiene fiebre… y me pidió", "«solo UNA letra, mami»").convert("RGB").save(os.path.join(HERE, "portada_mateo_dia13_9x16.jpg"), quality=93)
