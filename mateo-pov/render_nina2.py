"""Serie «La niña que escribía en vez de hablar» · Parte 2. Uso: render_nina1.py still t.. | scenes [i..] | info"""
import os, sys, math, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_nina2"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_nina2")
sys.path.insert(0, HERE); sys.path.append(os.path.join(HERE, "..", "taller-pov"))
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import actores_r as A

R.LAY = os.path.join(HERE, "layers"); R.layer.cache_clear(); R.scaled.cache_clear()
TMP = os.path.join(HERE, "tmp_nina2"); os.makedirs(TMP, exist_ok=True)
W, H, FPS = R.W, R.H, R.FPS
put, bg, text, panel, stamp, etiqueta = R.put, R.bg, R.text, R.panel, R.stamp, R.etiqueta
ease, clamp, popscale, back, font = R.ease, R.clamp, R.popscale, R.back, R.font
F_ANTON, F_UI = R.F_ANTON, R.F_UI
YEL, WHITE, OL = R.YEL, R.WHITE, R.OL
ROSA = (240, 90, 110); VERDE = (70, 190, 130); AZ = (90, 140, 230); ROJO = (226, 60, 70)
NAVY = (30, 30, 52); PI_ = math.pi
F_ESC = os.path.join(HERE, "fonts", "Andika-Bold.ttf"); F_BAL = os.path.join(HERE, "fonts", "Baloo2-ExtraBold.ttf"); F_HAND = os.path.join(HERE, "fonts", "Caveat.ttf")
INK = (40, 50, 140)

R.GAP.update({"G02": .4, "G03": .5, "G04": .55, "G05": .4, "G06": .4, "G07": .45, "G08": .35, "G09": 1.15, "G10": .6, "G11": .55, "G12": .45, "G13": .6, "G14": .55})
R.TL, R.TOTAL = R.timeline()
R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}
R.CH = R.chunks(); TL = R.TL
R.TOTAL = math.ceil(R.TL["G14"][1] + 3.2); TOTAL = R.TOTAL      # segundos enteros
S, E, WT = R.S, R.E, R.WT
R.NOMBRE = {"H": "TU HIJA", "M": "LA MAESTRA", "O": "LA NIÑA"}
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


# ------------------------------------------------------------------ Parte 2: fondos, notas con «NO», barra nueva
def mesa_m(T, t0, z0=1.0, z1=1.08, fx=.5, fy=.5, dur=3): return base("bg_mesa_maestra", T, t0, z0, z1, fx, fy, dur)
def pasillo(T, t0, z0=1.0, z1=1.08, fx=.5, fy=.5, dur=3): return base("bg_pasillo_nina", T, t0, z0, z1, fx, fy, dur)
def coche(T, t0, z0=1.0, z1=1.08, fx=.5, fy=.5, dur=3): return base("bg_coche_nina", T, t0, z0, z1, fx, fy, dur)
def madera(T, col=(112, 78, 52)):
    c = Image.new("RGBA", (W, H), col + (255,)); d = ImageDraw.Draw(c)
    for k in range(0, W, 120): d.line((k, 0, k + 30, H), fill=tuple(int(v * .88) for v in col), width=5)
    return c

NOTAS = [["¿Puedo", "jugar?"], ["¿Jugamos", "al pilla?"], ["¿Juegas", "conmigo?"], ["¿Me dejas", "tu goma?"], ["¿Saltamos", "a la comba?"],
         ["¿Puedo", "sentarme?"], ["¿Somos", "amigas?"], ["¿Me", "esperas?"]]
COLN = [(255, 244, 200), (226, 240, 255), (255, 228, 236), (232, 250, 222)]

def nota_no(c, cx, cy, w, h, rot, i, k_no=1.0, sz=None):
    """Una nota suya con un «NO» rojo encima (k_no = 0..1 cuánto se ha escrito el NO)."""
    sz = sz or int(h * .22); im = Image.new("RGBA", (int(w) + 200, int(h) + 200), (0, 0, 0, 0))
    nota_papel(im, im.width / 2, im.height / 2, w, h, 0, NOTAS[i % len(NOTAS)], INK, sz, 1.0, False, COLN[i % 4])
    if k_no > 0:
        d = ImageDraw.Draw(im); f = font(F_HAND, int(h * .78)); k = min(1.0, k_no)
        layer = Image.new("RGBA", im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
        ld.text((im.width / 2, im.height / 2 + h * .04), "NO", font=f, fill=(222, 30, 44, 235), anchor="mm", stroke_width=max(2, int(h * .01)), stroke_fill=(150, 10, 20))
        if k < 1:
            m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rectangle((0, 0, int(im.width * (.15 + .85 * k)), im.height), fill=255)
            layer.putalpha(Image.composite(layer.getchannel("A"), Image.new("L", im.size, 0), m))
        im.alpha_composite(layer)
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def spinner(c, T, cx=540, cy=900, r=70):
    d = ImageDraw.Draw(c)
    for k in range(12):
        a = k * PI_ / 6 + int(T * 12) * PI_ / 6; al = int(60 + 195 * (k / 11))
        x0, y0 = cx + r * .55 * math.cos(a), cy + r * .55 * math.sin(a); x1, y1 = cx + r * math.cos(a), cy + r * math.sin(a)
        d.line((x0, y0, x1, y1), fill=(255, 255, 255, al), width=14)

CX0, CY0, CX1, CY1 = 40, 150, 1040, 322
def barra2():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((CX0, CY0 + 8, CX1, CY1 + 10), 30, fill=(0, 0, 0, 130))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((CX0, CY0, CX1, CY1), 30, fill=(250, 246, 236, 246), outline=ROJO, width=5)
    for k in range(3): d.line((CX0 + 20, CY0 + 92 + k * 26, CX1 - 20, CY0 + 92 + k * 26), fill=(200, 212, 236), width=2)
    d.line((CX0 + 70, CY0 + 6, CX0 + 70, CY1 - 6), fill=(236, 130, 140), width=3)
    return im
_BB2 = barra2()
def draw_hud(c, T):
    if T >= S("G14") - .3: return
    if T < .3:
        k = ease(T / .3); c.alpha_composite(_BB2.crop((0, 0, W, 360)), (0, int(-360 * (1 - k)))); return
    c.alpha_composite(_BB2); d = ImageDraw.Draw(c)
    y1 = CY0 + 44
    d.rounded_rectangle((CX0 + 90, y1 - 26, CX0 + 240, y1 + 26), 14, fill=ROJO)
    d.text((CX0 + 165, y1 + 2), "PARTE 2", font=font(F_BAL, 30), fill=WHITE, anchor="mm")
    d.text((CX0 + 262, y1 + 4), "LA NIÑA QUE ESCRIBÍA", font=font(F_BAL, 36), fill=NAVY, anchor="lm")
    y2 = CY0 + 126
    n = int(round(20 * ease(clamp((T - t_("G01", "veinte") + .1) / 1.2))))
    d.text((CX0 + 90, y2 - 22), "NOTAS CON «NO»", font=font(F_BAL, 19), fill=(120, 110, 130), anchor="lm")
    d.text((CX0 + 90, y2 + 16), f"{n}/20", font=font(F_BAL, 50), fill=ROJO if n >= 20 else NAVY, anchor="lm")
    d.text((CX0 + 380, y2 - 22), "DÍAS EN SILENCIO", font=font(F_BAL, 19), fill=(120, 110, 130), anchor="lm")
    d.text((CX0 + 380, y2 + 16), "41", font=font(F_BAL, 50), fill=NAVY, anchor="lm")
    conf = 1.0 - .9 * ease(clamp((T - S("G06")) / 2.5)) - .1 * ease(clamp((T - t_("G09", "maestra")) / .6))
    d.text((CX0 + 640, y2 - 22), "CONFÍAS EN LA MAESTRA", font=font(F_BAL, 19), fill=(120, 110, 130), anchor="lm")
    bx0, bw = CX0 + 640, 310
    d.rounded_rectangle((bx0, y2 - 2, bx0 + bw, y2 + 34), 18, fill=(222, 216, 226))
    if conf > .02: d.rounded_rectangle((bx0, y2 - 2, bx0 + max(30, bw * conf), y2 + 34), 18, fill=VERDE if conf > .5 else ROJO)

# ------------------------------------------------------------------ escenas
def sc_hook(T):
    """Primer segundo: la tapa del pupitre se abre y salen notas volando hacia ti."""
    c = madera(T, (96, 66, 46)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((90, 520, 990, 1500), 30, fill=(58, 38, 28), outline=OL, width=10)       # hueco del pupitre
    d.rounded_rectangle((130, 560, 950, 1460), 22, fill=(44, 30, 24))
    for i in range(7): nota_no(c, 300 + (i % 3) * 240, 760 + (i // 3) * 240, 300, 220, -14 + i * 9, i, 1.0)
    k = ease(clamp(T / .45))                                                                    # la tapa sube y se va
    lid_h = 980 * (1 - k); y0 = 520 - 260 * k
    if lid_h > 4:
        d.polygon([(90 - 40 * k, y0), (990 + 40 * k, y0), (990, y0 + lid_h), (90, y0 + lid_h)], fill=(176, 126, 84), outline=OL)
        d.line((140, y0 + lid_h * .5, 940, y0 + lid_h * .5), fill=(150, 104, 70), width=6)
    for i in range(10):                                                                         # notas que saltan a cámara
        u = clamp((T - .3 - i * .05) / .9)
        if u <= 0: continue
        a = i * 2.4; r = 520 * ease(u); s = .5 + 1.1 * u
        nota_no(c, 540 + r * math.cos(a), 1000 + r * math.sin(a) * .9, 300 * s, 220 * s, (i * 37 % 60) - 30 + 200 * u * (1 if i % 2 else -1), i, 1.0)
    brazo_mama(c, 920, 1500 - 300 * k, .8, T, .3)
    return c

def sc_veinte(T):
    t0 = t_("G01", "veinte") - .1; c = madera(T, (90, 62, 44))
    for i in range(20):
        u = clamp((T - t0 - i * .04) / .25)
        if u <= 0: continue
        col, row = i % 4, i // 4
        nota_no(c, 170 + col * 250, 560 + row * 220 - 60 * (1 - u), 220, 160, (i * 29 % 24) - 12, i, 0)
    n = min(20, int((T - t0) / .04) + 1)
    d = ImageDraw.Draw(c); text(d, (540, 420), f"{n}", 150 * (1 + .04 * math.sin(T * 20)), YEL, stroke=14)
    return c

def sc_todas(T):
    t0 = t_("G01", "Todas") - .1; c = madera(T, (80, 54, 40)); z = 1 + .3 * clamp((T - t0) / 1.6)
    for i in range(4, -1, -1): nota_no(c, 540 + i * 26, 980 + i * 18, 640 * z, 460 * z, -4 + i * 3, i + 3, 0)
    d = ImageDraw.Draw(c); text(d, (540 + 4 * math.sin(T * 30), 1500), "¿LA MISMA RESPUESTA?", 66, WHITE, stroke=9)
    return c

def sc_no(T):
    t0 = S("G02") - .1; c = madera(T, (70, 44, 34)); tn = t_("G02", "enorme") - .45
    z = 1.05 + .1 * clamp((T - t0) / 1.5)
    nota_no(c, 540, 960, 820 * z, 600 * z, -3, 0, clamp((T - tn) / .3), int(110 * z))
    etiqueta(c, T, tn + .3, "EN ROJO · ENCIMA DE CADA UNA", 540, 440, ROJO, WHITE, 40)
    return c

def sc_grid(T):
    t0 = t_("G02", "Escrito") - .1; c = madera(T, (64, 40, 30))
    for i in range(20):
        col, row = i % 4, i // 4
        nota_no(c, 170 + col * 250, 520 + row * 230, 220, 170, (i * 29 % 24) - 12, i, clamp((T - t0 - i * .06) / .18), 40)
    return c

def sc_h_cuarto(T):
    t0 = S("G03") - .15; c = cuarto(T, t0, 1.25, 1.38, .45, .45, 2.5)
    ch(c, "nina", 540, 1040, 1.15, T, "G03", "triste", look=(.1, .5), mano_d=(150, 600), grip_d=.4)
    nota_no(c, 690, 1380, 300, 220, 8, 1, 1.0, 46)
    brazo_mama(c, 200, 1520, .8, T, .1); sombra(c, 50, (16, 12, 50)); return c

def sc_recuerdo(T):
    t0 = t_("G03", "preguntar") - .1; c = pasillo(T, t0, 1.0, 1.1, .5, .6, 3)
    siluetas(c, T, 1180, None, (40, 60, 70), 4, .75, 220 * math.sin((T - t0) * .8) + 200)
    ch(c, "nina", 300, 1120, .75, T, None, "duda", look=(.6, .1), mano_d=(170, 380), grip_d=.6)
    nota_papel(c, 470, 1150, 230, 170, 6, ["¿Puedo", "jugar?"], INK, 40, 1.0, False, COLN[2])
    tinte(c, (60, 40, 90), 50); etiqueta(c, T, t0 + .1, "SOLO QUERÍA JUGAR", 540, 440, YEL, OL, 44); return c

def sc_voto(T):
    t0 = S("G04") - .15; c = Image.new("RGBA", (W, H), (26, 22, 40, 255)); d = ImageDraw.Draw(c)
    for i, (txt, col, win) in enumerate((("VOY AL COLE YA", ROJO, True), ("LE DOY TIEMPO", (40, 110, 170), False))):
        k = popscale(T, t0 + .1 + i * .15, .3); y = 760 + i * 300
        if k <= 0: continue
        d.rounded_rectangle((540 - 430 * k, y - 110 * k, 540 + 430 * k, y + 110 * k), 36, fill=col if win else (70, 70, 90), outline=WHITE, width=8 if win else 3)
        text(d, (540, y), txt, 78 * k, WHITE, stroke=8)
    text(d, (540, 480), "VOTASTEIS:", 90 * max(.01, popscale(T, t0, .3)), YEL, stroke=9)
    if T > t0 + .6: stamp(c, T, t0 + .6, "GANÓ", 800, 640, YEL, -12, 110)
    return c

def sc_camina(T):
    t0 = t_("G04", "fuiste") - .1; u = clamp((T - t0) / 1.6)
    c = pasillo(T, t0, 1.0 + .35 * u, 1.0 + .35 * u, .5, .42, 1); bob = 18 * math.sin((T - t0) * 11)
    brazo_mama(c, 860, 1500 + bob, .85, T, .8)
    for i in range(4): nota_no(c, 760 + i * 12, 1290 + bob + i * 6, 220, 160, -20 + i * 8, i, 1.0, 34)
    return c

def sc_fajo(T):
    t0 = t_("G04", "notas") - .1; c = madera(T, (60, 44, 40)); z = 1 + .15 * clamp((T - t0) / 1.4)
    for i in range(6, -1, -1): nota_no(c, 540 + i * 14 * z, 900 + i * 10 * z, 620 * z, 440 * z, -10 + i * 4, i, 1.0)
    brazo_mama(c, 640 + 6 * math.sin(T * 38), 1260, 1.1, T, 1.0)
    etiqueta(c, T, t0 + .1, "20 NOTAS EN LA MANO", 540, 420, YEL, OL, 44); return c

def sc_nimira(T):
    t0 = S("G05") - .15; c = mesa_m(T, t0, 1.0, 1.08, .5, .55, 2)
    ch(c, "maestra", 400, 1020, .9, T, None, "neutral", look=(-.8, -.2), rot=-6)
    for i in range(5): nota_no(c, 600 + i * 40, 1300 + (i % 2) * 20, 220, 160, -20 + i * 11, i, 1.0, 34)
    brazo_mama(c, 940, 1560, .8, T, .5)
    etiqueta(c, T, t0 + .1, "NI LAS MIRA", 540, 440, ROJO, WHITE, 50); return c

def sc_maestra_habla(T):
    t0 = S("G06") - .15; c = mesa_m(T, t0, 1.35, 1.48, .42, .5, 2)
    ch(c, "maestra", 520, 1080, 1.25, T, "G06", "feliz", look=(.0, .0), brow_l=(.5, .45), brow_r=(.5, .45), rot=4)
    tinte(c, (30, 30, 60), 30); return c

def sc_exagera(T):
    t0 = t_("G06", "exagera") - .15; c = mesa_m(T, t0, 1.2, 1.3, .4, .55, 2)
    ch(c, "maestra", 440, 1100, 1.05, T, "G06", "feliz", look=(.2, .0), brow_l=(.5, .5), brow_r=(.5, .5))
    burbuja(c, 520, 600, "SU HIJA\nEXAGERA UN POCO", T, t0, (-40, 100), 64, w=820)
    brazo_mama(c, 880 + 5 * math.sin(T * 44), 1520, .9, T, 1.0); return c

def sc_entra(T):
    t0 = S("G07") - .15; c = mesa_m(T, t0, 1.05, 1.12, .5, .55, 2); k = ease(clamp((T - t0 - .1) / .7))
    ch(c, "maestra", 330, 1050, .85, T, None, "neutral", look=(.6, .0))
    x = 1260 - 560 * k; bob = 22 * abs(math.sin((T - t0) * 12)) * (1 - k * .7)
    ch(c, "otra", x, 1110 - bob, .8, T, None, "feliz", look=(-.6, .0), rot=-8 * (1 - k))
    etiqueta(c, T, t0 + .2, "ENTRA CORRIENDO", 540, 440, YEL, OL, 46); return c

def sc_flash(T):
    t0 = t_("G07", "misma") - .1; c = cls(T, t0, 1.25, 1.4, .5, .5, 2)
    ch(c, "otra", 540, 1100, 1.0, T, None, "risa", look=(.0, .1), rot=-5)
    nota_papel(c, 560, 1380, 460, 300, 7, ["¿Quieres ser", "mi amiga?"], INK, 56, 1.0, True)
    a = np.array(c.convert("RGB")).astype("float32"); g = a.mean(axis=2, keepdims=True)
    a = (g * np.array([1.08, .92, .74]) * .9).clip(0, 255).astype("uint8"); c = Image.fromarray(a).convert("RGBA")
    ruido(c, 26, int(T * 20))
    stamp(c, T, t0 + .2, "ES ELLA", 540, 520, ROJO, -6, 120); return c

def sc_mama(T):
    t0 = S("G08") - .12; c = mesa_m(T, t0, 1.3, 1.45, .55, .5, 1.5)
    ch(c, "otra", 560, 1080, 1.2, T, "G08", "feliz", look=(-.3, .1), rot=-6 + 4 * math.sin(T * 9))
    burbuja(c, 600, 560, "¡MAMÁ!", T, t0 + .05, (-60, 110), 96, (255, 236, 150)); return c

def sc_foto(T):
    t0 = S("G09") - .1; u = clamp((T - t0) / 1.4)
    c = mesa_m(T, t0, 1.6 + 1.6 * ease(u), 1.6 + 1.6 * ease(u), .755, .565, 1)
    sombra(c, int(40 + 60 * u), (10, 8, 20)); return c

def sc_reveal(T):
    t0 = t_("G09", "es") - .05; c = mesa_m(T, t0, 1.15, 1.25, .45, .5, 2); tinte(c, (90, 10, 20), 50)
    ch(c, "maestra", 400, 1030, 1.0, T, None, "feliz", look=(.4, .2))
    ch(c, "otra", 700, 1140, .8, T, None, "risa", look=(-.4, .0), rot=-6)
    d = ImageDraw.Draw(c); hx, hy = 560, 700
    if T > t_("G09", "maestra") - .1: stamp(c, T, t_("G09", "maestra") - .1, "MADRE E HIJA", 540, 520, ROJO, -6, 96)
    return c

def sc_h_pasillo(T):
    t0 = S("G10") - .15; c = pasillo(T, t0, 1.3, 1.42, .3, .6, 2.5); tinte(c, (30, 20, 60), 60)
    ch(c, "nina", 420, 1100, 1.0, T, "G10", "tiembla", look=(.3, .5), mano_d=(150, 560), grip_d=.8)
    brazo_mama(c, 860, 1500, .8, T, .2); return c

def sc_h_cerca(T):
    t0 = t_("G10", "Por") - .1; c = pasillo(T, t0, 1.8, 1.95, .3, .55, 2); tinte(c, (20, 14, 50), 80)
    ch(c, "nina", 540, 1110, 1.45, T, "G10", "llora", look=(.0, .7), lagrimas=.7); return c

def sc_coche(T):
    t0 = S("G11") - .15; c = coche(T, t0, 1.05, 1.15, .5, .5, 3)
    ch(c, "nina", 420, 1120, .95, T, None, "triste", look=(.8, -.2), rot=8)
    etiqueta(c, T, t0 + .1, "NO DICE NADA", 540, 440, YEL, OL, 46); return c

def servilleta(c, cx, cy, s, rot, u, mancha=0.0):
    im = Image.new("RGBA", (int(700 * s) + 80, int(700 * s) + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w_ = 700 * s
    pts = [(40 + w_ * i / 20, 40 + 6 * math.sin(i * 2.1) * s) for i in range(21)] + [(40 + w_ + 6 * math.sin(i * 1.7) * s, 40 + w_ * i / 20) for i in range(21)] + \
          [(40 + w_ - w_ * i / 20, 40 + w_ + 6 * math.sin(i * 2.3) * s) for i in range(21)] + [(40 + 6 * math.sin(i * 1.3) * s, 40 + w_ - w_ * i / 20) for i in range(21)]
    d.polygon(pts, fill=(252, 252, 248), outline=(190, 190, 200))
    for k in range(1, 4): d.line((40 + w_ * k / 4, 40, 40 + w_ * k / 4, 40 + w_), fill=(232, 232, 236), width=3)
    lines = ["Ahora la seño", "también me va", "a odiar a mí."]; f = font(F_HAND, int(84 * s)); tot = sum(map(len, lines)); goal = int(tot * u)
    for j, l in enumerate(lines):
        k = max(0, min(len(l), goal)); goal -= len(l)
        if k: d.text((40 + w_ / 2 - d.textlength(l, font=f) / 2, 40 + w_ * (.28 + j * .22)), l[:k], font=f, fill=(60, 60, 150), anchor="lm")
    if mancha > 0:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); r = 70 * s * mancha
        ImageDraw.Draw(g).ellipse((40 + w_ * .62 - r, 40 + w_ * .5 - r, 40 + w_ * .62 + r, 40 + w_ * .5 + r), fill=(60, 60, 150, 90))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)))
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def sc_servilleta(T):
    t0 = t_("G11", "Escribe") - .1; c = coche(T, t0, 1.5, 1.6, .45, .75, 2); tinte(c, (10, 8, 30), 60)
    u = clamp((T - t0 - .1) / 1.5); servilleta(c, 540, 1020, 1.0, -4, u)
    mano_escribe(c, 760, 1300, .9, T, shake=1.8, quien="nina"); return c

def sc_da(T):
    t0 = t_("G11", "da") - .15; c = coche(T, t0, 1.2, 1.3, .5, .6, 2); k = ease(clamp((T - t0) / .5))
    ch(c, "nina", 420, 1160, .9, T, None, "triste", look=(.3, .3), mano_d=(220, 400), grip_d=.6)
    servilleta(c, 640 + 200 * k, 1300 - 280 * k, .4 + .12 * k, 8 - 10 * k, 1.0)
    brazo_mama(c, 900, 1600 - 160 * k, .8, T, .3); return c

def sc_lee(T):
    t0 = S("G12") - .15; c = coche(T, t0, 1.6, 1.7, .5, .7, 2); tinte(c, (10, 8, 30), 90)
    z = 1.05 + .1 * clamp((T - t0) / 2.5); servilleta(c, 540, 980, z, 2, 1.0, clamp((T - t0 - .6) / 1.4))
    brazo_mama(c, 900, 1440, .85, T, .4); return c

def sc_llora_coche(T):
    t0 = t_("G12", "odiar") - .15; c = coche(T, t0, 1.5, 1.6, .4, .55, 2)
    ch(c, "nina", 520, 1090, 1.3, T, "G12", "llora", look=(.0, .6), lagrimas=1.0); sombra(c, 50, (10, 8, 30)); return c

def sc_regazo(T):
    t0 = S("G13") - .15; c = coche(T, t0, 1.0, 1.05, .5, .8, 3); tinte(c, (10, 8, 30), 80)
    for i in range(8): nota_no(c, 200 + i * 95, 1180 + (i % 2) * 70, 260, 190, -24 + i * 7, i, 1.0, 38)
    brazo_mama(c, 860, 1560, .8, T, .6)
    return c

def sc_prueba(T):
    t0 = t_("G13", "prueba") - .1; c = coche(T, t0, 1.2, 1.25, .5, .8, 2); tinte(c, (60, 6, 16), 110)
    for i in range(8): nota_no(c, 200 + i * 95, 1060 + (i % 2) * 70, 300, 220, -24 + i * 7, i, 1.0, 44)
    stamp(c, T, t0 + .05, "PRUEBA", 540, 760, ROJO, -8, 150); return c

def _lado2(k):
    if k == "A":
        im = madera(0, (70, 40, 34)); [nota_no(im, 260 + i * 120, 1000 + (i % 2) * 60, 300, 220, -20 + i * 10, i, 1.0, 40) for i in range(5)]
    else:
        im = mesa_m(0, 0, 1.2, 1.2, .4, .5, 1); ch(im, "maestra", 420, 1050, 1.0, 0, None, "serio", look=(.3, .0))
    return im
_FC2 = {}
def lado2(k):
    if k not in _FC2: _FC2[k] = _lado2(k)
    return _FC2[k]

def _col(c, x0, x1, t1, t2, t3, col, k, hi, dim):
    if k <= 0: return
    y0 = 560; y1 = y0 + 800 * k; d = ImageDraw.Draw(c)
    d.rounded_rectangle((x0, y0, x1, y1), 40, fill=col + (226 if not dim else 120,), outline=WHITE, width=10 if hi else 4)
    if k > .7:
        cx = (x0 + x1) / 2
        for i, l in enumerate(t1.split("\n")): text(d, (cx, y0 + 140 + i * 92), l, 76 * (1.06 if hi else 1), WHITE, stroke=8)
        for i, l in enumerate(t2.split("\n")): text(d, (cx, y0 + 470 + i * 50), l, 40, (220, 255, 200), "mm", F_UI, stroke=6)
        for i, l in enumerate(t3.split("\n")): text(d, (cx, y0 + 620 + i * 50), l, 40, (255, 215, 200), "mm", F_UI, stroke=6)

def sc_final(T):
    s0 = S("G14") - .3; ta, tb = t_("G14", "director") - .5, t_("G14", "hablas") - .3
    hiA = ta <= T < tb; hiB = T >= tb
    u = ease((T - s0) / .4); c = Image.new("RGBA", (W, H), (10, 10, 20, 255))
    A_, B_ = lado2("A"), lado2("B")
    c.paste(A_.crop((0, 0, W // 2, H)), (int(-300 * (1 - u)), 0)); c.paste(B_.crop((W // 2, 0, W, H)), (W // 2 + int(300 * (1 - u)), 0))
    tinte(c, (0, 0, 0), 120)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    text(od, (540, 420), "¿QUÉ HACES MAÑANA?", 92 * max(popscale(T, s0, .4), .01), YEL, stroke=9)
    _col(ov, 50, 525, "LAS LLEVO\nAL\nDIRECTOR", "+ Queda\npor escrito", "- Se entera\ntodo el cole", ROJO, popscale(T, ta, .35), hiA, hiB)
    _col(ov, 555, 1030, "HABLO\nCON LA\nMAESTRA", "+ Sin\nescándalo", "- Puede\nnegarlo", (40, 110, 170), popscale(T, tb, .35), hiB, hiA)
    c.alpha_composite(ov)
    return c

# ------------------------------------------------------------------ montaje
SCENES = [
    (0, sc_hook),
    (t_("G01", "veinte") - .1, sc_veinte),
    (t_("G01", "Todas") - .1, sc_todas),
    (S("G02") - .1, sc_no),
    (t_("G02", "Escrito") - .1, sc_grid),
    (S("G03") - .15, sc_h_cuarto),
    (t_("G03", "preguntar") - .1, sc_recuerdo),
    (S("G04") - .15, sc_voto),
    (t_("G04", "fuiste") - .1, sc_camina),
    (t_("G04", "notas") - .1, sc_fajo),
    (S("G05") - .15, sc_nimira),
    (S("G06") - .15, sc_maestra_habla),
    (t_("G06", "exagera") - .15, sc_exagera),
    (S("G07") - .15, sc_entra),
    (t_("G07", "misma") - .1, sc_flash),
    (S("G08") - .12, sc_mama),
    (S("G09") - .1, sc_foto),
    (t_("G09", "es") - .05, sc_reveal),
    (S("G10") - .15, sc_h_pasillo),
    (t_("G10", "Por") - .1, sc_h_cerca),
    (S("G11") - .15, sc_coche),
    (t_("G11", "Escribe") - .1, sc_servilleta),
    (t_("G11", "da") - .15, sc_da),
    (S("G12") - .15, sc_lee),
    (t_("G12", "odiar") - .15, sc_llora_coche),
    (S("G13") - .15, sc_regazo),
    (t_("G13", "prueba") - .1, sc_prueba),
    (S("G14") - .3, sc_final),
]
NOTRANS = {i for i, (t, f) in enumerate(SCENES) if f in (sc_foto, sc_reveal)}
IMPACTS = [S("G02") + .2, t_("G09", "maestra"), S("G08"), t_("G13", "prueba"), S("G14")]
LAG0 = E("G08") + .15; LAG1 = S("G09") - .12                              # fallo 1: el vídeo «se cuelga» (rueda de carga)
INV = t_("G02", "enorme") - .3; INVD = .14                               # fallo 2: colores invertidos en el «NO»
ROLL = t_("G09", "maestra") - .05; ROLLD = .4                            # fallo 3: imagen que se descuelga + RGB en la revelación
HIJ = t_("G10", "conté") - .05; HIJD = .45                               # fallo 4: el subtítulo se convierte en «AYÚDAME»
MIC = t_("G01", "respuesta"); MICD = .12

def core(T):
    idx = max(i for i, (t, f) in enumerate(SCENES) if T >= t)
    t0, fn = SCENES[idx]
    c = fn(T)
    u = (T - t0) / .22
    if idx > 0 and u < 1 and idx not in NOTRANS:   # whip-pan vertical (nuevo en esta parte)
        e = ease(u); prev = SCENES[idx - 1][1](T); cv = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        k = int(2 + 22 * math.sin(PI_ * u))
        pv = prev.filter(ImageFilter.BoxBlur(k // 3)) if k > 3 else prev; cc_ = c.filter(ImageFilter.BoxBlur(k // 3)) if k > 3 else c
        cv.alpha_composite(pv, (0, int(-H * e))); cv.alpha_composite(cc_, (0, int(H * (1 - e)))); c = cv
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
    c.alpha_composite(R.VIG); c.alpha_composite(R.grains()[int(T * 24) % 4])
    draw_hud(c, T)
    if T < S("G14") + .2: R.draw_caption(c, T)
    return c

def frame(T):
    Tr = T
    if LAG0 <= T < LAG1: T = LAG0                    # congelado
    c = core(T)
    if LAG0 <= Tr < LAG1:
        c = Image.blend(c, Image.new("RGBA", (W, H), (0, 0, 0, 255)), .45); spinner(c, Tr, 540, 960, 80)
        if Tr > LAG0 + .45: c = glitch(c, Tr, .35, 7)
    elif INV <= Tr < INV + INVD:
        a = 255 - np.array(c.convert("RGB")); c = Image.fromarray(a).convert("RGBA")
    elif ROLL <= Tr < ROLL + ROLLD:
        a = np.array(c.convert("RGB")); sh = int(H * ((Tr - ROLL) / ROLLD) ** 1.5 * .6); a = np.roll(a, sh, axis=0)
        c = glitch(Image.fromarray(a).convert("RGBA"), Tr, 1.1, 3)
    elif HIJ <= Tr < HIJ + HIJD:
        d = ImageDraw.Draw(c); d.rectangle((60, 1390, 1020, 1600), fill=(6, 6, 10, 240))
        for dx, col in ((-8, (0, 255, 230)), (8, (255, 40, 80)), (0, (255, 255, 255))):
            if int(Tr * 20) % 3 != 2: d.text((540 + dx, 1490), "AYÚDAME", font=font(F_HAND, 170), fill=col, anchor="mm")
        if Tr > HIJ + .25: c = glitch(c, Tr, .4, 9)
    elif MIC <= Tr < MIC + MICD:
        c = glitch(c, Tr, .5, 4)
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
