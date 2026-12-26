import sys, math
sys.path.insert(0, '/home/claude/videostime/perro_bano/v2')
import render as R
import cairocffi as cairo
S = 1024
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(surf)
R.rgrad(c, S/2, S*0.42, 60, S*0.78, [(0, '#5FD0BF', 1), (0.6, '#2FA391', 1), (1, '#1F7566', 1)]); c.rectangle(0, 0, S, S); c.fill()
# rayos suaves
for i in range(12):
    a = i * math.pi / 6; R.col(c, '#FFFFFF', 0.05); c.move_to(S/2, S*0.5); c.arc(S/2, S*0.5, S, a, a + math.pi/12); c.close_path(); c.fill()
c.save(); c.arc(S/2, S/2, S/2, 0, 2*math.pi); c.clip()
R.dog_front(c, S/2 - 10, S + 250, 1.72, 0.9, look=(0.25, -0.5), mood=1, tilt=0.12, wag=0)
c.restore()
# burbuja con interrogación
bx, by, br = 742, 268, 112
R.col(c, '#000000', 0.18); c.arc(bx + 5, by + 10, br, 0, 2*math.pi); c.fill()
R.rgrad(c, bx, by, 10, br*1.2, [(0, '#FFE680', 1), (1, '#FFC21F', 1)], fx=bx - 40, fy=by - 50); c.arc(bx, by, br, 0, 2*math.pi); c.fill()
R.col(c, '#FFC21F'); c.move_to(bx - 86, by + 56); c.line_to(bx - 128, by + 128); c.line_to(bx - 30, by + 100); c.close_path(); c.fill()
R.text(c, '?', bx + 2, by + 62, 176, '#1F2A44')
surf.write_to_png('logo_tumascota_explicada.png')
