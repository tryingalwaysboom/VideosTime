import sys, math
import importlib.util
sp = importlib.util.spec_from_file_location('bvideo', '/home/claude/videostime/perro_bosteza/video.py'); B = importlib.util.module_from_spec(sp); sp.loader.exec_module(B)
V = B.V; R = B.R
import cairocffi as cairo
W, H = 1080, 1920
surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf); V.SURF = surf
t = 0.5
c.save(); B.view(c, 520, 800, 1.12)
B.sala(c, t); B.dof(c, 2.6); B.sun_shaft(c, t)
B.dog(c, 320, 1345, 1.0, t, yk=1.0, look=(0.9, -0.35), wag=0.6, warm=0.5)
B.crouch(c, 720, 1326, 0.86, t, yk=1.0)
B.zzz(c, 660, 770, 0.2, 1.0); B.zzz(c, 240, 800, 0.55, 1.0)
c.restore()
V.post()
R.rgrad(c, 540, 960, 700, 1250, [(0, '#000000', 0), (1, '#000000', 0.25)]); c.rectangle(0, 0, W, H); c.fill()
R.lgrad(c, 0, 200, 0, 900, [(0, '#0E1530', 0.0), (0.4, '#0E1530', 0.46), (0.75, '#0E1530', 0.36), (1, '#0E1530', 0)]); c.rectangle(0, 200, W, 700); c.fill()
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
line('¿POR QUÉ TU PERRO', 440, 88); line('BOSTEZA', 572, 112); line('CONTIGO?', 728, 124, hl=True)
B.chip(c, 'No tiene sueño', 540, 1628, 54, bg='#2E7D6B')
surf.write_to_png('portada_perro_bosteza.png')
