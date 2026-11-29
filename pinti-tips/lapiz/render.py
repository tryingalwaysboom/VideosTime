"""Mito «agarra mal el lápiz» · @escribirconpinti. Tiempos por palabra (Whisper), escenas de ~2-3 s con movimiento,
todo visible desde el frame 0, subtítulos palabra a palabra, zona segura TikTok.  Uso: python3 render.py info | still 1,2 | scenes [i..] | mix [out.mp4]"""
import os, sys, json, math, random, subprocess
from functools import lru_cache
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageOps
import art as A

HERE = os.path.dirname(os.path.abspath(__file__))
DESC = os.path.join(HERE, "..", "..", "descargas", "lapiz")
SFXD = os.path.join(HERE, "..", "..", "descargas", "mateo_sfx")
TMP = os.path.join(HERE, "tmp2"); os.makedirs(TMP, exist_ok=True)
W, H, FPS = 1080, 1920, 30
J = json.load(open(os.path.join(DESC, "voz.json"), encoding="utf-8"))
def ta(i): return J[i]["inicio"]
TOTAL = float(math.ceil(J[-1]["fin"] + 0.6))
WORDS = [(x["p"].strip('"“”'), x["inicio"], x["fin"]) for x in J]

# ---------------------------------------------------------------- utilidades
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def back(u): u = clamp(u); c1 = 1.70158; c3 = c1 + 1; return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2
def u_(t, t0, d): return clamp((t - t0) / d)
def pop(t, t0, d=.28): return back(u_(t, t0, d))
def bob(t, a=8, f=1.4, ph=0.0): return math.sin(t * f * 2 * math.pi + ph) * a
SHK = [0.0, 0.0]
def shake(t, t0, amp=22, dur=.45):
    if 0 <= t - t0 < dur:
        k = (1 - (t - t0) / dur) ** 2; SHK[0] += math.sin((t - t0) * 70) * amp * k; SHK[1] += math.cos((t - t0) * 83) * amp * .7 * k

from PIL import ImageFilter
def _sombra(im):
    pad = 28; big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    big.paste(im.getchannel("A").point(lambda v: int(v * .30)), (pad, pad)); al = big.getchannel("A") if False else None
    sh = Image.new("RGBA", big.size, (30, 22, 48, 0)); sh.putalpha(Image.new("L", big.size, 0)); a = Image.new("L", big.size, 0); a.paste(im.getchannel("A").point(lambda v: int(v * .30)), (pad, pad))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(9))); return sh, pad
def put(base, im, cx, cy, s=1.0, rot=0.0, a=1.0, shadow=True):
    if s <= 0.02 or a <= 0.02: return
    if abs(s - 1) > 1e-3: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    if shadow and im.width > 120 and im.height > 60 and a >= .99:
        sh, pad = _sombra(im); base.paste(sh, (int(cx - im.width / 2) - pad + 4, int(cy - im.height / 2) - pad + 14), sh)
    base.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)

_HC = {}
def put_tip(base, im, tx, ty, s=1.0, espejo=False):      # pone la punta del lápiz de la mano en (tx, ty)
    s = round(s, 2); key = (id(im), s)
    if len(_HC) > 24: _HC.clear()
    if key not in _HC: _HC[key] = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR) if s != 1 else im
    im2 = _HC[key]; tipx = (A.HAND_W - A.TIP[0] if espejo else A.TIP[0]) * s
    base.paste(im2, (int(tx - tipx), int(ty - A.TIP[1] * s)), im2)

PAL = {"crema": ((255, 244, 222), (255, 230, 192)), "cielo": ((196, 226, 250), (172, 210, 244)), "menta": ((200, 236, 222), (174, 226, 206)),
       "durazno": ((255, 214, 186), (255, 198, 164)), "lila": ((226, 214, 248), (208, 192, 240)), "amarillo": ((255, 226, 120), (255, 212, 84)),
       "alerta": ((255, 204, 198), (250, 176, 170)), "noche": ((52, 46, 84), (66, 58, 104))}
@lru_cache(None)
def _tile(name):
    c1, c2 = PAL[name]; im = Image.new("RGB", (W + 240, H + 240), c1); d = ImageDraw.Draw(im)
    for gy in range(0, H + 240, 120):
        for gx in range(0, W + 240, 120):
            ox = 60 if (gy // 120) % 2 else 0; d.ellipse((gx + ox - 14, gy - 14, gx + ox + 14, gy + 14), fill=c2)
    return im
@lru_cache(None)
def _viñeta():
    yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H * .45) / (H * .62)) ** 2)
    a = np.clip((d - .55) * 95, 0, 70).astype(np.uint8); im = Image.new("RGBA", (W, H), (40, 30, 70, 0)); im.putalpha(Image.fromarray(a)); return im
@lru_cache(None)
def _colina(name):
    c = PAL[name][1]; dk = tuple(int(v * .86) for v in c); lt = tuple(min(255, int(v * 1.04)) for v in c)
    im = Image.new("RGBA", (W, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for col, amp, ph, y0 in ((dk, 46, 0, 90), (lt, 34, 2.1, 190)):
        pts = [(x, y0 + amp * math.sin(x / 150 + ph)) for x in range(0, W + 1, 12)] + [(W, 520), (0, 520)]
        d.polygon(pts, fill=col + (255,))
    return im.resize((W, 260), Image.LANCZOS)
def bg(base, name, t, sp=16):
    ox = int(t * sp) % 120; oy = int(t * sp * .6) % 120
    base.paste(_tile(name).crop((ox, oy, ox + W, oy + H)), (0, 0))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov, "RGBA"); rnd = random.Random(7)
    for k in range(16):
        x0 = rnd.randint(40, W - 40); y0 = rnd.randint(180, 1500); v = rnd.uniform(.25, .6); f = rnd.uniform(.6, 1.4); r = rnd.randint(12, 30); kind = k % 3
        x = x0 + math.sin(t * v * 2 + k) * 26; y = (y0 - t * 38 * v * 2) % 1500 + 150
        if 330 < y < 1020 and 120 < x < 960: continue
        col = (255, 255, 255, 120)
        if kind == 0: d.ellipse((x - r, y - r, x + r, y + r), outline=col, width=6)
        elif kind == 1: d.line((x - r, y, x + r, y), fill=col, width=7); d.line((x, y - r, x, y + r), fill=col, width=7)
        else: d.polygon([(x, y - r), (x + r * .3, y - r * .3), (x + r, y), (x + r * .3, y + r * .3), (x, y + r), (x - r * .3, y + r * .3), (x - r, y), (x - r * .3, y - r * .3)], fill=col)
    base.paste(ov, (0, 0), ov)
    vg = _viñeta(); base.paste(vg, (0, 0), vg)
    h = _colina(name); base.paste(h, (0, H - 260), h)

def escritorio(base, t=0, color=(214, 150, 92)):
    d = ImageDraw.Draw(base); d.rectangle((0, 1150, W, H), fill=color); d.rectangle((0, 1150, W, 1170), fill=(238, 184, 130)); d.line((0, 1150, W, 1150), fill=A.OL, width=7)

import numpy as np
from scipy.ndimage import binary_fill_holes
@lru_cache(None)
def _tit(l, size, col):
    im = A.texto(l, size, col, 12 if size > 100 else 17)
    a = np.array(im.getchannel("A")) > 8; fill = binary_fill_holes(a) & ~a
    if fill.any():
        arr = np.array(im); arr[fill] = (*A.OL, 255); im = Image.fromarray(arr, "RGBA")
    return im

def titulo(base, txt, t, t0=0.0, y=330, size=128, fill=(255, 255, 255), amarillo=None, d=.3):
    """Titular de dos líneas máx.: la línea marcada con * va en amarillo."""
    lines = txt.split("\n"); n = len(lines)
    for i, l in enumerate(lines):
        col = A.AMA if l.startswith("*") else fill
        im = _tit(l.lstrip("*"), size, col)
        put(base, im, 540, y + i * size * 1.3, pop(t, t0 + i * .12, d), 0)

def insignia(base, num, t, t0=0.0, x=170, y=300, s=1.0):
    k = pop(t, t0, .3)
    im = A.canvas(200, 200); d = ImageDraw.Draw(im); A.ell(d, (10, 10, 190, 190), A.AMA, A.OL, 10); im = A.fin(im).copy()
    ImageDraw.Draw(im).text((100, 108), str(num), font=A.font("anton", 130), fill=A.OL, anchor="mm")
    put(base, im, x, y, k * s, -6)

def kidpos(base, expr, t, x=540, y=900, s=1.0, t0=0.0, rot=0.0, rebote=True):
    k = pop(t, t0, .45) if rebote else 1
    put(base, A.kid(expr), x, y + (1 - k) * 700 + bob(t, 7), s, rot + bob(t, 1.5, .8))

def confeti(base, t, t0, n=26, seed=1):
    rnd = random.Random(seed)
    for i in range(n):
        x0 = rnd.uniform(80, 1000); vy = rnd.uniform(380, 780); ph = rnd.uniform(0, 6.28); c = rnd.choice([A.AMA, A.ROJO, A.VERDE, (63, 127, 208), A.ROSA])
        tt = t - t0 - rnd.uniform(0, .5)
        if tt < 0 or tt > 3.2: continue
        y = 240 + tt * vy * .55; x = x0 + math.sin(tt * 4 + ph) * 40
        if y > 1180: continue
        im = Image.new("RGBA", (26, 14), c + (255,)); put(base, im, x, y, 1, tt * 240 + ph * 50)

def estrellas(base, t, t0, centro, n=5, r=190, size=90, seed=2):
    rnd = random.Random(seed)
    for i in range(n):
        a = i / n * 6.28 + rnd.uniform(-.4, .4); k = pop(t, t0 + i * .07, .3) * (1 - clamp((t - t0 - 1.2) / .6))
        put(base, A.estrella(int(size * rnd.uniform(.8, 1.2))), centro[0] + math.cos(a) * r * rnd.uniform(.8, 1.2), centro[1] + math.sin(a) * r * rnd.uniform(.8, 1.2), k, i * 25)

def hoja_escribiendo(base, cx, cy, s, rot, t, t0, dur, lineas, modo="limpia", mano=True, ms=.55, seed=3):
    """La letra aparece de izquierda a derecha y el lápiz con la mano izquierda va siguiendo la punta."""
    lineas = list(lineas); full = A.letra(tuple(lineas), modo, seed); prog = u_(t, t0, dur); n = len(lineas)
    k = prog * n; li = min(int(k), n - 1); frac = 1.0 if prog >= 1 else k - li
    out = Image.new("RGBA", (720, 900), (0, 0, 0, 0)); fx = A.font("hand", 150); xr = 120
    for i, txt in enumerate(lineas):
        y0 = 210 + i * 150 - 150; wl = fx.getlength(txt) * (1.04 if modo != "limpia" else 1.0)
        if i < li or prog >= 1: x1 = 720
        elif i == li: x1 = int(120 + frac * (wl + 20)); xr = 120 + frac * wl
        else: continue
        out.alpha_composite(full.crop((0, y0, x1, y0 + 190)), (0, y0))
    h = A.hoja().copy(); h.alpha_composite(out); put(base, h, cx, cy, s, rot)
    if mano:
        px, py = (xr if prog < 1 else 120 + fx.getlength(lineas[-1])), 210 + li * 150 - 18 + bob(t, 4, 5)
        if prog >= 1: py = 210 + (n - 1) * 150 - 18
        dx, dy = (px - 360) * s, (py - 450) * s; th = math.radians(rot)
        tx = cx + dx * math.cos(th) + dy * math.sin(th); ty = cy - dx * math.sin(th) + dy * math.cos(th)
        put_tip(base, A.pencil_hand(200), tx + 10, ty, ms)

def carta(base, txt, color, x, y, t, t0, w=420, h=520, rot=0):
    k = pop(t, t0, .35); im = A.canvas(w, h); d = ImageDraw.Draw(im); A.rrect(d, (8, 8, w - 8, h - 8), 44, color, A.OL, 10); im = A.fin(im).copy()
    put(base, im, x, y, k, rot)
    put(base, A.texto(txt, 76, (255, 255, 255), 9), x, y - 80, k, rot)



# ---------------------------------------------------------------- escenas
def per(b, quien, expr, t, x=540, y=960, s=1.0, rot=0.0, **kw):
    im = A.nina(expr) if quien == "n" else A.mama(expr, **kw)
    put(b, im, x, y + 60 + bob(t, 7), s * 1.2, rot + bob(t, 1.5, .8))

def frase(b, t, txt, x, y, size, t0=.0, col=(255, 255, 255), tail="left", rot=-2):
    put(b, A.globo(txt, size, col, tail), x, y, pop(t, t0, .32), rot + bob(t, 2))

def numero(b, n, t, x=540, y=900, s=1.0, color=None):
    im = A.canvas(560, 560); d = ImageDraw.Draw(im); A.ell(d, (20, 20, 540, 540), color or A.AMA, A.OL, 14); im = A.fin(im).copy()
    ImageDraw.Draw(im).text((280, 300), str(n), font=A.font("anton", 380), fill=A.OL, anchor="mm")
    put(b, im, x, y + bob(t, 8, 1.2), pop(t, 0, .35) * s, -5 + bob(t, 2, 1))

def tarjeta(txt, w=420, h=520, size=380, color=A.CREMA, espejo=False, fcol=None):
    im = A.canvas(w, h); d = ImageDraw.Draw(im); A.rrect(d, (8, 8, w - 8, h - 8), 44, color, A.OL, 10); im = A.fin(im).copy()
    g = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(g).text((w // 2, h // 2 + 10), txt, font=A.font("andika", int(size*.82)), fill=fcol or A.OL, anchor="mm")
    if espejo: g = ImageOps.mirror(g)
    im.alpha_composite(g); return im

@lru_cache(None)
def perro(der=True):
    im = A.canvas(520, 380); d = ImageDraw.Draw(im); C = (222, 170, 108)
    A.rrect(d, (90, 130, 380, 270), 70, C, A.OL, 10)
    for x in (120, 320): A.rrect(d, (x, 240, x + 50, 350), 20, C, A.OL, 10)
    A.line(d, [(95, 160), (45, 100)], A.OL, 26); A.line(d, [(95, 160), (45, 100)], C, 14)
    A.ell(d, (320, 60, 470, 200), C, A.OL, 10); A.ell(d, (410, 110, 505, 175), (240, 205, 160), A.OL, 10); A.ell(d, (480, 112, 505, 134), A.OL, None)
    A.ell(d, (385, 95, 410, 120), (255, 255, 255), A.OL, 6); A.ell(d, (392, 102, 404, 114), A.OL, None)
    A.poly(d, [(330, 70), (350, 10), (385, 75)], (150, 100, 60), A.OL, 8)
    im = A.fin(im).copy(); return im if der else ImageOps.mirror(im)

def trazo(letra, p, size=520):
    """Dibuja la b o la d en dos trazos: el 1.º en rojo, el 2.º en azul."""
    im = Image.new("RGBA", (600, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(im); W = 44
    def seg(pts, col):
        pts = [(q[0] + 40, q[1] + 40) for q in pts]
        for i in range(len(pts) - 1): d.line([pts[i], pts[i + 1]], fill=col, width=W)
        for q in pts: d.ellipse((q[0] - W // 2, q[1] - W // 2, q[0] + W // 2, q[1] + W // 2), fill=col)
    def arco(cx, cy, r, a0, sg, k, col): seg([(cx + r * math.cos(math.radians(a0 + sg * 360 * j / 40)), cy - r * math.sin(math.radians(a0 + sg * 360 * j / 40))) for j in range(int(40 * k) + 1)], col)
    ROJ, AZU = (230, 70, 60), (60, 130, 220)
    if letra == "b":
        k1 = min(1, p / .5); k2 = max(0, (p - .5) / .5)
        seg([(170, 60), (170, 60 + 440 * k1)], ROJ)
        if k2 > 0: arco(300, 380, 120, 180, -1, k2, AZU)
    else:
        k1 = min(1, p / .5); k2 = max(0, (p - .5) / .5)
        arco(230, 380, 120, 0, 1, k1, ROJ)
        if k2 > 0: seg([(350, 60), (350, 60 + 440 * k2)], AZU)
    return im

def tabla_trazo(b, letra, t, x, y, s=1.0):
    k = pop(t, 0, .35); card = tarjeta("", 560, 640); put(b, card, x, y, k * s, 0)
    ImageDraw.Draw(b)  # no-op para mantener el orden
    put(b, trazo(letra, ease(u_(t, .3, 2.2)), 520), x, y, k * s, 0)
    numero(b, 1, t, x - 240 * s, y - 300 * s, .22 * s); numero(b, 2, t - 1.3, x + 240 * s, y - 300 * s, .22 * s)

CREAM = A.CREMA; NOCHE = (255, 236, 160)
@lru_cache(None)
def crayon(col=(226, 72, 59), L=460):
    im = A.canvas(L + 70, 170); d = ImageDraw.Draw(im)
    A.rrect(d, (10, 30, L, 140), 14, col, A.OL, 8); A.rrect(d, (L * .35, 30, L * .7, 140), 4, CREAM, A.OL, 6)
    A.poly(d, [(L - 6, 30), (L + 56, 85), (L - 6, 140)], col, A.OL, 8); return A.fin(im).copy()
def pizarra(b, t, t0, cx, cy, s=1.0):
    k = pop(t, t0, .35); im = A.canvas(700, 460); d = ImageDraw.Draw(im)
    A.rrect(d, (8, 8, 692, 452), 30, (52, 96, 82), (170, 120, 70), 22); im = A.fin(im).copy(); put(b, im, cx, cy, k * s, 0)
    d = ImageDraw.Draw(b)
    for j, x in enumerate((-190, 0, 190)):
        u = ease(u_(t, t0 + .5 + j * .7, .8))
        if u > 0: d.line((cx + x * s, cy - 150 * s, cx + x * s, cy - 150 * s + 300 * s * u), fill=(255, 255, 255), width=int(16 * s))
def pompones(b, t, cx, cy):
    cols = [A.ROJO, A.AMA, A.VERDE, (90, 150, 235), A.ROSA]; d = ImageDraw.Draw(b)
    for j, c in enumerate(cols):
        x = 160 + j * 190; y = cy - abs(bob(t, 90, .9, j * 1.1)); r = 62
        d.ellipse((x - r, y - r, x + r, y + r), fill=c, outline=A.OL, width=9)
    d.rounded_rectangle((260, cy + 120, 820, cy + 300), 50, fill=(255, 253, 244), outline=A.OL, width=10)
def bolitas(b, t, cx, cy):
    d = ImageDraw.Draw(b); cols = [A.ROJO, (90, 150, 235), A.VERDE]
    for j, c in enumerate(cols):
        x = 270 + j * 270; y = cy + bob(t, 26, 1.1, j); r = 110 - j * 12
        d.ellipse((x - r, y - r, x + r, y + r), fill=c, outline=A.OL, width=10)
    for j in range(2):
        x = 400 + j * 280; y = cy + 250 + bob(t, 14, 1.3, j * 2); d.ellipse((x - 70, y - 70, x + 70, y + 70), fill=(214, 150, 92), outline=A.OL, width=9); d.ellipse((x - 38, y - 38, x + 38, y + 38), outline=A.OL, width=7)
def progreso(b, t, t0, y):
    d = ImageDraw.Draw(b); d.rounded_rectangle((160, y - 24, 920, y + 24), 24, fill=(255, 253, 244), outline=A.OL, width=9)
    u = ease(u_(t, t0, 1.6)); w = 760 * u
    if w > 30: d.rounded_rectangle((160, y - 24, 160 + w, y + 24), 24, fill=A.VERDE, outline=A.OL, width=9)
    for j, x in enumerate((160, 540, 920)):
        on = u >= j / 2 - .01; d.ellipse((x - 46, y - 46, x + 46, y + 46), fill=A.VERDE if on else (255, 253, 244), outline=A.OL, width=9)
        d.text((x, y + 4), str(j + 1), font=A.font("anton", 56), fill=A.OL, anchor="mm")
def garabato(b, t, t0, x0, y0, w=520, h=300):
    u = ease(u_(t, t0, 2.2)); n = int(160 * u)
    if n < 2: return
    pts = [(x0 + w * j / 160, y0 + h * .5 * math.sin(j / 160 * 9 * math.pi) * (1 - .3 * j / 160) + 60 * math.sin(j / 7.0)) for j in range(n)]
    ImageDraw.Draw(b).line(pts, fill=A.ROJO, width=18, joint="curve")
def chk(b, t, x, y, s=190, t0=.7): put(b, A.check(s), x, y, pop(t, t0, .4), 6)


from manos import mano, Z
def mano_en(b, tipo, tx, ty, s=.6, rot=0, grip=200):
    im = Z.pencil_hand(grip) if tipo == "z" else mano(tipo)
    w, h = im.size; im2 = im.resize((max(1, int(w * s)), max(1, int(h * s))), Image.BILINEAR) if abs(s - 1) > 1e-3 else im
    R = int(max(w, h) * s * 1.05); can = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0)); can.paste(im2, (R - int(600 * s), R - int(900 * s)), im2)
    if rot: can = can.rotate(rot, resample=Image.BICUBIC)
    b.paste(can, (int(tx - R), int(ty - R)), can)
def hoja_esc(base, cx, cy, s, rot, t, t0, dur, lineas, modo="limpia", mano=True, ms=.55, seed=3):
    lineas = list(lineas); full = A.letra(tuple(lineas), modo, seed); prog = u_(t, t0, dur); n = len(lineas)
    k = prog * n; li = min(int(k), n - 1); frac = 1.0 if prog >= 1 else k - li
    out = Image.new("RGBA", (720, 900), (0, 0, 0, 0)); fx = A.font("hand", 150); xr = 120
    for i, txt in enumerate(lineas):
        y0 = 210 + i * 150 - 150; wl = fx.getlength(txt) * (1.04 if modo != "limpia" else 1.0)
        if i < li or prog >= 1: x1 = 720
        elif i == li: x1 = int(120 + frac * (wl + 20)); xr = 120 + frac * wl
        else: continue
        out.alpha_composite(full.crop((0, y0, x1, y0 + 190)), (0, y0))
    h = A.hoja().copy(); h.alpha_composite(out); put(base, h, cx, cy, s, rot)
    if mano:
        px, py = (xr if prog < 1 else 120 + fx.getlength(lineas[-1])), 210 + li * 150 - 18 + bob(t, 4, 5)
        if prog >= 1: py = 210 + (n - 1) * 150 - 18
        dx, dy = (px - 360) * s, (py - 450) * s; th = math.radians(rot)
        tx = cx + dx * math.cos(th) + dy * math.sin(th); ty = cy - dx * math.sin(th) + dy * math.cos(th)
        mano_en(base, "z", tx + 10, ty, ms, 0, 200)
def planta(b, t, t0, cx, cy, s=1.0):
    d = ImageDraw.Draw(b); u = ease(u_(t, t0, 2.4)); hmax = 520 * s
    d.polygon([(cx - 130 * s, cy), (cx + 130 * s, cy), (cx + 100 * s, cy + 160 * s), (cx - 100 * s, cy + 160 * s)], fill=(214, 120, 80), outline=A.OL)
    d.rounded_rectangle((cx - 150 * s, cy - 26 * s, cx + 150 * s, cy + 10 * s), 12, fill=(236, 150, 100), outline=A.OL, width=8)
    top = cy - 20 * s - hmax * u; d.line((cx, cy - 20 * s, cx, top), fill=(60, 150, 80), width=int(26 * s))
    for j, (fr, side) in enumerate(((.35, -1), (.6, 1), (.85, -1))):
        if u > fr:
            k = ease((u - fr) / .25); y = cy - 20 * s - hmax * fr * u / max(u, .01) * 1.0; y = cy - 20 * s - hmax * fr; sz = 120 * s * k
            d.ellipse((cx + (0 if side > 0 else -2 * sz) , y - sz * .5, cx + (2 * sz if side > 0 else 0), y + sz * .5), fill=(90, 190, 110), outline=A.OL, width=8)
    if u > .9: d.ellipse((cx - 60 * s, top - 60 * s, cx + 60 * s, top + 60 * s), fill=A.ROSA, outline=A.OL, width=8); d.ellipse((cx - 22 * s, top - 22 * s, cx + 22 * s, top + 22 * s), fill=A.AMA, outline=A.OL, width=6)
def pinza(b, cx, cy, ang, abre=.0, s=1.0, col=(150, 160, 175)):
    d = ImageDraw.Draw(b); L = 520 * s; sp = (30 + 70 * abre) * s; th = math.radians(ang)
    for sg in (-1, 1):
        p0 = (cx - math.sin(th) * L * -1 + sg * 34 * s * math.cos(th), cy - L * math.cos(th) * 0 + 0)
    def pt(l, off): return (cx + math.sin(th) * l + math.cos(th) * off, cy - math.cos(th) * l + math.sin(th) * off)
    for sg in (-1, 1): d.line([pt(0, sg * 4 * s), pt(-L, sg * sp)], fill=col, width=int(22 * s)); d.line([pt(0, sg * 4 * s), pt(-L, sg * sp)], fill=A.OL, width=3)
def rayas(b, cx, cy, t, n=7, r0=240, r1=330, col=A.ROJO):
    d = ImageDraw.Draw(b)
    for j in range(n):
        a = math.radians(-160 + j * 22 + 8 * math.sin(t * 14 + j)); d.line((cx + math.cos(a) * r0, cy + math.sin(a) * r0, cx + math.cos(a) * r1, cy + math.sin(a) * r1), fill=col, width=14)
def lb(txt, x, y, b, t, t0, size=48): put(b, A.texto(txt, size, (255, 255, 255), 8), x, y, pop(t, t0, .3), 0)

def S00(b, t, T):
    bg(b, "cielo", t); titulo(b, "AGARRA MAL\n*EL LÁPIZ", t, -1, 300, 120); mano_en(b, "puno", 740, 1245 + bob(t, 6, 1.6), .9, 0 + bob(t, 3, 1.2))
    put(b, A.estrella(90), 250, 760, pop(t, .2) , 8); put(b, A.estrella(70), 880, 640, pop(t, .5), -10)
def S01(b, t, T):
    bg(b, "alerta", t); titulo(b, "NO HAGAS\n*ESTO", t, 0, 290, 110); mano_en(b, "puno", 740, 1230, .95); put(b, A.xmark(420), 440, 800 + bob(t, 6, 1.5), pop(t, .15, .35), 6)
def S02(b, t, T):
    bg(b, "lila", t); per(b, "n", "preocupado", t, 540, 960, .85); escritorio(b, t)
    frase(b, t, "¡Corrígelo ya!", 300, 520, 76, .2, tail="right"); frase(b, t, "¡Así no se escribe!", 690, 700, 62, .9, tail="left")
def S03(b, t, T):
    bg(b, "alerta", t); put(b, A.sello("PARA SIEMPRE", 820, 260, A.ROJO, 130), 540, 360, pop(t, .05, .3), -4); hoja_esc(b, 540, 920, .78, bob(t, 2, 1), t, 0, .01, ["el sol", "mi casa"], "fea", mano=False)
def S04(b, t, T):
    bg(b, "menta", t); per(b, "m", "neutral", t, 540, 880, .85, shirt=(60, 160, 110)); frase(b, t, "¡Agárralo bien!", 600, 590, 80, .3, tail="left"); titulo(b, "LA MAESTRA", t, 0, 290, 110)
def S05(b, t, T):
    bg(b, "amarillo", t); per(b, "m", "neutral", t, 540, 880, .85, shirt=(214, 120, 90)); frase(b, t, "¡Así no se hace!", 600, 590, 76, .2, tail="left"); titulo(b, "LA ABUELA", t, 0, 290, 110)
def S06(b, t, T):
    bg(b, "amarillo", t); put(b, A.sello("MITO", 760, 300, A.ROJO, 200), 540, 760, pop(t, .05, .3), -5); put(b, A.xmark(260), 840, 1090, pop(t, .5), 8)
def S07(b, t, T):
    bg(b, "noche", t); per(b, "n", "triste", t, 540, 880, .85); frase(b, t, "¡No quiero escribir!", 560, 540, 70, .3, tail="left"); put(b, A.gota(70), 380, 1000 + 40 * ((t * 1.2) % 1), 1, 0)
def S08(b, t, T):
    bg(b, "cielo", t); per(b, "n", "feliz", t, 300, 920, .55); per(b, "n", "feliz", t, 790, 880, .72); numero(b, 4, t, 300, 520, .35); numero(b, 5, t, 790, 450, .35); titulo(b, "AÑOS", t, 0, 290, 110)
def S09(b, t, T):
    bg(b, "crema", t); titulo(b, "ES NORMAL", t, 0, 290, 110); hoja_esc(b, 540, 860, .62, 0, t, 0, .01, ["mi casa"], "fea", mano=False)
    mano_en(b, "puno", 640 + 10 * math.sin(t * 6), 1000 + 8 * math.cos(t * 8), .72, 0); chk(b, t, 850, 540, 200, .6)
def S10(b, t, T):
    bg(b, "durazno", t); titulo(b, "ES NORMAL", t, 0, 290, 110); hoja_esc(b, 540, 860, .62, 0, t, 0, .01, ["el sol"], "fea", mano=False)
    mano_en(b, "cuatro", 640 + 10 * math.sin(t * 6), 1000 + 8 * math.cos(t * 8), .72, 0); chk(b, t, 850, 540, 200, .4)
def S11(b, t, T):
    bg(b, "menta", t); titulo(b, "POCO A POCO", t, 0, 290, 110); planta(b, t, .2, 540, 1080, 1.0)
def S12(b, t, T):
    bg(b, "lila", t); per(b, "n", "feliz", t, 360, 900, .7)
    k = abs(math.sin(t * 5)) if t < 1.6 else 0; d = ImageDraw.Draw(b)
    for sx in (-1, 1):
        r = 70 + 22 * k; d.ellipse((360 + sx * 200 - r, 1090 - r, 360 + sx * 200 + r, 1090 + r), outline=A.ROJO, width=12)
    mano_en(b, "tres", 800, 1130, .5, 18 * math.sin(max(0, t - 1.4) * 5) if t > 1.4 else 0); put(b, A.flecha_curva(180, A.ROJO), 800, 600, pop(t, 1.5), 0)
def S13(b, t, T):
    bg(b, "amarillo", t); titulo(b, "LOS DEDOS", t, 0, 290, 110); mano_en(b, "z", 700, 1230, 1.0, 0, 120 + int(60 * abs(math.sin(t * 4)))); chk(b, t, 300, 800, 200, .8)
def S14(b, t, T):
    bg(b, "alerta", t); mano_en(b, "puno", 700 + 14 * math.sin(t * 38), 1230 + 8 * math.cos(t * 41), 1.0, 0); rayas(b, 460, 760, t, 8, 250, 340); put(b, A.gota(90), 250, 700 + 50 * ((t * 1.3) % 1), 1, 0)
def S15(b, t, T):
    bg(b, "noche", t); per(b, "n", "triste", t, 540, 960, .85); put(b, A.bateria(380, max(.08, .7 - .3 * t)), 540, 560 + bob(t, 5, 1), pop(t, 0, .3), 0)
def S16(b, t, T):
    bg(b, "cielo", t); titulo(b, "¿QUÉ SÍ\n*PUEDES HACER?", t, 0, 290, 110); per(b, "m", "feliz", t, 480, 880, .85); put(b, A.bombilla(260), 850, 660 + bob(t, 6, 1.4), pop(t, .5, .4), 0)
def regla(b, cx, cy, s=1.0, k=1.0):
    d = ImageDraw.Draw(b); w = 640 * s; d.rounded_rectangle((cx - w / 2, cy - 70 * s, cx + w / 2, cy + 70 * s), 18, fill=(255, 236, 160), outline=A.OL, width=8)
    for j in range(0, 13): x = cx - w / 2 + 40 * s + j * (w - 80 * s) / 12; d.line((x, cy - 70 * s, x, cy - (20 if j % 2 else 0) * s - 36 * s + (0 if j % 2 else -10) * s * 0), fill=A.OL, width=5)
def S17(b, t, T):
    bg(b, "menta", t); insignia(b, 1, t, 0, 170, 330, 1.0); titulo(b, "CRAYONES\nCORTITOS", t, 0, 300, 100)
    regla(b, 540, 1130); L = 300 if t > .9 else 560
    put(b, crayon((226, 72, 59), L), 540 + (0 if t > .9 else 0), 880 + bob(t, 5, 1.4), 1.0 if t > .9 else 1.0, -4)
    if .9 < t < 1.5: estrellas(b, t, .9, (540, 880), 6, 200)
    lb("3 CM", 540, 1010, b, t, 1.0, 60)
def S18(b, t, T):
    bg(b, "durazno", t); mano_en(b, "tres", 700, 1230, 1.0, 0); put(b, crayon((90, 150, 235), 220), 330, 780 + bob(t, 6, 1.3), pop(t, .1, .3), -8); chk(b, t, 830, 560, 200, .9)
def S19(b, t, T):
    bg(b, "lila", t); insignia(b, 2, t, 0, 170, 330, 1.0); titulo(b, "VERTICAL", t, 0, 300, 110); pizarra(b, t, .1, 540, 1000, 1.15)
    d = ImageDraw.Draw(b)
    for j, x in enumerate((-190, 0, 190)):
        u = ease(u_(t, .6 + j * .7, .6)); ys = 1000 - 150 * 1.15
        if u > 0: d.line((540 + x * 1.15, ys, 540 + x * 1.15, ys + 345 * u), fill=(255, 255, 255), width=18)
    ph = u_(t, .6, 2.1); j = min(2, int(ph * 3)); fr = ease(u_(t, .6 + j * .7, .6)); mano_en(b, "z", 540 + (-190 + 190 * j) * 1.15 + 10, 1000 - 172 + 345 * fr, .6, 0, 200)
def S20(b, t, T):
    bg(b, "menta", t); titulo(b, "MUÑECA FUERTE", t, 0, 290, 96); pizarra(b, t, .05, 540, 960, 1.15); d = ImageDraw.Draw(b)
    u = u_(t, .3, 2.2); n = int(70 * u)
    pts = [(540 + 130 * math.sin(j / 70 * 2 * math.pi * 2.2) , 960 + 90 * math.cos(j / 70 * 2 * math.pi * 2.2) - 20) for j in range(n)]
    if len(pts) > 1: d.line(pts, fill=(255, 255, 255), width=16, joint="curve")
    if pts: mano_en(b, "z", pts[-1][0] + 10, pts[-1][1], .6, 0, 200)
    chk(b, t, 850, 650, 180, 1.8)
def S21(b, t, T):
    bg(b, "amarillo", t); insignia(b, 3, t, 0, 170, 330, 1.0); titulo(b, "PINZAS", t, 0, 300, 120)
    y = 1000 + 60 * math.sin(t * 3); put(b, A.estrella(10), -50, -50, 0)
    d = ImageDraw.Draw(b); d.ellipse((540 - 62, 1100 - 62, 540 + 62, 1100 + 62), fill=A.ROJO, outline=A.OL, width=9)
    ab = max(0, math.sin(t * 3)); pinza(b, 540, 1030 - 70 * (1 - ab), 0, ab, 1.0)
def S22(b, t, T):
    bg(b, "cielo", t); d = ImageDraw.Draw(b); cols = [A.ROJO, A.AMA, A.VERDE, (90, 150, 235), A.ROSA]
    d.rounded_rectangle((560, 1080, 960, 1230), 50, fill=CREAM, outline=A.OL, width=10)
    for j, c in enumerate(cols):
        u = ease(u_(t, .1 + j * .45, .9)); x = 120 + j * 70 + (800 - 120 - j * 70) * u * (1 if u > 0 else 0)
        x = 140 + j * 80 + (760 - 140 - j * 80 + (0 if u >= 1 else 0)) * u; y = 1130 - 380 * math.sin(math.pi * u) * (1 if 0 < u < 1 else 0) - (0 if u < 1 else 0)
        if u >= 1: x = 640 + j * 55; y = 1100
        d.ellipse((x - 56, y - 56, x + 56, y + 56), fill=c, outline=A.OL, width=9)
def S23(b, t, T):
    bg(b, "durazno", t); d = ImageDraw.Draw(b); k = 1 + .12 * math.sin(t * 7)
    cx, cy = 400, 800; rx, ry = 200 * k, 170 / k; d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(90, 150, 235), outline=A.OL, width=10)
    cx2, cy2 = 720, 980; rx, ry = 140 / k, 120 * k; d.ellipse((cx2 - rx, cy2 - ry, cx2 + rx, cy2 + ry), fill=A.VERDE, outline=A.OL, width=10)
    for j, (x, y) in enumerate(((330, 1120), (560, 1160))):
        rr = 80; d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(214, 150, 92), outline=A.OL, width=9)
        a = t * 3 + j; d.line((x, y, x + math.cos(a) * 62, y + math.sin(a) * 62), fill=A.OL, width=8); d.ellipse((x - 44, y - 44, x + 44, y + 44), outline=A.OL, width=7)
def S24(b, t, T):
    bg(b, "lila", t); insignia(b, 4, t, 0, 170, 330, 1.0); per(b, "m", "feliz", t, 400, 880, .8); frase(b, t, "Mira, así", 760, 640, 80, .3, tail="left"); mano_en(b, "tres", 820, 1160, .5, 0)
def S25(b, t, T):
    bg(b, "menta", t); hoja_esc(b, 540, 860, .8, -4, t, .2, 2.0, ["mi casa", "el sol"], "limpia", True, .6)
    for j in range(4): put(b, A.corazon(80 + 20 * j), 160 + j * 240, (1500 - 340 * ((t * .5 + j * .27) % 1)), 1, 0)
def S26(b, t, T):
    bg(b, "amarillo", t); insignia(b, 5, t, 0, 170, 330, 1.0); per(b, "n", "orgulloso", t, 540, 900, .85); estrellas(b, t, .3, (540, 900), 6, 360)
def S27(b, t, T):
    bg(b, "cielo", t); per(b, "n", "feliz", t, 360, 900, .7); frase(b, t, "¡Lo logré!", 700, 560, 84, .3, tail="left"); hoja_esc(b, 780, 1050, .5, 6, t, .2, 1.2, ["mi casa"], "limpia", False)
def S28(b, t, T):
    bg(b, "menta", t); hoja_esc(b, 540, 860, .85, -5, t, .2, 2.4, ["el sol", "la luna", "mi casa"], "limpia", True, .6); estrellas(b, t, 2.4, (540, 860), 6, 470)
def S29(b, t, T):
    bg(b, "lila", t); titulo(b, "6 O 7 AÑOS", t, 0, 290, 110); put(b, A.calendario(640, 560, 5), 540, 850 + bob(t, 6, 1.2), pop(t, .2, .35), -3)
def S30(b, t, T):
    bg(b, "noche", t); mano_en(b, "tres", 700, 1230, 1.0, 6 * math.sin(t * 10)); rayas(b, 460, 800, t, 8, 230, 320); frase(b, t, "¡Ay, me duele!", 540, 420, 76, .3, tail="left")
def S31(b, t, T):
    bg(b, "menta", t); per(b, "m", "feliz", t, 540, 880, .85, shirt=(60, 160, 110)); titulo(b, "LA MAESTRA", t, 0, 290, 110); chk(b, t, 840, 640, 190, .6)
def S32(b, t, T):
    bg(b, "cielo", t); per(b, "m", "feliz", t, 540, 880, .85, shirt=(60, 130, 200)); titulo(b, "TERAPEUTA", t, 0, 290, 110); chk(b, t, 840, 640, 190, .6)
def S33(b, t, T):
    bg(b, "menta", t); put(b, A.sello("NO ES UN PROBLEMA", 960, 280, A.VERDE, 100), 540, 420, pop(t, .05, .3), -4); per(b, "n", "feliz", t, 540, 960, .8)
def S34(b, t, T):
    bg(b, "amarillo", t); planta(b, t, 0, 540, 1080, 1.0); estrellas(b, t, .6, (540, 760), 6, 360)
def S35(b, t, T):
    bg(b, "cielo", t); per(b, "n", "feliz", t, 540, 960, .8); frase(b, t, "¿Cómo agarra el\nlápiz tu hijo?", 540, 520, 76, .1, tail="left")
def S36(b, t, T):
    bg(b, "amarillo", t); frase(b, t, "¿Cómo agarra el\nlápiz tu hijo?", 540, 480, 76, 0, tail="left")
    for j, (tp, x, t0, lab) in enumerate((("puno", 270, .3, "PUÑO"), ("cuatro", 590, 1.2, "4 DEDOS"), ("tres", 900, 2.1, "3 DEDOS"))):
        k = pop(t, t0, .35)
        if k > .05: mano_en(b, tp, x, 1150 + (1 - k) * 200, .5 * k + 0.001, 0)
        lb(lab, x - 100, 1200, b, t, t0 + .25, 50)
def S37(b, t, T):
    bg(b, "cielo", t); titulo(b, "DÉJALO EN\n*COMENTARIOS", t, 0, 300, 100); per(b, "m", "feliz", t, 540, 1580, .7)

_W = [0,7,10,20,29,36,40,45,52,58,68,72,78,84,89,98,106,111,119,130,141,150,154,158,162,170,177,184,192,203,212,221,226,230,237,239,245,255]
_F = [S00,S01,S02,S03,S04,S05,S06,S07,S08,S09,S10,S11,S12,S13,S14,S15,S16,S17,S18,S19,S20,S21,S22,S23,S24,S25,S26,S27,S28,S29,S30,S31,S32,S33,S34,S35,S36,S37]
SHOTS = [(w, f, [('golpe' if i % 2 else 'brillo', 0.15, -10)], i == 0) for i, (w, f) in enumerate(zip(_W, _F))]

def _b(i): return ta(i) - 0.04
SHOTS = [(0.0 if i == 0 else _b(w), f, s, n) for i, (w, f, s, n) in enumerate(SHOTS)]
for i in range(1, len(SHOTS)): assert SHOTS[i][0] > SHOTS[i - 1][0], (i, SHOTS[i][0], SHOTS[i - 1][0])
BOUNDS = [(SHOTS[i][0], SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TOTAL) for i in range(len(SHOTS))]


# ---------------------------------------------------------------- subtítulos palabra a palabra (zona segura: y ~1340)
def chunks():
    out, cur = [], []
    for i, (w, a, e) in enumerate(WORDS):
        cur.append(i)
        if sum(len(WORDS[x][0]) + 1 for x in cur) >= 16 or len(cur) >= 3 or w.endswith((".", ",", "?", "!", ":", "…")):
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out
CH = chunks()
def subtitulo(b, T):
    for ci, g in enumerate(CH):
        a = WORDS[g[0]][1]; e = WORDS[CH[ci + 1][0]][1] if ci + 1 < len(CH) else TOTAL
        e = min(e, WORDS[g[-1]][2] + .5)
        if a - .03 <= T < e: break
    else: return
    size = 84; f = A.font("baloo", size); ws = [WORDS[i][0].upper().rstrip(",.:…") if False else WORDS[i][0].upper() for i in g]
    sp = 22; total = sum(f.getlength(w) for w in ws) + sp * (len(ws) - 1)
    if total > 900: size = int(84 * 900 / total); f = A.font("baloo", size); total = sum(f.getlength(w) for w in ws) + sp * (len(ws) - 1)
    d = ImageDraw.Draw(b); x = 540 - total / 2; y = 1330; k = pop(T, a, .12); dy = (1 - k) * 18
    for i, w in zip(g, ws):
        cur = WORDS[i][1] - .02 <= T < WORDS[i][2] + .02 or (i == g[-1] and T >= WORDS[i][1])
        d.text((x, y + dy), w, font=f, fill=A.AMA if cur else (255, 255, 255), stroke_width=12, stroke_fill=A.OL, anchor="lm"); x += f.getlength(w) + sp

# ---------------------------------------------------------------- fotograma
def shot_at(T):
    for i, (a, e) in enumerate(BOUNDS):
        if a <= T < e: return i
    return len(SHOTS) - 1

def frame(T):
    i = shot_at(T); a, fn, sfx, nw = SHOTS[i]; e = BOUNDS[i][1]; t = T - a; SHK[0] = SHK[1] = 0.0
    b = Image.new("RGB", (W, H), (255, 244, 222)); fn(b, t, e - a)
    z = 1.03 + .045 * clamp(t / max(e - a, .1)); cw, ch = W / z, H / z
    x0 = max(0.0, min(W - cw, (W - cw) / 2 + SHK[0])); y0 = max(0.0, min(H - ch, (H - ch) / 2 + SHK[1]))
    b = b.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch)); subtitulo(b, T)
    return b

def render_scene(i):
    a, fn, sfx, nw = SHOTS[i]; e = BOUNDS[i][1]; f0, f1 = round(a * FPS), round(e * FPS)
    out = os.path.join(TMP, f"s{i:02d}.mp4"); tmp = os.path.join(TMP, f"s{i:02d}.part.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                          "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    for f in range(f0, f1): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)
    return i


# ---------------------------------------------------------------- audio
def golpe(path):
    if not os.path.exists(path):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "aevalsrc=sin(2*PI*(60+90*exp(-t*22))*t)*exp(-t*8)+0.25*random(0)*exp(-t*60):d=0.6:s=48000", "-ac", "1", path], check=True)
    return path

def mix(out):
    vw = os.path.join(TMP, "voz.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(DESC, "voz.mp3"), "-af",
                    f"aresample=48000,apad,atrim=0:{TOTAL:.2f},acompressor=threshold=-18dB:ratio=3:attack=5:release=120,loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000",
                    "-ac", "1", "-ar", "48000", vw], check=True)
    mw = os.path.join(TMP, "musica.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", os.path.join(SFXD, "musica.mp3"), "-i", vw, "-filter_complex",
                    f"[0:a]aresample=48000,atrim=0:{TOTAL:.2f},loudnorm=I=-28:TP=-8,aresample=48000,aformat=channel_layouts=mono[m0];[1:a]apad,atrim=0:{TOTAL:.2f}[key];"
                    "[m0][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[mus]", "-map", "[mus]", "-ar", "48000", "-ac", "1", mw], check=True)
    efx = []
    for (a, fn, sfx, nw), (s0, s1) in zip(SHOTS, BOUNDS):
        if a > 0 and not nw: efx.append(("whoosh", a - .05, -10))
        for n, dt, db in sfx: efx.append((n, a + dt, db))
    ins, flt, parts = ["-i", vw, "-i", mw], [f"[0:a]apad,atrim=0:{TOTAL:.2f}[v]", f"[1:a]apad,atrim=0:{TOTAL:.2f}[m]"], ["[v]", "[m]"]
    for j, (n, t, db) in enumerate(efx):
        p = golpe(os.path.join(TMP, "golpe.wav")) if n == "golpe" else os.path.join(SFXD, n + ".mp3"); ins += ["-i", p]; ms = max(0, int(t * 1000))
        trim = ",atrim=0:2.2" if n == "lapiz" else (",atrim=0:2.5" if n in ("rasgar", "borrar", "resultado", "brillo") else "")
        flt.append(f"[{j + 2}:a]aresample=48000{trim},loudnorm=I=-25:TP=-6,aresample=48000,volume={db}dB,adelay={ms}|{ms},apad[s{j}]"); parts.append(f"[s{j}]")
    flt.append("".join(parts) + f"amix=inputs={len(parts)}:normalize=0:duration=longest,alimiter=limit=0.95,apad,atrim=0:{TOTAL:.2f}[mx]")
    wav = os.path.join(TMP, "mezcla.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(flt), "-map", "[mx]", "-ac", "2", wav], check=True)
    lst = os.path.join(TMP, "list.txt")
    with open(lst, "w") as f:
        for i in range(len(SHOTS)): f.write(f"file 's{i:02d}.mp4'\n")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium",
                    "-crf", "23", "-maxrate", "2200k", "-bufsize", "4400k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-t", f"{TOTAL:.2f}", "-movflags", "+faststart", out], check=True)

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "info"
    if cmd == "info":
        print("TOTAL %.2f s, escenas %d" % (TOTAL, len(SHOTS)))
        for i, (a, e) in enumerate(BOUNDS): print(i, SHOTS[i][1].__name__, "%.2f-%.2f (%.1fs)" % (a, e, e - a))
    elif cmd == "still":
        for tt in sys.argv[2].split(","): frame(float(tt)).save(f"/tmp/still_{float(tt):.1f}.png")
    elif cmd == "scenes":
        todo = [int(x) for x in sys.argv[2:]] or [i for i in range(len(SHOTS)) if not os.path.exists(os.path.join(TMP, f"s{i:02d}.mp4"))]
        with Pool(2) as p:
            for i in p.imap_unordered(render_scene, todo): print("escena", i, flush=True)
    elif cmd == "mix":
        mix(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "tip_carta.mp4"))

