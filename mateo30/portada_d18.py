"""Portada del Día 18: las hojas escondidas, con su nombre en todas."""
import os
from portada_d2 import *
import render_d18 as V18
def hojas_p(c):
    for seed, dx, dy, rot, s in ((33, -60, -170, -10, .62), (35, 60, 0, 7, .66), (31, -40, 170, -4, .7)):
        im = V18._mini18(seed); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS).rotate(rot, expand=True, resample=Image.BICUBIC)
        c.alpha_composite(im, (int(760 + dx - im.width / 2), int(650 + dy - im.height / 2)))
base(18, hojas_p, "timido", "Esconde 12 hojas…", "¡debajo de su cama!").convert("RGB").save(os.path.join(HERE, "portada_mateo_dia18_9x16.jpg"), quality=93)
