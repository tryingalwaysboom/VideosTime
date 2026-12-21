"""Serie «La lista del hospital» · Parte 2. Reutiliza el motor del taller (subtítulos palabra a palabra, tiempos de voz,
transiciones) con escenas, barra y final propios.
Uso: python3 render.py still 10 20 | python3 render.py scenes [i...] | python3 render.py info"""
import os, sys, math, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_hosp2"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_hosp2")
sys.path.insert(0, HERE); sys.path.append(os.path.join(HERE, "..", "taller-pov"))
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

R.LAY = os.path.join(HERE, "layers"); R.layer.cache_clear(); R.scaled.cache_clear()
TMP = os.path.join(HERE, "tmp_hosp2"); os.makedirs(TMP, exist_ok=True)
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
R.GAP.update({"F02": .35, "F03": .35, "F04": .35, "F05": .4, "F06": .3, "F07": .35, "F08": .4, "F09": .4, "F10": .4, "F11": .5, "F12": .35, "F13": .5, "F14": .5, "F15": .45, "F16": .4, "F17": .3, "F18": .7, "F19": .5})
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
    d.text((x - 120 * s, y - 70 * s), "♥ 152", font=font(F_BAL, int(30 * s)), fill=(90, 240, 140), anchor="lm")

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
    if T >= tFin - .3: return
    k = ease(T / .3) if T < .3 else 1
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
    d.text((x - 120 * s, y - 70 * s), "♥ 198", font=font(F_BAL, int(30 * s)), fill=(255, 120, 120), anchor="lm")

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

# ---------------------------------------------------------------- barra superior (PARTE 2: HOLA ya está, VIVE se suma)
def draw_hud(c, T):
    if T >= tFin - .3: return
    k = ease(T / .3) if T < .3 else 1
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    y0 = 150 - 300 * (1 - k)
    d.rounded_rectangle((36, y0, 1044, y0 + 190), 36, fill=(255, 255, 255, 242), outline=(70, 140, 200), width=6)
    d.rounded_rectangle((60, y0 + 20, 220, y0 + 72), 26, fill=(70, 140, 200))
    d.text((140, y0 + 46), "PARTE 2", font=font(F_BAL, 34), fill=WHITE, anchor="mm")
    d.text((240, y0 + 48), "LA LISTA DEL HOSPITAL", font=font(F_BAL, 46), fill=NAVY, anchor="lm")
    d.text((64, y0 + 138), "PALABRAS:", font=font(F_BAL, 34), fill=(130, 120, 150), anchor="lm")
    n = 2 if T >= tVive13 else 1
    pop = 1 + .25 * math.sin(clamp((T - tVive13) / .35) * PI_) if 0 <= T - tVive13 < .35 else 1
    for i, w_ in enumerate(("HOLA", "VIVE", "?", "?")):
        x = 330 + i * 150; on = i < n; ww = 64 * (pop if (on and i == 1) else 1)
        d.rounded_rectangle((x - ww, y0 + 110, x + ww, y0 + 166), 16, fill=(255, 220, 110) if on else (238, 240, 246), outline=(200, 186, 205), width=3)
        d.text((x, y0 + 139), w_ if on else "?", font=font(F_BAL, 34), fill=NAVY if on else (190, 186, 200), anchor="mm")
    alarm = S("F16") + 1.8 <= T < S("F18")
    pts = []
    for i in range(40):
        u = i / 39; ph = (u * (5 if alarm else 2) + T * (3.5 if alarm else 1.2)) % 1
        v = -26 if .48 < ph < .5 else (18 if .5 <= ph < .52 else 0)
        pts.append((935 + u * 90, y0 + 138 + v))
    d.line(pts, fill=(255, 40, 60) if alarm else (236, 80, 110), width=6 if alarm else 5)
    c.alpha_composite(lay)

# ---------------------------------------------------------------- palabras clave
tVerdad1 = t_("F01", "verdad"); tEnf1 = t_("F01", "enfermo."); tMuy1 = t_("F01", "muy,")
tLloro2 = t_("F02", "lloró."); tCuarto2 = t_("F02", "cuarto"); tCray2 = t_("F02", "crayola.")
tVive3 = t_("F03", "vive.")
tV4, tI4, tV4b, tE4 = t_("F04", "V,"), t_("F04", "I,"), t_("F04", "V,", 2), t_("F04", "E.")
tCuatro4 = t_("F04", "Cuatro"); tNing4 = t_("F04", "Ninguna")
tPico5 = t_("F05", "pico"); tPaj5 = t_("F05", "pájaro.")
tTorc6 = t_("F06", "torcida,"); tCans6 = t_("F06", "cansado.")
tNo7 = t_("F07", "¡No!"); tVale7 = t_("F07", "vale.")
tOtra8 = t_("F08", "vez."); tI8 = t_("F08", "I"); tPal8 = t_("F08", "palito."); tE8 = t_("F08", "E"); tTres8 = t_("F08", "tres"); tOlv8 = t_("F08", "olvida")
tMal9 = t_("F09", "mal,"); tFunc9 = t_("F09", "funciona?")
tDoce10 = t_("F10", "doce"); tUlt10 = t_("F10", "última,"); tPerf10 = t_("F10", "perfecta.")
tEnf11 = t_("F11", "enfermera"); tEntra11 = t_("F11", "entra")
tVidrio12 = t_("F12", "vidrio."); tAgacha12 = t_("F12", "agacha"); tLee12 = t_("F12", "lee")
tVive13 = t_("F13", "Vive.")
tManita14 = t_("F14", "manita"); tMueve14 = t_("F14", "mueve.")
tEsc15 = t_("F15", "escuchó!")
tPitar16 = t_("F16", "pitar."); tDoc16 = t_("F16", "doctores"); tEntran16 = t_("F16", "entran")
tPal17 = t_("F17", "palabra?")
tCor18 = t_("F18", "corazón.")
tFin = S("F19") - .1
tOpA = t_("F19", "sacas") - .1; tOpB = t_("F19", "dejas") - .1

# ---------------------------------------------------------------- escenas
def sc_gancho(T):
    """F01: el niño escucha la verdad; corte a la incubadora."""
    if T < t_("F01", "su") - .2:
        c = bg("bg_sala", T, 0, 1.22, 1.3, 3, .5, .6); viñeta(c, 100)
        nino(c, "triste", 540, 1140, 1.12, T)
        etiqueta(c, T, tVerdad1 - .25, "LE DIJE LA VERDAD", 540, 410, NAVY, WHITE, 54)
        return c
    c = sala_nicu(T, 1.35 + .05 * (T - 2), (600, 900)); vidrio(c, T, False)
    if T >= tMuy1 - .2: etiqueta(c, T, tMuy1 - .2, "MUY, MUY ENFERMO", 540, 420, ROJO, WHITE, 56)
    return c
sc_gancho.cuts = []

def sc_f02(T):
    s0 = S("F02") - .15
    if T < tCuarto2 - .25:
        c = bg("bg_sala", T, s0, 1.35, 1.4, 2, .5, .55); viñeta(c, 110)
        nino(c, "neutral", 540, 1180, 1.25, T)
        etiqueta(c, T, tLloro2 - .2, "NO LLORÓ", 540, 420, CREMA, OL, 58)
        return c
    c = bg("bg_cuarto", T, s0, 1.15, 1.2, 4, .5, .6); viñeta(c, 80)
    nino(c, "neutral_crayola", 540, 1140, 1.05, T)
    if T >= tCray2 - .1: brillos(c, 760, 1180, 130, T, 6)
    return c

def sc_f03(T):
    s0 = S("F03") - .15
    if T < tVive3 - .3:
        c = bg("bg_cuarto", T, s0, 1.3, 1.36, 3, .5, .58); viñeta(c, 90)
        nino(c, "timido", 540, 1150, 1.15, T, "F03"); return c
    c = bg("bg_mesa", T, s0, 1.05, 1.1, 4)
    papel(c, 540, 1000, 920, 520, 2)
    d = ImageDraw.Draw(c); k = popscale(T, tVive3 - .2, .4)
    text(d, (540, 1000), "VIVE", int(230 * k) + 1, (200, 200, 210), "mm", F_ESC, stroke=0)
    etiqueta(c, T, tVive3, "PALABRA DE HOY", 540, 420, ROSA, WHITE, 54)
    return c

def sc_f04(T):
    s0 = S("F04") - .15
    if T < tNing4 - .3:
        c = bg("bg_mesa", T, s0, 1.05, 1.12, 6)
        papel(c, 540, 1000, 920, 560, -1)
        bx = VIVE_BOX(540, 1000, 200)
        for L, b, t0 in zip("VIVE", bx, (tV4, tI4, tV4b, tE4)):
            u = clamp((T - (t0 - .3)) / .45)
            if u > 0:
                tr, tip = recorrido(letra2(L, *b), u); pinta(c, tr, 22, (60, 60, 70))
                if u < 1: mano_mama(c, tip, T)
            k = popscale(T, t0 + .1, .3)
            if k > .02: text(ImageDraw.Draw(c), (b[0] + b[2] / 2, b[1] + b[3] + 70), L, int(56 * k), ROJO, stroke=5)
        if T >= tCuatro4 - .2: etiqueta(c, T, tCuatro4 - .2, "4 LETRAS NUEVAS", 540, 420, CREMA, OL, 52)
        return c
    c = bg("bg_cuarto", T, s0, 1.25, 1.3, 3, .5, .6); viñeta(c, 90)
    nino(c, "neutral", 540, 1150, 1.1, T)
    d = ImageDraw.Draw(c); k = popscale(T, tNing4, .35)
    if k > .02:
        d.rounded_rectangle((540 - 300 * k, 560, 540 + 300 * k, 700), 40, fill=ROJO)
        if k > .7: d.text((540, 630), "0 DE 4", font=font(F_BAL, 80), fill=WHITE, anchor="mm")
    return c

def sc_f05(T):
    s0 = S("F05") - .15
    if T < tPico5 - .35:
        c = bg("bg_cuarto", T, s0, 1.2, 1.25, 3, .5, .6); viñeta(c, 90)
        nino(c, "feliz", 540, 1130, 1.1, T, "F05"); return c
    c = bg("bg_mesa", T, s0, 1.1, 1.15, 4)
    pagina(c, "V", 540, 900, 880, -2, crop=(0, 0, 1242, 820))
    k = popscale(T, tPico5 - .1, .4)
    if k > .02: pajaro(c, 760, 1260, .8 * k, T)
    etiqueta(c, T, tPico5 - .35, "LA V", 540, 420, AZ, WHITE, 60)
    return c

def sc_f06(T):
    s0 = S("F06") - .15
    c = bg("bg_mesa", T, s0, 1.12, 1.2, 4)
    papel(c, 540, 980, 760, 560, 2)
    escribe(c, T, [letra2("V", 330, 760, 400, 380, "torcida")], s0 + .25, tTorc6, VERDEC, 28)
    if T >= tTorc6:
        d = ImageDraw.Draw(c); k = popscale(T, tTorc6, .3)
        text(d, (540, 640), "¡TORCIDA!", int(84 * k) + 1, ROJO, stroke=6)
    k = popscale(T, t_("F06", "pájaro") - .1, .4)
    if k > .02: pajaro(c, 800, 1340, .55 * k, T, cansado=True)
    return c

def sc_f07(T):
    s0 = S("F07") - .15
    if T < tNo7 + .5:
        c = bg("bg_mesa", T, s0, 1.12, 1.2, 4)
        f = ease(clamp((T - tNo7 + .2) / .5))
        for side in (-1, 1):   # la hoja se rompe en dos
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); papel(lay, 540, 980, 760, 560, 2 + side * 14 * f)
            pinta(lay, letra2("V", 330, 760, 400, 380, "torcida"), 28, VERDEC)
            m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([(540, 0), (520, 700), (560, 980), (530, 1300), (540, H)] + ([(W, H), (W, 0)] if side > 0 else [(0, H), (0, 0)]), fill=255)
            lay.putalpha(Image.fromarray(np.minimum(np.array(lay)[:, :, 3], np.array(m))))
            c.alpha_composite(lay, (int(side * 160 * f), int(60 * f)))
        return c
    c = bg("bg_cuarto", T, s0, 1.28, 1.34, 3, .5, .62); viñeta(c, 100)
    nino(c, "enojado", 540, 1150, 1.18, T, "F07")
    etiqueta(c, T, tVale7 - .3, "SI NO, NO VALE", 540, 420, ROJO, WHITE, 56)
    return c

def sc_f08(T):
    s0 = S("F08") - .15
    c = bg("bg_mesa", T, s0, 1.06, 1.14, 8)
    papel(c, 540, 1000, 920, 560, -1)
    bx = VIVE_BOX(540, 1000, 200)
    d = ImageDraw.Draw(c)
    if T < tI8 - .3:
        k = popscale(T, s0 + .1, .3); text(d, (540, 650), "OTRA HOJA", int(70 * k) + 1, NAVY, stroke=0)
    escribe(c, T, [letra2("V", *bx[0])], s0 + .2, tOtra8 + .2, ROJOC, 24)
    escribe(c, T, [letra2("I", *bx[1])], tPal8 - .5, tPal8 + .1, ROJOC, 24)
    escribe(c, T, [letra2("V", *bx[2])], tPal8 + .2, tE8 - .1, ROJOC, 24)
    escribe(c, T, [letra2("E", *bx[3], var="falta")], tE8 - .05, tOlv8 - .3, ROJOC, 24)
    if T >= tPal8 - .2 and T < tE8:
        k = popscale(T, tPal8 - .2, .3); text(d, (540, 650), "UN PALITO", int(56 * k) + 1, VERDE, stroke=6)
    if tTres8 - .1 <= T < tOlv8 - .2:
        x0, y0, w0, h0 = bx[3]
        for j, yy in enumerate((0, .5, 1)):
            if T > tTres8 - .1 + j * .25:
                k = popscale(T, tTres8 - .1 + j * .25, .25); x, y = x0 + w0 + 50, y0 + yy * h0
                d.ellipse((x - 30 * k, y - 30 * k, x + 30 * k, y + 30 * k), fill=AZ); text(d, (x, y), str(j + 1), int(40 * k) + 1, WHITE, stroke=0)
    if T >= tOlv8 - .2:
        x0, y0, w0, h0 = bx[3]; k = popscale(T, tOlv8 - .2, .35)
        d.ellipse((x0 + w0 * .5 - 130 * k, y0 + h0 - 90 * k, x0 + w0 * .5 + 130 * k, y0 + h0 + 90 * k), outline=ROJO, width=10)
        text(d, (540, 650), "¡LE FALTA UN BRAZO!", int(70 * k) + 1, ROJO, stroke=6)
    return c

def sc_f09(T):
    s0 = S("F09") - .15
    c = bg("bg_cuarto", T, s0, 1.3, 1.36, 3, .5, .6); viñeta(c, 110)
    nino(c, "triste", 540, 1160, 1.2, T, "F09")
    d = ImageDraw.Draw(c); k = popscale(T, tMal9 - .1, .4)
    if k > .02:
        d.rounded_rectangle((540 - 380 * k, 470, 540 + 380 * k, 640), 60, fill=WHITE, outline=NAVY, width=6)
        d.polygon([(470, 636), (540, 720), (580, 636)], fill=WHITE)
        if k > .7: d.text((540, 555), "¿Y SI NO FUNCIONA?", font=font(F_BAL, 62), fill=NAVY, anchor="mm")
    return c

def sc_f10(T):
    s0 = S("F10") - .15
    if T < tUlt10 - .25:
        c = noche(T, s0, 1.08, 1.12); c.alpha_composite(Image.new("RGBA", (W, H), (10, 10, 40, 90)))
        n = int(clamp((T - s0) / max(.3, tUlt10 - .5 - s0)) * 10) + 1
        d = ImageDraw.Draw(c); rnd = random.Random(7)
        for i in range(min(n, 11)):
            x = 220 + (i % 3) * 320; y = 640 + (i // 3) * 270; r = rnd.uniform(-8, 8)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); papel(lay, x, y, 280, 200, r, sombra=False)
            bxx = VIVE_BOX(x, y, 54)
            for j, (L, b) in enumerate(zip("VIVE", bxx)):
                tr = letra2(L, *b, var=("torcida" if (L == "V" and (i + j) % 3 == 0) else ("falta" if (L == "E" and i % 2 == 0) else None)))
                tr = [[(p[0] + rnd.uniform(-5, 5), p[1] + rnd.uniform(-5, 5)) for p in t] for t in tr]
                pinta(lay, tr, 8, ROJOC)
            c.alpha_composite(lay)
        cnt = min(n, 11)
        if cnt:
            d = ImageDraw.Draw(c); d.rounded_rectangle((360, 1640, 720, 1760), 40, fill=YEL)
            d.text((540, 1700), f"{cnt} DE 12", font=font(F_BAL, 70), fill=NAVY, anchor="mm")
        return c
    c = noche(T, s0, 1.18, 1.22); c.alpha_composite(Image.new("RGBA", (W, H), (10, 10, 40, 60)))
    k = ease(clamp((T - tUlt10 + .25) / .5))
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((90, 640, 990, 1360), fill=(255, 220, 120, int(150 * k)))
    c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(60)))
    papel(c, 540, 1000, 920 * (.6 + .4 * k), 520 * (.6 + .4 * k), -2 + 2 * k)
    vive(c, 540, 1000, 200 * (.6 + .4 * k), mano=False)
    if T >= tPerf10 - .1:
        brillos(c, 540, 1000, 520, T, 10)
        k2 = popscale(T, tPerf10 - .1, .35); text(ImageDraw.Draw(c), (540, 620), "LA NÚMERO 12", int(76 * k2) + 1, YEL, stroke=7)
    return c

def sc_f11(T):
    s0 = S("F11") - .15
    k = ease(clamp((T - s0) / 3))
    c = pasillo(T, 1.05 + .25 * k, .5)
    enfermera(c, 540, 1150 - 60 * k, .62 + .08 * k, T)
    papel(c, 700, 1300, 220, 150, 8, sombra=True); vive(c, 700, 1300, 44, mano=False, ancho=8)
    if T >= tEnf11 - .2: etiqueta(c, T, tEnf11 - .2, "LA ENFERMERA", 540, 420, AZUL_E, WHITE, 50)
    if T >= tEntra11 - .2:
        d = ImageDraw.Draw(c); kk = popscale(T, tEntra11 - .2, .3)
        d.rounded_rectangle((540 - 200 * kk, 480, 540 + 200 * kk, 540), 20, fill=(70, 140, 200))
        if kk > .6: d.text((540, 510), "ENTRA AL CUARTO", font=font(F_BAL, 32), fill=WHITE, anchor="mm")
    return c

def sc_f12(T):
    s0 = S("F12") - .15
    if T < tAgacha12 - .3:
        c = sala_nicu(T, 1.05, (540, 980)); vidrio(c, T, False)
        k = ease(clamp((T - s0) / .8))
        nino(c, "timido", 540, 1180 + 250 * (1 - k), .95, T)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).rectangle((0, 0, W, H), fill=(200, 230, 255, 35)); c.alpha_composite(lay)
        etiqueta(c, T, tVidrio12 - .3, "PEGADO AL VIDRIO", 540, 420, NAVY, WHITE, 50)
        return c
    c = sala_nicu(T, 1.2, (540, 1000)); vidrio(c, T, False)
    k = ease(clamp((T - tAgacha12 + .3) / .7))
    enfermera(c, 270, 1080 + 80 * k, .42, T)
    papel(c, 420, 1220 + 80 * k, 220, 150, -6); vive(c, 420, 1220 + 80 * k, 44, mano=False, ancho=8)
    if T >= tLee12 - .2: etiqueta(c, T, tLee12 - .2, "LEE BAJITO", 540, 420, ROSA, WHITE, 52)
    return c

def sc_f13(T):
    s0 = S("F13") - .15
    c = sala_nicu(T, 1.45, (620, 900)); c.alpha_composite(Image.new("RGBA", (W, H), (255, 200, 210, 40)))
    papel(c, 300, 1250, 320, 210, -6); vive(c, 300, 1250, 64, mano=False, ancho=10)
    d = ImageDraw.Draw(c)
    for i in range(7):
        ph = ((T - s0) * .5 + i / 7) % 1
        corazon(d, 300 + 260 * ph + 60 * math.sin(i * 2 + T), 1120 - ph * 520, 22 * (1 - ph) + 8, (255, 130, 160))
    k = popscale(T, tVive13, .45)
    if k > .02: text(d, (540, 560), "“VIVE”", int(120 * k) + 1, WHITE, "mm", F_ESC, stroke=8)
    return c

def sc_f14(T):
    s0 = S("F14") - .15
    c = sala_nicu(T, 1.0, (540, 980)).filter(ImageFilter.GaussianBlur(8))
    c.alpha_composite(Image.new("RGBA", (W, H), (255, 230, 220, 60)))
    zz = 1 + .15 * ease(clamp((T - s0) / 4))
    mv = ease(clamp((T - tMueve14 + .25) / .3))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); manita(lay, 540, 1020, 1.6, T, mv)
    if zz > 1.001:
        lay = lay.resize((int(W * zz), int(H * zz)), Image.BILINEAR).crop((int((W * zz - W) / 2), int((H * zz - H) / 2), int((W * zz - W) / 2) + W, int((H * zz - H) / 2) + H))
    c.alpha_composite(lay)
    if T >= tMueve14 - .1:
        brillos(c, 540, 820, 360, T, 8, (255, 240, 200))
        etiqueta(c, T, tMueve14 - .1, "SE MOVIÓ", 540, 420, ROSA, WHITE, 60)
    elif T >= tManita14 - .2: etiqueta(c, T, tManita14 - .2, "SU MANITA…", 540, 420, CREMA, OL, 54)
    return c

def sc_f15(T):
    s0 = S("F15") - .15
    c = sala_nicu(T, 1.0, (540, 980)).filter(ImageFilter.GaussianBlur(5)); vidrio(c, T, False)
    nino(c, "feliz", 540, 1140, 1.15, T, "F15")
    if T >= tEsc15 - .3:
        d = ImageDraw.Draw(c); k = popscale(T, tEsc15 - .3, .35)
        text(d, (540, 560), "¡ME ESCUCHÓ!", int(96 * k) + 1, YEL, stroke=8)
        brillos(c, 540, 1000, 480, T, 8)
    return c

def sc_f16(T):
    s0 = S("F16") - .15
    if T < tPitar16 - .45:
        c = sala_nicu(T, 1.2, (700, 800)); vidrio(c, T, False)
        etiqueta(c, T, t_("F16", "segundos") - .2, "2 SEGUNDOS DESPUÉS", 540, 420, NAVY, WHITE, 48)
        return c
    c = sala_alarma(T, 1.0 + .08 * clamp((T - tPitar16) / 2), (600, 900))
    if T >= tEntran16 - .2:
        for j, (x, d0) in enumerate(((220, 0), (540, .18), (860, .36))):
            k = ease(clamp((T - tEntran16 + .2 - d0) / .45))
            if k > 0: doctor(c, x + 700 * (1 - k), 1230 + (j % 2) * 30, .36, T, j)
    etiqueta(c, T, tPitar16 - .45, "¡ALARMA!", 540, 420, ROJO, WHITE, 64)
    return c

def sc_f17(T):
    s0 = S("F17") - .15
    c = sala_alarma(T, 1.0).filter(ImageFilter.GaussianBlur(10)); vidrio(c, T, False)
    nino(c, "llora", 540, 1150, 1.2, T, "F17", lag=True)
    d = ImageDraw.Draw(c); k = popscale(T, tPal17 - .4, .35)
    if k > .02: text(d, (540, 560), "¿FUE MI PALABRA?", int(88 * k) + 1, WHITE, stroke=9)
    return c

def sc_f18(T):
    s0 = S("F18") - .15
    c = pasillo(T, 1.35, .5); c.alpha_composite(Image.new("RGBA", (W, H), (20, 20, 50, 110))); viñeta(c, 120)
    d = ImageDraw.Draw(c)
    for x in (230, 540, 850): d.rounded_rectangle((x - 120, 1380, x + 120, 1440), 20, fill=(90, 120, 160))   # sillas de espera
    nino(c, "triste", 540, 1180, .8, T)
    k = popscale(T, tCor18 - .2, .4)
    if k > .02:
        b = 1 + .08 * math.sin(T * 7)
        corazon(d, 540, 640, 150 * k * b, (255, 70, 100))
    return c

# ---------------------------------------------------------------- final A/B
RAYO = [(600, 0), (560, 520), (612, 560), (522, 1100), (578, 1132), (480, H)]
_FC = {}
def _lado(name):
    if name in _FC: return _FC[name]
    if name == "A":
        A = pasillo(0, 1.2, .5); A.alpha_composite(Image.new("RGBA", (W, H), (30, 24, 70, 170)))
        put(A, "mateo_triste", 270, 1200 + 400 * .8, .8)
    else:
        A = sala_alarma(0); A.alpha_composite(Image.new("RGBA", (W, H), (20, 20, 40, 60)))
        put(A, "mateo_llora", 800, 1200 + 400 * .8, .8)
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
    for cx, L_, t1, t2, t3, col, t0, h in ((270, "A", "LO SACAS\nDE AHÍ", "+ No ve lo peor", "- Se queda con la duda", AZ, tOpA, hiA),
                                           (790, "B", "QUE SE QUEDE\nMIRANDO", "+ No lo apartas", "- Puede ver algo duro", VERDE, tOpB, hiB)):
        k = popscale(T, t0, .35)
        if k > 0: _opcion(d, cx, 430, L_, t1, t2, t3, col, k, 1.06 if h else 1.0)
    return c

SCENES = [(0, sc_gancho)] + [(S(l) - .15, f) for l, f in (("F02", sc_f02), ("F03", sc_f03), ("F04", sc_f04), ("F05", sc_f05), ("F06", sc_f06),
          ("F07", sc_f07), ("F08", sc_f08), ("F09", sc_f09), ("F10", sc_f10), ("F11", sc_f11), ("F12", sc_f12), ("F13", sc_f13),
          ("F14", sc_f14), ("F15", sc_f15), ("F16", sc_f16), ("F17", sc_f17), ("F18", sc_f18))] + [(tFin - .3, sc_final)]
IMPACTS = [tEnf1, tTorc6, tNo7, tPitar16, tPal17]
SUAVES = {S("F13") - .15, S("F14") - .15, S("F15") - .15}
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
