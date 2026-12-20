"""Serie «La niña que escribía en vez de hablar» · Parte 1. Uso: render_nina1.py still t.. | scenes [i..] | info"""
import os, sys, math, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_nina1"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_nina1")
sys.path.insert(0, HERE); sys.path.append(os.path.join(HERE, "..", "taller-pov"))
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import actores_r as A

R.LAY = os.path.join(HERE, "layers"); R.layer.cache_clear(); R.scaled.cache_clear()
TMP = os.path.join(HERE, "tmp_nina1"); os.makedirs(TMP, exist_ok=True)
W, H, FPS = R.W, R.H, R.FPS
put, bg, text, panel, stamp, etiqueta = R.put, R.bg, R.text, R.panel, R.stamp, R.etiqueta
ease, clamp, popscale, back, font = R.ease, R.clamp, R.popscale, R.back, R.font
F_ANTON, F_UI = R.F_ANTON, R.F_UI
YEL, WHITE, OL = R.YEL, R.WHITE, R.OL
ROSA = (240, 90, 110); VERDE = (70, 190, 130); AZ = (90, 140, 230); ROJO = (226, 60, 70)
NAVY = (30, 30, 52); PI_ = math.pi
F_ESC = os.path.join(HERE, "fonts", "Andika-Bold.ttf"); F_BAL = os.path.join(HERE, "fonts", "Baloo2-ExtraBold.ttf"); F_HAND = os.path.join(HERE, "fonts", "Caveat.ttf")
INK = (40, 50, 140)

R.GAP.update({"G02": .45, "G03": .4, "G04": .6, "G05": .5, "G06": .45, "G07": .5, "G08": .4, "G09": .5, "G10": .6, "G11": .5, "G12": .5, "G13": 1.3, "G14": .5})
R.TL, R.TOTAL = R.timeline()
R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}
R.CH = R.chunks(); TL = R.TL
R.TOTAL = math.ceil(R.TL["G14"][1] + 3.2); TOTAL = R.TOTAL      # segundos enteros
S, E, WT = R.S, R.E, R.WT
R.NOMBRE = {"H": "TU HIJA"}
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


def base(name, T, t0, z0=1.0, z1=1.08, fx=.5, fy=.5, dur=5):
    return bg(name, T, t0, z0, z1, dur, fx, fy)
def sombra(c, a=70, col=(30, 36, 100)): c.alpha_composite(Image.new("RGBA", (W, H), col + (a,)))

# ------------------------------------------------------------------ extras de la serie de la niña
def cls(T, t0, z0=1.0, z1=1.08, fx=.5, fy=.5, dur=3): return base("bg_clase_nina", T, t0, z0, z1, fx, fy, dur)
def cuarto(T, t0, z0=1.0, z1=1.08, fx=.5, fy=.5, dur=3): return base("bg_cuarto_nina", T, t0, z0, z1, fx, fy, dur)
def tinte(c, col, a): c.alpha_composite(Image.new("RGBA", (W, H), col + (a,)))
def mesa(T, col=(70, 58, 78)):
    c = Image.new("RGBA", (W, H), col + (255,)); d = ImageDraw.Draw(c)
    for k in range(0, H, 150): d.line((0, k, W, k + 24), fill=tuple(int(v * .86) for v in col), width=4)
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((80, 420, 1000, 1500), fill=(255, 226, 170, 90))
    c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(120))); return c

def hoja_diario(c, cx, cy, w, h, rot=0, filas=7, rojo=True, ent=None, dias=None, sz=58):
    im = Image.new("RGBA", (int(w) + 60, int(h) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((34, 38, w + 34, h + 38), 16, fill=(0, 0, 0, 80))
    d.rounded_rectangle((26, 26, w + 26, h + 26), 16, fill=(252, 250, 240), outline=OL, width=6)
    d.line((92, 40, 92, h + 12), fill=(230, 110, 120), width=4)
    f = font(F_HAND, sz); y0 = 120; paso = (h - 110) / filas
    for k in range(filas):
        yy = y0 + k * paso
        d.line((44, yy + 22, w + 6, yy + 22), fill=(170, 190, 226), width=3)
        a, b, cc = "Hoy ", "tampoco", " me hablaron."
        x = 112 + (k % 2) * 6
        d.text((x, yy), a, font=f, fill=INK, anchor="lm"); x += d.textlength(a, font=f)
        d.text((x, yy), b, font=f, fill=ROJO if rojo else INK, anchor="lm")
        if rojo: d.line((x, yy + 18, x + d.textlength(b, font=f), yy + 12), fill=ROJO, width=4)
        x += d.textlength(b, font=f); d.text((x, yy), cc, font=f, fill=INK, anchor="lm")
    if dias: d.text((w - 30, 56), dias, font=font(F_HAND, 46), fill=(150, 150, 170), anchor="rm")
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def nota_papel(c, cx, cy, w, h, rot, lineas, col=INK, sz=64, u=1.0, corazon=False, borde=(255, 244, 200)):
    """Notita escrita a mano; u = progreso de escritura (0..1) por caracteres."""
    im = Image.new("RGBA", (int(w) + 60, int(h) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((34, 38, w + 34, h + 38), 12, fill=(0, 0, 0, 80))
    d.rounded_rectangle((26, 26, w + 26, h + 26), 12, fill=borde, outline=OL, width=6)
    f = font(F_HAND, sz); tot = sum(len(l) for l in lineas); goal = int(tot * clamp(u)); y = 60 + (h - 60 - len(lineas) * sz * 1.05) / 2 + sz * .5
    for l in lineas:
        k = max(0, min(len(l), goal)); goal -= len(l)
        if k > 0: d.text((w / 2 + 26 - d.textlength(l, font=f) / 2, y), l[:k], font=f, fill=col, anchor="lm")
        y += sz * 1.05
    if corazon:
        for (hx, hy, hr) in ((w - 70, 70, 26), (60, h - 40, 20)):
            pts = [(hx + hr * 16 * math.sin(t) ** 3 / 17 * 1.6, hy - hr * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17 * 1.6) for t in np.linspace(0, 2 * PI_, 30)]
            d.polygon(pts, fill=(236, 90, 120), outline=OL)
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def burbuja(c, x, y, txt, T, t0, tail=(0, 80), size=46, col=WHITE, fg=NAVY, w=None, dur=.3):
    k = popscale(T, t0, dur)
    if k <= 0: return
    lines = txt.split("\n"); f = font(F_BAL, int(size * k) or 1); d = ImageDraw.Draw(c)
    ww = (w or max(d.textlength(l, font=f) for l in lines) + 70) * k; hh = (len(lines) * size * 1.15 + 40) * k
    d.polygon([(x - 24 * k, y + hh / 2 - 6), (x + 24 * k, y + hh / 2 - 6), (x + tail[0] * k, y + hh / 2 + tail[1] * k)], fill=col, outline=OL)
    d.rounded_rectangle((x - ww / 2, y - hh / 2, x + ww / 2, y + hh / 2), 30 * k, fill=col, outline=OL, width=6)
    d.polygon([(x - 20 * k, y + hh / 2 - 8), (x + 20 * k, y + hh / 2 - 8), (x + tail[0] * k, y + hh / 2 + tail[1] * k - 6)], fill=col)
    for i, l in enumerate(lines): d.text((x, y - (len(lines) - 1) * size * .575 * k + i * size * 1.15 * k), l, font=f, fill=fg, anchor="mm")

def siluetas(c, T, y, risa_t=None, col=(22, 24, 50), n=7, esc=1.0, dx=0):
    d = ImageDraw.Draw(c); rr = np.random.default_rng(5)
    for i in range(n):
        x = 80 + i * (920 / (n - 1)) + dx + 10 * math.sin(i * 3.1); r = (74 + 20 * (i % 3)) * esc; yy = y + 50 * (i % 2) * esc
        bob = 0
        if risa_t is not None and T >= risa_t: bob = 14 * math.sin(T * 26 + i * 1.7) * min(1, (T - risa_t) / .2)
        d.ellipse((x - r, yy - r + bob, x + r, yy + r + bob), fill=col)
        d.rounded_rectangle((x - r * 1.5, yy + r * .85 + bob, x + r * 1.5, yy + r * 3.4 + bob), int(r * .8), fill=col)
        if risa_t is not None and T >= risa_t:
            d.ellipse((x - r * .38, yy + r * .08 + bob, x + r * .38, yy + r * .62 + bob), fill=(236, 120, 130))

def calendario(c, T, t0, cx, cy, tf=1.9):
    d = ImageDraw.Draw(c); w_, h_ = 104, 118
    for n in range(40):
        col, row = n % 8, n // 8; x = cx - 4 * w_ + col * w_ + 6; y = cy - 2.5 * h_ + row * h_ + 6
        d.rounded_rectangle((x, y, x + w_ - 12, y + h_ - 12), 12, fill=(250, 248, 238), outline=OL, width=4)
        d.text((x + 12, y + 18), str(n + 1), font=font(F_BAL, 26), fill=(120, 120, 140), anchor="lm")
        u = clamp((T - t0 - n * tf / 40) / .12)
        if u > 0:
            a, b = (x + 16, y + 30), (x + w_ - 28, y + h_ - 24); m = 1 - u * .0
            d.line((a[0], a[1], a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u), fill=ROJO, width=9)
            if u > .5:
                v = (u - .5) * 2; d.line((b[0], a[1], b[0] + (a[0] - b[0]) * v, a[1] + (b[1] - a[1]) * v), fill=ROJO, width=9)
    return clamp((T - t0) / tf)

def ruido(c, a=40, seed=0):
    rng = np.random.default_rng(seed); n = (rng.random((H // 6, W // 6)) * 255).astype("uint8")
    im = Image.fromarray(n, "L").resize((W, H), Image.NEAREST).convert("RGBA"); im.putalpha(a); c.alpha_composite(im)

def glitch(c, T, k=1.0, seed=0):
    a = np.array(c.convert("RGB")); rng = np.random.default_rng(int(T * FPS) * 13 + seed); out = a.copy()
    sh = int((8 + 30 * rng.random()) * k)
    out[:, :, 0] = np.roll(a[:, :, 0], -sh, axis=1); out[:, :, 2] = np.roll(a[:, :, 2], sh, axis=1)
    for _ in range(int(4 + 5 * k)):
        y = int(rng.random() * (H - 140)); hh = int(rng.uniform(12, 130)); dx = int(rng.uniform(-200, 200) * k)
        out[y:y + hh] = np.roll(out[y:y + hh], dx, axis=1)
    for _ in range(int(2 + 3 * k)):
        y = int(rng.random() * (H - 40)); hh = int(rng.uniform(5, 28)); col = np.array([(255, 30, 70), (30, 255, 220), (255, 255, 255), (20, 20, 20)][rng.integers(0, 4)])
        out[y:y + hh] = (out[y:y + hh] * .25 + col * .75).astype("uint8")
    m = rng.random((H // 4, W // 4)) < .012 * k
    m = np.kron(m, np.ones((4, 4), bool)); out[m] = 255
    return Image.fromarray(out).convert("RGBA")

# ------------------------------------------------------------------ barra superior (diario)
CX0, CY0, CX1, CY1 = 40, 150, 1040, 322
def barra_base():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((CX0, CY0 + 8, CX1, CY1 + 10), 26, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((CX0, CY0, CX1, CY1), 26, fill=(30, 30, 48, 244), outline=ROSA, width=4)
    d.line((CX0 + 24, CY0 + 76, CX1 - 24, CY0 + 76), fill=ROSA + (110,), width=2)
    return im
_BB = barra_base()
DIAS_T = [0.0, 0.0]
def draw_hud(c, T):
    if T >= S("G14") - .3: return
    if T < .3:
        k = ease(T / .3); c.alpha_composite(_BB.crop((0, 0, W, 360)), (0, int(-360 * (1 - k)))); return
    c.alpha_composite(_BB); d = ImageDraw.Draw(c)
    y1 = CY0 + 40
    d.rounded_rectangle((CX0 + 20, y1 - 24, CX0 + 160, y1 + 24), 12, fill=ROSA)
    d.text((CX0 + 90, y1 + 2), "PARTE 1", font=font(F_BAL, 28), fill=WHITE, anchor="mm")
    d.text((CX0 + 182, y1 + 4), "LA NIÑA QUE ESCRIBÍA", font=font(F_BAL, 36), fill=WHITE, anchor="lm")
    y2 = CY0 + 124
    n = int(round(40 * ease(clamp((T - DIAS_T[0]) / (DIAS_T[1] - DIAS_T[0])))))
    d.text((CX0 + 26, y2 - 24), "DÍAS EN SILENCIO", font=font(F_BAL, 18), fill=(160, 160, 190), anchor="lm")
    d.text((CX0 + 26, y2 + 14), str(n), font=font(F_BAL, 50), fill=ROJO if n >= 40 else WHITE, anchor="lm")
    d.text((CX0 + 330, y2 - 24), "AMIGAS", font=font(F_BAL, 18), fill=(160, 160, 190), anchor="lm")
    for i in range(3): d.ellipse((CX0 + 330 + i * 46, y2 - 2, CX0 + 366 + i * 46, y2 + 34), outline=(100, 100, 130), width=3)
    d.text((CX0 + 480, y2 + 14), "0", font=font(F_BAL, 42), fill=ROJO, anchor="lm")
    vo = 0.35 - .27 * ease(clamp((T - S("G08")) / 3.5)) if T > S("G03") else .35
    d.text((CX0 + 620, y2 - 24), "VOZ", font=font(F_BAL, 18), fill=(160, 160, 190), anchor="lm")
    bx0, bw = CX0 + 620, 330
    d.rounded_rectangle((bx0, y2 - 2, bx0 + bw, y2 + 34), 18, fill=(52, 52, 76))
    d.rounded_rectangle((bx0, y2 - 2, bx0 + max(18, bw * vo), y2 + 34), 18, fill=(110, 200, 255) if vo > .2 else (230, 120, 130))

# ------------------------------------------------------------------ escenas
def sc_hook(T):
    c = mesa(T, (56, 46, 66)); z = 1 + .22 * clamp(T / 2.2)
    hoja_diario(c, 540 + 5 * math.sin(T * 40), 880, 860 * z, 1000 * z, -2, 6, True, dias="Día 40", sz=int(58 * z))
    brazo_mama(c, 860, 1440, .8, T, .2)
    sombra(c, 40, (20, 16, 40)); return c

def sc_paginas(T):
    t0 = t_("G01", "Y") - .1
    c = mesa(T, (62, 50, 70)); u = (T - t0) * 6.5
    for k in range(5, -1, -1):
        idx = int(u) + k; fase = clamp(u - int(u)) if k == 0 else 0
        ang = -8 + (idx * 37 % 17) - fase * 40
        hoja_diario(c, 540 + fase * 640 + (k * 7), 900 + k * 10, 800, 920, ang, 6, True, dias=f"Día {min(40, idx + 1)}")
    brazo_mama(c, 880, 1460, .8, T, .1)
    etiqueta(c, T, t0 + .2, "40 PÁGINAS · LA MISMA FRASE", 540, 420, YEL, OL, 40)
    return c

def sc_pagina_cerca(T):
    t0 = S("G02") - .15; z = 1.15 + .15 * clamp((T - t0) / 2)
    c = mesa(T, (60, 50, 72)); hoja_diario(c, 540, 930, 860 * z, 1000 * z, 1, 6, False, dias="Día 17", sz=int(58 * z))
    return c

def sc_dedo(T):
    t0 = t_("G02", "dice") - .1; c = mesa(T, (56, 46, 70))
    hoja_diario(c, 330, 880, 640, 900, -6, 5, False, dias="Día 8", sz=46); hoja_diario(c, 760, 960, 640, 900, 5, 5, False, dias="Día 9", sz=46)
    brazo_mama(c, 700, 1260 - 40 * math.sin((T - t0) * 3), .9, T, 0)
    etiqueta(c, T, t0 + .1, "IGUAL · IGUAL · IGUAL", 540, 420, YEL, OL, 42); return c

def sc_tampoco(T):
    t0 = S("G02") - .15; ta = t_("G02", "tampoco") - .1; c = mesa(T, (50, 42, 62))
    hoja_diario(c, 540, 900, 900, 1020, -1.5, 5, True, dias="Día 40", sz=70)
    if T > ta: stamp(c, T, ta + .05, "TAMPOCO", 540, 1180, ROJO, -7, 120)
    return c

def sc_cal(T):
    t0 = S("G03") - .15; c = mesa(T, (44, 38, 58)); u = calendario(c, T, t0 + .1, 540, 880, 1.7)
    etiqueta(c, T, t0 + .1, "40 DÍAS", 540, 380, YEL, OL, 48)
    return c

def sc_cal2(T):
    t0 = t_("G03", "Cuarenta", 2) - .1; c = mesa(T, (40, 32, 52)); calendario(c, T, -9, 540, 880, 1.0)
    z = 1 + .2 * clamp((T - t0) / 1.2)
    big = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    text(d, (540, 900), "40", 520 * z, ROJO, stroke=14)
    c.alpha_composite(big); sombra(c, 90, (10, 6, 20)); return c

def sc_cara(T):
    t0 = S("G04") - .15
    c = cuarto(T, t0, 1.2, 1.3, .62, .42, 2)
    ch(c, "nina", 540, 1030, 1.15, T, "G04", "tiembla", look=(.0, .4), mano_d=(150, 620), grip_d=.4)
    brazo_mama(c, 760, 1380, .85, T, .15); sombra(c, 50, (20, 16, 50)); return c

def sc_siete(T):
    t0 = S("G05") - .15
    c = cls(T, t0, 1.0, 1.1, .5, .55, 3)
    siluetas(c, T, 1210, None, (60, 66, 90), 3, .55, 380)
    ch(c, "nina", 360, 1060, .72, T, None, "serio", look=(-.2, .3), mano_d=(150, 500), grip_d=.2)
    etiqueta(c, T, t0 + .1, "7 AÑOS", 540, 420, YEL, OL, 56)
    return c

def sc_aparte(T):
    t0 = t_("G05", "cole") - .1
    c = cls(T, t0, 1.1, 1.2, .5, .5, 2)
    siluetas(c, T, 1160, None, (28, 30, 56), 4, .7, -200)
    ch(c, "nina", 790, 1000, .8, T, None, "triste", look=(-.6, .1), mano_d=(150, 520), grip_d=.2)
    for i, (x, tx) in enumerate(((220, "¡jaja!"), (500, "¿vamos?"))): burbuja(c, x, 640 + i * 30, tx, T, t0 + .15 + .25 * i, (0, 60), 38)
    burbuja(c, 800, 600, "...", T, t0 + .7, (0, 70), 60, (240, 240, 250))
    return c

def sc_escribe(T):
    t0 = t_("G05", "Lo") - .1; c = mesa(T, (66, 56, 76))
    nota_papel(c, 540, 960, 820, 640, 1, ["Hola, me llamo", "                   ", "¿jugamos?"], INK, 74, clamp((T - t0 - .2) / 1.4))
    tip = (540, 960); mano_escribe(c, 700, 1180, 1.0, T, shake=1.5, quien="nina")
    etiqueta(c, T, t0 + .2, "LO ESCRIBE TODO", 540, 420, YEL, OL, 44); return c

def sc_maestra(T):
    t0 = S("G06") - .15; c = cls(T, t0, 1.15, 1.3, .35, .5, 2)
    ch(c, "maestra", 600, 1060, 1.0, T, None, "feliz", look=(.1, .1), mano_d=(-150, 520), grip_d=.1)
    brazo_mama(c, 220, 1400, .8, T, .3); tinte(c, (20, 24, 60), 40)
    etiqueta(c, T, t0 + .2, "HABLAS CON LA MAESTRA", 540, 420, YEL, OL, 38); return c

def sc_maestra2(T):
    t0 = t_("G06", "maestra") - .05; c = cls(T, t0, 1.4, 1.55, .62, .45, 2)
    ch(c, "maestra", 620, 1090, 1.3, T, None, "duda", look=(-.3, .1), rot=-3)
    brazo_mama(c, 220, 1500, .8, T, .6); tinte(c, (20, 24, 60), 50); return c

def sc_timida(T):
    t0 = t_("G06", "tímida") - .2; c = cls(T, t0, 1.2, 1.32, .4, .5, 2)
    ch(c, "maestra", 540, 1100, 1.1, T, None, "feliz", look=(.0, .0), brow_l=(.5, .4), brow_r=(.5, .4))
    burbuja(c, 540, 600, "ES TÍMIDA,\nYA SE LE PASARÁ", T, t0, (0, 100), 62, w=860)
    brazo_mama(c, 160, 1500, .8, T, .9); return c

def sc_cama(T):
    t0 = S("G07") - .15; c = cuarto(T, t0, 1.25, 1.35, .6, .5, 3)
    ch(c, "nina", 600, 1060, 1.0, T, "G07", "triste", look=(.0, .4), rot=-4)
    brazo_mama(c, 220, 1520, .7, T, .1); sombra(c, 55, (16, 12, 50)); return c

def sc_nota(T):
    t0 = t_("G07", "nota") - .1; c = mesa(T, (60, 52, 76)); u = clamp((T - t0 - .1) / 1.3)
    nota_papel(c, 540, 1000, 800, 620, -3, ["¿Quieres ser", "mi amiga?"], INK, 100, u, True)
    mano_escribe(c, 760, 1260, 1.0, T, shake=1.5, quien="nina") if u < 1 else None
    etiqueta(c, T, t0 + .2, "UNA NOTITA", 540, 420, YEL, OL, 46); return c

def sc_amiga(T):
    t0 = t_("G07", "amiga") - .25; c = mesa(T, (52, 44, 70)); z = 1 + .12 * clamp((T - t0) / 1.2)
    nota_papel(c, 540, 960, 840 * z, 640 * z, -3, ["¿Quieres ser", "mi amiga?"], INK, int(104 * z), 1.0, True)
    d = ImageDraw.Draw(c)
    for i in range(6):
        u = clamp((T - t0 - i * .08) / .9)
        if 0 < u < 1: hojitas(c, T, t0 + i * .08, 540, 960, 4, 360)
    return c

def sc_coge(T):
    t0 = S("G08") - .15; c = cls(T, t0, 1.05, 1.15, .45, .55, 2)
    ch(c, "nina", 340, 1060, .85, T, None, "o", look=(.5, .0), mano_d=(150, 520), grip_d=.2)
    k = ease((T - t0) / .35); x = 1200 - 520 * k
    d = ImageDraw.Draw(c)
    nota_papel(c, 640 + (1 - k) * 420, 1110, 380, 290, 8, ["¿Quieres ser", "mi amiga?"], INK, 46, 1.0, True)
    ch(c, "otra", 800, 940, .8, T, None, "feliz", look=(-.5, .2), rot=6)
    return c

def sc_lee(T):
    t0 = t_("G08", "leyó") - .15; c = cls(T, t0, 1.1, 1.25, .5, .5, 2)
    ch(c, "otra", 540, 1080, 1.05, T, None, "risa", look=(.0, .0))
    nota_papel(c, 540, 1340, 520, 330, -4, ["¿Quieres ser", "mi amiga?"], INK, 62, 1.0, True)
    burbuja(c, 760, 600, "¡MIRAD!", T, t0 + .1, (-60, 110), 66, (255, 236, 150)); return c

def sc_risas(T):
    t0 = t_("G08", "Y") - .1; c = cls(T, t0, 1.0, 1.06, .5, .55, 2); tinte(c, (60, 20, 40), 40)
    siluetas(c, T, 900, t0 + .15, (20, 20, 44), 7, 1.0, 0); siluetas(c, T, 1260, t0 + .3, (16, 16, 36), 5, 1.15, 40)
    for i, (x, y, tx) in enumerate(((220, 560, "JAJAJA"), (820, 620, "JA JA"), (520, 500, "¡BEBÉ!"))): burbuja(c, x, y, tx, T, t0 + .2 + .22 * i, (0, 70), 54, (255, 255, 255))
    return c

def sc_llora(T):
    t0 = S("G09") - .15; c = cuarto(T, t0, 1.3, 1.45, .6, .42, 2)
    ch(c, "nina", 540, 1040, 1.25, T, "G09", "llora", look=(.0, .6), lagrimas=1.0)
    brazo_mama(c, 800, 1460, .8, T, .1); sombra(c, 60, (16, 12, 50)); return c

def sc_bebe(T):
    t0 = t_("G09", "bebé") - .15; c = mesa(T, (58, 48, 72))
    nota_papel(c, 540, 960, 820, 560, 3, ["Hola, ¿jugamos?"], INK, 78, 1.0, True)
    d = ImageDraw.Draw(c)
    u = clamp((T - t0) / .35); f = font(F_HAND, 190)
    if u > 0: d.text((540, 960 + 10), "BEBÉ", font=f, fill=(226, 40, 60), anchor="mm", stroke_width=4, stroke_fill=(120, 10, 20))
    if u > 0: d.line((190, 1180, 190 + 660 * u, 740), fill=(226, 40, 60), width=14)
    return c

def sc_puño(T):
    t0 = S("G10") - .15; c = Image.new("RGBA", (W, H), (60, 8, 16, 255))
    r = 300 + 40 * math.sin(T * 6); gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((540 - r, 900 - r, 540 + r, 900 + r), fill=(255, 50, 60, 130))
    c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(80)))
    brazo_mama(c, 560 + 5 * math.sin(T * 45), 880 + 4 * math.cos(T * 41), 1.5, T, 1.0)
    etiqueta(c, T, t0 + .3, "TE HIERVE LA SANGRE", 540, 440, ROJO, WHITE, 46)
    return c

def sc_reloj(T):
    t0 = t_("G10", "Quieres") - .1; c = Image.new("RGBA", (W, H), (36, 10, 22, 255)); d = ImageDraw.Draw(c)
    cx, cy, r = 540, 920, 330; pul = 1 + .03 * math.sin(T * 14)
    d.ellipse((cx - r * pul, cy - r * pul, cx + r * pul, cy + r * pul), fill=(250, 244, 232), outline=OL, width=12)
    for k in range(12):
        a = k * PI_ / 6; d.line((cx + .86 * r * math.sin(a), cy - .86 * r * math.cos(a), cx + .96 * r * math.sin(a), cy - .96 * r * math.cos(a)), fill=OL, width=10)
    d.line((cx, cy, cx + r * .5 * math.sin(math.radians(240)), cy - r * .5 * math.cos(math.radians(240))), fill=OL, width=20); d.line((cx, cy, cx, cy - r * .78), fill=ROJO, width=12)
    d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=OL)
    etiqueta(c, T, t0 + .1, "MAÑANA · 8:00 · A GRITAR", 540, 520, ROJO, WHITE, 46)
    stamp(c, T, t0 + .5, "¡YA!", 790, 1300, ROJO, -10, 110); return c

def sc_noveas(T):
    t0 = S("G11") - .15; c = cuarto(T, t0, 1.35, 1.5, .55, .45, 2)
    ch(c, "nina", 540, 1040, 1.25, T, "G11", "tiembla", look=(.0, .7), mano_d=(260, 700), grip_d=.9)
    brazo_mama(c, 640, 1420, .9, T, .1); sombra(c, 55, (14, 10, 46)); return c

def sc_peor(T):
    t0 = t_("G11", "Si") - .2; c = Image.new("RGBA", (W, H), (20, 18, 40, 255))
    d = ImageDraw.Draw(c); text(d, (540 + 6 * math.sin(T * 50), 900), "PEOR", 360, ROJO, stroke=14)
    ch(c, "nina", 540, 1260, .6, T, "G11", "llora", look=(.0, .7), lagrimas=1.0)
    ruido(c, 22, int(T * 24)); return c

def sc_escribe_noche(T):
    t0 = S("G12") - .15; c = cuarto(T, t0, 1.15, 1.3, .35, .5, 2)
    ch(c, "nina", 420, 1080, .8, T, None, "triste", look=(.5, .6), rot=6)
    d = ImageDraw.Draw(c); d.rounded_rectangle((60, 1430, 700, 1500), 14, fill=(236, 230, 214), outline=OL, width=5)
    mano_escribe(c, 520, 1380, .7, T, shake=1.2, quien="nina"); tinte(c, (10, 10, 40), 50)
    etiqueta(c, T, t0 + .2, "ESA NOCHE", 540, 420, YEL, OL, 46); return c

def sc_almohada(T):
    t0 = t_("G12", "Y") - .1; c = cuarto(T, t0, 1.5, 1.6, .75, .72, 2); d = ImageDraw.Draw(c)
    d.rounded_rectangle((120, 880, 960, 1280), 60, fill=(246, 240, 248), outline=OL, width=7)
    k = ease((T - t0) / .5)
    nota_papel(c, 540, 1000 - 220 * (1 - k), 520, 340, -5 + 10 * (1 - k), ["Mamá,", "léeme…"], INK, 74, 1.0, False)
    brazo_mama(c, 880, 1580 - 120 * k, .7, T, .1); tinte(c, (10, 10, 40), 60); return c

def sc_silencio(T):
    t0 = E("G12") + .15; c = cuarto(T, t0, 1.6, 1.9, .75, .72, 3); d = ImageDraw.Draw(c)
    d.rounded_rectangle((120, 880, 960, 1280), 60, fill=(246, 240, 248), outline=OL, width=7)
    nota_papel(c, 540, 1000, 520, 340, -5, ["Mamá,", "léeme…"], INK, 74, 1.0, False)
    tinte(c, (0, 0, 0), int(40 + 130 * clamp((T - t0) / (S("G13") - .5 - t0)))); return c

def sc_intruso(T):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(c)
    f = font(F_HAND, 330)
    for dx, col in ((-12, (0, 255, 230)), (12, ROJO), (0, (255, 255, 255))): d.text((540 + dx, 900), "NO\nHABLES", font=f, fill=col, anchor="mm", align="center")
    ruido(c, 70, int(T * 60)); return glitch(c, T, .45, 3)

def sc_nota_final(T):
    t0 = S("G13") - .3; c = mesa(T, (22, 20, 34)); u = clamp((T - S("G13") - .1) / 2.6)
    z = 1 + .12 * clamp((T - t0) / 3.5)
    nota_papel(c, 540, 930, 900 * z, 820 * z, 2, ["Mamá,", "si no hablo,", "no me pueden", "hacer daño."], INK, int(100 * z), u, False)
    tinte(c, (0, 0, 0), 60); return c

def _cara_lado(k):
    if k == "A":
        im = cls(0, 0, 1.2, 1.2, .5, .5, 1); tinte(im, (170, 20, 40), 90)
        brazo_mama(im, 520, 1000, 1.2, 0, 1.0)
    else:
        im = cuarto(0, 0, 1.3, 1.3, .6, .45, 1); tinte(im, (20, 40, 100), 70)
        ch(im, "nina", 540, 980, 1.0, 0, None, "triste", look=(.0, .4))
    return im
_FC = {}
def lado(k):
    if k not in _FC: _FC[k] = _cara_lado(k)
    return _FC[k]

def _card(d, y, t1, t2, t3, col, k, hi):
    if k <= 0: return
    x0, x1, y1 = 90, 990, y + 470 * k
    d.rounded_rectangle((x0, y, x1, y1), 44, fill=col + (236,), outline=WHITE, width=9 if hi else 5)
    if k > .6:
        for i, l in enumerate(t1.split("\n")): text(d, (540, y + 90 + i * 84), l, 74 * (1.06 if hi else 1.0), WHITE, stroke=8)
        text(d, (540, y + 280), t2, 36, (230, 255, 210), "mm", F_UI, stroke=6)
        text(d, (540, y + 340), t3, 36, (255, 220, 200), "mm", F_UI, stroke=6)

def sc_final(T):
    s0 = S("G14") - .3; ta, tb = t_("G14", "plantarles") - .5, t_("G14", "tiempo") - .5
    hiA = ta <= T < tb; hiB = T >= tb
    u = ease((T - s0) / .4); c = Image.new("RGBA", (W, H), (10, 10, 20, 255))
    A_, B_ = lado("A"), lado("B")
    mk = Image.new("L", (W, H), 0); ImageDraw.Draw(mk).rectangle((0, 0, W, int(H * .5)), fill=255)
    c.paste(A_ if not hiB else Image.blend(A_, Image.new("RGBA", (W, H), (0, 0, 0, 255)), .5), (0, int(-300 * (1 - u))))
    low = B_ if not hiA else Image.blend(B_, Image.new("RGBA", (W, H), (0, 0, 0, 255)), .5)
    c.paste(low.crop((0, int(H * .5), W, H)), (0, int(H * .5 + 300 * (1 - u))))
    d = ImageDraw.Draw(c)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    text(od, (540, 400), "¿QUÉ HARÍAS TÚ?", 100 * max(popscale(T, s0, .4), .01), YEL, stroke=9)
    _card(od, 470, "VOY AL COLE\nA PLANTARLES CARA", "+ Ella ve que la defiendes", "- Puede ser peor", ROJO, popscale(T, ta, .35), hiA)
    _card(od, 1000, "LE DOY TIEMPO\nY ESPERO", "+ Ella decide cuándo", "- Siguen los días en silencio", (40, 110, 170), popscale(T, tb, .35), hiB)
    c.alpha_composite(ov)
    if u > .8:
        d = ImageDraw.Draw(c); jx = 8 * math.sin(T * 40)
        d.ellipse((540 - 62 + jx, 945 - 62, 540 + 62 + jx, 945 + 62), fill=WHITE, outline=OL, width=6); text(d, (540 + jx, 948), "VS", 66, ROJO, stroke=0)
    return c

# ------------------------------------------------------------------ montaje
SCENES = [
    (0, sc_hook),                                       # 0
    (t_("G01", "Y") - .1, sc_paginas),                  # 1
    (S("G02") - .15, sc_pagina_cerca),                  # 2
    (t_("G02", "dice") - .1, sc_dedo),
    (t_("G02", "tampoco") - .1, sc_tampoco),            # 3
    (S("G03") - .15, sc_cal),                           # 4
    (t_("G03", "Cuarenta", 2) - .1, sc_cal2),           # 5
    (S("G04") - .15, sc_cara),                          # 6
    (S("G05") - .15, sc_siete),                         # 7
    (t_("G05", "cole") - .1, sc_aparte),                # 8
    (t_("G05", "Lo") - .1, sc_escribe),                 # 9
    (S("G06") - .15, sc_maestra),                       # 10
    (t_("G06", "maestra") - .05, sc_maestra2),
    (t_("G06", "tímida") - .2, sc_timida),              # 11
    (S("G07") - .15, sc_cama),                          # 12
    (t_("G07", "nota") - .1, sc_nota),                  # 13
    (t_("G07", "fuera") - .1, sc_amiga),               # 14
    (S("G08") - .15, sc_coge),                          # 15
    (t_("G08", "leyó") - .15, sc_lee),                  # 16
    (t_("G08", "Y") - .1, sc_risas),                    # 17
    (S("G09") - .15, sc_llora),                         # 18
    (t_("G09", "bebé") - .15, sc_bebe),                 # 19
    (S("G10") - .15, sc_puño),                          # 20
    (t_("G10", "Quieres") - .1, sc_reloj),              # 21
    (S("G11") - .15, sc_noveas),                        # 22
    (t_("G11", "Si") - .2, sc_peor),                    # 23
    (S("G12") - .15, sc_escribe_noche),                 # 24
    (t_("G12", "Y") - .1, sc_almohada),                 # 25
    (E("G12") + .15, sc_silencio),                      # 26
    (S("G13") - .38, sc_intruso),                       # 27
    (S("G13") - .18, sc_nota_final),                    # 28
    (S("G14") - .3, sc_final),                          # 29
]
NOTRANS = {i for i, (t, f) in enumerate(SCENES) if f in (sc_intruso, sc_nota_final, sc_silencio)}
IMPACTS = [S("G03"), S("G10"), S("G13"), t_("G08", "todos"), S("G14")]
G1 = t_("G03", "Cuarenta", 2) - .08; G1D = .55                       # glitch 1: pantalla rota en «cuarenta días»
G2 = t_("G08", "todos"); G2D = .75                                    # glitch 2: congelado + RGB en «se rieron todos»
G3 = t_("G02", "hablaron") + .05; G3D = .13                           # microfallo: texto de la frase
DIAS_T[0] = S("G03"); DIAS_T[1] = t_("G03", "días") + .1

def core(T):
    idx = max(i for i, (t, f) in enumerate(SCENES) if T >= t)
    t0, fn = SCENES[idx]
    c = fn(T)
    u = (T - t0) / .22
    if idx > 0 and u < 1 and idx not in NOTRANS:   # whip-pan
        e = ease(u); prev = SCENES[idx - 1][1](T); k = int(2 + 22 * math.sin(PI_ * u))
        cv = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        cv.alpha_composite(R.hblur(prev, k), (int(-W * e), 0)); cv.alpha_composite(R.hblur(c, k), (int(W * (1 - e)), 0)); c = cv
    punch = sum(.03 * math.exp(-(T - ch_[0]) * 9) for ch_ in R.CH if 0 <= T - ch_[0] < .5)
    zz = 1 + punch + .02 * ((T - t0) / 6 % 1)
    if zz > 1.002:
        cc = c.resize((int(W * zz), int(H * zz)), Image.BILINEAR)
        ox = (cc.width - W) / 2 + 6 * math.sin(T * .7); oy = (cc.height - H) / 2 + 5 * math.cos(T * .5)
        c = cc.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
    if idx > 0 and 0 <= T - t0 < .16 and idx not in NOTRANS:
        c.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(90 * (1 - (T - t0) / .16)))))
    amp = sum(14 * math.exp(-(T - ti) * 7) for ti in IMPACTS if 0 <= T - ti < .7)
    if amp > .6:
        cc = c.resize((int(W * 1.04), int(H * 1.04)), Image.BILINEAR)
        ox = (cc.width - W) / 2 + amp * math.sin(T * 95); oy = (cc.height - H) / 2 + amp * math.cos(T * 71)
        c = cc.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
    if idx not in NOTRANS:
        c.alpha_composite(R.VIG); c.alpha_composite(R.grains()[int(T * 24) % 4])
        draw_hud(c, T)
        if T < S("G14") + .2: R.draw_caption(c, T)
    return c

def frame(T):
    Tr = T
    if G2 <= T < G2 + G2D: T = G2                      # glitch 2: la imagen se queda congelada
    c = core(T)
    if G1 <= Tr < G1 + G1D:                            # glitch 1: la pantalla se rompe
        c = glitch(c, Tr, 1.4 if Tr < G1 + .3 else .7, 1)
        d = ImageDraw.Draw(c)
        if int(Tr * 12) % 2 == 0:
            d.rectangle((70, 760, 1010, 900), fill=(8, 8, 14, 235), outline=(255, 40, 70), width=6)
            d.text((540, 830), "ERROR · VOZ NO ENCONTRADA", font=font(F_BAL, 50), fill=(255, 60, 90), anchor="mm")
    elif G2 <= Tr < G2 + G2D:
        c = glitch(c, Tr, .9 + .3 * math.sin(Tr * 30), 2); d = ImageDraw.Draw(c)
        for dx, col in ((-9, (0, 255, 230)), (9, (255, 40, 80)), (0, (255, 255, 255))):
            if int(Tr * 18) % 3 != 2: d.text((540 + dx, 760), "BEBÉ", font=font(F_HAND, 270), fill=col, anchor="mm")
    elif G3 <= Tr < G3 + G3D:
        c = glitch(c, Tr, .45, 4)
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
