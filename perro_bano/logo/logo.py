import math, cairocffi as cairo
PI = math.pi; S = 1024
def hx(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
def col(c, h, a=1.0): c.set_source_rgba(*hx(h, a))
def ell(c, x, y, rx, ry, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * PI); c.restore()
TEAL0, TEAL1 = '#1FA08D', '#0B4F46'
YEL, CAR, CARD, NAVY, NAVYD, CREAM, INK, PINK = '#FFC629', '#E7A65A', '#B36F30', '#55607F', '#3A4563', '#FFF7E8', '#1B2440', '#FF8FA8'
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(surf)
g = cairo.RadialGradient(S / 2, S * 0.42, 40, S / 2, S / 2, S * 0.72); g.add_color_stop_rgba(0, *hx(TEAL0)); g.add_color_stop_rgba(1, *hx(TEAL1))
c.set_source(g); c.rectangle(0, 0, S, S); c.fill()
cx, cy = 512, 520
# bocadillo amarillo
def bubble(dx=0, dy=0):
    c.new_path(); c.arc(cx + dx, 500 + dy, 392, 0, 2 * PI); c.fill()
    c.new_path(); c.move_to(250 + dx, 740 + dy); c.line_to(176 + dx, 902 + dy); c.line_to(390 + dx, 850 + dy); c.close_path(); c.fill()
c.push_group(); col(c, '#062E29'); bubble(0, 16); c.pop_group_to_source(); c.paint_with_alpha(0.35)
g = cairo.LinearGradient(0, 110, 0, 900); g.add_color_stop_rgba(0, *hx('#FFD95A')); g.add_color_stop_rgba(1, *hx('#FFB81A'))
c.set_source(g); bubble()
R = 250
# oreja de perro (detrás)
col(c, CARD); ell(c, cx - 232, cy + 6, 86, 176, 0.16); c.fill()
col(c, '#8F5522', 0.35); ell(c, cx - 214, cy + 30, 40, 120, 0.16); c.fill()
# oreja de gato (detrás)
c.move_to(cx + 96, cy - 214); c.curve_to(cx + 150, cy - 280, cx + 214, cy - 318, cx + 240, cy - 322); c.curve_to(cx + 262, cy - 250, cx + 262, cy - 150, cx + 236, cy - 70); c.close_path(); col(c, NAVYD); c.fill()
c.move_to(cx + 140, cy - 214); c.curve_to(cx + 170, cy - 250, cx + 204, cy - 274, cx + 222, cy - 280); c.curve_to(cx + 234, cy - 232, cx + 232, cy - 170, cx + 216, cy - 120); c.close_path(); col(c, PINK); c.fill()
# cabeza partida
c.save(); c.rectangle(0, 0, cx, S); c.clip(); col(c, CAR); c.arc(cx, cy, R, 0, 2 * PI); c.fill(); c.restore()
c.save(); c.rectangle(cx, 0, S, S); c.clip(); col(c, NAVY); c.arc(cx, cy, R, 0, 2 * PI); c.fill()
col(c, NAVYD); c.set_line_width(22); c.set_line_cap(cairo.LINE_CAP_ROUND)             # rayas del gato
for dx, y0, y1 in ((52, -236, -176), (104, -220, -168)): c.move_to(cx + dx, cy + y0); c.line_to(cx + dx * 0.92, cy + y1); c.stroke()
for dy in (-10, 44): c.move_to(cx + 246, cy + dy); c.line_to(cx + 196, cy + dy + 8); c.stroke()
c.restore()
# sombra suave inferior y brillo
c.save(); c.arc(cx, cy, R, 0, 2 * PI); c.clip()
g = cairo.LinearGradient(0, cy + 60, 0, cy + R); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.05, 0.08, 0.15, 0.22)
c.set_source(g); c.rectangle(cx - R, cy, 2 * R, R); c.fill(); c.restore()
col(c, '#FFFFFF', 0.35); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(cx, cy, R - 26, PI * 1.1, PI * 1.36); c.stroke()
# mancha del ojo del perro
col(c, CARD); ell(c, cx - 112, cy - 42, 78, 84, -0.15); c.fill()
# hocico
col(c, '#0A1020', 0.12); ell(c, cx, cy + 112, 156, 118); c.fill()
col(c, CREAM); ell(c, cx, cy + 102, 154, 116); c.fill()
# ojos
col(c, INK); c.arc(cx - 112, cy - 42, 38, 0, 2 * PI); c.fill()
col(c, '#FFFFFF'); c.arc(cx - 126, cy - 56, 13, 0, 2 * PI); c.fill(); col(c, '#FFFFFF', 0.7); c.arc(cx - 98, cy - 26, 6, 0, 2 * PI); c.fill()
col(c, CREAM); c.arc(cx + 112, cy - 42, 46, 0, 2 * PI); c.fill()
col(c, '#9BDB4D'); c.arc(cx + 112, cy - 42, 39, 0, 2 * PI); c.fill()
col(c, INK); ell(c, cx + 112, cy - 42, 15, 31); c.fill()
col(c, '#FFFFFF'); c.arc(cx + 100, cy - 58, 11, 0, 2 * PI); c.fill()
# nariz y boca
col(c, INK); c.move_to(cx - 40, cy + 34); c.curve_to(cx - 40, cy + 12, cx + 40, cy + 12, cx + 40, cy + 34); c.curve_to(cx + 30, cy + 72, cx - 30, cy + 72, cx - 40, cy + 34); c.fill()
col(c, '#FFFFFF', 0.45); ell(c, cx - 12, cy + 30, 13, 6); c.fill()
col(c, INK); c.set_line_width(11); c.set_line_cap(cairo.LINE_CAP_ROUND)
c.move_to(cx, cy + 66); c.line_to(cx, cy + 98); c.stroke()
c.move_to(cx - 64, cy + 112); c.curve_to(cx - 44, cy + 140, cx - 8, cy + 134, cx, cy + 98); c.curve_to(cx + 8, cy + 134, cx + 44, cy + 140, cx + 64, cy + 112); c.stroke()
# lengua (lado del perro)
col(c, PINK); c.move_to(cx - 50, cy + 136); c.curve_to(cx - 56, cy + 196, cx - 2, cy + 196, cx - 6, cy + 134); c.curve_to(cx - 20, cy + 140, cx - 36, cy + 142, cx - 50, cy + 136); c.fill()
col(c, '#E86A86'); c.set_line_width(5); c.move_to(cx - 28, cy + 146); c.line_to(cx - 29, cy + 176); c.stroke()
# bigotes (lado del gato)
col(c, CREAM); c.set_line_width(8)
for dy, ex, ey in ((70, 318, 44), (100, 330, 104), (130, 312, 160)): c.move_to(cx + 150, cy + dy); c.line_to(cx + ex, cy + ey); c.stroke()
# línea central
col(c, INK, 0.16); c.set_line_width(5); c.move_to(cx, cy - R + 6); c.line_to(cx, cy - 8); c.stroke()
surf.write_to_png('logo_tumascota_explicada.png')
