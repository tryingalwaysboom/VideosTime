import cairocffi as cairo, math, json, sys, subprocess, os
W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, 'tiempos.json')))
WORDS = json.load(open(os.path.join(HERE, 'subs.json')))
END = T['end']
PI = math.pi

def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def sm(x): x = cl(x); return x * x * (3 - 2 * x)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def pop(x):
    x = cl(x)
    if x <= 0: return 0
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2
def ramp(t, a, d): return cl((t - a) / d)
def lerp(a, b, k): return a + (b - a) * k
def hx(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
def col(c, h, a=1.0): c.set_source_rgba(*hx(h, a))
def rr(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -PI / 2, 0); c.arc(x + w - r, y + h - r, r, 0, PI / 2)
    c.arc(x + r, y + h - r, r, PI / 2, PI); c.arc(x + r, y + r, r, PI, 1.5 * PI); c.close_path()
def ell(c, x, y, rx, ry, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * PI); c.restore()
def font(c, size, bold=True):
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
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
def rgrad(c, x, y, r0, r1, stops):
    g = cairo.RadialGradient(x, y, r0, x, y, r1)
    for o, h, a in stops: g.add_color_stop_rgba(o, *hx(h, a))
    c.set_source(g)

# ---------- pequeños gráficos ----------
def chip(c, s, x, y, size=44, bg='#1F2A44', fg='#FFFFFF', k=1.0, a=1.0, pad=26):
    if k <= 0: return
    w = tw(c, s, size) + pad * 2; h = size * 1.75
    c.save(); c.translate(x, y); c.scale(k, k)
    col(c, '#000000', 0.18 * a); rr(c, -w / 2 + 4, -h / 2 + 8, w, h, h / 2); c.fill()
    col(c, bg, a); rr(c, -w / 2, -h / 2, w, h, h / 2); c.fill()
    text(c, s, 0, size * 0.36, size, fg, a)
    c.restore(); return w
def xmark(c, x, y, r, k, lw=26):
    if k <= 0: return
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(lw)
    for i, (dx, dy) in enumerate(((1, 1), (-1, 1))):
        kk = cl(k * 2 - i)
        if kk <= 0: continue
        col(c, '#FFFFFF'); c.set_line_width(lw + 12)
        c.move_to(x - dx * r, y - dy * r); c.line_to(x - dx * r + 2 * dx * r * kk, y - dy * r + 2 * dy * r * kk); c.stroke()
        col(c, '#E5352B'); c.set_line_width(lw)
        c.move_to(x - dx * r, y - dy * r); c.line_to(x - dx * r + 2 * dx * r * kk, y - dy * r + 2 * dy * r * kk); c.stroke()
    c.restore()
def heart(c, x, y, s, color='#FF5C8A', a=1.0, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); col(c, color, a)
    c.move_to(0, 0.9); c.curve_to(-1.5, -0.2, -0.75, -1.25, 0, -0.45); c.curve_to(0.75, -1.25, 1.5, -0.2, 0, 0.9); c.fill(); c.restore()
def spark(c, x, y, s, a=1.0, color='#FFD84D'):
    c.save(); c.translate(x, y); col(c, color, a)
    c.move_to(0, -s); c.curve_to(s * .12, -s * .12, s * .12, -s * .12, s, 0); c.curve_to(s * .12, s * .12, s * .12, s * .12, 0, s)
    c.curve_to(-s * .12, s * .12, -s * .12, s * .12, -s, 0); c.curve_to(-s * .12, -s * .12, -s * .12, -s * .12, 0, -s); c.fill(); c.restore()
def hearts_up(c, x, y, t, t0, n=5, spread=160, color='#FF5C8A'):
    for i in range(n):
        tt = (t - t0 - i * 0.22)
        if tt < 0: continue
        tt = tt % 1.8; k = tt / 1.8
        hxp = x + math.sin(i * 2.4 + tt * 2.2) * spread * 0.4 + (i - n / 2) * spread / n
        heart(c, hxp, y - k * 260, 20 + 12 * math.sin(k * PI), color, a=math.sin(k * PI) ** 0.6)
def source_card(c, l1, l2, t, t0, t1):
    k = eo(ramp(t, t0, 0.35)) * (1 - eo(ramp(t, t1 - 0.25, 0.25)))
    if k <= 0: return
    font(c, 30); w = max(tw(c, l1, 32), tw(c, l2, 27, False)) + 130; h = 104
    x = 56 - (1 - k) * (w + 80); y = 1372
    col(c, '#000000', 0.16); rr(c, x + 4, y + 8, w, h, 22); c.fill()
    col(c, '#FFFFFF', 0.97); rr(c, x, y, w, h, 22); c.fill()
    col(c, '#2E7D6B'); rr(c, x + 18, y + 20, 64, 64, 14); c.fill()
    col(c, '#FFFFFF'); rr(c, x + 32, y + 34, 16, 36, 3); c.fill(); rr(c, x + 52, y + 34, 16, 36, 3); c.fill()
    text(c, l1, x + 100, y + 46, 32, '#1F2A44', anchor='l')
    text(c, l2, x + 100, y + 82, 27, '#5B6478', anchor='l', bold=False)

# ---------- personajes ----------
FUR, FURD, FURL, NOSE = '#E3A65E', '#B5743A', '#FBE3BE', '#4A2F22'
def dog_front(c, x, y, s, t, look=(0, -0.3), mood=1.0, tilt=0.0, wag=1.0, bounce=0.0, ph=0.0):
    # mood: 1 feliz, 0 neutro, -1 triste
    c.save(); c.translate(x, y); c.scale(s, s)
    col(c, '#000000', 0.16); ell(c, 0, 4, 150, 26); c.fill()
    c.translate(0, -bounce)
    # cola
    wa = math.sin(t * (13 if wag > 0.6 else 5) + ph) * 0.45 * wag
    c.save(); c.translate(95, -70); c.rotate(-0.5 + wa - (0.5 if mood < -0.3 else 0) * -1.6)
    col(c, FUR); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(34)
    c.move_to(0, 0); c.curve_to(40, -20, 70, -70, 60, -120); c.stroke()
    col(c, FURL); c.set_line_width(22); c.move_to(62, -100); c.line_to(60, -120); c.stroke(); c.restore()
    # patas traseras
    col(c, FURD); ell(c, -92, -52, 58, 62); c.fill(); ell(c, 92, -52, 58, 62); c.fill()
    col(c, FURL); ell(c, -104, -8, 44, 22); c.fill(); ell(c, 104, -8, 44, 22); c.fill()
    # cuerpo
    lgrad(c, 0, -300, 0, 0, [(0, FUR, 1), (1, '#D4964F', 1)])
    c.move_to(-70, -290); c.curve_to(-135, -200, -140, -40, -80, -12); c.line_to(80, -12)
    c.curve_to(140, -40, 135, -200, 70, -290); c.close_path(); c.fill()
    col(c, FURL); c.move_to(-48, -270); c.curve_to(-78, -190, -70, -70, 0, -52); c.curve_to(70, -70, 78, -190, 48, -270); c.close_path(); c.fill()
    # patas delanteras
    for sx in (-1, 1):
        lgrad(c, 0, -200, 0, 0, [(0, FUR, 1), (1, '#D4964F', 1)])
        rr(c, sx * 44 - 27, -190, 54, 186, 27); c.fill()
        col(c, FURL); ell(c, sx * 44, -10, 36, 20); c.fill()
    # collar
    col(c, '#E5352B'); rr(c, -74, -300, 148, 30, 15); c.fill()
    col(c, '#FFD84D'); c.arc(0, -262, 17, 0, 2 * PI); c.fill()
    # cabeza
    c.save(); c.translate(0, -300); c.rotate(tilt); c.translate(0, -105)
    ed = 0.35 if mood < -0.3 else 0.0
    for sx in (-1, 1):
        c.save(); c.translate(sx * 108, -40); c.rotate(sx * (0.28 + ed) + math.sin(t * 3 + sx) * 0.03)
        col(c, FURD); ell(c, sx * 8, 62, 46, 92); c.fill(); c.restore()
    lgrad(c, 0, -130, 0, 130, [(0, '#EBB26B', 1), (1, FUR, 1)])
    ell(c, 0, 0, 132, 122); c.fill()
    col(c, FURD, 0.9); ell(c, 52, -22, 46, 50, 0.2); c.fill()          # mancha del ojo
    col(c, FURL); ell(c, 0, 52, 78, 58); c.fill()
    lx, ly = look[0] * 9, look[1] * 9
    blink = 1.0 if (t * 0.37 + ph) % 1.0 > 0.045 else 0.12
    for sx in (-1, 1):
        col(c, NOSE); ell(c, sx * 52 + lx, -22 + ly, 19, 21 * blink); c.fill()
        if blink > 0.5:
            col(c, '#FFFFFF'); c.arc(sx * 52 + lx - 6, -30 + ly, 6.5, 0, 2 * PI); c.fill()
        if mood < -0.3:
            col(c, FURD); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(sx * 30, -62); c.line_to(sx * 74, -50); c.stroke()
    col(c, NOSE); c.move_to(-24, 22); c.curve_to(-24, 6, 24, 6, 24, 22); c.curve_to(22, 44, -22, 44, -24, 22); c.fill()
    col(c, '#FFFFFF', 0.35); ell(c, -8, 18, 8, 4); c.fill()
    col(c, NOSE); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if mood > 0.4:
        c.move_to(0, 40); c.line_to(0, 54); c.stroke()
        col(c, NOSE); c.move_to(-40, 56); c.curve_to(-20, 74, 20, 74, 40, 56); c.curve_to(30, 100, -30, 100, -40, 56); c.fill()
        col(c, '#FF7D93'); ell(c, 0, 86 + math.sin(t * 9) * 2, 20, 22); c.fill()
    elif mood < -0.3:
        c.move_to(0, 40); c.line_to(0, 56); c.stroke(); c.move_to(-28, 74); c.curve_to(-12, 60, 12, 60, 28, 74); c.stroke()
    else:
        c.move_to(0, 40); c.line_to(0, 56); c.stroke(); c.move_to(-30, 60); c.curve_to(-14, 72, 14, 72, 30, 60); c.stroke()
    c.restore(); c.restore()

def dog_back(c, x, y, s, t, wag=1.0, up=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    col(c, '#000000', 0.16); ell(c, 0, 4, 150, 26); c.fill()
    wa = math.sin(t * 12) * 0.5 * wag
    c.save(); c.translate(0, -40); c.rotate(wa)
    col(c, FUR); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(34)
    c.move_to(0, 0); c.curve_to(10, 20, 80, 30, 120, 6); c.stroke()
    col(c, FURL); c.set_line_width(22); c.move_to(104, 14); c.line_to(120, 6); c.stroke(); c.restore()
    col(c, FURD); ell(c, -92, -52, 58, 62); c.fill(); ell(c, 92, -52, 58, 62); c.fill()
    lgrad(c, 0, -300, 0, 0, [(0, FUR, 1), (1, '#CF9049', 1)])
    c.move_to(-70, -290); c.curve_to(-135, -200, -140, -40, -80, -12); c.line_to(80, -12)
    c.curve_to(140, -40, 135, -200, 70, -290); c.close_path(); c.fill()
    col(c, '#E5352B'); rr(c, -74, -300, 148, 30, 15); c.fill()
    c.save(); c.translate(0, -300); c.translate(0, -105 - up * 14)
    for sx in (-1, 1):
        c.save(); c.translate(sx * 108, -40); c.rotate(sx * 0.28)
        col(c, FURD); ell(c, sx * 8, 62, 46, 92); c.fill(); c.restore()
    lgrad(c, 0, -130, 0, 130, [(0, FUR, 1), (1, '#D4964F', 1)]); ell(c, 0, 0, 132, 122); c.fill()
    col(c, FURD, 0.55); ell(c, 0, -10 - up * 30, 70, 56); c.fill()
    c.restore(); c.restore()

def dog_top(c, x, y, s, ang, t, wag=1.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    col(c, '#000000', 0.14); ell(c, 6, 10, 62, 36); c.fill()
    c.save(); c.translate(-52, 0); c.rotate(math.sin(t * 12) * 0.5 * wag)
    col(c, FUR); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(14); c.move_to(0, 0); c.line_to(-36, 0); c.stroke(); c.restore()
    col(c, FUR); ell(c, 0, 0, 58, 34); c.fill()
    col(c, '#E5352B'); rr(c, 34, -22, 12, 44, 6); c.fill()
    col(c, FURD); ell(c, 58, -26, 14, 22, 0.5); c.fill(); ell(c, 58, 26, 14, 22, -0.5); c.fill()
    col(c, '#EBB26B'); ell(c, 66, 0, 30, 28); c.fill()
    col(c, FURL); ell(c, 88, 0, 14, 13); c.fill(); col(c, NOSE); ell(c, 98, 0, 6, 7); c.fill()
    c.restore()

SKIN, HAIR, SWEAT, JEANS = '#F2C29B', '#4B2E22', '#2FA39A', '#3C5A99'
def human(c, x, y, s, t, grey=False, look=0.0, wave=0.0, a=1.0):
    sk, ha, sw, je, sh = (SKIN, HAIR, SWEAT, JEANS, '#FFFFFF') if not grey else ('#A9AFBA', '#8C929E', '#9AA0AC', '#8C929E', '#B9BEC8')
    c.save(); c.translate(x, y); c.scale(s, s); c.push_group()
    col(c, '#000000', 0.16); ell(c, 0, 4, 130, 22); c.fill()
    for sx in (-1, 1):
        col(c, je); rr(c, sx * 42 - 34, -330, 68, 320, 30); c.fill()
        col(c, sh); rr(c, sx * 46 - 46, -34, 92, 38, 19); c.fill()
        col(c, '#D8DDE6' if not grey else '#A9AFBA'); rr(c, sx * 46 - 46, -12, 92, 14, 7); c.fill()
    # brazos
    for sx in (-1, 1):
        c.save(); c.translate(sx * 104, -590)
        c.rotate(sx * 0.1 if not (sx == 1 and wave > 0) else -2.5 * wave + math.sin(t * 10) * 0.25 * wave)
        col(c, sw); rr(c, -29, -10, 58, 230, 29); c.fill()
        col(c, sk); c.arc(0, 232, 30, 0, 2 * PI); c.fill(); c.restore()
    lgrad(c, 0, -620, 0, -300, [(0, sw, 1), (1, '#27908A' if not grey else '#8C929E', 1)])
    rr(c, -112, -620, 224, 330, 70); c.fill()
    col(c, sk); rr(c, -28, -660, 56, 60, 20); c.fill()
    c.save(); c.translate(look * 8, -735)
    col(c, sk); ell(c, 0, 0, 92, 98); c.fill()
    col(c, ha); c.move_to(-94, -6); c.curve_to(-104, -120, 104, -120, 94, -6); c.curve_to(70, -62, -40, -70, -94, -6); c.fill()
    if not grey:
        col(c, '#3A2A22'); ell(c, -32 + look * 8, 8, 9, 11); c.fill(); ell(c, 32 + look * 8, 8, 9, 11); c.fill()
        col(c, '#D98C7A', 0.5); ell(c, -54, 34, 16, 10); c.fill(); ell(c, 54, 34, 16, 10); c.fill()
        col(c, '#8A3B32'); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(-22 + look * 6, 42); c.curve_to(-8 + look * 6, 58, 8 + look * 6, 58, 22 + look * 6, 42); c.stroke()
    c.restore()
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()

def human_top(c, x, y, s, a=1.0, grey=False):
    c.save(); c.translate(x, y); c.scale(s, s)
    col(c, '#000000', 0.14 * a); ell(c, 6, 10, 74, 44); c.fill()
    col(c, SWEAT if not grey else '#9AA0AC', a); ell(c, 0, 0, 72, 40); c.fill()
    col(c, SKIN if not grey else '#A9AFBA', a); c.arc(-60, 22, 14, 0, 2 * PI); c.fill(); c.arc(60, 22, 14, 0, 2 * PI); c.fill()
    col(c, HAIR if not grey else '#8C929E', a); c.arc(0, 0, 36, 0, 2 * PI); c.fill()
    c.restore()

def baby_top(c, x, y, s, ang):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    col(c, '#000000', 0.14); ell(c, 4, 8, 44, 30); c.fill()
    col(c, '#FFC94D'); ell(c, -8, 0, 40, 28); c.fill()
    col(c, SKIN); c.arc(-34, -26, 10, 0, 2 * PI); c.fill(); c.arc(-34, 26, 10, 0, 2 * PI); c.fill()
    c.arc(30, -24, 10, 0, 2 * PI); c.fill(); c.arc(30, 24, 10, 0, 2 * PI); c.fill()
    col(c, SKIN); c.arc(36, 0, 26, 0, 2 * PI); c.fill()
    col(c, '#8A5A3C'); c.arc(32, 0, 18, 0, 2 * PI); c.fill()
    c.restore()

# ---------- fondos ----------
def hallway(c, t, door=0.0, dark=0.0, dx=540):
    lgrad(c, 0, 0, 0, 1300, [(0, '#F7E6CC', 1), (1, '#EDCFA8', 1)]); c.rectangle(0, 0, W, 1300); c.fill()
    # cuadros
    for fx, fy, fw, fh, fc in ((90, 620, 150, 190, '#8FC1B5'), (860, 560, 160, 130, '#F2A57B')):
        col(c, '#FFFFFF'); rr(c, fx - 12, fy - 12, fw + 24, fh + 24, 8); c.fill(); col(c, fc); c.rectangle(fx, fy, fw, fh); c.fill()
        col(c, '#FFFFFF', 0.6); c.arc(fx + fw * 0.6, fy + fh * 0.4, fw * 0.18, 0, 2 * PI); c.fill()
    lgrad(c, 0, 1300, 0, H, [(0, '#C88D58', 1), (1, '#A8713F', 1)]); c.rectangle(0, 1300, W, H - 1300); c.fill()
    col(c, '#8F5C30', 0.35); c.set_line_width(4)
    for i in range(7):
        yy = 1300 + (i + 1) ** 1.55 * 22
        c.move_to(0, yy); c.line_to(W, yy); c.stroke()
    col(c, '#FFFFFF'); c.rectangle(0, 1268, W, 34); c.fill(); col(c, '#E3D5C2'); c.rectangle(0, 1296, W, 6); c.fill()
    # puerta
    dw, dh = 440, 800; x0 = dx - dw / 2; y0 = 1300 - dh
    col(c, '#FFFFFF'); rr(c, x0 - 26, y0 - 26, dw + 52, dh + 26, 10); c.fill()
    lgrad(c, 0, y0, 0, 1300, [(0, '#FFFBEA', 1), (1, '#D9F0EC', 1)]); c.rectangle(x0, y0, dw, dh); c.fill()
    col(c, '#BFE3DD'); c.set_line_width(3)
    for i in range(1, 6):
        c.move_to(x0 + i * dw / 6, y0 + dh * 0.45); c.line_to(x0 + i * dw / 6, 1300); c.stroke()
    for i in range(0, 6):
        c.move_to(x0, y0 + dh * 0.45 + i * 74); c.line_to(x0 + dw, y0 + dh * 0.45 + i * 74); c.stroke()
    if door > 0:
        c.save(); c.move_to(x0, 1300); c.line_to(x0 + dw, 1300); c.line_to(x0 + dw + 240, H); c.line_to(x0 - 240, H); c.close_path()
        lgrad(c, 0, 1300, 0, H, [(0, '#FFF3C4', 0.6 * door), (1, '#FFF3C4', 0)]); c.fill(); c.restore()
    k = 1 - door * 0.86
    c.save(); c.translate(x0, y0); c.scale(k, 1)
    lgrad(c, 0, 0, dw, 0, [(0, '#57A79D', 1), (1, '#3F8F86' if door < 0.1 else '#2F7A72', 1)]); c.rectangle(0, 0, dw, dh); c.fill()
    col(c, '#FFFFFF', 0.14); rr(c, 46, 60, dw - 92, 290, 14); c.fill(); rr(c, 46, 400, dw - 92, 330, 14); c.fill()
    col(c, '#FFFFFF'); rr(c, dw / 2 - 62, 150, 124, 66, 14); c.fill(); text(c, 'WC', dw / 2, 200, 46, '#2F7A72')
    col(c, '#FFD84D'); c.arc(dw - 56, dh * 0.56, 22, 0, 2 * PI); c.fill(); col(c, '#E0B93A'); c.arc(dw - 56, dh * 0.56, 10, 0, 2 * PI); c.fill()
    c.restore()
    if dark > 0:
        col(c, '#141B3A', 0.62 * dark); c.rectangle(0, 0, W, H); c.fill()

def soft_bg(c, top='#FFF4E2', bot='#FBE2C4', floor='#F1CFA6', fy=1300):
    lgrad(c, 0, 0, 0, fy, [(0, top, 1), (1, bot, 1)]); c.rectangle(0, 0, W, fy); c.fill()
    lgrad(c, 0, fy, 0, H, [(0, floor, 1), (1, '#E4BA8A', 1)]); c.rectangle(0, fy, W, H - fy); c.fill()
    col(c, '#FFFFFF', 0.5); c.rectangle(0, fy - 6, W, 6); c.fill()

def room_top(c, x, y, w, h, floor='#F3DFC1', rug='#F6B98C'):
    col(c, '#000000', 0.12); rr(c, x + 6, y + 10, w, h, 26); c.fill()
    col(c, '#B98558'); rr(c, x, y, w, h, 26); c.fill()
    col(c, floor); rr(c, x + 16, y + 16, w - 32, h - 32, 14); c.fill()
    col(c, rug); rr(c, x + w * 0.2, y + h * 0.36, w * 0.6, h * 0.36, 30); c.fill()
    col(c, '#FFFFFF', 0.35); rr(c, x + w * 0.2 + 16, y + h * 0.36 + 16, w * 0.6 - 32, h * 0.36 - 32, 20); c.stroke()
    col(c, floor); c.rectangle(x + w / 2 - 60, y - 2, 120, 20); c.fill()      # hueco de la puerta
    col(c, '#57A79D'); rr(c, x + w / 2 - 60, y - 4, 14, 70, 6); c.fill()

# ---------- escenas ----------
def s1(c, t):   # L01-L03 pasillo
    ta = T['abrir']; d = eo(ramp(t, ta, 0.45))
    z = 1.0 + 0.05 * sm(ramp(t, 0, T['L02'])) + 0.22 * sm(ramp(t, ta, 0.6))
    c.save(); c.translate(540, 1120); c.scale(z, z); c.translate(-540, -1120)
    hallway(c, t, door=d)
    if t < ta + 0.12:
        dog_back(c, 540, 1420, 1.05, t, wag=0.5, up=1)
    else:
        b = abs(math.sin((t - ta) * 7)) * 22 * (1 - sm(ramp(t, ta + 0.3, 1.2)))
        dog_front(c, 540, 1420, 1.05, t, look=(0, -0.8), mood=1, bounce=b, wag=1)
    c.restore()
    # etiquetas L02
    k1 = pop(ramp(t, T['pesado'] - 0.5, 0.3)); k2 = pop(ramp(t, T['vigila'] - 0.6, 0.3))
    out = 1 - sm(ramp(t, T['L03'] - 0.1, 0.3))
    if k1 > 0 and out > 0:
        chip(c, 'PESADO', 300, 500, 50, bg='#FFFFFF', fg='#1F2A44', k=k1 * out); xmark(c, 300, 500, 62, ramp(t, T['pesado'] + 0.25, 0.3) * out)
    if k2 > 0 and out > 0:
        chip(c, 'TE VIGILA', 720, 610, 50, bg='#FFFFFF', fg='#1F2A44', k=k2 * out); xmark(c, 720, 610, 62, ramp(t, T['vigila'] + 0.3, 0.3) * out)
    # L03 destellos
    if t > T['L03']:
        for i in range(14):
            tt = (t - T['L03']) * 0.9 + i * 0.37; kk = tt % 1.0
            ang = i * 2.39; r = 250 + 150 * ((i * 7) % 5) / 5
            spark(c, 540 + math.cos(ang) * r, 1000 + math.sin(ang) * r * 0.9 - kk * 40, 14 + 20 * math.sin(kk * PI), a=math.sin(kk * PI))
        hearts_up(c, 540, 760, t, T['L03'] + 0.3, n=4)
        chip(c, 'ESTÁ MEDIDO', 540, 520, 50, bg='#2E7D6B', k=pop(ramp(t, T['medido'] - 0.15, 0.3)))

def path_explore(u, cx, cy, rx, ry, ph=0.0):
    x = cx + math.sin(u * 1.3 + ph) * rx * (0.6 + 0.4 * math.sin(u * 0.7)); y = cy + math.sin(u * 1.9 + ph * 2) * ry
    return x, y
def mover(c, kind, t, room, t_leave, ph):
    x, y, w, h = room; cx, cy = x + w / 2, y + h * 0.54
    u = t * 1.5 + ph
    px, py = path_explore(u, cx, cy, w * 0.3, h * 0.2, ph); qx, qy = path_explore(u + 0.05, cx, cy, w * 0.3, h * 0.2, ph)
    ang = math.atan2(qy - py, qx - px)
    k = sm(ramp(t, t_leave + 0.5, 0.9))
    dxp, dyp = x + w / 2, y + 92
    px, py = lerp(px, dxp, k), lerp(py, dyp, k)
    if k > 0.02: ang = lerp(ang, -PI / 2, sm(k * 1.5))
    if kind == 'dog': dog_top(c, px, py, 0.82, ang, t, wag=1 - k)
    else: baby_top(c, px, py, 1.0, ang)
    return px, py, k
def s2(c, t):   # L04-L05 la prueba
    soft_bg(c, '#EAF6F2', '#D4ECE5', '#C6E2DA', 1560)
    z = 1 + 0.03 * sm(ramp(t, T['L04'], 8))
    c.save(); c.translate(540, 950); c.scale(z, z); c.translate(-540, -950)
    R = ((40, 620, 440, 700), (500, 620, 440, 700))     # bebé, perro
    kd = pop(ramp(t, T['L04'] + 0.5, 0.35)); kb = pop(ramp(t, T['bebes'] - 0.4, 0.35))
    tl = T['salia']
    for i, (room, kk, kind, lab, ph) in enumerate(((R[0], kb, 'baby', 'BEBÉ', 0.4), (R[1], kd, 'dog', 'PERRO', 2.1))):
        if kk <= 0: continue
        x, y, w, h = room
        c.save(); c.translate(x + w / 2, y + h / 2); c.scale(kk, kk); c.translate(-(x + w / 2), -(y + h / 2))
        room_top(c, x, y, w, h)
        # juguetes
        col(c, '#E5352B'); c.arc(x + 110, y + 300, 22, 0, 2 * PI); c.fill()
        col(c, '#4F8FE0'); rr(c, x + w - 150, y + 470, 44, 44, 8); c.fill()
        col(c, '#FFD84D'); rr(c, x + 120, y + 520, 40, 40, 8); c.fill()
        col(c, '#7BC47F'); c.arc(x + w - 120, y + 250, 20, 0, 2 * PI); c.fill()
        # adulto
        ka = sm(ramp(t, tl, 0.8)); ax, ay = x + w / 2, lerp(y + h - 120, y - 40, ka)
        human_top(c, ax, ay, 0.9, a=1 - sm(ramp(t, tl + 0.55, 0.3)))
        px, py, k = mover(c, kind, t, room, tl, ph)
        if k > 0.95:
            for j in range(3):
                kk2 = ((t * 1.2 + j * 0.33) % 1.0)
                col(c, '#4F8FE0', math.sin(kk2 * PI)); c.arc(px - 50 + j * 50, py + 70 + kk2 * 16, 7, 0, 2 * PI); c.fill()
        c.restore()
        chip(c, lab, x + w / 2, y - 52, 46, bg='#1F2A44', k=kk)
    ky = pop(ramp(t, T['L04'] + 0.25, 0.35)) * (1 - sm(ramp(t, T['bebes'] - 0.75, 0.3)))
    if ky > 0.01:
        c.save(); c.translate(260, 930); c.scale(ky, ky); c.rotate(-0.05)
        col(c, '#000000', 0.14); rr(c, -164, -150, 336, 330, 36); c.fill()
        col(c, '#FFFFFF'); rr(c, -170, -160, 340, 330, 36); c.fill(); col(c, '#E5352B'); rr(c, -170, -160, 340, 96, 36); c.fill(); c.rectangle(-170, -110, 340, 46); c.fill()
        text(c, 'HUNGRÍA', 0, -92, 44, '#FFFFFF'); text(c, '1998', 0, 80, 120, '#1F2A44'); c.restore()
    k51 = pop(ramp(t, T['n51'] - 0.2, 0.3)) * (1 - sm(ramp(t, T['L05'] - 0.2, 0.3)))
    chip(c, '51 perros', 720, 452, 52, bg='#FFD84D', fg='#1F2A44', k=k51)
    st = 'CON SU PERSONA' if t < tl else 'CUANDO SE VA'
    kk = pop(ramp(t, T['L05'] + 1.2, 0.3)) if t < tl else pop(ramp(t, tl, 0.3))
    chip(c, st, 540, 452, 48, bg='#2E7D6B' if t < tl else '#E5352B', k=kk if t > T['L05'] else 0)
    c.restore()
    source_card(c, 'Topál et al., 1998', 'Journal of Comparative Psychology', t, T['L04'] + 1.0, T['L06'])

def s3(c, t):   # L06 base segura
    soft_bg(c, '#FFF4E2', '#FBE2C4', '#F3D2A6', 1620)
    z = 1 + 0.04 * sm(ramp(t, T['L06'], 6))
    c.save(); c.translate(540, 980); c.scale(z, z); c.translate(-540, -980)
    room_top(c, 70, 520, 860, 900, rug='#F6C99C')
    cx, cy = 500, 990
    g = 0.75 + 0.25 * math.sin(t * 3)
    rgrad(c, cx, cy, 20, 250, [(0, '#FFE27A', 0.85 * g), (1, '#FFE27A', 0)]); c.arc(cx, cy, 250, 0, 2 * PI); c.fill()
    col(c, '#FFC629', 0.9); c.set_line_width(7); c.set_dash([18, 14], -t * 30); c.arc(cx, cy, 150, 0, 2 * PI); c.stroke(); c.set_dash([])
    tg = ((230, 690, '#E5352B'), (770, 720, '#4F8FE0'), (740, 1270, '#7BC47F'), (240, 1250, '#FFD84D'))
    for i, (x, y, cc) in enumerate(tg):
        col(c, cc)
        if i % 2 == 0: c.arc(x, y, 30, 0, 2 * PI)
        else: rr(c, x - 28, y - 28, 56, 56, 10)
        c.fill()
    u = (t - T['L06']) / 1.55; i = int(u) % 4; f = u - int(u)
    tx, ty, _ = tg[i]; tx = lerp(cx, tx, 0.82); ty = lerp(cy, ty, 0.82)
    k = math.sin(f * PI) ** 0.8
    px, py = lerp(cx, tx, k), lerp(cy + 0, ty, k)
    ang = math.atan2(ty - cy, tx - cx) + (PI if f > 0.5 else 0)
    col(c, '#1F2A44', 0.35); c.set_line_width(6); c.set_dash([4, 16]); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(cx, cy); c.line_to(px, py); c.stroke(); c.set_dash([])
    human_top(c, cx, cy, 1.15)
    dog_top(c, px, py, 0.95, ang, t)
    c.restore()
    chip(c, 'BASE SEGURA', 500, 500, 58, bg='#FFC629', fg='#1F2A44', k=pop(ramp(t, T['base'] - 0.2, 0.3)))

def s4(c, t):   # L07 giro
    rgrad(c, 540, 1000, 100, 1200, [(0, '#3B4C8A', 1), (1, '#1B2347', 1)]); c.rectangle(0, 0, W, H); c.fill()
    k = sm(ramp(t, T['L07'], 1.6))
    for i in range(10):
        a = i * 0.628 + t * 0.2; col(c, '#FFFFFF', 0.05); c.move_to(540, 1000); c.arc(540, 1000, 1500, a, a + 0.2); c.close_path(); c.fill()
    dog_front(c, 540, 1500, 1.75 + 0.12 * k, t, look=(0.3, -0.2), mood=0, tilt=0.26 * sm(ramp(t, T['L07'] + 0.2, 0.5)), wag=0.3)
    kq = pop(ramp(t, T['L07'] + 0.45, 0.3))
    if kq > 0:
        c.save(); c.translate(820, 620); c.scale(kq, kq); c.rotate(0.2 + math.sin(t * 4) * 0.06)
        text(c, '?', 6, 96, 280, '#000000', 0.25); text(c, '?', 0, 90, 280, '#FFD84D'); c.restore()

def toy(c, x, y, s, t, shake=0.0):
    c.save(); c.translate(x, y); c.rotate(math.sin(t * 22) * 0.07 * shake); c.scale(s, s)
    col(c, '#000000', 0.15); ell(c, 0, 4, 80, 14); c.fill()
    lgrad(c, 0, -110, 0, 0, [(0, '#5C9DF0', 1), (1, '#3B78CC', 1)]); rr(c, -70, -110, 140, 110, 26); c.fill()
    col(c, '#1F2A44', 0.35); ell(c, 0, -62, 30, 22); c.fill()
    col(c, '#C98A4B'); rr(c, -18, -70, 36, 14, 7); c.fill(); c.arc(-18, -68, 8, 0, 2 * PI); c.fill(); c.arc(-18, -58, 8, 0, 2 * PI); c.fill(); c.arc(18, -68, 8, 0, 2 * PI); c.fill(); c.arc(18, -58, 8, 0, 2 * PI); c.fill()
    c.restore()
def bar(c, y, label, k, color, note=None, kn=0):
    x, w = 90, 820
    text(c, label, x, y - 20, 40, '#1F2A44', anchor='l')
    col(c, '#FFFFFF'); rr(c, x, y, w, 46, 23); c.fill()
    if k > 0.01:
        col(c, color); rr(c, x, y, max(46, w * k), 46, 23); c.fill()
        col(c, '#FFFFFF'); c.arc(x + max(46, w * k) - 23, y + 23, 13, 0, 2 * PI); c.fill()
        col(c, color); c.set_line_width(4); c.move_to(x + max(46, w * k) - 23, y + 23); c.line_to(x + max(46, w * k) - 23, y + 14); c.stroke()
    if note and kn > 0: chip(c, note, x + w * k + 150, y + 23, 34, bg='#E5352B', k=kn, pad=18)
def s5(c, t):   # L08-L09 Viena
    soft_bg(c, '#FFF4E2', '#FBE2C4', '#F3D2A6', 1210)
    tc, ts, t9, tp = T['con'], T['sin'], T['L09'], T['persona']
    z = 1 + 0.04 * sm(ramp(t, T['L08'], 10))
    c.save(); c.translate(540, 1200); c.scale(z, z); c.translate(-540, -1200)
    # dueño / desconocido
    own_in = 1 - sm(ramp(t, ts - 0.1, 0.6)) + sm(ramp(t, tp - 0.3, 0.5))
    if own_in > 0.01:
        if t > tp - 0.3:
            rgrad(c, 800, 960, 40, 420, [(0, '#FFE27A', 0.7 * own_in), (1, '#FFE27A', 0)]); c.arc(800, 960, 420, 0, 2 * PI); c.fill()
        human(c, 800 + (1 - own_in) * 420, 1290, 0.74, t, look=-1)
    st_in = sm(ramp(t, t9 - 0.2, 0.5)) * (1 - sm(ramp(t, tp - 0.5, 0.4)))
    if st_in > 0.01:
        human(c, 800 + (1 - st_in) * 420, 1290, 0.74, t, grey=True)
        xmark(c, 800, 960, 110, ramp(t, T['noserv'] - 0.1, 0.35) * st_in, lw=34)
    trying = (t > T['juguete'] and t < ts + 1.2) or t > tp
    sad = (t > ts + 1.2 and t < tp)
    md = -1 if sad else (1 if t > tp else 0.6)
    b = abs(math.sin(t * 9)) * 12 if trying else 0
    dog_front(c, 320, 1310, 0.9, t, look=(0.5 if not sad else -0.6, 0.7 if trying else 0.2), mood=md, bounce=b, wag=1 if md > 0 else 0.1, tilt=0.12 if sad else 0)
    kt = pop(ramp(t, T['juguete'] - 0.3, 0.35))
    if kt > 0: toy(c, 540, 1330, 1.15 * kt, t, shake=1 if trying else 0)
    if t > tp: hearts_up(c, 560, 860, t, tp, n=5, spread=260)
    c.restore()
    k1 = cl((t - tc) / (ts - tc + 0.3)); k2 = cl((t - ts - 0.4) / 2.2) * 0.3
    if t > T['juguete']:
        a = sm(ramp(t, T['juguete'], 0.4))
        c.push_group()
        bar(c, 520, 'CON SU DUEÑO', eo(k1) * 0.96 if t > tc else 0, '#2E7D6B')
        bar(c, 650, 'SOLO', k2 if t > ts else 0, '#E08A2E', 'SE RINDE', pop(ramp(t, T['rendian'] - 0.1, 0.3)))
        c.pop_group_to_source(); c.paint_with_alpha(a)
    chip(c, 'SU PERSONA', 770, 1362, 50, bg='#FFC629', fg='#1F2A44', k=pop(ramp(t, tp, 0.3)))
    source_card(c, 'Horn, Huber y Range, 2013', 'PLoS ONE · Viena', t, T['L08'] + 0.6, T['L10'])

def tube(c, x, y, h, k, label, t):
    col(c, '#FFFFFF', 0.9); rr(c, x - 40, y - h, 80, h, 40); c.fill()
    hh = (h - 16) * k
    c.save(); rr(c, x - 32, y - h + 8, 64, h - 16, 32); c.clip()
    lgrad(c, 0, y - hh, 0, y, [(0, '#FF8FB1', 1), (1, '#FF5C8A', 1)]); c.rectangle(x - 40, y - 8 - hh + math.sin(t * 5 + x) * 3, 80, hh + 20); c.fill()
    for i in range(4):
        kk = (t * 0.6 + i * 0.27) % 1; col(c, '#FFFFFF', 0.6 * (1 - kk) * (k > 0.05)); c.arc(x - 16 + i * 11, y - 14 - kk * hh, 5, 0, 2 * PI); c.fill()
    c.restore()
    col(c, '#1F2A44', 0.12); c.set_line_width(4); rr(c, x - 40, y - h, 80, h, 40); c.stroke()
    chip(c, label, x, y - h - 50, 38, bg='#1F2A44', pad=20)
def s6(c, t):   # L10 oxitocina
    soft_bg(c, '#FFEFF3', '#FFD9E3', '#F6C3D0', 1210)
    z = 1 + 0.04 * sm(ramp(t, T['L10'], 6))
    c.save(); c.translate(540, 1200); c.scale(z, z); c.translate(-540, -1200)
    human(c, 740, 1290, 0.68, t, look=-1)
    dog_front(c, 340, 1310, 0.88, t, look=(0.9, -0.9), mood=1, wag=1)
    ex0, ey0, ex1, ey1 = 392, 940, 700, 800
    col(c, '#FF5C8A', 0.8); c.set_line_width(7); c.set_dash([6, 18], -t * 50); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(ex0, ey0); c.line_to(ex1, ey1); c.stroke(); c.set_dash([])
    for i in range(2):
        kk = (t * 0.7 + i * 0.5) % 1
        heart(c, lerp(ex0, ex1, kk if i == 0 else 1 - kk), lerp(ey0, ey1, kk if i == 0 else 1 - kk) - 26, 20)
    c.restore()
    k = eo(ramp(t, T['sube'] - 0.3, 2.2))
    tube(c, 150, 860, 250, 0.18 + 0.72 * k, 'TU PERRO', t); tube(c, 890, 760, 250, 0.18 + 0.72 * k, 'TÚ', t)
    chip(c, 'OXITOCINA', 520, 500, 56, bg='#FF5C8A', k=pop(ramp(t, T['oxi'] - 0.15, 0.3)))
    c.save(); kk = pop(ramp(t, T['oxi'] + 0.1, 0.3)); c.translate(520, 580); c.scale(max(kk, 1e-3), max(kk, 1e-3))
    if kk > 0: text(c, 'la hormona del cariño', 0, 12, 38, '#B23A62', bold=True)
    c.restore()
    source_card(c, 'Nagasawa et al., 2015', 'Science', t, T['L10'] + 0.5, T['L11'])

def s7(c, t):   # L11 - L12 pasillo: miedo → llega
    tm, tc, t12, tsal = T['L11'], T['contigo'], T['L12'], T['salir']
    lit = sm(ramp(t, tc - 0.2, 0.9))
    d = eo(ramp(t, tsal, 0.45))
    hallway(c, t, door=d if t > t12 else 0, dark=(1 - lit) if t < t12 else 0)
    if t < t12:
        # sombras
        for i, (sx, sy) in enumerate(((150, 900), (930, 980), (200, 1500), (900, 1560))):
            a = (1 - lit) * (0.5 + 0.3 * math.sin(t * 3 + i))
            col(c, '#0A0F26', a); ell(c, sx + math.sin(t * 2 + i) * 14, sy, 90, 70); c.fill()
            col(c, '#FFFFFF', a * 0.9); c.arc(sx - 22, sy - 8, 9, 0, 2 * PI); c.fill(); c.arc(sx + 22, sy - 8, 9, 0, 2 * PI); c.fill()
        if lit > 0:
            rgrad(c, 640, 1150, 60, 760, [(0, '#FFE27A', 0.55 * lit), (1, '#FFE27A', 0)]); c.arc(640, 1150, 760, 0, 2 * PI); c.fill()
            human(c, 780 + (1 - lit) * 400, 1440, 0.9, t, look=-1, a=1)
        dog_front(c, 380, 1440, 1.0, t, look=(0.8 * lit, -0.5 * lit), mood=lerp(-1, 1, lit) if lit > 0.5 else -1, wag=lit, tilt=0.0)
        chip(c, 'PESADO', 300, 640, 50, bg='#FFFFFF', fg='#1F2A44', k=pop(ramp(t, tm + 1.0, 0.3)) * (1 - sm(ramp(t, tc - 0.5, 0.3))))
        xmark(c, 300, 640, 66, ramp(t, tm + 1.6, 0.3) * (1 - sm(ramp(t, tc - 0.5, 0.3))))
        if lit > 0.8: hearts_up(c, 560, 820, t, tc + 0.5, n=4)
        chip(c, 'MENOS MIEDO', 540, 560, 54, bg='#2E7D6B', k=pop(ramp(t, T['miedo'] - 0.5, 0.3)))
    else:
        if t < tsal + 0.1:
            dog_back(c, 540, 1440, 1.05, t, wag=0.6, up=1)
        else:
            human(c, 540, 1300, 0.86, t, look=0, wave=sm(ramp(t, T['dile'] - 0.2, 0.4)))
            b = abs(math.sin((t - tsal) * 8)) * 26
            dog_back(c, 540, 1560, 1.05, t, wag=1.3, up=1)
            kb = pop(ramp(t, T['dile'], 0.3))
            if kb > 0:
                c.save(); c.translate(760, 540); c.scale(kb, kb)
                col(c, '#000000', 0.15); rr(c, -146, -72, 300, 160, 50); c.fill()
                col(c, '#FFFFFF'); rr(c, -150, -80, 300, 160, 50); c.fill(); c.move_to(-90, 70); c.line_to(-130, 130); c.line_to(-40, 76); c.fill()
                text(c, '¡Hola!', 0, 26, 76, '#1F2A44'); c.restore()
            if t > T['volver'] - 0.6: hearts_up(c, 300, 1100, t, T['volver'] - 0.6, n=6, spread=300)

def s8(c, t):   # L13 veterinario
    soft_bg(c, '#EAF6F2', '#D4ECE5', '#C6E2DA', 1330)
    k = pop(ramp(t, T['L13'] + 0.1, 0.4))
    dog_front(c, 180, 1440, 0.8, t, look=(0.6, -0.2), mood=-1 if t < T['vet'] - 0.4 else 0.5, wag=0.3, tilt=0.1)
    c.save(); c.translate(610, 860); c.scale(max(k, 1e-3) * 0.94, max(k, 1e-3) * 0.94)
    if k > 0:
        col(c, '#000000', 0.14); rr(c, -314, -292, 640, 600, 50); c.fill()
        col(c, '#FFFFFF'); rr(c, -320, -300, 640, 600, 50); c.fill()
        text(c, 'Si cuando te vas…', 0, -220, 46, '#1F2A44')
        for i, (lab, ic) in enumerate((('llora', 0), ('rompe cosas', 1))):
            yy = -130 + i * 110; kk = pop(ramp(t, (T['llora'], T['rompe'])[i] - 0.15, 0.3))
            if kk <= 0: continue
            col(c, '#FDEDEC'); rr(c, -270, yy - 44, 540, 90, 45); c.fill()
            if ic == 0:
                col(c, '#4F8FE0'); c.move_to(-220, yy - 30); c.curve_to(-250, yy + 6, -240, yy + 30, -220, yy + 30); c.curve_to(-200, yy + 30, -190, yy + 6, -220, yy - 30); c.fill()
            else:
                col(c, '#E08A2E'); rr(c, -246, yy - 22, 52, 44, 10); c.fill(); col(c, '#FDEDEC'); c.set_line_width(6); c.move_to(-232, yy - 24); c.line_to(-216, yy); c.line_to(-228, yy + 24); c.stroke()
            text(c, lab, -160, yy + 16, 46, '#B23A2E', anchor='l')
        ko = pop(ramp(t, T['rompe'] + 1.2, 0.3))
        if ko > 0: text(c, 'eso ya es otra historia', 0, 82, 40, '#5B6478', a=min(1, ko))
        kv = pop(ramp(t, T['vet'] - 0.6, 0.35))
        if kv > 0:
            c.save(); c.translate(0, 196); c.scale(kv, kv)
            col(c, '#2E7D6B'); rr(c, -270, -66, 540, 132, 66); c.fill()
            col(c, '#FFFFFF'); c.arc(-204, 0, 44, 0, 2 * PI); c.fill(); col(c, '#2E7D6B'); rr(c, -214, -28, 20, 56, 5); c.fill(); rr(c, -232, -10, 56, 20, 5); c.fill()
            text(c, 'veterinario', 40, 18, 52, '#FFFFFF'); c.restore()
    c.restore()

def s9(c, t):   # cierre
    t0 = T['cierre']
    lgrad(c, 0, 0, 0, 1330, [(0, '#BFE6FF', 1), (1, '#EAF7FF', 1)]); c.rectangle(0, 0, W, 1330); c.fill()
    for i, (x, y, s) in enumerate(((180, 700, 1.0), (820, 620, 1.3), (520, 860, 0.8))):
        xx = (x + t * 14 * (i + 1)) % (W + 300) - 150
        col(c, '#FFFFFF', 0.9); ell(c, xx, y, 90 * s, 34 * s); c.fill(); ell(c, xx - 40 * s, y - 20 * s, 50 * s, 34 * s); c.fill(); ell(c, xx + 36 * s, y - 26 * s, 60 * s, 40 * s); c.fill()
    lgrad(c, 0, 1330, 0, H, [(0, '#9BD67F', 1), (1, '#6DB85C', 1)]); c.rectangle(0, 1330, W, H - 1330); c.fill()
    human(c, 700, 1440, 0.86, t, look=-1, wave=sm(ramp(t, t0 + 1.6, 0.4)))
    dog_front(c, 560, 1470, 0.72, t, look=(0.6, -0.8), mood=1, wag=1, tilt=0.12)
    k = sm(ramp(t, t0 + 0.2, 1.7))
    px = lerp(-80, 560, k); py = 1180 - math.sin(k * PI) * 560 + k * -180
    ang = math.atan2(-(math.cos(k * PI) * 560 * PI + 180), 640) if k < 1 else 0.2
    col(c, '#FFFFFF', 0.8); c.set_line_width(6); c.set_dash([4, 18]); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(40):
        kk = k * j / 40
        xx = lerp(-80, 560, kk); yy = 1180 - math.sin(kk * PI) * 560 + kk * -180
        c.move_to(xx, yy) if j == 0 else c.line_to(xx, yy)
    c.stroke(); c.set_dash([])
    c.save(); c.translate(px, py); c.rotate(ang); c.scale(1.5, 1.5)
    col(c, '#FFFFFF'); c.move_to(60, 0); c.line_to(-50, -36); c.line_to(-30, 0); c.close_path(); c.fill()
    col(c, '#DCE6F2'); c.move_to(60, 0); c.line_to(-50, 30); c.line_to(-30, 0); c.close_path(); c.fill()
    col(c, '#B9C7DA'); c.move_to(-30, 0); c.line_to(-36, 26); c.line_to(-10, 6); c.close_path(); c.fill(); c.restore()
    if k >= 1: hearts_up(c, 600, 920, t, t0 + 1.9, n=6, spread=300)
    chip(c, 'ENVÍASELO', 540, 560, 64, bg='#E5352B', k=pop(ramp(t, t0, 0.3)))

SC = [(0, s1), (T['L04'], s2), (T['L06'], s3), (T['L07'], s4), (T['L08'], s5), (T['L10'], s6), (T['L11'], s7), (T['L13'], s8), (T['cierre'], s9)]

# ---------- subtítulos ----------
def chunks():
    out = []; cur = []
    for w in WORDS:
        cur.append(w); s = ' '.join(x['p'] for x in cur)
        if len(cur) >= 3 or len(s) >= 15 or w['p'][-1] in '.,:;?!…' or w.get('br'):
            out.append(cur); cur = []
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
    ws = [x['p'].upper() for x in cur]; wd = [tw(c, s, size) for s in ws]
    tot = sum(wd) + gap * (len(ws) - 1)
    if tot > 900: size = int(size * 900 / tot); wd = [tw(c, s, size) for s in ws]; tot = sum(wd) + gap * (len(ws) - 1)
    x = 540 - tot / 2; y = 330
    k = pop(ramp(t, cur[0]['inicio'] - 0.05, 0.14)); k = 0.85 + 0.15 * k
    c.save(); c.translate(540, y - 22); c.scale(k, k); c.translate(-540, -(y - 22))
    col(c, '#141B3A', 0.82); rr(c, x - 34, y - size * 0.98, tot + 68, size * 1.5, 30); c.fill()
    for i, (s, w) in enumerate(zip(ws, wd)):
        act = cur[i]['inicio'] - 0.03 <= t and (i == len(cur) - 1 or t < cur[i + 1]['inicio'] - 0.03)
        if act:
            col(c, '#FFD84D'); rr(c, x - 12, y - size * 0.88, w + 24, size * 1.3, 18); c.fill()
            text(c, s, x, y, size, '#141B3A', anchor='l')
        else:
            text(c, s, x, y, size, '#FFFFFF', anchor='l')
        x += w + gap
    c.restore()

def frame(c, t):
    idx = 0
    for i, (st, _) in enumerate(SC):
        if t >= st: idx = i
    st, fn = SC[idx]; d = 0.3
    if idx > 0 and t - st < d:
        e = eo((t - st) / d)
        c.save(); c.translate(-W * e, 0); SC[idx - 1][1](c, t); c.restore()
        c.save(); c.translate(W * (1 - e), 0); c.rectangle(0, 0, W, H); c.clip(); fn(c, t); c.restore()
    else:
        fn(c, t)
    subs(c, t)

def main():
    a = float(sys.argv[1]); b = float(sys.argv[2]); out = sys.argv[3]
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf)
    if out.endswith('.png'):
        frame(c, a); surf.write_to_png(out); return
    tmp = out.replace('.mp4', '.tmp.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    n0, n1 = round(a * FPS), round(b * FPS)
    for n in range(n0, n1):
        frame(c, n / FPS); surf.flush(); p.stdin.write(surf.get_data())
    p.stdin.close()
    if p.wait() == 0: os.rename(tmp, out)
main()
