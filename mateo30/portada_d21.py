"""Portada del Día 21 (final): los dos nombres, uno junto al otro."""
import os
from portada_d2 import *
import render_d21 as V21
def tarjetas(c):
    V21.paste_rot(c, V21._tarj_mini("MATEO"), 700, 560, .5, -5); V21.paste_rot(c, V21._tarj_mini("BRUNO"), 790, 760, .5, 4)
base(21, tarjetas, "feliz", "FINAL: le enseñó a escribir", "¡al que se burlaba de él!").convert("RGB").save(os.path.join(HERE, "portada_mateo_dia21_9x16.jpg"), quality=93)
