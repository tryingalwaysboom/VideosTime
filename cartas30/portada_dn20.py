import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_dn20 as D
import cairocffi as cairo
from PIL import Image
c_s = cairo.ImageSurface(cairo.FORMAT_ARGB32, D.W, D.H); c = cairo.Context(c_s)
D.bg(c, "FFD84D", "FFB938")
c.save(); c.translate(540, 960); c.scale(.80, .80); c.translate(-540, -960)
D.badge(c, 540, 470, 900, 380, D.INK, 1., -.03, 56)
D.txt(c, "SI TU HIJO", 540, 395, 118, (255, 255, 255), D.F_ANTON, 1., -.03)
D.txt(c, "ESCRIBE ASÍ…", 540, 525, 130, D.F3(D.YEL), D.F_ANTON, 1., -.03)
D.paper(c, 540, 1130, 700, 760, .05, 1.)
D.glyph(c, "S", 540, 1140, 500, 1., True, D.CORAL, 48)
c.set_source_rgb(*D.CORAL); c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(540, 1140, 365, 0, 6.2832); c.stroke()
D.badge(c, 800, 1500, 440, 130, D.GREEN, 1., -.06, 40); D.txt(c, "NORMAL", 800, 1500, 80, (255, 255, 255), D.F_ANTON, 1., -.06)
c.restore()
c_s.write_to_png(os.path.join(D.TMP, "cover.png")); Image.open(os.path.join(D.TMP, "cover.png")).convert("RGB").save(os.path.join(HERE, "portada_si_tu_hijo_escribe_al_reves.jpg"), quality=92); print("ok")
