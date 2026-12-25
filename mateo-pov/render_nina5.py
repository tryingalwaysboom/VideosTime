"""Serie «La niña que escribía en vez de hablar» · Parte 5. Uso: render_nina1.py still t.. | scenes [i..] | info"""
import os, sys, math, json, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_nina5"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_nina5")
sys.path.insert(0, HERE); sys.path.append(os.path.join(HERE, "..", "taller-pov"))
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import actores_r as A

R.LAY = os.path.join(HERE, "layers"); R.layer.cache_clear(); R.scaled.cache_clear()
TMP = os.path.join(HERE, "tmp_nina5"); os.makedirs(TMP, exist_ok=True)
W, H, FPS = R.W, R.H, R.FPS
put, bg, text, panel, stamp, etiqueta = R.put, R.bg, R.text, R.panel, R.stamp, R.etiqueta
ease, clamp, popscale, back, font = R.ease, R.clamp, R.popscale, R.back, R.font
F_ANTON, F_UI = R.F_ANTON, R.F_UI
YEL, WHITE, OL = R.YEL, R.WHITE, R.OL
ROSA = (240, 90, 110); VERDE = (70, 190, 130); AZ = (90, 140, 230); ROJO = (226, 60, 70)
NAVY = (30, 30, 52); PI_ = math.pi
F_ESC = os.path.join(HERE, "fonts", "Andika-Bold.ttf"); F_BAL = os.path.join(HERE, "fonts", "Baloo2-ExtraBold.ttf"); F_HAND = os.path.join(HERE, "fonts", "Caveat.ttf")
INK = (40, 50, 140)

R.GAP.update({"G02": .3, "G03": .35, "G04": .3, "G05": .4, "G06": .4, "G07": .3, "G08": .35, "G09": .35, "G10": .4, "G11": .35, "G12": .35, "G13": .4})
R.TL, R.TOTAL = R.timeline()
R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}
R.CH = R.chunks(); TL = R.TL
R.TOTAL = math.ceil(R.TL["G13"][1] + .25); TOTAL = R.TOTAL      # segundos enteros
S, E, WT = R.S, R.E, R.WT
R.NOMBRE = {"H": "TU HIJA", "P": "EL POLICÍA", "O": "LA HIJA DE LA MAESTRA"}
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


# ------------------------------------------------------------------ Parte 5: comisaría, letra de adulto, la hija de la maestra
def comi(T, t0, z0=1.0, z1=1.08, fx=.5, fy=.5, dur=3): return base("bg_comisaria", T, t0, z0, z1, fx, fy, dur)

def lupa(c, cx, cy, r, src, z=1.8):
    """Lupa real: amplía lo que hay debajo dentro del círculo."""
    box = (int(cx - r / z), int(cy - r / z), int(cx + r / z), int(cy + r / z))
    sub = src.crop(box).resize((int(2 * r), int(2 * r)), Image.BICUBIC)
    m = Image.new("L", sub.size, 0); ImageDraw.Draw(m).ellipse((0, 0, sub.width - 1, sub.height - 1), fill=255)
    c.paste(sub, (int(cx - r), int(cy - r)), m); d = ImageDraw.Draw(c)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(40, 40, 50), width=26); d.ellipse((cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14), outline=(180, 180, 190), width=6)
    a = math.radians(45); x0, y0 = cx + r * math.cos(a), cy + r * math.sin(a)
    d.line((x0, y0, x0 + 230, y0 + 230), fill=(60, 40, 30), width=56); d.line((x0, y0, x0 + 230, y0 + 230), fill=OL, width=4)

def examen(c, cx, cy, s, rot, marcas=1.0, no=False):
    im = Image.new("RGBA", (int(560 * s) + 60, int(760 * s) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w, h = 560 * s, 760 * s; o = 30
    d.rectangle((o, o, o + w, o + h), fill=(252, 252, 248), outline=(170, 170, 180), width=max(2, int(4 * s)))
    d.text((o + 30 * s, o + 50 * s), "EXAMEN · 1º B", font=font(F_BAL, int(34 * s)), fill=(60, 60, 80), anchor="lm")
    for k in range(8):
        y = o + (130 + k * 76) * s; d.line((o + 40 * s, y, o + w - 120 * s, y), fill=(150, 160, 190), width=max(2, int(5 * s)))
        if k / 8 < marcas:
            if k % 3 == 1: d.line((o + w - 90 * s, y - 24 * s, o + w - 40 * s, y + 20 * s), fill=(214, 30, 44), width=max(3, int(8 * s))); d.line((o + w - 40 * s, y - 24 * s, o + w - 90 * s, y + 20 * s), fill=(214, 30, 44), width=max(3, int(8 * s)))
            else: d.line((o + w - 95 * s, y, o + w - 75 * s, y + 18 * s, o + w - 35 * s, y - 26 * s), fill=(214, 30, 44), width=max(3, int(8 * s)))
    if no: d.text((o + w * .55, o + h * .82), "NO", font=font(F_HAND, int(200 * s)), fill=(222, 30, 44), anchor="mm")
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def reloj(c, cx, cy, r, T, rapido=1.0):
    d = ImageDraw.Draw(c); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(250, 248, 240), outline=OL, width=12)
    for k in range(12):
        a = k * PI_ / 6; d.line((cx + .82 * r * math.sin(a), cy - .82 * r * math.cos(a), cx + .92 * r * math.sin(a), cy - .92 * r * math.cos(a)), fill=OL, width=8)
    am = T * 6 * rapido; ah = am / 12 + 4.6
    d.line((cx, cy, cx + .55 * r * math.sin(ah), cy - .55 * r * math.cos(ah)), fill=OL, width=18)
    d.line((cx, cy, cx + .82 * r * math.sin(am), cy - .82 * r * math.cos(am)), fill=(206, 22, 36), width=10); d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=OL)

def burbuja_chat(c, x0, y0, w, txt, col, k, lado="der", hi=False, dim=False, sub=None):
    if k <= 0: return
    d = ImageDraw.Draw(c); h = 230 if sub else 150; ww = w * k
    x1 = x0 + ww if lado == "izq" else x0 + w; xa = x0 if lado == "izq" else x0 + w - ww
    d.rounded_rectangle((xa, y0, x1, y0 + h), 46, fill=col + (110 if dim else 240,), outline=WHITE, width=10 if hi else 4)
    tip = [(x1 - 10, y0 + h - 30), (x1 + 40, y0 + h + 20), (x1 - 70, y0 + h - 6)] if lado == "der" else [(xa + 10, y0 + h - 30), (xa - 40, y0 + h + 20), (xa + 70, y0 + h - 6)]
    d.polygon(tip, fill=col + (110 if dim else 240,))
    if k > .8:
        text(d, ((xa + x1) / 2, y0 + 70), txt, 70 * (1.05 if hi else 1), WHITE, stroke=8)
        if sub:
            for i, l in enumerate(sub): text(d, ((xa + x1) / 2, y0 + 140 + i * 46), l, 38, (230, 240, 255), "mm", F_UI, stroke=5)

CX0, CY0, CX1, CY1 = 40, 150, 1040, 322
def barra5():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((CX0, CY0 + 8, CX1, CY1 + 10), 18, fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((CX0, CY0, CX1, CY1), 18, fill=(18, 28, 52, 245), outline=(80, 140, 230), width=5)
    d.line((CX0 + 20, CY0 + 82, CX1 - 20, CY0 + 82), fill=(50, 70, 110), width=2)
    return im
_BB5 = barra5()
def draw_hud(c, T):
    if T >= S("G13") - .3: return
    if T < .3:
        k = ease(T / .3); c.alpha_composite(_BB5.crop((0, 0, W, 360)), (0, int(-360 * (1 - k)))); return
    c.alpha_composite(_BB5); d = ImageDraw.Draw(c); y1 = CY0 + 42
    d.rounded_rectangle((CX0 + 24, y1 - 26, CX0 + 174, y1 + 26), 14, fill=(80, 140, 230))
    d.text((CX0 + 99, y1 + 2), "PARTE 5", font=font(F_BAL, 30), fill=WHITE, anchor="mm")
    d.text((CX0 + 196, y1 + 4), "LA NIÑA QUE ESCRIBÍA", font=font(F_BAL, 36), fill=WHITE, anchor="lm")
    y2 = CY0 + 126; gris = (150, 170, 210)
    d.text((CX0 + 30, y2 - 22), "LETRA DE LOS «NO»", font=font(F_BAL, 19), fill=gris, anchor="lm")
    d.text((CX0 + 30, y2 + 16), "ADULTO" if T >= t_("G02", "adulto") - .1 else "¿?", font=font(F_BAL, 46), fill=(255, 90, 100) if T >= t_("G02", "adulto") - .1 else WHITE, anchor="lm")
    d.text((CX0 + 330, y2 - 22), "QUIÉN ESCRIBE EN ROJO", font=font(F_BAL, 19), fill=gris, anchor="lm")
    d.text((CX0 + 330, y2 + 16), "MAESTRA" if T >= S("G04") - .1 else "¿?", font=font(F_BAL, 46), fill=(255, 90, 100) if T >= S("G04") - .1 else WHITE, anchor="lm")
    left = 14 * 3600 + 32 * 60 + 10 - int(T * 37)
    d.text((CX0 + 660, y2 - 22), "VUELVE A CLASE EN", font=font(F_BAL, 19), fill=gris, anchor="lm")
    d.text((CX0 + 660, y2 + 16), f"{left // 3600:02d}:{left // 60 % 60:02d}:{left % 60:02d}", font=font(F_BAL, 46), fill=YEL, anchor="lm")

# ------------------------------------------------------------------ escenas
def sc_lupa(T):
    """Fotograma 0: la lupa ya se mueve sobre un «NO» rojo."""
    c = madera(T, (70, 56, 50)); nota_no(c, 540, 960, 820, 600, -4, 0, 1.0, 110)
    src = c.copy(); u = ease(clamp(T / 1.6)); lupa(c, 360 + 320 * u, 940 + 40 * math.sin(T * 3), 250, src, 1.9)
    return c

def sc_poli_mira(T):
    t0 = t_("G01", "dice") - .15; c = comi(T, t0, 1.15, 1.25, .5, .6, 2.5)
    ch(c, "policia", 540, 1060, 1.05, T, None, "serio", look=(0, .7), brow_l=(-.3, .6), brow_r=(-.3, .6))
    nota_no(c, 540, 1440, 380, 280, 3, 1, 1.0, 46); return c

def sc_poli_habla(T):
    t0 = S("G02") - .15; c = comi(T, t0, 1.45, 1.55, .5, .5, 2)
    ch(c, "policia", 540, 1080, 1.35, T, "G02", "serio", look=(0, 0)); return c

def sc_adulto(T):
    t0 = t_("G02", "adulto") - .15; c = Image.new("RGBA", (W, H), (22, 24, 36, 255)); d = ImageDraw.Draw(c)
    d.line((540, 420, 540, 1400), fill=WHITE, width=6)
    pagina_corazon(c, 280, 860, 440, 380, -3, ["no"], 1.0, 220, True)
    nota_no(c, 800, 860, 440, 330, 4, 3, 1.0, 60)
    text(d, (280, 1150), "NIÑA", 70, (130, 230, 150), stroke=8); text(d, (800, 1150), "ADULTO", 70, (255, 110, 120), stroke=8)
    stamp(c, T, t0 + .25, "LETRA DE ADULTO", 540, 560, ROJO, -6, 100); return c

def sc_rojo(T):
    t0 = t_("G02", "rojo") - .15; c = madera(T, (100, 80, 64))
    for i in range(5):
        u = clamp((T - t0 - i * .08) / .25)
        if u > 0: examen(c, 260 + i * 140, 980 - 80 * (1 - u) + (i % 2) * 60, .9, -14 + i * 7, 1.0)
    etiqueta(c, T, t0 + .1, "EN ROJO · CADA DÍA", 540, 440, ROJO, WHITE, 46); return c

def sc_quien(T):
    t0 = S("G03") - .15; c = Image.new("RGBA", (W, H), (30, 6, 12, 255)); d = ImageDraw.Draw(c)
    k = popscale(T, t0, .35)
    for i, l in enumerate(("¿QUIÉN", "ESCRIBE EN ROJO", "EN UN COLE?")): text(d, (540, 760 + i * 140), l, 112 * max(k, .01), (255, 70, 80) if i == 1 else WHITE, stroke=10)
    rotulador(c, 540 + 30 * math.sin(T * 5), 1280, .9, -10 + 8 * math.sin(T * 3), True); return c

def sc_maestra_corrige(T):
    t0 = S("G04") - .15; c = mesa_m(T, t0, 1.15, 1.22, .45, .55, 2)
    ch(c, "maestra", 420, 1030, .95, T, None, "serio", look=(.4, .7), mano_d=(260, 540), grip_d=.7)
    examen(c, 680, 1400, .6, 8, clamp((T - t0) / 1.2)); rotulador(c, 640, 1300, .45, 60, False)
    stamp(c, T, t0 + .2, "LA MAESTRA", 540, 520, ROJO, -6, 110); return c

def sc_misma(T):
    t0 = t_("G04", "corrige") - .15; c = Image.new("RGBA", (W, H), (22, 20, 34, 255)); d = ImageDraw.Draw(c)
    examen(c, 300, 900, .8, -4, 1.0, True); nota_no(c, 800, 900, 420, 310, 5, 2, 1.0, 56)
    if T > t0 + .4:
        k = popscale(T, t0 + .4, .3); d.line((420, 1060, 680, 1000), fill=YEL, width=int(10 * max(k, .1)))
        stamp(c, T, t0 + .5, "MISMA LETRA", 540, 1350, ROJO, -6, 110)
    return c

def sc_manda(T):
    t0 = S("G05") - .15; c = cocina(T, t0, 1.2, 1.28, .5, .7, 2); tinte(c, (10, 10, 30), 70)
    d = ImageDraw.Draw(c); w, h = 620, 1000; cx, cy = 540, 1000
    d.rounded_rectangle((cx - w / 2 - 18, cy - h / 2 - 18, cx + w / 2 + 18, cy + h / 2 + 18), 70, fill=(24, 24, 30), outline=OL, width=8)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 56, fill=(240, 236, 228))
    text(d, (cx, cy - 400), "ENVIAR A…", 52, NAVY, stroke=0)
    for i, (n_, col) in enumerate((("Otra madre del cole", (250, 210, 120)), ("Tu hermana", (150, 200, 250)), ("Grupo familia", (180, 230, 170)))):
        y = cy - 280 + i * 150; sel = i == 0 and T > t0 + .6
        d.rounded_rectangle((cx - 260, y, cx + 260, y + 120), 30, fill=(255, 236, 200) if sel else WHITE, outline=(206, 22, 36) if sel else (210, 210, 210), width=5)
        d.ellipse((cx - 240, y + 20, cx - 160, y + 100), fill=col); d.text((cx - 140, y + 60), n_, font=font(F_BAL, 38), fill=NAVY, anchor="lm")
    if T > t0 + .9:
        u = ease(clamp((T - t0 - .9) / .7)); px, py = cx + 200 * u, cy + 300 - 900 * u
        d.polygon([(px - 50, py + 30), (px + 60, py - 40), (px - 10, py + 50)], fill=WHITE, outline=OL)
    return c

def sc_tuyo(T):
    t0 = t_("G05", "Puede") - .1; c = cls(T, t0, 1.2, 1.3, .5, .6, 2); tinte(c, (20, 20, 50), 90)
    ch(c, "nina", 540, 1180, .9, T, None, "triste", look=(0, .8)); d = ImageDraw.Draw(c)
    etiqueta(c, T, t0 + .1, "¿Y SI LE PASA AL TUYO?", 540, 440, YEL, OL, 46); return c

def sc_estrella_poli(T):
    t0 = S("G06") - .15; c = comi(T, t0, 1.2, 1.3, .5, .65, 2)
    ch(c, "policia", 520, 1040, .95, T, None, "serio", look=(.2, .8))
    nota_x(c, 560, 1420, .7, -4, 1.0, 1.0); return c

def sc_estrella_cerca(T):
    t0 = t_("G06", "estrella") - .15; c = Image.new("RGBA", (W, H), (16, 20, 34, 255))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((240, 620, 840, 1220), fill=(255, 200, 60, 120)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(80)))
    estrella(c, 540, 920, 240 * (1 + .05 * math.sin((T - t0) * 8)), 10 - 12 * (T - t0)); return c

def sc_poli_alumna(T):
    t0 = S("G07") - .15; c = comi(T, t0, 1.5, 1.6, .5, .5, 2); tinte(c, (10, 20, 40), 40)
    ch(c, "policia", 540, 1080, 1.35, T, "G07", "serio", look=(0, 0), brow_l=(-.4, .7), brow_r=(-.4, .7)); return c

def sc_foto_hija(T):
    t0 = t_("G07", "hija") - .15; u = clamp((T - t0) / 1.2)
    c = mesa_m(T, t0, 1.5 + 1.8 * ease(u), 1.5 + 1.8 * ease(u), .755, .565, 1); tinte(c, (60, 0, 10), 50)
    estrella(c, 760, 760, 90, 12); stamp(c, T, t0 + .35, "SU HIJA", 540, 1240, ROJO, -6, 120); return c

def sc_dos_caras(T):
    t0 = S("G08") - .15; c = Image.new("RGBA", (W, H), (18, 16, 28, 255))
    L = cls(T, t0, 1.3, 1.35, .5, .5, 2); ch(L, "otra", 540, 1100, 1.0, T, None, "risa", look=(0, .1))
    c.paste(L.crop((270, 0, 810, H)), (0, 0)); tinte(c, (0, 0, 0), 0)
    Rr = Image.new("RGBA", (540, H), (40, 30, 40, 255)); nota_x(Rr, 270, 980, .6, -3, 1.0, 1.0); c.paste(Rr, (540, 0))
    d = ImageDraw.Draw(c); d.line((540, 0, 540, H), fill=WHITE, width=8)
    text(d, (270, 560), "SE REÍA", 70, WHITE, stroke=8); text(d, (810, 560), "PEDÍA AYUDA", 64, YEL, stroke=8); return c

def sc_otra_llora(T):
    t0 = t_("G08", "misma") - .1; c = pasillo(T, t0, 1.6, 1.7, .5, .55, 2); tinte(c, (20, 10, 40), 80)
    ch(c, "otra", 540, 1110, 1.4, T, None, "llora", look=(0, .6), lagrimas=.8); return c

def sc_obliga(T):
    t0 = S("G09") - .15; c = pasillo(T, t0, 1.75, 1.85, .45, .55, 2); tinte(c, (30, 10, 40), 100)
    ch(c, "otra", 540, 1110, 1.5, T, "G09", "llora", look=(0, .4), lagrimas=1.0); return c

def sc_su_cuaderno(T):
    t0 = t_("G09", "escribe") - .15; c = madera(T, (90, 70, 60))
    pagina_corazon(c, 540, 960, 860, 700, -2, ["Mi casa", "Mi mamá y yo"], 1.0, 110, False, 0, T, (80, 80, 90))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); k = clamp((T - t0 - .2) / .3)
    if k > 0: ImageDraw.Draw(lay).text((560, 1000), "NO", font=font(F_HAND, int(480 * (2 - k))), fill=(222, 30, 44, int(235 * k)), anchor="mm"); c.alpha_composite(lay.rotate(-8, center=(540, 1000)))
    etiqueta(c, T, t0 + .1, "SU CUADERNO", 540, 440, ROJO, WHITE, 46); return c

def sc_dime(T):
    t0 = S("G10") - .15; c = comi(T, t0, 1.05, 1.2, .3 + .4 * clamp((T - t0) / 3), .3, 3); tinte(c, (10, 10, 30), 120)
    d = ImageDraw.Draw(c); k = popscale(T, t0 + .05, .35)
    for i, l in enumerate(("¿TÚ LO HABÍAS", "ADIVINADO?")): text(d, (540, 760 + i * 140), l, 118 * max(k, .01), WHITE if i == 0 else YEL, stroke=11)
    d.rounded_rectangle((90, 1080, 900, 1190), 56, fill=(250, 250, 252), outline=(80, 140, 230), width=6)
    txt = "Yo sí, desde la parte..."[: int(max(0, T - t0 - .4) * 13)]
    d.text((150, 1135), txt, font=font(F_UI, 42), fill=(110, 110, 130), anchor="lm")
    if int(T * 3) % 2: d.line((156 + d.textlength(txt, font=font(F_UI, 42)), 1108, 156 + d.textlength(txt, font=font(F_UI, 42)), 1162), fill=(40, 40, 60), width=5)
    return c

def sc_sola(T):
    t0 = S("G11") - .15; c = coche(T, t0, 1.6, 1.7, .4, .55, 2)
    ch(c, "nina", 520, 1100, 1.35, T, "G11", "triste", look=(.3, .3), lagrimas=.3); return c

def sc_reloj(T):
    t0 = S("G12") - .15; c = Image.new("RGBA", (W, H), (16, 14, 26, 255)); reloj(c, 540, 860, 300, T, 30)
    d = ImageDraw.Draw(c); text(d, (540, 1290), "MAÑANA · 9:00", 96, YEL, stroke=10); return c

def sc_mesa_nota(T):
    t0 = t_("G12", "mesa") - .15; c = mesa_m(T, t0, 1.25, 1.4, .5, .62, 2); tinte(c, (20, 10, 30), 70)
    d = ImageDraw.Draw(c); d.polygon([(420, 1290), (680, 1270), (700, 1370), (440, 1390)], fill=(252, 250, 240), outline=OL)
    d.line((560, 1280, 570, 1380), fill=(200, 200, 200), width=3); return c

def sc_nombre(T):
    t0 = t_("G12", "nombre") - .15; c = madera(T, (60, 30, 30)); tinte(c, (40, 0, 10), 60)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((150, 560, 930, 1340), fill=(252, 252, 246), outline=(170, 170, 180), width=5)
    for k in range(1, 10): d.line((170, 560 + k * 78, 910, 560 + k * 78), fill=(206, 216, 236), width=2)
    d.text((540, 760), "NO", font=font(F_HAND, 300), fill=(222, 30, 44), anchor="mm")
    j = 6 * math.sin(T * 50); d.rounded_rectangle((260 + j, 1020, 820 + j, 1150), 20, fill=(222, 30, 44))
    for x in range(280, 800, 40): d.line((x + j, 1040, x + 30 + j, 1130), fill=(150, 10, 20), width=10)
    c.alpha_composite(im.rotate(4, center=(540, 950), resample=Image.BICUBIC))
    etiqueta(c, T, t0 + .1, "EL NOMBRE DE TU HIJA", 540, 440, ROJO, WHITE, 44); return c

def sc_final(T):
    s0 = S("G13") - .3; ta, tb = t_("G13", "cuentas") - .5, t_("G13", "proteges") - .4
    hiA = ta <= T < tb; hiB = T >= tb
    c = cocina(T, s0, 1.3, 1.36, .5, .7, 6); tinte(c, (0, 0, 0), 170)
    d = ImageDraw.Draw(c); text(d, (540, 420), "¿QUÉ HACES ESTA NOCHE?", 78 * max(popscale(T, s0, .4), .01), YEL, stroke=9)
    burbuja_chat(c, 80, 560, 900, "LO CUENTO A TODAS", (200, 40, 56), ease(clamp((T - ta) / .3)), "der", hiA, hiB, ["+ Todas sabrán quién es", "- Su hija paga el escándalo"])
    burbuja_chat(c, 100, 930, 900, "LA PROTEJO Y ESPERO", (40, 110, 170), ease(clamp((T - tb) / .3)), "izq", hiB, hiA, ["+ La otra niña está a salvo", "- Mañana vuelve a clase"])
    return c

# ------------------------------------------------------------------ montaje
SCENES = [
    (0, sc_lupa),
    (t_("G01", "dice") - .15, sc_poli_mira),
    (S("G02") - .15, sc_poli_habla),
    (t_("G02", "adulto") - .15, sc_adulto),
    (t_("G02", "rojo") - .15, sc_rojo),
    (S("G03") - .15, sc_quien),
    (S("G04") - .15, sc_maestra_corrige),
    (t_("G04", "corrige") - .15, sc_misma),
    (S("G05") - .15, sc_manda),
    (t_("G05", "Puede") - .1, sc_tuyo),
    (S("G06") - .15, sc_estrella_poli),
    (t_("G06", "estrella") - .15, sc_estrella_cerca),
    (S("G07") - .15, sc_poli_alumna),
    (t_("G07", "hija") - .15, sc_foto_hija),
    (S("G08") - .15, sc_dos_caras),
    (t_("G08", "misma") - .1, sc_otra_llora),
    (S("G09") - .15, sc_obliga),
    (t_("G09", "escribe") - .15, sc_su_cuaderno),
    (S("G10") - .15, sc_dime),
    (S("G11") - .15, sc_sola),
    (S("G12") - .15, sc_reloj),
    (t_("G12", "mesa") - .15, sc_mesa_nota),
    (t_("G12", "nombre") - .15, sc_nombre),
    (S("G13") - .3, sc_final),
]
NOTRANS = set()
IMPACTS = [t_("G02", "adulto"), S("G04"), t_("G07", "hija"), t_("G08", "misma"), t_("G12", "nombre"), S("G13")]
VHS = t_("G02", "adulto") - .05; VHSD = .35          # fallo 1: barrido VHS en «adulto»
RGB0 = S("G04") - .05; RGBD = .3                      # fallo 2: canales separados en «la maestra»
TEAR = t_("G12", "nombre") - .05; TEARD = .45         # fallo 3: imagen rasgada en «el nombre de tu hija»
MIC = t_("G09", "obliga"); MICD = .12

def core(T):
    idx = max(i for i, (t, f) in enumerate(SCENES) if T >= t)
    t0, fn = SCENES[idx]
    c = fn(T)
    u = (T - t0) / .22
    if idx > 0 and u < 1:   # iris desde el centro (nuevo en esta parte)
        e = ease(u); prev = SCENES[idx - 1][1](T); m = Image.new("L", (W, H), 0); r = 1150 * e
        ImageDraw.Draw(m).ellipse((540 - r, 960 - r, 540 + r, 960 + r), fill=255); c = Image.composite(c, prev, m)
    punch = sum(.03 * math.exp(-(T - ch_[0]) * 9) for ch_ in R.CH if 0 <= T - ch_[0] < .5)
    zz = 1 + punch + .02 * ((T - t0) / 6 % 1)
    if zz > 1.002:
        cc = c.resize((int(W * zz), int(H * zz)), Image.BILINEAR)
        ox = (cc.width - W) / 2 + 6 * math.sin(T * .7); oy = (cc.height - H) / 2 + 5 * math.cos(T * .5)
        c = cc.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
    amp = sum(14 * math.exp(-(T - ti) * 7) for ti in IMPACTS if 0 <= T - ti < .7)
    if amp > .6:
        cc = c.resize((int(W * 1.04), int(H * 1.04)), Image.BILINEAR)
        ox = (cc.width - W) / 2 + amp * math.sin(T * 95); oy = (cc.height - H) / 2 + amp * math.cos(T * 71)
        c = cc.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
    c.alpha_composite(R.VIG); c.alpha_composite(R.grains()[int(T * 24) % 4])
    draw_hud(c, T)
    if T < S("G13") + .2: R.draw_caption(c, T)
    return c

def frame(T):
    c = core(T)
    if VHS <= T < VHS + VHSD:
        a = np.array(c.convert("RGB")); y0 = int(H * ((T - VHS) / VHSD)); band = slice(max(0, y0 - 160), min(H, y0 + 160))
        a[band] = np.roll(a[band], 70, axis=1); a[band] = (a[band].astype("int16") + 30).clip(0, 255).astype("uint8")
        a[::4] = (a[::4] * .75).astype("uint8"); c = Image.fromarray(a).convert("RGBA")
    elif RGB0 <= T < RGB0 + RGBD:
        a = np.array(c.convert("RGB")); o = int(24 * math.sin(PI_ * (T - RGB0) / RGBD)) + 6
        b = a.copy(); b[:, :, 0] = np.roll(a[:, :, 0], o, axis=1); b[:, :, 2] = np.roll(a[:, :, 2], -o, axis=1); c = Image.fromarray(b).convert("RGBA")
    elif TEAR <= T < TEAR + TEARD:
        c = glitch(c, T, 1.2, 7)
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
