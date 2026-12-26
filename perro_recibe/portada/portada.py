import sys, math
sys.path.insert(0, '/home/claude/videostime/perro_recibe')
import video as V
import render as R
import cairocffi as cairo
W, H = 1080, 1920; PI = math.pi
surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf); V.SURF = surf
t = 0.62
c.save(); V.view(c, 530, 760, 1.05)
V.hall(c, 1.0); V.dof(c, 2.6); V.light_shaft(c, t)
V.human(c, 760, 1300, 0.78, t, look=-1, wave=1.0)
V.dog_front(c, 320, 1345, 1.0, t, look=(0.9, -0.5), mood=1, bounce=64, tilt=-0.07, wag=1, warm=0.5)
for i, (hx_, hy_, s) in enumerate(((150, 900, 26), (520, 860, 30), (470, 1010, 20), (120, 1080, 18), (560, 1120, 16))):
    R.heart(c, hx_, hy_, s)
for i in range(9):
    ang = i * 2.39; rad = 250 + 80 * ((i * 7) % 5) / 5
    R.spark(c, 320 + math.cos(ang) * rad, 1020 + math.sin(ang) * rad * 0.8, 16 + (i % 3) * 5, a=0.9)
c.restore()
V.post()
R.rgrad(c, 540, 960, 700, 1250, [(0, '#000000', 0), (1, '#000000', 0.25)]); c.rectangle(0, 0, W, H); c.fill()
R.lgrad(c, 0, 200, 0, 900, [(0, '#0E1530', 0.0), (0.4, '#0E1530', 0.44), (0.75, '#0E1530', 0.36), (1, '#0E1530', 0)]); c.rectangle(0, 200, W, 700); c.fill()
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
line('¿POR QUÉ', 450, 104); line('TU PERRO TE RECIBE', 580, 88); line('ASÍ?', 734, 132, hl=True)
R.chip(c, 'Aunque salgas 2 minutos', 540, 1626, 52, bg='#2E7D6B')
surf.write_to_png('portada_perro_recibe.png')
