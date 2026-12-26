import sys, math
sys.path.insert(0, '/home/claude/videostime/perro_bano/v2')
import render as R
import cairocffi as cairo
W, H = 1080, 1920
surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf)
t = 4.05
c.save(); c.translate(540, 960); c.scale(1.0, 1.0); c.translate(-540, -886)
c.rectangle(-110, -100, 1300, 2140); c.clip(); R.z_door.__globals__['T'] = dict(R.T, pesado=99, vigila=99, L03=99, medido=99, bonito=99)
R.z_door(c, t); c.restore()
R.rgrad(c, 540, 960, 700, 1250, [(0, '#000000', 0), (1, '#000000', 0.25)]); c.rectangle(0, 0, W, H); c.fill()
# degradado para que el titular se lea
R.lgrad(c, 0, 200, 0, 900, [(0, '#0E1530', 0.0), (0.4, '#0E1530', 0.42), (0.75, '#0E1530', 0.38), (1, '#0E1530', 0)]); c.rectangle(0, 200, W, 700); c.fill()
def line(s, y, size, hl=False):
    w = R.tw(c, s, size)
    if hl:
        pad = 30; R.col(c, '#000000', 0.3); R.rr(c, 540 - w / 2 - pad + 4, y - size * 0.86 + 10, w + pad * 2, size * 1.22, 26); c.fill()
        R.lgrad(c, 0, y - size, 0, y + size * 0.3, [(0, '#FFE27A', 1), (1, '#FFC21F', 1)]); R.rr(c, 540 - w / 2 - pad, y - size * 0.86, w + pad * 2, size * 1.22, 26); c.fill()
        R.text(c, s, 540, y, size, '#141B3A')
    else:
        for dx, dy in ((0, 7), (0, 0)):
            R.font(c, size); c.move_to(540 - w / 2 + dx, y + dy); c.text_path(s)
            if dy: R.col(c, '#0E1530', 0.9); c.set_line_width(22); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
            else:
                R.col(c, '#0E1530'); c.set_line_width(18); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); R.col(c, '#FFFFFF'); c.fill()
line('¿POR QUÉ', 460, 104); line('TU PERRO TE SIGUE', 590, 92); line('AL BAÑO?', 742, 128, hl=True)
R.chip(c, 'No es por pesado', 540, 1548, 54, bg='#2E7D6B')
surf.write_to_png('portada_perro_bano.png')
