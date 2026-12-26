import sys, math
sys.path.insert(0, '/home/claude/videostime/perro_bano/v2')
import render as R
import cairocffi as cairo
PI = math.pi
GL, GB, GD = '#D3D9E4', '#A3ADBF', '#6F7A90'
def cat_front(c, x, y, s, tilt=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    # cuerpo
    R.lgrad(c, -150, 0, 150, 0, [(0, GL, 1), (0.45, GB, 1), (1, GD, 1)])
    c.move_to(-62, -290); c.curve_to(-130, -200, -138, -40, -80, -10); c.line_to(80, -10); c.curve_to(138, -40, 130, -200, 62, -290); c.close_path(); c.fill()
    R.lgrad(c, -60, 0, 70, 0, [(0, '#FFFFFF', 1), (1, '#E3E8F0', 1)])
    c.move_to(-44, -280); c.curve_to(-74, -200, -62, -80, 0, -60); c.curve_to(62, -80, 74, -200, 44, -280); c.close_path(); c.fill()
    c.save(); c.move_to(-62, -290); c.curve_to(-130, -200, -138, -40, -80, -10); c.line_to(80, -10); c.curve_to(138, -40, 130, -200, 62, -290); c.close_path(); c.clip()
    R.lgrad(c, 0, -290, 0, -180, [(0, '#3E475A', 0.45), (1, '#3E475A', 0)]); c.rectangle(-150, -300, 300, 130); c.fill(); c.restore()
    R.lgrad(c, 0, -302, 0, -270, [(0, '#9B7BFF', 1), (1, '#5A3FC0', 1)]); R.rr(c, -70, -302, 140, 30, 15); c.fill()
    R.ball(c, 0, -262, 17, 17, '#FFF3A6', '#FFD03A', '#C9941A')
    c.save(); c.translate(0, -300); c.rotate(tilt); c.translate(0, -100)
    # orejas
    for sx in (-1, 1):
        R.lgrad(c, sx * 40, -190, sx * 120, -60, [(0, GL, 1), (1, GD, 1)])
        c.move_to(sx * 40, -92); c.curve_to(sx * 70, -150, sx * 110, -196, sx * 128, -200); c.curve_to(sx * 136, -150, sx * 132, -80, sx * 116, -30); c.close_path(); c.fill()
        R.col(c, '#FFB3C0'); c.move_to(sx * 66, -100); c.curve_to(sx * 86, -140, sx * 106, -166, sx * 116, -170); c.curve_to(sx * 120, -136, sx * 116, -96, sx * 106, -64); c.close_path(); c.fill()
    R.ball(c, 0, 0, 132, 116, '#E4E9F1', GB, '#7C879C', lx=-0.34, ly=-0.52)
    c.save(); R.ell(c, 0, 0, 132, 116); c.clip()
    R.col(c, GD, 0.75); c.set_line_width(13); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for dx in (-30, 0, 30): c.move_to(dx, -112); c.line_to(dx * 0.8, -74 + abs(dx) * 0.3); c.stroke()
    for sx in (-1, 1):
        for dy in (-6, 26): c.move_to(sx * 132, dy); c.line_to(sx * 100, dy + 6); c.stroke()
    R.rgrad(c, 0, 140, 20, 150, [(0, '#3E475A', 0.35), (1, '#3E475A', 0)]); c.rectangle(-140, 20, 280, 100); c.fill()
    c.restore()
    R.col(c, '#FFFFFF', 0.45); c.set_line_width(7); c.arc(0, 0, 118, PI * 1.08, PI * 1.4); c.stroke()
    R.ball(c, -30, 50, 46, 38, '#FFFFFF', '#F4F6FA', '#D3D9E4'); R.ball(c, 30, 50, 46, 38, '#FFFFFF', '#F4F6FA', '#D3D9E4')
    for sx in (-1, 1):
        ex, ey = sx * 52, -14
        R.col(c, '#FFFFFF', 0.5); R.ell(c, ex, ey + 2, 30, 31); c.fill()
        R.ball(c, ex, ey, 26, 27, '#C8F27A', '#6FBF3A', '#2F7F2A', lx=0.1, ly=0.5)
        R.col(c, '#141B14'); R.ell(c, ex, ey, 11, 20); c.fill()
        R.col(c, '#FFFFFF'); c.arc(ex - 9, ey - 11, 8, 0, 2 * PI); c.fill(); R.col(c, '#FFFFFF', 0.7); c.arc(ex + 8, ey + 10, 3.5, 0, 2 * PI); c.fill()
    R.lgrad(c, 0, 20, 0, 44, [(0, '#FF9FB3', 1), (1, '#E86A86', 1)]); c.move_to(-17, 24); c.curve_to(-8, 18, 8, 18, 17, 24); c.curve_to(10, 42, -10, 42, -17, 24); c.fill()
    R.col(c, '#5A4250'); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(0, 42); c.line_to(0, 52); c.stroke(); c.move_to(-28, 58); c.curve_to(-18, 70, -4, 66, 0, 52); c.curve_to(4, 66, 18, 70, 28, 58); c.stroke()
    R.col(c, '#FFFFFF', 0.95); c.set_line_width(4)
    for sx in (-1, 1):
        for i, dy in enumerate((-8, 6, 22)): c.move_to(sx * 62, 44 + dy * 0.5); c.line_to(sx * 150, 30 + dy * 1.6); c.stroke()
    R.col(c, '#FF8FA3', 0.3); R.ell(c, -86, 34, 20, 13); c.fill(); R.ell(c, 86, 34, 20, 13); c.fill()
    c.restore(); c.restore()
S = 1024
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(surf)
R.rgrad(c, S/2, S*0.42, 60, S*0.78, [(0, '#5FD0BF', 1), (0.6, '#2FA391', 1), (1, '#1F7566', 1)]); c.rectangle(0, 0, S, S); c.fill()
for i in range(12):
    a = i * PI / 6; R.col(c, '#FFFFFF', 0.05); c.move_to(S/2, S*0.5); c.arc(S/2, S*0.5, S, a, a + PI/12); c.close_path(); c.fill()
c.save(); c.arc(S/2, S/2, S/2, 0, 2*PI); c.clip()
R.dog_front(c, 338, 1085, 1.1, 0.9, look=(0.35, -0.4), mood=1, tilt=-0.1, wag=0)
cat_front(c, 700, 1100, 1.1, tilt=0.1)
c.restore()
bx, by, br = 512, 232, 104
R.col(c, '#000000', 0.18); c.arc(bx + 5, by + 10, br, 0, 2*PI); c.fill()
R.rgrad(c, bx, by, 10, br*1.2, [(0, '#FFE680', 1), (1, '#FFC21F', 1)], fx=bx - 40, fy=by - 50); c.arc(bx, by, br, 0, 2*PI); c.fill()
R.col(c, '#FFC21F'); c.move_to(bx - 36, by + 90); c.line_to(bx, by + 150); c.line_to(bx + 36, by + 90); c.close_path(); c.fill()
R.text(c, '?', bx + 2, by + 58, 164, '#1F2A44')
surf.write_to_png('logo_tumascota_explicada.png')
