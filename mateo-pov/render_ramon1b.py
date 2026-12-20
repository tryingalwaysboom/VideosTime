"""Parte 1 nueva «La palabra que tiraba» (abuelo Ramón). Uso: render_ramon1b.py still t.. | scenes [i..] | info"""
import os, sys, math, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_ramon1b"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_ramon1b")
sys.path.insert(0, HERE); sys.path.append(os.path.join(HERE, "..", "taller-pov"))
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import actores_r as A

R.LAY = os.path.join(HERE, "layers"); R.layer.cache_clear(); R.scaled.cache_clear()
TMP = os.path.join(HERE, "tmp_ramon1b"); os.makedirs(TMP, exist_ok=True)
W, H, FPS = R.W, R.H, R.FPS
put, bg, text, panel, stamp, etiqueta = R.put, R.bg, R.text, R.panel, R.stamp, R.etiqueta
ease, clamp, popscale, back, font = R.ease, R.clamp, R.popscale, R.back, R.font
F_ANTON, F_UI = R.F_ANTON, R.F_UI
YEL, WHITE, OL = R.YEL, R.WHITE, R.OL
ROSA = (255, 120, 150); VERDE = (70, 190, 110); AZ = (70, 130, 230); ROJO = (226, 72, 59)
NAVY = (44, 36, 78); PI_ = math.pi
F_ESC = os.path.join(HERE, "fonts", "Andika-Bold.ttf"); F_BAL = os.path.join(HERE, "fonts", "Baloo2-ExtraBold.ttf")
INK = (30, 50, 150)

R.GAP.update({"F02": .2, "F03": .25, "F04": .2, "F05": .2, "F06": .25, "F07": .25, "F08": .2, "F09": .3, "F10": .25, "F11": .3, "F08b": .2, "F08c": .25, "F10b": .3})
R.TL, R.TOTAL = R.timeline()
R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}
R.CH = R.chunks(); TL = R.TL
import math as _m
R.TOTAL = _m.ceil(R.TL["F11"][1] + .75); TOTAL = R.TOTAL      # segundos enteros
S, E, WT = R.S, R.E, R.WT
R.NOMBRE = {"T": "TU HIJO", "R": "ABUELO"}
R.HIDE_LAST_CAPTION = False

def talk(lid, T): return S(lid) <= T < E(lid)
def t_(l, w, n=1): return WT(l, w, n)

# ------------------------------------------------------------------ utilidades
def _lerp(a, b, u):
    if isinstance(a, tuple): return tuple(x + (y - x) * u for x, y in zip(a, b))
    return a + (b - a) * u
def kf(T, keys):
    if T <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if T < t1:
            u = clamp((T - t0) / max(1e-6, t1 - t0)); u = u * u * (3 - 2 * u)
            return _lerp(v0, v1, u)
    return keys[-1][1]
def blink(T, ph=0.0):
    u = (T + ph) % 3.3
    return math.sin(math.pi * u / .17) if u < .17 else 0.0
_WTS = {}
def wts(lid):
    if lid not in _WTS:
        cap = [x for x in R.LINEAS if x[0] == lid][0][3].split()
        _WTS[lid] = R.word_times(lid, cap)
    return _WTS[lid]
def abre(lid, T):
    if not (S(lid) <= T < E(lid)): return None
    for a, b in wts(lid):
        if a - .03 <= T < b: return .3 + .7 * abs(math.sin((T - a) * 15 + 1))
    return .05

MOODS = {
    "feliz": dict(boca="sonrisa", brow_l=(.3, .1), brow_r=(.3, .1)),
    "risa": dict(boca="sonrisa_abierta", ojos_felices=1, brow_l=(.5, .0), brow_r=(.5, .0)),
    "serio": dict(boca="flat", brow_l=(.1, -.35), brow_r=(.1, -.35)),
    "duda": dict(boca="flat", brow_l=(.5, .6), brow_r=(.5, .6)),
    "triste": dict(boca="triste", brow_l=(.4, .9), brow_r=(.4, .9), lloro=.3),
    "llora": dict(boca="llora", brow_l=(.5, 1.0), brow_r=(.5, 1.0), lagrimas=.8, lloro=1, abre=.3),
    "o": dict(boca="o", brow_l=(.7, .3), brow_r=(.7, .3)),
    "tiembla": dict(boca="tiembla", brow_l=(.5, .9), brow_r=(.5, .9), lloro=.6),
    "neutral": dict(boca="flat", brow_l=(.15, 0), brow_r=(.15, 0)),
}
def ch(c, quien, cx, cy, s, T, lid=None, mood="neutral", **kw):
    """Dibuja un personaje con su estado: si 'lid' es su línea, mueve la boca con la voz."""
    P = dict(resp=1, blink=blink(T, hash(quien) % 7 * .3), mejilla=.6)
    P.update(MOODS[mood])
    ab = abre(lid, T) if lid else None
    if ab is not None:
        P["boca"] = "habla"; P["abre"] = ab; P.pop("ojos_felices", None)
    P["head_rot"] = kw.pop("rot", 0) + 1.5 * math.sin(T * 1.3 + len(quien))
    P.update(kw)
    A.persona(c, quien, cx, cy, s, P, T=T)
    return P

def base(name, T, t0, z0=1.0, z1=1.08, fx=.5, fy=.5, dur=5):
    return bg(name, T, t0, z0, z1, dur, fx, fy)

def sombra(c, a=70, col=(30, 36, 100)): c.alpha_composite(Image.new("RGBA", (W, H), col + (a,)))

# ------------------------------------------------------------------ trazos (X, R) con progreso
def _largo(p): return sum(math.dist(p[i], p[i + 1]) for i in range(len(p) - 1))
def arco(cx, cy, rx, ry, a0, a1, n=16): return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def glifo(L, x, y, w, h, temblor=0, T=0):
    """Trazos de una letra dentro de la caja (x,y,w,h)."""
    if L == "X": st = [[(0, 0), (1, 1)], [(1, 0), (0, 1)]]
    elif L == "R": st = [[(0, 1), (0, 0)], [(0, 0)] + [(.55 * p[0] + 0, p[1] * .5) for p in arco(.0, .25, 1, 1, -90, 90)][1:] + [(0, .5)], [(.28, .5), (.85, 1)]]
    else: st = []
    out = []
    for s_ in st:
        out.append([(x + px * w + temblor * math.sin(T * 31 + i * 1.7), y + py * h + temblor * math.cos(T * 27 + i)) for i, (px, py) in enumerate(s_)])
    return out
def dibuja_trazos(c, trazos, u, col=INK, wd=16):
    tot = sum(_largo(p) for p in trazos) or 1; goal = u * tot; d = ImageDraw.Draw(c); last = None
    for p in trazos:
        L = _largo(p)
        if goal <= 0: break
        k = min(1, goal / L) if L else 1; goal -= L
        pts = [p[0]]; acc = 0; need = k * L
        for a, b in zip(p, p[1:]):
            seg = math.dist(a, b)
            if acc + seg >= need:
                r = (need - acc) / seg if seg else 0; pts.append((a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r)); break
            pts.append(b); acc += seg
        d.line(pts, fill=col, width=wd, joint="curve")
        for q in (pts[0], pts[-1]): d.ellipse((q[0] - wd / 2, q[1] - wd / 2, q[0] + wd / 2, q[1] + wd / 2), fill=col)
        last = pts[-1]
    return last

def papel(c, cx, cy, w, h, rot=0, lineas=True, titulo=None):
    im = Image.new("RGBA", (int(w) + 40, int(h) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((26, 30, w + 26, h + 30), 14, fill=(0, 0, 0, 70))
    d.rounded_rectangle((20, 20, w + 20, h + 20), 14, fill=(255, 252, 244), outline=OL, width=5)
    if titulo: d.text((w / 2 + 20, 70), titulo, font=font(F_BAL, 40), fill=NAVY, anchor="mm")
    if lineas:
        for k in range(5):
            yy = 120 + k * 54
            if yy < h - 20: d.line((50, yy, w - 10, yy), fill=(170, 190, 230), width=3)
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

# mano del abuelo con lápiz/bolígrafo (primer plano). (x,y) = muñeca en pantalla; devuelve la punta
def mano_escribe(c, x, y, S_, T, shake=0, quien="ramon", dx=0, dy=0, col=(40, 40, 160)):
    st = dict(A.ESTILOS[quien]); pen = A.Pen(-420, -330, 520, 900, S_)
    a = (330, 760); b = (0, 0)
    pen.tube(a, b, 132, st["ropa"])
    pen.poly([(b[0] - 70, b[1] + 70), (b[0] + 70, b[1] - 10), (b[0] + 90, b[1] + 40), (b[0] - 50, b[1] + 130)], st["cuello"], lw=6)
    A.mano(pen, (120, 160), (0, 0), st, .8, thumb=1, side=-1)
    pen.line([(-8, -12), (-190, -250)], OL, 26); pen.line([(-8, -12), (-190, -250)], col, 16)
    A._flush(c, pen, x + shake * math.sin(T * 33), y + shake * math.cos(T * 29))
    return (x - 190 * S_ + shake * math.sin(T * 33), y - 250 * S_ + shake * math.cos(T * 29))

def brazo_mama(c, x, y, S_, T, apret=0.0):
    A.brazo_mama(c, x, y, S_, apret, T)

def hojitas(c, T, t0, cx, cy, n=16, r=300):
    d = ImageDraw.Draw(c); rng = np.random.default_rng(3)
    for i in range(n):
        a = rng.random() * 2 * PI_; u = clamp((T - t0 - rng.random() * .3) / .9)
        if u <= 0 or u >= 1: continue
        rr = r * ease(u); x, y = cx + rr * math.cos(a), cy + rr * math.sin(a) * .8
        s = 16 * (1 - u) + 4
        d.polygon([(x, y - s), (x + s * .4, y), (x, y + s), (x - s * .4, y)], fill=(255, 226, 120) if i % 2 else (255, 255, 255))

# ------------------------------------------------------------------ extras
_glifo0 = glifo
def glifo(L, x, y, w, h, temblor=0, T=0):
    if L == "A":
        st = [[(0, 1), (.5, 0), (1, 1)], [(.22, .66), (.78, .66)]]
        return [[(x + px * w + temblor * math.sin(T * 31 + i * 1.7), y + py * h + temblor * math.cos(T * 27 + i)) for i, (px, py) in enumerate(p)] for p in st]
    if L != "C": return _glifo0(L, x, y, w, h, temblor, T)
    p = arco(.5, .5, .5, .5, -40, -320, 26)
    return [[(x + px * w + temblor * math.sin(T * 31 + i * 1.7), y + py * h + temblor * math.cos(T * 27 + i)) for i, (px, py) in enumerate(p)]]

def luna(c, cx, cy, r, u=1.0):
    if u <= 0: return
    r = r * ease(clamp(u)); im = Image.new("RGBA", (int(r * 3), int(r * 3)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); m = r * 1.5
    d.ellipse((m - r, m - r, m + r, m + r), fill=(255, 232, 140), outline=OL, width=5)
    mk = Image.new("L", im.size, 0); ImageDraw.Draw(mk).ellipse((m - r * .55, m - r * 1.05, m + r * 1.35, m + r * .95), fill=255)
    im.paste((0, 0, 0, 0), (0, 0), mk)
    c.alpha_composite(im, (int(cx - m), int(cy - m)))

def bola(c, cx, cy, r, rot=0, txt=True, seed=1):
    rng = np.random.default_rng(seed); n = 15
    pts = [(cx + r * (0.78 + .3 * rng.random()) * math.cos(2 * PI_ * i / n + rot), cy + r * (0.78 + .3 * rng.random()) * math.sin(2 * PI_ * i / n + rot)) for i in range(n)]
    d = ImageDraw.Draw(c); d.polygon([(x + 10, y + 14) for x, y in pts], fill=(0, 0, 0, 60))
    d.polygon(pts, fill=(250, 246, 234), outline=OL)
    d.line(pts + [pts[0]], fill=OL, width=5, joint="curve")
    for i in range(7):
        a = (cx + r * .7 * (rng.random() - .5) * 2, cy + r * .7 * (rng.random() - .5) * 2); b = (a[0] + r * .6 * (rng.random() - .5), a[1] + r * .6 * (rng.random() - .5))
        d.line((a, b), fill=(190, 184, 170), width=4)
    if txt:
        d.text((cx - r * .05, cy), "CARMN", font=font(F_ESC, int(r * .3)), fill=INK, anchor="mm")
        d.line((cx - r * .5, cy + r * .06, cx + r * .45, cy - r * .08), fill=ROJO, width=7)

def hoja_carmen(c, cx, cy, w, h):
    papel(c, cx, cy, w, h, 0, titulo=None)
    d = ImageDraw.Draw(c)
    for k, tx in enumerate(["CARMN", "CAMREN", "KARMEN", "CARMEM", "CARMEN"]):
        y = cy - h / 2 + 150 + k * 110; x = cx - w / 2 + 70 + (k % 2) * 20
        d.text((x, y), tx, font=font(F_ESC, 64), fill=INK, anchor="lm")
        d.line((x - 8, y + 6, x + 20 + len(tx) * 40, y - 12), fill=ROJO, width=7)

def estudio(T, t0, z0=1.0, z1=1.08, fx=.5, fy=.5, dur=5):
    return base("bg_estudio_ramon", T, t0, z0, z1, fx, fy, dur)

def corazon_(c, cx, cy, r):
    d = ImageDraw.Draw(c); r = max(r, 1)
    pts = [(cx + r * 16 * math.sin(t) ** 3 / 17 * 1.6, cy - r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17 * 1.6) for t in np.linspace(0, 2 * PI_, 40)]
    d.polygon(pts, fill=(235, 70, 110), outline=OL)

# ------------------------------------------------------------------ barra superior
CX0, CY0, CX1, CY1 = 40, 150, 1040, 322
def barra_base():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((CX0, CY0 + 8, CX1, CY1 + 10), 30, fill=(0, 0, 0, 110))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((CX0, CY0, CX1, CY1), 30, fill=(22, 32, 64, 240), outline=(96, 224, 190), width=4)
    d.line((CX0 + 24, CY0 + 76, CX1 - 24, CY0 + 76), fill=(96, 224, 190, 110), width=2)
    d.text((CX0 + 428, CY0 + 110), "ÁNIMO", font=font(F_BAL, 18), fill=(150, 170, 210), anchor="rm")
    d.text((CX0 + 778, CY0 + 110), "SECRETO", font=font(F_BAL, 18), fill=(150, 170, 210), anchor="rm")
    return im
_BB = barra_base()
def interp(T, keys):
    v = keys[0][1]
    for t, nv in keys[1:]:
        if T >= t: v = v + (nv - v) * ease((T - t) / .6)
    return v
LETRA_OK = {"C": None, "A": None}
def draw_hud(c, T):
    if T >= S("F11") - .3: return
    if T < .3:
        k = ease(T / .3); c.alpha_composite(_BB.crop((0, 0, W, 360)), (0, int(-360 * (1 - k)))); return
    c.alpha_composite(_BB); d = ImageDraw.Draw(c)
    MINT = (96, 224, 190)
    y1 = CY0 + 40
    d.rounded_rectangle((CX0 + 20, y1 - 24, CX0 + 160, y1 + 24), 12, fill=MINT)
    d.text((CX0 + 90, y1 + 2), "PARTE 1", font=font(F_BAL, 28), fill=(22, 32, 64), anchor="mm")
    d.text((CX0 + 182, y1 + 4), "LA PALABRA QUE TIRABA", font=font(F_BAL, 36), fill=WHITE, anchor="lm")
    y2 = CY0 + 112; tC = LETRA_OK["C"]
    for i, L_ in enumerate("CARMEN"):
        x = CX0 + 40 + i * 56
        tq = tC if i == 0 else (LETRA_OK["A"] if i == 1 else None)
        ok = tq is not None and T >= tq
        k = popscale(T, tq, .4) if ok and T - tq < .5 else 1; r_ = 23 * k
        d.ellipse((x - r_, y2 - r_, x + r_, y2 + r_), fill=MINT if ok else (40, 54, 96), outline=MINT if ok else (86, 104, 150), width=3)
        d.text((x, y2 + 2), L_, font=font(F_ESC, int(28 * k)), fill=(22, 32, 64) if ok else (120, 138, 184), anchor="mm")
    an = interp(T, [(0, .55), (S("F03"), .45), (S("F05"), .35), (S("F07"), .55), (S("F08"), .9), (S("F10"), .6)])
    se = interp(T, [(0, 0), (S("F04"), .25), (S("F10"), .8)])
    bx0, bw = CX0 + 442, 250
    d.rounded_rectangle((bx0, y2 - 11, bx0 + bw, y2 + 11), 11, fill=(40, 54, 96))
    n = int(bw * an)
    if n > 8:
        g = Image.new("RGBA", (n, 22), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        for xx in range(n):
            u = xx / bw; gd.line((xx, 0, xx, 22), fill=(int(240 - 150 * u), int(90 + 130 * u), int(110 + 40 * u), 255))
        m = Image.new("L", (n, 22), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, n - 1, 21), 11, fill=255)
        c.paste(g, (bx0, y2 - 11), m)
    d = ImageDraw.Draw(c); d.ellipse((bx0 + n - 10, y2 - 14, bx0 + n + 10, y2 + 14), fill=WHITE, outline=(22, 32, 64), width=3)
    sx0, sw = CX0 + 792, 190
    d.rounded_rectangle((sx0, y2 - 11, sx0 + sw, y2 + 11), 11, fill=(40, 54, 96))
    if se > .03: d.rounded_rectangle((sx0, y2 - 11, sx0 + max(22, sw * se), y2 + 11), 11, fill=(170, 120, 255))

# ------------------------------------------------------------------ escenas
LETRA_OK["C"] = t_("F08", "salido") + .2; LETRA_OK["A"] = t_("F08c", "Amor") + .1
def mesa_bg(T):
    c = Image.new("RGBA", (W, H), (96, 62, 44, 255)); d = ImageDraw.Draw(c)
    for k in range(0, H, 140): d.line((0, k, W, k + 30), fill=(84, 54, 38), width=4)
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((60, 380, 1020, 1560), fill=(255, 214, 140, 120))
    c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(120))); return c

def papelera(c, cx, cy, s=1.0, n=14):
    d = ImageDraw.Draw(c)
    d.polygon([(cx - 190 * s, cy - 30 * s), (cx + 190 * s, cy - 30 * s), (cx + 150 * s, cy + 300 * s), (cx - 150 * s, cy + 300 * s)], fill=(88, 98, 120), outline=OL)
    for k in range(-2, 3): d.line((cx + k * 55 * s, cy - 20 * s, cx + k * 44 * s, cy + 290 * s), fill=(66, 74, 96), width=5)
    for i in range(n):
        a = i * 2.4; bola(c, cx + s * (140 * math.cos(a) * (0.35 + .65 * (i % 4) / 3)), cy - s * (30 + 22 * (i % 6)) + s * 8 * math.sin(a), s * (52 + 6 * (i % 3)), a, txt=False, seed=i + 3)
    d.line((cx - 190 * s, cy - 30 * s, cx + 190 * s, cy - 30 * s), fill=OL, width=8)

def sc_hook(T):
    z = 1 + .35 * clamp(T / 1.4)
    c = estudio(T, 0, 1.12, 1.0, .4, .5, 2); sombra(c, 150, (10, 12, 30))
    bola(c, 540 + 8 * math.sin(T * 40), 1000 + 6 * math.cos(T * 33), 330 * z, T * .05, True, 5)
    return c

def sc_papelera(T):
    t0 = t_("F01", "cien") - .1
    c = estudio(T, t0, 1.0, 1.1, .8, .55, 3)
    papelera(c, 540, 1160, 1.55, 18)
    etiqueta(c, T, t0 + .9, "100 PAPELES ARRUGADOS", 540, 560, YEL, OL, 44)
    brazo_mama(c, 880, 1700, .6, T, 0)
    sombra(c, 30, (20, 22, 60)); return c

def sc_desdoblar(T):
    t0 = t_("F01", "Y") - .1; u = ease(clamp((T - t0) / .5))
    c = mesa_bg(T)
    if u < 1: bola(c, 540, 1000, 330 * (1 - u) + 40, 0, False, 5)
    hoja_carmen(c, 540, 1010, 800 * min(1, u + .2), 920 * min(1, u + .2))
    brazo_mama(c, 880, 1760, .55, T, .4)
    etiqueta(c, T, t0 + .9, "SIEMPRE LA MISMA PALABRA", 540, 480, ROJO, WHITE, 40)
    return c

def sc_tomas_papel(T):
    c = estudio(T, S("F02"), 1.0, 1.1, .5, .5, 3)
    ch(c, "tomas", 540, 1000, .95, T, "F02", "duda", mano_d=(150, 560), grip_d=.6)
    bola(c, 760, 1270, 90, .4, True, 9)
    sombra(c, 30, (20, 22, 60)); return c

def sc_tira(T):
    t0 = t_("F02", "tira") - .15; u = clamp((T - t0) / .5)
    c = estudio(T, t0, 1.0, 1.08, .8, .5, 3)
    ch(c, "ramon", 330, 980, .85, T, None, "serio", rot=-3, mano_d=(60 + 260 * u, 560 - 160 * math.sin(math.pi * u)), look=(.7, .6))
    papelera(c, 800, 1260, 1.0, 10)
    if u < 1: bola(c, 400 + 400 * u, 1100 - 330 * math.sin(math.pi * u) + 120 * u * u, 62, u * 8, False, 11)
    sombra(c, 30, (20, 22, 60)); return c

def sc_tomas5(T):
    c = estudio(T, S("F03"), 1.0, 1.1, .5, .5, 3)
    ch(c, "tomas", 540, 1030, .98, T, None, "feliz", mano_d=(150, 560), grip_d=.4)
    etiqueta(c, T, S("F03") + .4, "TU HIJO · 5 AÑOS", 540, 600, AZ, WHITE, 46)
    sombra(c, 30, (20, 22, 60)); return c

def sc_ramon68(T):
    t0 = t_("F03", "padre") - .1
    c = estudio(T, t0, 1.0, 1.1, .5, .5, 4)
    ch(c, "ramon", 540, 1000, .98, T, None, "triste", look=(.0, .6), mano_d=(120, 560), grip_d=.4)
    etiqueta(c, T, t0 + .3, "TU PADRE · 68 AÑOS", 540, 600, VERDE, WHITE, 46)
    tn = t_("F03", "nunca")
    if T > tn - .1: etiqueta(c, T, tn, "NUNCA APRENDIÓ A ESCRIBIR BIEN", 540, 1500, ROJO, WHITE, 34)
    sombra(c, 40, (30, 30, 80)); return c

def sc_oculta(T):
    c = estudio(T, S("F04"), 1.0, 1.1, .5, .5, 3)
    ch(c, "ramon", 540, 980, .98, T, "F04", "tiembla" if not talk("F04", T) else "feliz", mano_d=(-240, 700), mano_i=(240, 700), look=(.5, .1))
    etiqueta(c, T, S("F04") + .5, "ESCONDE LOS PAPELES", 540, 560, YEL, OL, 42)
    sombra(c, 30, (20, 22, 60)); return c

def sc_vete(T):
    t0 = t_("F04", "Anda") - .1
    c = estudio(T, t0, 1.12, 1.0, .3, .5, 3)
    ch(c, "ramon", 400, 1000, .9, T, "F04", "serio", look=(.9, .1), mano_d=(300, 380), rot=4)
    ch(c, "tomas", 830, 1200, .62, T, None, "duda", look=(-.6, -.1))
    etiqueta(c, T, t0 + .3, "¿QUÉ ESCONDE?", 540, 560, YEL, OL, 46)
    sombra(c, 30, (20, 22, 60)); return c

def sc_pregunta(T):
    c = estudio(T, S("F05"), 1.0, 1.1, .5, .5, 3)
    ch(c, "tomas", 540, 1000, 1.15, T, "F05", "duda", look=(.0, -.1))
    sombra(c, 30, (20, 22, 60)); return c

def sc_nombre(T):
    c = estudio(T, S("F06"), 1.25, 1.35, .62, .35, 4)
    ch(c, "ramon", 330, 1230, .8, T, "F06", "triste", look=(.8, -.2), mano_d=(120, 560), grip_d=.4)
    sombra(c, 50, (40, 30, 80)); return c

def sc_lapiz_dado(T):
    c = estudio(T, S("F07"), 1.0, 1.1, .5, .5, 3)
    ch(c, "ramon", 300, 1040, .85, T, None, "feliz", look=(.8, .3))
    ch(c, "tomas", 790, 1090, .85, T, None, "feliz", look=(-.8, .2), mano_i=(-240, 560), grip_i=.9)
    put(c, "lapiz", 540, 1430, .6, rot=-18)
    sombra(c, 30, (20, 22, 60)); return c

def sc_C_demo(T):
    tc = t_("F07", "Una"); tl = t_("F07", "luna")
    c = mesa_bg(T); papel(c, 540, 1000, 800, 760, 0)
    u = clamp((T - tc) / .9); tr = glifo("C", 330, 760, 260, 300)
    tip = dibuja_trazos(c, tr, u, (200, 50, 70), 22) if u > 0 else None
    luna(c, 750, 820, 110, clamp((T - tl) / .5))
    tp = tip or (500, 760)
    put(c, "lapiz", tp[0] + 70, tp[1] - 60, .5, rot=-35)
    etiqueta(c, T, tc + .2, "UNA C", 540, 560, YEL, OL, 56)
    return c

def sc_C_abuelo(T):
    tw = t_("F08", "Así") + .15
    c = mesa_bg(T); papel(c, 540, 1000, 820, 800, -2)
    d = ImageDraw.Draw(c)
    d.text((190, 520), "Así, abuelo:", font=font(F_BAL, 34), fill=(170, 60, 80), anchor="lm")
    dibuja_trazos(c, glifo("C", 190, 560, 70, 80), 1, (200, 50, 70), 9)
    tr = glifo("C", 330, 700, 360, 400, temblor=3, T=T)
    u = clamp((T - tw) / 1.5)
    last = (dibuja_trazos(c, tr, u, INK, 28) if u > 0 else None) or tr[0][0]
    mano_escribe(c, last[0] + 200, last[1] + 270, 1.0, T, shake=3 if u < 1 else 1)
    tf = t_("F08", "salido")
    if T >= tf - .2: hojitas(c, T, tf - .2, 540, 900, 24, 430); stamp(c, T, tf - .2, "¡SU C!", 780, 600, VERDE, -6, 90)
    return c

def sc_puerta(T):
    c = estudio(T, S("F09"), 1.0, 1.08, .5, .5, 4)
    ch(c, "ramon", 400, 1040, .9, T, None, "llora", look=(.3, .6), mano_d=(120, 520), grip_d=.7, lagrimas=.9)
    ch(c, "tomas", 830, 1190, .6, T, None, "feliz", look=(-.5, .0))
    d = ImageDraw.Draw(c); d.rectangle((0, 0, 70, H), fill=(104, 70, 48)); d.line((70, 0, 70, H), fill=OL, width=6)
    brazo_mama(c, 70, 1500, .6, T, .5)
    sombra(c, 40, (30, 30, 70)); return c

def sc_shh(T):
    c = estudio(T, S("F10"), 1.0, 1.1, .5, .5, 3)
    ch(c, "ramon", 540, 1000, 1.05, T, "F10", "serio", look=(.0, .0), mano_d=(150, 300), grip_d=.3)
    etiqueta(c, T, S("F10") + .15, "SHHH", 540, 560, (40, 30, 90), WHITE, 60)
    sombra(c, 40, (30, 30, 80)); return c

def sc_carta(T):
    t0 = t_("F10", "carta") - .1
    c = mesa_bg(T); papel(c, 540, 1000, 800, 840, 2)
    d = ImageDraw.Draw(c)
    d.text((170, 560), "Querida", font=font(F_ESC, 44), fill=(120, 130, 170), anchor="lm")
    d.text((170, 660), "C", font=font(F_ESC, 80), fill=INK, anchor="lm")
    d.text((236, 660), "ARMEN", font=font(F_ESC, 80), fill=(190, 196, 220), anchor="lm")
    tm = t_("F10", "mía")
    if T > tm - .2: corazon_(c, 540, 1050, 90 * ease(clamp((T - tm + .2) / .5)))
    etiqueta(c, T, t0 + .3, "UNA CARTA SOLO SUYA", 540, 440, YEL, OL, 40)
    return c

def sc_A_tomas(T):
    ta = t_("F08b", "tejadito")
    c = mesa_bg(T); papel(c, 540, 1000, 820, 800, 2)
    d = ImageDraw.Draw(c)
    d.text((190, 520), "C", font=font(F_BAL, 60), fill=INK, anchor="lm")
    tr = glifo("A", 300, 680, 380, 380, temblor=2, T=T)
    u = clamp((T - ta + .3) / 1.6)
    last = (dibuja_trazos(c, tr, u, (200, 50, 70), 24) if u > 0 else None) or tr[0][0]
    put(c, "lapiz", last[0] + 70, last[1] - 60, .5, rot=-35)
    etiqueta(c, T, S("F08b") + .2, "LA A: UN TEJADITO", 540, 440, YEL, OL, 46)
    return c

def sc_amor(T):
    c = estudio(T, S("F08c"), 1.1, 1.22, .5, .45, 4)
    ch(c, "ramon", 540, 1020, 1.1, T, "F08c", "triste", look=(.0, .5), mano_d=(120, 520), grip_d=.4)
    t0 = t_("F08c", "Cuarenta")
    if T > t0 - .1: etiqueta(c, T, t0, "40 AÑOS CASADOS · 0 CARTAS", 540, 620, ROJO, WHITE, 40)
    sombra(c, 50, (40, 30, 80)); return c

def sc_aniv(T):
    t0 = S("F10b")
    c = estudio(T, t0, 1.5, 1.9, .85, .22, 3)
    brazo_mama(c, 880, 1760, .55, T, .3)
    etiqueta(c, T, t0 + .3, "MAÑANA · SU ANIVERSARIO", 540, 1300, ROJO, WHITE, 44)
    sombra(c, 40, (20, 22, 60)); return c

RAYO = [(600, 0), (560, 520), (612, 560), (522, 1100), (578, 1132), (480, H)]
_FC = {}
def _lado(name):
    if name in _FC: return _FC[name]
    if name == "A":
        Aim = base("bg_salon_ramon", 0, 0, 1.15, 1.15, .35, .6, 1)
        ch(Aim, "abuela", 330, 1010, .9, 0, None, "feliz", mano_d=(120, 640), grip_d=.4)
        brazo_mama(Aim, 560, 1400, .6, 0, .6); Aim.alpha_composite(Image.new("RGBA", (W, H), (30, 40, 110, 70)))
    else:
        Aim = base("bg_estudio_ramon", 0, 0, 1.1, 1.1, .5, .6, 1)
        ch(Aim, "ramon", 800, 1030, .9, 0, None, "serio", look=(-.5, .2), mano_d=(150, 300), grip_d=.3)
        Aim.alpha_composite(Image.new("RGBA", (W, H), (20, 90, 50, 70)))
    _FC[name] = Aim; return Aim

def _opcion2(d, cx, cy, t1, t2, t3, col, k, big=1.0):
    d.rounded_rectangle((cx - 210 * k, cy - 160 * k, cx + 210 * k, cy + 210 * k * big), 40, fill=col + (235,), outline=WHITE, width=7)
    if k > .5:
        for i, l in enumerate(t1.split("\n")): text(d, (cx, cy - 70 + i * 64), l, 54 * big, WHITE, stroke=7)
        off = 64 * (len(t1.split("\n")) - 1)
        text(d, (cx, cy + 50 + off), t2, 34, (230, 255, 200), "mm", F_UI, stroke=6)
        text(d, (cx, cy + 100 + off), t3, 32, (255, 214, 190), "mm", F_UI, stroke=6)

def sc_final(T):
    s0 = S("F11"); ta, tb = t_("F11", "cuentas"), t_("F11", "secreto")
    hiA = ta - .6 <= T < tb - .6; hiB = T >= tb - .6
    A_, B_ = _lado("A"), _lado("B"); u = ease((T - s0 + .25) / .45)
    c = Image.new("RGBA", (W, H), (0, 0, 0, 255)); negro = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    c.alpha_composite(B_ if not hiA else Image.blend(B_, negro, .45), (int(500 * (1 - u)), 0))
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).polygon([(0, 0)] + RAYO + [(0, H)], fill=255)
    c.paste(A_ if not hiB else Image.blend(A_, negro, .45), (int(-700 * (1 - u)), 0), mask)
    d = ImageDraw.Draw(c)
    if u > .9:
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).line(RAYO, fill=(255, 210, 120, 255), width=40, joint="curve")
        c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(14))); d = ImageDraw.Draw(c)
        d.line(RAYO, fill=WHITE, width=12, joint="curve"); d.line(RAYO, fill=YEL, width=5, joint="curve")
    text(d, (540, 210), "¿QUÉ HARÍAS TÚ?", 96 * max(popscale(T, s0, .4), .01), YEL, stroke=8)
    for cx, t1, t2, t3, col, t0, h in ((270, "SE LO CUENTO\nA LA ABUELA", "+ Sin secretos", "- Rompe su sorpresa", AZ, ta - .6, hiA),
                                       (800, "GUARDO\nSU SECRETO", "+ Su carta será suya", "- Mentir a mamá", VERDE, tb - .6, hiB)):
        k = popscale(T, t0, .35)
        if k > 0:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            _opcion2(od, cx, 430, t1, t2, t3, col, k, 1.06 if h else 1.0)
            c.alpha_composite(ov); d = ImageDraw.Draw(c)
    return c

# ------------------------------------------------------------------ montaje
SCENES = [
    (0, sc_hook),
    (t_("F01", "cien") - .1, sc_papelera),
    (t_("F01", "Y") - .1, sc_desdoblar),
    (S("F02") - .15, sc_tomas_papel),
    (t_("F02", "tira") - .15, sc_tira),
    (S("F03") - .15, sc_tomas5),
    (t_("F03", "padre") - .1, sc_ramon68),
    (S("F04") - .15, sc_oculta),
    (t_("F04", "Anda") - .1, sc_vete),
    (S("F05") - .15, sc_pregunta),
    (S("F06") - .15, sc_nombre),
    (S("F07") - .15, sc_lapiz_dado),
    (t_("F07", "Una") - .15, sc_C_demo),
    (S("F08") - .15, sc_C_abuelo),
    (S("F08b") - .15, sc_A_tomas),
    (S("F08c") - .15, sc_amor),
    (S("F09") - .15, sc_puerta),
    (S("F10") - .15, sc_shh),
    (t_("F10", "carta") - .15, sc_carta),
    (S("F10b") - .15, sc_aniv),
    (S("F11") - .3, sc_final),
]
IMPACTS = [S("F04"), S("F08c"), S("F10b"), t_("F08", "salido"), S("F10"), S("F11")]
SUAVES = set()

def frame(T):
    idx = max(i for i, (t, f) in enumerate(SCENES) if T >= t)
    t0, fn = SCENES[idx]
    c = fn(T)
    u = (T - t0) / R.TW if hasattr(R, "TW") else (T - t0) / .22
    TWv = .22; u = (T - t0) / TWv
    if idx > 0 and u < 1:   # whip-pan
        e = ease(u); prev = SCENES[idx - 1][1](T); k = int(2 + 22 * math.sin(PI_ * u))
        cv = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        cv.alpha_composite(R.hblur(prev, k), (int(-W * e), 0)); cv.alpha_composite(R.hblur(c, k), (int(W * (1 - e)), 0)); c = cv
    punch = sum(.03 * math.exp(-(T - ch_[0]) * 9) for ch_ in R.CH if 0 <= T - ch_[0] < .5)
    zz = 1 + punch + .02 * ((T - t0) / 6 % 1)
    if zz > 1.002:
        cc = c.resize((int(W * zz), int(H * zz)), Image.BILINEAR)
        ox = (cc.width - W) / 2 + 6 * math.sin(T * .7); oy = (cc.height - H) / 2 + 5 * math.cos(T * .5)
        c = cc.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
    if idx > 0 and 0 <= T - t0 < .16:
        c.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(100 * (1 - (T - t0) / .16)))))
    amp = sum(14 * math.exp(-(T - ti) * 7) for ti in IMPACTS if 0 <= T - ti < .7)
    if amp > .6:
        cc = c.resize((int(W * 1.04), int(H * 1.04)), Image.BILINEAR)
        ox = (cc.width - W) / 2 + amp * math.sin(T * 95); oy = (cc.height - H) / 2 + amp * math.cos(T * 71)
        c = cc.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
    c.alpha_composite(R.VIG); c.alpha_composite(R.grains()[int(T * 24) % 4])
    draw_hud(c, T)
    if T < S("F11") + .2: R.draw_caption(c, T)
    return c.convert("RGB")

def render_scene(i, out):
    t0 = SCENES[i][0]; t1 = SCENES[i + 1][0] if i + 1 < len(SCENES) else TOTAL
    f0, f1 = round(t0 * FPS), round(t1 * FPS)
    tmp = out[:-4] + ".part.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(f0, f1): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.replace(tmp, out)

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "still":
        for t in sys.argv[2:]: frame(float(t)).save(os.path.join(TMP, f"f_{float(t):06.2f}.jpg"), quality=86)
    elif cmd == "info":
        print(json.dumps({k: [round(a, 2), round(b, 2)] for k, (a, b) in TL.items()}), round(TOTAL, 2))
        print([round(t, 2) for t, f in SCENES])
    elif cmd == "scenes":
        from multiprocessing import Pool
        ids = [int(x) for x in sys.argv[2:]] or list(range(len(SCENES)))
        with Pool(int(os.environ.get("JOBS", "2"))) as pool:
            pool.starmap(render_scene, [(i, os.path.join(TMP, f"s{i:02d}.mp4")) for i in ids])
