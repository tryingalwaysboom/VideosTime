"""«La palabra que no cabía» (@escribirconpinti). Cairo, diseño cálido de tarjetas. Comandos: info | still t... | render P N"""
import os, sys, json, math, subprocess, functools
import numpy as np, cairocffi as cairo
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
_argv = sys.argv; sys.argv = [sys.argv[0]]
from art import font, F_ANTON, F_AND, F_BAL
sys.argv = _argv
from guion_dn21 import LINEAS
W, H, FPS = 1080, 1920, 30
VOZ = os.path.join(HERE, "voz_dn21"); TMP = os.path.join(HERE, "tmp_dn21"); os.makedirs(TMP, exist_ok=True)
PI = math.pi

def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
INK, CORAL, GREEN, YEL, BLUE, TEAL, PURP, ORG, PINK, CREAM, NAVY, WHITE = [rgb(x) for x in
    ("2B2D52", "E8604C", "2FA36B", "F2A93B", "4D7CFF", "1F8A8A", "7A3E65", "F28C4B", "F58FA3", "FFF4E6", "2B2D52", "FFFFFF")]

# ------------------------------------------------------------------ tiempos
def dur(lid):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(VOZ, lid + ".wav")], capture_output=True, text=True).stdout.strip())
ST, EN = {}, {}; _t = 0.12
for lid, *_ in LINEAS:
    try: d = dur(lid)
    except Exception: d = 4.0
    ST[lid] = _t; EN[lid] = _t + d; _t = EN[lid] + {"N1_gancho": .45, "N5_palabras": .3, "N10_cupo": .3, "N13_manda": .4}.get(lid, .32)
TOTAL = int(math.ceil(_t + .7))
if not 62 <= TOTAL <= 68: print("AVISO duración", TOTAL, file=sys.stderr)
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
            g.set_source_rgba(1, 1, 1, .13)
            for xx in range(-60, W + 60, 120): g.rectangle(xx, 0, 60, H); g.fill()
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
 "A": [(.08, 1.0), (.5, .0), (.92, 1.0), (.80, .70), (.20, .70)],
 "B": [(.16, 1.0), (.16, .0), (.62, .0), (.82, .22), (.62, .48), (.16, .50), (.68, .52), (.88, .76), (.66, 1.0), (.16, 1.0)],
 "U": [(.14, .0), (.14, .70), (.30, .94), (.50, 1.0), (.70, .94), (.86, .70), (.86, .0)],
 "E": [(.86, .0), (.16, .0), (.16, .50), (.72, .50), (.16, .50), (.16, 1.0), (.86, 1.0)],
 "L": [(.16, .0), (.16, 1.0), (.86, 1.0)],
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
def _lin(pts, n=8):
    out = []
    for a, b in zip(pts, pts[1:]):
        for k in range(n): out.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
    out.append(pts[-1]); return out
if True:
    _GP = {}
    for k, v in GLY.items():
        pl = _lin(v) if k in "AEL" else _cr(v) if k != "z" else [v[0]] + [(v[0][0] + (v[1][0] - v[0][0]) * i / 8, v[0][1] + (v[1][1] - v[0][1]) * i / 8) for i in range(1, 9)] + [(v[1][0] + (v[2][0] - v[1][0]) * i / 10, v[1][1] + (v[2][1] - v[1][1]) * i / 10) for i in range(1, 11)] + [(v[2][0] + (v[3][0] - v[2][0]) * i / 8, v[2][1] + (v[3][1] - v[2][1]) * i / 8) for i in range(1, 9)]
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

# ------------------------------------------------------------------ objetos nuevos
def heart(c, x, y, s, col=CORAL, a=1., rot=0.):
    s = max(.001, s); c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); c.set_source_rgba(*col, a)
    c.move_to(0, 32); c.curve_to(-62, -6, -48, -58, 0, -28); c.curve_to(48, -58, 62, -6, 0, 32); c.fill(); c.restore()
def hearts_up(c, t, cx, cy, n=7, col=CORAL, spread=300, d=0.):
    for i in range(n):
        ph = (t - d - i * .17) % 1.6
        if t - d - i * .17 < 0: continue
        x = cx + math.sin(i * 2.1) * spread; y = cy - ph * 340; a = max(0, 1 - ph / 1.6); heart(c, x, y, .35 + .15 * (i % 3), col, a)
def card(c, cx, cy, w, h, rot=0., sc=1., border=CORAL):
    c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(sc, sc); shadow_rect(c, -w / 2, -h / 2, w, h, 30)
    c.set_source_rgb(*CREAM); rrect(c, -w / 2, -h / 2, w, h, 30); c.fill()
    c.set_source_rgb(*border); c.set_line_width(10); c.set_dash([26, 18]); rrect(c, -w / 2 + 22, -h / 2 + 22, w - 44, h - 44, 18); c.stroke(); c.set_dash([])
    heart(c, -w / 2 + 70, -h / 2 + 62, .45, CORAL); c.restore()
WORD = "ABUELA"; LCOL = [CORAL, TEAL, YEL, PURP, CORAL, TEAL]
BIG = [(230, 170), (390, 170), (550, 170), (710, 170)]; SMALL = [(850, 80), (922, 66)]
def letters(c, t, t0=.3, n=4, step=.5, y=770, dx=0, big=BIG, small=SMALL, pr=None, rot=0.):
    for i in range(n):
        x, sz = (big + small)[i]; ph = ease((t - t0 - i * step) / step) if pr is None else pr
        if ph > 0: glyph(c, WORD[i], x + dx, y, sz, ph, False, LCOL[i], sz * .12)
def sc_card_write(c, t, T):
    bg(c, "FFE3CC", "FFC7A6"); p = pop(t); card(c, 540, 770, 780, 520, -.03, p); c.save(); c.translate(540, 770); c.rotate(-.03); c.translate(-540, -770); letters(c, t, .4, 4, .5, 770); c.restore()
    if t > 2.3: pencil(c, 800, 1130, 2.4, .8, "tip")
def sc_card_squish(c, t, T):
    bg(c, "FFE3CC", "FFC7A6"); card(c, 540, 770, 780, 520, -.03, 1.); c.save(); c.translate(540, 770); c.rotate(-.03); c.translate(-540, -770)
    letters(c, 9, 0, 4, .5, 770, pr=1.); letters2 = [(850, 80), (922, 66)]
    for k in range(2):
        ph = ease((t - .15 - k * .35) / .35)
        if ph > 0: glyph(c, WORD[4 + k], letters2[k][0], 790, letters2[k][1], ph, False, LCOL[4 + k], letters2[k][1] * .13)
    c.restore()
    if t > 1.0:
        q = ease((t - 1.0) / .4); c.save(); c.set_source_rgb(*CORAL); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(886, 790, 120 + math.sin(t * 9) * 4, -PI / 2, -PI / 2 + 2 * PI * q); c.stroke(); c.restore()
    if t > 1.5: txt(c, "?", 560, 330, 260, F3(CORAL), F_ANTON, back((t - 1.5) / .3), -.15)
def sc_big_letters(c, t, T):
    bg(c, "FFF1B8", "FFD97A"); card(c, 540, 760, 860, 860, .02, pop(t))
    for i, (ch, x, y) in enumerate((("A", 340, 560), ("B", 740, 560), ("U", 340, 960), ("E", 740, 960))):
        ph = ease((t - .3 - i * .3) / .35); glyph(c, ch, x, y, 340, ph, False, LCOL[i], 42)
def sc_edge(c, t, T):
    bg(c, "CDEEDF", "9FDCC4"); c.save(); c.translate(300, 0)
    q = ease(t / 1.2); card(c, 300, 760, 780, 520, 0, 1.)
    glyph(c, "E", 170, 770, 340, 1., False, YEL, 40)
    for k, (x, sz) in enumerate(((330, 170), (460, 110))):
        s2 = lerp(170, sz, q); glyph(c, WORD[4 + k], x, 790, s2, 1., False, LCOL[4 + k], s2 * .13)
    c.restore()
    c.save(); c.set_source_rgb(*CORAL); c.set_line_width(12); c.set_dash([30, 22]); c.move_to(820, 340); c.line_to(820, 1180); c.stroke(); c.restore()
    badge(c, 820, 270, 260, 90, CORAL, pop(t, .5), 0, 30); txt(c, "BORDE", 820, 270, 64, (255, 255, 255), F_ANTON, pop(t, .5))
def pen(c, x, y, ang, s=1., col=CORAL):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s); c.set_source_rgba(0, 0, 0, .12); rrect(c, 8, 14, 440, 66, 20); c.fill()
    c.set_source_rgb(*col); rrect(c, 0, 0, 380, 66, 20); c.fill(); c.set_source_rgb(.85, .85, .9); c.move_to(380, 0); c.line_to(450, 33); c.line_to(380, 66); c.close_path(); c.fill()
    c.set_source_rgb(*col); c.move_to(430, 24); c.line_to(450, 33); c.line_to(430, 42); c.close_path(); c.fill(); c.restore()
def sc_redpen(c, t, T, msg="¿qué mal…?"):
    bg(c, "FFC7D1", "FFA3B5"); card(c, 540, 820, 780, 520, .04, 1.); c.save(); c.translate(540, 820); c.rotate(.04); c.translate(-540, -820)
    letters(c, 9, 0, 4, .5, 820, pr=1.); c.restore()
    q = ease((t - .3) / .6); c.save(); c.set_source_rgb(*CORAL); c.set_line_width(26); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(330, 640); c.line_to(330 + 420 * min(1, q * 2), 640 + 360 * min(1, q * 2)); c.stroke()
    if q > .5: c.move_to(750, 640); c.line_to(750 - 420 * (q - .5) * 2, 640 + 360 * (q - .5) * 2); c.stroke()
    c.restore(); pen(c, 700 - 360 * q + math.sin(t * 20) * 8, 520 + 360 * q, 2.4, .8)
    badge(c, 540, 330, 760, 170, (1, 1, 1), pop(t, .1), -.02, 60); txt(c, msg, 540, 330, 100, F3(INK), F_ANTON, pop(t, .1), -.02)
def sc_heart_bubble(c, t, T):
    bg(c, "FFC7D1", "FF9BB0"); p = pop(t); c.save(); c.translate(540, 700); c.scale(p, p); c.set_source_rgb(1, 1, 1); rrect(c, -340, -230, 680, 400, 90); c.fill()
    c.move_to(-100, 170); c.line_to(-180, 300); c.line_to(40, 170); c.close_path(); c.fill(); c.restore()
    k = .8 + 2.6 * ease((t - .4) / 1.6); heart(c, 540, 690, k * p, CORAL)
    hearts_up(c, t - .8, 540, 900, 6, CORAL, 360)
def sc_heart_card(c, t, T):
    bg(c, "FF9BB0", "F5758F"); pl = 1 + .05 * math.sin(t * 7); heart(c, 540, 700, 5.2 * pl * pop(t), (1, .78, .84), .55)
    card(c, 540, 760, 640, 440, -.03, pop(t, .1)); c.save(); c.translate(540, 760); c.rotate(-.03); c.translate(-540, -760)
    letters(c, 9, 0, 4, .5, 760, big=[(300, 110), (408, 110), (516, 110), (624, 110)], small=[(730, 58), (795, 48)], pr=1.); c.restore(); hearts_up(c, t, 540, 1000, 8, WHITE, 380)
def sc_dots(c, t, T):
    bg(c, "2B2D52", "3E3F74"); p = pop(t); c.save(); c.translate(540, 700); c.scale(p, p); c.set_source_rgb(1, 1, 1); rrect(c, -380, -220, 760, 400, 90); c.fill()
    c.move_to(-120, 180); c.line_to(-210, 320); c.line_to(20, 180); c.close_path(); c.fill(); c.set_source_rgb(*INK)
    for i in range(3): c.arc(-130 + i * 130, -20 - abs(math.sin(t * 4 - i * .6)) * 36, 38, 0, 2 * PI); c.fill()
    c.restore()
def sc_comma(c, t, T):
    bg(c, "FFF1B8", "FFD97A"); p = pop(t); txt(c, ",", 540, 640, 900, F3(INK), F_ANTON, p, 0)
    q = ease((t - .5) / .4); c.save(); c.set_source_rgb(*CORAL); c.set_line_width(18); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(540, 720, 300 + math.sin(t * 9) * 5, -PI / 2, -PI / 2 + 2 * PI * q); c.stroke(); c.restore()
    pen(c, 700 + math.sin(t * 14) * 14, 1010, 2.6, .8 * pop(t, .3))
def sc_ruler(c, t, T):
    bg(c, "CDEEDF", "9FDCC4"); x = lerp(-1000, 90, ease(t / .5)); c.save(); c.translate(x, 760); shadow_rect(c, 0, -80, 900, 160, 20)
    c.set_source_rgb(*YEL); rrect(c, 0, -80, 900, 160, 20); c.fill(); c.set_source_rgb(*INK); c.set_line_width(6)
    for i in range(0, 31): h_ = 70 if i % 5 == 0 else 38; c.move_to(30 + i * 28, -80); c.line_to(30 + i * 28, -80 + h_); c.stroke()
    c.restore(); card(c, 540, 420, 700, 260, -.02, pop(t, .2)); letters(c, 9, 0, 4, .5, 430, big=[(290, 100), (398, 100), (506, 100), (614, 100)], small=[(715, 58), (785, 48)], pr=1.); txt(c, "?", 540, 1140, 360, F3(CORAL), F_ANTON, pop(t, .7) * (1 + .05 * math.sin(t * 7)), math.sin(t * 5) * .08)
def sc_bulb(c, t, T):
    bg(c, "2B2D52", "3E3F74"); p = pop(t); cy = 700
    for i in range(10):
        a = i * PI / 5 + t * .5; c.save(); c.set_source_rgba(*YEL, .55 * p); c.set_line_width(18); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(540 + math.cos(a) * 330, cy + math.sin(a) * 330); c.line_to(540 + math.cos(a) * 420, cy + math.sin(a) * 420); c.stroke(); c.restore()
    g = cairo.RadialGradient(540, cy, 40, 540, cy, 300); g.add_color_stop_rgba(0, *YEL, .9); g.add_color_stop_rgba(1, *YEL, 0); c.set_source(g); c.paint()
    c.save(); c.translate(540, cy); c.scale(p, p); c.set_source_rgb(1, .93, .55); c.arc(0, 0, 200, 0, 2 * PI); c.fill(); c.set_source_rgb(.8, .8, .85); rrect(c, -90, 170, 180, 60, 18); c.fill(); rrect(c, -70, 235, 140, 44, 16); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(-50, 80); c.curve_to(-50, 0, 50, 0, 50, 80); c.stroke(); c.restore()
def sc_sprout(c, t, T):
    bg(c, "DDF2DA", "B5E0B2"); gr = ease(t / 1.4)
    c.save(); c.translate(540, 1000); c.set_source_rgb(.82, .45, .32); c.move_to(-170, 0); c.line_to(170, 0); c.line_to(130, 200); c.line_to(-130, 200); c.close_path(); c.fill(); c.set_source_rgb(.36, .24, .2); c.rectangle(-170, -10, 340, 36); c.fill()
    c.set_source_rgb(*GREEN); c.set_line_width(26); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(0, -10); c.curve_to(10, -150 * gr, -10, -300 * gr, 0, -420 * gr); c.stroke()
    for sgn, hh in ((-1, 160), (1, 280)):
        k = max(.001, ease((gr - .35) / .5)); c.save(); c.translate(0, -hh * gr); c.scale(sgn * k, k); c.set_source_rgb(*GREEN); c.move_to(0, 0); c.curve_to(120, -90, 220, -30, 230, 20); c.curve_to(130, 60, 40, 40, 0, 0); c.fill(); c.restore()
    heart(c, 0, -440 * gr - 30, 1.1 * ease((gr - .8) / .2), CORAL); c.restore()
def sc_card_q(c, t, T):
    bg(c, "FFF1B8", "FFD97A"); card(c, 540, 770, 780, 520, .02, 1.); c.save(); c.translate(540, 770); c.rotate(.02); c.translate(-540, -770); letters(c, 9, 0, 4, .5, 770, pr=ease(t / .4)); c.restore()
    for i in range(2): txt(c, "?", 850 + i * 62, 790 + math.sin(t * 8 + i) * 12, 110, F3(CORAL), F_ANTON, pop(t, .5 + i * .2), .1 * (i - .5))
    txt(c, "¿cuántas faltan?", 540, 1130, 100, F3(INK), F_ANTON, pop(t, .9), -.03)
def sc_count(c, t, T):
    bg(c, "FFE3CC", "FFC7A6"); badge(c, 330, 640, 400, 460, TEAL, pop(t), -.04, 50); txt(c, "6", 330, 590, 340, (255, 255, 255), F_ANTON, pop(t), -.04); txt(c, "letras", 330, 790, 100, (255, 255, 255), F_AND, pop(t), -.04)
    badge(c, 780, 640, 400, 460, CORAL, pop(t, .35), .04, 50); txt(c, "4", 780, 590, 340, (255, 255, 255), F_ANTON, pop(t, .35), .04); txt(c, "sitios", 780, 790, 100, (255, 255, 255), F_AND, pop(t, .35), .04)
    q = pop(t, .8); c.save(); c.translate(555, 1010); c.scale(q, q); c.set_source_rgb(*INK); c.set_line_width(36); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(-110, -36); c.line_to(110, -36); c.stroke(); c.move_to(-110, 36); c.line_to(110, 36); c.stroke(); c.move_to(-50, 110); c.line_to(50, -110); c.stroke(); c.restore()
def slots(c, t, upto=6, nums=False, letters_=False, dash_p=None):
    for i in range(6):
        x = 240 + i * 120; ph = ease((t - .15 - i * .22) / .22) if dash_p is None else dash_p
        c.save(); c.set_source_rgb(*INK); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(x - 42, 930); c.line_to(x - 42 + 84 * ph, 930); c.stroke(); c.restore()
        if nums and ph > .9:
            q = pop(t, .15 + i * .3 + .1); txt(c, str(i + 1), x, 810, 110, F3(CORAL), F_ANTON, q)
def sc_dashes(c, t, T):
    bg(c, "CDEEDF", "9FDCC4"); card(c, 540, 770, 780, 520, 0, pop(t)); slots(c, t); q = min(5, int(max(0, (t - .15) / .22)))
    pencil(c, 240 + q * 120 + 60, 900, 2.3, .8, "tip")
def sc_dash_nums(c, t, T):
    bg(c, "CDEEDF", "9FDCC4"); card(c, 540, 770, 780, 520, 0, 1.); slots(c, 9, nums=False, dash_p=1.)
    for i in range(6):
        q = pop(t, .1 + i * .28)
        if q > .01: txt(c, str(i + 1), 240 + i * 120, 790, 130, F3(CORAL if i % 2 == 0 else TEAL), F_ANTON, q)
def sc_cupo(c, t, T, phase=0):
    bg(c, "D9F5DF", "A8E5B8"); card(c, 540, 770, 780, 520, 0, 1.); slots(c, 9, dash_p=1.)
    for i in range(6):
        ph = ease((t - .1 - i * .22) / .3) if phase == 0 else 1.; x = 240 + i * 120
        if ph > 0: glyph(c, WORD[i], x, 840, 130, ph, False, LCOL[i], 15)
    if phase == 1:
        badge(c, 540, 1130, 520, 150, GREEN, pop(t, .15)); txt(c, "SÍ CUPO", 540, 1130, 100, (255, 255, 255), F_ANTON, pop(t, .15)); check(c, 800, 380, 90 * pop(t, .1), ease((t - .15) / .35), GREEN, 34); sparkles(c, 540, 770, t - .2, 7, 380)
def grandma(c, x, y, s=1., smile=1., t=0.):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(.92, .92, .96); c.arc(0, -190, 120, 0, 2 * PI); c.fill(); c.arc(0, -300, 60, 0, 2 * PI); c.fill()
    c.set_source_rgb(*CORAL); rrect(c, -150, 40, 300, 260, 110); c.fill()
    c.set_source_rgb(1, .83, .69); c.arc(0, -120, 135, 0, 2 * PI); c.fill()
    c.set_source_rgb(.92, .92, .96); c.arc(0, -210, 138, PI, 2 * PI); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(10)
    for dx in (-52, 52): c.arc(dx, -128, 34, 0, 2 * PI); c.stroke()
    c.move_to(-18, -128); c.line_to(18, -128); c.stroke()
    for dx in (-52, 52): c.arc(dx, -128, 8, 0, 2 * PI); c.fill()
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(0, -70, 42 * smile, .25, PI - .25); c.stroke()
    c.set_source_rgba(1, .45, .5, .45)
    for dx in (-92, 92): c.arc(dx, -78, 22, 0, 2 * PI); c.fill()
    c.restore()
def sc_gma_no(c, t, T):
    bg(c, "FFC7D1", "FFA3B5"); grandma(c, 540, 790, 1.5, 1., t); q = ease((t - .4) / .8); sh = math.sin(t * 16) * 14 * (1 if .3 < t < 1.3 else 0)
    c.save(); c.translate(820 + q * 260 + sh, 1030 - q * 40); c.rotate(.2 + q * .5); rrect(c, -140, -95, 280, 190, 20); c.set_source_rgb(*CREAM); c.fill(); heart(c, -90, -45, .35, CORAL); c.restore()
    txt(c, "no", 300, 400, 150, F3(CORAL), F_ANTON, pop(t, .35), -.1)
def sc_gma_hug(c, t, T):
    bg(c, "FFE3CC", "FFC7A6"); grandma(c, 540, 790, 1.5); c.save(); c.translate(540, 1010); c.rotate(-.04); card(c, 0, 0, 340, 230, 0, pop(t, .1)); c.restore()
    glyph(c, "E", 440, 1020, 60, 1., False, YEL, 8); glyph(c, "L", 520, 1030, 40, 1., False, TEAL, 6); glyph(c, "A", 590, 1030, 34, 1., False, CORAL, 5); hearts_up(c, t, 540, 600, 7, CORAL, 360)
def sc_gma_say(c, t, T):
    bg(c, "3A2D55", "5A3C6E"); grandma(c, 400, 880, 1.25); p = pop(t, .2); c.save(); c.translate(760, 520); c.scale(p, p); c.set_source_rgb(1, 1, 1); rrect(c, -230, -150, 460, 300, 70); c.fill()
    c.move_to(-120, 140); c.line_to(-210, 250); c.line_to(-30, 140); c.close_path(); c.fill(); c.restore(); heart(c, 760, 515, 1.5 * p * (1 + .05 * math.sin(t * 8)), CORAL)
def sc_frame(c, t, T):
    bg(c, "C79A6B", "A97B4F", False); g = cairo.RadialGradient(540, 700, 60, 540, 700, 760); g.add_color_stop_rgba(0, 1, .93, .6, .7); g.add_color_stop_rgba(1, 1, .93, .6, 0); c.set_source(g); c.paint()
    p = pop(t); c.save(); c.translate(540, 760); c.scale(p, p); c.rotate(-.02); shadow_rect(c, -400, -300, 800, 600, 24); c.set_source_rgb(.9, .7, .25); rrect(c, -400, -300, 800, 600, 24); c.fill()
    c.set_source_rgb(*CREAM); rrect(c, -350, -250, 700, 500, 12); c.fill(); c.restore()
    c.save(); c.translate(540, 760); c.rotate(-.02)
    for i, (x, sz) in enumerate(((-260, 130), (-120, 130), (20, 130), (160, 130), (255, 56), (300, 44))): glyph(c, WORD[i], x, 770 - 760 + 10, sz, 1., False, LCOL[i], sz * .12)
    c.restore(); hearts_up(c, t, 540, 1050, 6, (1, .8, .85), 380)
def sc_save(c, t, T):
    bg(c, "FFE3CC", "FFC7A6"); p = pop(t); c.save(); c.translate(540, 680); c.scale(p, p); c.rotate(-.06); shadow_rect(c, -170, -260, 340, 520, 40)
    c.set_source_rgb(*CORAL); c.move_to(-170, -260); c.line_to(170, -260); c.line_to(170, 260); c.line_to(0, 140); c.line_to(-170, 260); c.close_path(); c.fill(); c.restore()
    heart(c, 540, 600, 1.6 * pop(t, .3), (1, 1, 1)); txt(c, "GUÁRDALO", 540, 1100, 140, F3(INK), F_ANTON, pop(t, .4), .03)
def mom(c, x, y, s=1., col=TEAL):
    c.save(); c.translate(x, y); c.scale(s, s); c.set_source_rgb(*col); rrect(c, -120, 20, 240, 220, 90); c.fill()
    c.set_source_rgb(.38, .24, .17); c.arc(0, -90, 118, 0, 2 * PI); c.fill(); c.set_source_rgb(1, .83, .69); c.arc(0, -70, 100, 0, 2 * PI); c.fill()
    c.set_source_rgb(.38, .24, .17); c.arc(0, -100, 104, PI * 1.02, PI * 1.98); c.fill(); c.set_source_rgb(*INK)
    for dx in (-36, 36): c.arc(dx, -70, 8, 0, 2 * PI); c.fill()
    c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(0, -40, 30, .3, PI - .3); c.stroke(); c.restore()
def sc_share(c, t, T):
    bg(c, "D9F5DF", "A8E5B8"); mom(c, 220, 800, 1.0, TEAL); mom(c, 860, 800, 1.0, CORAL); q = ease((t - .3) / 1.2)
    x = lerp(300, 780, q); y = 560 - math.sin(q * PI) * 300; heart(c, x, y, 1.1 + .3 * math.sin(q * PI), CORAL)
    if q >= 1: sparkles(c, 860, 700, t - 1.5, 6, 160)
def sc_plane(c, t, T):
    bg(c, "CFE6FF", "9BC7F5"); q = ease(t / (T - .1)); x = lerp(120, 940, q); y = 900 - math.sin(q * PI) * 420 - q * 150
    for i in range(7):
        qq = q - i * .06
        if qq > 0: heart(c, lerp(120, 940, qq), 900 - math.sin(qq * PI) * 420 - qq * 150 + 40, .35, CORAL, max(0, 1 - i * .14))
    c.save(); c.translate(x, y); c.rotate(-.5 + q * .9); c.scale(2.8, 2.8); c.set_source_rgb(1, 1, 1); c.move_to(-60, 20); c.line_to(80, 0); c.line_to(-60, -40); c.line_to(-30, 0); c.close_path(); c.fill()
    c.set_source_rgb(.8, .86, .95); c.move_to(-30, 0); c.line_to(80, 0); c.line_to(-40, 28); c.close_path(); c.fill(); c.restore()
WORDS = ["gato", "sol", "casa", "luna", "papá", "pelota"]
def sc_words(c, t, T, big=False):
    bg(c, "FFF1B8", "FFD97A")
    for i, wd in enumerate(WORDS):
        col = (CORAL, TEAL, PURP, ORG, GREEN, BLUE)[i]; x = 300 + (i % 2) * 480; y = 400 + (i // 2) * 230; q = pop(t, .12 + i * .2)
        if q < .01: continue
        c.save(); c.translate(x, y + math.sin(t * 3 + i) * 8); c.rotate((-.07, .06)[i % 2]); c.scale(q, q); shadow_rect(c, -210, -80, 420, 160, 36); c.set_source_rgb(1, 1, 1); rrect(c, -210, -80, 420, 160, 36); c.fill(); c.restore()
        txt(c, wd, x, y + math.sin(t * 3 + i) * 8, 100, F3(col), F_AND, q, (-.07, .06)[i % 2])
    if big:
        for k in range(3):
            c.save(); c.set_source_rgba(*CORAL, 1 - k * .3); c.set_line_width(22); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
            yy = 1160 + k * 36 + math.sin(t * 6 - k) * 8; c.move_to(490, yy); c.line_to(540, yy + 36); c.line_to(590, yy); c.stroke(); c.restore()
        badge(c, 540, 1060, 720, 130, CORAL, pop(t, .2), 0, 50); txt(c, "TU RESPUESTA", 540, 1060, 90, (255, 255, 255), F_ANTON, pop(t, .2))

# ------------------------------------------------------------------ guion de planos
SPEC = {
 "N1_gancho": [(sc_card_write, 1.1), (sc_card_squish, 1.0)],
 "N2_enormes": [(sc_big_letters, 1.0), (sc_edge, 1.0)],
 "N3_mal": [(sc_card_squish, .8), (sc_redpen, 1.2)],
 "N4_cabia": [(sc_heart_bubble, 1.0), (sc_heart_card, 1.0)],
 "N5_palabras": [(sc_dots, 1.0)],
 "N6_comas": [(sc_comma, 1.2), (functools.partial(sc_redpen, msg="ni una coma"), .8)],
 "N7_medir": [(sc_ruler, 1.0), (sc_bulb, .9), (sc_sprout, 1.0)],
 "N8_faltan": [(sc_card_q, 1.0), (sc_count, 1.0)],
 "N9_rayas": [(sc_dashes, 1.0), (sc_dash_nums, 1.0)],
 "N10_cupo": [(functools.partial(sc_cupo, phase=0), 1.2), (functools.partial(sc_cupo, phase=1), .8)],
 "N11_primera": [(sc_gma_no, 1.0), (sc_gma_hug, 1.0)],
 "N12_casi": [(sc_gma_say, 1.0), (sc_frame, 1.0)],
 "N13_manda": [(sc_save, .9), (sc_share, 1.1), (sc_plane, 1.0)],
 "N14_pregunta": [(functools.partial(sc_words, big=False), 1.0), (functools.partial(sc_words, big=True), 1.6)],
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
            gi, w, e = words[k]; col = (242, 169, 59) if e else (255, 255, 255)
            if gi == act: d.rounded_rectangle((x - 16, yy - 62, x + wd[k] + 16, yy + 62), 26, fill=(31, 138, 138)); col = (255, 255, 255)
            d.text((x, yy), w.upper(), font=f, fill=col, anchor="lm", stroke_width=9 if gi != act else 0, stroke_fill=(43, 45, 82)); x += wd[k] + sp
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
