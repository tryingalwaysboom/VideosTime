"""Portada de «¿Dónde está Rex?» Parte 1: el cartel SE BUSCA REX en la madera, polaroid de Mateo llorando en la noche,
sello PARTE 1. Todo centrado dentro de la zona 3:4 (x 90-990, y 300-1620) que TikTok enseña en la cuadrícula."""
import os
import render_drex1 as V
from render_drex1 import *
_madera, sombra = V._madera, V.sombra
def main():
    c = _madera().copy()
    cc = cartel(0, bg_=False, **OK).crop(PAP)
    sombra(c, (120, 560, 560, 1240), 24, 130, 18); paste_rot(c, cc, 335, 900, .48, -4)
    # polaroid: Mateo llorando en su cuarto de noche
    f = cuarto_noche(0); mt(f, "llora", 540, 780, 1.25, 0, blink=False); f = f.crop((150, 330, 930, 1110)).resize((380, 380), Image.LANCZOS)
    pol = Image.new("RGBA", (430, 520), (250, 248, 240, 255)); pol.paste(f, (25, 25))
    dp = ImageDraw.Draw(pol); dp.text((215, 462), "sin Rex", font=font(F_HAND, 64), fill=(60, 60, 70), anchor="mm")
    sombra(c, (610, 640, 960, 1090), 24, 130, 18); paste_rot(c, pol, 790, 860, .82, 6)
    # cinta encima de la polaroid
    t = Image.new("RGBA", (180, 56), (236, 230, 200, 215)); paste_rot(c, t, 795, 640, .8, -10)
    rotulo(c, "¿DÓNDE ESTÁ REX?", 540, 400, 78, ROJO_N, CREMA, -3, f=F_BAL)
    # sello PARTE 1
    s = Image.new("RGBA", (560, 210), (0, 0, 0, 0)); ds = ImageDraw.Draw(s)
    ds.rounded_rectangle((8, 8, 552, 202), 28, outline=(200, 40, 50, 235), width=14)
    ds.text((280, 108), "PARTE 1", font=font(F_ANTON, 150), fill=(200, 40, 50, 235), anchor="mm")
    paste_rot(c, s, 700, 1440, 1.0, -8)
    c.convert("RGB").save(os.path.join(HERE, "portada_donde_esta_rex_parte1.jpg"), quality=93)
main()
