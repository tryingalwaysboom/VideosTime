"""Serie «La niña que escribía en vez de hablar» · Parte 3. Uso: render_nina1.py still t.. | scenes [i..] | info"""
import os, sys, math, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_nina3"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_nina3")
sys.path.insert(0, HERE); sys.path.append(os.path.join(HERE, "..", "taller-pov"))
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import actores_r as A

R.LAY = os.path.join(HERE, "layers"); R.layer.cache_clear(); R.scaled.cache_clear()
TMP = os.path.join(HERE, "tmp_nina3"); os.makedirs(TMP, exist_ok=True)
W, H, FPS = R.W, R.H, R.FPS
put, bg, text, panel, stamp, etiqueta = R.put, R.bg, R.text, R.panel, R.stamp, R.etiqueta
ease, clamp, popscale, back, font = R.ease, R.clamp, R.popscale, R.back, R.font
F_ANTON, F_UI = R.F_ANTON, R.F_UI
YEL, WHITE, OL = R.YEL, R.WHITE, R.OL
ROSA = (240, 90, 110); VERDE = (70, 190, 130); AZ = (90, 140, 230); ROJO = (226, 60, 70)
NAVY = (30, 30, 52); PI_ = math.pi
F_ESC = os.path.join(HERE, "fonts", "Andika-Bold.ttf"); F_BAL = os.path.join(HERE, "fonts", "Baloo2-ExtraBold.ttf"); F_HAND = os.path.join(HERE, "fonts", "Caveat.ttf")
INK = (40, 50, 140)

R.GAP.update({"G02": .35, "G03": .45, "G04": .5, "G05": .55, "G06": .55, "G07": .4, "G08": .55, "G09": .4, "G10": .5, "G11": .45, "G12": .5, "G13": .5, "G14": .55})
R.TL, R.TOTAL = R.timeline()
R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}
R.CH = R.chunks(); TL = R.TL
R.TOTAL = math.ceil(R.TL["G14"][1] + .25); TOTAL = R.TOTAL      # segundos enteros
S, E, WT = R.S, R.E, R.WT
R.NOMBRE = {"H": "TU HIJA", "D": "EL DIRECTOR"}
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


# ------------------------------------------------------------------ Parte 3: fondos, notas con «NO», barra nueva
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

# ------------------------------------------------------------------ Parte 3: despacho, rotulador, letra con corazones
def desp(T, t0, z0=1.0, z1=1.08, fx=.5, fy=.5, dur=3): return base("bg_despacho_dir", T, t0, z0, z1, fx, fy, dur)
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

CX0, CY0, CX1, CY1 = 40, 150, 1040, 322
def barra3():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((CX0, CY0 + 8, CX1, CY1 + 10), 26, fill=(0, 0, 0, 140))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((CX0, CY0, CX1, CY1), 26, fill=(28, 26, 44, 240), outline=(232, 70, 110), width=5)
    d.line((CX0 + 20, CY0 + 82, CX1 - 20, CY0 + 82), fill=(70, 66, 96), width=2)
    return im
_BB3 = barra3()
def corazon(d, cx, cy, r, col=(230, 70, 110)):
    d.ellipse((cx - r, cy - r * .9, cx, cy + r * .1), fill=col); d.ellipse((cx, cy - r * .9, cx + r, cy + r * .1), fill=col)
    d.polygon([(cx - r, cy - r * .3), (cx + r, cy - r * .3), (cx, cy + r * 1.1)], fill=col)
def draw_hud(c, T):
    if T >= S("G14") - .3: return
    if T < .3:
        k = ease(T / .3); c.alpha_composite(_BB3.crop((0, 0, W, 360)), (0, int(-360 * (1 - k)))); return
    c.alpha_composite(_BB3); d = ImageDraw.Draw(c)
    y1 = CY0 + 42
    d.rounded_rectangle((CX0 + 24, y1 - 26, CX0 + 174, y1 + 26), 14, fill=(232, 70, 110))
    d.text((CX0 + 99, y1 + 2), "PARTE 3", font=font(F_BAL, 30), fill=WHITE, anchor="mm")
    d.text((CX0 + 196, y1 + 4), "LA NIÑA QUE ESCRIBÍA", font=font(F_BAL, 36), fill=WHITE, anchor="lm")
    y2 = CY0 + 126
    d.text((CX0 + 30, y2 - 22), "LA CULPAN A ELLA", font=font(F_BAL, 19), fill=(170, 166, 196), anchor="lm")
    cul = T >= t_("G03", "escribió") - .1
    d.text((CX0 + 30, y2 + 16), "SÍ" if cul else "—", font=font(F_BAL, 50), fill=(255, 90, 100) if cul else WHITE, anchor="lm")
    d.text((CX0 + 330, y2 - 22), "«NO» CON CORAZÓN", font=font(F_BAL, 19), fill=(170, 166, 196), anchor="lm")
    if T >= t_("G09", "ninguno") - .1:
        d.text((CX0 + 330, y2 + 16), "0/20", font=font(F_BAL, 50), fill=(255, 90, 100), anchor="lm")
    else:
        d.text((CX0 + 330, y2 + 16), "?/20", font=font(F_BAL, 50), fill=WHITE, anchor="lm")
    d.text((CX0 + 640, y2 - 22), "CONFÍAS EN EL COLE", font=font(F_BAL, 19), fill=(170, 166, 196), anchor="lm")
    conf = .5 - .5 * ease(clamp((T - S("G03")) / 2.0)) if T < S("G11") else 0
    bx0, bw = CX0 + 640, 310
    d.rounded_rectangle((bx0, y2 - 2, bx0 + bw, y2 + 34), 18, fill=(60, 56, 80))
    if conf > .02: d.rounded_rectangle((bx0, y2 - 2, bx0 + max(30, bw * conf), y2 + 34), 18, fill=(250, 180, 60))

# ------------------------------------------------------------------ escenas
def sc_hook(T):
    """Primer fotograma ya en movimiento: la cremallera se abre y sale el rotulador rojo hacia ti."""
    c = desp(T, 0, 1.35, 1.5, .5, .72, 2.2); tinte(c, (20, 10, 30), 40)
    k = ease(clamp(T / .7)); mochila(c, 540, 1060, 1.15, k)
    u = ease(clamp((T - .7) / .9))
    if u > 0: rotulador(c, 540 + 40 * u, 880 - 200 * u, .6 + .8 * u, 70 - 95 * u, tapa=True)
    for sx in (-1, 1): brazo_mama(c, 540 + sx * 330, 1500, .75, T, .4) if sx > 0 else None
    return c

def sc_rotulador(T):
    t0 = t_("G01", "saca") - .1; c = Image.new("RGBA", (W, H), (34, 22, 30, 255)); tinte(c, (120, 10, 20), 40)
    z = 1.2 + .25 * clamp((T - t0) / 1.6); rotulador(c, 540, 900, z, -18 + 6 * math.sin(T * 2), tapa=False)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((80, 640, 360, 920), fill=(255, 40, 60, 90)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(60)))
    etiqueta(c, T, t0 + .15, "ROJO PERMANENTE", 540, 440, ROJO, WHITE, 46); return c

def sc_compara(T):
    t0 = S("G02") - .1; c = madera(T, (60, 36, 30))
    nota_no(c, 640, 980, 640, 460, 4, 2, 1.0, 70)
    u = ease(clamp((T - t0) / .8)); rotulador(c, 300 + 80 * u, 700 + 120 * u, .9, -40, False)
    d = ImageDraw.Draw(c); d.line((120, 1300, 120 + 520 * u, 1300), fill=(222, 30, 44), width=26)
    if T > t0 + .7: stamp(c, T, t0 + .7, "EL MISMO ROJO", 540, 1300, ROJO, -6, 90)
    return c

def sc_dir_habla(T):
    t0 = S("G03") - .15; c = desp(T, t0, 1.3, 1.42, .5, .55, 2.5)
    ch(c, "director", 540, 1060, 1.2, T, "G03", "serio", look=(0, .1), brow_l=(-.3, .6), brow_r=(-.3, .6)); return c

def sc_acusa(T):
    t0 = t_("G03", "escribió") - .1; c = desp(T, t0, 1.05, 1.12, .5, .6, 2)
    ch(c, "director", 700, 1020, .9, T, "G03", "serio", look=(-.8, .3))
    ch(c, "nina", 280, 1240, .7, T, None, "tiembla", look=(.5, -.2))
    burbuja(c, 600, 560, "LOS ESCRIBIÓ\nSU HIJA", T, t0, (60, 110), 70, w=720)
    return c

def sc_asiente(T):
    t0 = S("G04") - .15; c = desp(T, t0, 1.08, 1.14, .45, .55, 2)
    ch(c, "maestra", 330, 1060, .9, T, None, "feliz", look=(.4, .4 + .3 * math.sin((T - t0) * 9)), rot=4 * math.sin((T - t0) * 9))
    ch(c, "director", 790, 1080, .85, T, None, "serio", look=(-.5, .1))
    etiqueta(c, T, t0 + .1, "LA MAESTRA ASIENTE", 540, 440, YEL, OL, 44); return c

def sc_inventa(T):
    t0 = t_("G04", "inventa") - .15; c = desp(T, t0, 1.5, 1.6, .3, .7, 2); tinte(c, (40, 10, 30), 70)
    ch(c, "nina", 540, 1130, 1.25, T, None, "tiembla", look=(0, .6), lagrimas=.4)
    stamp(c, T, t0 + .15, "MENTIROSA", 540, 640, ROJO, -10, 130); return c

def sc_verdad(T):
    t0 = S("G05") - .15; c = Image.new("RGBA", (W, H), (16, 14, 26, 255)); d = ImageDraw.Draw(c)
    k = popscale(T, t0 + .05, .35)
    text(d, (540, 820), "DIME LA", 120 * max(k, .01), WHITE, stroke=10); text(d, (540, 960), "VERDAD", 170 * max(k, .01), (255, 110, 140), stroke=12)
    return c

def sc_pregunta(T):
    t0 = t_("G05", "alguna") - .2; c = Image.new("RGBA", (W, H), (16, 14, 26, 255)); d = ImageDraw.Draw(c)
    k = popscale(T, t0, .35)
    for i, l in enumerate(("¿A TU HIJO", "NO LE CREYERON", "EN EL COLE?")): text(d, (540, 600 + i * 130), l, 104 * max(k, .01), WHITE if i != 1 else YEL, stroke=10)
    # caja de comentario con cursor
    d.rounded_rectangle((90, 1030, 900, 1150), 60, fill=(250, 250, 252), outline=(232, 70, 110), width=6)
    txt = "Cuéntamelo aquí..."[: int(max(0, T - t0 - .3) * 14)]
    d.text((150, 1090), txt, font=font(F_UI, 44), fill=(120, 120, 140), anchor="lm")
    if int(T * 3) % 2: d.line((150 + d.textlength(txt, font=font(F_UI, 44)) + 6, 1062, 150 + d.textlength(txt, font=font(F_UI, 44)) + 6, 1118), fill=(40, 40, 60), width=5)
    corazon(d, 845, 1090, 22); return c

def sc_coge(T):
    t0 = S("G06") - .15; c = desp(T, t0, 1.2, 1.3, .35, .65, 2)
    ch(c, "nina", 460, 1120, 1.0, T, None, "tiembla", look=(.3, .7), mano_d=(160, 520), grip_d=.7)
    pagina_corazon(c, 700, 1430, 400, 300, 8, ["..."], 1.0, 70, False)
    brazo_mama(c, 900, 1560, .8, T, .3); return c

def sc_escribe(T):
    t0 = t_("G06", "escribe") - .1; c = madera(T, (96, 70, 52))
    u = clamp((T - t0 - .1) / (S("G07") + .9 - t0)); pagina_corazon(c, 540, 940, 900, 760, -2, ["Yo no fui,", "mamá."], u, 150, True, 1.0, T)
    mano_escribe(c, 760, 1180, .9, T, shake=2.2, quien="nina"); return c

def sc_yonofui(T):
    t0 = S("G07") - .15; c = desp(T, t0, 1.7, 1.85, .35, .62, 2); tinte(c, (20, 14, 50), 60)
    ch(c, "nina", 540, 1110, 1.45, T, "G07", "tiembla", look=(.0, .5), lagrimas=.5); return c

def sc_metieron(T):
    t0 = t_("G07", "metieron") - .1; c = pasillo(T, t0, 1.6, 1.7, .55, .5, 2)
    k = ease(clamp((T - t0) / .9)); mochila(c, 600, 1060, .9, 1.0)
    a = np.array(c.convert("RGB")).astype("float32"); g = a.mean(axis=2, keepdims=True)
    a = (g * np.array([1.1, .9, .72]) * .8).clip(0, 255).astype("uint8"); c = Image.fromarray(a).convert("RGBA"); ruido(c, 26, int(T * 20))
    d = ImageDraw.Draw(c)   # brazo con manga ROJA (a color) que mete el rotulador en su mochila
    ax, ay = 980 - 300 * k, 600 + 260 * k
    d.line((1200, 420, ax, ay), fill=(226, 84, 96), width=120); d.line((1200, 420, ax + 40, ay - 30), fill=(188, 60, 74), width=30)
    d.ellipse((ax - 64, ay - 54, ax + 64, ay + 64), fill=(248, 208, 172), outline=OL, width=6)
    rotulador(c, ax - 70, ay + 80, .55, 70, True)
    stamp(c, T, t0 + .4, "¿QUIÉN FUE?", 540, 520, ROJO, -6, 110); return c

def sc_loves(T):
    t0 = S("G08") - .15; u = ease(clamp((T - t0) / 2.2)); c = madera(T, (96, 70, 52))
    z = 1.0 + 1.3 * u; pagina_corazon(c, 540 + 230 * u * z * .6, 940 + 110 * u * z * .6, 900 * z, 760 * z, -2, ["Yo no fui,", "mamá."], 1.0, int(150 * z), True)
    return c

def sc_corazon(T):
    t0 = t_("G08", "siempre") - .1; c = Image.new("RGBA", (W, H), (252, 250, 240, 255)); d = ImageDraw.Draw(c)
    for k in range(30): d.line((0, 200 + k * 70, W, 200 + k * 70), fill=(190, 206, 236), width=3)
    p = 1 + .08 * math.sin((T - t0) * 10)
    d.text((540, 1000), "o", font=font(F_HAND, int(900 * p)), fill=(40, 40, 160), anchor="ms")
    corazon(d, 540, 820, 90 * p); etiqueta(c, T, t0 + .1, "SIEMPRE UN CORAZÓN EN LA «O»", 540, 440, (232, 70, 110), WHITE, 40); return c

def sc_amiga(T):
    t0 = t_("G08", "dentro") - .1; c = madera(T, (110, 80, 60)); z = 1 + .12 * clamp((T - t0) / 2)
    nota_papel(c, 360, 760, 520 * z, 360 * z, -8, ["¿Quieres ser", "mi amiga?"], INK, int(62 * z), 1.0, True)
    pagina_corazon(c, 700, 1200, 560 * z, 420 * z, 6, ["Hola, soy", "nueva."], 1.0, int(96 * z), True)
    etiqueta(c, T, t0 + .1, "EN TODAS SUS NOTAS", 540, 440, (232, 70, 110), WHITE, 44); return c

def sc_ninguno(T):
    t0 = S("G09") - .15; c = Image.new("RGBA", (W, H), (22, 20, 34, 255)); d = ImageDraw.Draw(c)
    d.line((540, 380, 540, 1400), fill=WHITE, width=6)
    pagina_corazon(c, 280, 860, 440, 380, -3, ["no"], 1.0, 220, True)
    nota_no(c, 800, 860, 440, 330, 4, 3, 1.0, 60)
    text(d, (280, 1150), "SU LETRA", 64, (130, 230, 150), stroke=8); text(d, (800, 1150), "LAS NOTAS", 64, (255, 110, 120), stroke=8)
    if T > t_("G09", "corazón") - .2: stamp(c, T, t_("G09", "corazón") - .2, "NO ES SU LETRA", 540, 560, ROJO, -6, 100)
    return c

def sc_ensenas(T):
    t0 = S("G10") - .15; c = desp(T, t0, 1.12, 1.2, .6, .55, 2)
    ch(c, "director", 680, 1060, .95, T, None, "serio", look=(-.9, -.4), rot=-5)
    k = ease(clamp((T - t0) / .5)); pagina_corazon(c, 330 + 80 * k, 1300 - 120 * k, 420, 330, 6, ["Yo no fui,", "mamá."], 1.0, 70, True)
    brazo_mama(c, 330, 1600 - 120 * k, .8, T, .7)
    if T > t_("G10", "mira") - .2: etiqueta(c, T, t_("G10", "mira") - .2, "NI LO MIRA", 540, 440, ROJO, WHITE, 50)
    return c

def sc_amenaza(T):
    t0 = S("G11") - .15; c = desp(T, t0, 1.55, 1.7, .5, .5, 2.5); tinte(c, (40, 10, 20), 50)
    ch(c, "director", 540, 1080, 1.4, T, "G11", "serio", look=(0, .0), brow_l=(-.5, .8), brow_r=(-.5, .8)); return c

def sc_fuera(T):
    t0 = t_("G11", "cambiar") - .1; c = pasillo(T, t0, 1.0, 1.06, .5, .6, 2); k = ease(clamp((T - t0) / 1.4))
    d = ImageDraw.Draw(c); x = 760 - 620 * k
    d.rounded_rectangle((x - 170, 1170, x + 170, 1230), 12, fill=(176, 126, 84), outline=OL, width=6)
    for sx in (-1, 1): d.line((x + sx * 140, 1230, x + sx * 150, 1420), fill=(90, 90, 100), width=16)
    mochila(c, x, 1060, .35, 0)
    etiqueta(c, T, t0 + .1, "LA QUE SE VA ES ELLA", 540, 440, YEL, OL, 46); return c

def sc_castigar(T):
    t0 = S("G12") - .15; c = desp(T, t0, 1.7, 1.8, .3, .62, 2); tinte(c, (20, 10, 40), 80)
    ch(c, "nina", 540, 1110, 1.45, T, "G12", "llora", look=(.0, .6), lagrimas=1.0); return c

def sc_victima(T):
    t0 = S("G13") - .15; c = desp(T, t0, 1.0, 1.06, .5, .55, 2.5); tinte(c, (60, 6, 20), 70)
    ch(c, "maestra", 230, 900, 1.05, T, None, "serio", look=(.6, .5))
    ch(c, "director", 860, 900, 1.1, T, None, "serio", look=(-.6, .5))
    ch(c, "nina", 540, 1280, .55, T, None, "llora", look=(0, -.3), lagrimas=.8)
    etiqueta(c, T, t0 + .1, "LA VÍCTIMA", 540, 440, (232, 70, 110), WHITE, 50); return c

def sc_injusto(T):
    t0 = t_("G13", "sacarla") - .1; c = madera(T, (50, 30, 30)); tinte(c, (60, 0, 10), 60)
    nota_no(c, 320, 820, 440, 320, -10, 1, 1.0, 56); pagina_corazon(c, 740, 860, 440, 340, 6, ["Yo no fui,", "mamá."], 1.0, 70, True)
    rotulador(c, 540, 1180, .9, 12, True)
    stamp(c, T, t0 + .1, "INJUSTO", 540, 560, ROJO, -8, 140); return c

def _skew(ov, y0, y1, col, hi, dim, t1, t2, t3, flip):
    d = ImageDraw.Draw(ov); s = 50
    pts = [(40, y0 + (s if flip else 0)), (1040, y0 + (0 if flip else s)), (1040, y1 - (s if flip else 0)), (40, y1 - (0 if flip else s))]
    d.polygon(pts, fill=col + (120 if dim else 230,), outline=WHITE, width=10 if hi else 4)
    text(d, (540, y0 + 110), t1, 96 * (1.05 if hi else 1), WHITE, stroke=9)
    text(d, (540, y0 + 215), t2, 46, (220, 255, 200), "mm", F_UI, stroke=6)
    text(d, (540, y0 + 280), t3, 46, (255, 215, 200), "mm", F_UI, stroke=6)

def sc_final(T):
    s0 = S("G14") - .3; ta, tb = t_("G14", "denuncias") - .4, t_("G14", "callas") - .4
    hiA = ta <= T < tb; hiB = T >= tb
    c = desp(T, s0, 1.1, 1.15, .5, .5, 6); tinte(c, (0, 0, 0), 170)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    text(od, (540, 420), "¿QUÉ HACES?", 110 * max(popscale(T, s0, .4), .01), YEL, stroke=10)
    if T >= ta:
        k = ease(clamp((T - ta) / .35)); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        _skew(lay, 540, 900, (200, 40, 56), hiA, hiB, "LO DENUNCIO", "+ Que paguen los culpables", "- Se entera todo el pueblo", False)
        ov.alpha_composite(lay, (int(-W * (1 - k)), 0))
    if T >= tb:
        k = ease(clamp((T - tb) / .35)); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        _skew(lay, 960, 1320, (40, 110, 170), hiB, hiA, "ME CALLO Y LA CAMBIO", "+ La protejo ya", "- Ellos ganan", True)
        ov.alpha_composite(lay, (int(W * (1 - k)), 0))
    c.alpha_composite(ov); return c

# ------------------------------------------------------------------ montaje
SCENES = [
    (0, sc_hook),
    (t_("G01", "saca") - .1, sc_rotulador),
    (S("G02") - .1, sc_compara),
    (S("G03") - .15, sc_dir_habla),
    (t_("G03", "escribió") - .1, sc_acusa),
    (S("G04") - .15, sc_asiente),
    (t_("G04", "inventa") - .15, sc_inventa),
    (S("G05") - .15, sc_verdad),
    (t_("G05", "alguna") - .2, sc_pregunta),
    (S("G06") - .15, sc_coge),
    (t_("G06", "escribe") - .1, sc_escribe),
    (S("G07") + .9, sc_yonofui),
    (t_("G07", "metieron") - .1, sc_metieron),
    (S("G08") - .15, sc_loves),
    (t_("G08", "siempre") - .1, sc_corazon),
    (t_("G08", "dentro") - .1, sc_amiga),
    (S("G09") - .15, sc_ninguno),
    (S("G10") - .15, sc_ensenas),
    (S("G11") - .15, sc_amenaza),
    (t_("G11", "cambiar") - .1, sc_fuera),
    (S("G12") - .15, sc_castigar),
    (S("G13") - .15, sc_victima),
    (t_("G13", "sacarla") - .1, sc_injusto),
    (S("G14") - .3, sc_final),
]
NOTRANS = set()
IMPACTS = [t_("G01", "rojo"), t_("G03", "escribió"), t_("G04", "inventa"), t_("G09", "corazón"), t_("G11", "cambiar"), S("G14")]
RGB0 = t_("G01", "rojo") - .05; RGBD = .3                  # fallo 1: canales RGB separados en «rojo»
TEAR = t_("G04", "inventa") - .05; TEARD = .35             # fallo 2: imagen rasgada en «inventa»
PIX = t_("G12", "castigar") - .05; PIXD = .3               # fallo 3: la imagen se pixela en «castigar»
MIC = t_("G11", "cambiar"); MICD = .15

def core(T):
    idx = max(i for i, (t, f) in enumerate(SCENES) if T >= t)
    t0, fn = SCENES[idx]
    c = fn(T)
    u = (T - t0) / .22
    if idx > 0 and u < 1 and idx not in NOTRANS:   # zoom-through (nuevo en esta parte)
        e = ease(u); prev = SCENES[idx - 1][1](T)
        zp = 1 + .6 * e; pv = prev.resize((int(W * zp), int(H * zp)), Image.BILINEAR)
        pv = pv.crop(((pv.width - W) // 2, (pv.height - H) // 2, (pv.width - W) // 2 + W, (pv.height - H) // 2 + H))
        zc = .7 + .3 * e; cs = c.resize((int(W * zc), int(H * zc)), Image.BILINEAR); cv = pv.copy()
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.alpha_composite(cs, ((W - cs.width) // 2, (H - cs.height) // 2))
        c = Image.blend(cv, Image.alpha_composite(cv, lay), min(1, e * 1.3)).filter(ImageFilter.BoxBlur(int(10 * math.sin(PI_ * u)))) if u < 1 else c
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
    if T < S("G14") + .2: R.draw_caption(c, T)
    return c

def frame(T):
    c = core(T)
    if RGB0 <= T < RGB0 + RGBD:
        a = np.array(c.convert("RGB")); o = int(26 * math.sin(PI_ * (T - RGB0) / RGBD)) + 6
        b = a.copy(); b[:, :, 0] = np.roll(a[:, :, 0], o, axis=1); b[:, :, 2] = np.roll(a[:, :, 2], -o, axis=1); c = Image.fromarray(b).convert("RGBA")
    elif TEAR <= T < TEAR + TEARD:
        c = glitch(c, T, 1.2, 5)
    elif PIX <= T < PIX + PIXD:
        k = 6 + int(40 * math.sin(PI_ * (T - PIX) / PIXD)); sm = c.resize((W // k, H // k), Image.NEAREST); c = sm.resize((W, H), Image.NEAREST)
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
