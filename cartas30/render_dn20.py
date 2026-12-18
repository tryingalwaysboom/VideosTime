"""«Si tu hijo escribe al revés» (@escribirconpinti). Diseño plano y limpio con cairo; sin personajes. Comandos: info | still t... | render P N"""
import os, sys, json, math, subprocess, functools
import numpy as np, cairocffi as cairo
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
_argv = sys.argv; sys.argv = [sys.argv[0]]
from art import font, F_ANTON, F_AND, F_BAL
sys.argv = _argv
from guion_dn20 import LINEAS
W, H, FPS = 1080, 1920, 30
VOZ = os.path.join(HERE, "voz_dn20"); TMP = os.path.join(HERE, "tmp_dn20"); os.makedirs(TMP, exist_ok=True)
PI = math.pi

def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
INK, CORAL, GREEN, YEL, BLUE, TEAL, PURP, ORG, PINK, CREAM, NAVY, WHITE = [rgb(x) for x in
    ("22223B", "FF5A5F", "2BB673", "FFD84D", "4D7CFF", "2EC4B6", "8B5CF6", "FF9F43", "FF7EB6", "FFF8E7", "1B1F3B", "FFFFFF")]

# ------------------------------------------------------------------ tiempos
def dur(lid):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(VOZ, lid + ".wav")], capture_output=True, text=True).stdout.strip())
ST, EN = {}, {}; _t = 0.12
for lid, *_ in LINEAS:
    try: d = dur(lid)
    except Exception: d = 4.0
    ST[lid] = _t; EN[lid] = _t + d; _t = EN[lid] + {"N1_gancho": .45, "N11_cuaderno": .22, "N12_pregunta": .45}.get(lid, .34)
TOTAL = round(_t + 1.0, 2)
def S(l): return ST[l]
def E(l): return EN[l]

# ------------------------------------------------------------------ utilidades
def ease(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def back(x, s=1.9):
    x = max(0., min(1., x)); x -= 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def pop(t, d=.0, dur_=.35): return max(.001, back((t - d) / dur_))
def lerp(a, b, x): return a + (b - a) * x
def mix(c1, c2, x): return tuple(lerp(a, b, x) for a, b in zip(c1, c2))

def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -PI / 2, 0); c.arc(x + w - r, y + h - r, r, 0, PI / 2)
    c.arc(x + r, y + h - r, r, PI / 2, PI); c.arc(x + r, y + r, r, PI, 3 * PI / 2); c.close_path()

_bgc = {}
def bg(c, c1, c2, dots=True):
    key = (c1, c2)
    if key not in _bgc:
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); g = cairo.Context(s)
        gr = cairo.LinearGradient(0, 0, 0, H); gr.add_color_stop_rgb(0, *rgb(c1)); gr.add_color_stop_rgb(1, *rgb(c2)); g.set_source(gr); g.paint()
        if dots:
            g.set_source_rgba(1, 1, 1, .10)
            for yy in range(0, H + 80, 80):
                for xx in range(((yy // 80) % 2) * 40, W + 80, 80): g.arc(xx, yy, 5, 0, 2 * PI); g.fill()
        _bgc[key] = s
    c.set_source_surface(_bgc[key], 0, 0); c.paint()

def shadow_rect(c, x, y, w, h, r, off=14, a=.22):
    for i, k in enumerate((1.0, .66, .33)):
        c.set_source_rgba(0, 0, 0, a * .35); rrect(c, x - i * 3, y + off - i * 3 + 3, w + i * 6, h + i * 6, r + i * 3); c.fill()

def paper(c, cx, cy, w, h, rot=0, sc=1., alpha=1.):
    c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(sc, sc)
    shadow_rect(c, -w / 2, -h / 2, w, h, 34)
    c.set_source_rgb(*CREAM); rrect(c, -w / 2, -h / 2, w, h, 34); c.fill()
    c.set_source_rgba(.30, .50, .90, .35); c.set_line_width(5)
    n = int(h // 125)
    for i in range(1, n + 1):
        y = -h / 2 + 60 + i * 125 - 40
        if y < h / 2 - 40: c.move_to(-w / 2 + 40, y); c.line_to(w / 2 - 40, y); c.stroke()
    c.set_source_rgba(1, .35, .35, .6); c.set_line_width(5); c.move_to(-w / 2 + 110, -h / 2 + 24); c.line_to(-w / 2 + 110, h / 2 - 24); c.stroke()
    c.restore()

@functools.lru_cache(maxsize=None)
def _pil_layer(text, size, fill, fpath, stroke, sfill, pad=40):
    f = font(fpath, size); d = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    bb = d.textbbox((0, 0), text, font=f, stroke_width=stroke); w, h = bb[2] - bb[0] + pad * 2, bb[3] - bb[1] + pad * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((pad - bb[0], pad - bb[1]), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
    return _to_surface(im)
def _to_surface(im):
    a = np.array(im, dtype=np.uint8); al = a[..., 3:4].astype(np.uint16)
    rgbp = (a[..., :3].astype(np.uint16) * al // 255).astype(np.uint8)
    out = np.ascontiguousarray(np.dstack([rgbp[..., 2], rgbp[..., 1], rgbp[..., 0], a[..., 3]]))
    return cairo.ImageSurface.create_for_data(out, cairo.FORMAT_ARGB32, im.width, im.height, im.width * 4), out, im.width, im.height
def txt(c, text, cx, cy, size=120, fill=(255, 255, 255), fpath=F_ANTON, sc=1., rot=0., alpha=1., stroke=0, sfill=(34, 34, 59)):
    s, _a, w, h = _pil_layer(text, int(size), tuple(fill), fpath, stroke, tuple(sfill))
    c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(sc, sc); c.set_source_surface(s, -w / 2, -h / 2); c.paint_with_alpha(alpha); c.restore()
def F3(col): return tuple(int(v * 255) for v in col)

# ------------------------------------------------------------------ glifos trazados
GLY = {
 "S": [(.82, .16), (.55, .02), (.25, .10), (.20, .32), (.45, .48), (.75, .62), (.82, .82), (.58, .98), (.25, .94), (.12, .80)],
 "b": [(.22, .0), (.22, .50), (.22, 1.0), (.22, .55), (.50, .38), (.78, .55), (.82, .82), (.52, 1.0), (.22, .92)],
 "d": [(.78, .0), (.78, .50), (.78, 1.0), (.78, .55), (.50, .38), (.22, .55), (.18, .82), (.48, 1.0), (.78, .92)],
 "3": [(.16, .10), (.45, .0), (.78, .12), (.76, .36), (.46, .49), (.80, .62), (.84, .86), (.50, 1.0), (.14, .90)],
 "2": [(.16, .20), (.42, .02), (.78, .12), (.76, .40), (.14, 1.0), (.86, 1.0)],
 "5": [(.80, .02), (.28, .02), (.22, .46), (.55, .40), (.84, .60), (.82, .88), (.50, 1.0), (.14, .90)],
 "z": [(.16, .12), (.84, .12), (.16, .88), (.84, .88)],
}
def _cr(pts, n=10):
    P = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            u = k / n; u2, u3 = u * u, u * u * u
            out.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u3) for j in (0, 1)))
    out.append(pts[-1]); return out
if True:
    _GP = {}
    for k, v in GLY.items():
        pl = _cr(v) if k != "z" else [v[0]] + [(v[0][0] + (v[1][0] - v[0][0]) * i / 8, v[0][1] + (v[1][1] - v[0][1]) * i / 8) for i in range(1, 9)] + [(v[1][0] + (v[2][0] - v[1][0]) * i / 10, v[1][1] + (v[2][1] - v[1][1]) * i / 10) for i in range(1, 11)] + [(v[2][0] + (v[3][0] - v[2][0]) * i / 8, v[2][1] + (v[3][1] - v[2][1]) * i / 8) for i in range(1, 9)]
        cum = [0.]
        for a, b in zip(pl, pl[1:]): cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        _GP[k] = (pl, cum)

def glyph(c, ch, cx, cy, size, prog=1., mirror=False, color=INK, lw=None, sx=1., tip=False):
    pl, cum = _GP[ch]; lw = lw or size * .085; tot = cum[-1] * max(0., min(1., prog))
    if tot <= 0: return None
    pts = []
    for i, (u, v) in enumerate(pl):
        if cum[i] > tot:
            a = pl[i - 1]; r = (tot - cum[i - 1]) / max(1e-6, cum[i] - cum[i - 1]); u = a[0] + (u - a[0]) * r; v = a[1] + (v - a[1]) * r; pts.append((u, v)); break
        pts.append((u, v))
    X = lambda u: cx + (((1 - u) if mirror else u) - .5) * size * .9 * sx
    Y = lambda v: cy + (v - .5) * size
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgb(*color); c.set_line_width(lw)
    for i, (u, v) in enumerate(pts):
        wob = math.sin(i * 1.7 + ord(ch)) * size * .006
        (c.move_to if i == 0 else c.line_to)(X(u) + wob, Y(v) - wob)
    c.stroke(); c.restore(); return X(pts[-1][0]), Y(pts[-1][1])

# ------------------------------------------------------------------ objetos
def star(c, x, y, r, col=YEL, a=1., rot=0.):
    c.save(); c.translate(x, y); c.rotate(rot); c.set_source_rgba(*col, a)
    for i in range(8):
        ang = i * PI / 4; rr = r if i % 2 == 0 else r * .32; c.line_to(math.cos(ang) * rr, math.sin(ang) * rr)
    c.close_path(); c.fill(); c.restore()
def sparkles(c, cx, cy, t, n=6, R=330, col=YEL, d=0.):
    for i in range(n):
        ph = (t - d - i * .09)
        if ph < 0: continue
        a = ph * 2.4; s = math.sin(min(1, ph * 2.2) * PI) if ph < .46 else 0
        if s > 0: star(c, cx + math.cos(i * 2.4) * R * (.6 + .4 * math.sin(i)), cy + math.sin(i * 2.4) * R * .8, 34 * s + 8, col, s, ph)

def pencil(c, x, y, ang, s=1., end="eraser"):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    L = 520
    if end == "tip": c.scale(-1, 1)
    c.set_source_rgba(0, 0, 0, .12); rrect(c, 8, 16, L - 60, 78, 16); c.fill()
    c.set_source_rgb(*PINK); rrect(c, 0, -2, 78, 80, 18); c.fill()
    c.set_source_rgb(.72, .74, .78); c.rectangle(78, -2, 36, 80); c.fill()
    c.set_source_rgb(*YEL); c.rectangle(114, -2, 290, 80); c.fill()
    c.set_source_rgb(*mix(YEL, (1, .6, 0), .45)); c.rectangle(114, 54, 290, 24); c.fill()
    c.set_source_rgb(.95, .78, .56); c.move_to(404, -2); c.line_to(L, 38); c.line_to(404, 78); c.close_path(); c.fill()
    c.set_source_rgb(*INK); c.move_to(L - 46, 30); c.line_to(L, 38); c.line_to(L - 46, 46); c.close_path(); c.fill()
    c.restore()

def finger(c, x, y, ang=-.95, s=1.):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.set_source_rgba(0, 0, 0, .12); rrect(c, -4, -36, 520, 92, 46); c.fill()
    c.set_source_rgb(1, .80, .68); rrect(c, -10, -46, 520, 92, 46); c.fill()
    c.set_source_rgb(1, .88, .80); rrect(c, 8, -36, 92, 50, 24); c.fill()
    c.restore()

def check(c, cx, cy, r, p=1., col=WHITE, lw=34):
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgb(*col); c.set_line_width(lw)
    pts = [(cx - r * .55, cy + r * .02), (cx - r * .12, cy + r * .45), (cx + r * .62, cy - r * .42)]
    seg1 = math.hypot(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]); seg2 = math.hypot(pts[2][0] - pts[1][0], pts[2][1] - pts[1][1]); tot = (seg1 + seg2) * p
    c.move_to(*pts[0])
    if tot <= seg1: r_ = tot / seg1; c.line_to(lerp(pts[0][0], pts[1][0], r_), lerp(pts[0][1], pts[1][1], r_))
    else:
        c.line_to(*pts[1]); r_ = (tot - seg1) / seg2; c.line_to(lerp(pts[1][0], pts[2][0], r_), lerp(pts[1][1], pts[2][1], r_))
    c.stroke(); c.restore()
def cross(c, cx, cy, r, p=1., col=CORAL, lw=44):
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*col); c.set_line_width(lw)
    q = min(1, p * 2); c.move_to(cx - r, cy - r); c.line_to(cx - r + 2 * r * q, cy - r + 2 * r * q); c.stroke()
    if p > .5: q = (p - .5) * 2; c.move_to(cx + r, cy - r); c.line_to(cx + r - 2 * r * q, cy - r + 2 * r * q); c.stroke()
    c.restore()

def badge(c, cx, cy, w, h, col, sc=1., rot=0., r=44):
    c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(sc, sc); shadow_rect(c, -w / 2, -h / 2, w, h, r, 12); c.set_source_rgb(*col); rrect(c, -w / 2, -h / 2, w, h, r); c.fill(); c.restore()

# ------------------------------------------------------------------ escenas  (c, t, T)
def sc_hook_a(c, t, T):
    bg(c, "FFD84D", "FFB938"); p = pop(t); paper(c, 540, 740, 780, 840, -.07, p)
    gp = ease(t / .85); glyph(c, "S", 540, 750, 560 * p, gp, True, CORAL, 52)
    if t > .95:
        q = ease((t - .95) / .35); c.save(); c.set_source_rgb(*CORAL); c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.arc(540, 750, 395 + math.sin(t * 9) * 5, -PI / 2, -PI / 2 + 2 * PI * q); c.stroke(); c.restore()
    if t > 1.2: txt(c, "?", 835, 380, 260, F3(INK), F_ANTON, back((t - 1.2) / .3), .2)

def sc_hook_b(c, t, T):
    bg(c, "FF5A5F", "D93A4A"); p = pop(t)
    c.save(); c.translate(540, 700); c.scale(p, p); c.rotate(PI / 8); c.set_source_rgb(1, 1, 1)
    for i in range(8): ang = i * PI / 4; c.line_to(math.cos(ang) * 400, math.sin(ang) * 400)
    c.close_path(); c.fill(); c.set_source_rgb(*CORAL)
    for i in range(8): ang = i * PI / 4; c.line_to(math.cos(ang) * 368, math.sin(ang) * 368)
    c.close_path(); c.fill(); c.restore()
    txt(c, "ESPERA", 540, 700, 190, (255, 255, 255), F_ANTON, p, 0)
    sh = math.sin(t * 22) * 16 if t > .4 else 0; pencil(c, 800 + sh, 280, 2.1, .85 * pop(t, .15))

def sc_s_paper(c, t, T, mode="write"):
    bg(c, "A8D8FF", "6FB1FF"); p = pop(t); paper(c, 540, 720, 780, 840, .05, p)
    glyph(c, "S", 540, 740, 560 * p, ease(t / .9), True, CORAL, 52)
    sparkles(c, 540, 740, t - .9, 5, 400, YEL)
    if t > .9: pencil(c, 800, 1150, 2.5, .8 * min(1, (t - .9) * 3), "tip")

def sc_clock(c, t, T):
    bg(c, "FF9F43", "FF7A3D"); p = pop(t); c.save(); c.translate(540, 720); c.scale(p, p)
    for i in range(7):
        y = -330 + i * 110; c.set_source_rgba(1, 1, 1, .22); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
        x0 = -520 - ((t * 1400 + i * 233) % 700); c.move_to(x0 + 280, y); c.line_to(x0 + 620, y); c.stroke()
    c.set_source_rgb(1, 1, 1); c.arc(0, 0, 300, 0, 2 * PI); c.fill(); c.set_source_rgb(*INK); c.set_line_width(22); c.arc(0, 0, 300, 0, 2 * PI); c.stroke()
    for i in range(12): a = i * PI / 6; c.move_to(math.cos(a) * 250, math.sin(a) * 250); c.line_to(math.cos(a) * 278, math.sin(a) * 278); c.set_line_width(12); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(24); a = t * 14 - PI / 2; c.move_to(0, 0); c.line_to(math.cos(a) * 230, math.sin(a) * 230); c.stroke()
    c.set_line_width(30); a = t * 1.2 - PI / 2; c.move_to(0, 0); c.line_to(math.cos(a) * 150, math.sin(a) * 150); c.stroke(); c.restore()
    txt(c, "¡rápido!", 540, 1120, 130, (255, 255, 255), F_ANTON, pop(t, .2), -.05, 1, 8)

def sc_erase_half(c, t, T):
    bg(c, "FFE3A3", "FFCB6B"); paper(c, 540, 720, 780, 840, -.04, 1.)
    q = ease((t - .35) / (T - .5)); glyph(c, "S", 540, 740, 560, 1., True, CORAL, 52)
    c.save(); c.set_source_rgb(*CREAM); c.rectangle(0, 0, 0, 0)
    c.restore()
    # borrado: franja crema que cubre desde la izquierda
    if q > 0:
        c.save(); c.translate(540, 720); c.rotate(-.04); c.set_source_rgb(*CREAM); c.rectangle(-330, -300, 660 * q * .75, 600); c.fill(); c.restore()
    pencil(c, 220 + 660 * q * .75 + math.sin(t * 26) * 18, 640 + math.sin(t * 26) * 30, .55, .9)

def sc_check(c, t, T):
    bg(c, "3DDC84", "22A765"); p = pop(t)
    c.save(); c.translate(540, 700); c.scale(p, p); c.set_source_rgba(0, 0, 0, .15); c.arc(0, 14, 360, 0, 2 * PI); c.fill(); c.set_source_rgb(1, 1, 1); c.arc(0, 0, 360, 0, 2 * PI); c.fill(); c.restore()
    check(c, 540, 700, 280 * p, ease((t - .2) / .4), GREEN, 66)
    badge(c, 540, 1130, 640, 190, INK, pop(t, .5), -.05); txt(c, "NORMAL", 540, 1130, 140, (255, 255, 255), F_ANTON, pop(t, .5), -.05)

def sc_check_paper(c, t, T):
    bg(c, "B9F3D0", "7FE0A8"); paper(c, 540, 720, 780, 840, .04, 1.); glyph(c, "S", 540, 740, 560, 1., True, CORAL, 52)
    badge(c, 800, 330, 220, 220, GREEN, pop(t, .15)); check(c, 800, 330, 80 * pop(t, .15), ease((t - .3) / .35), WHITE, 30); sparkles(c, 800, 330, t - .3, 6, 200, YEL)

def sc_age(c, t, T):
    bg(c, "4D7CFF", "2F56D9"); p = pop(t)
    txt(c, "6-7", 540, 650, 520, (255, 255, 255), F_ANTON, p, 0, 1, 14, (27, 31, 59)); txt(c, "AÑOS", 540, 1000, 230, F3(YEL), F_ANTON, pop(t, .25), -.03, 1, 10, (27, 31, 59))

def sc_lr(c, t, T):
    bg(c, "1B1F3B", "2B3260"); cyc = (t * 1.6) % 2; sw = ease(abs(cyc - 1) * 1.0)
    lx = lerp(300, 780, sw); rx = lerp(780, 300, sw)
    badge(c, lx, 600, 400, 200, CORAL, pop(t), 0, 60); txt(c, "IZQ", lx, 600, 120, (255, 255, 255), F_ANTON)
    badge(c, rx, 900, 400, 200, TEAL, pop(t, .1), 0, 60); txt(c, "DER", rx, 900, 120, (255, 255, 255), F_ANTON)
    txt(c, "?", 540, 1160, 300, F3(YEL), F_ANTON, 1 + .08 * math.sin(t * 8), .15 * math.sin(t * 5))

def sc_brain(c, t, T):
    bg(c, "6FB1FF", "4D7CFF"); p = pop(t)
    c.save(); c.translate(540, 700); c.scale(p, p); col = (1, .62, .75)
    for dx in (-150, 150):
        c.set_source_rgb(*mix(col, (1, 1, 1), .0 if dx < 0 else .0)); c.arc(dx, 0, 220, 0, 2 * PI); c.fill()
    c.set_source_rgb(*mix(col, INK, .25)); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(0, -200); c.curve_to(40, -80, -40, 60, 0, 200); c.stroke()
    for i, (dx, dy) in enumerate(((-210, -80), (-120, 60), (-230, 90), (210, -70), (110, 70), (230, 100))):
        c.move_to(dx - 50, dy); c.curve_to(dx - 20, dy - 40, dx + 20, dy + 40, dx + 50, dy); c.stroke()
    c.restore()
    for sgn, col2 in ((-1, CORAL), (1, TEAL)):
        a = t * 3 * sgn; ax = 540 + sgn * 330 + math.cos(a) * 30; ay = 360 + math.sin(a) * 30; k = pop(t, .3)
        c.save(); c.translate(ax, ay); c.scale(k, k); c.set_source_rgb(*col2); c.set_line_width(40); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.move_to(-sgn * 90, 0); c.line_to(sgn * 90, 0); c.stroke(); c.move_to(sgn * 20, -70); c.line_to(sgn * 90, 0); c.line_to(sgn * 20, 70); c.stroke(); c.restore()
    txt(c, "?", 540, 1100, 280, (255, 255, 255), F_ANTON, pop(t, .5), math.sin(t * 7) * .1)

def sc_bd(c, t, T, phase=0):
    bg(c, "FFB86B", "FF9340"); p = pop(t)
    if phase == 0:
        paper(c, 300, 740, 440, 700, -.05, p); paper(c, 780, 740, 440, 700, .05, p)
        glyph(c, "b", 300, 750, 440, ease(t / .8), False, INK, 40); glyph(c, "d", 780, 750, 440, ease((t - .5) / .8), False, CORAL, 40)
    elif phase == 1:
        s_ = ease((t % 1.0) / .5) if (t % 1.0) < .5 else 1 - ease(((t % 1.0) - .5) / .5); x1 = lerp(300, 780, s_); x2 = lerp(780, 300, s_)
        yy = math.sin(s_ * PI) * 160
        paper(c, x1, 740 - yy, 440, 700, -.05); glyph(c, "b", x1, 750 - yy, 440, 1., False, INK, 40)
        paper(c, x2, 740 + yy, 440, 700, .05); glyph(c, "d", x2, 750 + yy, 440, 1., False, CORAL, 40)
    else:
        c.set_source_rgba(1, 1, 1, .8); c.set_line_width(10); c.set_dash([24, 20]); c.move_to(540, 330); c.line_to(540, 1160); c.stroke(); c.set_dash([])
        glyph(c, "b", 310, 750, 440, 1., False, INK, 40); glyph(c, "d", 770, 750, 440, 1., False, CORAL, 40)
        txt(c, "¿b = d?", 540, 1110, 130, (255, 255, 255), F_ANTON, pop(t, .2), 0, 1, 8, (27, 31, 59))

def sc_flip(c, t, T, ch="3", c1="7C4DFF", c2="5A2FD6"):
    bg(c, c1, c2); paper(c, 540, 720, 780, 840, -.03, pop(t))
    f = ease((t - .8) / .35); sx = math.cos(f * PI); mir = f > .5; col = mix(GREEN, CORAL, f)
    glyph(c, ch, 540, 740, 560, ease(t / .7), mir, col, 52, abs(sx) if f > 0 else 1.)
    if t > 1.15: badge(c, 800, 330, 200, 200, CORAL, pop(t, 1.15)); cross(c, 800, 330, 46 * pop(t, 1.15), ease((t - 1.25) / .25), WHITE, 26)
    if t < .8 and t > .6: badge(c, 800, 330, 200, 200, GREEN, pop(t, .6)); check(c, 800, 330, 76, ease((t - .65) / .15), WHITE, 26)

def sc_erase_big(c, t, T):
    bg(c, "FF5A5F", "D93A4A"); paper(c, 540, 720, 780, 840, .03, 1.); glyph(c, "S", 540, 740, 560, 1., True, CORAL, 52)
    q = ease(t / (T - .2)); c.save(); c.translate(540, 720); c.rotate(.03); c.set_source_rgb(*CREAM)
    for k in range(6):
        yy = -330 + k * 110; qq = max(0, min(1, q * 1.4 - k * .12)); c.rectangle(-330, yy, 660 * qq, 112)
    c.fill(); c.restore()
    sw = math.sin(t * 24); pencil(c, 540 + sw * 280, 600 + (t * 300) % 500, .5, .9)

def sc_x(c, t, T):
    bg(c, "FF5A5F", "D93A4A"); p = pop(t); c.save(); c.translate(540, 700); c.scale(p, p); c.set_source_rgb(1, 1, 1); c.arc(0, 0, 340, 0, 2 * PI); c.fill(); c.restore()
    cross(c, 540, 700, 190 * p, ease((t - .1) / .4), CORAL, 70); txt(c, "BORRAR", 540, 1130, 150, (255, 255, 255), F_ANTON, pop(t, .4), -.04, 1, 8, (110, 20, 30))

def sc_bubble(c, t, T):
    bg(c, "1B1F3B", "2B3260"); p = pop(t); c.save(); c.translate(540, 700); c.scale(p, p); c.set_source_rgb(1, 1, 1); rrect(c, -380, -230, 760, 420, 90); c.fill()
    c.move_to(-120, 190); c.line_to(-210, 330); c.line_to(20, 190); c.close_path(); c.fill()
    c.set_source_rgb(*INK)
    for i in range(3): c.arc(-130 + i * 130, -20 - abs(math.sin(t * 5 - i * .6)) * 40, 38, 0, 2 * PI); c.fill()
    c.restore(); txt(c, "sin explicar", 540, 1130, 120, F3(YEL), F_ANTON, pop(t, .35), .03)

def sc_tray(c, t, T, ch="S", kind="flour"):
    bg(c, *(("2EC4B6", "1C9C90") if kind == "flour" else ("E9C98A", "D6AA62"))); p = pop(t)
    c.save(); c.translate(540, 760); c.scale(p, p); shadow_rect(c, -400, -380, 800, 760, 50)
    c.set_source_rgb(*((.26, .27, .38) if kind == "flour" else (.55, .38, .22))); rrect(c, -400, -380, 800, 760, 50); c.fill()
    c.set_source_rgb(*((.99, .97, .93) if kind == "flour" else (.93, .80, .56))); rrect(c, -370, -350, 740, 700, 34); c.fill(); c.restore()
    pr = ease((t - .25) / (T - .7)); tip = glyph(c, ch, 540, 770, 520, pr, False, (.60, .56, .50) if kind == "flour" else (.64, .46, .26), 54)
    if tip: finger(c, tip[0] + 12, tip[1] + 12, -.95, .9)
    elif t > .1: finger(c, 380, 760, -.95, .9)

def sc_casi(c, t, T):
    bg(c, "FFD84D", "FFB938"); paper(c, 330, 720, 440, 700, -.05, pop(t)); paper(c, 760, 720, 440, 700, .05, pop(t, .15))
    glyph(c, "S", 330, 730, 400, 1., True, CORAL, 40); glyph(c, "S", 760, 730, 400, ease((t - .4) / .6), False, GREEN, 40)
    c.save(); c.set_source_rgb(*INK); c.set_line_width(22); c.set_line_cap(cairo.LINE_CAP_ROUND); q = ease((t - .2) / .5)
    c.move_to(330, 220); c.curve_to(450, 80, 640, 80, 760 * q + 330 * (1 - q), 220 - 0 * q); c.stroke(); c.restore()
    txt(c, "casi…", 540, 1130, 150, F3(INK), F_ANTON, pop(t, .5), -.04)

def sc_flip2(c, t, T):
    bg(c, "FFE18A", "FFC857"); paper(c, 540, 720, 780, 840, 0., pop(t)); f = ease((t - .3) / .5); sx = abs(math.cos(f * PI))
    glyph(c, "S", 540, 740, 560, 1., f < .5, mix(CORAL, GREEN, f), 52, sx); sparkles(c, 540, 740, t - .8, 7, 380)
    if t > .85: txt(c, "¡así!", 540, 1130, 170, F3(GREEN), F_ANTON, pop(t, .85), .04)

def sc_hoy(c, t, T):
    bg(c, "FFB86B", "FF7EB6"); paper(c, 300, 740, 440, 700, -.05, pop(t)); paper(c, 780, 740, 440, 700, .05, pop(t, .12))
    glyph(c, "S", 300, 750, 400, 1., True, CORAL, 40); f = ease((t - .5) / .5); glyph(c, "S", 780, 750, 400, 1., False, GREEN, 40, 1)
    txt(c, "HOY", 300, 360, 100, (255, 255, 255), F_ANTON, pop(t, .1), -.05, 1, 6, (110, 30, 70)); txt(c, "MAÑANA", 780, 360, 100, (255, 255, 255), F_ANTON, pop(t, .25), .05, 1, 6, (110, 30, 70))
    sparkles(c, 780, 740, t - .7, 6, 300)

def sc_cuaderno(c, t, T):
    bg(c, "1B1F3B", "3A2A55", False); z = 1 + .06 * t / T; c.save(); c.translate(540, 700); c.scale(z, z); c.translate(-540, -700)
    paper(c, 540, 700, 800, 900, .02, 1.)
    rows = [("S", True), ("b", False), ("d", True), ("3", True)]
    cols = [CORAL, BLUE, TEAL, ORG]
    k = 0
    for i, ch in enumerate(("b", "d", "3", "S", "z", "2")):
        gx = 330 + (i % 3) * 210; gy = 520 + (i // 3) * 300; ph = ease((t - i * .18) / .5)
        glyph(c, ch, gx, gy, 170, ph, i % 2 == 0, cols[i % 4], 18)
    c.restore()
    c.save(); g = cairo.RadialGradient(540, 960, 400, 540, 960, 1300); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, .55); c.set_source(g); c.paint(); c.restore()

def sc_preg(c, t, T):
    bg(c, "FF7EB6", "FF4D8D"); p = pop(t)
    for i, (ch, x, y, rot, col) in enumerate((("b", 250, 460, -.2, INK), ("d", 830, 520, .25, INK), ("S", 330, 960, .2, INK), ("3", 790, 980, -.25, INK), ("z", 540, 330, .1, INK), ("2", 170, 760, .3, INK), ("5", 900, 760, -.3, INK))):
        q = pop(t, .05 * i); c.save(); c.translate(x, y + math.sin(t * 3 + i) * 14); c.rotate(rot); glyph(c, ch, 0, 0, 220 * q, 1., i % 2 == 0, (1, 1, 1), 26); c.restore()
    txt(c, "?", 540, 700, 640, F3(YEL), F_ANTON, p * (1 + .05 * math.sin(t * 7)), math.sin(t * 5) * .06, 1, 18, (110, 20, 60))

def sc_coment(c, t, T):
    bg(c, "1B1F3B", "262B55"); txt(c, "Comentarios", 400, 270, 70, (255, 255, 255), F_ANTON)
    items = [("b", BLUE), ("S", CORAL), ("d", TEAL), ("3", ORG), ("z", PURP)]
    for i, (ch, col) in enumerate(items):
        d = .15 + i * .38; q = pop(t, d)
        if q <= 0: continue
        y = 410 + i * 170; c.save(); c.translate(0, (1 - min(1, q)) * 60); c.set_source_rgba(1, 1, 1, min(1, q))
        c.set_source_rgb(*col); c.arc(150, y, 48, 0, 2 * PI); c.fill(); c.set_source_rgb(*WHITE); c.arc(150, y - 12, 15, 0, 2 * PI); c.fill(); c.arc(150, y + 36, 28, PI, 2 * PI); c.fill()
        c.set_source_rgb(1, 1, 1); rrect(c, 230, y - 62, 600, 124, 40); c.fill(); c.set_source_rgba(.72, .74, .84, 1); rrect(c, 262, y - 46, 150, 16, 8); c.fill()
        glyph(c, ch, 330, y + 14, 58, 1., i % 2 == 0, INK, 9)
        for k in range(3): pass
        c.restore()

# ------------------------------------------------------------------ guion de planos
SPEC = {
 "N1_gancho": [(sc_hook_a, 1.0), (sc_hook_b, 1.0)],
 "N2_prisa": [(sc_s_paper, 1.0), (sc_clock, 1.0), (sc_erase_half, 1.0)],
 "N3_normal": [(sc_check, 1.0), (sc_check_paper, 1.0)],
 "N4_cerebro": [(sc_age, .8), (sc_brain, 1.1), (sc_lr, 1.1)],
 "N5_gemelas": [(functools.partial(sc_bd, phase=0), 1.0), (functools.partial(sc_bd, phase=1), 1.1), (functools.partial(sc_bd, phase=2), .9)],
 "N6_numeros": [(functools.partial(sc_flip, ch="3"), 1.0), (functools.partial(sc_flip, ch="2", c1="2EC4B6", c2="1C9C90"), 1.0), (functools.partial(sc_flip, ch="5", c1="FF7EB6", c2="FF4D8D"), 1.0), (functools.partial(sc_flip, ch="z", c1="4D7CFF", c2="2F56D9"), 1.0)],
 "N7_error": [(sc_erase_big, 1.1), (sc_x, .9), (sc_bubble, 1.0)],
 "N8_harina": [(functools.partial(sc_tray, ch="S", kind="flour"), 1.0), (functools.partial(sc_tray, ch="b", kind="flour"), 1.0), (functools.partial(sc_tray, ch="d", kind="sand"), 1.0)],
 "N9_casi": [(sc_casi, 1.0), (sc_flip2, 1.0)],
 "N10_manana": [(sc_hoy, 1.0)],
 "N11_cuaderno": [(sc_cuaderno, 1.0)],
 "N12_pregunta": [(sc_preg, 1.0)],
 "N13_comenta": [(sc_coment, 1.0)],
}
SHOTS = []
_ids = [l[0] for l in LINEAS]
for i, lid in enumerate(_ids):
    a = 0. if i == 0 else ST[lid]; b = TOTAL if i == len(_ids) - 1 else ST[_ids[i + 1]]
    sp = SPEC[lid]; tot = sum(w for _, w in sp); x = a
    for fn, w in sp:
        y = x + (b - a) * w / tot; SHOTS.append((x, y, fn, lid)); x = y
SHOTS[-1] = (SHOTS[-1][0], TOTAL + 1, SHOTS[-1][2], SHOTS[-1][3])

# ------------------------------------------------------------------ subtítulos
def _words(cap):
    out = []
    for j, part in enumerate(cap.split("*")):
        for w in part.split(): out.append((w, j % 2 == 1))
    return out
_OFFS = {}
def _load_offs():
    p = os.path.join(VOZ, "offsets.json")
    if os.path.exists(p): _OFFS.update(json.load(open(p)))
_load_offs()
@functools.lru_cache(maxsize=None)
def cap_info(lid):
    cap = [l for l in LINEAS if l[0] == lid][0][3]; ws = _words(cap); n = len(ws)
    jp = os.path.join(VOZ, lid + ".json"); off = _OFFS.get(lid, {}).get("off", 0.); d = EN[lid] - ST[lid]
    try: js = json.load(open(jp, encoding="utf-8")); starts = [max(0., w["inicio"] - off) for w in js]
    except Exception: starts = []
    if starts and len(starts) != n: starts = [starts[min(len(starts) - 1, int(i * len(starts) / n))] for i in range(n)]
    if not starts: starts = [d * i / n for i in range(n)]
    pages, cur = [], []
    for i, (w, e) in enumerate(ws):
        if cur and (len(cur) >= 4 or sum(len(x[1]) for x in cur) + len(w) > 19): pages.append(cur); cur = []
        cur.append((i, w, e))
    if cur: pages.append(cur)
    return ws, starts, pages
@functools.lru_cache(maxsize=None)
def cap_layer(lid, pg, act):
    ws, starts, pages = cap_info(lid); words = pages[pg]; f = font(F_ANTON, 92); d = ImageDraw.Draw(Image.new("RGBA", (4, 4))); sp = d.textlength(" ", font=f) + 6
    wd = [d.textlength(w.upper(), font=f) for _, w, _ in words]; rows, cur, cw = [], [], 0
    for k, x in enumerate(wd):
        if cur and cw + x + sp > 1000: rows.append(cur); cur, cw = [], 0
        cur.append(k); cw += x + sp
    rows.append(cur); RH = 132; im = Image.new("RGBA", (1040, RH * len(rows) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for r, ks in enumerate(rows):
        tw = sum(wd[k] for k in ks) + sp * (len(ks) - 1); x = (1040 - tw) / 2; yy = 20 + r * RH + RH / 2
        for k in ks:
            gi, w, e = words[k]; col = (255, 216, 77) if e else (255, 255, 255)
            if gi == act: d.rounded_rectangle((x - 16, yy - 62, x + wd[k] + 16, yy + 62), 26, fill=(255, 90, 95)); col = (255, 255, 255)
            d.text((x, yy), w.upper(), font=f, fill=col, anchor="lm", stroke_width=9 if gi != act else 0, stroke_fill=(27, 31, 59)); x += wd[k] + sp
    return _to_surface(im)
def draw_caption(c, tt):
    for lid in _ids:
        if ST[lid] - .05 <= tt <= EN[lid] + .12:
            ws, starts, pages = cap_info(lid); tl = tt - ST[lid]; act = max([i for i, s in enumerate(starts) if s <= tl + .04] or [0])
            pg = [k for k, p in enumerate(pages) if any(i == act for i, _, _ in p)][0]; s, _a, w, h = cap_layer(lid, pg, act)
            q = back((tl - starts[pages[pg][0][0]] + .05) / .18, 1.4) if pg >= 0 else 1
            c.save(); c.translate(540, 1372); c.scale(.92 + .08 * min(1, q), .92 + .08 * min(1, q)); c.set_source_surface(s, -w / 2, -h / 2); c.paint(); c.restore(); return

def frame(tt):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    for a, b, fn, lid in SHOTS:
        if a <= tt < b: fn(c, tt - a, b - a); break
    draw_caption(c, tt); return surf

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "info"
    if cmd == "info":
        print("TOTAL", TOTAL, "shots", len(SHOTS))
        for a, b, fn, lid in SHOTS: print(f"{a:6.2f}-{b:6.2f} {lid:13s} {getattr(fn, '__name__', getattr(getattr(fn, 'func', None), '__name__', '?'))}")
    elif cmd == "still":
        for t in sys.argv[2:]: frame(float(t)).write_to_png(os.path.join(TMP, f"still_{float(t):06.2f}.png"))
    elif cmd == "render":
        P, N = int(sys.argv[2]), int(sys.argv[3]); nf = int(round(TOTAL * FPS)); a, b = nf * P // N, nf * (P + 1) // N
        out = os.path.join(TMP, f"part{P}.mp4")
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-g", "30", out], stdin=subprocess.PIPE)
        for i in range(a, b): ff.stdin.write(frame(i / FPS).get_data())
        ff.stdin.close(); ff.wait(); print("part", P, "ok", b - a)
