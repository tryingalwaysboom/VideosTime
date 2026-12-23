"""Serie «La lista del hospital» · Parte 4. Reutiliza el motor del taller (subtítulos palabra a palabra, tiempos de voz,
transiciones) con escenas, barra y final propios.
Uso: python3 render.py still 10 20 | python3 render.py scenes [i...] | python3 render.py info"""
import os, sys, math, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_hosp4"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_hosp4")
sys.path.insert(0, HERE); sys.path.append(os.path.join(HERE, "..", "taller-pov"))
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import numpy as np

R.LAY = os.path.join(HERE, "layers"); R.layer.cache_clear(); R.scaled.cache_clear()
TMP = os.path.join(HERE, "tmp_hosp4"); os.makedirs(TMP, exist_ok=True)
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
R.GAP.update({"F01": .12, "F02": .35, "F03": .35, "F04": .4, "F05": .35, "F06": .35, "F07": .4, "F08": .35, "F09": .4, "F10": .4, "F11": .35, "F12": .4, "F13": .35, "F14": .35, "F15": .5, "F16": .35, "F17": .35, "F18": .6, "F19": .5})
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

# ---------------------------------------------------------------- barra superior (PARTE 4)
def draw_hud(c, T):
    if T >= tFin - .3 or T < RECAP_FIN - .1: return
    T0 = T - RECAP_FIN + .1
    k = ease(T0 / .3) if T0 < .3 else 1
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    y0 = 150 - 300 * (1 - k)
    d.rounded_rectangle((36, y0, 1044, y0 + 190), 36, fill=(255, 255, 255, 242), outline=(70, 140, 200), width=6)
    d.rounded_rectangle((60, y0 + 20, 220, y0 + 72), 26, fill=(70, 140, 200))
    d.text((140, y0 + 46), "PARTE 4", font=font(F_BAL, 34), fill=WHITE, anchor="mm")
    d.text((240, y0 + 48), "LA LISTA DEL HOSPITAL", font=font(F_BAL, 46), fill=NAVY, anchor="lm")
    d.text((64, y0 + 138), "PALABRAS:", font=font(F_BAL, 34), fill=(130, 120, 150), anchor="lm")
    for i, w_ in enumerate(("HOLA", "VIVE", "FUERTE", "?")):
        x = 330 + i * 150; on = i < 3
        glow = i == 2 and tLeida8 <= T < tLeida8 + .5
        ww = 64 * (1.2 if glow else 1)
        d.rounded_rectangle((x - ww, y0 + 110, x + ww, y0 + 166), 16, fill=(120, 230, 150) if (i == 2 and T >= tLeida8) else ((255, 220, 110) if on else (238, 240, 246)), outline=(200, 186, 205), width=3)
        d.text((x, y0 + 139), w_, font=font(F_BAL, 26 if len(w_) > 4 else 34), fill=NAVY if on else (190, 186, 200), anchor="mm")
    pts = []
    for i in range(40):
        u = i / 39; ph = (u * 2 + T * 1.2) % 1
        v = -26 if .48 < ph < .5 else (18 if .5 <= ph < .52 else 0)
        pts.append((935 + u * 90, y0 + 138 + v))
    d.line(pts, fill=(236, 80, 110), width=5)
    c.alpha_composite(lay)

# ---------------------------------------------------------------- palabras clave
tEl1 = t_("F01", "él."); tEnorme1 = t_("F01", "enorme"); tMano1 = t_("F01", "mano.")
tDedito2 = t_("F02", "dedito,"); tAguj2 = t_("F02", "agujerito.")
tCerca3 = t_("F03", "cerca."); tChiq3 = t_("F03", "chiquito")
tHola4 = t_("F04", "Hola,"); tYo4 = t_("F04", "yo.")
tDedo5 = t_("F05", "dedo…"); tAgarro5 = t_("F05", "agarró."); tFuerte5 = t_("F05", "Fuerte.")
tSuelta6 = t_("F06", "suelta!")
tHoja7 = t_("F07", "hoja."); tNadie7 = t_("F07", "nadie."); tEl7 = t_("F07", "él.")
SIL8 = [t_("F08", w) for w in ("Fu…", "e…", "rrr…", "te.")]; tLeida8 = t_("F08", "¡Fuerte!")
tR9 = t_("F09", "R"); tMotor9 = t_("F09", "motorcito:"); tRrrr9 = t_("F09", "rrrr.")
tTres10 = t_("F10", "tres,"); tQuir10 = t_("F10", "quirófano.")
tCuatro11 = t_("F11", "Cuatro"); tSeg11 = t_("F11", "segundo.")
tPuerta12 = t_("F12", "puerta.")
tBien13 = t_("F13", "bien."); tFuerte13 = t_("F13", "fuerte.")
tDije14 = t_("F14", "dije!"); tPal14 = t_("F14", "palabra!")
tNoche15 = t_("F15", "noche,"); tPreg15 = t_("F15", "pregunta")
tLlama16 = t_("F16", "llama")
tCuenta17 = t_("F17", "cuenta:"); tNombre17 = t_("F17", "nombre.")
tCor18 = t_("F18", "corazón,"); tNombre18 = t_("F18", "nombre")
tFin = S("F19") - .1
tOpA = t_("F19", "hijo") - .1; tOpB = t_("F19", "eligen") - .1

# ---------------------------------------------------------------- escenas
RECAP_FIN = S("F01") + .1
def recap(c, T):
    """ELIGIERON: las 2 opciones de la parte 3 y se destaca la ganadora"""
    if T >= RECAP_FIN: return
    out = ease(clamp((T - RECAP_FIN + .3) / .3))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((0, 0, W, H), fill=(15, 20, 45, int(228 * (1 - out))))
    k0 = popscale(T, 0, .3)
    text(d, (540, 560), "GANÓ LA B:", 110 * max(k0, .01), YEL, stroke=8)
    win = ease(clamp((T - t_("F00", "B.") + .05) / .25))
    for i, (L_, txt, col) in enumerate((("A", "ENTRAS TÚ", AZ), ("B", "ENTRA TU HIJO", VERDE))):
        k = popscale(T, .05 + i * .1, .25)
        if k <= .02: continue
        y = 780 + i * 230; ganadora = i == 1
        sc = k * (1 + .12 * win if ganadora else 1 - .12 * win)
        w2, h2 = 430 * sc, 95 * sc
        fill = col if (ganadora or win < .5) else (90, 95, 110)
        d.rounded_rectangle((540 - w2, y - h2, 540 + w2, y + h2), 50 * sc, fill=fill, outline=WHITE, width=8)
        d.ellipse((540 - w2 + 20 * sc, y - 65 * sc, 540 - w2 + 150 * sc, y + 65 * sc), fill=WHITE)
        d.text((540 - w2 + 85 * sc, y), L_, font=font(F_BAL, int(80 * sc)), fill=fill, anchor="mm")
        d.text((540 + 60 * sc, y), txt, font=font(F_BAL, int(66 * sc)), fill=WHITE, anchor="mm")
        if ganadora and win > .3:
            r = 60 * win; cx_, cy_ = 540 + w2 - 10, y - h2 + 10
            d.ellipse((cx_ - r, cy_ - r, cx_ + r, cy_ + r), fill=YEL, outline=WHITE, width=6)
            d.line([(cx_ - r * .45, cy_), (cx_ - r * .1, cy_ + r * .4), (cx_ + r * .5, cy_ - r * .35)], fill=NAVY, width=max(4, int(14 * win)))
        if not ganadora and win > .5:
            d.line((540 - w2 + 40, y, 540 + w2 - 40, y), fill=(230, 80, 80), width=10)
    if out > 0: lay.putalpha(lay.getchannel("A").point(lambda a_: int(a_ * (1 - out))))
    c.alpha_composite(lay)

def sc_gancho(T):
    c = _gancho(T); recap(c, T); return c

def _gancho(T):
    if T < tEnorme1 - .35:
        c = pasillo(T, 1.25, .5)
        k = ease(clamp((T - RECAP_FIN) / 1.0))
        d = ImageDraw.Draw(c); d.rectangle((380 - 200 * k, 770, 700 + 200 * k, 1460), fill=(240, 250, 255))
        nino_bata(c, "timido", 540, 1120 + 120 * (1 - k), .9 + .1 * k, T)
        etiqueta(c, T, RECAP_FIN - .25, "ENTRÓ ÉL", 540, 410, AZ, WHITE, 60)
        return c
    c = sala_nicu(T, 1.0).filter(ImageFilter.GaussianBlur(6))
    nino_bata(c, "neutral", 540, 1060, 1.1, T)
    papel(c, 830, 1250, 260, 180, 10); fuerte(c, 830, 1250, 34, mano=False, ancho=6)
    etiqueta(c, T, tEnorme1 - .3, "UNA BATA ENORME", 540, 410, CREMA, OL, 54)
    return c

def sc_f02(T):
    s0 = S("F02") - .15
    c = sala_nicu(T, 1.6, (440, 980))
    d = ImageDraw.Draw(c); p = .5 + .5 * math.sin(T * 6)
    if T >= tAguj2 - .4:
        x, y = 440 - 200 * 1.6 + (540 - 440) * 0, 0
    # anillo pulsante sobre el agujero izquierdo (coordenadas tras el zoom)
    zx, zy = W / 2 + (340 - 440) * 1.6, H / 2 + (1000 - 980) * 1.6
    r = 95 + 20 * p
    d.ellipse((zx - r, zy - r, zx + r, zy + r), outline=YEL, width=10)
    enfermera(c, 900, 1260, .42, T, "F02")
    etiqueta(c, T, tDedito2 - .3, "SOLO UN DEDITO", 540, 420, ROSA, WHITE, 56)
    return c

def sc_f03(T):
    s0 = S("F03") - .15
    z = 1.8 + .5 * ease(clamp((T - s0) / 3))
    c = sala_nicu(T, z, (670, 1020)); c.alpha_composite(Image.new("RGBA", (W, H), (255, 220, 210, 40)))
    if T >= tChiq3 - .3: etiqueta(c, T, tChiq3 - .3, "TAN CHIQUITO", 540, 420, CREMA, OL, 58)
    elif T >= tCerca3 - .3: etiqueta(c, T, tCerca3 - .3, "LA PRIMERA VEZ", 540, 420, AZ, WHITE, 54)
    return c

def sc_f04(T):
    s0 = S("F04") - .15
    c = sala_nicu(T, 1.2, (540, 980)).filter(ImageFilter.GaussianBlur(9))
    nino_bata(c, "timido", 540, 1100, 1.2, T, "F04")
    d = ImageDraw.Draw(c)
    for i in range(5):
        ph = ((T - s0) * .5 + i / 5) % 1
        corazon(d, 240 + i * 150, 900 - ph * 400, 18 * (1 - ph) + 6, (255, 140, 170))
    return c

def sc_f05(T):
    s0 = S("F05") - .15
    c = Image.new("RGBA", (W, H), (250, 236, 226, 255)); viñeta(c, 80)
    d = ImageDraw.Draw(c); d.ellipse((150, 600, 930, 1380), fill=(232, 244, 252), outline=(170, 200, 225), width=14)   # agujero de la incubadora
    u = ease(clamp((T - tDedo5 + .5) / .6))
    tipx = -60 + 620 * u
    dedo(c, -200, 980, tipx, 980, 1.6)
    cierre = ease(clamp((T - tAgarro5 + .3) / .5))
    manita_agarra(c, 600, 1000, 1.7, cierre)
    if T >= tFuerte5 - .2:
        k = popscale(T, tFuerte5 - .2, .35); text(ImageDraw.Draw(c), (540, 560), "¡FUERTE!", int(110 * k) + 1, ROJO, stroke=8)
    return c

def sc_f06(T):
    s0 = S("F06") - .15
    c = sala_nicu(T, 1.0).filter(ImageFilter.GaussianBlur(7))
    nino_bata(c, "feliz", 540, 1080, 1.15, T, "F06")
    brillos(c, 540, 960, 460, T, 8)
    etiqueta(c, T, tSuelta6 - .3, "¡NO ME SUELTA!", 540, 420, YEL, OL, 62)
    return c

def sc_f07(T):
    s0 = S("F07") - .15
    c = bg("bg_mesa", T, s0, 1.06, 1.12, 5)
    u = ease(clamp((T - tHoja7 + .5) / .6))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); papel(lay, 540, 1000, 960, 480, -2); fuerte(lay, 540, 1000, 140, mano=False, ancho=18)
    if u < 1:
        w_ = max(2, int(W * (.15 + .85 * u))); lay = lay.resize((w_, H)); c.alpha_composite(lay, ((W - w_) // 2, 0))
    else: c.alpha_composite(lay)
    if T >= tEl7 - .3: etiqueta(c, T, tEl7 - .3, "LA LEYÓ ÉL", 540, 420, VERDE, WHITE, 60)
    elif T >= tNadie7 - .3: etiqueta(c, T, tNadie7 - .3, "SIN AYUDA", 540, 420, AZ, WHITE, 56)
    return c

def sc_f08(T):
    s0 = S("F08") - .15
    c = Image.new("RGBA", (W, H), (255, 248, 230, 255)); viñeta(c, 70)
    papel(c, 540, 980, 1000, 480, 0)
    d = ImageDraw.Draw(c)
    bx = FU_BOX(540, 980, 140)
    grupos = ((0, 1), (2, 2), (3, 3), (4, 5))   # FU / E / R / TE
    act = sum(1 for t0 in SIL8 if T >= t0 - .1) - 1
    for gi, (a, b) in enumerate(grupos):
        if gi == act and T < tLeida8 - .1:
            x0 = bx[a][0] - 20; x1 = bx[b][0] + bx[b][2] + 20
            d.rounded_rectangle((x0, 860, x1, 1100), 30, fill=(255, 220, 110))
    todo = T >= tLeida8 - .1
    if todo:
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).rounded_rectangle((60, 820, 1020, 1140), 60, fill=(120, 230, 150, 170))
        c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(24)))
    pinta(c, [s for L, b in zip("FUERTE", bx) for s in letra3(L, *b)], 18, ROJOC)
    d = ImageDraw.Draw(c)
    if 0 <= act < 4 and not todo:
        k = popscale(T, SIL8[act] - .1, .25); text(d, (540, 640), ("FU", "E", "RRR", "TE")[act], int(120 * k) + 1, NAVY, stroke=0)
    if todo:
        k = popscale(T, tLeida8 - .1, .35); text(d, (540, 640), "¡FUERTE!", int(120 * k) + 1, VERDE, stroke=8)
        brillos(c, 540, 980, 520, T, 10)
    return c

def sc_f09(T):
    s0 = S("F09") - .15
    if T < tMotor9 - .35:
        c = bg("bg_mesa", T, s0, 1.1, 1.16, 4)
        pagina(c, "R", 540, 960, 900, -2, crop=(0, 0, 1242, 840))
        etiqueta(c, T, tR9 - .2, "LA R", 540, 420, AZ, WHITE, 60)
        return c
    c = bg("bg_cuarto", T, s0, 1.2, 1.25, 3, .5, .6); viñeta(c, 90)
    motorcito(c, 540, 1050, 1.5, T)
    if T >= tRrrr9 - .2:
        d = ImageDraw.Draw(c); j = 6 * math.sin(T * 50)
        text(d, (540 + j, 700), "RRRR", 150, ROJO, stroke=8)
    etiqueta(c, T, tMotor9 - .3, "UN MOTORCITO", 540, 420, YEL, OL, 58)
    return c

def sc_f10(T):
    s0 = S("F10") - .15
    if T < tQuir10 - .6:
        c = Image.new("RGBA", (W, H), (230, 238, 246, 255)); viñeta(c, 60)
        reloj(c, 540, 960, 300, 3 + .02 * (T - s0))
        k = popscale(T, tTres10 - .2, .3); text(ImageDraw.Draw(c), (540, 560), "3:00", int(130 * k) + 1, NAVY, stroke=0)
        return c
    c = pasillo(T, 1.2, .5)
    d = ImageDraw.Draw(c); d.rounded_rectangle((330, 560, 750, 660), 24, fill=(200, 40, 50)); d.text((540, 610), "QUIRÓFANO", font=font(F_BAL, 62), fill=WHITE, anchor="mm")
    u = ease(clamp((T - tQuir10 + .6) / 1.6))
    incubadora(c, 540 + 900 * u, 1060, .7, T)
    return c

def sc_f11(T):
    s0 = S("F11") - .15
    c = pasillo(T, 1.3, .5); c.alpha_composite(Image.new("RGBA", (W, H), (20, 20, 50, 80)))
    d = ImageDraw.Draw(c)
    for x in (230, 540, 850): d.rounded_rectangle((x - 130, 1370, x + 130, 1430), 20, fill=(90, 120, 160))
    nino(c, "triste", 540, 1090, .75, T)
    papel(c, 760, 1290, 200, 140, 12); fuerte(c, 760, 1290, 28, mano=False, ancho=5)
    h = clamp((T - tCuatro11 + .2) / max(.5, tSeg11 - tCuatro11)) * 4
    reloj(c, 540, 640, 150, 3 + h)
    k = popscale(T, tCuatro11 - .2, .3)
    if k > .02:
        d = ImageDraw.Draw(c); d.rounded_rectangle((540 - 170 * k, 820, 540 + 170 * k, 900), 30, fill=YEL)
        if k > .6: d.text((540, 860), f"{max(1, int(h + .999))} HORA" + ("S" if h > 1 else ""), font=font(F_BAL, 50), fill=NAVY, anchor="mm")
    return c

def sc_f12(T):
    s0 = S("F12") - .15
    c = pasillo(T, 1.5 + .2 * (T - s0) / 2, .5); c.alpha_composite(Image.new("RGBA", (W, H), (10, 10, 30, 110)))
    u = ease(clamp((T - tPuerta12 + .5) / .7))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((330, 600, 750, 690), 24, fill=(200, 40, 50) if u < .5 else (90, 90, 100))
    d.text((540, 645), "QUIRÓFANO", font=font(F_BAL, 58), fill=WHITE, anchor="mm")
    if u > 0:
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).rectangle((540 - 260 * u, 760, 540 + 260 * u, 1500), fill=(255, 250, 230, 240))
        c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(14)))
    return c

def sc_f13(T):
    s0 = S("F13") - .15
    c = pasillo(T, 1.5, .5).filter(ImageFilter.GaussianBlur(6)); c.alpha_composite(Image.new("RGBA", (W, H), (255, 250, 230, 60)))
    enfermera(c, 540, 1050, .75, T, "F13")
    if T >= tFuerte13 - .3: etiqueta(c, T, tFuerte13 - .3, "MUY FUERTE", 540, 420, ROJO, WHITE, 60)
    elif T >= tBien13 - .3: etiqueta(c, T, tBien13 - .3, "SALIÓ TODO BIEN", 540, 420, VERDE, WHITE, 56)
    return c

def sc_f14(T):
    s0 = S("F14") - .15
    c = pasillo(T, 1.4, .5)
    nino(c, "feliz", 540, 1100, 1.15, T, "F14", lag=True)
    confeti(c, T, s0)
    if T >= tPal14 - .4:
        k = popscale(T, tPal14 - .4, .35); text(ImageDraw.Draw(c), (540, 580), "¡ERA LA PALABRA!", int(84 * k) + 1, YEL, stroke=8)
    return c

def sc_f15(T):
    s0 = S("F15") - .15
    c = bg("bg_noche", T, s0, 1.1, 1.16, 4); c.alpha_composite(Image.new("RGBA", (W, H), (10, 10, 40, 100)))
    d = ImageDraw.Draw(c); d.ellipse((780, 420, 920, 560), fill=(255, 245, 200)); d.ellipse((820, 410, 960, 550), fill=(40, 44, 80))
    put(c, "mateo_duerme", 540, 1150 + 400 * .9, .9)
    if T >= tPreg15 - .3:
        k = popscale(T, tPreg15 - .3, .35)
        d = ImageDraw.Draw(c); d.ellipse((540 - 90 * k, 640 - 90 * k, 540 + 90 * k, 640 + 90 * k), fill=YEL)
        if k > .6: d.text((540, 640), "?", font=font(F_BAL, 130), fill=NAVY, anchor="mm")
    return c

def sc_f16(T):
    s0 = S("F16") - .15
    c = bg("bg_noche", T, s0, 1.3, 1.36, 3); c.alpha_composite(Image.new("RGBA", (W, H), (10, 10, 40, 70)))
    nino(c, "timido", 540, 1120, 1.2, T, "F16")
    if T >= tLlama16 - .2:
        k = popscale(T, tLlama16 - .2, .35); text(ImageDraw.Draw(c), (540, 560), "¿CÓMO SE LLAMA?", int(90 * k) + 1, WHITE, stroke=9)
    return c

def sc_f17(T):
    s0 = S("F17") - .15
    c = sala_nicu(T, 1.5, (540, 1050))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((200, 1260, 880, 1450), 30, fill=(255, 255, 255), outline=(120, 170, 220), width=10)
    d.text((240, 1310), "NOMBRE:", font=font(F_BAL, 54), fill=(120, 130, 150), anchor="lm")
    d.line((240, 1410, 840, 1410), fill=(160, 170, 190), width=6)
    if (T * 2) % 1 < .5: d.rectangle((250, 1350, 262, 1405), fill=NAVY)
    if T >= tNombre17 - .3: etiqueta(c, T, tNombre17 - .3, "¡NO TENÍA NOMBRE!", 540, 420, ROJO, WHITE, 56)
    return c

def sc_f18(T):
    s0 = S("F18") - .15
    c = sala_nicu(T, 1.3, (540, 1000)).filter(ImageFilter.GaussianBlur(10)); c.alpha_composite(Image.new("RGBA", (W, H), (30, 20, 60, 110)))
    d = ImageDraw.Draw(c)
    k = popscale(T, tCor18 - .3, .4)
    if k > .02: corazon(d, 540, 640, 120 * k * (1 + .06 * math.sin(T * 7)), (255, 70, 100))
    if T >= tNombre18 - .4:
        for i in range(7):
            ph = ((T - tNombre18 + .4) * .5 + i / 7) % 1
            x = 200 + (i * 211) % 700; y = 1350 - ph * 700; al = int(255 * min(1, (1 - ph) * 3))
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
        A = bg("bg_cuarto", 0, 0, 1.2, 1.2, 1, .3, .6); A.alpha_composite(Image.new("RGBA", (W, H), (30, 24, 70, 90)))
        put(A, "mateo_feliz_crayola", 280, 1200 + 400 * .8, .8)
    else:
        A = sala_nicu(0, 1.4, (540, 1050)); A.alpha_composite(Image.new("RGBA", (W, H), (20, 20, 40, 70)))
        d = ImageDraw.Draw(A); d.rounded_rectangle((640, 1300, 1040, 1440), 24, fill=WHITE, outline=(120, 170, 220), width=8)
        d.text((680, 1370), "NOMBRE: ___", font=font(F_BAL, 44), fill=(120, 130, 150), anchor="lm")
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
    for cx, L_, t1, t2, t3, col, t0, h in ((270, "A", "QUE LO\nELIJA ÉL", "+ Su primer regalo", "- ¿Y si elige raro?", AZ, tOpA, hiA),
                                           (790, "B", "LO ELIGEN\nUSTEDES", "+ Es cosa de papás", "- Él se pone triste", VERDE, tOpB, hiB)):
        k = popscale(T, t0, .35)
        if k > 0: _opcion(d, cx, 430, L_, t1, t2, t3, col, k, 1.06 if h else 1.0)
    return c

SCENES = [(0, sc_gancho)] + [(S(l) - .15, f) for l, f in (("F02", sc_f02), ("F03", sc_f03), ("F04", sc_f04), ("F05", sc_f05), ("F06", sc_f06),
          ("F07", sc_f07), ("F08", sc_f08), ("F09", sc_f09), ("F10", sc_f10), ("F11", sc_f11), ("F12", sc_f12), ("F13", sc_f13),
          ("F14", sc_f14), ("F15", sc_f15), ("F16", sc_f16), ("F17", sc_f17), ("F18", sc_f18))] + [(tFin - .3, sc_final)]
IMPACTS = [tAgarro5, tLeida8, tPuerta12, tPal14, tNombre17]
SUAVES = {S("F04") - .15, S("F15") - .15, S("F16") - .15}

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
