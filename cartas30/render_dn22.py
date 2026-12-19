"""«El abuelo Ramón P1: La X del abuelo» (@escribirconpinti). Cairo, diseño cálido de tarjetas. Comandos: info | still t... | render P N"""
import os, sys, json, math, subprocess, functools
import numpy as np, cairocffi as cairo
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
_argv = sys.argv; sys.argv = [sys.argv[0]]
from art import font, F_ANTON, F_AND, F_BAL
sys.argv = _argv
from guion_dn22 import LINEAS
W, H, FPS = 1080, 1920, 30
VOZ = os.path.join(HERE, "voz_dn22"); TMP = os.path.join(HERE, "tmp_dn22"); os.makedirs(TMP, exist_ok=True)
PI = math.pi

def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
INK, CORAL, GREEN, YEL, BLUE, TEAL, PURP, ORG, PINK, CREAM, NAVY, WHITE = [rgb(x) for x in
    ("1F2A44", "D9573F", "5B8C3E", "F0B429", "3F7CAC", "2A7F8E", "8A4F3D", "E8833A", "F4A6A0", "FBF3E4", "1F2A44", "FFFFFF")]

# ------------------------------------------------------------------ tiempos
def dur(lid):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(VOZ, lid + ".wav")], capture_output=True, text=True).stdout.strip())
ST, EN = {}, {}; _t = 0.12
for lid, *_ in LINEAS:
    try: d = dur(lid)
    except Exception: d = 4.0
    ST[lid] = _t; EN[lid] = _t + d; _t = EN[lid] + {"N1_gancho": .4, "N14_cierre": .3}.get(lid, .3)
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
 "R": [(.16, 1.0), (.16, .0), (.62, .0), (.84, .22), (.62, .5), (.16, .5), (.45, .5), (.88, 1.0)],
 "M": [(.10, 1.0), (.10, .0), (.5, .62), (.90, .0), (.90, 1.0)],
 "N": [(.12, 1.0), (.12, .0), (.88, 1.0), (.88, .0)],
 "X": [(.12, .0), (.88, 1.0), (.5, .5), (.88, .0), (.12, 1.0)],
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
        pl = _lin(v) if k in "AELRMNX" else _cr(v) if k != "z" else [v[0]] + [(v[0][0] + (v[1][0] - v[0][0]) * i / 8, v[0][1] + (v[1][1] - v[0][1]) * i / 8) for i in range(1, 9)] + [(v[1][0] + (v[2][0] - v[1][0]) * i / 10, v[1][1] + (v[2][1] - v[1][1]) * i / 10) for i in range(1, 11)] + [(v[2][0] + (v[3][0] - v[2][0]) * i / 8, v[2][1] + (v[3][1] - v[2][1]) * i / 8) for i in range(1, 9)]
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

def pen(c, x, y, ang, s=1., col=CORAL):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s); c.set_source_rgba(0, 0, 0, .12); rrect(c, 8, 14, 440, 66, 20); c.fill()
    c.set_source_rgb(*col); rrect(c, 0, 0, 380, 66, 20); c.fill(); c.set_source_rgb(.85, .85, .9); c.move_to(380, 0); c.line_to(450, 33); c.line_to(380, 66); c.close_path(); c.fill()
    c.set_source_rgb(*col); c.move_to(430, 24); c.line_to(450, 33); c.line_to(430, 42); c.close_path(); c.fill(); c.restore()

def mom(c, x, y, s=1., col=TEAL):
    c.save(); c.translate(x, y); c.scale(s, s); c.set_source_rgb(*col); rrect(c, -120, 20, 240, 220, 90); c.fill()
    c.set_source_rgb(.38, .24, .17); c.arc(0, -90, 118, 0, 2 * PI); c.fill(); c.set_source_rgb(1, .83, .69); c.arc(0, -70, 100, 0, 2 * PI); c.fill()
    c.set_source_rgb(.38, .24, .17); c.arc(0, -100, 104, PI * 1.02, PI * 1.98); c.fill(); c.set_source_rgb(*INK)
    for dx in (-36, 36): c.arc(dx, -70, 8, 0, 2 * PI); c.fill()
    c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(0, -40, 30, .3, PI - .3); c.stroke(); c.restore()

def card(c, cx, cy, w, h, rot=0., sc=1., border=ORG):
    c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(sc, sc); shadow_rect(c, -w / 2, -h / 2, w, h, 26)
    c.set_source_rgb(*CREAM); rrect(c, -w / 2, -h / 2, w, h, 26); c.fill()
    c.set_source_rgb(*border); c.set_line_width(8); c.set_dash([24, 16]); rrect(c, -w / 2 + 20, -h / 2 + 20, w - 40, h - 40, 16); c.stroke(); c.set_dash([]); c.restore()
SKIN = (1., .82, .68)
def eyes(c, x, y, gap, r, look=0., wide=False, sad=False):
    for sg in (-1, 1):
        c.set_source_rgb(1, 1, 1); c.arc(x + sg * gap, y, r * (1.25 if wide else 1), 0, 2 * PI); c.fill()
        c.set_source_rgb(*INK); c.arc(x + sg * gap + look * r * .4, y + (r * .15 if sad else 0), r * .55, 0, 2 * PI); c.fill()
def grandpa(c, x, y, s=1., mood="smile", t=0.):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*GREEN); rrect(c, -170, 60, 340, 300, 110); c.fill(); c.set_source_rgb(*CREAM); c.move_to(-50, 60); c.line_to(0, 150); c.line_to(50, 60); c.close_path(); c.fill()
    c.set_source_rgb(*SKIN); c.arc(0, -90, 135, 0, 2 * PI); c.fill(); c.arc(-132, -80, 26, 0, 2 * PI); c.fill(); c.arc(132, -80, 26, 0, 2 * PI); c.fill()
    c.set_source_rgb(.9, .9, .93); c.arc(-125, -60, 38, 0, 2 * PI); c.fill(); c.arc(125, -60, 38, 0, 2 * PI); c.fill()
    c.set_source_rgb(.16, .2, .3); c.save(); c.translate(0, -210); c.scale(1, .55); c.arc(0, 0, 150, PI, 2 * PI); c.fill(); c.restore(); c.arc(0, -258, 22, 0, 2 * PI); c.fill()
    eyes(c, 0, -105, 52, 17, 0., wide=(mood == "shock"), sad=(mood in ("sad", "mute")))
    c.set_source_rgb(*INK); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for sg in (-1, 1): c.arc(sg * 52, -105, 36, 0, 2 * PI); c.stroke()
    c.move_to(-16, -105); c.line_to(16, -105); c.stroke()
    br = -22 if mood in ("sad", "mute") else 0
    for sg in (-1, 1): c.move_to(sg * 30, -158 + br * sg * 0); c.line_to(sg * 78, -158 + (-br * .5 if sg < 0 else br * .5) * (1 if mood in ("sad", "mute") else 0))
    c.stroke()
    c.set_source_rgb(.88, .88, .92); c.move_to(-70, -50); c.curve_to(-40, -78, 40, -78, 70, -50); c.curve_to(40, -35, -40, -35, -70, -50); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(9)
    if mood == "smile": c.arc(0, -25, 30, .3, PI - .3); c.stroke()
    elif mood == "shh": c.move_to(-14, -22); c.line_to(14, -22); c.stroke()
    elif mood == "mute": c.arc(0, -8, 22, 0, 2 * PI); c.fill()
    else: c.arc(0, 5, 28, PI + .4, 2 * PI - .4); c.stroke()
    c.restore()
def boy(c, x, y, s=1., mood="smile", t=0.):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*YEL); rrect(c, -120, 60, 240, 250, 90); c.fill()
    c.set_source_rgb(*SKIN); c.arc(0, -70, 118, 0, 2 * PI); c.fill()
    c.set_source_rgb(.33, .2, .13); c.arc(0, -105, 120, PI * 1.03, PI * 1.97); c.fill(); c.arc(-40, -170, 40, 0, 2 * PI); c.fill(); c.arc(30, -176, 36, 0, 2 * PI); c.fill()
    eyes(c, 0, -70, 42, 19, 0., wide=(mood == "shock"), sad=(mood == "sad"))
    c.set_source_rgba(1, .45, .5, .45)
    for sg in (-1, 1): c.arc(sg * 78, -28, 18, 0, 2 * PI); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if mood == "smile": c.arc(0, -35, 24, .3, PI - .3); c.stroke()
    elif mood == "shock": c.arc(0, -22, 18, 0, 2 * PI); c.fill()
    elif mood == "ask": c.arc(0, -30, 14, 0, 2 * PI); c.stroke()
    else: c.move_to(-16, -20); c.line_to(16, -20); c.stroke()
    c.restore()
def teacher(c, x, y, s=1.):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*BLUE); rrect(c, -150, 60, 300, 300, 110); c.fill()
    c.set_source_rgb(*SKIN); c.arc(0, -90, 122, 0, 2 * PI); c.fill()
    c.set_source_rgb(.45, .25, .18); c.arc(0, -130, 124, PI * 1.02, PI * 1.98); c.fill(); c.arc(0, -250, 52, 0, 2 * PI); c.fill()
    eyes(c, 0, -90, 46, 16); c.set_source_rgb(*INK); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(0, -38, 24, .3, PI - .3); c.stroke(); c.restore()
def bubble(c, x, y, w, h, sc=1., tail=(-1, 1)):
    c.save(); c.translate(x, y); c.scale(sc, sc); shadow_rect(c, -w / 2, -h / 2, w, h, 70, 10); c.set_source_rgb(1, 1, 1); rrect(c, -w / 2, -h / 2, w, h, 70); c.fill()
    tx = tail[0] * w * .25; c.move_to(tx - 40, h / 2 - 4); c.line_to(tx + tail[0] * 60, h / 2 + 90); c.line_to(tx + 40, h / 2 - 4); c.close_path(); c.fill(); c.restore()
def form(c, cx, cy, t_x=1., sx=None):
    c.save(); c.translate(cx, cy); c.rotate(-.02); shadow_rect(c, -400, -540, 800, 1080, 22); c.set_source_rgb(1, 1, 1); rrect(c, -400, -540, 800, 1080, 22); c.fill()
    c.set_source_rgb(*INK); rrect(c, -400, -540, 800, 150, 22); c.fill(); c.set_source_rgb(.8, .82, .88)
    for i in range(6): c.rectangle(-330, -330 + i * 70, 660 if i % 3 else 520, 22); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(8); c.move_to(-300, 360); c.line_to(300, 360); c.stroke(); c.restore()
    txt(c, "AUTORIZACIÓN", cx, cy - 465, 74, (255, 255, 255), F_ANTON, 1., -.02)
def sc_bigx(c, t, T):
    bg(c, "CFE6FF", "9BC7F5"); form(c, 540, 760); q = ease((t - .2) / .5)
    glyph(c, "X", 540, 760 + 360 - 220, 440, q, False, INK, 52)
    if t > .8:
        k = ease((t - .8) / .4); c.save(); c.set_source_rgb(*CORAL); c.set_line_width(20); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(540, 900, 330 + math.sin(t * 8) * 5, -PI / 2, -PI / 2 + 2 * PI * k); c.stroke(); c.restore()
def sc_shock(c, t, T):
    bg(c, "FFE3CC", "FFC7A6"); boy(c, 540, 880, 2.3 * pop(t), "shock"); txt(c, "?!", 800, 360, 220, F3(CORAL), F_ANTON, pop(t, .35), .12)
    glyph(c, "X", 270, 470, 140, ease((t - .1) / .4), False, INK, 18)
def sc_school(c, t, T):
    bg(c, "CFE6FF", "A9D4F5"); c.set_source_rgb(.85, .5, .38); c.rectangle(120, 520, 840, 900); c.fill(); c.set_source_rgb(.65, .33, .25); c.move_to(80, 520); c.line_to(540, 330); c.line_to(1000, 520); c.close_path(); c.fill()
    c.set_source_rgb(.99, .85, .5)
    for xx in (230, 700): rrect(c, xx, 650, 150, 190, 14); c.fill()
    c.set_source_rgb(.2, .2, .3); rrect(c, 440, 900, 200, 520, 20); c.fill(); badge(c, 540, 600, 300, 100, INK, pop(t), 0, 28); txt(c, "COLE", 540, 600, 74, (255, 255, 255), F_ANTON, pop(t))
    sh = math.sin(t * 5) * 3; grandpa(c, 540, 1150 + sh, .85, "smile")
def sc_teacher(c, t, T):
    bg(c, "FFE3CC", "FFC7A6"); teacher(c, 380, 1000, 1.7 * pop(t)); c.save(); c.translate(790, 960); c.rotate(.1); c.scale(pop(t, .2), pop(t, .2)); c.set_source_rgb(1, 1, 1); rrect(c, -170, -230, 340, 460, 18); c.fill(); c.set_source_rgb(.8, .82, .88)
    for i in range(5): c.rectangle(-120, -160 + i * 50, 240, 14); c.fill()
    c.set_source_rgb(*CORAL); c.set_line_width(10); c.move_to(-130, 150); c.line_to(130, 150); c.stroke(); c.restore()
    bubble(c, 580, 330, 500, 170, pop(t, .4), (-1, 1)); txt(c, "¿firma?", 580, 330, 100, F3(INK), F_ANTON, pop(t, .4))
def sc_signx(c, t, T, hold=False):
    bg(c, "CFE6FF", "9BC7F5"); form(c, 540, 760); q = 0. if hold else ease(t / .9); glyph(c, "X", 540, 900, 440, q, False, INK, 52)
    pen(c, lerp(380, 700, q) + math.sin(t * 22) * 6, lerp(680, 1010, q) + (math.sin(t * 9) * 8 if hold else 0), .75, .85, INK)
def sc_pirate(c, t, T):
    bg(c, "FFE3CC", "FFC7A6"); grandpa(c, 540, 1000, 1.9 * pop(t), "smile")
    c.save(); c.translate(540, 1000); c.scale(1.9, 1.9); c.set_source_rgb(*INK); c.arc(-52, -105, 40, 0, 2 * PI); c.fill(); c.set_line_width(10); c.move_to(-120, -170); c.line_to(0, -120); c.line_to(120, -190); c.stroke(); c.restore()
    for i, (x, y) in enumerate(((220, 430), (860, 520), (800, 330))): txt(c, "JA", x, y + math.sin(t * 8 + i) * 12, 90, F3(YEL), F_ANTON, pop(t, .5 + i * .15), (-.2, .15, -.1)[i])
def sc_boyserious(c, t, T):
    bg(c, "DCE6EE", "B8C7D6"); boy(c, 540, 930, 2.3, "ask")
    for i, (x, y) in enumerate(((180, 330), (880, 400), (260, 1500), (840, 1450))): txt(c, "JA", x, y, 80, F3(mix((.7, .75, .8), (.9, .9, .95), .5)), F_ANTON, max(.001, .5 - t * .15), (-.2, .15, .1, -.15)[i], .5)
def sc_ask(c, t, T):
    bg(c, "FFF1B8", "FFD97A"); boy(c, 400, 1120, 1.6 * pop(t), "ask"); bubble(c, 600, 560, 760, 420, pop(t, .25), (-1, 1))
    c.save(); c.translate(600, 560); pencil(c, -60, 40, -.5, .62, "tip"); c.restore(); txt(c, "?", 770, 470, 250, F3(CORAL), F_ANTON, pop(t, .6), .1)
def sc_mudo(c, t, T):
    bg(c, "DCE6EE", "B8C7D6"); grandpa(c, 540, 960, 2.2, "mute")
    for i in range(3): c.set_source_rgba(*INK, .8); c.arc(380 + i * 160, 280 - abs(math.sin(t * 4 - i * .6)) * 30, 28, 0, 2 * PI); c.fill()
def sc_olvide(c, t, T):
    bg(c, "FFE3CC", "FFC7A6"); grandpa(c, 380, 1050, 1.5 * pop(t), "sad"); bubble(c, 650, 520, 600, 380, pop(t, .3), (-1, 1))
    c.save(); c.translate(650, 520); pencil(c, -60, 30, -.5, .55, "tip"); c.set_source_rgb(*CORAL); c.set_line_width(16); c.move_to(-130, -90); c.line_to(120, 110); c.stroke(); c.restore()
def sc_car(c, t, T):
    bg(c, "7FA8C9", "5C86A8", False); c.set_source_rgb(.62, .85, 1.); rrect(c, 90, 330, 900, 700, 80); c.fill(); sh = (t * 380) % 400
    c.set_source_rgb(.36, .6, .3)
    for k in range(-1, 4): xx = 1000 - ((sh + k * 400) % 1200) + 100; c.rectangle(xx, 520, 28, 330); c.fill(); c.arc(xx + 14, 520, 80, 0, 2 * PI); c.fill()
    c.set_source_rgb(.18, .24, .36); c.set_line_width(36); rrect(c, 90, 330, 900, 700, 80); c.stroke(); c.set_source_rgb(.14, .18, .28); c.rectangle(0, 1040, W, 880); c.fill()
    boy(c, 330, 1230, 1.0, "smile"); card(c, 760, 1190, 380, 240, .06, pop(t, .3), ORG)
    glyph(c, "R", 760, 1195, 140, ease((t - .6) / .5), False, INK, 18)
def notebook(c, cx, cy, w=800, h=1000):
    shadow_rect(c, cx - w / 2, cy - h / 2, w, h, 24); c.set_source_rgb(*CREAM); rrect(c, cx - w / 2, cy - h / 2, w, h, 24); c.fill(); c.set_source_rgb(.55, .72, .9); c.set_line_width(5)
    for i in range(1, 9): c.move_to(cx - w / 2 + 40, cy - h / 2 + i * 105); c.line_to(cx + w / 2 - 40, cy - h / 2 + i * 105); c.stroke()
    c.set_source_rgb(.9, .45, .45); c.move_to(cx - w / 2 + 130, cy - h / 2); c.line_to(cx - w / 2 + 130, cy + h / 2); c.stroke()
def sc_writeR(c, t, T):
    bg(c, "FFF1B8", "FFD97A"); notebook(c, 540, 860); q = ease((t - .2) / 1.4); glyph(c, "R", 540, 800, 420, q, False, CORAL, 46)
    pencil(c, lerp(430, 620, q) + 90, lerp(1040, 900, q) + 120, 2.3, .7, "tip")
    if q > .9: sparkles(c, 540, 800, t - 1.5, 6, 300)
def sc_Rdone(c, t, T):
    bg(c, "D9F5DF", "A8E5B8"); notebook(c, 540, 1000, 780, 900); glyph(c, "R", 540, 960, 420, 1., False, CORAL, 46); grandpa(c, 800, 420, .7 * pop(t), "smile"); hearts_up(c, t, 540, 700, 6, CORAL, 360)
def sc_window(c, t, T):
    bg(c, "5A3C6E", "3A2D55", False); c.set_source_rgb(.99, .72, .45); rrect(c, 520, 300, 420, 700, 20); c.fill(); c.set_source_rgb(.45, .3, .45); c.set_line_width(14); c.move_to(730, 300); c.line_to(730, 1000); c.move_to(520, 650); c.line_to(940, 650); c.stroke()
    grandpa(c, 330, 1000, 1.7, "sad"); k = (t * 280) % 520; c.set_source_rgba(.5, .8, 1, max(0, 1 - k / 520)); c.arc(262, 880 + k * .55, 15, 0, 2 * PI); c.fill()
def sc_shh(c, t, T):
    bg(c, "DCE6EE", "B8C7D6"); grandpa(c, 540, 960, 2.0, "shh"); c.save(); c.translate(540, 940); c.rotate(.03); c.set_source_rgb(*SKIN); rrect(c, -34, 90, 68, 260, 30); c.fill(); c.set_source_rgb(.88, .72, .58); c.set_line_width(5); c.stroke(); c.restore()
    badge(c, 800, 380, 330, 120, CORAL, pop(t, .3), .08, 40); txt(c, "SHHH", 800, 380, 84, (255, 255, 255), F_ANTON, pop(t, .3), .08)
def sc_boytell(c, t, T):
    bg(c, "FFE3CC", "FFC7A6"); boy(c, 540, 1050, 1.9, "ask"); bubble(c, 540, 460, 760, 340, pop(t, .2), (1, 1)); glyph(c, "X", 400, 470, 150, ease((t - .3) / .4), False, INK, 18); grandpa(c, 700, 480, .42 * pop(t, .5), "sad")
def sc_night(c, t, T):
    bg(c, "1F2A44", "34406A", False); c.set_source_rgb(1, .96, .75); c.arc(800, 360, 110, 0, 2 * PI); c.fill(); c.set_source_rgb(.12, .17, .28); c.arc(840, 335, 100, 0, 2 * PI); c.fill()
    for i in range(14): c.set_source_rgba(1, 1, 1, .4 + .4 * math.sin(t * 3 + i)); c.arc((i * 211) % 1000 + 40, (i * 137) % 600 + 80, 5, 0, 2 * PI); c.fill()
    mom(c, 380, 1150, 1.6, TEAL); bubble(c, 650, 620, 520, 340, pop(t, .3), (-1, 1)); grandpa(c, 650, 640, .5, "sad"); txt(c, "?", 860, 500, 180, F3(YEL), F_ANTON, pop(t, .6), .1)
def sc_choice(c, t, T, which=0):
    bg(c, "FFF1B8", "FFD97A")
    for k, (cy, col, lab) in enumerate(((520, TEAL, "SE LO CUENTO"), (1050, CORAL, "EN SECRETO"))):
        on = (which == k + 1); sc = (1.04 if on else .94) * pop(t, k * .15); badge(c, 540, cy, 880, 480, col if on or which == 0 else mix(col, (.8, .8, .8), .6), sc, (-.02, .02)[k], 60)
        txt(c, lab, 540, cy - 185, 84, (255, 255, 255), F_ANTON, sc, (-.02, .02)[k])
    grandpa(c, 380, 575, .5 * pop(t), "smile"); mom(c, 700, 600, .55 * pop(t), CREAM); heart(c, 540, 540, .8 * pop(t, .3), (1, 1, 1))
    boy(c, 360, 1120, .5 * pop(t, .15), "smile"); card(c, 730, 1090, 280, 190, .05, pop(t, .3), ORG); glyph(c, "R", 730, 1095, 110, ease((t - .6) / .5), False, INK, 14)

def sc_pickup(c, t, T):
    bg(c, "FFE3CC", "FFC7A6"); grandpa(c, 700, 1000, 1.5, "smile"); boy(c, 300, 1130, 1.3 * pop(t), "smile"); txt(c, "COLE", 540, 330, 150, F3(INK), F_ANTON, pop(t, .2), -.05)
def sc_worry(c, t, T):
    bg(c, "DCE6EE", "B8C7D6"); boy(c, 540, 960, 2.2, "ask"); c.set_source_rgba(*INK, .8)
    for i in range(3): c.arc(400 + i * 140, 300 - abs(math.sin(t * 4 - i * .6)) * 26, 24, 0, 2 * PI); c.fill()
def sc_tear(c, t, T):
    bg(c, "5A3C6E", "3A2D55", False); grandpa(c, 540, 1000, 2.5, "sad"); k = (t * 260) % 600; c.set_source_rgba(.5, .8, 1, max(0, 1 - k / 600)); c.arc(470, 800 + k * .5, 18, 0, 2 * PI); c.fill()
# ------------------------------------------------------------------ guion de planos
SPEC = {
 "N1_gancho": [(sc_bigx, 1.0), (sc_shock, 1.0)],
 "N2_cole": [(sc_school, 1.0), (sc_pickup, .8)],
 "M3_firma": [(sc_teacher, 1.0)],
 "N4_x": [(functools.partial(sc_signx, hold=True), .8), (sc_signx, 1.0)],
 "N5_pirata": [(sc_pirate, 1.1), (sc_boyserious, 1.0)],
 "T6_porque": [(sc_ask, 1.0)],
 "N7_mudo": [(sc_mudo, 1.0), (sc_worry, .9)],
 "R8_olvide": [(sc_olvide, 1.0)],
 "N9_coche": [(sc_car, 1.0)],
 "T10_erre": [(sc_writeR, 1.3), (sc_Rdone, .9)],
 "N11_ojos": [(sc_window, 1.0), (sc_tear, .9)],
 "R12_secreto": [(sc_shh, 1.0)],
 "N13_noche": [(sc_boytell, 1.0), (sc_night, 1.0)],
 "N14_cierre": [(functools.partial(sc_choice, which=0), .6), (functools.partial(sc_choice, which=1), 1.0), (functools.partial(sc_choice, which=2), 1.0)],
}
SHOTS = []
_ids = [l[0] for l in LINEAS]
for i, lid in enumerate(_ids):
    a = 0. if i == 0 else ST[lid]; b = TOTAL if i == len(_ids) - 1 else ST[_ids[i + 1]]
    sp = SPEC[lid]; tot = sum(w for _, w in sp); x = a
    for fn_, w in sp:
        y = x + (b - a) * w / tot; SHOTS.append((x, y, fn_, lid)); x = y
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
            gi, w, e = words[k]; col = (240, 180, 41) if e else (255, 255, 255)
            if gi == act: d.rounded_rectangle((x - 16, yy - 62, x + wd[k] + 16, yy + 62), 26, fill=(42, 127, 142)); col = (255, 255, 255)
            d.text((x, yy), w.upper(), font=f, fill=col, anchor="lm", stroke_width=9 if gi != act else 0, stroke_fill=(31, 42, 68)); x += wd[k] + sp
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
