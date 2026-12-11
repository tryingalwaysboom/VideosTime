import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0]]
import render_dn15 as D
from PIL import Image, ImageDraw
W, H = D.W, D.H
c = D.sala(True); D.estrellas(c, 0.3, 8, 4); D.luna(c, 880, 760, .8)
D.abuela(c, 0.0, "N1_hook", 540, 800, .85)
D.sobre(c, 540, 1130, 1.0, -4, 1.5)
c = c.convert("RGBA")
D.tag(c, "EL SOBRE DE LA ABUELA", 540, 330, (130, 80, 160), -3, 62)
D.tag(c, "PARTE 1", 540, 1500, (226, 72, 74), 2, 120)
c.convert("RGB").save(os.path.join(HERE, "portada_sobre_abuela.jpg"), quality=92); print("ok")
