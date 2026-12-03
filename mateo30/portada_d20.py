"""Portada del Día 20: su nombre en tinta, en la hoja de la agenda."""
import os
from portada_d2 import *
import render_d20 as V20
def hoja_p(c):
    v, _ = V20.mesa20(0, V20.nombre20(), peso=1); im = v.crop((V20.HX0 - 40, V20.HY0 - 40, V20.HX1 + 40, V20.HY1 + 50)).resize((560, 425), Image.LANCZOS).rotate(-5, expand=True, resample=Image.BICUBIC)
    c.alpha_composite(im, (int(745 - im.width / 2), int(640 - im.height / 2)))
base(20, hoja_p, "feliz", "Lo escribió en papel…", "¡y Bruno le pidió ayuda!").convert("RGB").save(os.path.join(HERE, "portada_mateo_dia20_9x16.jpg"), quality=93)
