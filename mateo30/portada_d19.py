"""Portada del Día 19: su nombre en el vidrio empañado, con el hueco de la última letra."""
import os
from portada_d2 import *
import render_d19 as V19
def vidrio_p(c):
    v, _ = V19.vidrio(0, V19.nombre(None, 0)); V19.hueco_o(v, 0); im = v.crop((V19.VX0 - 22, V19.VY0 - 22, V19.VX1 + 22, V19.VY1 + 22)).resize((560, 425), Image.LANCZOS).rotate(-5, expand=True, resample=Image.BICUBIC)
    c.alpha_composite(im, (int(745 - im.width / 2), int(640 - im.height / 2)))
base(19, vidrio_p, "feliz", "Lo escribió en el vidrio…", "¡y le faltó una letra!").convert("RGB").save(os.path.join(HERE, "portada_mateo_dia19_9x16.jpg"), quality=93)
