import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.argv = [sys.argv[0]]
import render_dn21 as D
import cairocffi as cairo
from PIL import Image
c_s = cairo.ImageSurface(cairo.FORMAT_ARGB32, D.W, D.H); c = cairo.Context(c_s)
D.bg(c, "FFC7D1", "FF9BB0")
c.save(); c.translate(540, 960); c.scale(.80, .80); c.translate(-540, -960)
D.badge(c, 540, 470, 900, 380, D.INK, 1., -.03, 56)
D.txt(c, "LA PALABRA", 540, 395, 118, (255, 255, 255), D.F_ANTON, 1., -.03)
D.txt(c, "QUE NO CABÍA", 540, 525, 118, D.F3(D.YEL), D.F_ANTON, 1., -.03)
D.card(c, 540, 1130, 800, 520, -.03, 1.)
c.save(); c.translate(540, 1130); c.rotate(-.03); c.translate(-540, -1130)
D.letters(c, 9, 0, 4, .5, 1130, big=[(230, 170), (390, 170), (550, 170), (710, 170)], small=[(850, 80), (922, 66)], pr=1.)
for k in range(2): D.glyph(c, D.WORD[4 + k], D.SMALL[k][0], 1150, D.SMALL[k][1], 1., False, D.LCOL[4 + k], D.SMALL[k][1] * .13)
c.restore()
D.heart(c, 860, 1500, 1.3, D.CORAL)
c.restore()
c_s.write_to_png(os.path.join(D.TMP, "cover.png")); Image.open(os.path.join(D.TMP, "cover.png")).convert("RGB").save(os.path.join(HERE, "portada_la_palabra_que_no_cabia.jpg"), quality=92); print("ok")
