"""Serie «La niña que escribía en vez de hablar» · Parte 4. Uso: render_nina1.py still t.. | scenes [i..] | info"""
import os, sys, math, json, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_nina4"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_nina4")
sys.path.insert(0, HERE); sys.path.append(os.path.join(HERE, "..", "taller-pov"))
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import actores_r as A

R.LAY = os.path.join(HERE, "layers"); R.layer.cache_clear(); R.scaled.cache_clear()
TMP = os.path.join(HERE, "tmp_nina4"); os.makedirs(TMP, exist_ok=True)
W, H, FPS = R.W, R.H, R.FPS
put, bg, text, panel, stamp, etiqueta = R.put, R.bg, R.text, R.panel, R.stamp, R.etiqueta
ease, clamp, popscale, back, font = R.ease, R.clamp, R.popscale, R.back, R.font
F_ANTON, F_UI = R.F_ANTON, R.F_UI
YEL, WHITE, OL = R.YEL, R.WHITE, R.OL
ROSA = (240, 90, 110); VERDE = (70, 190, 130); AZ = (90, 140, 230); ROJO = (226, 60, 70)
NAVY = (30, 30, 52); PI_ = math.pi
F_ESC = os.path.join(HERE, "fonts", "Andika-Bold.ttf"); F_BAL = os.path.join(HERE, "fonts", "Baloo2-ExtraBold.ttf"); F_HAND = os.path.join(HERE, "fonts", "Caveat.ttf")
INK = (40, 50, 140)

R.GAP.update({"G02": .35, "G03": .45, "G04": .5, "G05": .5, "G06": .55, "G07": .4, "G08": .5, "G09": .45, "G10": .5, "G11": .45, "G12": .5, "G13": .5})
R.TL, R.TOTAL = R.timeline()
R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}
R.CH = R.chunks(); TL = R.TL
R.TOTAL = math.ceil(R.TL["G13"][1] + .25); TOTAL = R.TOTAL      # segundos enteros
S, E, WT = R.S, R.E, R.WT
R.NOMBRE = {"H": "TU HIJA", "X": "LA OTRA NIÑA"}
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

CX0, CY0, CX1, CY1 = 40, 150, 1040, 322
def barra4():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((CX0, CY0 + 8, CX1, CY1 + 10), 22, fill=(0, 0, 0, 140))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((CX0, CY0, CX1, CY1), 22, fill=(246, 240, 228, 245), outline=(206, 22, 36), width=6)
    d.line((CX0 + 20, CY0 + 82, CX1 - 20, CY0 + 82), fill=(220, 206, 190), width=2)
    return im
_BB4 = barra4()
def draw_hud(c, T):
    if T >= S("G13") - .3: return
    if T < .3:
        k = ease(T / .3); c.alpha_composite(_BB4.crop((0, 0, W, 360)), (0, int(-360 * (1 - k)))); return
    c.alpha_composite(_BB4); d = ImageDraw.Draw(c)
    y1 = CY0 + 42
    d.rounded_rectangle((CX0 + 24, y1 - 26, CX0 + 174, y1 + 26), 14, fill=(206, 22, 36))
    d.text((CX0 + 99, y1 + 2), "PARTE 4", font=font(F_BAL, 30), fill=WHITE, anchor="mm")
    d.text((CX0 + 196, y1 + 4), "LA NIÑA QUE ESCRIBÍA", font=font(F_BAL, 36), fill=NAVY, anchor="lm")
    y2 = CY0 + 126; gris = (130, 120, 120)
    n = 2 if T >= S("G08") else 1
    d.text((CX0 + 30, y2 - 22), "NIÑAS CON «NO»", font=font(F_BAL, 19), fill=gris, anchor="lm")
    d.text((CX0 + 30, y2 + 16), str(n), font=font(F_BAL, 50), fill=(206, 22, 36) if n > 1 else NAVY, anchor="lm")
    m = 24 - int(round(24 * ease(clamp((T - S("G04")) / 2.0))))
    d.text((CX0 + 330, y2 - 22), "MADRES QUE TE HABLAN", font=font(F_BAL, 19), fill=gris, anchor="lm")
    d.text((CX0 + 330, y2 + 16), f"{m}/24", font=font(F_BAL, 50), fill=(206, 22, 36) if m == 0 else NAVY, anchor="lm")
    d.text((CX0 + 680, y2 - 22), "ESTRELLA DORADA", font=font(F_BAL, 19), fill=gris, anchor="lm")
    if T >= t_("G09", "estrella") - .1: estrella(c, CX0 + 720, y2 + 16, 26, 10); d.text((CX0 + 760, y2 + 16), "¿DE QUIÉN?", font=font(F_BAL, 34), fill=NAVY, anchor="lm")
    else: d.text((CX0 + 680, y2 + 16), "—", font=font(F_BAL, 50), fill=NAVY, anchor="lm")

# ------------------------------------------------------------------ escenas
def sc_hook(T):
    """Primer fotograma: zoom brutal a la puerta pintada, retrocediendo."""
    u = ease(clamp(T / 1.4)); c = puerta(T, 0, 2.6 - 1.2 * u, 2.6 - 1.2 * u, .5, .32, 1)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pintada(lay, 1.0, 120, 780, 230, -8)
    z = 1.6 - .5 * u; lay = lay.resize((int(W * z), int(H * z)), Image.BILINEAR)
    c.alpha_composite(lay.crop(((lay.width - W) // 2, (lay.height - H) // 2, (lay.width - W) // 2 + W, (lay.height - H) // 2 + H)))
    return c

def sc_denuncia(T):
    t0 = t_("G01", "mañana") - .5; c = madera(T, (110, 86, 64)); d = ImageDraw.Draw(c)
    d.rectangle((180, 520, 900, 1420), fill=(252, 252, 248), outline=OL, width=6)
    text(d, (540, 600), "DENUNCIA", 70, NAVY, stroke=0)
    for k in range(10): d.line((240, 700 + k * 60, 840 - (k % 3) * 80, 700 + k * 60), fill=(150, 160, 190), width=6)
    brazo_mama(c, 860, 1500, .8, T, .6)
    stamp(c, T, t0 + .3, "PRESENTADA", 540, 1150, ROJO, -10, 110); return c

def sc_puerta(T):
    t0 = t_("G01", "puerta") - .1; c = puerta(T, t0, 1.0, 1.1, .5, .45, 2.5)
    pintada(c, 1.0, 230, 760, 120, -8)
    rotulador(c, 560, 1640, .45, 8, True)
    return c

def sc_letras(T):
    t0 = S("G02") - .1; c = puerta(T, t0, 1.9, 2.05, .45, .38, 2); pintada(c, 1.0, 40, 900, 210, -8)
    tinte(c, (60, 0, 10), 40); return c

def sc_marca(T):
    t0 = t_("G02", "mismo") - .15; c = puerta(T, t0, 2.4, 2.6, .52, .86, 2)
    rotulador(c, 560, 1000, 1.2, 8, True); etiqueta(c, T, t0 + .1, "EN TU FELPUDO", 540, 440, ROJO, WHITE, 46); return c

def sc_hija_puerta(T):
    t0 = S("G03") - .15; c = puerta(T, t0, 1.2, 1.28, .5, .55, 2.5); pintada(c, 1.0, 300, 720, 90, -8)
    ch(c, "nina", 540, 1260, .85, T, "G03", "tiembla", look=(0, -.6), mano_d=(150, 520), grip_d=.6)
    return c

def sc_grupo(T):
    t0 = S("G04") - .15; c = cocina(T, t0, 1.3, 1.38, .5, .7, 2); tinte(c, (10, 10, 30), 100)
    movil_chat(c, 540, 980, 1.0, T, t0); return c

def sc_espaldas(T):
    t0 = t_("G04", "Nadie") - .1; c = pasillo(T, t0, 1.0, 1.08, .5, .5, 2); tinte(c, (40, 40, 60), 60)
    siluetas(c, T, 1220, None, (40, 40, 60), 5, .9, 0)
    brazo_mama(c, 860, 1500, .8, T, .2); etiqueta(c, T, t0 + .1, "NADIE TE SALUDA", 540, 440, YEL, OL, 46); return c

def sc_ojos(T):
    t0 = t_("G04", "panadería") - .15; c = Image.new("RGBA", (W, H), (14, 12, 20, 255)); ojos(c, T, t0)
    etiqueta(c, T, t0 + .2, "TODO EL PUEBLO TE MIRA", 540, 440, ROJO, WHITE, 44); return c

def sc_pregunta(T):
    t0 = S("G05") - .15; c = cocina(T, t0, 1.1, 1.2, .5, .6, 3); tinte(c, (10, 10, 30), 70)
    d = ImageDraw.Draw(c); k = popscale(T, t0 + .05, .35)
    for i, l in enumerate(("¿DENUNCIARÍAS", "AUNQUE TE", "QUEDARAS SOLA?")):
        text(d, (540, 600 + i * 120), l, 96 * max(k, .01), WHITE if i != 2 else YEL, stroke=10)
    d.rounded_rectangle((90, 1020, 900, 1130), 56, fill=(250, 250, 252), outline=(206, 22, 36), width=6)
    txt = "Yo sí, porque..."[: int(max(0, T - t0 - .5) * 12)]
    d.text((150, 1075), txt, font=font(F_UI, 42), fill=(110, 110, 130), anchor="lm")
    if int(T * 3) % 2: d.line((156 + d.textlength(txt, font=font(F_UI, 42)), 1048, 156 + d.textlength(txt, font=font(F_UI, 42)), 1102), fill=(40, 40, 60), width=5)
    return c

def sc_dimelo(T):
    t0 = t_("G05", "Dímelo") - .1; c = puerta(T, t0, 1.15, 1.25, .5, .45, 2); pintada(c, 1.0, 230, 760, 120, -8); tinte(c, (10, 10, 30), 110)
    d = ImageDraw.Draw(c); k = popscale(T, t0, .3); bob = 18 * math.sin((T - t0) * 8)
    text(d, (540, 900), "DÍMELO", 150 * max(k, .01), WHITE, stroke=12); text(d, (540, 1060), "ABAJO", 150 * max(k, .01), YEL, stroke=12)
    d.polygon([(540, 1300 + bob), (470, 1200 + bob), (520, 1200 + bob), (520, 1120 + bob), (560, 1120 + bob), (560, 1200 + bob), (610, 1200 + bob)], fill=YEL, outline=OL)
    return c

def sc_letra(T):
    t0 = t_("G07", "letra") - .1; c = cocina(T, t0, 1.6, 1.65, .5, .85, 2); tinte(c, (10, 10, 30), 120)
    nota_x(c, 760, 1140, 1.7, -3, .35, 0, T); etiqueta(c, T, t0 + .1, "LETRA DE NIÑA", 540, 440, YEL, OL, 46); return c

def sc_miedo(T):
    t0 = t_("G08", "Pero") - .1; c = cocina(T, t0, 1.6, 1.65, .5, .85, 2); tinte(c, (10, 10, 30), 140)
    j = 6 * math.sin(T * 47); nota_x(c, 760 + j, 560 + j, 1.9, -3, 1.0, 0, T); return c

def sc_star(T):
    t0 = t_("G09", "estrella") - .15; c = Image.new("RGBA", (W, H), (20, 16, 30, 255))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((240, 620, 840, 1220), fill=(255, 200, 60, 110)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(80)))
    estrella(c, 540, 920, 230 * (1 + .05 * math.sin((T - t0) * 8)), 10 + 8 * (T - t0))
    etiqueta(c, T, t0 + .1, "ESTRELLA DORADA", 540, 440, YEL, OL, 46); return c

def sc_buzon(T):
    t0 = S("G06") - .15; c = puerta(T, t0, 1.6, 1.7, .62, .58, 2); tinte(c, (60, 30, 40), 70)
    k = ease(clamp((T - t0 - .4) / .8)); sobre(c, 640, 1100 + 160 * k, .45, 0)
    d = ImageDraw.Draw(c); d.rectangle((0, 1040, W, 1118), fill=None)
    return c

def sc_suelo(T):
    t0 = t_("G06", "buzón") - .1; c = madera(T, (130, 96, 70)); k = ease(clamp((T - t0) / .45))
    sobre(c, 540, 400 + 560 * k, 1.0, 30 * (1 - k) - 6); return c

def sc_abre(T):
    t0 = S("G07") - .15; c = cocina(T, t0, 1.4, 1.5, .5, .8, 2); tinte(c, (10, 10, 30), 60)
    k = ease(clamp((T - t0) / .6)); sobre(c, 540, 1180, 1.0, -4, k)
    if k > .6: nota_x(c, 540, 1050 - 260 * ease(clamp((T - t0 - .5) / .7)), .7, 4, 0)
    brazo_mama(c, 880, 1560, .8, T, .5); return c

def sc_nota(T):
    t0 = S("G08") - .15; c = cocina(T, t0, 1.6, 1.65, .5, .85, 2); tinte(c, (10, 10, 30), 120)
    u = clamp((T - t0) / (E("G08") - t0 - .2)); nota_x(c, 540, 980, 1.25, -3, u, 0, T); return c

def sc_estrella(T):
    t0 = S("G09") - .15; c = cocina(T, t0, 1.6, 1.65, .5, .85, 2); tinte(c, (10, 10, 30), 120)
    z = 1.25 + .5 * ease(clamp((T - t0 - .8) / 1.4)); dx = -260 * (z - 1.25) / .5; dy = -220 * (z - 1.25) / .5
    nota_x(c, 540 + dx, 980 + dy, z, -3, 1.0, clamp((T - t_("G09", "pegatina") + .1) / .35), T); return c

def sc_tablon(T):
    t0 = t_("G09", "Las") - .15; c = mesa_m(T, t0, 2.0, 2.2, .27, .2, 2); tinte(c, (20, 10, 30), 60)
    stamp(c, T, t0 + .3, "¿QUIÉN?", 540, 1180, ROJO, -8, 140); return c

def sc_lee(T):
    t0 = S("G10") - .15; c = cocina(T, t0, 1.25, 1.32, .4, .7, 2.5)
    ch(c, "nina", 460, 1110, 1.0, T, None, "triste", look=(.3, .8))
    nota_x(c, 700, 1430, .55, 8, 1.0, 1.0); return c

def sc_escribe_debajo(T):
    t0 = t_("G10", "escribe") - .1; c = madera(T, (150, 110, 76))
    nota_x(c, 540, 640, .95, -2, 1.0, 1.0)
    u = clamp((T - t0 - .1) / (t_("G11", "tampoco") - t0 - .1)); pagina_corazon(c, 540, 1180, 820, 420, 2, ["No estás sola."], u, 110, True, .8, T)
    mano_escribe(c, 800, 1380, .85, T, shake=1.4, quien="nina"); return c

def sc_sonrie(T):
    t0 = t_("G11", "tampoco") - .1; c = cocina(T, t0, 1.6, 1.7, .4, .6, 2)
    ch(c, "nina", 540, 1110, 1.4, T, "G11", "feliz", look=(0, .3), lagrimas=.6); return c

def sc_otra(T):
    t0 = S("G12") - .15; c = cls(T, t0, 1.0, 1.08, .5, .5, 2.5); tinte(c, (30, 30, 60), 80)
    d = ImageDraw.Draw(c)
    for i in range(6):
        x = 140 + i * 160; y = 1120 + (i % 2) * 60
        d.ellipse((x - 60, y - 230, x + 60, y - 110), fill=(30, 30, 50)); d.rounded_rectangle((x - 80, y - 110, x + 80, y + 120), 50, fill=(30, 30, 50))
        for sx in (-1, 1): d.ellipse((x + sx * 64 - 22, y - 200, x + sx * 64 + 22, y - 150), fill=(30, 30, 50))
    if T > t_("G12", "otra") - .2:
        k = popscale(T, t_("G12", "otra") - .2, .3); text(d, (140 + 3 * 160, 820), "?", 160 * max(k, .01), YEL, stroke=10)
    return c

def sc_quien(T):
    t0 = t_("G12", "quién") - .15; c = cls(T, t0, 1.5, 1.6, .5, .5, 2); tinte(c, (60, 0, 10), 120)
    d = ImageDraw.Draw(c); random.seed(8)
    for i in range(9):
        x, y = random.randint(140, 940), random.randint(560, 1300); text(d, (x, y), "?", random.randint(90, 180), (255, 220, 220), stroke=8)
    estrella(c, 540, 930, 120 * (1 + .1 * math.sin(T * 9)), 10); return c

def _boton(ov, y, col, icono, t1, t2, t3, hi, dim):
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle((60, y, 1020, y + 330), 60, fill=col + (110 if dim else 235,), outline=WHITE, width=10 if hi else 4)
    d.rounded_rectangle((90, y + 70, 280, y + 260), 40, fill=(255, 255, 255, 60 if dim else 230))
    icono(d, 185, y + 165)
    text(d, (650, y + 95), t1, 74 * (1.05 if hi else 1), WHITE, stroke=8)
    text(d, (650, y + 190), t2, 40, (220, 255, 200), "mm", F_UI, stroke=6); text(d, (650, y + 250), t3, 40, (255, 215, 200), "mm", F_UI, stroke=6)
def _sirena(d, cx, cy):
    d.rounded_rectangle((cx - 60, cy - 10, cx + 60, cy + 60), 10, fill=(60, 60, 70)); d.pieslice((cx - 55, cy - 70, cx + 55, cy + 40), 180, 360, fill=(230, 40, 50))
    for a in (-1, 1): d.line((cx + a * 70, cy - 40, cx + a * 90, cy - 60), fill=(230, 40, 50), width=8)
def _silencio(d, cx, cy):
    d.ellipse((cx - 60, cy - 60, cx + 60, cy + 60), fill=(248, 208, 172), outline=OL, width=5); d.rounded_rectangle((cx - 9, cy - 70, cx + 9, cy + 40), 9, fill=(248, 208, 172), outline=OL, width=4)
    d.line((cx - 30, cy + 20, cx + 30, cy + 20), fill=OL, width=6)

def sc_final(T):
    s0 = S("G13") - .3; ta, tb = t_("G13", "policía") - .5, t_("G13", "esperas") - .4
    hiA = ta <= T < tb; hiB = T >= tb
    c = cocina(T, s0, 1.3, 1.35, .5, .75, 6); tinte(c, (0, 0, 0), 160)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    text(od, (540, 420), "¿Y LA NOTA?", 110 * max(popscale(T, s0, .4), .01), YEL, stroke=10)
    if T >= ta:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _boton(lay, 560, (200, 40, 56), _sirena, "A LA POLICÍA", "+ Se acaba ya", "- La niña se asusta", hiA, hiB)
        k = ease(clamp((T - ta) / .3)); ov.alpha_composite(lay, (0, int(200 * (1 - k)))) if k > .02 else None
    if T >= tb:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _boton(lay, 960, (40, 110, 170), _silencio, "ESPERO", "+ Ella confía en vosotras", "- Le siguen haciendo daño", hiB, hiA)
        k = ease(clamp((T - tb) / .3)); ov.alpha_composite(lay, (0, int(200 * (1 - k)))) if k > .02 else None
    c.alpha_composite(ov); return c

# ------------------------------------------------------------------ montaje
SCENES = [
    (0, sc_hook),
    (t_("G01", "mañana") - .5, sc_denuncia),
    (t_("G01", "puerta") - .1, sc_puerta),
    (S("G02") - .1, sc_letras),
    (t_("G02", "mismo") - .15, sc_marca),
    (S("G03") - .15, sc_hija_puerta),
    (S("G04") - .15, sc_grupo),
    (t_("G04", "Nadie") - .1, sc_espaldas),
    (t_("G04", "panadería") - .15, sc_ojos),
    (S("G05") - .15, sc_pregunta),
    (t_("G05", "Dímelo") - .1, sc_dimelo),
    (S("G06") - .15, sc_buzon),
    (t_("G06", "buzón") - .1, sc_suelo),
    (S("G07") - .15, sc_abre),
    (t_("G07", "letra") - .1, sc_letra),
    (S("G08") - .15, sc_nota),
    (t_("G08", "Pero") - .1, sc_miedo),
    (S("G09") - .15, sc_estrella),
    (t_("G09", "estrella") - .15, sc_star),
    (t_("G09", "Las") - .15, sc_tablon),
    (S("G10") - .15, sc_lee),
    (t_("G10", "escribe") - .1, sc_escribe_debajo),
    (t_("G11", "tampoco") - .1, sc_sonrie),
    (S("G12") - .15, sc_otra),
    (t_("G12", "quién") - .15, sc_quien),
    (S("G13") - .3, sc_final),
]
NOTRANS = set()
IMPACTS = [t_("G01", "puerta"), S("G02"), t_("G04", "panadería"), t_("G09", "estrella"), t_("G12", "otra"), S("G13")]
FLIP = S("G02") + .05; FLIPD = .16                   # fallo 1: imagen en espejo en «MENTIROSAS»
SCR = t_("G08", "miedo") - .05; SCRD = .35           # fallo 2: subtítulo que se desordena
GRAY = t_("G12", "quién") - .05; GRAYD = .45         # fallo 3: todo gris menos el rojo
MIC = t_("G04", "Nadie"); MICD = .12

def core(T):
    idx = max(i for i, (t, f) in enumerate(SCENES) if T >= t)
    t0, fn = SCENES[idx]
    c = fn(T)
    u = (T - t0) / .2
    if idx > 0 and u < 1:   # barrido diagonal (nuevo en esta parte)
        e = ease(u); prev = SCENES[idx - 1][1](T); m = Image.new("L", (W, H), 0)
        x = -600 + (W + 1200) * e; ImageDraw.Draw(m).polygon([(x - 600, 0), (x + 200, 0), (x - 200, H), (x - 1000, H)], fill=255)
        ImageDraw.Draw(m).polygon([(-2000, 0), (x - 600, 0), (x - 1000, H), (-2000, H)], fill=255)
        c = Image.composite(c, prev, m)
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
    if FLIP <= T < FLIP + FLIPD:
        c = glitch(c.transpose(Image.FLIP_LEFT_RIGHT), T, .5, 3)
    elif SCR <= T < SCR + SCRD:
        d = ImageDraw.Draw(c); d.rectangle((40, 1400, 1040, 1580), fill=(8, 8, 12, 235)); random.seed(int(T * 30))
        s_ = "".join(random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ?!#") for _ in range(10))
        for dx, col in ((-7, (0, 255, 230)), (7, (255, 40, 80)), (0, (255, 255, 255))): d.text((540 + dx, 1490), s_, font=font(F_BAL, 110), fill=col, anchor="mm")
        c = glitch(c, T, .4, 6)
    elif GRAY <= T < GRAY + GRAYD:
        a = np.array(c.convert("RGB")).astype("int16"); g = a.mean(axis=2, keepdims=True).repeat(3, axis=2)
        red = (a[:, :, 0] > a[:, :, 1] + 60) & (a[:, :, 0] > a[:, :, 2] + 40); g[red] = a[red]
        c = Image.fromarray(g.clip(0, 255).astype("uint8")).convert("RGBA")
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
