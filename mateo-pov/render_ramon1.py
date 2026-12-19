"""«El abuelo Ramón» P1 «La X del abuelo», en el estilo de Mateo: tú eres la madre (cámara en primera persona), personajes articulados
con su propia voz, barra de cuaderno arriba, subtítulos palabra a palabra y final A/B con rayo.
Uso: python3 render_ramon1.py still 10 20 | scenes [i...] | info"""
import os, sys, math, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_ramon1"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_ramon1")
sys.path.insert(0, HERE); sys.path.append(os.path.join(HERE, "..", "taller-pov"))
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import actores_r as A

R.LAY = os.path.join(HERE, "layers"); R.layer.cache_clear(); R.scaled.cache_clear()
TMP = os.path.join(HERE, "tmp_ramon1"); os.makedirs(TMP, exist_ok=True)
W, H, FPS = R.W, R.H, R.FPS
put, bg, text, panel, stamp, etiqueta = R.put, R.bg, R.text, R.panel, R.stamp, R.etiqueta
ease, clamp, popscale, back, font = R.ease, R.clamp, R.popscale, R.back, R.font
F_ANTON, F_UI = R.F_ANTON, R.F_UI
YEL, WHITE, OL = R.YEL, R.WHITE, R.OL
ROSA = (255, 120, 150); VERDE = (70, 190, 110); AZ = (70, 130, 230); ROJO = (226, 72, 59)
NAVY = (44, 36, 78); PI_ = math.pi
F_ESC = os.path.join(HERE, "fonts", "Andika-Bold.ttf"); F_BAL = os.path.join(HERE, "fonts", "Baloo2-ExtraBold.ttf")
INK = (30, 50, 150)

R.GAP.update({"F02": .25, "F03": .3, "F04": .25, "F05": .3, "F06": .25, "F07": .3, "F08": .25, "F09": .35, "F10": .25, "F11": .3, "F12": .3,
              "F13": .25, "F14": .3, "F15": .35, "F16": .35})
R.TL, R.TOTAL = R.timeline()
R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}
R.CH = R.chunks(); TL = R.TL
import math as _m
R.TOTAL = _m.ceil(R.TL["F16"][1] + .75); TOTAL = R.TOTAL      # segundos enteros
S, E, WT = R.S, R.E, R.WT
R.NOMBRE = {"T": "TOMÁS", "R": "ABUELO RAMÓN", "M": "MAESTRA CLARA"}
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

# ------------------------------------------------------------------ barra superior (cuaderno)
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
def corazon(d, cx, cy, r, col, outline=None):
    pts = [(cx + r * 16 * math.sin(t) ** 3 / 17, cy - r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17) for t in np.linspace(0, 2 * PI_, 40)]
    d.polygon(pts, fill=col, outline=outline)
def interp(T, keys):
    v = keys[0][1]
    for t, nv in keys[1:]:
        if T >= t: v = v + (nv - v) * ease((T - t) / .6)
    return v
LETRA_OK = {"R": None}
def draw_hud(c, T):
    if T >= S("F16") - .3: return
    if T < .3:
        k = ease(T / .3); c.alpha_composite(_BB.crop((0, 0, W, 360)), (0, int(-360 * (1 - k)))); return
    c.alpha_composite(_BB); d = ImageDraw.Draw(c)
    MINT = (96, 224, 190); AMB = (255, 196, 84)
    y1 = CY0 + 40
    d.rounded_rectangle((CX0 + 20, y1 - 24, CX0 + 160, y1 + 24), 12, fill=MINT)
    d.text((CX0 + 90, y1 + 2), "PARTE 1", font=font(F_BAL, 28), fill=(22, 32, 64), anchor="mm")
    d.text((CX0 + 182, y1 + 4), "LA X DEL ABUELO", font=font(F_BAL, 38), fill=WHITE, anchor="lm")
    fq = font(F_BAL, 30); txt = "SU CARTA"
    d.text((CX1 - 24, y1 + 4), txt, font=fq, fill=AMB, anchor="rm")
    ex = CX1 - 24 - d.textlength(txt, font=fq) - 52   # icono de sobre
    d.rounded_rectangle((ex, y1 - 14, ex + 40, y1 + 14), 4, outline=AMB, width=3)
    d.line((ex + 2, y1 - 12, ex + 20, y1 + 3, ex + 38, y1 - 12), fill=AMB, width=3)
    y2 = CY0 + 112; tR = LETRA_OK["R"]
    for i, L_ in enumerate("RAMÓN"):
        x = CX0 + 46 + i * 62
        ok = (i == 0 and tR is not None and T >= tR)
        k = popscale(T, tR, .4) if ok and T - tR < .5 else 1; r_ = 25 * k
        d.ellipse((x - r_, y2 - r_, x + r_, y2 + r_), fill=MINT if ok else (40, 54, 96), outline=MINT if ok else (86, 104, 150), width=3)
        d.text((x, y2 + 2), L_, font=font(F_ESC, int(30 * k)), fill=(22, 32, 64) if ok else (120, 138, 184), anchor="mm")
    an = interp(T, [(0, .6), (S("F03"), .5), (S("F05"), .3), (S("F07"), .2), (S("F10"), .5), (S("F12"), 1.0), (S("F14"), .8)])
    se = interp(T, [(0, 0), (S("F08"), .35), (S("F13"), .85)])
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
tR = t_("F12", "escribe"); LETRA_OK["R"] = tR + 1.2

def sc_cole1(T):
    c = base("bg_cole_ramon", T, 0, 1.0, 1.06, .5, .5)
    ch(c, "ramon", 700, 1000, .78, T, None, "feliz", mano_d=(-30, 520), grip_d=.7, mano_i=(-300, 640), rot=-2)
    papel(c, 700, 1290, 240, 170, 6, titulo="PERMISO")
    ch(c, "tomas", 270, 1130, .56, T, None, "feliz", mano_i=(-200, 560), mano_d=(200, 560), grip_i=.5, grip_d=.5)
    sombra(c, 24, (255, 200, 120)); return c

def sc_cole2(T):
    t0 = t_("F01", "Tu")
    c = base("bg_cole_ramon", T, t0, 1.0, 1.08, .5, .5)
    ch(c, "ramon", 540, 960, .92, T, None, "feliz", mano_d=(120, 540), grip_d=.7)
    papel(c, 700, 1290, 300, 210, -4, titulo="AUTORIZACIÓN")
    sombra(c, 24, (255, 200, 120)); return c

def sc_maestra(T):
    c = base("bg_cole_ramon", T, S("F02"), 1.06, 1.0, .5, .5, 3)
    ch(c, "maestra", 540, 960, .95, T, "F02", "feliz", mano_d=(250, 600), grip_d=.6)
    papel(c, 200, 1290, 280, 200, 8, titulo="FIRMA")
    etiqueta(c, T, S("F02") + .2, "MAESTRA CLARA", 540, 640, YEL, OL, 34)
    sombra(c, 24, (255, 200, 120)); return c

def sc_firma(T):
    s0 = S("F03"); tx = t_("F03", "dibuja")
    c = Image.new("RGBA", (W, H), (240, 224, 196, 255)); d = ImageDraw.Draw(c)
    for k in range(0, H, 90): d.line((0, k, W, k + 20), fill=(228, 208, 176), width=3)
    papel(c, 540, 980, 780, 640, 0, titulo="AUTORIZACIÓN DE SALIDA")
    d = ImageDraw.Draw(c)
    d.text((140, 1120), "Firma:", font=font(F_BAL, 50), fill=(70, 70, 90), anchor="lm"); d.line((300, 1160, 900, 1160), fill=OL, width=5)
    u = clamp((T - tx) / .9); tr = glifo("X", 520, 980, 220, 170, temblor=2.5, T=T)
    tip = dibuja_trazos(c, tr, u, INK, 20) if u > 0 else (560, 650)
    ix = (T - s0) / max(.01, tx - s0)
    if u <= 0: p = kf(T, [(s0, (900, 1500)), (tx, (520 + 190, 980 + 250))])
    elif u < 1: p = (tip[0] + 190 * 1.0, tip[1] + 250 * 1.0 * 1.0)
    else: p = kf(T, [(tx + .9, (tip[0] + 190, tip[1] + 250)), (tx + 1.8, (900, 1700))])
    mano_escribe(c, p[0], p[1], 1.0, T, shake=3 if u < 1 else 1)
    if u >= 1: etiqueta(c, T, tx + .9, "¿UNA X?", 540, 460, YEL, OL, 56)
    return c

def sc_pirata(T):
    c = base("bg_cole_ramon", T, S("F04"), 1.0, 1.08, .5, .5, 4)
    ch(c, "ramon", 540, 960, .95, T, "F04", "risa" if not talk("F04", T) else "feliz", mano_d=(150, 560), grip_d=.4)
    if T > S("F04") + .6:   # parche pirata y letrero
        etiqueta(c, T, S("F04") + .6, "FIRMA DE PIRATA", 540, 640, (30, 30, 40), YEL, 44)
    sombra(c, 24, (255, 200, 120)); return c

def sc_risas(T):
    c = base("bg_cole_ramon", T, S("F05"), 1.0, 1.06, .5, .5, 4)
    ch(c, "maestra", 230, 1050, .66, T, None, "risa", mano_d=(150, 520))
    ch(c, "ramon", 560, 1000, .8, T, None, "risa", mano_d=(120, 500))
    ch(c, "tomas", 880, 1130, .58, T, None, "serio")
    sombra(c, 24, (255, 200, 120)); return c

def sc_mano(T):
    t0 = t_("F05", "Pero")
    c = Image.new("RGBA", (W, H), (240, 224, 196, 255)); d = ImageDraw.Draw(c)
    papel(c, 540, 980, 780, 640, 0, titulo="AUTORIZACIÓN DE SALIDA")
    d = ImageDraw.Draw(c); d.text((140, 1120), "Firma:", font=font(F_BAL, 50), fill=(70, 70, 90), anchor="lm"); d.line((300, 1160, 900, 1160), fill=OL, width=5)
    dibuja_trazos(c, glifo("X", 520, 980, 220, 170), 1, INK, 20)
    mano_escribe(c, 800, 1290, 1.1, T, shake=7)
    etiqueta(c, T, t0 + .5, "LE TIEMBLA LA MANO", 540, 520, ROJO, WHITE, 42)
    return c

def sc_tomas_serio(T):
    t0 = t_("F05", "Y")
    c = base("bg_cole_ramon", T, t0, 1.0, 1.08, .3, .5, 5)
    ch(c, "tomas", 540, 980, 1.0, T, "F06", "serio" if not talk("F06", T) else "duda", look=(.4, .2) if T < S("F06") else (.0, -.1))
    sombra(c, 24, (255, 200, 120)); return c

def sc_mudo(T):
    c = base("bg_cole_ramon", T, S("F07"), 1.0, 1.08, .5, .5, 4)
    ch(c, "ramon", 540, 970, .98, T, None, "tiembla", look=(-.4, .5), mano_d=(120, 560), grip_d=.3)
    d = ImageDraw.Draw(c)
    gx, gy = 680, 830 + 20 * ((T * 1.6) % 1)
    d.ellipse((gx - 14, gy - 24, gx + 14, gy + 12), fill=(150, 205, 245), outline=OL, width=4)
    sombra(c, 40, (60, 60, 110)); return c

def sc_olvide(T):
    c = base("bg_cole_ramon", T, S("F08"), 1.0, 1.08, .5, .5, 5)
    ch(c, "ramon", 540, 970, .98, T, "F08", "triste", look=(.0, .7), mano_d=(120, 540), grip_d=.3)
    sombra(c, 40, (60, 60, 110)); return c

_CAR = {}
def _rrd(d, b, rad, fill, w=5): d.rounded_rectangle(b, rad, fill=fill, outline=OL, width=w)
def _interior(modo):
    if modo in _CAR: return _CAR[modo]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if modo == "front":
        d.rectangle((0, 0, W, 120), fill=(196, 190, 176)); d.line((0, 120, W, 120), fill=OL, width=6)
        _rrd(d, (640, 20, 940, 110), 16, (150, 144, 132), 5)                                   # parasol
        d.polygon([(0, 0), (150, 0), (60, 1160), (0, 1160)], fill=(60, 62, 76), outline=OL)     # montantes
        d.polygon([(W, 0), (W - 150, 0), (W - 60, 1160), (W, 1160)], fill=(60, 62, 76), outline=OL)
        d.polygon([(0, 1080), (W, 1080), (W, H), (0, H)], fill=(52, 54, 68)); d.line((0, 1080, W, 1080), fill=OL, width=6)
        d.rectangle((0, 1050, W, 1090), fill=(36, 38, 50))
        _rrd(d, (410, 1130, 670, 1290), 22, (24, 28, 42), 5); d.text((540, 1210), "12:40", font=font(F_BAL, 56), fill=(130, 230, 200), anchor="mm")  # pantalla
        for k in range(3): _rrd(d, (700 + k * 90, 1150, 770 + k * 90, 1200), 12, (30, 32, 44), 4)  # salidas de aire
        _rrd(d, (640, 1380, 1040, 1620), 26, (44, 46, 60), 5); d.text((840, 1500), "GUANTES", font=font(F_BAL, 30), fill=(120, 124, 150), anchor="mm")
    else:
        d.rectangle((0, 0, W, 130), fill=(196, 190, 176)); d.line((0, 130, W, 130), fill=OL, width=6)
        d.rectangle((0, 130, 70, 900), fill=(60, 62, 76)); d.rectangle((W - 70, 130, W, 900), fill=(60, 62, 76))
        d.line((70, 130, 70, 900), fill=OL, width=6); d.line((W - 70, 130, W - 70, 900), fill=OL, width=6)
        d.polygon([(0, 880), (W, 880), (W, H), (0, H)], fill=(64, 66, 84)); d.line((0, 880, W, 880), fill=OL, width=6)
        _rrd(d, (40, 1180, 1040, 1420), 60, (82, 84, 108), 6)                                    # apoyabrazos
        _rrd(d, (880, 940, 1020, 1030), 24, (40, 42, 56), 5)                                     # maneta
        _rrd(d, (120, 960, 420, 1060), 16, (48, 50, 66), 5)
        for k in range(3): d.line((140, 990 + k * 24, 400, 990 + k * 24), fill=(30, 30, 42), width=5)  # altavoz
    _CAR[modo] = im; return im

def coche(T, modo="front"):
    c = Image.new("RGBA", (W, H), (150, 200, 240, 255)); d = ImageDraw.Draw(c)
    if modo == "front":
        for y in range(0, 800, 8): d.rectangle((0, y, W, y + 8), fill=(120 + int(60 * y / 800), 190 + int(40 * y / 800), 240))
        d.polygon([(0, 800), (260, 640), (520, 770), (760, 610), (1080, 760), (1080, 800)], fill=(120, 170, 190))   # montañas
        d.rectangle((0, 760, W, 1100), fill=(108, 176, 104))
        d.polygon([(500, 770), (580, 770), (1400, 1100), (-300, 1100)], fill=(86, 90, 104))                       # carretera
        for k in range(6):
            p = ((k / 6) + T * .42) % 1; y = 770 + 330 * p ** 1.7; w_ = 3 + 30 * p ** 1.7; h_ = 8 + 70 * p ** 1.7
            d.polygon([(540 - w_, y), (540 + w_, y), (540 + w_ * .9, y + h_), (540 - w_ * .9, y + h_)], fill=(250, 240, 200))   # rayas
        for k in range(8):
            p = ((k / 8) + T * .3) % 1; s = p ** 1.8
            for sx in (-1, 1):
                x = 540 + sx * (110 + 1100 * s); y = 760 + 300 * s; hh = 30 + 420 * s
                d.rectangle((x - 4 - 14 * s, y - hh * .55, x + 4 + 14 * s, y), fill=(110, 76, 50))
                d.ellipse((x - hh * .42, y - hh * 1.15, x + hh * .42, y - hh * .35), fill=(64 + 10 * (k % 3), 150, 92), outline=OL, width=max(2, int(4 * s)))
    else:
        for y in range(0, 900, 8): d.rectangle((0, y, W, y + 8), fill=(130 + int(60 * y / 900), 196 + int(30 * y / 900), 242))
        d.polygon([(0, 620), (240, 430), (520, 600), (800, 410), (1080, 560), (1080, 700), (0, 700)], fill=(124, 174, 196))
        d.rectangle((0, 640, W, 900), fill=(104, 172, 100))
        for k in range(5):
            x = ((k * 330 - T * 520) % 1900) - 400
            d.rectangle((x - 16, 520, x + 16, 740), fill=(110, 76, 50)); d.ellipse((x - 120, 300, x + 120, 600), fill=(70 + 8 * k % 5, 150, 90), outline=OL, width=4)
        for k in range(3):
            x = ((k * 700 - T * 700 + 300) % 2300) - 500
            d.rectangle((x, 560, x + 220, 740), fill=(240, 224, 190), outline=OL, width=4); d.polygon([(x - 14, 560), (x + 110, 470), (x + 234, 560)], fill=(190, 90, 70), outline=OL)
        d.rectangle((0, 760, W, 880), fill=(90, 94, 106)); d.line((0, 820, W, 820), fill=(250, 240, 200), width=8)
    c.alpha_composite(_interior(modo)); return c

def volante(c, T):
    d = ImageDraw.Draw(c)
    d.ellipse((-240, 1500, 800, 2540), outline=(10, 10, 18), width=70)
    d.ellipse((-240, 1500, 800, 2540), outline=(84, 90, 124), width=50)
    d.line((280, 2020, 280, 1560), fill=(84, 90, 124), width=44); d.line((280, 2020, -150, 1900), fill=(84, 90, 124), width=44)
    d.ellipse((190, 1930, 370, 2110), fill=(66, 70, 100), outline=(10, 10, 18), width=8)
    brazo_mama(c, 300, 1560, .62, T)

def retrovisor(c, T, lid_t=None, notebook=1.0, cuaderno_txt=True):
    d = ImageDraw.Draw(c)
    d.rectangle((520, 110, 560, 340), fill=(30, 32, 44), outline=OL, width=5)
    d.rounded_rectangle((250, 330, 830, 640), 40, fill=(30, 32, 44), outline=OL, width=8)
    inner = Image.new("RGBA", (540, 260), (186, 214, 232, 255)); m = ImageDraw.Draw(inner)
    m.rectangle((0, 170, 540, 260), fill=(86, 94, 120))
    ch(inner, "tomas", 270, 130, .26, T, "F10" if lid_t else None, "serio", mano_d=(120, 520), mano_i=(-120, 520), grip_d=.5, grip_i=.5)
    if notebook > 0:
        m.rounded_rectangle((330, 120, 460, 230), 8, fill=(255, 252, 244), outline=OL, width=4)
        for k in range(3): m.line((344, 150 + k * 22, 446, 150 + k * 22), fill=(170, 190, 230), width=3)
    c.alpha_composite(inner, (270, 350))

def sc_coche1(T):
    c = coche(T); volante(c, T)
    retrovisor(c, T)
    ch(c, "ramon", 770, 1010, .92, T, None, "triste", look=(-.7, .0), rot=-6)
    return c

def sc_cuaderno(T):
    t0 = t_("F09", "lápiz")
    c = Image.new("RGBA", (W, H), (70, 74, 100, 255)); d = ImageDraw.Draw(c)
    d.rectangle((0, 0, W, 520), fill=(150, 200, 240))
    papel(c, 540, 960, 760, 600, -3, titulo="MI CUADERNO")
    d = ImageDraw.Draw(c)
    u = clamp((T - t0) / 1.2)
    tr = glifo("R", 340, 720, 150, 230)
    dibuja_trazos(c, tr, u, (200, 50, 70), 16)
    put(c, "lapiz", 760, 1330, .6, rot=-12)
    return c

def sc_tomas_R(T):
    c = coche(T, "lado")
    ch(c, "tomas", 540, 770, 1.2, T, "F10", "feliz", look=(.5, .1))
    s0 = S("F10"); papel(c, 800, 1250, 360, 260, -6)
    dibuja_trazos(c, glifo("R", 730, 1180, 90, 130), clamp((T - s0 - .2) / .9), (200, 50, 70), 12)
    ImageDraw.Draw(c); return c

def sc_ojos(T):
    c = coche(T, "lado")
    _rrd(ImageDraw.Draw(c), (300, 560, 780, 1040), 120, (92, 96, 124), 6)   # reposacabezas
    ch(c, "ramon", 540, 800, 1.3, T, None, "llora", look=(.2, .3), lagrimas=.9)
    return c

def sc_lapiz(T):
    t0 = t_("F11", "Y")
    c = Image.new("RGBA", (W, H), (70, 74, 100, 255)); d = ImageDraw.Draw(c)
    papel(c, 540, 900, 760, 560, 3, titulo="MI CUADERNO")
    mano_escribe(c, 760, 1020, 1.1, T, shake=6, col=(240, 200, 60))
    etiqueta(c, T, t0 + .5, "TEMBLANDO", 540, 480, ROJO, WHITE, 44)
    return c

def sc_escribe(T):
    s0 = S("F12"); tp = t_("F12", "palito") - .05; tb = t_("F12", "barriga") - .05; tl = t_("F12", "escribe") - .1
    c = Image.new("RGBA", (W, H), (96, 62, 44, 255)); d = ImageDraw.Draw(c)
    for k in range(0, H, 140): d.line((0, k, W, k + 30), fill=(84, 54, 38), width=4)           # mesa de madera
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((60, 380, 1020, 1560), fill=(255, 214, 140, 120))
    c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120)))
    papel(c, 540, 1000, 820, 800, -2, titulo="")
    d = ImageDraw.Draw(c)
    d.text((190, 520), "Así, abuelo:", font=font(F_BAL, 34), fill=(170, 60, 80), anchor="lm")          # modelo de Tomás
    dibuja_trazos(c, glifo("R", 190, 560, 60, 90), 1, (200, 50, 70), 9)
    tr = glifo("R", 360, 700, 300, 440, temblor=2.5, T=T)
    tips = []; last = (400, 760)
    for k, t0_, dur in ((0, tp, .8), (1, tb, 1.0), (2, tl, .9)):
        u = clamp((T - t0_) / dur)
        if u > 0:
            last = dibuja_trazos(c, [tr[k]], u, INK, 28) or last
        elif k == 0: last = tr[0][0]
    # la mano espera temblando antes de la pata
    idle = T < tl
    sh = 4 if idle and T > tb + 1 else 3
    mano_escribe(c, last[0] + 200, last[1] + 270, 1.0, T, shake=sh)
    if T > tb + 1.6 and T < tl:
        gy = 760 + 90 * ((T * 1.4) % 1); ImageDraw.Draw(c).ellipse((690, gy - 14, 716, gy + 18), fill=(150, 205, 245), outline=OL, width=3)   # lágrima
        etiqueta(c, T, tb + 1.6, "SESENTA Y OCHO AÑOS", 540, 440, ROJO, WHITE, 44)
    tf = tl + .9
    if T >= tf: hojitas(c, T, tf, 540, 900, 24, 430); stamp(c, T, tf, "¡SU R!", 780, 600, VERDE, -6, 90)
    return c

def sc_susurro(T):
    c = coche(T, "lado")
    ch(c, "ramon", 330, 900, 1.05, T, "F13", "serio", rot=10, look=(.9, .1), mano_d=(260, 250), grip_d=.4)
    ch(c, "tomas", 800, 1010, .78, T, None, "o", look=(-.8, .0), rot=-6)
    d = ImageDraw.Draw(c)
    etiqueta(c, T, S("F13") + .5, "SHHH", 540, 470, (40, 30, 90), WHITE, 56)
    return c

def sc_espejo2(T):
    c = coche(T); volante(c, T)
    retrovisor(c, T, notebook=0)
    ch(c, "ramon", 770, 1010, .92, T, None, "serio", look=(-.7, .0), rot=-6)
    return c

def sc_carretera(T):
    c = coche(T); volante(c, T)
    ch(c, "ramon", 770, 1010, .92, T, None, "neutral", look=(-.9, .1), rot=-4)
    etiqueta(c, T, t_("F14", "nudo"), "UN NUDO EN LA GARGANTA", 540, 520, (60, 40, 110), WHITE, 40)
    return c

def sc_noche1(T):
    c = base("bg_cuarto_tomas", T, S("F15"), 1.0, 1.08, 1, .5, .5)
    ch(c, "tomas", 540, 860, 1.0, T, None, "feliz", look=(.0, .4), mano_d=(100, 700), grip_d=.5)
    d = ImageDraw.Draw(c); d.rounded_rectangle((40, 1050, 1040, 1800), 80, fill=(52, 70, 150), outline=OL, width=8)
    for sx, sy in ((200, 1180), (520, 1260), (840, 1170), (330, 1500), (700, 1480), (940, 1420)): d.polygon([(sx, sy - 26), (sx + 8, sy - 8), (sx + 28, sy - 8), (sx + 12, sy + 4), (sx + 18, sy + 24), (sx, sy + 12), (sx - 18, sy + 24), (sx - 12, sy + 4), (sx - 28, sy - 8), (sx - 8, sy - 8)], fill=(255, 226, 130))
    etiqueta(c, T, S("F15") + .2, "ESA NOCHE · EN SU CAMA", 540, 480, (30, 30, 80), YEL, 40)
    A.persona(Image.new("RGBA", (1, 1)), "tomas", 0, 0, .01, {}, T=0) if False else None
    return c

def sc_noche2(T):
    t0 = t_("F15", "Y")
    c = base("bg_cuarto_tomas", T, t0, 1.0, 1.08, 1, .5, .5)
    sombra(c, 40, (20, 20, 70))
    ch(c, "tomas", 540, 860, 1.0, T, None, "duda", look=(.6, .3), mano_d=(100, 700), grip_d=.5)
    d = ImageDraw.Draw(c); d.rounded_rectangle((40, 1050, 1040, 1800), 80, fill=(52, 70, 150), outline=OL, width=8)
    for sx, sy in ((200, 1180), (520, 1260), (840, 1170), (330, 1500), (700, 1480), (940, 1420)): d.polygon([(sx, sy - 26), (sx + 8, sy - 8), (sx + 28, sy - 8), (sx + 12, sy + 4), (sx + 18, sy + 24), (sx, sy + 12), (sx - 18, sy + 24), (sx - 12, sy + 4), (sx - 28, sy - 8), (sx - 8, sy - 8)], fill=(255, 226, 130))
    d.ellipse((620, 380, 800, 560), fill=WHITE, outline=OL, width=6); d.polygon([(640, 540), (600, 620), (690, 560)], fill=WHITE, outline=OL)
    text(d, (710, 470), "?", 170 * (1 + .05 * math.sin(T * 3)), (60, 50, 140), stroke=0)
    brazo_mama(c, 800, 1360, .8, T)
    return c

RAYO = [(600, 0), (560, 520), (612, 560), (522, 1100), (578, 1132), (480, H)]
_FC = {}
def _lado(name):
    if name in _FC: return _FC[name]
    if name == "A":
        Aim = base("bg_salon_ramon", 0, 0, 1.15, 1.15, 1, .35, .6)
        ch(Aim, "ramon", 330, 1010, .9, 0, None, "feliz", mano_d=(120, 640), grip_d=.4)
        brazo_mama(Aim, 560, 1400, .6, 0, .6)
        Aim.alpha_composite(Image.new("RGBA", (W, H), (30, 40, 110, 70)))
    else:
        Aim = base("bg_cuarto_tomas", 0, 0, 1.15, 1.15, 1, .5, .6)
        ch(Aim, "tomas", 800, 1030, .8, 0, None, "serio", mano_d=(140, 600), grip_d=.4)
        ch(Aim, "ramon", 220, 1050, .72, 0, None, "feliz", look=(.6, .2))
        Aim.alpha_composite(Image.new("RGBA", (W, H), (20, 90, 50, 70)))
    _FC[name] = Aim
    return Aim

def _opcion2(d, cx, cy, t1, t2, t3, col, k, big=1.0):
    d.rounded_rectangle((cx - 210 * k, cy - 160 * k, cx + 210 * k, cy + 210 * k * big), 40, fill=col + (235,), outline=WHITE, width=7)
    if k > .5:
        for i, l in enumerate(t1.split("\n")): text(d, (cx, cy - 70 + i * 64), l, 54 * big, WHITE, stroke=7)
        off = 64 * (len(t1.split("\n")) - 1)
        text(d, (cx, cy + 50 + off), t2, 34, (230, 255, 200), "mm", F_UI, stroke=6)
        text(d, (cx, cy + 100 + off), t3, 32, (255, 214, 190), "mm", F_UI, stroke=6)

def sc_final(T):
    s0, e0 = TL["F16"]; ta, tb = t_("F16", "ayuda"), t_("F16", "secreto")
    hiA = ta - .6 <= T < tb - .6; hiB = T >= tb - .6
    A_, B_ = _lado("A"), _lado("B")
    u = ease((T - s0 + .25) / .45)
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
    for cx, t1, t2, t3, col, t0, h in ((270, "SE LO DIGO\nAL ABUELO", "+ Se siente apoyado", "- Puede avergonzarse", AZ, ta - .6, hiA),
                                       (800, "QUE TOMÁS\nLE ENSEÑE", "+ Aprende sin presión", "- Un secreto grande", VERDE, tb - .6, hiB)):
        k = popscale(T, t0, .35)
        if k > 0:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            _opcion2(od, cx, 430, t1, t2, t3, col, k, 1.06 if h else 1.0)
            c.alpha_composite(ov); d = ImageDraw.Draw(c)
    return c

# ------------------------------------------------------------------ montaje
W_ = None
SCENES = [
    (0, sc_cole1),
    (t_("F01", "Tu") - .15, sc_cole2),
    (S("F02") - .15, sc_maestra),
    (S("F03") - .15, sc_firma),
    (S("F04") - .15, sc_pirata),
    (S("F05") - .15, sc_risas),
    (t_("F05", "Pero") - .15, sc_mano),
    (t_("F05", "Y") - .15, sc_tomas_serio),
    (S("F07") - .15, sc_mudo),
    (S("F08") - .15, sc_olvide),
    (S("F09") - .15, sc_coche1),
    (t_("F09", "lápiz") - .15, sc_cuaderno),
    (S("F10") - .15, sc_tomas_R),
    (S("F11") - .15, sc_ojos),
    (t_("F11", "Y") - .15, sc_lapiz),
    (S("F12") - .15, sc_escribe),
    (S("F13") - .15, sc_susurro),
    (S("F14") - .15, sc_espejo2),
    (t_("F14", "Y") - .15, sc_carretera),
    (S("F15") - .15, sc_noche1),
    (t_("F15", "Y") - .15, sc_noche2),
    (S("F16") - .3, sc_final),
]
IMPACTS = [t_("F03", "X."), S("F04"), t_("F12", "escribe") + 1.9, S("F16")]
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
    if T < S("F16") + .2: R.draw_caption(c, T)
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
