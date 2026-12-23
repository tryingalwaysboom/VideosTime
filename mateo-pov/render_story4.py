"""Serie «La lista del hospital» · Parte 4. Reutiliza el motor del taller (subtítulos palabra a palabra, tiempos de voz,
transiciones) con escenas, barra y final propios.
Uso: python3 render.py still 10 20 | python3 render.py scenes [i...] | python3 render.py info"""
import os, sys, math, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_story4"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_story4")
sys.path.insert(0, HERE); sys.path.append(os.path.join(HERE, "..", "taller-pov"))
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import numpy as np

R.LAY = os.path.join(HERE, "layers"); R.layer.cache_clear(); R.scaled.cache_clear()
TMP = os.path.join(HERE, "tmp_story4"); os.makedirs(TMP, exist_ok=True)
W, H, FPS = R.W, R.H, R.FPS
put, bg, text, panel, stamp, ficha, etiqueta, dark = R.put, R.bg, R.text, R.panel, R.stamp, R.ficha, R.etiqueta, R.dark
ease, clamp, popscale, back, font, mouth = R.ease, R.clamp, R.popscale, R.back, R.font, R.mouth
F_ANTON, F_UI, F_HAND = R.F_ANTON, R.F_UI, R.F_HAND
YEL, WHITE, OL, GRIS = R.YEL, R.WHITE, R.OL, R.GRIS
ROSA = (255, 120, 150); VERDE = (70, 190, 110); AZ = (70, 130, 230); ROJO = (226, 72, 59); CREMA = (255, 248, 236)
PI_ = math.pi
F_ESC = os.path.join(HERE, "fonts", "Andika-Bold.ttf")      # letra escolar (la que escribe mamá)
F_BAL = os.path.join(HERE, "fonts", "Baloo2-ExtraBold.ttf")  # rótulos de la barra
NAVY = (44, 36, 78)

# pausas entre frases (respiración dramática donde hace falta)
R.GAP.update({"S02": .3, "S03": .4, "S04": .35})
R.TL, R.TOTAL = R.timeline()
R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}
R.TOTAL = math.ceil(R.TL['S04'][1] + .9)   # segundos enteros
R.CH = R.chunks(); TL = R.TL; TOTAL = R.TOTAL
S, E, WT = R.S, R.E, R.WT
R.NOMBRE = {"K": "MI HIJO", "Q": "ENFERMERA"}
R.HIDE_LAST_CAPTION = False

import random

def talk(lid, T): return S(lid) <= T < E(lid)
def t_(lid, w, n=1): return WT(lid, w, n)
CIELO = (186, 220, 236); MINT = (206, 236, 226); AZUL_E = (120, 190, 235)

# ---------------------------------------------------------------- personajes
def nino(c, kind, cx, cy, s, T, lid=None, rot=0, lag=False):
    hab = lid is not None and talk(lid, T)
    put(c, f"mateo_{kind}_hab" if hab else f"mateo_{kind}", cx, cy + 400 * s + 5 * math.sin(T * 2.1), s, rot=rot)
    if hab: mouth(c, cx, cy + 56 * s, T, True, int(26 * s))
    if lag: lagrimas(c, cx, cy, s, T)
    if not hab and kind not in ("llora",) and (T % 3.7) < .12 and not rot:
        d = ImageDraw.Draw(c)
        for ex in (-75, 75):
            x, y = cx + ex * s, cy - 136 * s
            d.ellipse((x - 40 * s, y - 34 * s, x + 40 * s, y + 34 * s), fill=(243, 194, 155))
            d.line((x - 34 * s, y + 4 * s, x + 34 * s, y + 4 * s), fill=OL, width=max(3, int(6 * s)))

def lagrimas(c, cx, cy, s, T):
    d = ImageDraw.Draw(c)
    for k, ex in enumerate((-80, 80)):
        for j in range(3):
            ph = ((T * 1.3) + j / 3 + k * .17) % 1
            x = cx + ex * s + 6 * math.sin(ph * 6); y = cy - 90 * s + ph * 240 * s; r = (10 + 4 * (1 - ph)) * s
            d.ellipse((x - r * .75, y - r, x + r * .75, y + r), fill=(143, 208, 255), outline=(58, 127, 191), width=3)

_ENF = {}
def enfermera_img():
    if "x" not in _ENF:
        im = R.layer("maestra").convert("RGBA"); a = np.array(im).astype(np.int16)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        teal = (g > r + 30) & (b > r + 20) & (abs(g - b) < 70)
        a[..., 0] = np.where(teal, (r * .6 + 60).astype(np.int16), r)
        a[..., 1] = np.where(teal, np.clip(g * .85 + 40, 0, 255).astype(np.int16), g)
        a[..., 2] = np.where(teal, np.clip(b * .9 + 70, 0, 255).astype(np.int16), b)
        hair = (r > 90) & (r < 175) & (g > 50) & (g < 120) & (b < 80) & (r - b > 50)
        for ch, k in ((0, .45), (1, .42), (2, .5)): a[..., ch] = np.where(hair, (a[..., ch] * k).astype(np.int16), a[..., ch])
        im2 = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
        d = ImageDraw.Draw(im2)   # cofia con cruz
        d.rounded_rectangle((620, 120, 980, 250), 40, fill=(250, 252, 255), outline=OL, width=10)
        d.rectangle((785, 150, 815, 222), fill=(226, 72, 80)); d.rectangle((764, 171, 836, 201), fill=(226, 72, 80))
        _ENF["x"] = im2
    return _ENF["x"]
def enfermera(c, cx, cy, s, T, lid=None):
    hab = lid is not None and talk(lid, T)
    im = enfermera_img(); w = int(im.width * s); h = int(im.height * s)
    key = round(s, 3)
    if key not in _ENF: _ENF[key] = im.resize((w, h), Image.LANCZOS)
    c.alpha_composite(_ENF[key], (int(cx - w / 2), int(cy + 200 * s - h / 2 + 3 * math.sin(T * 1.7))))
    if hab: mouth(c, cx, cy - 94 * s, T, True, int(24 * s))

# ---------------------------------------------------------------- fondos dibujados
def pasillo(T, zoom=1.0, fx=.5):
    c = Image.new("RGBA", (W, H), MINT + (255,)); d = ImageDraw.Draw(c)
    d.rectangle((0, 0, W, 260), fill=(236, 246, 244))
    for x in (160, 540, 920): d.rounded_rectangle((x - 110, 40, x + 110, 80), 20, fill=(255, 255, 240))
    d.polygon([(0, 1480), (W, 1480), (W, H), (0, H)], fill=(200, 214, 222))
    for i in range(9): d.line((i * 150 - 200, H, 540 + (i - 4) * 40, 1480), fill=(186, 202, 212), width=4)
    d.rectangle((0, 1440, W, 1490), fill=(160, 196, 200))
    for x0 in (60, 700):
        d.rectangle((x0, 770, x0 + 320, 1460), fill=(220, 232, 238), outline=(140, 170, 180), width=8)
        d.rectangle((x0 + 60, 840, x0 + 260, 1060), fill=(190, 222, 238), outline=(140, 170, 180), width=6)
        d.ellipse((x0 + 270, 1050, x0 + 300, 1080), fill=(170, 180, 190))
    d.rounded_rectangle((360, 650, 720, 730), 18, fill=(70, 140, 200))
    d.text((540, 692), "NEONATOS", font=font(F_BAL, 64), fill=WHITE, anchor="mm")
    d.line((0, 1100, W, 1100), fill=(170, 210, 205), width=14)
    if zoom > 1.001:
        cc = c.resize((int(W * zoom), int(H * zoom)), Image.BILINEAR); ox = (cc.width - W) * fx; oy = (cc.height - H) * .5
        c = cc.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
    return c

def incubadora(c, cx, cy, s, T, bebe=True):
    d = ImageDraw.Draw(c)
    d.rectangle((cx - 30 * s, cy + 170 * s, cx + 30 * s, cy + 420 * s), fill=(170, 180, 196))
    d.rounded_rectangle((cx - 260 * s, cy + 400 * s, cx + 260 * s, cy + 440 * s), 20, fill=(150, 160, 176))
    d.rounded_rectangle((cx - 330 * s, cy + 90 * s, cx + 330 * s, cy + 190 * s), 24 * s, fill=(236, 240, 246), outline=(140, 150, 170), width=max(3, int(6 * s)))
    if bebe:
        br = 1 + .03 * math.sin(T * 2.4)
        d.rounded_rectangle((cx - 150 * s, cy + 10 * s, cx + 110 * s, cy + 100 * s * br), 46 * s, fill=(250, 230, 160), outline=OL, width=max(2, int(4 * s)))
        d.ellipse((cx + 70 * s, cy - 10 * s, cx + 190 * s, cy + 100 * s), fill=(246, 200, 170), outline=OL, width=max(2, int(4 * s)))
        d.arc((cx + 100 * s, cy + 30 * s, cx + 130 * s, cy + 50 * s), 200, 340, fill=OL, width=max(2, int(4 * s)))
        d.arc((cx + 140 * s, cy + 30 * s, cx + 170 * s, cy + 50 * s), 200, 340, fill=OL, width=max(2, int(4 * s)))
        d.ellipse((cx + 112 * s, cy - 6 * s, cx + 160 * s, cy + 18 * s), fill=(250, 240, 245), outline=OL, width=max(2, int(3 * s)))
        for k, (x1, y1, col) in enumerate(((cx + 300 * s, cy - 180 * s, (230, 90, 100)), (cx + 340 * s, cy - 120 * s, (90, 160, 230)), (cx - 300 * s, cy - 160 * s, (240, 200, 80)))):
            sx_, sy_ = (cx + 130 * s, cy + 60 * s) if k < 2 else (cx - 60 * s, cy + 50 * s)
            d.line([(sx_, sy_), ((sx_ + x1) / 2, sy_ - 40 * s + 10 * math.sin(T + k)), (x1, y1)], fill=col, width=max(3, int(7 * s)), joint="curve")
    cup = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dc = ImageDraw.Draw(cup)
    dc.rounded_rectangle((cx - 310 * s, cy - 210 * s, cx + 310 * s, cy + 100 * s), 110 * s, fill=(210, 236, 255, 70), outline=(170, 200, 225, 230), width=max(3, int(8 * s)))
    dc.line((cx - 200 * s, cy - 170 * s, cx - 260 * s, cy - 20 * s), fill=(255, 255, 255, 150), width=max(3, int(14 * s)))
    for ox in (-200, 200): dc.ellipse((cx + ox * s - 45 * s, cy - 20 * s, cx + ox * s + 45 * s, cy + 60 * s), outline=(150, 180, 210, 230), width=max(3, int(7 * s)))
    c.alpha_composite(cup)

def monitor(c, x, y, s, T):
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((x - 150 * s, y - 100 * s, x + 150 * s, y + 100 * s), 18 * s, fill=(34, 40, 52), outline=(120, 130, 150), width=max(3, int(6 * s)))
    pts = []
    for i in range(60):
        u = i / 59; ph = (u * 2 + T * 1.2) % 1
        v = -70 if .48 < ph < .5 else (40 if .5 <= ph < .52 else (-12 * math.sin(ph * 20) if ph < .3 else 0))
        pts.append((x - 130 * s + u * 260 * s, y + v * s * .9))
    d.line(pts, fill=(90, 240, 140), width=max(2, int(5 * s)))
    if (T * 1.2) % 1 < .15: d.ellipse((x + 110 * s, y - 85 * s, x + 135 * s, y - 60 * s), fill=(255, 90, 90))
    corazon(d, x - 108 * s, y - 70 * s, 11 * s, (90, 240, 140)); d.text((x - 90 * s, y - 70 * s), "152", font=font(F_BAL, int(30 * s)), fill=(90, 240, 140), anchor="lm")

def sala_nicu(T, z=1.0, foco=(540, 980)):
    c = Image.new("RGBA", (W, H), (222, 238, 246, 255)); d = ImageDraw.Draw(c)
    d.rectangle((0, 1350, W, H), fill=(200, 216, 228))
    for x in (120, 960): d.rounded_rectangle((x - 70, 300, x + 70, 1350), 30, fill=(236, 246, 252))
    incubadora(c, 540, 980, 1.0, T); monitor(c, 860, 660, 1.0, T)
    if z > 1.001:
        cc = c.resize((int(W * z), int(H * z)), Image.BILINEAR)
        ox = clamp((foco[0] * z - W / 2) / (cc.width - W)) * (cc.width - W); oy = clamp((foco[1] * z - H / 2) / (cc.height - H)) * (cc.height - H)
        c = cc.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
    return c

def vidrio(c, T, marco=True):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon([(80, 420), (300, 420), (120, 1500), (-100, 1500)], fill=(255, 255, 255, 40))
    d.polygon([(700, 420), (760, 420), (560, 1500), (500, 1500)], fill=(255, 255, 255, 30))
    c.alpha_composite(lay)
    if marco:
        d = ImageDraw.Draw(c)
        d.rectangle((0, 0, W, 400), fill=MINT); d.rectangle((0, 1560, W, H), fill=MINT)
        d.rectangle((0, 380, W, 420), fill=(170, 190, 200)); d.rectangle((0, 1540, W, 1580), fill=(170, 190, 200))

def carro(T):
    c = Image.new("RGBA", (W, H), (22, 26, 52, 255)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((90, 420, 990, 1180), 80, fill=(40, 52, 96))
    for k in range(6):
        x = (1100 - ((T * 420 + k * 260) % 1400)); d.ellipse((x - 40, 640 + 30 * (k % 2), x + 40, 720 + 30 * (k % 2)), fill=(255, 214, 120))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle((90, 420, 990, 1180), 80, fill=(120, 150, 220, 40))
    c.alpha_composite(lay); d = ImageDraw.Draw(c)
    d.rectangle((0, 1180, W, H), fill=(60, 50, 64)); d.rounded_rectangle((-40, 1220, W + 40, 1700), 90, fill=(86, 72, 92))
    return c

# ---------------------------------------------------------------- papel y escritura con crayola
def papel(c, cx, cy, w, h, rot=0, sombra=True, pliegues=0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if sombra: d.rectangle((cx - w / 2 + 12, cy - h / 2 + 18, cx + w / 2 + 12, cy + h / 2 + 18), fill=(40, 30, 20, 70))
    lay = lay.filter(ImageFilter.GaussianBlur(10)); d = ImageDraw.Draw(lay)
    d.rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), fill=(255, 253, 246), outline=(210, 200, 185), width=3)
    for i in range(1, pliegues + 1):
        y = cy - h / 2 + h * i / (pliegues + 1); d.line((cx - w / 2, y, cx + w / 2, y), fill=(220, 212, 196), width=4)
    if rot: lay = lay.rotate(rot, center=(cx, cy), resample=Image.BICUBIC)
    c.alpha_composite(lay)

def letra(L, x, y, w, h, var=None):
    """trazos de la letra en la caja (x,y,w,h); var: 'acostada' / 'huevo'"""
    P = lambda u, v: (x + u * w, y + v * h)
    if L == "H" and var == "acostada": return [[P(0, .15), P(1, .25)], [P(0, .85), P(1, .95)], [P(.5, .2), P(.5, .9)]]
    if L == "H": return [[P(0, 0), P(0, 1)], [P(1, 0), P(1, 1)], [P(0, .5), P(1, .5)]]
    if L == "L": return [[P(0, 0), P(0, 1), P(.8, 1)]]
    if L == "A": return [[P(.5, 0), P(0, 1)], [P(.5, 0), P(1, 1)], [P(.22, .64), P(.78, .64)]]
    if L == "O":
        out = []
        for i in range(41):
            a = -PI_ / 2 - 2 * PI_ * i / 40
            ry = .5; rx = .5 * (1 - (.28 if (var == "huevo" and math.sin(a) < 0) else 0))
            out.append(P(.5 + rx * math.cos(a), .5 + ry * math.sin(a)))
        return [out]
    return []

def recorrido(trazos, u):
    L = [sum(math.dist(t[i], t[i + 1]) for i in range(len(t) - 1)) for t in trazos]; tot = sum(L) or 1
    obj = u * tot; out = []; tip = trazos[0][0] if trazos else (0, 0)
    for t, l in zip(trazos, L):
        if obj <= 0: break
        if obj >= l: out.append(t); tip = t[-1]; obj -= l; continue
        pts = [t[0]]; acc = 0
        for i in range(len(t) - 1):
            sg = math.dist(t[i], t[i + 1])
            if acc + sg >= obj:
                k = (obj - acc) / sg; p = (t[i][0] + (t[i + 1][0] - t[i][0]) * k, t[i][1] + (t[i + 1][1] - t[i][1]) * k)
                pts.append(p); tip = p; break
            acc += sg; pts.append(t[i + 1])
        out.append(pts); obj = 0
    return out, tip

def pinta(c, trazos, w, col):
    d = ImageDraw.Draw(c)
    for t in trazos:
        if len(t) > 1: d.line(t, fill=col, width=int(w), joint="curve")
        for p in (t[0], t[-1]): d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=col)

def mano_crayola(c, tip, T, s=.42):
    dx, dy = 1.5 * math.sin(T * 47), 1.5 * math.cos(T * 39)
    put(c, "mano_crayola", tip[0] + (1800 - 295) * s + dx, tip[1] + (1800 - 1663) * s + dy, s)

_MM = {}
def mano_mama(c, tip, T, s=.24):
    if "im" not in _MM:
        im = R.layer("mano_lapiz").convert("RGBA"); a = np.array(im).astype(np.int16)
        g = (a[..., 1] > a[..., 0] + 30) & (a[..., 1] > a[..., 2] + 20)
        a[..., 0] = np.where(g, 236, a[..., 0]); a[..., 1] = np.where(g, (a[..., 1] * .55).astype(np.int16), a[..., 1]); a[..., 2] = np.where(g, 150, a[..., 2])
        im2 = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
        al = np.array(im2)[:, :, 3]; ys, xs = np.nonzero(al > 128); k = np.argmin(xs - ys)
        _MM["im"] = im2; _MM["tip"] = (xs[k], ys[k])
        R.layer.cache_clear()
    im2 = _MM["im"]; tx, ty = _MM["tip"]; key = s
    if key not in _MM: _MM[key] = im2.resize((int(im2.width * s), int(im2.height * s)), Image.LANCZOS)
    sp = _MM[key]
    c.alpha_composite(sp, (int(tip[0] - tx * s + 1.5 * math.sin(T * 40)), int(tip[1] - ty * s)))

ROJOC = (220, 60, 70); VERDEC = (40, 150, 80); AZULC = (50, 90, 200)
def escribe(c, T, letras, t0, t1, col, ancho=22, mano=True):
    """letras: lista de listas de trazos; se dibujan en orden entre t0 y t1"""
    allt = [t for L in letras for t in L]
    u = clamp((T - t0) / max(.1, t1 - t0))
    hechos, tip = recorrido(allt, u)
    pinta(c, hechos, ancho, col)
    if mano and 0 < u < 1: mano_crayola(c, tip, T)
    return u

HOLA_BOX = lambda cx, cy, sz: [(cx - sz * 2.1 + i * sz * 1.08, cy - sz / 2, sz * .78, sz) for i in range(4)]
def hola(c, cx, cy, sz, T=0, t0=-9, t1=-8, col=ROJOC, ancho=None, huevo=True, mano=True):
    bx = HOLA_BOX(cx, cy, sz)
    ls = [letra(L, *b, var=("huevo" if (L == "O" and huevo) else None)) for L, b in zip("HOLA", bx)]
    return escribe(c, T, ls, t0, t1, col, ancho or sz * .12, mano)

# ---------------------------------------------------------------- barra superior propia
def draw_hud(c, T):
    if T >= tFin - .3 or T < RECAP_FIN - .1: return
    T0 = T - RECAP_FIN + .1
    k = ease(T0 / .3) if T0 < .3 else 1
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    y0 = 150 - 300 * (1 - k)
    d.rounded_rectangle((36, y0, 1044, y0 + 190), 36, fill=(255, 255, 255, 242), outline=(70, 140, 200), width=6)
    d.rounded_rectangle((60, y0 + 20, 220, y0 + 72), 26, fill=(70, 140, 200))
    d.text((140, y0 + 46), "PARTE 1", font=font(F_BAL, 34), fill=WHITE, anchor="mm")
    d.text((240, y0 + 48), "LA LISTA DEL HOSPITAL", font=font(F_BAL, 46), fill=NAVY, anchor="lm")
    d.text((64, y0 + 138), "PALABRAS:", font=font(F_BAL, 34), fill=(130, 120, 150), anchor="lm")
    n = 1 if T >= tPal16 else 0
    pop = 1 + .25 * math.sin(clamp((T - tPal16) / .35) * PI_) if 0 <= T - tPal16 < .35 else 1
    for i in range(4):
        x = 330 + i * 150; on = i < n; ww = 64 * (pop if on else 1)
        d.rounded_rectangle((x - ww, y0 + 110, x + ww, y0 + 166), 16, fill=(255, 220, 110) if on else (238, 240, 246), outline=(200, 186, 205), width=3)
        d.text((x, y0 + 139), "HOLA" if on else "?", font=font(F_BAL, 34), fill=NAVY if on else (190, 186, 200), anchor="mm")
    pts = []
    for i in range(40):
        u = i / 39; ph = (u * 2 + T * 1.2) % 1
        v = -26 if .48 < ph < .5 else (18 if .5 <= ph < .52 else 0)
        pts.append((935 + u * 90, y0 + 138 + v))
    d.line(pts, fill=(236, 80, 110), width=5)
    c.alpha_composite(lay)

def viñeta(c, a=110):
    v = Image.new("L", (W // 8, H // 8), 0); d = ImageDraw.Draw(v); d.ellipse((-30, -10, W // 8 + 30, H // 8 + 10), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(14)).resize((W, H)); dark = Image.new("RGBA", (W, H), (10, 8, 20, a))
    dark.putalpha(Image.eval(v, lambda p: int(a * (1 - p / 255)))); c.alpha_composite(dark)

def corazon(d, cx, cy, r, col):
    pts = [(cx + r * 16 * math.sin(t) ** 3 / 17, cy - r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17) for t in np.linspace(0, 2 * PI_, 40)]
    d.polygon(pts, fill=col)

_PG = {}
def pagina(c, L, cx, cy, w, rot=0, crop=None):
    key = (L, w, crop)
    if key not in _PG:
        im = R.layer("pag_" + L).convert("RGBA")
        if crop: im = im.crop(crop)
        _PG[key] = im.resize((int(w), int(w * im.height / im.width)), Image.LANCZOS)
    im = _PG[key]
    lay = Image.new("RGBA", (im.width + 60, im.height + 60), (0, 0, 0, 0)); ImageDraw.Draw(lay).rectangle((34, 40, im.width + 34, im.height + 40), fill=(40, 30, 20, 90))
    lay = lay.filter(ImageFilter.GaussianBlur(10)); lay.alpha_composite(im, (30, 30))
    if rot: lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    c.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))


# ================================================================ PARTE 2
def letra2(L, x, y, w, h, var=None):
    P = lambda u, v: (x + u * w, y + v * h)
    if L == "V" and var == "torcida": return [[P(.0, .3), P(.12, .55), P(.3, .82), P(.48, 1.0)], [P(.48, 1.0), P(.6, .78), P(.78, .62), P(1.0, .55)]]
    if L == "V": return [[P(0, 0), P(.5, 1), P(1, 0)]]
    if L == "I": return [[P(.5, 0), P(.5, 1)]]
    if L == "E":
        b = [[P(.1, 0), P(.1, 1)], [P(.1, 0), P(.95, 0)], [P(.1, .5), P(.75, .5)], [P(.1, 1), P(.95, 1)]]
        return b[:3] if var == "falta" else b
    return letra(L, x, y, w, h, var)

VIVE_BOX = lambda cx, cy, sz: [(cx - sz * 2.1 + i * sz * 1.08, cy - sz / 2, sz * .78, sz) for i in range(4)]
def vive(c, cx, cy, sz, T=0, t0=-9, t1=-8, col=ROJOC, ancho=None, mano=True, var=None):
    bx = VIVE_BOX(cx, cy, sz)
    ls = [letra2(L, *b) for L, b in zip("VIVE", bx)]
    return escribe(c, T, ls, t0, t1, col, ancho or sz * .12, mano)

GOLD = (255, 205, 80)
def brillos(c, cx, cy, r, T, n=8, col=GOLD):
    d = ImageDraw.Draw(c)
    for i in range(n):
        a = i * 2 * PI_ / n + T * .6; rr = r * (1 + .12 * math.sin(T * 5 + i)); s_ = 16 + 8 * math.sin(T * 6 + i * 1.7)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        d.polygon([(x, y - s_), (x + s_ * .3, y - s_ * .3), (x + s_, y), (x + s_ * .3, y + s_ * .3), (x, y + s_), (x - s_ * .3, y + s_ * .3), (x - s_, y), (x - s_ * .3, y - s_ * .3)], fill=col)

def pajaro(c, cx, cy, s, T, cansado=False):
    d = ImageDraw.Draw(c); bob = 6 * math.sin(T * 3)
    cy += bob
    d.ellipse((cx - 110 * s, cy - 90 * s, cx + 110 * s, cy + 100 * s), fill=(120, 190, 240), outline=OL, width=max(3, int(7 * s)))
    d.ellipse((cx - 70 * s, cy - 10 * s, cx + 60 * s, cy + 80 * s), fill=(200, 232, 250))
    d.polygon([(cx + 95 * s, cy - 30 * s), (cx + 200 * s, cy + 5 * s), (cx + 95 * s, cy + 35 * s)], fill=(255, 180, 60), outline=OL)
    d.line((cx + 98 * s, cy + 3 * s, cx + 180 * s, cy + 5 * s), fill=OL, width=max(2, int(4 * s)))
    if cansado:
        d.arc((cx + 10 * s, cy - 50 * s, cx + 60 * s, cy - 10 * s), 10, 170, fill=OL, width=max(3, int(7 * s)))
        d.line((cx + 5 * s, cy - 42 * s, cx + 65 * s, cy - 42 * s), fill=OL, width=max(3, int(6 * s)))
        for k in range(3):
            ph = (T * .7 + k / 3) % 1
            d.text((cx + 120 * s + ph * 120 * s, cy - 120 * s - ph * 150 * s), "z", font=font(F_BAL, int((40 + 30 * ph) * s)), fill=(90, 90, 140), anchor="mm")
    else:
        d.ellipse((cx + 20 * s, cy - 48 * s, cx + 52 * s, cy - 16 * s), fill=OL)
        d.ellipse((cx + 28 * s, cy - 44 * s, cx + 38 * s, cy - 34 * s), fill=WHITE)
    d.polygon([(cx - 60 * s, cy - 20 * s), (cx - 190 * s, cy - 80 * s - 30 * s * math.sin(T * 8)), (cx - 120 * s, cy + 40 * s)], fill=(90, 160, 220), outline=OL)

def manita(c, cx, cy, s, T, mueve=0.0):
    """mano de bebé sin contorno negro: piel con sombreado suave; mueve 0..1 abre y cierra los dedos"""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    piel, som = (246, 196, 168), (226, 168, 140)
    d.rounded_rectangle((cx - 70 * s, cy + 40 * s, cx + 70 * s, cy + 320 * s), 60 * s, fill=(250, 232, 170))   # manga del body
    d.ellipse((cx - 95 * s, cy - 70 * s, cx + 95 * s, cy + 110 * s), fill=som)
    d.ellipse((cx - 88 * s, cy - 76 * s, cx + 88 * s, cy + 98 * s), fill=piel)
    ap = .5 + .5 * math.sin(T * 7) if mueve else 0
    ap *= mueve
    for i, (ang, ln) in enumerate(((-38, 64), (-14, 82), (6, 86), (26, 78), (48, 62))):
        a = math.radians(ang - 90); L = ln * s * (.55 + .45 * ap) if i else ln * s
        bx, by = cx + 62 * s * math.cos(a), cy + 10 * s + 70 * s * math.sin(a)
        ex, ey = bx + L * math.cos(a), by + L * math.sin(a)
        d.line((bx, by, ex, ey), fill=som, width=int(34 * s)); d.line((bx, by, ex, ey), fill=piel, width=int(28 * s))
        d.ellipse((ex - 15 * s, ey - 15 * s, ex + 15 * s, ey + 15 * s), fill=piel)
    d.ellipse((cx - 40 * s, cy - 20 * s, cx + 30 * s, cy + 40 * s), fill=(252, 214, 190))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.2)))

_DOC = {}
def doctor_img():
    if "x" not in _DOC:
        im = R.layer("maestra").convert("RGBA"); a = np.array(im).astype(np.int16)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        teal = (g > r + 30) & (b > r + 20) & (abs(g - b) < 70)
        a[..., 0] = np.where(teal, (r * .4 + 40).astype(np.int16), r)
        a[..., 1] = np.where(teal, np.clip(g * .7 + 60, 0, 255).astype(np.int16), g)
        a[..., 2] = np.where(teal, (b * .45 + 40).astype(np.int16), b)
        im2 = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
        _DOC["x"] = im2
    return _DOC["x"]
def doctor(c, cx, cy, s, T, k=0):
    im = doctor_img(); key = round(s, 3)
    if key not in _DOC: _DOC[key] = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    sp = _DOC[key]; c.alpha_composite(sp, (int(cx - sp.width / 2), int(cy + 200 * s - sp.height / 2 + 8 * abs(math.sin(T * 9 + k)))))

def monitor_alarma(c, x, y, s, T):
    d = ImageDraw.Draw(c); on = (T * 3) % 1 < .5
    d.rounded_rectangle((x - 150 * s, y - 100 * s, x + 150 * s, y + 100 * s), 18 * s, fill=(60, 20, 26) if on else (34, 40, 52), outline=(255, 80, 80), width=max(3, int(8 * s)))
    pts = []
    for i in range(60):
        u = i / 59; ph = (u * 5 + T * 3.5) % 1
        v = (-60 if ph < .1 else 40 if ph < .16 else 6 * math.sin(ph * 40))
        pts.append((x - 130 * s + u * 260 * s, y + v * s * .9))
    d.line(pts, fill=(255, 90, 90), width=max(2, int(5 * s)))
    corazon(d, x - 108 * s, y - 70 * s, 11 * s, (255, 120, 120)); d.text((x - 90 * s, y - 70 * s), "198", font=font(F_BAL, int(30 * s)), fill=(255, 120, 120), anchor="lm")

def sala_alarma(T, z=1.0, foco=(540, 980)):
    c = Image.new("RGBA", (W, H), (222, 238, 246, 255)); d = ImageDraw.Draw(c)
    d.rectangle((0, 1350, W, H), fill=(200, 216, 228))
    for x in (120, 960): d.rounded_rectangle((x - 70, 300, x + 70, 1350), 30, fill=(236, 246, 252))
    incubadora(c, 540, 980, 1.0, T); monitor_alarma(c, 860, 660, 1.0, T)
    a = int(60 + 60 * (.5 + .5 * math.sin(T * 2 * PI_ * 1.5)))
    c.alpha_composite(Image.new("RGBA", (W, H), (255, 30, 40, a)))
    d = ImageDraw.Draw(c)
    if (T * 1.5) % 1 < .5: d.ellipse((480, 250, 600, 370), fill=(255, 60, 60)); d.ellipse((500, 270, 580, 350), fill=(255, 170, 170))
    if z > 1.001:
        cc = c.resize((int(W * z), int(H * z)), Image.BILINEAR)
        ox = clamp((foco[0] * z - W / 2) / (cc.width - W)) * (cc.width - W); oy = clamp((foco[1] * z - H / 2) / (cc.height - H)) * (cc.height - H)
        c = cc.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
    return c

def noche(T, s0, z0=1.1, z1=1.16):
    c = bg("bg_noche", T, s0, z0, z1, 4)
    return c

def bola_papel(d, x, y, r):
    d.ellipse((x - r, y - r * .8, x + r, y + r * .8), fill=(250, 248, 238), outline=(180, 170, 150), width=5)
    d.line((x - r * .6, y - r * .2, x + r * .5, y + r * .2), fill=(200, 190, 170), width=4); d.line((x - r * .3, y + r * .4, x + r * .6, y - r * .3), fill=(200, 190, 170), width=4)


# ================================================================ PARTE 3
def letra3(L, x, y, w, h, var=None):
    P = lambda u, v: (x + u * w, y + v * h)
    if L == "F": return [[P(.1, 0), P(.1, 1)], [P(.1, 0), P(.95, 0)], [P(.1, .5), P(.75, .5)]]
    if L == "U": return [[P(0, 0), P(0, .65), P(.1, .88), P(.3, 1), P(.5, 1.02), P(.7, 1), P(.9, .88), P(1, .65), P(1, 0)]]
    if L == "T": return [[P(0, 0), P(1, 0)], [P(.5, 0), P(.5, 1)]]
    if L == "R": return [[P(.1, 1), P(.1, 0)], [P(.1, 0), P(.6, 0), P(.85, .08), P(.92, .25), P(.85, .42), P(.6, .5), P(.1, .5)], [P(.5, .5), P(.95, 1)]]
    return letra2(L, x, y, w, h, var)

FU_BOX = lambda cx, cy, sz: [(cx - sz * 3.15 + i * sz * 1.08, cy - sz / 2, sz * .78, sz) for i in range(6)]
def fuerte(c, cx, cy, sz, T=0, t0=-9, t1=-8, col=ROJOC, ancho=None, mano=True):
    ls = [letra3(L, *b) for L, b in zip("FUERTE", FU_BOX(cx, cy, sz))]
    return escribe(c, T, ls, t0, t1, col, ancho or sz * .12, mano)

def mascarilla(d, x, y, s=1.0):
    d.rounded_rectangle((x - 50 * s, y - 30 * s, x + 50 * s, y + 30 * s), 14 * s, fill=(170, 220, 235), outline=(90, 140, 160), width=4)
    for k in (-1, 1): d.line((x + k * 50 * s, y - 20 * s, x + k * 80 * s, y - 40 * s), fill=(240, 240, 240), width=4)

def cinta(d, x, y, ang=20):
    a = math.radians(ang); dx, dy = 50 * math.cos(a), 50 * math.sin(a); nx, ny = -18 * math.sin(a), 18 * math.cos(a)
    d.polygon([(x - dx + nx, y - dy + ny), (x + dx + nx, y + dy + ny), (x + dx - nx, y + dy - ny), (x - dx - nx, y - dy - ny)], fill=(255, 246, 190))

def monitor_lento(c, x, y, s, T, calma):
    """calma 0 = alarma rápida y roja, 1 = latido normal verde"""
    d = ImageDraw.Draw(c); rojo = calma < .7
    col = (255, 90, 90) if rojo else (90, 240, 140)
    d.rounded_rectangle((x - 300 * s, y - 200 * s, x + 300 * s, y + 200 * s), 30 * s, fill=(34, 40, 52), outline=col, width=int(10 * s))
    sp = 3.5 - 2.3 * calma; pts = []
    for i in range(120):
        u = i / 119; ph = (u * (5 - 3 * calma) + T * sp) % 1
        v = -110 if .48 < ph < .5 else (60 if .5 <= ph < .52 else 0)
        pts.append((x - 270 * s + u * 540 * s, y + v * s))
    d.line(pts, fill=col, width=int(8 * s))
    bpm = int(198 - 46 * calma)
    corazon(d, x - 225 * s, y - 150 * s, 22 * s, col); d.text((x - 190 * s, y - 150 * s), f"{bpm}", font=font(F_BAL, int(60 * s)), fill=col, anchor="lm")


# ================================================================ PARTE 4
def bata(c, cx, cy, s, T):
    """bata de hospital enorme encima del niño"""
    d = ImageDraw.Draw(c); y0 = cy + 250 * s; sw = 6 * math.sin(T * 2)
    d.polygon([(cx - 200 * s, y0), (cx + 200 * s, y0), (cx + 380 * s + sw, H + 50), (cx - 380 * s - sw, H + 50)], fill=(150, 205, 230), outline=(80, 140, 170))
    for k in (-1, 1):   # mangas enormes
        d.polygon([(cx + k * 190 * s, y0 + 10 * s), (cx + k * 420 * s, y0 + 420 * s), (cx + k * 300 * s, y0 + 500 * s), (cx + k * 160 * s, y0 + 180 * s)], fill=(140, 196, 222), outline=(80, 140, 170))
    d.arc((cx - 110 * s, y0 - 60 * s, cx + 110 * s, y0 + 80 * s), 20, 160, fill=(80, 140, 170), width=max(3, int(8 * s)))
    for yy in (360, 560): d.ellipse((cx - 14 * s, y0 + yy * s - 14 * s, cx + 14 * s, y0 + yy * s + 14 * s), fill=(250, 250, 255))

def nino_bata(c, kind, cx, cy, s, T, lid=None, lag=False):
    nino(c, kind, cx, cy, s, T, lid, lag=lag); bata(c, cx, cy, s, T)

def dedo(c, x0, y0, x1, y1, s=1.0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.line((x0, y0, x1, y1), fill=(226, 168, 140), width=int(62 * s)); d.line((x0, y0, x1, y1), fill=(243, 194, 160), width=int(54 * s))
    d.ellipse((x1 - 27 * s, y1 - 27 * s, x1 + 27 * s, y1 + 27 * s), fill=(243, 194, 160))
    d.ellipse((x1 - 8 * s, y1 - 22 * s, x1 + 18 * s, y1 + 2 * s), fill=(250, 220, 205))   # uña
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1)))

def manita_agarra(c, cx, cy, s, cierre):
    """mano de bebé que se cierra sobre el dedo (cierre 0..1), sin contorno negro"""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    piel, som = (246, 196, 168), (226, 168, 140)
    d.ellipse((cx - 80 * s, cy - 60 * s, cx + 80 * s, cy + 90 * s), fill=som); d.ellipse((cx - 74 * s, cy - 66 * s, cx + 74 * s, cy + 80 * s), fill=piel)
    for i in range(4):
        x = cx - 54 * s + i * 36 * s; L = (70 - 8 * abs(i - 1.5)) * s
        ang = math.radians(-90 + 150 * cierre)
        ex, ey = x + L * math.cos(ang) * .6, cy - 50 * s + L * math.sin(ang)
        d.line((x, cy - 40 * s, ex, ey), fill=som, width=int(30 * s)); d.line((x, cy - 40 * s, ex, ey), fill=piel, width=int(24 * s))
        d.ellipse((ex - 13 * s, ey - 13 * s, ex + 13 * s, ey + 13 * s), fill=piel)
    d.line((cx + 70 * s, cy + 30 * s, cx + 110 * s, cy - 20 * s + 40 * s * cierre), fill=piel, width=int(28 * s))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1)))

def motorcito(c, cx, cy, s, T):
    d = ImageDraw.Draw(c); j = 4 * math.sin(T * 60)
    d.rounded_rectangle((cx - 150 * s + j, cy - 50 * s, cx + 150 * s + j, cy + 50 * s), 30 * s, fill=(230, 80, 80), outline=OL, width=6)
    d.polygon([(cx - 70 * s + j, cy - 50 * s), (cx - 40 * s + j, cy - 110 * s), (cx + 60 * s + j, cy - 110 * s), (cx + 90 * s + j, cy - 50 * s)], fill=(250, 120, 110), outline=OL)
    for wx in (-90, 90): d.ellipse((cx + wx * s - 40 * s, cy + 20 * s, cx + wx * s + 40 * s, cy + 100 * s), fill=(50, 50, 60))
    for k in range(3):
        ph = (T * 3 + k / 3) % 1
        d.ellipse((cx - 190 * s - ph * 140 * s, cy + 30 * s - ph * 40 * s, cx - 150 * s - ph * 140 * s + 30 * ph * s, cy + 70 * s - ph * 40 * s), fill=(200, 200, 210))

def reloj(c, cx, cy, r, horas):
    d = ImageDraw.Draw(c)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WHITE, outline=NAVY, width=12)
    for k in range(12):
        a = k * PI_ / 6; d.line((cx + .82 * r * math.sin(a), cy - .82 * r * math.cos(a), cx + .92 * r * math.sin(a), cy - .92 * r * math.cos(a)), fill=NAVY, width=6)
    a = horas * PI_ / 6; d.line((cx, cy, cx + .5 * r * math.sin(a), cy - .5 * r * math.cos(a)), fill=NAVY, width=14)
    a = horas * 2 * PI_; d.line((cx, cy, cx + .75 * r * math.sin(a), cy - .75 * r * math.cos(a)), fill=ROJO, width=8)
    d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=NAVY)

def confeti(c, T, t0, n=40):
    d = ImageDraw.Draw(c); rnd = random.Random(3)
    for i in range(n):
        x0 = rnd.uniform(0, W); v = rnd.uniform(300, 700); col = rnd.choice((ROJO, AZ, VERDE, YEL, ROSA))
        y = -40 + (T - t0) * v; x = x0 + 40 * math.sin(T * 3 + i)
        if 0 < y < H: d.rectangle((x - 10, y - 16, x + 10, y + 16), fill=col)


# ================================================================ STORY P4 (estilo de las portadas virales del DÍA 20)
rnd = random.Random(11)
STARS = [(rnd.uniform(30, W - 30), rnd.uniform(60, H - 200), rnd.uniform(5, 13), rnd.uniform(0, 6)) for _ in range(46)]
def _fondo(top, bot):
    c = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(c)
    for y in range(H):
        u = y / H; d.line((0, y, W, y), fill=tuple(int(top[i] + (bot[i] - top[i]) * u) for i in range(3)))
    return c
FONDOS = [_fondo((34, 44, 92), (52, 60, 120)), _fondo((120, 92, 190), (150, 110, 200)), _fondo((30, 50, 96), (70, 60, 130)), _fondo((150, 100, 190), (230, 140, 170))]
def estrella(d, x, y, r, col):
    pts = []
    for i in range(10):
        a = -PI_ / 2 + i * PI_ / 5; rr = r if i % 2 == 0 else r * .45
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=col)
def fondo(T, i, z=1.0):
    c = FONDOS[i].copy(); d = ImageDraw.Draw(c)
    for x, y, r, ph in STARS:
        a = .6 + .4 * math.sin(T * 2.2 + ph); estrella(d, x, y, r * a, (255, 214, 110))
    if z > 1.001:
        cc = c.resize((int(W * z), int(H * z)), Image.BILINEAR); ox, oy = (cc.width - W) // 2, (cc.height - H) // 2
        c = cc.crop((ox, oy, ox + W, oy + H))
    return c

def tag_rojo(c, T, txt, y=400, t0=0.0):
    """etiqueta de precio roja con cordel (como DÍA 20)"""
    k = popscale(T, t0, .35)
    if k <= .02: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    w = 210; sw = 2 * math.sin(T * 2)
    d.line((300, y - 60, 345, y), fill=(240, 220, 160), width=5)
    d.polygon([(330, y), (380, y - 55), (540 + w, y - 55), (540 + w, y + 55), (380, y + 55)], fill=(214, 58, 58), outline=(255, 255, 255))
    d.line([(330, y), (380, y - 55), (540 + w, y - 55), (540 + w, y + 55), (380, y + 55), (330, y)], fill=(255, 255, 255), width=6)
    d.ellipse((358, y - 12, 382, y + 12), fill=(255, 255, 255))
    d.text((565, y + 2), txt, font=font(F_BAL, 88), fill=WHITE, anchor="mm")
    lay = lay.rotate(-4 + sw, center=(540, y), resample=Image.BICUBIC)
    if k != 1: lay = lay.resize((int(W * k), int(H * k))); c.alpha_composite(lay, (int(540 - 540 * k), int(y - y * k)))
    else: c.alpha_composite(lay)

def tag_amarillo(c, T, txt, t0, y=1330):
    k = popscale(T, t0, .35)
    if k <= .02: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = font(F_BAL, 60); w = d.textlength(txt, font=f) / 2 + 50
    d.line((540 - w - 90, y - 40, 540 - w, y), fill=(240, 220, 160), width=5)
    d.polygon([(540 - w - 30, y), (540 - w, y - 50), (540 + w, y - 50), (540 + w, y + 50), (540 - w, y + 50)], fill=(250, 214, 92))
    d.line([(540 - w - 30, y), (540 - w, y - 50), (540 + w, y - 50), (540 + w, y + 50), (540 - w, y + 50), (540 - w - 30, y)], fill=(120, 80, 30), width=4)
    d.ellipse((540 - w - 12, y - 10, 540 - w + 8, y + 10), fill=(120, 80, 30))
    d.text((540 + 10, y + 2), txt, font=f, fill=(60, 40, 20), anchor="mm")
    lay = lay.rotate(-2, center=(540, y), resample=Image.BICUBIC)
    if k != 1: lay = lay.resize((int(W * k), int(H * k))); c.alpha_composite(lay, (int(540 - 540 * k), int(y - y * k)))
    else: c.alpha_composite(lay)

def banderines(c, T, txt, y=1040):
    d = ImageDraw.Draw(c); cols = [(230, 80, 90), (90, 170, 230), (250, 200, 80), (120, 200, 120), (200, 120, 220)]
    n = len(txt); x0 = 540 - n * 45
    d.line((x0 - 40, y - 10, x0 + n * 90 + 40, y - 10), fill=(60, 50, 50), width=4)
    for i, ch in enumerate(txt):
        if ch == " ": continue
        x = x0 + i * 90 + 45; yy = y + 8 * math.sin(T * 3 + i)
        d.rectangle((x - 38, yy - 10, x + 38, yy + 74), fill=cols[i % 5], outline=WHITE, width=3)
        d.text((x, yy + 32), ch, font=font(F_ESC, 56), fill=WHITE, anchor="mm")

def body_bebe(c, cx, cy, s, T):
    d = ImageDraw.Draw(c); cy += 6 * math.sin(T * 1.8)
    col, sh = (170, 210, 245), (130, 175, 220)
    d.rounded_rectangle((cx - 150 * s, cy - 170 * s, cx + 150 * s, cy + 170 * s), 80 * s, fill=col, outline=sh, width=8)
    for k in (-1, 1):
        d.rounded_rectangle((cx + k * 140 * s - 70 * s, cy - 160 * s, cx + k * 140 * s + 70 * s, cy - 20 * s), 40 * s, fill=col, outline=sh, width=8)
        d.rounded_rectangle((cx + k * 70 * s - 60 * s, cy + 120 * s, cx + k * 70 * s + 60 * s, cy + 280 * s), 40 * s, fill=col, outline=sh, width=8)
    d.ellipse((cx - 70 * s, cy - 210 * s, cx + 70 * s, cy - 150 * s), fill=(240, 248, 255))
    d.rounded_rectangle((cx - 110 * s, cy - 50 * s, cx + 110 * s, cy + 30 * s), 20 * s, fill=WHITE, outline=(200, 160, 180), width=5)
    for j in range(4):
        x = cx - 75 * s + j * 50 * s; d.line((x - 16 * s, cy + 8 * s, x + 16 * s, cy + 8 * s), fill=(200, 160, 180), width=6)

def burbuja(c, x, y, al):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    dl.rounded_rectangle((x - 150, y - 46, x + 150, y + 46), 46, fill=(255, 255, 255, al))
    dl.ellipse((x - 130, y - 30, x - 70, y + 30), fill=(200, 210, 230, al))
    for j in range(3): dl.ellipse((x - 40 + j * 40 - 10, y - 10, x - 40 + j * 40 + 10, y + 10), fill=(150, 160, 180, al))
    corazon(dl, x + 115, y, 18, (235, 70, 100, al))
    c.alpha_composite(lay)

def draw_hud(c, T): pass
R.draw_caption = lambda c, T: None     # como las portadas guía: sin subtítulos, solo etiquetas
tShh = t_("S01", "Shhh…"); tSecreto = t_("S01", "secreto?")
tParte = t_("S02", "parte"); tNadie = t_("S02", "nadie")
tHerm = t_("S03", "hermanito…"); tNombre = t_("S03", "nombre.")
tGana = t_("S04", "gana"); tCor = t_("S04", "corazones"); tTuyo = t_("S04", "¡Déjame")
tFin = TOTAL + 1

def sc1(T):
    k = ease(clamp((T + .05) / .6))
    c = fondo(T, 0, 1.06 - .04 * k)
    tag_rojo(c, T, "PARTE 4", 400, .05)
    nino(c, "timido", 540, 1100 - 140 * k, .95, T, "S01")
    tag_amarillo(c, T, "¿QUIERES UN SECRETO?", tShh + .2)
    return c

def sc2(T):
    s0 = S("S02") - .12
    c = fondo(T, 1, 1.0 + .03 * (T - s0) / 4)
    tag_rojo(c, T, "PARTE 4", 400, s0)
    nino(c, "feliz", 540, 930, .95, T, "S02")
    banderines(c, T, "YA SALIÓ", 1150)
    tag_amarillo(c, T, "¿QUÉ PASÓ AL ENTRAR?", tNadie - .25)
    return c

def sc3(T):
    s0 = S("S03") - .12
    c = fondo(T, 2, 1.02)
    tag_rojo(c, T, "PARTE 4", 400, s0)
    nino(c, "timido", 360, 960, .9, T, "S03")
    k = ease(clamp((T - tHerm + .3) / .6))
    if k > 0: body_bebe(c, 800, 920 + 220 * (1 - k), .8, T)
    tag_amarillo(c, T, "¿CÓMO SE LLAMARÁ?", tNombre - .3)
    return c

COMENTS = [("mamá de Sofi 🌸", "Matías porfa", (236, 120, 160), "M", 128), ("Carmen R.", "Julián", (90, 150, 230), "C", 96), ("abuela_tere", "Nombre: BETO", (120, 190, 120), "A", 74)]
def corazon_linea(d, cx, cy, r, col, w=5):
    pts = [(cx + r * 16 * math.sin(t) ** 3 / 17, cy - r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17) for t in np.linspace(0, 2 * PI_, 60)]
    d.line(pts + [pts[0]], fill=col, width=w, joint="curve")
def no_me_gusta(d, cx, cy, col, w=5):
    """pulgar hacia abajo en línea, como el icono de TikTok"""
    d.rounded_rectangle((cx - 26, cy - 26, cx + 10, cy + 6), 8, outline=col, width=w)
    d.line([(cx + 10, cy - 24), (cx + 22, cy - 24), (cx + 22, cy + 4), (cx + 10, cy + 4)], fill=col, width=w)
    d.line([(cx - 8, cy + 6), (cx - 4, cy + 26), (cx + 4, cy + 26), (cx + 4, cy + 6)], fill=col, width=w)
GRIS_TT = (150, 150, 158)
def comentarios(c, T, t0):
    """sección de comentarios igual que TikTok: avatar, usuario en gris, comentario, 'X min  Responder', corazón con número y no me gusta"""
    k = ease(clamp((T - t0) / .4))
    if k <= 0: return
    y0 = 1030 + 420 * (1 - k)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, y0, W, y0 + 560), 36, fill=(255, 255, 255, 252))
    d.rounded_rectangle((470, y0 + 16, 610, y0 + 26), 5, fill=(220, 220, 226))
    fU, fT, fM, fN = font(F_UI, 36), font(F_UI, 50), font(F_UI, 32), font(F_UI, 30)
    for i, (user, txt, col, ini, likes) in enumerate(COMENTS):
        ti = t0 + .25 + i * .45; u = ease(clamp((T - ti) / .3))
        if u <= 0: continue
        y = y0 + 52 + i * 168 + 30 * (1 - u); al = int(255 * u)
        d.ellipse((40, y, 140, y + 100), fill=col + (al,))
        d.text((90, y + 50), ini, font=font(F_UI, 48), fill=(255, 255, 255, al), anchor="mm")
        d.text((170, y + 16), user.replace(" 🌸", ""), font=fU, fill=GRIS_TT + (al,), anchor="lm")
        d.text((170, y + 66), txt, font=fT, fill=(22, 22, 26, al), anchor="lm")
        d.text((170, y + 120), f"{i * 3 + 2} min", font=fM, fill=GRIS_TT + (al,), anchor="lm")
        d.text((300, y + 120), "Responder", font=fM, fill=(130, 130, 138, al), anchor="lm")
        # corazón + número que sube (likes)
        th = ti + .45; f = clamp((T - th) / .2)
        hx, hy = 880, y + 48
        if f > 0:
            sc = 1 + .35 * math.sin(f * PI_) if f < 1 else 1
            corazon(d, hx, hy, 30 * sc, (240, 50, 80, al))
        else:
            corazon_linea(d, hx, hy, 30, GRIS_TT + (al,))
        n = int(likes * ease(clamp((T - th) / 1.2))) if f > 0 else 0
        if n: d.text((hx, hy + 52), str(n), font=fN, fill=GRIS_TT + (al,), anchor="mm")
        no_me_gusta(d, 990, hy, GRIS_TT + (al,))
    c.alpha_composite(lay)

def sc4(T):
    s0 = S("S04") - .12
    c = fondo(T, 3, 1.02)
    tag_rojo(c, T, "PARTE 4", 400, s0)
    nino(c, "feliz_crayola", 540, 950, .8, T)
    if talk("S04", T): mouth(c, 540, 950 + 56 * .8, T, True, int(26 * .8))
    d = ImageDraw.Draw(c)
    k = popscale(T, tGana - .2, .4)
    if k > .02:
        d.rounded_rectangle((540 - 400 * k, 490, 540 + 400 * k, 640), 46, fill=WHITE, outline=(214, 58, 58), width=10)
        if k > .7:
            d.ellipse((165, 510, 275, 620), fill=VERDE); d.text((220, 565), "B", font=font(F_BAL, 80), fill=WHITE, anchor="mm")
            d.text((590, 530), "gana el nombre", font=font(F_BAL, 54), fill=NAVY, anchor="mm")
            d.text((560, 595), "con más", font=font(F_BAL, 54), fill=NAVY, anchor="mm")
            corazon(d, 715, 595, 28, (235, 60, 90))
    comentarios(c, T, tCor - .5)
    tag_amarillo(c, T, "¡COMENTA TU NOMBRE!", tTuyo - .2, y=1665)
    return c

SCENES = [(0, sc1), (S("S02") - .12, sc2), (S("S03") - .12, sc3), (S("S04") - .12, sc4)]
IMPACTS = [tNadie]
SUAVES = {S("S03") - .12}
TW = .22
def frame(T):
    idx = max(i for i, (t, f) in enumerate(SCENES) if T >= t)
    t0, fn = SCENES[idx]
    c = fn(T)
    u = (T - t0) / TW
    if idx > 0 and u < 1 and t0 not in SUAVES:
        e = ease(u); prev = SCENES[idx - 1][1](T)
        k = int(2 + 22 * math.sin(PI_ * u))
        cv = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        cv.alpha_composite(R.hblur(prev, k), (int(-W * e), 0)); cv.alpha_composite(R.hblur(c, k), (int(W * (1 - e)), 0))
        c = cv
    elif idx > 0 and (T - t0) < .45 and t0 in SUAVES:
        prev = SCENES[idx - 1][1](T); c = Image.blend(prev, c, ease((T - t0) / .45))
    punch = sum(.03 * math.exp(-(T - ch[0]) * 9) for ch in R.CH if 0 <= T - ch[0] < .5)
    zz = 1 + punch + .02 * ((T - t0) / 6 % 1)
    if zz > 1.002:
        cc = c.resize((int(W * zz), int(H * zz)), Image.BILINEAR)
        ox = (cc.width - W) / 2 + 6 * math.sin(T * .7); oy = (cc.height - H) / 2 + 5 * math.cos(T * .5)
        c = cc.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
    if idx > 0 and 0 <= T - t0 < .16 and t0 not in SUAVES:
        c.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(100 * (1 - (T - t0) / .16)))))
    amp = sum(14 * math.exp(-(T - ti) * 7) for ti in IMPACTS if 0 <= T - ti < .7)
    if amp > .6:
        cc = c.resize((int(W * 1.04), int(H * 1.04)), Image.BILINEAR)
        ox = (cc.width - W) / 2 + amp * math.sin(T * 95); oy = (cc.height - H) / 2 + amp * math.cos(T * 71)
        c = cc.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
    c.alpha_composite(R.VIG)
    c.alpha_composite(R.grains()[int(T * 24) % 4])
    draw_hud(c, T)
    R.draw_caption(c, T)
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
        with Pool(int(os.environ.get("JOBS", "3"))) as pool:
            pool.starmap(render_scene, [(i, os.path.join(TMP, f"s{i:02d}.mp4")) for i in ids])
