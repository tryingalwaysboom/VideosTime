import cairocffi as cairo, math, json, sys, subprocess, os
W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, 'tiempos.json')))
WORDS = json.load(open(os.path.join(HERE, 'subs.json')))
END = T['end']; PI = math.pi
OX = dict(park=-1300, door=0, lab=1300, base=2600, viena=3900)

def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def sm(x): x = cl(x); return x * x * x * (x * (6 * x - 15) + 10)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def pop(x):
    x = cl(x)
    if x <= 0: return 0
    return max(1e-3, 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2)
def ramp(t, a, d): return cl((t - a) / d)
def lerp(a, b, k): return a + (b - a) * k
def hx(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
def col(c, h, a=1.0): c.set_source_rgba(*hx(h, a))
def rr(c, x, y, w, h, r):
    r = max(0.1, min(r, w / 2, h / 2))
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -PI / 2, 0); c.arc(x + w - r, y + h - r, r, 0, PI / 2)
    c.arc(x + r, y + h - r, r, PI / 2, PI); c.arc(x + r, y + r, r, PI, 1.5 * PI); c.close_path()
def ell(c, x, y, rx, ry, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(max(rx, 1e-3), max(ry, 1e-3)); c.arc(0, 0, 1, 0, 2 * PI); c.restore()
def font(c, size, bold=True):
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
def tw(c, s, size, bold=True):
    font(c, size, bold); return c.text_extents(s)[4]
def text(c, s, x, y, size, color='#FFFFFF', a=1.0, anchor='c', bold=True):
    font(c, size, bold); w = c.text_extents(s)[4]
    if anchor == 'c': x -= w / 2
    elif anchor == 'r': x -= w
    col(c, color, a); c.move_to(x, y); c.show_text(s)
def lgrad(c, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, h, a in stops: g.add_color_stop_rgba(o, *hx(h, a))
    c.set_source(g)
def rgrad(c, x, y, r0, r1, stops, fx=None, fy=None):
    g = cairo.RadialGradient(x if fx is None else fx, y if fy is None else fy, r0, x, y, r1)
    for o, h, a in stops: g.add_color_stop_rgba(o, *hx(h, a))
    c.set_source(g)
def ball(c, x, y, rx, ry, light, base, dark, rot=0, lx=-0.38, ly=-0.48):
    """elipse con volumen: luz arriba-izquierda"""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(max(rx, 1e-3), max(ry, 1e-3))
    g = cairo.RadialGradient(lx, ly, 0.05, 0, 0, 1.25)
    g.add_color_stop_rgba(0, *hx(light)); g.add_color_stop_rgba(0.55, *hx(base)); g.add_color_stop_rgba(1, *hx(dark))
    c.set_source(g); c.arc(0, 0, 1, 0, 2 * PI); c.fill(); c.restore()
def soft_shadow(c, x, y, rx, ry, a=0.35):
    c.save(); c.translate(x, y); c.scale(max(rx, 1e-3), max(ry, 1e-3))
    g = cairo.RadialGradient(0, 0, 0.1, 0, 0, 1); g.add_color_stop_rgba(0, 0.1, 0.06, 0.02, a); g.add_color_stop_rgba(1, 0.1, 0.06, 0.02, 0)
    c.set_source(g); c.arc(0, 0, 1, 0, 2 * PI); c.fill(); c.restore()

# ---------- gráficos ----------
def chip(c, s, x, y, size=44, bg='#1F2A44', fg='#FFFFFF', k=1.0, a=1.0, pad=26):
    if k <= 0: return
    w = tw(c, s, size) + pad * 2; h = size * 1.75
    c.save(); c.translate(x, y); c.scale(k, k)
    col(c, '#000000', 0.2 * a); rr(c, -w / 2 + 3, -h / 2 + 9, w, h, h / 2); c.fill()
    col(c, bg, a); rr(c, -w / 2, -h / 2, w, h, h / 2); c.fill()
    lgrad(c, 0, -h / 2, 0, 0, [(0, '#FFFFFF', 0.22 * a), (1, '#FFFFFF', 0)]); rr(c, -w / 2 + 4, -h / 2 + 4, w - 8, h / 2, h / 2); c.fill()
    text(c, s, 0, size * 0.36, size, fg, a); c.restore()
def xmark(c, x, y, r, k, lw=24):
    if k <= 0: return
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i, (dx, dy) in enumerate(((1, 1), (-1, 1))):
        kk = cl(k * 2 - i)
        if kk <= 0: continue
        for cc, ww in (('#FFFFFF', lw + 12), ('#E5352B', lw)):
            col(c, cc); c.set_line_width(ww)
            c.move_to(x - dx * r, y - dy * r); c.line_to(x - dx * r + 2 * dx * r * kk, y - dy * r + 2 * dy * r * kk); c.stroke()
    c.restore()
def strike(c, s, x, y, size, k):
    if k <= 0: return
    w = tw(c, s, size) + 70; c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND)
    col(c, '#E5352B'); c.set_line_width(9); c.move_to(x - w / 2 + 14, y + 5); c.line_to(x - w / 2 + 14 + (w - 28) * cl(k), y + 5 - 8 * cl(k)); c.stroke()
    c.restore()
def heart(c, x, y, s, color='#FF5C8A', a=1.0):
    c.save(); c.translate(x, y); c.scale(max(s, 1e-3), max(s, 1e-3))
    g = cairo.RadialGradient(-0.4, -0.6, 0.05, 0, 0, 1.6); g.add_color_stop_rgba(0, 1, 0.72, 0.8, a); g.add_color_stop_rgba(1, *hx(color, a)); c.set_source(g)
    c.move_to(0, 0.9); c.curve_to(-1.5, -0.2, -0.75, -1.25, 0, -0.45); c.curve_to(0.75, -1.25, 1.5, -0.2, 0, 0.9); c.fill(); c.restore()
def spark(c, x, y, s, a=1.0, color='#FFD84D'):
    if s <= 0.5: return
    c.save(); c.translate(x, y); col(c, color, a)
    c.move_to(0, -s); c.curve_to(s * .12, -s * .12, s * .12, -s * .12, s, 0); c.curve_to(s * .12, s * .12, s * .12, s * .12, 0, s)
    c.curve_to(-s * .12, s * .12, -s * .12, s * .12, -s, 0); c.curve_to(-s * .12, -s * .12, -s * .12, -s * .12, 0, -s); c.fill()
    col(c, '#FFFFFF', a * 0.8); c.arc(0, 0, s * 0.16, 0, 2 * PI); c.fill(); c.restore()
def hearts_up(c, x, y, t, t0, n=5, spread=160):
    for i in range(n):
        tt = (t - t0 - i * 0.2)
        if tt < 0: continue
        tt = tt % 1.8; k = tt / 1.8
        hxp = x + math.sin(i * 2.4 + tt * 2.2) * spread * 0.35 + (i - (n - 1) / 2) * spread / n
        heart(c, hxp, y - k * 250, 18 + 14 * math.sin(k * PI), a=math.sin(k * PI) ** 0.6)
def source_card(c, l1, l2, t, t0, t1):
    k = eo(ramp(t, t0, 0.35)) * (1 - eo(ramp(t, t1 - 0.25, 0.25)))
    if k <= 0: return
    w = max(tw(c, l1, 32), tw(c, l2, 27, False)) + 130; h = 104
    x = 56 - (1 - k) * (w + 80); y = 1384
    col(c, '#000000', 0.2); rr(c, x + 3, y + 9, w, h, 22); c.fill()
    col(c, '#FFFFFF', 0.98); rr(c, x, y, w, h, 22); c.fill()
    lgrad(c, 0, y + 20, 0, y + 84, [(0, '#3A9A85', 1), (1, '#256B5B', 1)]); rr(c, x + 18, y + 20, 64, 64, 14); c.fill()
    col(c, '#FFFFFF'); rr(c, x + 32, y + 34, 16, 36, 3); c.fill(); rr(c, x + 52, y + 34, 16, 36, 3); c.fill()
    text(c, l1, x + 100, y + 46, 32, '#1F2A44', anchor='l'); text(c, l2, x + 100, y + 82, 27, '#5B6478', anchor='l', bold=False)

# ---------- perro con volumen ----------
FL, FB, FD = '#F6C583', '#E0A057', '#B87334'          # pelo: luz, base, sombra
EL, EB, ED = '#C98548', '#A9682F', '#7E4A1F'          # orejas / mancha
CL_, CB, CD = '#FFF6E2', '#FBE3BE', '#E8C596'         # crema
NOSE = '#3A241B'
def dog_body_path(c):
    c.move_to(-70, -290); c.curve_to(-138, -200, -146, -40, -84, -10); c.line_to(84, -10)
    c.curve_to(146, -40, 138, -200, 70, -290); c.close_path()
def dog_front(c, x, y, s, t, look=(0, -0.3), mood=1.0, tilt=0.0, wag=1.0, bounce=0.0, ph=0.0, warm=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    soft_shadow(c, 0, 2, 210, 40, 0.42); soft_shadow(c, 0, 0, 130, 22, 0.35)
    c.translate(0, -bounce)
    # cola
    wa = math.sin(t * (13 if wag > 0.6 else 5) + ph) * 0.45 * wag
    c.save(); c.translate(98, -64); c.rotate(-0.55 + wa + (1.5 if mood < -0.3 else 0))
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    col(c, FD); c.set_line_width(38); c.move_to(0, 0); c.curve_to(40, -20, 70, -70, 60, -122); c.stroke()
    col(c, FB); c.set_line_width(30); c.move_to(-3, -2); c.curve_to(36, -22, 64, -70, 56, -122); c.stroke()
    col(c, FL, 0.8); c.set_line_width(10); c.move_to(-4, -8); c.curve_to(26, -28, 50, -66, 46, -108); c.stroke()
    col(c, CB); c.set_line_width(24); c.move_to(60, -104); c.line_to(57, -124); c.stroke(); c.restore()
    # muslos
    for sx in (-1, 1):
        ball(c, sx * 94, -52, 60, 64, FB, '#C98744', '#96592A', lx=-0.3 * sx - 0.1, ly=-0.5)
        ball(c, sx * 106, -8, 46, 23, CL_, CB, CD)
        col(c, CD, 0.8); c.set_line_width(3); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for j in (-1, 1): c.move_to(sx * 106 + j * 14, -14); c.line_to(sx * 106 + j * 15, 2); c.stroke()
    # cuerpo
    lgrad(c, -150, 0, 150, 0, [(0, FL, 1), (0.42, FB, 1), (1, '#A9682F', 1)]); dog_body_path(c); c.fill()
    lgrad(c, 0, -290, 0, 0, [(0, '#5A3214', 0.42), (0.28, '#5A3214', 0.0), (0.7, '#5A3214', 0.0), (1, '#5A3214', 0.34)]); dog_body_path(c); c.fill()
    # pecho
    c.save(); dog_body_path(c); c.clip()
    lgrad(c, -70, 0, 80, 0, [(0, CL_, 1), (0.6, CB, 1), (1, CD, 1)])
    c.move_to(-50, -280); c.curve_to(-84, -190, -74, -66, 0, -46); c.curve_to(74, -66, 84, -190, 50, -280); c.close_path(); c.fill()
    lgrad(c, 0, -290, 0, -170, [(0, '#8A5A2B', 0.5), (1, '#8A5A2B', 0)]); c.rectangle(-150, -300, 300, 140); c.fill()     # sombra bajo la cabeza
    c.restore()
    # patas delanteras
    for sx in (-1, 1):
        lgrad(c, sx * 44 - 28, 0, sx * 44 + 28, 0, [(0, FL, 1), (0.45, FB, 1), (1, '#A9682F', 1)]); rr(c, sx * 44 - 28, -196, 56, 192, 28); c.fill()
        lgrad(c, 0, -196, 0, -120, [(0, '#5A3214', 0.3), (1, '#5A3214', 0)]); rr(c, sx * 44 - 28, -196, 56, 192, 28); c.fill()
        ball(c, sx * 44, -10, 38, 21, CL_, CB, CD)
        col(c, CD, 0.8); c.set_line_width(3)
        for j in (-1, 1): c.move_to(sx * 44 + j * 11, -16); c.line_to(sx * 44 + j * 12, 0); c.stroke()
    col(c, '#5A3214', 0.25); rr(c, -6, -150, 12, 140, 6); c.fill()
    # collar
    lgrad(c, 0, -304, 0, -268, [(0, '#FF5A4E', 1), (1, '#B81F18', 1)]); rr(c, -78, -304, 156, 34, 17); c.fill()
    ball(c, 0, -258, 19, 19, '#FFF3A6', '#FFD03A', '#C9941A')
    # cabeza
    c.save(); c.translate(0, -300); c.rotate(tilt); c.translate(0, -105)
    ed = 0.35 if mood < -0.3 else 0.0
    for sx in (-1, 1):
        c.save(); c.translate(sx * 110, -42); c.rotate(sx * (0.26 + ed) + math.sin(t * 3 + sx) * 0.03)
        ball(c, sx * 8, 64, 48, 96, EL, EB, ED, lx=-0.3, ly=-0.6)
        col(c, '#5A3214', 0.22); ell(c, sx * 2, 84, 22, 58); c.fill(); c.restore()
    ball(c, 0, 0, 134, 124, '#FAD79C', FB, '#B2702F', lx=-0.34, ly=-0.52)
    c.save(); ell(c, 0, 0, 134, 124); c.clip()
    ball(c, 54, -22, 50, 54, EL, EB, ED, rot=0.2)                                    # mancha del ojo
    rgrad(c, 0, 150, 20, 150, [(0, '#5A3214', 0.4), (1, '#5A3214', 0)]); c.rectangle(-140, 20, 280, 110); c.fill()
    if warm > 0:
        rgrad(c, 0, 160, 10, 260, [(0, '#FFE9A8', 0.55 * warm), (1, '#FFE9A8', 0)]); c.rectangle(-140, -130, 280, 260); c.fill()
    c.restore()
    c.set_line_cap(cairo.LINE_CAP_ROUND); col(c, '#FFFFFF', 0.4); c.set_line_width(7); c.arc(0, 0, 122, PI * 1.08, PI * 1.42); c.stroke()   # brillo de borde
    col(c, FB); c.move_to(-22, -118); c.curve_to(-10, -150, 6, -150, 4, -120); c.curve_to(16, -144, 30, -138, 24, -114); c.close_path(); c.fill()  # mechón
    ball(c, 0, 54, 82, 60, '#FFFFFF', CB, '#DDB683', lx=-0.25, ly=-0.6)
    lx, ly = look[0] * 9, look[1] * 9
    blink = 1.0 if (t * 0.37 + ph + 0.4) % 1.0 > 0.045 else 0.1
    for sx in (-1, 1):
        ex, ey = sx * 52 + lx, -22 + ly
        col(c, '#FFFFFF', 0.35); ell(c, ex, ey + 2, 25, 27 * blink + 1); c.fill()
        ball(c, ex, ey, 21, 23 * blink, '#6B4330', '#2B1810', '#120905', lx=0.2, ly=0.5)
        if blink > 0.5:
            col(c, '#FFFFFF'); c.arc(ex - 7, ey - 9, 7.5, 0, 2 * PI); c.fill(); col(c, '#FFFFFF', 0.7); c.arc(ex + 7, ey + 8, 3.5, 0, 2 * PI); c.fill()
        if mood < -0.3:
            col(c, ED); c.set_line_width(9); c.move_to(sx * 28, -64); c.line_to(sx * 76, -50); c.stroke()
        elif mood > 0.5:
            col(c, EB, 0.55); c.set_line_width(7); c.move_to(sx * 30, -58); c.curve_to(sx * 44, -68, sx * 62, -68, sx * 76, -58); c.stroke()
    # hocico
    lgrad(c, 0, 4, 0, 46, [(0, '#5A3A2C', 1), (1, '#24130D', 1)])
    c.move_to(-26, 22); c.curve_to(-26, 4, 26, 4, 26, 22); c.curve_to(24, 46, -24, 46, -26, 22); c.fill()
    col(c, '#FFFFFF', 0.5); ell(c, -8, 15, 9, 4.5); c.fill()
    col(c, NOSE); c.set_line_width(7)
    if mood > 0.4:
        c.move_to(0, 42); c.line_to(0, 56); c.stroke()
        lgrad(c, 0, 56, 0, 104, [(0, '#4A1F1A', 1), (1, '#7A2E2A', 1)])
        c.move_to(-42, 56); c.curve_to(-20, 76, 20, 76, 42, 56); c.curve_to(32, 104, -32, 104, -42, 56); c.fill()
        ball(c, 0, 88 + math.sin(t * 9) * 2, 22, 24, '#FFB3C0', '#FF7D93', '#D9506C')
        col(c, '#D9506C', 0.7); c.set_line_width(3); c.move_to(0, 76); c.line_to(0, 100); c.stroke()
    elif mood < -0.3:
        c.move_to(0, 42); c.line_to(0, 58); c.stroke(); c.move_to(-28, 76); c.curve_to(-12, 62, 12, 62, 28, 76); c.stroke()
    else:
        c.move_to(0, 42); c.line_to(0, 58); c.stroke(); c.move_to(-32, 60); c.curve_to(-14, 74, 14, 74, 32, 60); c.stroke()
    if mood > 0.4:
        col(c, '#FF8FA3', 0.28); ell(c, -84, 40, 22, 14); c.fill(); ell(c, 84, 40, 22, 14); c.fill()
    c.restore(); c.restore()

def dog_top(c, x, y, s, ang, t, wag=1.0):
    c.save(); c.translate(x, y); soft_shadow(c, 6 * s, 12 * s, 78 * s, 50 * s, 0.3); c.rotate(ang); c.scale(s, s)
    c.save(); c.translate(-52, 0); c.rotate(math.sin(t * 12) * 0.5 * wag)
    col(c, FB); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(15); c.move_to(0, 0); c.line_to(-38, 0); c.stroke(); c.restore()
    ball(c, 0, 0, 58, 35, FL, FB, FD)
    lgrad(c, 0, -22, 0, 22, [(0, '#FF5A4E', 1), (1, '#B81F18', 1)]); rr(c, 33, -23, 13, 46, 6); c.fill()
    ball(c, 58, -27, 14, 23, EL, EB, ED, rot=0.5); ball(c, 58, 27, 14, 23, EL, EB, ED, rot=-0.5)
    ball(c, 66, 0, 31, 29, '#FAD79C', FB, FD)
    ball(c, 88, 0, 15, 14, '#FFFFFF', CB, CD); col(c, NOSE); ell(c, 99, 0, 6, 7); c.fill()
    c.restore()

SKIN, SKIND, HAIR = '#F7CBA4', '#E0A47C', '#4B2E22'
def human(c, x, y, s, t, grey=False, look=0.0, wave=0.0, a=1.0):
    if grey: sk, skd, ha, sw, swd, je, jed = '#B4BAC4', '#9AA0AC', '#8C929E', '#A3A9B4', '#878D99', '#9399A5', '#7D8390'
    else: sk, skd, ha, sw, swd, je, jed = SKIN, SKIND, HAIR, '#35B3A8', '#1F7F79', '#4A6CB3', '#2F4A85'
    c.save(); c.translate(x, y); c.scale(s, s); c.push_group()
    soft_shadow(c, 0, 2, 190, 34, 0.4)
    for sx in (-1, 1):
        lgrad(c, sx * 42 - 34, 0, sx * 42 + 34, 0, [(0, je, 1), (1, jed, 1)]); rr(c, sx * 42 - 34, -330, 68, 320, 30); c.fill()
        lgrad(c, 0, -40, 0, 4, [(0, '#FFFFFF' if not grey else '#C9CED6', 1), (1, '#D5DAE3' if not grey else '#A9AFBA', 1)]); rr(c, sx * 46 - 48, -36, 96, 40, 20); c.fill()
        col(c, '#B9C0CC' if not grey else '#9AA0AC'); rr(c, sx * 46 - 48, -12, 96, 14, 7); c.fill()
    for sx in (-1, 1):
        c.save(); c.translate(sx * 106, -590)
        c.rotate(sx * 0.1 if not (sx == 1 and wave > 0) else -2.5 * wave + math.sin(t * 10) * 0.22 * wave)
        lgrad(c, -30, 0, 30, 0, [(0, sw, 1), (1, swd, 1)]); rr(c, -30, -10, 60, 232, 30); c.fill()
        ball(c, 0, 236, 31, 33, '#FFE2C4' if not grey else '#C9CED6', sk, skd)
        ball(c, -sx * 22, 226, 12, 16, sk, sk, skd, rot=sx * 0.5); c.restore()
    lgrad(c, -112, 0, 112, 0, [(0, sw, 1), (0.5, sw, 1), (1, swd, 1)]); rr(c, -114, -622, 228, 332, 72); c.fill()
    lgrad(c, 0, -622, 0, -560, [(0, '#000000', 0.18), (1, '#000000', 0)]); rr(c, -114, -622, 228, 120, 72); c.fill()
    lgrad(c, 0, -700, 0, -630, [(0, skd, 1), (1, sk, 1)]); rr(c, -28, -664, 56, 64, 20); c.fill()
    c.save(); c.translate(look * 8, -737)
    ball(c, 0, 0, 94, 100, '#FFE2C4' if not grey else '#C9CED6', sk, skd, lx=-0.3, ly=-0.4)
    lgrad(c, -100, 0, 100, 0, [(0, '#6B4433' if not grey else '#A3A9B4', 1), (1, ha, 1)])
    c.move_to(-96, -4); c.curve_to(-108, -124, 108, -124, 96, -4); c.curve_to(70, -64, -40, -72, -96, -4); c.fill()
    if not grey:
        col(c, '#2E201A'); ell(c, -32 + look * 9, 8, 9.5, 11.5); c.fill(); ell(c, 32 + look * 9, 8, 9.5, 11.5); c.fill()
        col(c, '#FFFFFF'); c.arc(-35 + look * 9, 4, 3.2, 0, 2 * PI); c.fill(); c.arc(29 + look * 9, 4, 3.2, 0, 2 * PI); c.fill()
        col(c, '#E98F7E', 0.45); ell(c, -56, 36, 17, 11); c.fill(); ell(c, 56, 36, 17, 11); c.fill()
        col(c, '#8A3B32'); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(-22 + look * 6, 42); c.curve_to(-8 + look * 6, 60, 8 + look * 6, 60, 22 + look * 6, 42); c.stroke()
    c.restore()
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
def human_top(c, x, y, s, a=1.0):
    if a <= 0.01: return
    c.save(); c.translate(x, y); c.scale(s, s); c.push_group()
    soft_shadow(c, 6, 12, 96, 60, 0.3)
    ball(c, 0, 0, 74, 41, '#55CFC4', '#2FA39A', '#1F7F79')
    ball(c, -60, 24, 15, 15, '#FFE2C4', SKIN, SKIND); ball(c, 60, 24, 15, 15, '#FFE2C4', SKIN, SKIND)
    ball(c, 0, 0, 37, 37, '#7A4E3A', HAIR, '#2A1811')
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
def baby_top(c, x, y, s, ang):
    c.save(); c.translate(x, y); soft_shadow(c, 4 * s, 10 * s, 60 * s, 42 * s, 0.3); c.rotate(ang); c.scale(s, s)
    ball(c, -8, 0, 41, 29, '#FFE28A', '#FFC94D', '#D99A1F')
    for px, py in ((-34, -26), (-34, 26), (30, -24), (30, 24)): ball(c, px, py, 10, 10, '#FFE2C4', SKIN, SKIND)
    ball(c, 36, 0, 27, 27, '#FFE2C4', SKIN, SKIND); ball(c, 31, 0, 18, 19, '#A9785A', '#8A5A3C', '#5E3B25')
    c.restore()

# ---------- fondos ----------
def wood_floor(c, x0, x1, fy, vx):
    lgrad(c, 0, fy, 0, 2000, [(0, '#C9905B', 1), (0.5, '#B67C48', 1), (1, '#935F31', 1)]); c.rectangle(x0, fy, x1 - x0, 2000 - fy); c.fill()
    c.save(); c.rectangle(x0, fy, x1 - x0, 2000 - fy); c.clip()
    col(c, '#7A4A22', 0.35); c.set_line_width(3)
    for i in range(-14, 15):
        c.move_to(vx + i * 70, fy); c.line_to(vx + i * 330, 2000); c.stroke()
    for j in range(1, 6):
        yy = fy + (j / 6) ** 1.7 * (2000 - fy); col(c, '#7A4A22', 0.2); c.set_line_width(2 + j)
        for i in range(-14, 15, 2):
            xa = vx + (i + (j % 2)) * lerp(70, 330, (yy - fy) / (2000 - fy)); xb = vx + (i + 1 + (j % 2)) * lerp(70, 330, (yy - fy) / (2000 - fy))
            c.move_to(xa, yy); c.line_to(xb, yy); c.stroke()
    lgrad(c, 0, fy, 0, fy + 90, [(0, '#3B2110', 0.38), (1, '#3B2110', 0)]); c.rectangle(x0, fy, x1 - x0, 90); c.fill()
    c.restore()
def room(c, ox, wall_top, wall_bot, fy=1230, tint=None):
    x0, x1 = ox - 110, ox + 1190
    lgrad(c, 0, 0, 0, fy, [(0, wall_top, 1), (1, wall_bot, 1)]); c.rectangle(x0, -80, x1 - x0, fy + 80); c.fill()
    rgrad(c, ox + 540, 700, 200, 1100, [(0, '#FFFFFF', 0.28), (1, '#FFFFFF', 0)]); c.rectangle(x0, -80, x1 - x0, fy + 80); c.fill()
    wood_floor(c, x0, x1, fy, ox + 540)
    lgrad(c, 0, fy - 40, 0, fy, [(0, '#FFFFFF', 1), (1, '#E6DCCB', 1)]); c.rectangle(x0, fy - 40, x1 - x0, 40); c.fill()
    col(c, '#000000', 0.08); c.rectangle(x0, fy - 44, x1 - x0, 4); c.fill()
    # pilar divisor
    lgrad(c, x0, 0, x0 + 56, 0, [(0, '#FFFFFF', 1), (0.7, '#F1EADD', 1), (1, '#D9CFBD', 1)]); c.rectangle(x0, -80, 56, 2100); c.fill()
    lgrad(c, x0 + 56, 0, x0 + 110, 0, [(0, '#000000', 0.16), (1, '#000000', 0)]); c.rectangle(x0 + 56, -80, 54, 2100); c.fill()
def plant(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s); soft_shadow(c, 0, 0, 90, 18, 0.35)
    for i, (a, l) in enumerate(((-0.9, 190), (-0.45, 240), (0.0, 270), (0.45, 235), (0.9, 185))):
        c.save(); c.translate(0, -90); c.rotate(a)
        lgrad(c, -30, 0, 30, 0, [(0, '#6FCB7F', 1), (1, '#2E8B57', 1)])
        c.move_to(0, 0); c.curve_to(-46, -l * 0.4, -30, -l * 0.9, 0, -l); c.curve_to(30, -l * 0.9, 46, -l * 0.4, 0, 0); c.fill()
        col(c, '#1F6B40', 0.5); c.set_line_width(3); c.move_to(0, -6); c.line_to(0, -l * 0.9); c.stroke(); c.restore()
    lgrad(c, -60, 0, 60, 0, [(0, '#F0A679', 1), (1, '#B5623A', 1)])
    c.move_to(-62, -100); c.line_to(62, -100); c.line_to(46, 0); c.line_to(-46, 0); c.close_path(); c.fill()
    lgrad(c, -68, 0, 68, 0, [(0, '#F7B58C', 1), (1, '#C26F45', 1)]); rr(c, -68, -116, 136, 28, 10); c.fill(); c.restore()
def frame_pic(c, x, y, w, h, cc):
    col(c, '#000000', 0.18); rr(c, x - 10, y - 4, w + 28, h + 28, 8); c.fill()
    lgrad(c, x, y, x + w, y + h, [(0, '#FFFFFF', 1), (1, '#E9E1D2', 1)]); rr(c, x - 14, y - 14, w + 28, h + 28, 8); c.fill()
    lgrad(c, x, y, x, y + h, [(0, cc, 1), (1, cc, 0.75)]); c.rectangle(x, y, w, h); c.fill()
    col(c, '#FFFFFF', 0.55); c.arc(x + w * 0.62, y + h * 0.38, w * 0.17, 0, 2 * PI); c.fill()
    col(c, '#FFFFFF', 0.3); c.move_to(x, y + h); c.line_to(x + w * 0.4, y + h * 0.55); c.line_to(x + w * 0.7, y + h * 0.8); c.line_to(x + w, y + h * 0.6); c.line_to(x + w, y + h); c.fill()

# ---------- ZONA PUERTA (vista desde dentro del baño) ----------
OPX0, OPX1, OPY0, OPY1 = 190, 890, 150, 1380
def z_door(c, t):
    ox = OX['door']; x0, x1 = ox - 110, ox + 1190
    T12, TS = T['L12'], T['salir']
    # apertura de la puerta: 1 abierta
    if t < T12: d = 1.0
    elif t < TS: d = 1 - sm(ramp(t, T12 + 0.05, 0.45))
    else: d = sm(ramp(t, TS, 0.42))
    dark = 0.0
    if T['L11'] - 1.0 < t < T12: dark = 1 - sm(ramp(t, T['contigo'] - 0.1, 0.9))
    lit = 1 - dark
    # --- pasillo visto por el hueco
    c.save(); c.rectangle(OPX0, OPY0, OPX1 - OPX0, OPY1 - OPY0); c.clip()
    lgrad(c, 0, OPY0, 0, 1130, [(0, '#F3DFC2', 1), (1, '#EACDA6', 1)]); c.rectangle(OPX0, OPY0, 700, 1130 - OPY0); c.fill()
    rgrad(c, 540, 620, 60, 620, [(0, '#FFF7E0', 0.75), (1, '#FFF7E0', 0)]); c.rectangle(OPX0, OPY0, 700, 1000); c.fill()
    frame_pic(c, 250, 430, 150, 190, '#8FC1B5'); frame_pic(c, 690, 380, 150, 120, '#F2A57B')
    wood_floor(c, OPX0, OPX1, 1130, 540)
    lgrad(c, 0, 1096, 0, 1132, [(0, '#FFFFFF', 1), (1, '#E6DCCB', 1)]); c.rectangle(OPX0, 1096, 700, 36); c.fill()
    plant(c, 800, 1190, 0.8)
    # luz del baño que cae en el suelo del pasillo
    lgrad(c, 0, 1380, 0, 1150, [(0, '#FFF0B8', 0.5 * d), (1, '#FFF0B8', 0)]); c.move_to(250, 1380); c.line_to(830, 1380); c.line_to(700, 1150); c.line_to(380, 1150); c.close_path(); c.fill()
    if dark > 0:
        col(c, '#10183A', 0.74 * dark); c.rectangle(OPX0, OPY0, 700, OPY1 - OPY0); c.fill()
        for i, (sx, sy, sr) in enumerate(((290, 760, 1.0), (790, 700, 1.15), (300, 1180, 0.8), (800, 1130, 0.9))):
            a = dark * (0.75 + 0.25 * math.sin(t * 3 + i)); bx = sx + math.sin(t * 1.7 + i * 2) * 12; by = sy + math.sin(t * 2.3 + i) * 8
            rgrad(c, bx, by, 10, 110 * sr, [(0, '#050818', 0.95 * a), (0.7, '#050818', 0.8 * a), (1, '#050818', 0)]); c.arc(bx, by, 110 * sr, 0, 2 * PI); c.fill()
            bl = 1.0 if (t * 0.6 + i * 0.31) % 1 > 0.08 else 0.15
            for ex in (-24, 24):
                col(c, '#FFFFFF', a); ell(c, bx + ex * sr, by - 6, 11 * sr, 12 * sr * bl); c.fill()
                col(c, '#050818', a); ell(c, bx + ex * sr + 3, by - 5, 4.5 * sr, 5 * sr * bl); c.fill()
    # --- perro
    if d > 0.02:
        if t < T12:
            if t < T['L11'] - 1.0:
                b = abs(math.sin(t * 7)) * 16 * (1 - sm(ramp(t, 0.2, 1.4)))
                tl = 0.2 * sm(ramp(t, T['esper'] - 0.2, 0.4)) * (1 - sm(ramp(t, T['L02'] + 0.4, 0.5))) - 0.16 * sm(ramp(t, T['vigila'] - 0.5, 0.4)) * (1 - sm(ramp(t, T['L03'], 0.4)))
                dog_front(c, 540, 1352, 1.12, t, look=(0, -0.9), mood=1, bounce=b, tilt=tl, warm=0.6)
            else:
                md = -1 if lit < 0.55 else 1
                dog_front(c, 540, 1352, 1.12, t, look=(0, -0.9 * lit - 0.2), mood=md, wag=lit, tilt=0.08 * dark, warm=0.6 * lit)
                if dark > 0.02:
                    c.save(); c.rectangle(OPX0, 700, 700, 680); c.clip(); col(c, '#10183A', 0.4 * dark); c.rectangle(OPX0, 700, 700, 680); c.fill(); c.restore()
        else:
            md = -1 if (T['llora'] - 0.2 < t < T['coment'] - 0.2) else 1
            b = abs(math.sin((t - TS) * 8)) * 30 * (1 - sm(ramp(t, TS + 0.2, 1.6))) if t > TS else 0
            dog_front(c, 540, 1352, 1.12, t, look=(0, -0.9), mood=md, bounce=b, wag=1 if md > 0 else 0.15, tilt=0.14 if md < 0 else 0.0, warm=0.6)
    c.restore()
    # --- pared del baño (con hueco)
    c.save(); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.rectangle(x0, -80, x1 - x0, OPY1 + 80); c.rectangle(OPX0, OPY0, 700, OPY1 - OPY0 + 2); c.clip_preserve()
    lgrad(c, 0, 0, 0, OPY1, [(0, '#E9F7F4', 1), (1, '#CDEBE5', 1)]); c.fill(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
    col(c, '#FFFFFF', 0.75); c.set_line_width(4)
    for i in range(0, 16): c.move_to(x0 + i * 92 - 30, 720); c.line_to(x0 + i * 92 - 30, OPY1); c.stroke()
    for j in range(0, 8): c.move_to(x0, 720 + j * 92); c.line_to(x1, 720 + j * 92); c.stroke()
    lgrad(c, 0, 690, 0, 724, [(0, '#57A79D', 1), (1, '#3F8F86', 1)]); c.rectangle(x0, 690, x1 - x0, 30); c.fill()
    rgrad(c, 540, 900, 300, 1100, [(0, '#000000', 0), (1, '#0B3B36', 0.16)]); c.rectangle(x0, -80, x1 - x0, OPY1 + 80); c.fill()
    c.restore()
    # toalla y repisa a la derecha
    col(c, '#B9C7C4'); c.set_line_width(10); c.arc(1045, 820, 44, 0, 2 * PI); c.stroke()
    lgrad(c, 990, 0, 1100, 0, [(0, '#FFB9A0', 1), (1, '#E88767', 1)]); rr(c, 992, 836, 106, 290, 16); c.fill()
    col(c, '#FFFFFF', 0.5); c.rectangle(992, 1060, 106, 14); c.fill(); col(c, '#000000', 0.1); rr(c, 1086, 846, 12, 280, 6); c.fill()
    col(c, '#FFFFFF'); rr(c, 1000, 520, 70, 100, 12); c.fill(); col(c, '#D5E3E0'); rr(c, 1022, 548, 26, 44, 6); c.fill()
    # marco
    for (fx, fy_, fw, fh) in ((OPX0 - 44, OPY0 - 44, 44, OPY1 - OPY0 + 44), (OPX1, OPY0 - 44, 44, OPY1 - OPY0 + 44), (OPX0 - 44, OPY0 - 44, 788, 44)):
        lgrad(c, fx, fy_, fx + fw, fy_ + (0 if fw < fh else fh), [(0, '#FFFFFF', 1), (1, '#E4DCCD', 1)]); c.rectangle(fx, fy_, fw, fh); c.fill()
    lgrad(c, OPX0, 0, OPX0 + 26, 0, [(0, '#000000', 0.22), (1, '#000000', 0)]); c.rectangle(OPX0, OPY0, 26, OPY1 - OPY0); c.fill()
    lgrad(c, OPX1 - 26, 0, OPX1, 0, [(0, '#000000', 0), (1, '#000000', 0.18)]); c.rectangle(OPX1 - 26, OPY0, 26, OPY1 - OPY0); c.fill()
    lgrad(c, 0, OPY0, 0, OPY0 + 30, [(0, '#000000', 0.2), (1, '#000000', 0)]); c.rectangle(OPX0, OPY0, 700, 30); c.fill()
    # --- suelo del baño
    lgrad(c, 0, OPY1, 0, 2000, [(0, '#F4FBFA', 1), (1, '#C9E4DF', 1)]); c.rectangle(x0, OPY1, x1 - x0, 2000 - OPY1); c.fill()
    c.save(); c.rectangle(x0, OPY1, x1 - x0, 620); c.clip(); col(c, '#A9D2CB', 0.9); c.set_line_width(4)
    for i in range(-12, 13): c.move_to(540 + i * 120, OPY1); c.line_to(540 + i * 330, 2000); c.stroke()
    for j in range(1, 6):
        yy = OPY1 + (j / 5.6) ** 1.6 * 620; c.move_to(x0, yy); c.line_to(x1, yy); c.stroke()
    lgrad(c, 0, OPY1, 0, OPY1 + 70, [(0, '#0B3B36', 0.22), (1, '#0B3B36', 0)]); c.rectangle(x0, OPY1, x1 - x0, 70); c.fill()
    c.restore()
    lgrad(c, 0, OPY1 - 8, 0, OPY1 + 16, [(0, '#F2F2F2', 1), (0.5, '#C9CED6', 1), (1, '#9AA0AC', 1)]); c.rectangle(OPX0 - 44, OPY1 - 8, 788, 24); c.fill()
    # alfombrilla
    c.save(); c.translate(540, 1640); soft_shadow(c, 0, 14, 380, 110, 0.25)
    lgrad(c, -300, 0, 300, 0, [(0, '#FFC9B4', 1), (1, '#F29E80', 1)])
    c.move_to(-250, -80); c.line_to(250, -80); c.line_to(330, 90); c.line_to(-330, 90); c.close_path(); c.fill()
    col(c, '#FFFFFF', 0.55); c.set_line_width(8); c.move_to(-236, -56); c.line_to(236, -56); c.line_to(296, 64); c.line_to(-296, 64); c.close_path(); c.stroke(); c.restore()
    # patas bajo la puerta (puerta cerrada)
    if d < 0.5 and t >= T12:
        kk = 1 - d * 2; wob = math.sin(t * 9) * 4
        col(c, '#0B1E1C', 0.5 * kk); c.rectangle(OPX0, OPY1 - 12, 700, 12); c.fill()
        rgrad(c, 540, OPY1 + 6, 20, 260, [(0, '#0B1E1C', 0.3 * kk), (1, '#0B1E1C', 0)]); c.rectangle(280, OPY1 - 4, 520, 60); c.fill()
        for px in (470, 610):
            sgn = 1 if px < 540 else -1; yy = OPY1 + 16 + abs(math.sin(t * 6 + px)) * 10
            ball(c, px + wob * sgn, yy, 52 * kk, 27 * kk, CL_, CB, CD)
            col(c, CD, 0.9 * kk); c.set_line_width(4); c.set_line_cap(cairo.LINE_CAP_ROUND)
            for j in (-1, 1): c.move_to(px + wob * sgn + j * 16, yy - 4); c.line_to(px + wob * sgn + j * 17, yy + 16); c.stroke()
        ball(c, 540, OPY1 + 8 + wob * 0.6, 30 * kk, 18 * kk, '#5A3A2C', NOSE, '#120905'); col(c, '#FFFFFF', 0.45 * kk); ell(c, 532, OPY1 + 3 + wob * 0.6, 9, 4); c.fill()
        for j in range(3):
            q = (t * 1.6 + j * 0.33) % 1; col(c, '#3E8E85', math.sin(q * PI) * 0.8 * kk); c.set_line_width(6)
            c.arc(540 + (j - 1) * 150, OPY1 + 70 + q * 26, 26, PI * 1.15, PI * 1.85); c.stroke()
    # --- hoja de la puerta
    e = d
    bul = math.sin(e * PI) * 70
    tx, ty = lerp(OPX1, 50, e), lerp(OPY0, 70, e) - bul * 0.4
    bx, by = lerp(OPX1, 50, e), lerp(OPY1, 1500, e) + bul * 0.6
    c.move_to(OPX0, OPY0); c.line_to(tx, ty); c.line_to(bx, by); c.line_to(OPX0, OPY1); c.close_path()
    lgrad(c, OPX0, 0, tx, 0, [(0, '#3E8E85', 1), (1, '#63B7AC' if e < 0.5 else '#2F7A72', 1)]); c.fill()
    if e < 0.97:
        def P(u, v): return (lerp(OPX0, lerp(tx, bx, v), u), lerp(lerp(OPY0, OPY1, v), lerp(ty, by, v), u))
        for (u0, v0, u1, v1) in ((0.12, 0.06, 0.88, 0.42), (0.12, 0.5, 0.88, 0.93)):
            p = [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]
            col(c, '#FFFFFF', 0.13); c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.close_path(); c.fill()
            col(c, '#0B3B36', 0.25); c.set_line_width(4); c.move_to(*p[0]); c.line_to(*p[3]); c.stroke(); c.move_to(*p[0]); c.line_to(*p[1]); c.stroke()
        hxp, hyp = P(0.86, 0.47); ball(c, hxp, hyp, 24 * (1 - 0.6 * e), 24, '#FFF3A6', '#FFD03A', '#B98A16')
        gx, gy = P(0.5, 0.14); col(c, '#FFFFFF'); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(gx, gy, 18 * (1 - 0.6 * e), 0, PI); c.stroke()
    col(c, '#000000', 0.2 * e); c.move_to(tx, ty); c.line_to(tx + 26, ty + 10); c.line_to(bx + 26, by - 14); c.line_to(bx, by); c.close_path(); c.fill()
    # luz cálida general
    rgrad(c, 540, 1700, 100, 1500, [(0, '#FFF3C4', 0.2), (1, '#FFF3C4', 0)]); c.rectangle(x0, -80, x1 - x0, 2100); c.fill()
    # ----- elementos de texto en el mundo
    if t < T['L04'] + 1:
        out = 1 - sm(ramp(t, T['L03'] - 0.15, 0.3))
        k1 = pop(ramp(t, T['pesado'] - 0.45, 0.28)); k2 = pop(ramp(t, T['vigila'] - 0.55, 0.28))
        if k1 > 0 and out > 0.01:
            chip(c, 'PESADO', 370, 560, 50, bg='#FFFFFF', fg='#1F2A44', k=k1 * out); strike(c, 'PESADO', 370, 560, 50, ramp(t, T['pesado'] + 0.3, 0.25) * (out > 0.5))
        if k2 > 0 and out > 0.01:
            chip(c, 'TE VIGILA', 690, 680, 50, bg='#FFFFFF', fg='#1F2A44', k=k2 * out); strike(c, 'TE VIGILA', 690, 680, 50, ramp(t, T['vigila'] + 0.35, 0.25) * (out > 0.5))
        if t > T['L03']:
            for i in range(16):
                tt = (t - T['L03']) * 0.9 + i * 0.37; kk = tt % 1.0; ang = i * 2.39; r = 250 + 130 * ((i * 7) % 5) / 5
                spark(c, 540 + math.cos(ang) * r, 960 + math.sin(ang) * r * 0.85 - kk * 40, 26 * math.sin(kk * PI), a=math.sin(kk * PI))
            hearts_up(c, 540, 740, t, T['bonito'] - 0.2, n=4)
            chip(c, 'ESTÁ MEDIDO', 540, 600, 50, bg='#2E7D6B', k=pop(ramp(t, T['medido'] - 0.2, 0.28)))
    elif t < T12 + 0.5:
        o2 = 1 - sm(ramp(t, T['contigo'] - 0.45, 0.3))
        chip(c, 'PESADO', 370, 600, 50, bg='#FFFFFF', fg='#1F2A44', k=pop(ramp(t, T['pesado2'] - 0.5, 0.28)) * o2)
        strike(c, 'PESADO', 370, 600, 50, ramp(t, T['pesado2'] + 0.2, 0.25) * (o2 > 0.5))
        o3 = 1 - sm(ramp(t, T12 - 0.1, 0.3))
        if t > T['contigo'] + 0.5 and o3 > 0.01: hearts_up(c, 540, 740, t, T['contigo'] + 0.5, n=4)
        chip(c, 'MENOS MIEDO', 540, 600, 54, bg='#2E7D6B', k=pop(ramp(t, T['miedo'] - 0.4, 0.28)) * o3)
    if t >= T12 and t < T['L13'] + 0.6:
        o4 = 1 - sm(ramp(t, TS - 0.1, 0.3))
        chip(c, 'LA PRÓXIMA VEZ…', 540, 860, 52, bg='#FFFFFF', fg='#1F2A44', k=pop(ramp(t, T12 + 0.35, 0.28)) * o4)
        o5 = 1 - sm(ramp(t, T['L13'] - 0.05, 0.3))
        kb = pop(ramp(t, T['dile'], 0.28)) * o5
        if kb > 0.01:
            c.save(); c.translate(760, 560); c.scale(kb, kb)
            col(c, '#000000', 0.2); rr(c, -146, -70, 300, 160, 54); c.fill()
            col(c, '#FFFFFF'); rr(c, -150, -80, 300, 160, 54); c.fill(); c.move_to(30, 70); c.line_to(84, 150); c.line_to(100, 72); c.fill()
            text(c, '¡Hola!', 0, 26, 78, '#1F2A44'); c.restore()
        if t > T['para'] and o5 > 0.01: hearts_up(c, 540, 740, t, T['para'], n=6, spread=420)

# ---------- ZONA LAB (1998) ----------
def room_top(c, x, y, w, h, floor='#F3DFC1', rug='#F6B98C'):
    col(c, '#000000', 0.2); rr(c, x + 6, y + 16, w, h, 28); c.fill()
    lgrad(c, x, y, x + w, y + h, [(0, '#D6A274', 1), (1, '#A8713F', 1)]); rr(c, x, y, w, h, 28); c.fill()
    lgrad(c, x, y, x, y + h, [(0, '#FAEBD3', 1), (1, floor, 1)]); rr(c, x + 18, y + 18, w - 36, h - 36, 14); c.fill()
    lgrad(c, 0, y + 18, 0, y + 70, [(0, '#5A3214', 0.22), (1, '#5A3214', 0)]); rr(c, x + 18, y + 18, w - 36, 60, 14); c.fill()
    lgrad(c, x + 18, 0, x + 70, 0, [(0, '#5A3214', 0.18), (1, '#5A3214', 0)]); rr(c, x + 18, y + 18, 60, h - 36, 14); c.fill()
    col(c, '#000000', 0.1); rr(c, x + w * 0.2 + 4, y + h * 0.36 + 8, w * 0.6, h * 0.36, 30); c.fill()
    lgrad(c, x, y + h * 0.36, x + w, y + h * 0.72, [(0, '#FFD3B0', 1), (1, rug, 1)]); rr(c, x + w * 0.2, y + h * 0.36, w * 0.6, h * 0.36, 30); c.fill()
    col(c, '#FFFFFF', 0.45); c.set_line_width(4); rr(c, x + w * 0.2 + 16, y + h * 0.36 + 16, w * 0.6 - 32, h * 0.36 - 32, 20); c.stroke()
    col(c, '#FAEBD3'); c.rectangle(x + w / 2 - 60, y - 2, 120, 22); c.fill()
    lgrad(c, 0, y - 6, 0, y + 70, [(0, '#63B7AC', 1), (1, '#3E8E85', 1)]); rr(c, x + w / 2 - 62, y - 6, 16, 76, 6); c.fill()
def toy_top(c, x, y, cc, sq=False):
    soft_shadow(c, x + 4, y + 8, 34, 24, 0.3)
    if sq: lgrad(c, x - 22, y - 22, x + 22, y + 22, [(0, '#FFFFFF', 0.6), (0.3, cc, 1), (1, cc, 1)]); rr(c, x - 22, y - 22, 44, 44, 9); c.fill(); col(c, cc); rr(c, x - 18, y - 18, 40, 40, 8); c.fill(); col(c, '#FFFFFF', 0.35); rr(c, x - 16, y - 16, 16, 12, 5); c.fill()
    else: ball(c, x, y, 23, 23, '#FFFFFF', cc, cc)
def path_explore(u, cx, cy, rx, ry, ph=0.0):
    return cx + math.sin(u * 1.3 + ph) * rx * (0.6 + 0.4 * math.sin(u * 0.7)), cy + math.sin(u * 1.9 + ph * 2) * ry
def mover(c, kind, t, rm, t_leave, ph):
    x, y, w, h = rm; cx, cy = x + w / 2, y + h * 0.54; u = t * 1.5 + ph
    px, py = path_explore(u, cx, cy, w * 0.3, h * 0.2, ph); qx, qy = path_explore(u + 0.05, cx, cy, w * 0.3, h * 0.2, ph)
    ang = math.atan2(qy - py, qx - px); k = sm(ramp(t, t_leave + 0.45, 0.8))
    px, py = lerp(px, x + w / 2, k), lerp(py, y + 96, k)
    if k > 0.02: ang = lerp(ang, -PI / 2, sm(k * 1.5))
    if kind == 'dog': dog_top(c, px, py, 0.8, ang, t, wag=1 - k)
    else: baby_top(c, px, py, 0.98, ang)
    return px, py, k
def z_lab(c, t):
    ox = OX['lab']; room(c, ox, '#E6F5F0', '#CFE9E1')
    c.save(); c.translate(ox, 0)
    R = ((40, 560, 440, 640), (500, 560, 440, 640))
    kd = pop(ramp(t, T['L04'] + 0.55, 0.32)); kb = pop(ramp(t, T['bebes'] - 0.45, 0.32)); tl = T['salia']
    for (rm, kk, kind, lab, ph) in ((R[0], kb, 'baby', 'BEBÉ', 0.4), (R[1], kd, 'dog', 'PERRO', 2.1)):
        if kk <= 0: continue
        x, y, w, h = rm
        c.save(); c.translate(x + w / 2, y + h / 2); c.scale(kk, kk); c.translate(-(x + w / 2), -(y + h / 2))
        room_top(c, x, y, w, h)
        toy_top(c, x + 110, y + 280, '#E5352B'); toy_top(c, x + w - 130, y + 440, '#4F8FE0', True); toy_top(c, x + 130, y + 480, '#FFD84D', True); toy_top(c, x + w - 120, y + 240, '#7BC47F')
        ka = sm(ramp(t, tl, 0.75)); human_top(c, x + w / 2, lerp(y + h - 110, y - 30, ka), 0.88, a=1 - sm(ramp(t, tl + 0.5, 0.3)))
        px, py, k = mover(c, kind, t, rm, tl, ph)
        if k > 0.95:
            for j in range(3):
                k2 = ((t * 1.2 + j * 0.33) % 1.0); col(c, '#4F8FE0', math.sin(k2 * PI)); c.arc(px - 50 + j * 50, py + 70 + k2 * 16, 7, 0, 2 * PI); c.fill()
        c.restore()
        chip(c, lab, x + w / 2, y - 50, 44, bg='#1F2A44', k=kk)
    ky = pop(ramp(t, T['L04'] + 0.35, 0.32)) * (1 - sm(ramp(t, T['bebes'] - 0.8, 0.3)))
    if ky > 0.01:
        c.save(); c.translate(260, 880); c.scale(ky, ky); c.rotate(-0.05 + math.sin(t * 2) * 0.01)
        col(c, '#000000', 0.2); rr(c, -164, -146, 340, 330, 36); c.fill()
        lgrad(c, 0, -160, 0, 170, [(0, '#FFFFFF', 1), (1, '#EEF1F6', 1)]); rr(c, -170, -160, 340, 330, 36); c.fill()
        lgrad(c, 0, -160, 0, -64, [(0, '#FF5A4E', 1), (1, '#C9271F', 1)]); rr(c, -170, -160, 340, 96, 36); c.fill(); col(c, '#C9271F'); c.rectangle(-170, -100, 340, 36); c.fill()
        for rx_ in (-90, 90): col(c, '#FFFFFF'); c.arc(rx_, -150, 13, 0, 2 * PI); c.fill(); col(c, '#9AA0AC'); rr(c, rx_ - 6, -186, 12, 44, 6); c.fill()
        text(c, 'HUNGRÍA', 0, -90, 44, '#FFFFFF'); text(c, '1998', 0, 82, 120, '#1F2A44'); c.restore()
    k51 = pop(ramp(t, T['n51'] - 0.15, 0.28)) * (1 - sm(ramp(t, T['L05'] - 0.2, 0.3)))
    chip(c, '51 perros', 720, 430, 50, bg='#FFD84D', fg='#1F2A44', k=k51)
    if t > T['L05']:
        if t < tl: chip(c, 'CON SU PERSONA', 490, 430, 46, bg='#2E7D6B', k=pop(ramp(t, T['explor'] - 1.2, 0.28)))
        else: chip(c, 'CUANDO SE VA', 490, 430, 46, bg='#E5352B', k=pop(ramp(t, tl, 0.28)))
    c.restore()
def z_base(c, t):
    ox = OX['base']; room(c, ox, '#FFF3DF', '#FBE2C4')
    c.save(); c.translate(ox, 0)
    room_top(c, 70, 480, 860, 730, rug='#F6C99C'); cx, cy = 500, 850
    g = 0.75 + 0.25 * math.sin(t * 3)
    rgrad(c, cx, cy, 20, 260, [(0, '#FFE27A', 0.9 * g), (1, '#FFE27A', 0)]); c.arc(cx, cy, 260, 0, 2 * PI); c.fill()
    col(c, '#FFC629', 0.95); c.set_line_width(7); c.set_dash([18, 14], -t * 30); c.arc(cx, cy, 150, 0, 2 * PI); c.stroke(); c.set_dash([])
    tg = ((220, 620, '#E5352B', False), (780, 640, '#4F8FE0', True), (760, 1080, '#7BC47F', False), (230, 1070, '#FFD84D', True))
    for (x, y, cc, sq) in tg: toy_top(c, x, y, cc, sq)
    u = max(0, (t - T['L06'] - 0.3)) / 1.25; i = int(u) % 4; f = u - int(u)
    tx, ty = lerp(cx, tg[i][0], 0.84), lerp(cy, tg[i][1], 0.84); k = math.sin(f * PI) ** 0.8
    px, py = lerp(cx, tx, k), lerp(cy, ty, k); ang = math.atan2(ty - cy, tx - cx) + (PI if f > 0.5 else 0)
    col(c, '#1F2A44', 0.4); c.set_line_width(6); c.set_dash([4, 16]); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(cx, cy); c.line_to(px, py); c.stroke(); c.set_dash([])
    human_top(c, cx, cy, 1.15); dog_top(c, px, py, 0.95, ang, t)
    chip(c, 'BASE SEGURA', 500, 440, 56, bg='#FFC629', fg='#1F2A44', k=pop(ramp(t, T['base'] - 0.2, 0.28)))
    c.restore()

# ---------- ZONA VIENA + OXITOCINA ----------
def toy(c, x, y, s, t, shake=0.0):
    c.save(); c.translate(x, y); c.rotate(math.sin(t * 22) * 0.07 * shake); c.scale(max(s, 1e-3), max(s, 1e-3))
    soft_shadow(c, 0, 2, 110, 20, 0.4)
    lgrad(c, -70, -110, 70, 0, [(0, '#7DB4FF', 1), (0.5, '#4F8FE0', 1), (1, '#2D62B0', 1)]); rr(c, -70, -110, 140, 110, 28); c.fill()
    col(c, '#FFFFFF', 0.3); rr(c, -58, -102, 70, 22, 11); c.fill()
    rgrad(c, 0, -58, 4, 34, [(0, '#0E1F3D', 0.85), (1, '#0E1F3D', 0.55)]); ell(c, 0, -58, 34, 25); c.fill()
    col(c, '#F1C27D'); rr(c, -18, -66, 36, 14, 7); c.fill()
    for bx, by in ((-18, -64), (-18, -54), (18, -64), (18, -54)): c.arc(bx, by, 8, 0, 2 * PI); c.fill()
    c.restore()
def z_viena(c, t):
    ox = OX['viena']; room(c, ox, '#FFF3DF', '#FBE2C4')
    kp = sm(ramp(t, T['L10'] - 0.1, 0.8))
    if kp > 0:
        lgrad(c, 0, 0, 0, 1230, [(0, '#FFE6EE', kp), (1, '#FFCFDD', kp)]); c.rectangle(ox - 54, -80, 1244, 1270); c.fill()
        rgrad(c, ox + 540, 880, 80, 760, [(0, '#FFFFFF', 0.5 * kp), (1, '#FFFFFF', 0)]); c.rectangle(ox - 54, -80, 1244, 1270); c.fill()
    c.save(); c.translate(ox, 0)
    # ventana
    wa = 1 - kp * 0.0
    col(c, '#000000', 0.12); rr(c, 396, 742, 300, 330, 18); c.fill()
    lgrad(c, 0, 730, 0, 1060, [(0, '#BFE6FF', 1), (1, '#EAF7FF', 1)]); rr(c, 390, 730, 300, 330, 18); c.fill()
    col(c, '#FFFFFF', 0.9); ell(c, 470, 830, 50, 20); c.fill(); ell(c, 600, 900, 60, 22); c.fill()
    col(c, '#FFFFFF'); c.set_line_width(16); rr(c, 390, 730, 300, 330, 18); c.stroke(); c.move_to(540, 730); c.line_to(540, 1060); c.stroke()
    plant(c, 990, 1262, 0.9)
    # alfombra
    soft_shadow(c, 540, 1352, 520, 80, 0.2)
    lgrad(c, 100, 0, 980, 0, [(0, '#8FD3C8', 1), (1, '#5FB3A6', 1)]); ell(c, 540, 1340, 470, 62); c.fill()
    col(c, '#FFFFFF', 0.45); c.set_line_width(6); ell(c, 540, 1340, 430, 48); c.stroke()
    tc, ts, t9, tp, t10 = T['con'], T['sin'], T['L09'], T['persona'], T['L10']
    own_in = 1 - sm(ramp(t, ts - 0.1, 0.55)) + sm(ramp(t, tp - 0.25, 0.5))
    if own_in > 0.01:
        if t > tp - 0.3:
            g = own_in * (1 - kp * 0.5); rgrad(c, 800, 960, 40, 430, [(0, '#FFE27A', 0.7 * g), (1, '#FFE27A', 0)]); c.arc(800, 960, 430, 0, 2 * PI); c.fill()
        human(c, 800 + (1 - own_in) * 460, 1310, 0.70, t, look=-1)
    st_in = sm(ramp(t, t9 - 0.15, 0.5)) * (1 - sm(ramp(t, tp - 0.5, 0.4)))
    if st_in > 0.01:
        human(c, 800 + (1 - st_in) * 460, 1310, 0.70, t, grey=True)
        xmark(c, 800, 960, 110, ramp(t, T['noserv'] - 0.05, 0.3) * st_in, lw=34)
    trying = (T['juguete'] < t < ts + 1.0) or (tp < t < t10)
    sad = ts + 1.0 <= t <= tp
    if t < T['L08']: md, lk, tl = 0, (0.3, -0.2), 0.26 * sm(ramp(t, T['L07'] + 0.25, 0.45))
    elif t >= t10: md, lk, tl = 1, (0.9, -0.9), 0.06
    else: md, lk, tl = (-1 if sad else (1 if t > tp else 0.6)), (0.5 if not sad else -0.6, 0.7 if trying else 0.2), (0.12 if sad else 0.26 * (1 - sm(ramp(t, T['L08'], 0.5))))
    b = abs(math.sin(t * 9)) * 12 if trying else 0
    dog_front(c, 320, 1320, 0.9, t, look=lk, mood=md, bounce=b, wag=1 if md > 0 else 0.12, tilt=tl)
    kt = pop(ramp(t, T['juguete'] - 0.3, 0.32)) * (1 - sm(ramp(t, t10 - 0.1, 0.4)))
    if kt > 0.01: toy(c, 545, 1345, 1.12 * kt, t, shake=1 if trying else 0)
    if tp < t < t10: hearts_up(c, 560, 880, t, tp + 0.2, n=5, spread=260)
    kq = pop(ramp(t, T['L07'] + 0.5, 0.28)) * (1 - sm(ramp(t, T['L08'] - 0.1, 0.3)))
    if kq > 0.01:
        c.save(); c.translate(510, 800); c.scale(kq, kq); c.rotate(0.2 + math.sin(t * 4) * 0.06)
        text(c, '?', 5, 68, 190, '#000000', 0.25); text(c, '?', 0, 62, 190, '#FFD84D'); c.restore()
    chip(c, 'SU PERSONA', 790, 1372, 46, bg='#FFC629', fg='#1F2A44', k=pop(ramp(t, T['supers'] - 0.1, 0.28)) * (1 - sm(ramp(t, t10 - 0.1, 0.3))))
    if t > t10 - 0.2:
        ex0, ey0, ex1, ey1 = 372, 934, 764, 800; a = sm(ramp(t, T['ojos'] - 0.9, 0.5))
        col(c, '#FF5C8A', 0.85 * a); c.set_line_width(7); c.set_dash([6, 18], -t * 50); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(ex0, ey0); c.line_to(ex1, ey1); c.stroke(); c.set_dash([])
        for i in range(2):
            kk = (t * 0.7 + i * 0.5) % 1; q = kk if i == 0 else 1 - kk
            heart(c, lerp(ex0, ex1, q), lerp(ey0, ey1, q) - 26, 20 * a, a=a)
    c.restore()

# ---------- ZONA PARQUE (cierre) ----------
def z_park(c, t):
    ox = OX['park']; x0, x1 = ox - 110, ox + 1190; t0 = T['cierre']
    lgrad(c, 0, 0, 0, 1330, [(0, '#9FD8FF', 1), (1, '#EAF7FF', 1)]); c.rectangle(x0, -80, x1 - x0, 1410); c.fill()
    rgrad(c, ox + 860, 560, 30, 420, [(0, '#FFF6C9', 0.95), (0.25, '#FFF0A8', 0.5), (1, '#FFF0A8', 0)]); c.arc(ox + 860, 560, 420, 0, 2 * PI); c.fill()
    for i, (x, y, s) in enumerate(((180, 640, 1.0), (760, 760, 1.2), (480, 900, 0.8))):
        xx = ox + (x + t * 12 * (i + 1)) % 1300 - 100
        col(c, '#FFFFFF', 0.92); ell(c, xx, y, 90 * s, 34 * s); c.fill(); ell(c, xx - 40 * s, y - 20 * s, 50 * s, 34 * s); c.fill(); ell(c, xx + 36 * s, y - 26 * s, 60 * s, 40 * s); c.fill()
    for hx_, hr in ((ox + 200, 260), (ox + 760, 340), (ox + 1150, 240)):
        lgrad(c, 0, 1330 - hr * 0.5, 0, 1330, [(0, '#A9DF8E', 1), (1, '#7CC66A', 1)]); ell(c, hx_, 1340, hr, hr * 0.42); c.fill()
    lgrad(c, 0, 1330, 0, 2000, [(0, '#8FD277', 1), (1, '#4F9E45', 1)]); c.rectangle(x0, 1330, x1 - x0, 700); c.fill()
    lgrad(c, 0, 1330, 0, 1420, [(0, '#2E6B2A', 0.25), (1, '#2E6B2A', 0)]); c.rectangle(x0, 1330, x1 - x0, 90); c.fill()
    c.save(); c.translate(ox, 0)
    for i in range(26):
        gx = (i * 137) % 1300 - 100; gy = 1400 + (i * 89) % 480; col(c, '#3F8E3A', 0.5); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(gx, gy); c.line_to(gx - 8, gy - 26); c.move_to(gx + 8, gy); c.line_to(gx + 14, gy - 22); c.stroke()
    # árbol
    soft_shadow(c, 190, 1360, 150, 26, 0.3)
    lgrad(c, 160, 0, 220, 0, [(0, '#A8713F', 1), (1, '#6E4420', 1)]); rr(c, 160, 1010, 60, 350, 20); c.fill()
    for (bx, by, br) in ((190, 900, 170), (90, 980, 110), (300, 990, 120)): ball(c, bx, by, br, br * 0.92, '#A9E08B', '#5FB85A', '#2F7F3A')
    human(c, 700, 1440, 0.86, t, look=-1, wave=sm(ramp(t, t0 + 1.7, 0.35)))
    dog_front(c, 545, 1470, 0.74, t, look=(0.6, -0.8), mood=1, wag=1, tilt=0.12)
    k = sm(ramp(t, t0 + 0.35, 1.45))
    def pp(kk): return lerp(1180, 600, kk), 1250 - math.sin(kk * PI) * 500 - kk * 230
    col(c, '#FFFFFF', 0.85); c.set_line_width(6); c.set_dash([4, 18]); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(41):
        q = pp(k * j / 40); c.move_to(*q) if j == 0 else c.line_to(*q)
    c.stroke(); c.set_dash([])
    px, py = pp(k); qx, qy = pp(min(1, k + 0.02)); ang = math.atan2(qy - py, qx - px) if k < 0.98 else PI + 0.25
    c.save(); c.translate(px, py); c.rotate(ang); c.scale(1.6, 1.6)
    col(c, '#000000', 0.15); c.move_to(60, 8); c.line_to(-50, 38); c.line_to(-30, 8); c.close_path(); c.fill()
    col(c, '#FFFFFF'); c.move_to(60, 0); c.line_to(-50, -36); c.line_to(-30, 0); c.close_path(); c.fill()
    col(c, '#DCE6F2'); c.move_to(60, 0); c.line_to(-50, 30); c.line_to(-30, 0); c.close_path(); c.fill()
    col(c, '#B9C7DA'); c.move_to(-30, 0); c.line_to(-36, 26); c.line_to(-10, 6); c.close_path(); c.fill(); c.restore()
    if k >= 1: hearts_up(c, 620, 900, t, t0 + 1.8, n=6, spread=320)
    chip(c, 'ENVÍASELO', 540, 560, 64, bg='#E5352B', k=pop(ramp(t, t0 + 0.45, 0.28)))
    c.restore()

ZONES = [('park', z_park), ('door', z_door), ('lab', z_lab), ('base', z_base), ('viena', z_viena)]

# ---------- cámara ----------
def P(zone, x, y, z): return (OX[zone] + x, y, z)
CAM0 = P('door', 540, 1030, 1.2)
MOVES = [  # (inicio, duración, destino, deriva de zoom por segundo tras llegar)
    (0.0, 4.2, P('door', 540, 960, 1.0), 0.0),
    (T['L03'] - 0.1, 1.5, P('door', 540, 905, 1.2), 0.008),
    (T['L04'] - 0.22, 0.6, P('lab', 540, 960, 1.0), 0.0),
    (T['L05'] - 0.2, 1.2, P('lab', 540, 930, 1.06), 0.004),
    (T['salia'] - 0.1, 0.9, P('lab', 540, 850, 1.22), 0.006),
    (T['L06'] - 0.2, 0.6, P('base', 500, 930, 1.04), 0.012),
    (T['L07'] - 0.2, 0.6, P('viena', 330, 960, 1.75), 0.01),
    (T['L08'] - 0.1, 0.8, P('viena', 540, 960, 1.0), 0.003),
    (T['sin'] - 0.05, 0.8, P('viena', 430, 985, 1.12), 0.006),
    (T['L09'] - 0.1, 0.6, P('viena', 650, 1000, 1.12), 0.004),
    (T['persona'] - 0.15, 0.7, P('viena', 540, 960, 1.0), 0.003),
    (T['L10'] - 0.05, 1.1, P('viena', 540, 950, 1.05), 0.012),
    (T['L11'] - 0.22, 0.62, P('door', 540, 960, 1.0), 0.012),
    (T['contigo'] - 0.1, 1.0, P('door', 540, 930, 1.12), 0.004),
    (T['L12'] - 0.05, 0.75, P('door', 540, 1110, 1.26), 0.008),
    (T['salir'] - 0.1, 0.6, P('door', 540, 930, 1.12), 0.004),
    (T['L13'] - 0.1, 0.7, P('door', 540, 960, 1.0), 0.0),
    (T['cierre'] - 0.2, 0.6, P('park', 540, 960, 1.0), 0.008),
]
def cam(t):
    pose = CAM0
    for (t0, d, tgt, drift) in MOVES:
        if t < t0: break
        k = sm((t - t0) / d)
        z = tgt[2] * (1 + drift * max(0, t - t0 - d))
        pose = (lerp(pose[0], tgt[0], k), lerp(pose[1], tgt[1], k), lerp(pose[2], z, k))
    cx, cy, z = pose
    cy = cl(cy, 960 / z, 1920 - 960 / z)
    return cx, cy, z
def cam_speed(t): return abs(cam(t + 1 / 60)[0] - cam(t - 1 / 60)[0]) * 30

# ---------- HUD ----------
def bar(c, y, label, k, colr, note=None, kn=0, icon=None):
    x, w = 90, 820
    text(c, label, x + 2, y - 16, 38, '#000000', 0.25, anchor='l'); text(c, label, x, y - 18, 38, '#1F2A44', anchor='l')
    col(c, '#000000', 0.14); rr(c, x + 2, y + 5, w, 46, 23); c.fill(); col(c, '#FFFFFF'); rr(c, x, y, w, 46, 23); c.fill()
    if k > 0.01:
        ww = max(46, w * k); lgrad(c, 0, y, 0, y + 46, [(0, colr[0], 1), (1, colr[1], 1)]); rr(c, x, y, ww, 46, 23); c.fill()
        col(c, '#FFFFFF', 0.35); rr(c, x + 10, y + 7, max(10, ww - 20), 10, 5); c.fill()
        if icon == 'heart': heart(c, x + ww - 23, y + 24, 12, '#FFFFFF')
        else: col(c, '#FFFFFF'); c.arc(x + ww - 23, y + 23, 13, 0, 2 * PI); c.fill(); col(c, colr[1]); c.set_line_width(4); c.move_to(x + ww - 23, y + 23); c.line_to(x + ww - 23, y + 14); c.stroke()
    if note and kn > 0: chip(c, note, x + w * k + 150, y + 23, 34, bg='#E5352B', k=kn, pad=18)
def hud(c, t):
    # barras Viena
    a = sm(ramp(t, T['juguete'] - 0.1, 0.4)) * (1 - sm(ramp(t, T['L10'] - 0.25, 0.3)))
    if a > 0.01:
        tc, ts = T['con'], T['sin']
        c.push_group()
        col(c, '#FFFFFF', 0.6); rr(c, 60, 420, 880, 270, 36); c.fill()
        bar(c, 500, 'CON SU DUEÑO', eo(cl((t - tc) / (ts - tc + 0.2))) * 0.96 if t > tc else 0, ('#3FAE95', '#256B5B'))
        bar(c, 615, 'SOLO', cl((t - ts - 0.3) / 1.2) * 0.3 if t > ts else 0, ('#F5A94A', '#D67A1C'), 'SE RINDE', pop(ramp(t, T['rendian'] + 0.25, 0.28)))
        c.pop_group_to_source(); c.paint_with_alpha(a)
    a = sm(ramp(t, T['ojos'] - 0.3, 0.4)) * (1 - sm(ramp(t, T['L11'] - 0.25, 0.25)))
    if a > 0.01:
        k = 0.15 + 0.8 * eo(ramp(t, T['sube'] - 0.2, 1.5))
        c.push_group()
        col(c, '#FFFFFF', 0.7); rr(c, 60, 404, 880, 296, 36); c.fill()
        bar(c, 548, 'TU PERRO', k, ('#FF8FB1', '#F0457A'), icon='heart'); bar(c, 640, 'TÚ', k, ('#FF8FB1', '#F0457A'), icon='heart')
        c.pop_group_to_source(); c.paint_with_alpha(a)
        ko = pop(ramp(t, T['oxi'] - 0.1, 0.28)) * a
        chip(c, 'OXITOCINA', 232, 452, 40, bg='#F0457A', k=ko, pad=22)
        kc = sm(ramp(t, T['carino'] - 0.55, 0.3)) * a
        if kc > 0.01: text(c, 'la hormona del cariño', 400, 466, 38, '#B23A62', a=kc, anchor='l')
    # tarjeta veterinario
    k = pop(ramp(t, T['L13'] + 0.15, 0.35)) * (1 - sm(ramp(t, T['cierre'] - 0.3, 0.25)))
    if k > 0.01:
        c.save(); c.translate(500, 590); c.scale(k, k)
        col(c, '#000000', 0.2); rr(c, -416, -144, 840, 310, 44); c.fill(); col(c, '#FFFFFF'); rr(c, -420, -155, 840, 310, 44); c.fill()
        text(c, 'Si cuando te vas…', -380, -92, 44, '#1F2A44', anchor='l')
        for i, (lab, tk) in enumerate((('llora', 'llora'), ('rompe cosas', 'rompe'))):
            kk = pop(ramp(t, T[tk] - 0.12, 0.28))
            if kk <= 0: continue
            x = -380 + i * 300; w_ = 280 if i == 0 else 440
            c.save(); c.translate(x + w_ / 2, -15); c.scale(kk, kk)
            col(c, '#FDE7E4'); rr(c, -w_ / 2, -42, w_, 84, 42); c.fill()
            if i == 0:
                lgrad(c, 0, -30, 0, 30, [(0, '#8FC2FF', 1), (1, '#3B78CC', 1)]); xx = -w_ / 2 + 50
                c.move_to(xx, -28); c.curve_to(xx - 30, 6, xx - 20, 28, xx, 28); c.curve_to(xx + 20, 28, xx + 30, 6, xx, -28); c.fill()
            else:
                xx = -w_ / 2 + 24; lgrad(c, 0, -22, 0, 22, [(0, '#F5A94A', 1), (1, '#D67A1C', 1)]); rr(c, xx, -22, 54, 44, 12); c.fill()
                col(c, '#FDE7E4'); c.set_line_width(6); c.move_to(xx + 16, -24); c.line_to(xx + 32, 0); c.line_to(xx + 20, 24); c.stroke()
            text(c, lab, -w_ / 2 + 96, 16, 44, '#B23A2E', anchor='l'); c.restore()
        ko = sm(ramp(t, T['otra'] - 0.05, 0.3)); kv = pop(ramp(t, T['coment'] - 0.1, 0.3))
        if ko > 0: text(c, 'eso ya es otra historia', -380, 110, 34, '#5B6478', a=ko, anchor='l')
        if kv > 0:
            c.save(); c.translate(236, 98); c.scale(kv, kv)
            lgrad(c, 0, -42, 0, 42, [(0, '#3FAE95', 1), (1, '#256B5B', 1)]); rr(c, -160, -42, 320, 84, 42); c.fill()
            col(c, '#FFFFFF'); c.arc(-116, 0, 28, 0, 2 * PI); c.fill(); col(c, '#256B5B'); rr(c, -123, -18, 14, 36, 4); c.fill(); rr(c, -134, -7, 36, 14, 4); c.fill()
            text(c, 'veterinario', 28, 13, 38, '#FFFFFF'); c.restore()
        c.restore()
    source_card(c, 'Topál et al., 1998', 'Journal of Comparative Psychology', t, T['L04'] + 1.0, T['L06'] - 0.1)
    source_card(c, 'Horn, Huber y Range, 2013', 'PLoS ONE · Viena', t, T['L08'] + 0.5, T['L10'] - 0.1)
    source_card(c, 'Nagasawa et al., 2015', 'Science', t, T['L10'] + 0.6, T['L11'] - 0.1)

def chunks():
    out = []; cur = []
    for w in WORDS:
        cur.append(w); s = ' '.join(x['p'] for x in cur)
        if len(cur) >= 3 or len(s) >= 15 or w['p'][-1] in '.,:;?!…': out.append(cur); cur = []
    if cur: out.append(cur)
    return out
CH = chunks()
def subs(c, t):
    cur = None
    for i, ch in enumerate(CH):
        nxt = CH[i + 1][0]['inicio'] if i + 1 < len(CH) else END
        if ch[0]['inicio'] - 0.05 <= t < min(nxt - 0.05, ch[-1]['fin'] + 0.9): cur = ch; break
    if not cur: return
    size = 70; gap = 20
    ws = [x['p'].upper() for x in cur]; wd = [tw(c, s, size) for s in ws]; tot = sum(wd) + gap * (len(ws) - 1)
    if tot > 880: size = int(size * 880 / tot); wd = [tw(c, s, size) for s in ws]; tot = sum(wd) + gap * (len(ws) - 1)
    x = 540 - tot / 2; y = 330
    k = 0.86 + 0.14 * pop(ramp(t, cur[0]['inicio'] - 0.05, 0.13))
    c.save(); c.translate(540, y - 22); c.scale(k, k); c.translate(-540, -(y - 22))
    col(c, '#000000', 0.25); rr(c, x - 30, y - size * 0.98 + 8, tot + 68, size * 1.5, 30); c.fill()
    col(c, '#141B3A', 0.9); rr(c, x - 34, y - size * 0.98, tot + 68, size * 1.5, 30); c.fill()
    for i, (s, w) in enumerate(zip(ws, wd)):
        act = cur[i]['inicio'] - 0.03 <= t and (i == len(cur) - 1 or t < cur[i + 1]['inicio'] - 0.03)
        if act:
            lgrad(c, 0, y - size * 0.88, 0, y + size * 0.42, [(0, '#FFE27A', 1), (1, '#FFC629', 1)]); rr(c, x - 12, y - size * 0.88, w + 24, size * 1.3, 18); c.fill()
            text(c, s, x, y, size, '#141B3A', anchor='l')
        else: text(c, s, x, y, size, '#FFFFFF', anchor='l')
        x += w + gap
    c.restore()

def frame(c, t):
    cx, cy, z = cam(t)
    c.save(); c.translate(540, 960); c.scale(z, z); c.translate(-cx, -cy)
    for name, fn in ZONES:
        if abs(cx - (OX[name] + 540)) < 650 + 540 / z:
            c.save(); c.rectangle(OX[name] - 110, -100, 1300, 2140); c.clip(); fn(c, t); c.restore()
    c.restore()
    # viñeta suave
    rgrad(c, 540, 960, 700, 1250, [(0, '#000000', 0), (1, '#000000', 0.22)]); c.rectangle(0, 0, W, H); c.fill()
    hud(c, t); subs(c, t)

def main():
    a = float(sys.argv[1]); b = float(sys.argv[2]); out = sys.argv[3]
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf)
    if out.endswith('.png'):
        frame(c, a); surf.write_to_png(out); return
    tmp = out.replace('.mp4', '.tmp.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for n in range(round(a * FPS), round(b * FPS)):
        frame(c, n / FPS); surf.flush(); p.stdin.write(surf.get_data())
    p.stdin.close()
    if p.wait() == 0: os.rename(tmp, out)
if __name__ == '__main__': main()
