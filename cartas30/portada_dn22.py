import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.argv = [sys.argv[0]]
import render_dn22 as D
import cairocffi as cairo
from PIL import Image
c_s = cairo.ImageSurface(cairo.FORMAT_ARGB32, D.W, D.H); c = cairo.Context(c_s)
D.bg(c, "CFE6FF", "9BC7F5")
c.save(); c.translate(540, 960); c.scale(.80, .80); c.translate(-540, -960)
D.badge(c, 540, 400, 900, 380, D.INK, 1., -.03, 56)
D.txt(c, "LA X", 540, 325, 118, (255, 255, 255), D.F_ANTON, 1., -.03)
D.txt(c, "DEL ABUELO", 540, 455, 130, D.F3(D.YEL), D.F_ANTON, 1., -.03)
D.form(c, 540, 1180)
D.glyph(c, "X", 540, 1330, 360, 1., False, D.INK, 44)
c.set_source_rgb(*D.CORAL); c.set_line_width(18); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(540, 1250, 270, 0, 6.2832); c.stroke()
c.restore()
c_s.write_to_png(os.path.join(D.TMP, "cover.png")); Image.open(os.path.join(D.TMP, "cover.png")).convert("RGB").save(os.path.join(HERE, "portada_la_x_del_abuelo.jpg"), quality=92); print("ok")
