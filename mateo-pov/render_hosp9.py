"""Serie «La lista del hospital» · Parte 8. Reutiliza el motor del taller (subtítulos palabra a palabra, tiempos de voz,
transiciones) con escenas, barra y final propios.
Uso: python3 render.py still 10 20 | python3 render.py scenes [i...] | python3 render.py info"""
import os, sys, math, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_hosp9"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_hosp9")
sys.path.insert(0, HERE); sys.path.append(os.path.join(HERE, "..", "taller-pov"))
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import numpy as np

R.LAY = os.path.join(HERE, "layers"); R.layer.cache_clear(); R.scaled.cache_clear()
TMP = os.path.join(HERE, "tmp_hosp9"); os.makedirs(TMP, exist_ok=True)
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
R.GAP.update({"F01": .3, "F02": .3, "F03": .3, "F04": .25, "F05": .25, "F06": .3, "F07": .35, "F08": .25, "F09": .3, "F10": .3, "F11": .3, "F12": .3, "F13": .35, "F14": .3, "F15": .4, "F16": .3, "F17": .3, "F18": .5, "F19": .45})
R.TL, R.TOTAL = R.timeline()
R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}
R.TOTAL = math.ceil(R.TL['F19'][1] + .1)   # segundos enteros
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


# ================================================================ PARTE 5
PAPEL_COL = [(255, 214, 102), (130, 200, 255), (255, 150, 170), (150, 225, 150), (255, 180, 110), (200, 170, 250)]
LET_FN = {"O": letra, "L": letra, "H": letra, "A": letra, "I": letra2, "V": letra2, "E": letra2, "F": letra3, "U": letra3, "R": letra3, "T": letra3}
_TILE = {}
def tile(L, sz, col, rot=0):
    """letra recortada en papel de color (cuadrado algo irregular)"""
    key = (L, int(sz), col, round(rot, 1))
    if key in _TILE: return _TILE[key]
    m = int(sz * .35); im = Image.new("RGBA", (int(sz) + 2 * m, int(sz * 1.2) + 2 * m), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w_, h_ = sz, sz * 1.2; x0, y0 = m, m
    d.polygon([(x0 + 4, y0 + 10), (x0 + w_, y0), (x0 + w_ - 6, y0 + h_), (x0, y0 + h_ - 6)], fill=(60, 40, 30, 70))
    sh = im.filter(ImageFilter.GaussianBlur(6)); im = Image.new("RGBA", im.size, (0, 0, 0, 0)); im.alpha_composite(sh, (6, 10)); d = ImageDraw.Draw(im)
    d.polygon([(x0 + 4, y0 + 10), (x0 + w_, y0), (x0 + w_ - 6, y0 + h_), (x0, y0 + h_ - 6)], fill=col)
    if L == "?":
        d.text((x0 + w_ / 2, y0 + h_ / 2), "?", font=font(F_BAL, int(sz * .9)), fill=NAVY, anchor="mm")
    else:
        tr = LET_FN[L](L, x0 + sz * .2, y0 + sz * .25, sz * .6, sz * .72)
        pinta(im, tr, max(4, sz * .13), NAVY)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    _TILE[key] = im
    return im

def put_tile(c, L, cx, cy, sz, col, rot=0, k=1.0):
    if k <= .02: return
    im = tile(L, sz * k, col, rot)
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

ROTS = [-9, 6, -4, 11, -7, 5]
def cartel(c, cx, cy, sz, T=0, letras="OLIVER", tiempos=None, marco=True, k=1.0):
    """cartulina con las letras pegadas torcidas; tiempos: instante en que aparece cada letra"""
    n = len(letras); w_ = (n * sz * 1.15 + sz * .8) * k; h_ = sz * 2.0 * k
    if marco:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((cx - w_ / 2 + 10, cy - h_ / 2 + 16, cx + w_ / 2 + 10, cy + h_ / 2 + 16), 30 * k, fill=(40, 30, 20, 80))
        lay = lay.filter(ImageFilter.GaussianBlur(12)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((cx - w_ / 2, cy - h_ / 2, cx + w_ / 2, cy + h_ / 2), 30 * k, fill=(255, 253, 246), outline=(120, 170, 220), width=max(3, int(8 * k)))
        c.alpha_composite(lay)
    for i, L in enumerate(letras):
        kk = k
        if tiempos is not None: kk = k * popscale(T, tiempos[i], .3)
        x = cx + (i - (n - 1) / 2) * sz * 1.15 * k; y = cy + (8 if i % 2 else -8) * k
        put_tile(c, L, x, y, sz * .95, PAPEL_COL[i % 6], ROTS[i % 6], kk)

def lagrimas_en(c, ojos, s, T):
    d = ImageDraw.Draw(c)
    for k, (ex, ey) in enumerate(ojos):
        for j in range(3):
            ph = ((T * 1.2) + j / 3 + k * .21) % 1
            x = ex + 4 * math.sin(ph * 6); y = ey + ph * 200 * s; r = (11 + 4 * (1 - ph)) * s
            d.ellipse((x - r * .75, y - r, x + r * .75, y + r), fill=(143, 208, 255), outline=(58, 127, 191), width=3)

def papa(c, cx, cy, s, T, alpha=1.0):
    put(c, "papa_silueta", cx, cy + 3 * math.sin(T * 1.3), s, alpha=alpha)

def bebe_cara(c, cx, cy, r, abre, T):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    piel, som = (246, 200, 172), (228, 172, 146)
    d.ellipse((cx - r * 1.25, cy - r * 1.2, cx + r * 1.25, cy + r * 1.35), fill=(250, 230, 160))          # gorrito / manta
    d.ellipse((cx - r - 8, cy - r * .95 + 8, cx + r + 8, cy + r * 1.05 + 8), fill=som)
    d.ellipse((cx - r, cy - r * .95, cx + r, cy + r * 1.05), fill=piel)
    d.pieslice((cx - r * 1.05, cy - r * 1.15, cx + r * 1.05, cy + r * .2), 180, 360, fill=(250, 230, 160))
    for ex in (-1, 1):
        d.ellipse((cx + ex * r * .62 - r * .2, cy + r * .4 - r * .12, cx + ex * r * .62 + r * .2, cy + r * .4 + r * .12), fill=(255, 170, 170))
        x, y = cx + ex * r * .36, cy + r * .08
        if abre < .2:
            d.arc((x - r * .16, y - r * .1, x + r * .16, y + r * .12), 10, 170, fill=OL, width=max(4, int(r * .045)))
        else:
            hh = r * .16 * abre
            d.ellipse((x - r * .14, y - hh, x + r * .14, y + hh), fill=(40, 34, 50))
            d.ellipse((x - r * .02, y - hh * .7, x + r * .07, y - hh * .7 + r * .09), fill=WHITE)
    d.arc((cx - r * .14, cy + r * .45, cx + r * .14, cy + r * .62), 20, 160, fill=(200, 110, 110), width=max(4, int(r * .04)))
    d.ellipse((cx - r * .07, cy + r * .2, cx + r * .07, cy + r * .32), fill=som)
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.2)))


# ================================================================ PARTE 6
def tile_txt(L, sz, col, rot=0):
    key = ("T", L, int(sz), col, round(rot, 1))
    if key in _TILE: return _TILE[key]
    m = int(sz * .35); im = Image.new("RGBA", (int(sz) + 2 * m, int(sz * 1.2) + 2 * m), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w_, h_ = sz, sz * 1.2; x0, y0 = m, m
    poly = [(x0 + 4, y0 + 10), (x0 + w_, y0), (x0 + w_ - 6, y0 + h_), (x0, y0 + h_ - 6)]
    d.polygon(poly, fill=(60, 40, 30, 70)); sh = im.filter(ImageFilter.GaussianBlur(6))
    im = Image.new("RGBA", im.size, (0, 0, 0, 0)); im.alpha_composite(sh, (6, 10)); d = ImageDraw.Draw(im)
    d.polygon(poly, fill=col)
    d.text((x0 + w_ / 2, y0 + h_ / 2 + sz * .04), L, font=font(F_BAL, int(sz * .78)), fill=NAVY, anchor="mm")
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    _TILE[key] = im
    return im

def fila(c, palabra, cx, cy, sz, T=0, tiempos=None, cols=None, rots=None):
    n = len(palabra)
    for i, L in enumerate(palabra):
        k = popscale(T, tiempos[i], .3) if tiempos else 1
        if k <= .02: continue
        col = (cols or PAPEL_COL)[i % 6]; rot = (rots or ROTS)[i % 6]
        im = tile_txt(L, sz * k, col, rot) if L not in LET_FN else tile(L, sz * k, col, rot)
        x = cx + (i - (n - 1) / 2) * sz * 1.15; y = cy + (6 if i % 2 else -6)
        c.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))

def hoja_papa(c, cx, cy, s, T=0, oculto=True, t_rev=None):
    """hoja con PAPÁ grande arriba y, abajo, la palabra escondida"""
    papel(c, cx, cy, 760 * s, 560 * s, -2)
    d = ImageDraw.Draw(c)
    d.text((cx, cy - 110 * s), "PAPÁ", font=font(F_BAL, int(190 * s)), fill=(70, 140, 200), anchor="mm")
    if oculto:
        x0, y0 = cx - 250 * s, cy + 40 * s
        d.polygon([(x0, y0), (x0 + 500 * s, y0 - 8 * s), (x0 + 505 * s, y0 + 150 * s), (x0 + 6 * s, y0 + 158 * s)], fill=(255, 226, 90))
        d.text((cx, y0 + 76 * s), "? ? ?", font=font(F_BAL, int(96 * s)), fill=NAVY, anchor="mm")
    else:
        fila(c, "OLIVER", cx, cy + 60 * s, 62 * s, T, [t_rev[0] + i * .07 for i in range(6)] if t_rev else None)
        fila(c, "RAMÓN", cx, cy + 190 * s, 62 * s, T, [t_rev[1] + i * .07 for i in range(5)] if t_rev else None,
             cols=[(255, 200, 120), (180, 220, 255), (255, 170, 190), (190, 235, 170), (230, 200, 255)], rots=[5, -6, 8, -4, 6])

def trazos_P(x, y, w, h):
    stem = [(x, y + h * t / 10) for t in range(11)]
    bump = [(x, y)] + [(x + w * .55 * math.sin(a * PI_ / 12) + w * 0 , y + h * .27 - h * .27 * math.cos(a * PI_ / 12)) for a in range(13)]
    bump = [(x + (px - x) * 1.6, py) for px, py in bump]
    return stem, bump

def parcial(pts, u):
    if u <= 0: return []
    n = max(2, int(len(pts) * min(1, u) + .999)); return pts[:n]

def tijeras(c, cx, cy, s, ang):
    lay = Image.new("RGBA", (int(500 * s), int(500 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); m = 250 * s
    bw = 26 * s
    for sg in (-1, 1):
        a = math.radians(90 + sg * ang)
        tx, ty = m + 200 * s * math.cos(a), m - 200 * s * math.sin(a)
        d.polygon([(m - bw * sg, m - bw * .3), (tx, ty), (m + bw * sg, m + bw * .3)], fill=(200, 210, 225), outline=OL)
        hx, hy = m - 110 * s * math.cos(a), m + 110 * s * math.sin(a)
        d.ellipse((hx - 52 * s, hy - 40 * s, hx + 52 * s, hy + 40 * s), outline=(230, 80, 90), width=int(22 * s))
    d.ellipse((m - 12 * s, m - 12 * s, m + 12 * s, m + 12 * s), fill=OL)
    c.alpha_composite(lay, (int(cx - m), int(cy - m)))

def cuaderno(c, cx, cy, s, abierto=0.0, T=0, nombre_borroso=True):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    w_, h_ = 440 * s, 580 * s
    d.rounded_rectangle((cx - w_ / 2 + 18, cy - h_ / 2 + 24, cx + w_ / 2 + 18, cy + h_ / 2 + 24), 24 * s, fill=(30, 20, 10, 110))
    lay = lay.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(lay)
    if abierto < .5:
        d.rounded_rectangle((cx - w_ / 2, cy - h_ / 2, cx + w_ / 2, cy + h_ / 2), 24 * s, fill=(122, 74, 44), outline=(70, 40, 22), width=int(8 * s))
        d.rectangle((cx - w_ / 2 + 26 * s, cy - h_ / 2, cx - w_ / 2 + 52 * s, cy + h_ / 2), fill=(96, 56, 32))
        d.rectangle((cx + w_ / 2 - 70 * s, cy - 30 * s, cx + w_ / 2 + 14 * s, cy + 30 * s), fill=(80, 46, 26))
        d.ellipse((cx + w_ / 2 - 20 * s, cy - 16 * s, cx + w_ / 2 + 12 * s, cy + 16 * s), fill=GOLD)
        d.rounded_rectangle((cx - 140 * s, cy - 180 * s, cx + 140 * s, cy - 90 * s), 12 * s, fill=(236, 220, 186), outline=(150, 110, 70), width=int(4 * s))
        d.text((cx, cy - 135 * s), "R.", font=font(F_BAL, int(60 * s)), fill=(90, 60, 40), anchor="mm")
    else:
        W2 = w_ * 1.9
        d.rounded_rectangle((cx - W2 / 2 - 14, cy - h_ / 2 - 14, cx + W2 / 2 + 14, cy + h_ / 2 + 14), 24 * s, fill=(122, 74, 44))
        d.rectangle((cx - W2 / 2, cy - h_ / 2, cx + W2 / 2, cy + h_ / 2), fill=(246, 236, 212))
        d.line((cx, cy - h_ / 2, cx, cy + h_ / 2), fill=(200, 180, 150), width=6)
        for i in range(11):
            y = cy - h_ / 2 + 70 * s + i * 46 * s
            d.line((cx - W2 / 2 + 30, y, cx - 20, y), fill=(190, 205, 230), width=2)
            d.line((cx + 20, y, cx + W2 / 2 - 30, y), fill=(190, 205, 230), width=2)
        txt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dt = ImageDraw.Draw(txt)
        dt.text((cx - W2 / 4, cy - h_ / 2 + 140 * s), "Mariana", font=font(F_BAL, int(84 * s)), fill=(60, 50, 90), anchor="mm")
        for i in range(5):
            y = cy - h_ / 2 + 250 * s + i * 46 * s
            dt.line((cx - W2 / 2 + 50, y - 10, cx - 60 - (i * 37) % 90, y - 10), fill=(90, 80, 120), width=6)
            dt.line((cx + 50, y - 10, cx + W2 / 2 - 60 - (i * 53) % 120, y - 10), fill=(90, 80, 120), width=6)
        if nombre_borroso: txt = txt.filter(ImageFilter.GaussianBlur(16))
        lay.alpha_composite(txt)
    c.alpha_composite(lay)

def candado(d, cx, cy, s):
    d.arc((cx - 60 * s, cy - 130 * s, cx + 60 * s, cy - 10 * s), 180, 360, fill=(190, 195, 205), width=int(22 * s))
    d.line((cx - 60 * s, cy - 70 * s, cx - 60 * s, cy - 10 * s), fill=(190, 195, 205), width=int(22 * s))
    d.line((cx + 60 * s, cy - 70 * s, cx + 60 * s, cy - 10 * s), fill=(190, 195, 205), width=int(22 * s))
    d.rounded_rectangle((cx - 95 * s, cy - 20 * s, cx + 95 * s, cy + 120 * s), 20 * s, fill=GOLD, outline=OL, width=6)
    d.ellipse((cx - 16 * s, cy + 25 * s, cx + 16 * s, cy + 57 * s), fill=OL); d.rectangle((cx - 7 * s, cy + 50 * s, cx + 7 * s, cy + 90 * s), fill=OL)

def espalda_papa(c, cx, cy, s, T, llora=0.0):
    """papá de espaldas (asiento delantero): cabeza + hombros oscuros que tiemblan"""
    sh = 6 * llora * math.sin(T * 26)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - 330 * s, cy + 140 * s + sh, cx + 330 * s, cy + 700 * s), 200 * s, fill=(26, 24, 44))
    d.ellipse((cx - 150 * s + sh, cy - 160 * s + sh, cx + 150 * s + sh, cy + 190 * s + sh), fill=(34, 30, 52))
    d.ellipse((cx - 150 * s + sh, cy - 180 * s + sh, cx + 150 * s + sh, cy + 40 * s + sh), fill=(22, 18, 30))
    c.alpha_composite(lay)

def estrella_cielo(d, x, y, r, a=255):
    d.polygon([(x, y - r), (x + r * .28, y - r * .28), (x + r, y), (x + r * .28, y + r * .28), (x, y + r), (x - r * .28, y + r * .28), (x - r, y), (x - r * .28, y - r * .28)], fill=(255, 236, 150, a))


# ================================================================ PARTE 7 (fórmula P5)
F_CAV = os.path.join(HERE, "fonts", "Caveat.ttf")

def pizarra(c, cx, cy, palabra, sz, T=0, tiempos=None, k=1.0):
    """cartulina blanca con letras de papel (sirve para letras sin trazo, p. ej. M y N)"""
    n = len(palabra); w_ = (n * sz * 1.15 + sz * .8) * k; h_ = sz * 2.0 * k
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - w_ / 2 + 10, cy - h_ / 2 + 16, cx + w_ / 2 + 10, cy + h_ / 2 + 16), 30 * k, fill=(40, 30, 20, 80))
    lay = lay.filter(ImageFilter.GaussianBlur(12)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - w_ / 2, cy - h_ / 2, cx + w_ / 2, cy + h_ / 2), 30 * k, fill=(255, 253, 246), outline=(230, 150, 170), width=max(3, int(8 * k)))
    c.alpha_composite(lay)
    fila(c, palabra, cx, cy, sz * k, T, tiempos)

def hoja_manuscrita(c, cx, cy, s, texto, rot=0, col=(60, 50, 90), size=90):
    lay = Image.new("RGBA", (int(620 * s), int(300 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((0, 0, lay.width - 1, lay.height - 1), fill=(246, 236, 212), outline=(200, 180, 150), width=3)
    for i in range(1, 5): d.line((20, i * lay.height / 5, lay.width - 20, i * lay.height / 5), fill=(190, 205, 230), width=2)
    d.text((lay.width / 2, lay.height / 2), texto, font=font(F_CAV, int(size * s)), fill=col, anchor="mm")
    lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    c.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))

def montanas(d, cx, cy, s, u=1.0, col=(90, 170, 110)):
    pts = [(cx - 150 * s, cy + 120 * s), (cx - 75 * s, cy - 120 * s), (cx, cy + 40 * s), (cx + 75 * s, cy - 120 * s), (cx + 150 * s, cy + 120 * s)]
    n = max(2, int(len(pts) * clamp(u) + .999))
    d.line(pts[:n], fill=col, width=int(30 * s), joint="curve")

def sobre(d, cx, cy, s, rot_dummy=0):
    d.rectangle((cx - 90 * s, cy - 60 * s, cx + 90 * s, cy + 60 * s), fill=(250, 244, 230), outline=(180, 150, 110), width=4)
    d.line([(cx - 90 * s, cy - 60 * s), (cx, cy + 10 * s), (cx + 90 * s, cy - 60 * s)], fill=(180, 150, 110), width=4)
    corazon(d, cx, cy + 25 * s, 14 * s, (230, 80, 110))

# ================================================================ PARTE 8 (fórmula P5, núcleo bebé + hermano)
PIEL, PIEL_S = (243, 194, 160), (224, 166, 134)

def bebe_brazos(c, cx, cy, s, T, abre=0.0):
    """bebé envuelto en su manta, en brazos"""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    br = 1 + .025 * math.sin(T * 2.4)
    d.ellipse((cx - 250 * s, cy - 90 * s * br, cx + 190 * s, cy + 120 * s * br), fill=(236, 214, 160))
    d.ellipse((cx - 236 * s, cy - 76 * s * br, cx + 176 * s, cy + 106 * s * br), fill=(255, 240, 196))
    for k in range(4): d.arc((cx - 200 * s + k * 70 * s, cy - 40 * s, cx - 120 * s + k * 70 * s, cy + 60 * s), 200, 330, fill=(236, 210, 150), width=max(2, int(6 * s)))
    c.alpha_composite(lay)
    bebe_cara(c, int(cx + 150 * s), int(cy - 30 * s), int(95 * s), abre, T)

def brazos_nino(c, cx, cy, s, bx, by):
    """brazos del niño rodeando al bebé (sin contorno negro)"""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k in (-1, 1):
        sx, sy = cx + k * 175 * s, cy + 300 * s
        mx, my = cx + k * 240 * s, by + 60 * s
        ex, ey = bx + k * 40 * s - 60 * s, by + 120 * s
        for col, wd in ((PIEL_S, 74), (PIEL, 64)):
            d.line([(sx, sy), (mx, my), (ex, ey)], fill=col, width=int(wd * s), joint="curve")
        d.ellipse((ex - 40 * s, ey - 34 * s, ex + 40 * s, ey + 34 * s), fill=PIEL)
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1)))

def nino_carga(c, kind, cx, cy, s, T, lid=None, abre=0.0, bata_=True):
    nino(c, kind, cx, cy, s, T, lid)
    if bata_: bata(c, cx, cy, s, T)
    bx, by = cx - 20 * s, cy + 420 * s
    bebe_brazos(c, bx, by, s, T, abre)
    brazos_nino(c, cx, cy, s, bx, by)

def puno_bebe(c, px, py, cierre):
    """manita de bebé que rodea el dedo (sin contorno negro)"""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    dx, dy = -.877, .48; nx, ny = .48, .877
    d.line((px + nx * 120, py + ny * 120, px + nx * 520, py + ny * 620), fill=(255, 240, 196), width=190)
    piel, som = (246, 196, 168), (226, 168, 140)
    cxp, cyp = px + nx * 110, py + ny * 110
    d.ellipse((cxp - 100, cyp - 82, cxp + 100, cyp + 92), fill=som); d.ellipse((cxp - 94, cyp - 88, cxp + 94, cyp + 84), fill=piel)
    for i in range(4):
        o = (i - 1.5) * 44
        x0, y0 = px + dx * o + nx * 70, py + dy * o + ny * 70
        L = 70 + 90 * cierre
        x1, y1 = x0 - nx * L, y0 - ny * L
        d.line((x0, y0, x1, y1), fill=som, width=42); d.line((x0, y0, x1, y1), fill=piel, width=36)
        d.ellipse((x1 - 19, y1 - 19, x1 + 19, y1 + 19), fill=piel)
        d.ellipse((x1 - 9, y1 - 12, x1 + 7, y1 + 2), fill=(252, 222, 206))
    tx, ty = cxp - dx * 100, cyp - dy * 100
    d.line((cxp - dx * 40, cyp - dy * 40, tx - nx * 40 * cierre, ty - ny * 40 * cierre), fill=piel, width=40)
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1)))

def caja(c, cx, cy, s, tapa=0.0):
    d = ImageDraw.Draw(c)
    d.polygon([(cx - 300 * s, cy - 120 * s), (cx + 300 * s, cy - 120 * s), (cx + 270 * s, cy + 260 * s), (cx - 270 * s, cy + 260 * s)], fill=(196, 150, 98))
    d.polygon([(cx - 300 * s, cy - 120 * s), (cx + 300 * s, cy - 120 * s), (cx + 300 * s, cy - 60 * s), (cx - 300 * s, cy - 60 * s)], fill=(170, 124, 78))
    d.line((cx - 240 * s, cy + 60 * s, cx + 240 * s, cy + 60 * s), fill=(160, 118, 72), width=int(8 * s))
    if tapa > 0:
        a = clamp(tapa); y = cy - 120 * s - 260 * s * (1 - a)
        d.polygon([(cx - 330 * s, y - 40 * s), (cx + 330 * s, y - 40 * s), (cx + 330 * s, y + 30 * s), (cx - 330 * s, y + 30 * s)], fill=(212, 166, 112), outline=(150, 108, 64))

def cuaderno_nuevo(c, cx, cy, s, abierto=0.0, u=1.0, borroso=True, rot=0):
    """cuaderno azul del niño; abierto: TE AMO en crayola con letras chuecas"""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    w_, h_ = 420 * s, 540 * s
    if abierto < .5:
        d.rounded_rectangle((cx - w_ / 2 + 14, cy - h_ / 2 + 20, cx + w_ / 2 + 14, cy + h_ / 2 + 20), 30 * s, fill=(20, 30, 60, 90))
        lay = lay.filter(ImageFilter.GaussianBlur(12)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((cx - w_ / 2, cy - h_ / 2, cx + w_ / 2, cy + h_ / 2), 30 * s, fill=(80, 150, 230), outline=(40, 90, 170), width=int(8 * s))
        for i in range(6): d.ellipse((cx - w_ / 2 - 14 * s, cy - h_ / 2 + 60 * s + i * 80 * s, cx - w_ / 2 + 14 * s, cy - h_ / 2 + 88 * s + i * 80 * s), outline=(220, 225, 235), width=int(6 * s))
        for (x, y, r) in ((-110, -170, 30), (120, -200, 22), (130, 170, 28), (-120, 190, 20)): estrella_cielo(d, cx + x * s, cy + y * s, r * s)
        d.rounded_rectangle((cx - 150 * s, cy - 60 * s, cx + 150 * s, cy + 40 * s), 16 * s, fill=(255, 253, 246))
        d.text((cx, cy - 10 * s), "OLIVER", font=font(F_CAV, int(70 * s)), fill=(200, 60, 80), anchor="mm")
    else:
        W2 = w_ * 1.9
        d.rounded_rectangle((cx - W2 / 2 - 14, cy - h_ / 2 - 14, cx + W2 / 2 + 14, cy + h_ / 2 + 14), 24 * s, fill=(80, 150, 230))
        d.rectangle((cx - W2 / 2, cy - h_ / 2, cx + W2 / 2, cy + h_ / 2), fill=(255, 253, 246))
        d.line((cx, cy - h_ / 2, cx, cy + h_ / 2), fill=(210, 210, 225), width=6)
        for i in range(10):
            y = cy - h_ / 2 + 60 * s + i * 48 * s
            d.line((cx - W2 / 2 + 24, y, cx - 18, y), fill=(200, 214, 236), width=2); d.line((cx + 18, y, cx + W2 / 2 - 24, y), fill=(200, 214, 236), width=2)
        txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pos = [(0, -1, 0), (1, -1, 0), (0, 1, 1), (1, 1, 1), (2, 1, 1)]
        n = int(5 * clamp(u) + .999)
        for i, L in enumerate("TEAMO"[:n]):
            col_, fila_, _ = pos[i]; nfila = 2 if fila_ < 0 else 3
            im = Image.new("RGBA", (int(170 * s), int(190 * s)), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((im.width / 2, im.height / 2), L, font=font(F_ESC, int(140 * s)), fill=(220, 60, 70), anchor="mm")
            im = im.rotate((-12, 9, -8, 13, -6)[i], expand=True, resample=Image.BICUBIC)
            x = cx - W2 / 4 + (col_ - (nfila - 1) / 2) * 110 * s; y = cy + fila_ * 100 * s + (-10, 12, 8, -10, 14)[i] * s
            txt.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
        dt = ImageDraw.Draw(txt)
        corazon(dt, cx + W2 / 4, cy - 20 * s, 90 * s, (240, 90, 110))
        if borroso: txt = txt.filter(ImageFilter.GaussianBlur(18))
        lay.alpha_composite(txt)
    if rot: lay = lay.rotate(rot, center=(cx, cy), resample=Image.BICUBIC)
    c.alpha_composite(lay)

def cuna(c, cx, cy, s, bebe=True, T=0):
    d = ImageDraw.Draw(c)
    if bebe:
        d.ellipse((cx - 170 * s, cy - 40 * s, cx + 130 * s, cy + 60 * s), fill=(206, 232, 252))
        bebe_cara(c, int(cx + 110 * s), int(cy - 10 * s), int(60 * s), 0, T); d = ImageDraw.Draw(c)
    d.rounded_rectangle((cx - 280 * s, cy + 40 * s, cx + 280 * s, cy + 110 * s), 20 * s, fill=(236, 214, 180))
    d.rectangle((cx - 280 * s, cy - 150 * s, cx + 280 * s, cy - 120 * s), fill=(236, 214, 180))
    for i in range(10):
        x = cx - 260 * s + i * 58 * s; d.rectangle((x - 7 * s, cy - 130 * s, x + 7 * s, cy + 50 * s), fill=(226, 200, 164))
    for x in (cx - 280 * s, cx + 280 * s): d.rectangle((x - 18 * s, cy - 200 * s, x + 18 * s, cy + 230 * s), fill=(214, 186, 148))

def globos(c, T, n=5, y0=520):
    d = ImageDraw.Draw(c)
    for i in range(n):
        x = 140 + i * 200 + 20 * math.sin(T * 1.3 + i); y = y0 + 30 * math.sin(T * 1.7 + i * 2)
        col = (ROJO, AZ, YEL, ROSA, VERDE)[i % 5]
        d.line([(x, y + 90), (x + 10 * math.sin(T + i), y + 300)], fill=(240, 240, 240), width=3)
        d.ellipse((x - 70, y - 90, x + 70, y + 90), fill=col); d.ellipse((x - 40, y - 60, x - 14, y - 20), fill=(255, 255, 255, 160))

def corazones(c, T, t0, n=12, y_base=1300):
    d = ImageDraw.Draw(c); rnd = random.Random(8)
    for i in range(n):
        ph = ((T - t0) * .4 + rnd.random()) % 1
        x = rnd.uniform(120, 960) + 30 * math.sin(T * 2 + i); y = y_base - ph * 900
        corazon(d, x, y, (24 + 16 * rnd.random()) * (1 - .4 * ph), (255, 100 + int(60 * rnd.random()), 130))

# ================================================================ PARTE 9 (gancho autónomo, videollamada)
def telefono(c, cx, cy, s, pantalla, rot=0, glow=0.0):
    """teléfono con una imagen (W×H) dentro de la pantalla"""
    w_, h_ = int(430 * s), int(860 * s)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if glow > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle((cx - w_ / 2 - 60, cy - h_ / 2 - 60, cx + w_ / 2 + 60, cy + h_ / 2 + 60), 90, fill=(170, 210, 255, int(150 * glow)))
        lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(40))); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - w_ / 2 + 12, cy - h_ / 2 + 18, cx + w_ / 2 + 12, cy + h_ / 2 + 18), int(64 * s), fill=(0, 0, 0, 80))
    d.rounded_rectangle((cx - w_ / 2, cy - h_ / 2, cx + w_ / 2, cy + h_ / 2), int(64 * s), fill=(30, 32, 40))
    sw, sh = w_ - int(36 * s), h_ - int(40 * s)
    scr = pantalla.convert("RGBA").resize((sw, int(sw * H / W)), Image.BILINEAR)
    oy = max(0, (scr.height - sh) // 2); scr = scr.crop((0, oy, sw, oy + sh))
    m = Image.new("L", (sw, sh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sw, sh), int(46 * s), fill=255)
    lay.paste(scr, (int(cx - sw / 2), int(cy - sh / 2)), m)
    d.rounded_rectangle((cx - 60 * s, cy - h_ / 2 + 26 * s, cx + 60 * s, cy - h_ / 2 + 50 * s), int(12 * s), fill=(30, 32, 40))
    if rot: lay = lay.rotate(rot, center=(cx, cy), resample=Image.BICUBIC)
    c.alpha_composite(lay)

def pantalla_nicu(T, bebe_abre=0.0):
    return sala_nicu(T, 1.9, (600, 1000))

def pantalla_nino(T, kind="feliz", lid=None, hoja=None):
    p = bg("bg_cuarto", T, 0, 1.3, 1.3, 1, .5, .6); p.alpha_composite(Image.new("RGBA", (W, H), (20, 26, 70, 90)))
    nino(p, kind, 540, 1150, 1.0, T, lid)
    if hoja: pizarra(p, 540, 1380, hoja, 120, T, None, 1.0)
    return p

def letra_B(d, cx, cy, s, u_palo, u1, u2, b1=1.0, b2=1.0, col=(220, 70, 90)):
    wd = int(30 * s); top, bot = cy - 220 * s, cy + 220 * s
    if u_palo > 0: d.line((cx - 110 * s, top, cx - 110 * s, top + (bot - top) * clamp(u_palo)), fill=col, width=wd)
    mid = top + (bot - top) * (b1 / (b1 + b2))
    for u, y0, y1, bb in ((u1, top, mid, b1), (u2, mid, bot, b2)):
        if u <= 0: continue
        r = (y1 - y0) / 2; rx = r * 1.25
        d.arc((cx - 110 * s - rx, y0, cx - 110 * s + rx, y1), 270, 270 + 180 * clamp(u), fill=col, width=wd)

def cartel_puerta(c, cx, cy, s, txt):
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((cx - 260 * s, cy - 80 * s, cx + 260 * s, cy + 80 * s), int(20 * s), fill=(250, 250, 252), outline=ROJO, width=int(10 * s))
    d.text((cx, cy), txt, font=font(F_BAL, int(62 * s)), fill=ROJO, anchor="mm")

def cama(c, cx, cy, s):
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((cx - 420 * s, cy - 60 * s, cx + 420 * s, cy + 160 * s), int(30 * s), fill=(120, 150, 210))
    d.rounded_rectangle((cx - 400 * s, cy - 40 * s, cx + 400 * s, cy + 40 * s), int(30 * s), fill=(150, 180, 235))
    d.rounded_rectangle((cx - 380 * s, cy - 140 * s, cx - 120 * s, cy - 20 * s), int(40 * s), fill=(250, 250, 255))
    d.rectangle((cx - 440 * s, cy - 260 * s, cx - 400 * s, cy + 220 * s), fill=(170, 120, 80))

# ---------------------------------------------------------------- barra superior (PARTE 9)
RECAP_FIN = 0.0
def draw_hud(c, T):
    if T >= tFin - .3 or T < S("F01") - .15: return
    T0 = T - S("F01") + .15
    k = ease(T0 / .3) if T0 < .3 else 1
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    y0 = 150 - 300 * (1 - k)
    d.rounded_rectangle((36, y0, 1044, y0 + 190), 36, fill=(255, 255, 255, 242), outline=(70, 140, 200), width=6)
    d.rounded_rectangle((60, y0 + 20, 220, y0 + 72), 26, fill=(70, 140, 200))
    d.text((140, y0 + 46), "PARTE 9", font=font(F_BAL, 34), fill=WHITE, anchor="mm")
    d.text((240, y0 + 48), "LA LISTA DEL HOSPITAL", font=font(F_BAL, 46), fill=NAVY, anchor="lm")
    d.text((64, y0 + 138), "PALABRAS:", font=font(F_BAL, 30), fill=(130, 120, 150), anchor="lm")
    nuevo = T >= tBeso6
    for i, w_ in enumerate(("HOLA", "VIVE", "OLIVER", "TE AMO", "BESO" if nuevo else "?")):
        x = 292 + i * 124; on = i < 4 or nuevo
        glow = i == 4 and tBeso6 <= T < tBeso6 + .5
        ww = 58 * (1.2 if glow else 1)
        fill = (120, 230, 150) if i == 2 else ((255, 150, 170) if i == 3 else ((150, 200, 255) if (i == 4 and nuevo) else ((255, 220, 110) if on else (238, 240, 246))))
        d.rounded_rectangle((x - ww, y0 + 110, x + ww, y0 + 166), 16, fill=fill, outline=(200, 186, 205), width=3)
        d.text((x, y0 + 139), w_, font=font(F_BAL, 22 if len(w_) > 5 else (24 if len(w_) > 4 else 30)), fill=NAVY if on else (190, 186, 200), anchor="mm")
    pts = []
    for i in range(30):
        u = i / 29; ph = (u * 2 + T * 1.2) % 1
        v = -22 if .48 < ph < .5 else (16 if .5 <= ph < .52 else 0)
        pts.append((950 + u * 74, y0 + 138 + v))
    d.line(pts, fill=(236, 80, 110), width=5)
    c.alpha_composite(lay)

# ---------------------------------------------------------------- palabras clave
tEntrar0 = t_("F00", "entrar"); tAsi0 = t_("F00", "así"); tVideo0 = t_("F00", "videollamada.")
tPapas1 = t_("F01", "papás"); tCasa1 = t_("F01", "casa,"); tAlmo1 = t_("F01", "almohada.")
tOlvidar2 = t_("F02", "olvidar")
tNueva3 = t_("F03", "nueva")
tB4 = t_("F04", "B."); tPalito4 = t_("F04", "palito…"); tPancitas4 = t_("F04", "pancitas.")
tEnorme5 = t_("F05", "enorme."); tChiq5 = t_("F05", "chiquitita.")
LET6 = [t_("F06", w) for w in ("B,", "E,", "S,", "O…")]; tBeso6 = t_("F06", "¡Beso!")
tSabado7 = t_("F07", "sábado"); tIncub7 = t_("F07", "incubadora.")
tEscucha8 = t_("F08", "escuchando.")
tPalabra9 = t_("F09", "palabra.")
tCamara10 = t_("F10", "cámara,")
SIL11 = [t_("F11", "Be…"), t_("F11", "so.")]; tBeso11 = t_("F11", "Beso.")
tBeso12 = t_("F12", "beso"); tPant12 = t_("F12", "pantalla.")
tMonitor13 = t_("F13", "monitor,"); tDespacio13 = t_("F13", "despacio."); tTranq13 = t_("F13", "tranquilo.")
tCalmo14 = t_("F14", "calmó…"); tVoz14 = t_("F14", "voz.")
tLunes15 = t_("F15", "lunes"); tEscuela15 = t_("F15", "escuela.")
tMas16 = t_("F16", "más."); tNecesita16 = t_("F16", "necesita")
tPorfa17 = t_("F17", "porfa…")
tCom18 = t_("F18", "comentarios")
tFin = S("F19") - .1
tOpA = t_("F19", "faltar") - .1; tOpB = t_("F19", "mandas") - .1

# ---------------------------------------------------------------- escenas
T_MANO = tEntrar0 + .25
def rotulo_pregunta(c, T):
    k = popscale(T, 0, .3)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((70, 330, 1010, 600), 40, fill=(255, 255, 255, 235), outline=ROJO, width=8)
    text(d, (540, 415), "¿POR QUÉ LE ESCRIBE A", int(66 * max(k, .05)), NAVY, stroke=0)
    text(d, (540, 515), "UN BEBÉ QUE NO SABE LEER?", int(66 * max(k, .05)), ROJO, stroke=0)
    c.alpha_composite(lay)

def sc_gancho(T):
    if T < T_MANO:
        c = bg("bg_mesa", T, 0, 1.35, 1.42, 3, .5, .6)
        papel(c, 540, 1110, 760, 760, -3); d = ImageDraw.Draw(c)
        px, s_ = 580 - 110 * 1.15, 1.15; top, bot = 1110 - 220 * s_, 1110 + 220 * s_
        u_palo = clamp(T / .7); u1 = clamp((T - .75) / (T_MANO - .9))
        letra_B(d, 580, 1110, s_, u_palo, u1, 0, 2.6, .4, (60, 165, 90))
        if u_palo < 1: tip = (px, top + (bot - top) * u_palo)
        else:
            mid = top + (bot - top) * (2.6 / 3.0); r = (mid - top) / 2; rx = r * 1.25; cy_ = (top + mid) / 2
            ang = math.radians(270 + 180 * u1); tip = (px + rx * math.cos(ang), cy_ + r * math.sin(ang))
        mano_crayola(c, (int(tip[0] - 293), int(tip[1] - 12)), T, .36)
        rotulo_pregunta(c, T)
        return c
    if T < tAsi0 - .2:
        c = bg("bg_cuarto", T, 0, 1.15 + .03 * T, 1.25, 6, .5, .6); c.alpha_composite(Image.new("RGBA", (W, H), (20, 26, 70, 110)))
        nino(c, "triste", 360, 1150, .9, T)
        telefono(c, 790, 1000, .62, pantalla_nicu(T), rot=-6, glow=.6)
        rotulo_pregunta(c, T)
        return c
    c = Image.new("RGBA", (W, H), (24, 28, 52, 255))
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((60, 300, 1020, 1500), fill=(120, 170, 255, 120))
    c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(80)))
    z = 1.0 + .04 * (T - tAsi0)
    telefono(c, 540, 920, 1.12 * z, pantalla_nicu(T), glow=1)
    p = pantalla_nino(T, "feliz")
    telefono(c, 760, 1180, .32, p, rot=6)
    if T >= tVideo0 - .3: etiqueta(c, T, tVideo0 - .3, "POR VIDEOLLAMADA", 540, 420, AZ, WHITE, 58)
    return c

def sc_f01(T):
    s0 = S("F01") - .15
    if T < tCasa1 - .3:
        c = pasillo(T, 1.2 + .04 * (T - s0), .5)
        k = popscale(T, tPapas1 - .3, .35)
        if k > .02: cartel_puerta(c, 540, 720, 1.0 * k, "SOLO PAPÁS")
        return c
    c = bg("bg_cuarto", T, s0, 1.3, 1.36, 5, .4, .7); c.alpha_composite(Image.new("RGBA", (W, H), (16, 20, 60, 140)))
    cama(c, 560, 1280, 1.0)
    nino(c, "triste", 420, 1180, .72, T)
    cuaderno_nuevo(c, 800, 1150, .34, 0, rot=-12)
    if T >= tAlmo1 - .3: etiqueta(c, T, tAlmo1 - .3, "JUNTO A SU ALMOHADA", 540, 420, YEL, OL, 54)
    return c

def sc_f02(T):
    s0 = S("F02") - .15
    c = bg("bg_cuarto", T, s0, 1.4 + .05 * (T - s0), 1.5, 6, .5, .5); c.alpha_composite(Image.new("RGBA", (W, H), (16, 20, 60, 120)))
    nino(c, "triste", 540, 1080, 1.15, T, "F02")
    if T >= tOlvidar2 - .3: etiqueta(c, T, tOlvidar2 - .3, "¿Y SI OLVIDA MI VOZ?", 540, 420, ROSA, WHITE, 56)
    return c

def sc_f03(T):
    s0 = S("F03") - .15
    c = bg("bg_mesa", T, s0, 1.15, 1.22, 5)
    cuaderno_nuevo(c, 540, 930, 1.0, 1, 0, False, rot=2)
    put(c, "lapiz", 860, 1260, .6, rot=-35)
    if T >= tNueva3 - .3: etiqueta(c, T, tNueva3 - .3, "UNA PALABRA NUEVA", 540, 420, AZ, WHITE, 56)
    return c

def sc_f04(T):
    s0 = S("F04") - .15
    c = bg("bg_mesa", T, s0, 1.1, 1.16, 6)
    papel(c, 540, 960, 640, 700, -2); d = ImageDraw.Draw(c)
    letra_B(d, 600, 960, 1.2, (T - tPalito4 + .3) / .5, (T - tPancitas4 + .2) / .4, (T - tPancitas4 - .15) / .4, col=(70, 110, 210))
    k = popscale(T, tB4 - .2, .3)
    if k > .02: fila(c, "B", 860, 560, 140 * k, cols=[PAPEL_COL[3]], rots=[8])
    if T >= tPancitas4 - .3: etiqueta(c, T, tPancitas4 - .3, "UN PALITO + 2 PANCITAS", 540, 420, YEL, OL, 52)
    return c

def sc_f05(T):
    s0 = S("F05") - .15
    c = Image.new("RGBA", (W, H), (250, 238, 222, 255)); viñeta(c, 60)
    papel(c, 540, 960, 660, 720, 3); d = ImageDraw.Draw(c)
    u1 = (T - s0 - .2) / .6; u2 = (T - tChiq5 + .3) / .4
    letra_B(d, 540, 960, 1.2, 1, u1, u2, 1.7, .6, (220, 70, 90))
    if T >= tEnorme5 - .2: etiqueta(c, T, tEnorme5 - .2, "ENORME", 300, 600, ROJO, WHITE, 46)
    if T >= tChiq5 - .2: etiqueta(c, T, tChiq5 - .2, "CHIQUITITA", 780, 1320, AZ, WHITE, 46)
    return c

def sc_f06(T):
    s0 = S("F06") - .15
    c = bg("bg_cuarto", T, s0, 1.15, 1.22, 5, .5, .6)
    if T >= tBeso6 - .1:
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((20, 420, 1060, 1000), fill=(190, 220, 255, 180))
        c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(50)))
    nino(c, "feliz", 540, 1290, .8, T, "F06")
    big = 1 + .1 * popscale(T, tBeso6 - .1, .4) if T >= tBeso6 - .1 else 1
    pizarra(c, 540, 680, "BESO", 105, T, [t - .12 for t in LET6], big)
    if T >= tBeso6 - .1: brillos(c, 540, 680, 460, T, 10); corazones(c, T, tBeso6 - .1, 10)
    return c

def sc_f07(T):
    s0 = S("F07") - .15
    c = sala_nicu(T, 1.08 + .03 * (T - s0), (540, 980)); c.alpha_composite(Image.new("RGBA", (W, H), (255, 220, 170, 40)))
    enfermera(c, 250, 1060, .42, T)
    u = ease(clamp((T - tIncub7 + .9) / .7))
    telefono(c, int(860 - 140 * u), int(1300 - 160 * u), .34, pantalla_nino(T, "feliz"), rot=int(8 - 8 * u))
    reloj(c, 860, 620, 90, 10)
    if T >= tSabado7 - .3: etiqueta(c, T, tSabado7 - .3, "SÁBADO · 10:00", 540, 420, AZ, WHITE, 56)
    return c

def sc_f08(T):
    s0 = S("F08") - .15
    c = sala_nicu(T, 1.4, (420, 900)).filter(ImageFilter.GaussianBlur(5))
    enfermera(c, 380, 1040, .5, T, "F08")
    telefono(c, 820, 1080, .42, pantalla_nino(T, "timido"), rot=-4, glow=.4)
    if T >= tEscucha8 - .3: etiqueta(c, T, tEscucha8 - .3, "TE ESTÁ ESCUCHANDO", 540, 420, VERDE, WHITE, 56)
    return c

def sc_f09(T):
    s0 = S("F09") - .15
    c = Image.new("RGBA", (W, H), (16, 18, 40, 255))
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((40, 600, 1040, 1900), fill=(140, 180, 255, 150))
    c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(90)))
    nino(c, "neutral", 540, 960 - int(20 * (T - s0)), 1.2, T, "F09")
    telefono(c, 870, 1420, .4, pantalla_nicu(T), rot=8, glow=1)
    return c

def sc_f10(T):
    s0 = S("F10") - .15
    c = sala_nicu(T, 1.3, (540, 980)).filter(ImageFilter.GaussianBlur(7))
    z = 1 + .04 * (T - s0)
    telefono(c, 540, 930, 1.05 * z, pantalla_nino(T, "feliz", hoja="BESO"), glow=.5)
    if T >= tCamara10 - .3: etiqueta(c, T, tCamara10 - .3, "LETRA POR LETRA", 540, 420, AZ, WHITE, 56)
    return c

def sc_f11(T):
    s0 = S("F11") - .15
    c = Image.new("RGBA", (W, H), (60, 44, 70, 255))
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((-40, 360, 1120, 1500), fill=(200, 215, 255, 170))
    c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(70)))
    nino(c, "neutral", 540, 1180, 1.0, T, "F11")
    tiempos = [SIL11[0] - .1, SIL11[0] + .1, SIL11[1] - .1, SIL11[1] + .1]
    big = 1 + .1 * popscale(T, tBeso11 - .1, .4) if T >= tBeso11 - .1 else 1
    pizarra(c, 540, 640, "BESO", 112, T, tiempos, big)
    if T >= tBeso11 - .1: corazones(c, T, tBeso11 - .1, 10)
    return c

def sc_f12(T):
    s0 = S("F12") - .15
    c = Image.new("RGBA", (W, H), (24, 28, 52, 255))
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((60, 300, 1020, 1500), fill=(255, 170, 200, 140))
    c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(80)))
    k = ease(clamp((T - tBeso12 + .3) / .4))
    telefono(c, 540, 930, 1.05 + .12 * k, pantalla_nino(T, "feliz"), glow=.8)
    if T >= tBeso12 - .1:
        d = ImageDraw.Draw(c); kk = popscale(T, tBeso12 - .1, .35)
        corazon(d, 540, 900, 150 * kk, (255, 80, 120)); corazones(c, T, tBeso12, 10)
    if T >= tPant12 - .3: etiqueta(c, T, tPant12 - .3, "UN BESO A LA PANTALLA", 540, 420, ROSA, WHITE, 54)
    return c

def sc_f13(T):
    s0 = S("F13") - .15
    c = sala_nicu(T, 1.5, (860, 700)).filter(ImageFilter.GaussianBlur(8))
    calma = .72 + .28 * ease(clamp((T - tMonitor13) / (tTranq13 - tMonitor13 + .2)))
    monitor_lento(c, 540, 860, 1.4, T, calma)
    if T >= tTranq13 - .3: etiqueta(c, T, tTranq13 - .3, "MÁS TRANQUILO", 540, 420, VERDE, WHITE, 60)
    elif T >= tDespacio13 - .3: etiqueta(c, T, tDespacio13 - .3, "MÁS DESPACIO", 540, 420, AZ, WHITE, 60)
    return c

def sc_f14(T):
    s0 = S("F14") - .15
    c = sala_nicu(T, 1.35, (540, 980)).filter(ImageFilter.GaussianBlur(3))
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((200, 700, 880, 1300), fill=(255, 240, 210, 150))
    c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(60)))
    c = sala_nicu(T, 2.0 + .04 * (T - s0), (600, 1000))
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((60, 600, 900, 1300), fill=(255, 240, 210, 110))
    c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(60)))
    enfermera(c, 220, 1080, .42, T, "F14")
    if T >= tVoz14 - .3: etiqueta(c, T, tVoz14 - .3, "CONOCE TU VOZ", 540, 420, ROSA, WHITE, 60)
    return c

def sc_f15(T):
    s0 = S("F15") - .15
    c = bg("bg_escuela", T, s0, 1.1, 1.2, 5)
    reloj(c, 860, 620, 90, 10)
    if T >= tEscuela15 - .3: etiqueta(c, T, tEscuela15 - .3, "LUNES · 10:00 · ESCUELA", 540, 420, ROJO, WHITE, 50)
    elif T >= tLunes15 - .3: etiqueta(c, T, tLunes15 - .3, "LUNES · 10:00", 540, 420, YEL, OL, 56)
    return c

def sc_f16(T):
    s0 = S("F16") - .15
    c = bg("bg_cuarto", T, s0, 1.25, 1.32, 5, .5, .6)
    nino(c, "enojado", 540, 1120, 1.0, T)
    u = ease(clamp((T - tMas16 + .3) / .4))
    put(c, "mochila", int(820 + 80 * u), int(1300 + 120 * u), .55, rot=int(-40 * u))
    if T >= tNecesita16 - .3: etiqueta(c, T, tNecesita16 - .3, "SU HERMANITO LO NECESITA", 540, 420, AZ, WHITE, 50)
    elif T >= tMas16 - .3: etiqueta(c, T, tMas16 - .3, "NO VA A IR MÁS", 540, 420, ROJO, WHITE, 60)
    return c

def sc_f17(T):
    s0 = S("F17") - .15
    c = bg("bg_cuarto", T, s0, 1.35 + .05 * (T - s0), 1.42, 6, .5); c.alpha_composite(Image.new("RGBA", (W, H), (20, 26, 70, 60)))
    nino(c, "timido", 540, 1060, 1.12, T, "F17")
    telefono(c, 860, 1500, .3, pantalla_nicu(T), rot=10)
    return c

def sc_f18(T):
    s0 = S("F18") - .15
    c = bg("bg_escuela", T, s0, 1.2, 1.24, 6).filter(ImageFilter.GaussianBlur(8)); c.alpha_composite(Image.new("RGBA", (W, H), (30, 20, 60, 110)))
    telefono(c, 540, 900, .7, pantalla_nicu(T), glow=.6)
    if T >= tCom18 - .4:
        for i in range(7):
            ph = ((T - tCom18 + .4) * .5 + i / 7) % 1
            x = 200 + (i * 211) % 700; y = 1400 - ph * 700; al = int(255 * min(1, (1 - ph) * 3))
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            dl.rounded_rectangle((x - 120, y - 40, x + 120, y + 40), 40, fill=(255, 255, 255, al))
            for j in range(3): dl.ellipse((x - 50 + j * 40 - 10, y - 10, x - 50 + j * 40 + 10, y + 10), fill=(120, 130, 150, al))
            c.alpha_composite(lay)
    return c

# ---------------------------------------------------------------- final A/B
RAYO = [(600, 0), (560, 520), (612, 560), (522, 1100), (578, 1132), (480, H)]
_FC = {}
def _lado(name):
    if name in _FC: return _FC[name]
    if name == "A":
        A = bg("bg_cuarto", 0, 0, 1.2, 1.2, 1); A.alpha_composite(Image.new("RGBA", (W, H), (20, 26, 70, 90)))
        telefono(A, 300, 1250, .42, pantalla_nicu(0), rot=-6)
    else:
        A = bg("bg_escuela", 0, 0, 1.3, 1.3, 1, .7); A.alpha_composite(Image.new("RGBA", (W, H), (10, 10, 40, 100)))
        put(A, "mochila", 800, 1300, .6)
    _FC[name] = A
    return A

def _opcion(d, cx, cy, letra_, t1, t2, t3, col, k, big=1.0):
    r = 82 * k * big
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col, outline=WHITE, width=8)
    text(d, (cx, cy), letra_, 116 * k * big, WHITE)
    if k > .5:
        for i, l in enumerate(t1.split("\n")): text(d, (cx, cy + 146 + i * 66), l, 58 * big, WHITE, stroke=7)
        off = 66 * (len(t1.split("\n")) - 1)
        text(d, (cx, cy + 230 + off), t2, 36, (150, 255, 170), "mm", F_UI, stroke=6)
        text(d, (cx, cy + 282 + off), t3, 34, (255, 170, 160), "mm", F_UI, stroke=6)

def sc_final(T):
    s0 = tFin; hiA = tOpA <= T < tOpB; hiB = T >= tOpB
    A, B = _lado("A"), _lado("B"); u = ease((T - s0 + .25) / .45)
    c = Image.new("RGBA", (W, H), (0, 0, 0, 255)); negro = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    c.alpha_composite(B if not hiA else Image.blend(B, negro, .45), (int(500 * (1 - u)), 0))
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).polygon([(0, 0)] + RAYO + [(0, H)], fill=255)
    c.paste(A if not hiB else Image.blend(A, negro, .45), (int(-700 * (1 - u)), 0), mask)
    d = ImageDraw.Draw(c)
    if u > .9:
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).line(RAYO, fill=(255, 210, 120, 255), width=40, joint="curve")
        c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(14))); d = ImageDraw.Draw(c)
        d.line(RAYO, fill=WHITE, width=12, joint="curve"); d.line(RAYO, fill=YEL, width=5, joint="curve")
    k0 = popscale(T, s0, .4)
    text(d, (540, 240), "¿QUÉ HARÍAS TÚ?", 96 * max(k0, .01), YEL, stroke=8)
    for cx, L_, t1, t2, t3, col, t0, h in ((270, "A", "QUE FALTE\nA CLASES", "+ Calma a Oliver", "- Pierde clases", AZ, tOpA, hiA),
                                           (790, "B", "QUE VAYA A\nLA ESCUELA", "+ Su rutina", "- Oliver sin su voz", VERDE, tOpB, hiB)):
        k = popscale(T, t0, .35)
        if k > 0: _opcion(d, cx, 430, L_, t1, t2, t3, col, k, 1.06 if h else 1.0)
    return c

SCENES = [(0, sc_gancho)] + [(S(l) - .15, f) for l, f in (("F01", sc_f01), ("F02", sc_f02), ("F03", sc_f03), ("F04", sc_f04), ("F05", sc_f05),
          ("F06", sc_f06), ("F07", sc_f07), ("F08", sc_f08), ("F09", sc_f09), ("F10", sc_f10), ("F11", sc_f11), ("F12", sc_f12),
          ("F13", sc_f13), ("F14", sc_f14), ("F15", sc_f15), ("F16", sc_f16), ("F17", sc_f17), ("F18", sc_f18))] + [(tFin - .3, sc_final)]
IMPACTS = [T_MANO, tBeso6, tBeso12, tTranq13, tMas16]
SUAVES = {S("F12") - .15, S("F13") - .15, S("F14") - .15}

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


