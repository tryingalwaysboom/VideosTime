"""Serie «La niña que escribía en vez de hablar» · Parte 6. Uso: render_nina1.py still t.. | scenes [i..] | info"""
import os, sys, math, json, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_nina6"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_nina6")
sys.path.insert(0, HERE); sys.path.append(os.path.join(HERE, "..", "taller-pov"))
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import actores_r as A

R.LAY = os.path.join(HERE, "layers"); R.layer.cache_clear(); R.scaled.cache_clear()
TMP = os.path.join(HERE, "tmp_nina6"); os.makedirs(TMP, exist_ok=True)
W, H, FPS = R.W, R.H, R.FPS
put, bg, text, panel, stamp, etiqueta = R.put, R.bg, R.text, R.panel, R.stamp, R.etiqueta
ease, clamp, popscale, back, font = R.ease, R.clamp, R.popscale, R.back, R.font
F_ANTON, F_UI = R.F_ANTON, R.F_UI
YEL, WHITE, OL = R.YEL, R.WHITE, R.OL
ROSA = (240, 90, 110); VERDE = (70, 190, 130); AZ = (90, 140, 230); ROJO = (226, 60, 70)
NAVY = (30, 30, 52); PI_ = math.pi
F_ESC = os.path.join(HERE, "fonts", "Andika-Bold.ttf"); F_BAL = os.path.join(HERE, "fonts", "Baloo2-ExtraBold.ttf"); F_HAND = os.path.join(HERE, "fonts", "Caveat.ttf")
INK = (40, 50, 140)

R.GAP.update({"G02": .3, "G03": .3, "G04": .3, "G05": .35, "G06": .35, "G07": .35, "G08": .3, "G09": .35, "G10": .35, "G11": .35, "G12": .3, "G13": .35, "G14": .3, "G15": .35})
R.TL, R.TOTAL = R.timeline()
R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}
R.CH = R.chunks(); TL = R.TL
R.TOTAL = math.ceil(R.TL["G15"][1] + .25); TOTAL = R.TOTAL      # segundos enteros
S, E, WT = R.S, R.E, R.WT
R.NOMBRE = {"H": "TU HIJA", "O": "LA HIJA DE LA MAESTRA"}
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


# ------------------------------------------------------------------ Parte 4: fondos, notas con «NO», barra nueva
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

LILA, LILA_S = (168, 148, 208), (132, 112, 176)

def rotulador(c, cx, cy, s, rot, tapa=False):
    im = Image.new("RGBA", (int(700 * s) + 40, int(160 * s) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = im.height / 2
    d.rounded_rectangle((20 + 140 * s, y - 50 * s, 20 + 600 * s, y + 50 * s), int(30 * s), fill=(248, 248, 250), outline=OL, width=max(3, int(7 * s)))
    d.rectangle((20 + 300 * s, y - 50 * s, 20 + 470 * s, y + 50 * s), fill=(222, 30, 44), outline=OL, width=max(2, int(5 * s)))
    d.text((20 + 385 * s, y), "PERMANENTE", font=font(F_UI, max(8, int(24 * s))), fill=WHITE, anchor="mm")
    d.polygon([(20 + 140 * s, y - 40 * s), (20 + 60 * s, y - 20 * s), (20 + 60 * s, y + 20 * s), (20 + 140 * s, y + 40 * s)], fill=(240, 240, 244), outline=OL)
    d.polygon([(20 + 60 * s, y - 20 * s), (20, y - 6 * s), (20, y + 6 * s), (20 + 60 * s, y + 20 * s)], fill=(222, 30, 44), outline=OL)
    if tapa: d.rounded_rectangle((20 + 20 * s, y - 56 * s, 20 + 200 * s, y + 56 * s), int(24 * s), fill=(222, 30, 44), outline=OL, width=max(3, int(7 * s)))
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def mochila(c, cx, cy, s, abre=0.0):
    d = ImageDraw.Draw(c); w, h = 520 * s, 640 * s
    d.rounded_rectangle((cx - w / 2 - 30 * s, cy - h / 2 + 40 * s, cx - w / 2 + 10 * s, cy + h / 2 - 60 * s), int(20 * s), fill=LILA_S, outline=OL, width=int(7 * s))
    d.rounded_rectangle((cx + w / 2 - 10 * s, cy - h / 2 + 40 * s, cx + w / 2 + 30 * s, cy + h / 2 - 60 * s), int(20 * s), fill=LILA_S, outline=OL, width=int(7 * s))
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), int(110 * s), fill=LILA, outline=OL, width=int(9 * s))
    if abre > 0:
        d.ellipse((cx - w * .4, cy - h / 2 + 20 * s, cx + w * .4, cy - h / 2 + (40 + 150 * abre) * s), fill=(60, 44, 80), outline=OL, width=int(7 * s))
    zx = cx - w * .4 + w * .8 * abre
    d.line((cx - w * .4, cy - h / 2 + 40 * s, cx + w * .4, cy - h / 2 + 40 * s), fill=(110, 92, 150), width=int(10 * s))
    d.rectangle((zx - 12 * s, cy - h / 2 + 30 * s, zx + 12 * s, cy - h / 2 + 80 * s), fill=(220, 220, 230), outline=OL, width=int(4 * s))
    d.rounded_rectangle((cx - w * .32, cy + h * .08, cx + w * .32, cy + h * .4), int(50 * s), fill=LILA_S, outline=OL, width=int(7 * s))
    d.regular_polygon((cx, cy - h * .12, 46 * s), 5, fill=(250, 214, 90), outline=OL)

def pagina_corazon(c, cx, cy, w, h, rot, lineas, u=1.0, sz=110, corazones=True, temblor=0.0, T=0, col=(40, 40, 160)):
    """Hoja de cuaderno escrita por tu hija: cada «o» lleva un corazoncito dentro."""
    im = Image.new("RGBA", (int(w) + 60, int(h) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((34, 38, w + 34, h + 38), 16, fill=(0, 0, 0, 80))
    d.rounded_rectangle((26, 26, w + 26, h + 26), 16, fill=(252, 250, 240), outline=OL, width=6)
    d.line((96, 40, 96, h + 12), fill=(230, 110, 120), width=4)
    f = font(F_HAND, sz); paso = h / (len(lineas) + 1)
    for k in range(int(h / 70)): d.line((44, 60 + k * 70, w + 6, 60 + k * 70), fill=(190, 206, 236), width=2)
    tot = sum(len(l) for l in lineas); goal = int(round(tot * u))
    for j, l in enumerate(lineas):
        n = max(0, min(len(l), goal)); goal -= len(l)
        if not n: continue
        x0 = 120; y = 26 + paso * (j + 1)
        for i, chh in enumerate(l[:n]):
            dx = temblor * 4 * math.sin(T * 40 + i * 1.7); dy = temblor * 4 * math.cos(T * 33 + i)
            x = x0 + d.textlength(l[:i], font=f)
            d.text((x + dx, y + dy), chh, font=f, fill=col, anchor="ls")
            if corazones and chh.lower() == "o":
                wch = d.textlength(chh, font=f); hx, hy = x + wch / 2 + dx, y - sz * .2 + dy; r = sz * .1
                d.ellipse((hx - r, hy - r * .9, hx, hy + r * .1), fill=(230, 70, 110)); d.ellipse((hx, hy - r * .9, hx + r, hy + r * .1), fill=(230, 70, 110))
                d.polygon([(hx - r, hy - r * .3), (hx + r, hy - r * .3), (hx, hy + r * 1.1)], fill=(230, 70, 110))
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def corazon(d, cx, cy, r, col=(230, 70, 110)):
    d.ellipse((cx - r, cy - r * .9, cx, cy + r * .1), fill=col); d.ellipse((cx, cy - r * .9, cx + r, cy + r * .1), fill=col)
    d.polygon([(cx - r, cy - r * .3), (cx + r, cy - r * .3), (cx, cy + r * 1.1)], fill=col)

# ------------------------------------------------------------------ Parte 4: puerta pintada, grupo de madres, buzón, la otra niña
def puerta(T, t0, z0=1.0, z1=1.08, fx=.5, fy=.5, dur=3): return base("bg_puerta_casa", T, t0, z0, z1, fx, fy, dur)
def cocina(T, t0, z0=1.0, z1=1.08, fx=.5, fy=.5, dur=3): return base("bg_cocina_noche", T, t0, z0, z1, fx, fy, dur)

def pintada(c, u=1.0, x0=290, y0=520, sz=120, rot=-8):
    """«MENTIROSAS» pintado en rojo sobre la puerta (u = cuánto se ve), con chorretones."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = font(F_HAND, sz)
    txt = "MENTIROSAS"; n = max(0, int(round(len(txt) * u)))
    x = x0
    for i, chh in enumerate(txt[:n]):
        d.text((x, y0 + 14 * math.sin(i * 1.3)), chh, font=f, fill=(206, 22, 36), anchor="ls"); x += d.textlength(chh, font=f) * .86
    for i in range(min(n, 10)):
        dx = x0 + 40 + i * (sz * .55); ln = 40 + (i * 37 % 90)
        d.line((dx, y0 + 6, dx, y0 + 6 + ln * u), fill=(196, 18, 32), width=8); d.ellipse((dx - 7, y0 + ln * u, dx + 7, y0 + ln * u + 14), fill=(196, 18, 32))
    im = im.rotate(rot, center=(540, y0), resample=Image.BICUBIC); c.alpha_composite(im)

def movil_chat(c, cx, cy, s, T, t0):
    d = ImageDraw.Draw(c); w, h = 620 * s, 1180 * s
    d.rounded_rectangle((cx - w / 2 - 18, cy - h / 2 - 18, cx + w / 2 + 18, cy + h / 2 + 18), int(70 * s), fill=(24, 24, 30), outline=OL, width=8)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), int(56 * s), fill=(236, 230, 220))
    d.rectangle((cx - w / 2, cy - h / 2 + 40 * s, cx + w / 2, cy - h / 2 + 150 * s), fill=(70, 110, 160))
    d.ellipse((cx - w / 2 + 24 * s, cy - h / 2 + 62 * s, cx - w / 2 + 92 * s, cy - h / 2 + 130 * s), fill=(250, 210, 120))
    d.text((cx - w / 2 + 110 * s, cy - h / 2 + 80 * s), "Madres 1º B", font=font(F_BAL, int(36 * s)), fill=WHITE, anchor="lm")
    d.text((cx - w / 2 + 110 * s, cy - h / 2 + 118 * s), "24 participantes", font=font(F_UI, int(22 * s)), fill=(220, 230, 240), anchor="lm")
    msgs = [("Qué vergüenza lo de la denuncia", 0), ("Mi hija no se junta más con la suya", 0), ("Pobre maestra...", 0)]
    y = cy - h / 2 + 200 * s
    for i, (m, _) in enumerate(msgs):
        if T < t0 + .2 + i * .35: break
        tw = d.textlength(m, font=font(F_UI, int(28 * s)))
        d.rounded_rectangle((cx - w / 2 + 30 * s, y, cx - w / 2 + 70 * s + tw, y + 70 * s), int(20 * s), fill=WHITE, outline=(200, 200, 200))
        d.text((cx - w / 2 + 50 * s, y + 35 * s), m, font=font(F_UI, int(28 * s)), fill=(40, 40, 50), anchor="lm"); y += 100 * s
    if T > t0 + 1.3:
        k = popscale(T, t0 + 1.3, .3)
        d.rounded_rectangle((cx - 230 * s * k, y + 30 * s, cx + 230 * s * k, y + 100 * s), int(30 * s), fill=(255, 236, 200))
        if k > .8: d.text((cx, y + 65 * s), "Te han eliminado", font=font(F_BAL, int(30 * s)), fill=(190, 40, 50), anchor="mm")

def ojos(c, T, t0):
    d = ImageDraw.Draw(c); random.seed(4)
    for i in range(22):
        x, y = random.randint(80, 1000), random.randint(380, 1400); s = random.uniform(.6, 1.4)
        if T < t0 + i * .05: continue
        bl = (int((T * 3 + i * .37) * 10) % 23) == 0
        for dx in (-34 * s, 34 * s):
            if bl: d.line((x + dx - 24 * s, y, x + dx + 24 * s, y), fill=(240, 240, 240), width=5)
            else:
                d.ellipse((x + dx - 26 * s, y - 16 * s, x + dx + 26 * s, y + 16 * s), fill=(240, 240, 240))
                d.ellipse((x + dx - 9 * s, y - 9 * s, x + dx + 9 * s, y + 9 * s), fill=(20, 20, 20))

def sobre(c, cx, cy, s, rot, abierto=0.0):
    im = Image.new("RGBA", (int(620 * s) + 60, int(420 * s) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w, h = 620 * s, 400 * s; o = 30
    d.rectangle((o, o, o + w, o + h), fill=(240, 228, 200), outline=OL, width=max(3, int(6 * s)))
    d.line((o, o + h, o + w / 2, o + h * .45, o + w, o + h), fill=(210, 196, 166), width=max(2, int(5 * s)))
    tip = o + h * (.55 - 1.1 * abierto)
    d.polygon([(o, o), (o + w, o), (o + w / 2, tip)], fill=(226, 212, 180), outline=OL)
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def _star(cx, cy, r, rot):
    pts = []
    for k in range(10):
        a = math.radians(rot - 90 + k * 36); rr_ = r if k % 2 == 0 else r * .45
        pts.append((cx + rr_ * math.cos(a), cy + rr_ * math.sin(a)))
    return pts
def estrella(c, cx, cy, r, rot=0):
    d = ImageDraw.Draw(c); d.polygon(_star(cx + 4, cy + 6, r, rot), fill=(0, 0, 0, 90))
    d.polygon(_star(cx, cy, r, rot), fill=(246, 196, 60), outline=OL); d.polygon(_star(cx - r * .1, cy - r * .12, r * .35, rot), fill=(255, 236, 160))

def nota_x(c, cx, cy, s, rot, u=1.0, star=0.0, T=0):
    """Nota de la otra niña: lápiz gris, letra torcida, sin corazones; pegatina de estrella abajo."""
    im = Image.new("RGBA", (int(700 * s) + 80, int(560 * s) + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w, h = 700 * s, 560 * s; o = 40
    d.rectangle((o, o, o + w, o + h), fill=(250, 250, 246), outline=(170, 170, 180), width=max(2, int(4 * s)))
    for k in range(1, 7): d.line((o + 10, o + k * h / 7, o + w - 10, o + k * h / 7), fill=(206, 216, 236), width=2)
    lines = ["A mí también", "me escriben NO.", "Tengo miedo."]; f = font(F_HAND, int(70 * s)); tot = sum(map(len, lines)); goal = int(tot * u)
    for j, l in enumerate(lines):
        k = max(0, min(len(l), goal)); goal -= len(l)
        for i, chh in enumerate(l[:k]):
            x = o + 50 * s + d.textlength(l[:i], font=f); y = o + h * (.24 + j * .2) + 5 * s * math.sin(i * 2.1 + j)
            col = (210, 30, 44) if (j == 1 and l[i:i + 2] in ("NO", "O.") and chh in "NO") else (90, 90, 100)
            d.text((x, y), chh, font=f, fill=col, anchor="lm")
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
    if star > 0: estrella(c, cx + 230 * s, cy + 200 * s, 60 * s * min(1, star) * (1 + .3 * math.sin(PI_ * min(1, star))), 10)


# ------------------------------------------------------------------ Parte 6: fondos y piezas nuevas
def patio(T, t0, z0=1.0, z1=1.08, fx=.5, fy=.5, dur=3): return base("bg_patio_nina", T, t0, z0, z1, fx, fy, dur)
def verja(T, t0, z0=1.0, z1=1.08, fx=.5, fy=.5, dur=3): return base("bg_puerta_cole_nina", T, t0, z0, z1, fx, fy, dur)
NARANJA = (240, 140, 60); CREMA = (252, 244, 226)

def onda(c, T, cx, cy, w, amp, col=(255, 255, 255), wd=8):
    """Línea de audio: plana (amp 0) o con picos."""
    d = ImageDraw.Draw(c); pts = []
    for i in range(61):
        x = cx - w / 2 + w * i / 60; e = math.sin(PI_ * i / 60)
        y = cy + amp * e * math.sin(i * 1.7 + T * 30) * (.5 + .5 * math.sin(i * .63 + T * 11))
        pts.append((x, y))
    d.line(pts, fill=col, width=wd, joint="curve")

def anillos(c, T, t0, cx, cy, col=(255, 255, 255)):
    d = ImageDraw.Draw(c)
    for k in range(4):
        u = (T - t0) * 1.6 - k * .22
        if 0 < u < 1:
            r = 120 + 900 * u; a = int(220 * (1 - u))
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).ellipse((cx - r, cy - r, cx + r, cy + r), outline=col + (a,), width=14)
            c.alpha_composite(ov)

def ninos_senalan(c, T, tx, ty, t0, y=1400, esc=1.0):
    """Siluetas de niños alrededor que señalan con el brazo al punto (tx, ty)."""
    d = ImageDraw.Draw(c); col = (26, 28, 52)
    xs = (70, 230, 850, 1010) if esc >= 1 else (120, 300, 780, 960)
    for i, x in enumerate(xs):
        r = 62 * esc; yy = y + 30 * (i % 2); bob = 4 * math.sin(T * 6 + i)
        d.ellipse((x - r, yy - r + bob, x + r, yy + r + bob), fill=col)
        d.rounded_rectangle((x - r * 1.3, yy + r * .8 + bob, x + r * 1.3, yy + r * 3.6 + bob), int(r * .7), fill=col)
        k = ease(clamp((T - t0 - i * .12) / .25))
        sx, sy = x + (r * .9 if x < tx else -r * .9), yy + r * 1.4 + bob
        ex, ey = sx + (tx - sx) * .32 * k, sy + (ty - sy) * .32 * k
        d.line((sx, sy, ex, ey), fill=col, width=int(30 * esc)); d.ellipse((ex - 18 * esc, ey - 18 * esc, ex + 18 * esc, ey + 18 * esc), fill=col)

def movil(c, cx, cy, s=1.0):
    d = ImageDraw.Draw(c); w, h = 620 * s, 1080 * s
    d.rounded_rectangle((cx - w / 2 - 18, cy - h / 2 - 18, cx + w / 2 + 18, cy + h / 2 + 18), int(70 * s), fill=(24, 24, 30), outline=OL, width=8)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), int(56 * s), fill=(236, 230, 220))
    return d, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)

# ------------------------------------------------------------------ HUD nuevo (crema y naranja, contador de días sin hablar)
HX0, HY0, HX1, HY1 = 60, 150, 1020, 300
def barra6():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((HX0, HY0 + 10, HX1, HY1 + 12), 60, fill=(0, 0, 0, 140))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((HX0, HY0, HX1, HY1), 60, fill=CREMA + (248,), outline=NARANJA, width=6)
    return im
_BB6 = barra6()
def draw_hud(c, T):
    if T >= S("G15") - .3: return
    if T < .3:
        k = ease(T / .3); c.alpha_composite(_BB6.crop((0, 0, W, 340)), (0, int(-340 * (1 - k)))); return
    c.alpha_composite(_BB6); d = ImageDraw.Draw(c)
    d.rounded_rectangle((HX0 + 26, HY0 + 26, HX0 + 196, HY0 + 76), 25, fill=NARANJA)
    d.text((HX0 + 111, HY0 + 52), "PARTE 6", font=font(F_BAL, 30), fill=WHITE, anchor="mm")
    d.text((HX0 + 26, HY0 + 112), "LA NIÑA QUE ESCRIBÍA", font=font(F_BAL, 34), fill=NAVY, anchor="lm")
    hablo = T >= S("G08")
    d.text((HX1 - 40, HY0 + 44), "DÍAS SIN HABLAR", font=font(F_BAL, 22), fill=(150, 120, 100), anchor="rm")
    if hablo:
        k = popscale(T, S("G08"), .35)
        d.text((HX1 - 40, HY0 + 100), "0", font=font(F_BAL, int(76 * max(k, .05))), fill=(40, 170, 100), anchor="rm")
    else:
        d.text((HX1 - 40, HY0 + 100), "365", font=font(F_BAL, 64), fill=(206, 40, 50), anchor="rm")

# ------------------------------------------------------------------ escenas
def sc_silencio(T):
    """Fotograma 0: tu hija con la boca cerrada y la línea de su voz plana."""
    c = cuarto(T, 0, 1.55, 1.68, .45, .5, 3); tinte(c, (10, 10, 30), 60)
    ch(c, "nina", 540, 1000, 1.45, T, None, "triste", look=(0, .2))
    d = ImageDraw.Draw(c); d.rounded_rectangle((160, 360, 920, 500), 40, fill=(16, 18, 30, 220))
    onda(c, T, 540, 430, 660, 0, (120, 130, 150)); etiqueta(c, T, .15, "365 DÍAS EN SILENCIO", 540, 570, NAVY, WHITE, 44)
    return c

def sc_hablo(T):
    t0 = t_("G01", "Hoy") - .12; c = cuarto(T, t0, 1.8, 1.95, .45, .45, 2); tinte(c, (40, 20, 0), 40)
    ch(c, "nina", 540, 1040, 1.7, T, None, "o", look=(0, 0), abre=.8)
    d = ImageDraw.Draw(c); d.rounded_rectangle((160, 360, 920, 500), 40, fill=(16, 18, 30, 220))
    onda(c, T, 540, 430, 660, 55 * ease(clamp((T - t0) / .3)), YEL); anillos(c, T, t0, 540, 1040, YEL)
    stamp(c, T, t0 + .1, "HOY HA HABLADO", 540, 590, (40, 170, 100), -5, 80); return c

def sc_defiende(T):
    t0 = t_("G01", "defender") - .15; c = patio(T, t0, 1.2, 1.28, .5, .6, 2.5)
    ch(c, "otra", 700, 1060, .9, T, None, "llora", look=(-.4, .2))
    ch(c, "nina", 420, 1120, 1.0, T, None, "serio", look=(.3, 0), mano_i=(-420, 260), mano_d=(420, 260), grip_i=0, grip_d=0)
    etiqueta(c, T, t0 + .3, "LA QUE SE REÍA DE ELLA", 760, 560, ROJO, WHITE, 36); return c

def sc_chat(T):
    t0 = S("G02") - .15; c = base("bg_cocina_noche", T, t0, 1.2, 1.3, .5, .6, 3); tinte(c, (10, 10, 30), 90)
    d, (x0, y0, x1, y1) = movil(c, 540, 1000)
    d.rectangle((x0, y0 + 40, x1, y0 + 150), fill=(70, 110, 160)); d.ellipse((x0 + 24, y0 + 62, x0 + 92, y0 + 130), fill=(250, 210, 120))
    d.text((x0 + 110, y0 + 80), "Madres 1º B", font=font(F_BAL, 36), fill=WHITE, anchor="lm")
    d.text((x0 + 110, y0 + 118), "24 participantes", font=font(F_UI, 22), fill=(220, 230, 240), anchor="lm")
    msg = "Los NO los escribía la MAESTRA."; n = int(max(0, T - t0 - .2) * 22); txt = msg[:n] if n < len(msg) + 3 else ""
    d.rounded_rectangle((x0 + 30, y1 - 130, x1 - 30, y1 - 40), 40, fill=WHITE, outline=(200, 200, 200), width=3)
    d.text((x0 + 60, y1 - 85), txt, font=font(F_UI, 32), fill=(40, 40, 50), anchor="lm")
    if n >= len(msg):
        k = popscale(T, t0 + .2 + len(msg) / 22 + .15, .3)
        if k > 0:
            bw = 520 * k; d.rounded_rectangle((x1 - 40 - bw, y0 + 420, x1 - 40, y0 + 560), 30, fill=(214, 246, 200), outline=(150, 200, 140), width=3)
            if k > .8:
                d.text((x1 - 60, y0 + 470), "Los NO los escribía", font=font(F_UI, 32), fill=(30, 40, 30), anchor="rm")
                d.text((x1 - 60, y0 + 515), "la MAESTRA.", font=font(F_BAL, 36), fill=(200, 30, 40), anchor="rm")
    return c

def sc_cien(T):
    t0 = S("G03") - .15; c = Image.new("RGBA", (W, H), (20, 22, 36, 255))
    d, (x0, y0, x1, y1) = movil(c, 540, 1010, .95)
    n = min(100, int(max(0, T - t0) * 60)); rng = random.Random(3)
    frases = ["¿¿En serio??", "Lo sabía", "Qué horror", "Mañana todas a la puerta", "Mi hijo también llora", "Hay que hacer algo", "No me lo creo", "Comparto"]
    for i in range(min(8, n // 6)):
        y = y1 - 120 - i * 105; f = frases[(n // 6 - i) % len(frases)]; tw = d.textlength(f, font=font(F_UI, 30))
        d.rounded_rectangle((x0 + 30, y, x0 + 70 + tw, y + 80), 24, fill=WHITE, outline=(200, 200, 200))
        d.text((x0 + 50, y + 40), f, font=font(F_UI, 30), fill=(40, 40, 50), anchor="lm")
    r = 90 + 6 * math.sin(T * 20); d.ellipse((x1 - 2 * r + 30, y0 - 40, x1 + 30, y0 - 40 + 2 * r), fill=(220, 40, 50), outline=WHITE, width=6)
    d.text((x1 - r + 30, y0 - 40 + r), str(n), font=font(F_BAL, 80), fill=WHITE, anchor="mm"); return c

def sc_puerta(T):
    t0 = t_("G03", "mañana") - .15; c = verja(T, t0, 1.05, 1.15, .5, .7, 3)
    brazo_mama(c, 990, 1520, 1.0, T); etiqueta(c, T, t0 + .3, "TODAS LAS MADRES", 540, 470, NARANJA, WHITE, 42); return c

def sc_mesa_vacia(T):
    t0 = S("G04") - .15; c = mesa_m(T, t0, 1.2, 1.3, .5, .55, 2); tinte(c, (20, 20, 40), 80)
    stamp(c, T, t0 + .25, "NO HA VENIDO", 540, 640, ROJO, -6, 100); return c

def sc_sola_patio(T):
    t0 = t_("G04", "hija") - .15; z = 1.0 + .25 * ease(clamp((T - t0) / 2.4))
    c = patio(T, t0, z, z + .02, .5, .62, 2.5)
    ch(c, "otra", 540, 1240, .55, T, None, "triste", look=(0, .3)); return c

def sc_senalan(T):
    t0 = t_("G04", "señalándola") - .15; c = patio(T, t0, 1.3, 1.38, .5, .62, 2); tinte(c, (30, 10, 20), 50)
    ch(c, "otra", 540, 1120, .8, T, None, "llora", look=(0, .3)); ninos_senalan(c, T, 540, 1200, t0, 1400); return c

def sc_otra_dice(T):
    t0 = S("G05") - .15; c = patio(T, t0, 1.9, 2.0, .5, .62, 2); tinte(c, (30, 10, 30), 70)
    ch(c, "otra", 540, 1080, 1.55, T, "G05", "llora", look=(0, .5), lagrimas=1.0); return c

def sc_manda(T):
    t0 = S("G06") - .15; c = patio(T, t0, 1.1, 1.15, .5, .6, 3).filter(ImageFilter.GaussianBlur(10)); tinte(c, (20, 16, 30), 110)
    d, (x0, y0, x1, y1) = movil(c, 540, 1000, .95)
    d.text((540, y0 + 110), "Para: alguien que", font=font(F_BAL, 40), fill=(120, 110, 120), anchor="mm")
    d.text((540, y0 + 165), "te defendió", font=font(F_BAL, 50), fill=NAVY, anchor="mm")
    corazon(d, 540, y0 + 420, 110, (230, 70, 110) if int(T * 4) % 2 else (240, 100, 130))
    msg = "Gracias por defenderme cuando nadie más lo hizo."; n = int(max(0, T - t0 - .3) * 26)
    lines = ["Gracias por defenderme", "cuando nadie", "más lo hizo."]; acc = 0
    for i, l in enumerate(lines):
        vis = l[:max(0, n - acc)]; acc += len(l) + 1
        d.text((540, y0 + 640 + i * 58), vis, font=font(F_UI, 40), fill=(40, 40, 50), anchor="mm")
    if n > len(msg):
        k = popscale(T, t0 + .3 + len(msg) / 26, .3); d.rounded_rectangle((540 - 180 * k, y1 - 150, 540 + 180 * k, y1 - 60), 45, fill=(40, 170, 100))
        if k > .8: d.text((540, y1 - 105), "ENVIAR", font=font(F_BAL, 44), fill=WHITE, anchor="mm")
    return c

def sc_suelta(T):
    t0 = S("G07") - .15; c = patio(T, t0, 1.25, 1.3, .5, .65, 2.5)
    u = ease(clamp((T - t0 - .4) / 1.2))
    ch(c, "nina", 560 - 60 * u, 1060 - 120 * u, 1.15 - .45 * u, T, None, "serio", look=(0, -.2))
    brazo_mama(c, 860, 1560, 1.0, T, apret=0.0); return c

def sc_cruza(T):
    t0 = t_("G07", "Cruza") - .15; c = patio(T, t0, 1.15, 1.2, .5, .62, 2)
    u = clamp((T - t0) / 1.3); x = 180 + 330 * u; y = 1230 - 18 * abs(math.sin(T * 9))
    ch(c, "otra", 760, 1200, .6, T, None, "llora", look=(-.5, .2))
    ch(c, "nina", x, y, .6, T, None, "serio", look=(.6, 0))
    ninos_senalan(c, T, 760, 1260, t0 - 1, 1420, .8); return c

def sc_delante(T):
    t0 = t_("G07", "delante") - .15; c = patio(T, t0, 1.45, 1.55, .5, .6, 2)
    ch(c, "otra", 700, 1000, .9, T, None, "llora", look=(-.3, .3))
    ch(c, "nina", 470, 1130, 1.15, T, None, "serio", look=(0, 0), brow_l=(-.4, -.6), brow_r=(-.4, -.6), mano_i=(-430, 240), mano_d=(430, 240), grip_i=0, grip_d=0)
    return c

def sc_grito(T):
    t0 = S("G08") - .05; c = patio(T, t0, 2.1, 2.2, .45, .55, 2); tinte(c, (255, 240, 200), 30)
    ch(c, "nina", 540, 1060, 1.7, T, "G08", "llora", look=(0, 0), lagrimas=.6, brow_l=(-.3, -.5), brow_r=(-.3, -.5))
    anillos(c, T, t0, 540, 1160, WHITE)
    if T < t0 + .12: tinte(c, (255, 255, 255), int(230 * (1 - (T - t0) / .12)))
    return c

def sc_primera(T):
    t0 = S("G09") - .15; c = patio(T, t0, 1.5, 1.58, .45, .6, 2.5); tinte(c, (40, 20, 10), 40)
    ch(c, "nina", 520, 1060, 1.15, T, None, "triste", look=(.3, .2))
    brazo_mama(c, 880, 1600, 1.0, T, apret=.6 + .4 * math.sin(T * 30))
    etiqueta(c, T, t0 + .3, "1ª VEZ EN 365 DÍAS", 540, 470, (40, 170, 100), WHITE, 44); return c

def sc_valor(T):
    t0 = S("G10") - .15; c = patio(T, t0, 1.05, 1.18, .3 + .4 * clamp((T - t0) / 3), .55, 3); tinte(c, (10, 10, 30), 120)
    ch(c, "nina", 540, 1180, .5, T, None, "serio", mano_i=(-430, 240), mano_d=(430, 240), grip_i=0, grip_d=0)
    d = ImageDraw.Draw(c); k = popscale(T, t0 + .05, .35)
    for i, l in enumerate(("¿TÚ HABRÍAS TENIDO", "ESE VALOR?")): text(d, (540, 620 + i * 130), l, 100 * max(k, .01), WHITE if i == 0 else YEL, stroke=11)
    d.rounded_rectangle((90, 920, 990, 1030), 56, fill=(250, 250, 252), outline=NARANJA, width=6)
    txt = "Yo a su edad no..."[: int(max(0, T - t0 - .4) * 13)]
    d.text((150, 975), txt, font=font(F_UI, 42), fill=(110, 110, 130), anchor="lm")
    if int(T * 3) % 2: d.line((156 + d.textlength(txt, font=font(F_UI, 42)), 948, 156 + d.textlength(txt, font=font(F_UI, 42)), 1002), fill=(40, 40, 60), width=5)
    return c

def sc_por_que(T):
    t0 = S("G11") - .15; c = patio(T, t0, 1.85, 1.95, .62, .58, 2); tinte(c, (20, 10, 40), 60)
    ch(c, "otra", 540, 1080, 1.5, T, "G11", "llora", look=(-.4, .2), lagrimas=.7); return c

def sc_porque(T):
    t0 = S("G12") - .15; c = patio(T, t0, 1.6, 1.7, .4, .58, 2)
    ch(c, "nina", 360, 1080, 1.2, T, "G12", "triste", look=(.6, .1))
    nota_x(c, 790, 1060, .55, 6, 1.0, 1.0, T); return c

def sc_nadie(T):
    t0 = S("G13") - .15; c = patio(T, t0, 1.15, 1.22, .5, .62, 3); tinte(c, (40, 30, 90), 120); tinte(c, (240, 120, 60), 25)
    ch(c, "otra", 540, 1200, .6, T, None, "triste", look=(0, .4))
    d = ImageDraw.Draw(c); d.rounded_rectangle((330, 1410, 750, 1450), 10, fill=(110, 76, 54), outline=OL, width=4)
    etiqueta(c, T, t0 + .3, "NADIE VIENE A BUSCARLA", 540, 470, NAVY, WHITE, 40); return c

def sc_llamada(T):
    t0 = t_("G13", "madre") - .15; c = Image.new("RGBA", (W, H), (18, 18, 30, 255))
    d, (x0, y0, x1, y1) = movil(c, 540, 1000, .95)
    d.rectangle((x0, y0, x1, y1), fill=(40, 44, 60)); d.ellipse((440, y0 + 200, 640, y0 + 400), fill=(90, 100, 130))
    d.text((540, y0 + 480), "Mamá de la niña", font=font(F_BAL, 46), fill=WHITE, anchor="mm")
    dots = "." * (1 + int(T * 3) % 3)
    d.text((540, y0 + 550), ("Llamando" + dots) if T < t_("G13", "contesta") else "Sin respuesta", font=font(F_UI, 36), fill=(200, 200, 210) if T < t_("G13", "contesta") else (255, 110, 110), anchor="mm")
    d.ellipse((480, y1 - 220, 600, y1 - 100), fill=(220, 50, 60)); return c

def sc_manga(T):
    t0 = t_("G13", "manga") - .15; c = cuarto(T, t0, 1.35, 1.42, .5, .6, 2); tinte(c, (30, 20, 60), 80)
    ch(c, "nina", 420, 1120, 1.05, T, None, "triste", look=(.4, -.5), mano_d=(330, -120 + 20 * math.sin(T * 14)), grip_d=.6)
    brazo_mama(c, 900, 1420 + 14 * math.sin(T * 14), 1.0, T); return c

def sc_puede(T):
    t0 = S("G14") - .15; c = cuarto(T, t0, 1.8, 1.9, .45, .55, 2); tinte(c, (30, 20, 60), 70)
    ch(c, "nina", 540, 1060, 1.55, T, "G14", "triste", look=(0, -.6), brillo=1, brow_l=(.6, .8), brow_r=(.6, .8)); return c

def tarjeta(c, cx, cy, w, h, titulo, sub, col, icono, k, hi, dim, rot):
    if k <= 0: return
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = .6 + .4 * k
    ww, hh = w * s, h * s; a = 120 if dim else 250
    d.rounded_rectangle((cx - ww / 2, cy - hh / 2, cx + ww / 2, cy + hh / 2), 40, fill=col + (a,), outline=WHITE, width=12 if hi else 5)
    ic = cy - hh / 2 + 130 * s
    if icono == "casa":
        d.polygon([(cx - 80 * s, ic), (cx, ic - 70 * s), (cx + 80 * s, ic)], fill=WHITE); d.rectangle((cx - 60 * s, ic, cx + 60 * s, ic + 80 * s), fill=WHITE)
        d.rectangle((cx - 16 * s, ic + 30 * s, cx + 16 * s, ic + 80 * s), fill=col)
    else:
        d.rounded_rectangle((cx - 45 * s, ic - 70 * s, cx + 45 * s, ic + 80 * s), 16, fill=WHITE); d.rectangle((cx - 32 * s, ic - 48 * s, cx + 32 * s, ic + 50 * s), fill=col)
    if k > .8:
        text(d, (cx, cy + 40 * s), titulo, 64, WHITE, stroke=8)
        for i, l in enumerate(sub): text(d, (cx, cy + 120 * s + i * 46), l, 34, (240, 240, 250), "mm", F_UI, stroke=5)
    c.alpha_composite(im.rotate(rot, center=(cx, cy), resample=Image.BICUBIC))

def sc_final(T):
    s0 = S("G15") - .3; ta, tb = t_("G15", "dejas") - .45, t_("G15", "llamas") - .4
    hiA = ta <= T < tb; hiB = T >= tb
    c = base("bg_puerta_casa", T, s0, 1.2, 1.26, .5, .55, 6); tinte(c, (10, 10, 40), 170)
    d = ImageDraw.Draw(c); text(d, (540, 430), "ESTA NOCHE, ¿QUÉ HACES?", 72 * max(popscale(T, s0, .4), .01), YEL, stroke=9)
    tarjeta(c, 300, 920, 440, 560, "QUE DUERMA", ["en tu casa"], (230, 120, 60), "casa", ease(clamp((T - ta) / .3)), hiA, hiB, 3)
    tarjeta(c, 780, 920, 440, 560, "LLAMO", ["a su familia"], (70, 110, 180), "tel", ease(clamp((T - tb) / .3)), hiB, hiA, -3)
    return c

def zoom_de(fn, z, fx, fy):
    def g(T):
        c = fn(T); cc = c.resize((int(W * z), int(H * z)), Image.BILINEAR)
        ox = (cc.width - W) * fx; oy = (cc.height - H) * fy; return cc.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
    return g
sc_chat_z = zoom_de(sc_chat, 1.45, .5, .38)
def sc_sola_cerca(T):
    t0 = t_("G04", "medio") - .15; c = patio(T, t0, 1.7, 1.78, .5, .6, 2); tinte(c, (20, 20, 40), 40)
    ch(c, "otra", 540, 1100, 1.1, T, None, "triste", look=(.4, .3), lagrimas=.4); return c
sc_manda_z = zoom_de(sc_manda, 1.35, .5, .62)

# ------------------------------------------------------------------ montaje
SCENES = [
    (0, sc_silencio),
    (t_("G01", "Hoy") - .12, sc_hablo),
    (t_("G01", "defender") - .15, sc_defiende),
    (S("G02") - .15, sc_chat),
    (t_("G02", "Que") - .15, sc_chat_z),
    (S("G03") - .15, sc_cien),
    (t_("G03", "mañana") - .15, sc_puerta),
    (S("G04") - .15, sc_mesa_vacia),
    (t_("G04", "hija") - .15, sc_sola_patio),
    (t_("G04", "medio") - .15, sc_sola_cerca),
    (t_("G04", "señalándola") - .15, sc_senalan),
    (S("G05") - .15, sc_otra_dice),
    (S("G06") - .15, sc_manda),
    (t_("G06", "nadie") - .15, sc_manda_z),
    (S("G07") - .15, sc_suelta),
    (t_("G07", "Cruza") - .15, sc_cruza),
    (t_("G07", "delante") - .15, sc_delante),
    (S("G08") - .05, sc_grito),
    (S("G09") - .15, sc_primera),
    (S("G10") - .15, sc_valor),
    (S("G11") - .15, sc_por_que),
    (S("G12") - .15, sc_porque),
    (S("G13") - .15, sc_nadie),
    (t_("G13", "madre") - .15, sc_llamada),
    (t_("G13", "manga") - .15, sc_manga),
    (S("G14") - .15, sc_puede),
    (S("G15") - .3, sc_final),
]
NOTRANS = set()
NOTRANS.add([i for i, (t, f) in enumerate(SCENES) if f is sc_grito][0])
IMPACTS = [t_("G01", "Hoy"), t_("G04", "señalándola"), S("G08"), t_("G13", "contesta"), S("G15")]
SHOUT = S("G08") - .02; SHOUTD = .4                    # fallo 1: el grito revienta la imagen
TEAR = t_("G04", "señalándola") - .05; TEARD = .3      # fallo 2: imagen rasgada al señalarla
NOSIG = t_("G13", "contesta") - .05; NOSIGD = .35      # fallo 3: «sin señal» al no contestar
MIC = S("G05") + .2; MICD = .12

def core(T):
    idx = max(i for i, (t, f) in enumerate(SCENES) if T >= t)
    t0, fn = SCENES[idx]
    c = fn(T)
    u = (T - t0) / .22
    if idx > 0 and idx not in NOTRANS and u < 1:   # empujón lateral (nuevo en esta parte)
        e = ease(u); prev = SCENES[idx - 1][1](T); dx = int(W * e)
        out = Image.new("RGBA", (W, H)); out.paste(prev, (-dx, 0)); out.paste(c, (W - dx, 0)); c = out
    punch = sum(.03 * math.exp(-(T - ch_[0]) * 9) for ch_ in R.CH if 0 <= T - ch_[0] < .5)
    zz = 1 + punch + .02 * ((T - t0) / 6 % 1)
    if zz > 1.002:
        cc = c.resize((int(W * zz), int(H * zz)), Image.BILINEAR)
        ox = (cc.width - W) / 2 + 6 * math.sin(T * .7); oy = (cc.height - H) / 2 + 5 * math.cos(T * .5)
        c = cc.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
    amp = sum(14 * math.exp(-(T - ti) * 7) for ti in IMPACTS if 0 <= T - ti < .7) + (26 * math.exp(-(T - SHOUT) * 5) if 0 <= T - SHOUT < .8 else 0)
    if amp > .6:
        cc = c.resize((int(W * 1.06), int(H * 1.06)), Image.BILINEAR)
        ox = (cc.width - W) / 2 + amp * math.sin(T * 95); oy = (cc.height - H) / 2 + amp * math.cos(T * 71)
        c = cc.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
    c.alpha_composite(R.VIG); c.alpha_composite(R.grains()[int(T * 24) % 4])
    draw_hud(c, T)
    if T < S("G15") + .2: R.draw_caption(c, T)
    return c

def frame(T):
    c = core(T)
    if SHOUT <= T < SHOUT + SHOUTD:
        a = np.array(c.convert("RGB")); u = (T - SHOUT) / SHOUTD; o = int(40 * (1 - u)) + 4
        b = a.copy(); b[:, :, 0] = np.roll(a[:, :, 0], o, axis=1); b[:, :, 2] = np.roll(a[:, :, 2], -o, axis=0)
        for k in range(5):
            y = int((k * 397 + T * 3000) % H); b[y:y + 30] = np.roll(b[y:y + 30], 90, axis=1)
        c = Image.fromarray(b).convert("RGBA")
    elif TEAR <= T < TEAR + TEARD:
        c = glitch(c, T, 1.1, 9)
    elif NOSIG <= T < NOSIG + NOSIGD:
        a = np.array(c.convert("RGB")).astype("int16"); rng = np.random.default_rng(int(T * 100))
        n = rng.integers(0, 255, (H // 4, W // 4, 1)).repeat(4, 0).repeat(4, 1); a = (a * .35 + n * .65).clip(0, 255).astype("uint8")
        c = Image.fromarray(a).convert("RGBA"); d = ImageDraw.Draw(c)
        d.rounded_rectangle((300, 880, 780, 1040), 20, fill=(0, 0, 0, 200)); d.text((540, 960), "SIN SEÑAL", font=font(F_BAL, 72), fill=WHITE, anchor="mm")
    elif MIC <= T < MIC + MICD:
        c = glitch(c, T, .5, 4)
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
