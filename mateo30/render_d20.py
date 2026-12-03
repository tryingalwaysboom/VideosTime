"""Temporada "Mateo: 30 días para no repetir" · DÍA 15 — La mitad (ganó DEJAS QUE TOMÁS AYUDE).
Mundo visual nuevo (pizarra verde, tiza amarilla, rojo de corrección), barra FALTAN X DÍAS + imanes M-A-T-E-O,
subtítulos palabra a palabra y cierre con dos tarjetas de una palabra.
Uso: python3 render_d1.py still 1 5 | scenes [i...] | info"""
import os, sys, math, json, subprocess, random
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_d20"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_d20")
sys.path.insert(0, HERE)
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import ImageOps
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

R.LAY = os.path.join(HERE, "layers"); R.layer.cache_clear(); R.scaled.cache_clear()
TMP = os.path.join(HERE, "tmp_d20"); os.makedirs(TMP, exist_ok=True)
W, H, FPS = R.W, R.H, R.FPS
put, ease, clamp, back, font, mouth, bg = R.put, R.ease, R.clamp, R.back, R.font, R.mouth, R.bg
F_ANTON = R.F_ANTON
MF = os.path.join(HERE, "..", "mateo-pov", "fonts")
F_HAND = os.path.join(MF, "Caveat.ttf"); F_BAL = os.path.join(MF, "Baloo2-ExtraBold.ttf"); F_AND = os.path.join(MF, "Andika-Bold.ttf")
PI_ = math.pi
OL = (29, 22, 48); PIZ = (36, 82, 66); PIZ2 = (25, 60, 48); TIZA = (246, 244, 232); AMA = (255, 212, 84)
ROJO = (226, 72, 59); CREMA = (255, 253, 244); AZUL = (63, 127, 208); MADERA = (176, 122, 72)
DIAS_FALTAN = 20; LETRAS_ON = "MATEO"          # Día 1: ninguna letra dominada

# ---------------------------------------------------------------- tiempos
R.GAP.clear()
BASE = {"L02": .12, "L03": .2, "L04": .2, "L05": .2, "L06": .15, "L07": .12, "L08": .2, "L09": .15, "L10": .15, "L11": .2, "L12": .15, "L13": .25, "L14": .2, "L15": .25}
FLEX = tuple(f"L{i:02d}" for i in range(2, 16))
COLA = .35
R.GAP.update(BASE); _tl, _ = R.timeline(); _fin = _tl["L15"][1] - .1 + COLA
OBJ = max(62.0, float(math.ceil(_fin)))                                                 # segundos enteros, sin relleno (guía, 26 nov)
_extra = (OBJ - COLA) - (_tl["L15"][1] - .1)
for _k in FLEX: R.GAP[_k] = BASE[_k] + _extra / len(FLEX)
R.TL, R.TOTAL = R.timeline()
R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}      # la voz arranca en el fotograma 0
R.TOTAL = OBJ
TL, TOTAL = R.TL, R.TOTAL
S, E, WT = R.S, R.E, R.WT
LINEAS = R.LINEAS
def talk(lid, T): return S(lid) <= T < E(lid)
def u_(T, t0, d): return clamp((T - t0) / d)
def pop(T, t0, d=.3): return back((T - t0) / d) if T >= t0 else 0

def chunks():
    out = []
    for lid, who, tts, cap in LINEAS:
        words = cap.split(); times = R.word_times(lid, words); groups, cur = [], []
        for i, w in enumerate(words):
            cur.append(i)
            if sum(len(words[x].strip("*")) + 1 for x in cur) >= 11 or w.rstrip("*").endswith((".", ",", ":", "?", "!", "…")):
                groups.append(cur); cur = []
        if cur: groups.append(cur)
        for g in groups:
            out.append((times[g[0]][0], times[g[-1]][1], [(words[i].replace("*", "").rstrip(":").upper(), times[i], "*" in words[i]) for i in g], who, lid))
    return out
CH = chunks()

# ---------------------------------------------------------------- texturas y utilidades
_RNG = np.random.default_rng(7)
_NOISE = Image.fromarray((_RNG.random((H, W)) * 90 + 165).astype(np.uint8))

@lru_cache(1)
def pizarra_img():
    a = np.zeros((H, W, 3), np.float32); a[:] = PIZ
    yy, xx = np.mgrid[0:H, 0:W]
    a *= (1 - .22 * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2))[..., None] * 1.06
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    sm = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sm); r = random.Random(4)
    for _ in range(26):   # manchas de borrador
        x, y = r.uniform(0, W), r.uniform(0, H); w, h = r.uniform(200, 520), r.uniform(40, 110)
        d.ellipse((x - w, y - h, x + w, y + h), fill=(255, 255, 255, r.randint(5, 13)))
    im.alpha_composite(sm.filter(ImageFilter.GaussianBlur(40)))
    return im
def pizarra(): return pizarra_img().copy()

def tiza(c, s, cx, cy, size, col=TIZA, rot=0, f=None, alpha=255, anchor="mm", stroke=0, borde=False):
    """Texto de tiza: letra a mano con grano."""
    f = font(f or F_HAND, size)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((cx, cy), s, font=f, fill=col + (255,), anchor=anchor, stroke_width=stroke, stroke_fill=col + (255,))
    m = lay.getchannel("A"); m = Image.composite(_NOISE, Image.new("L", (W, H), 0), m).point(lambda v: min(255, int(v * 1.25 * alpha / 255)))
    lay.putalpha(m)
    if borde:
        b = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(b).text((cx, cy), s, font=f, fill=OL + (255,), anchor=anchor, stroke_width=stroke + 9, stroke_fill=OL + (255,))
        b.alpha_composite(lay); lay = b
    if rot: lay = lay.rotate(rot, center=(cx, cy), resample=Image.BICUBIC)
    c.alpha_composite(lay)

def rotulo(c, s, cx, cy, size, fill=CREMA, fg=OL, rot=0, f=None, pad=22, k=1.0):
    """Etiqueta de cartulina pegada con cinta."""
    if k <= 0: return
    f_ = font(f or F_BAL, size * k); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    tw = d.textlength(s, font=f_); h = size * k * 1.25
    d.rounded_rectangle((cx - tw / 2 - pad, cy - h / 2, cx + tw / 2 + pad, cy + h / 2), 14, fill=fill + (255,), outline=OL + (255,), width=5)
    d.text((cx, cy), s, font=f_, fill=fg + (255,), anchor="mm")
    if rot: lay = lay.rotate(rot, center=(cx, cy), resample=Image.BICUBIC)
    c.alpha_composite(lay)

def lapiz_rojo(c, box, u, w=11, seed=1):
    """Círculo de lápiz rojo de maestra, dibujado a mano."""
    if u <= 0: return
    x0, y0, x1, y1 = box; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    r = random.Random(seed); ph = r.uniform(0, 6); pts = []
    n = int(70 * clamp(u)) + 2
    for k in range(n):
        a = math.radians(-110 + 410 * k / 70); j = 1 + .035 * math.sin(k * .5 + ph) + .0009 * k
        pts.append((cx + rx * j * math.cos(a), cy + ry * j * math.sin(a)))
    d = ImageDraw.Draw(c); d.line(pts, fill=ROJO, width=w, joint="curve")
    for p in (pts[0], pts[-1]): d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=ROJO)

def paste_rot(c, im, cx, cy, s=1.0, rot=0, alpha=1.0):
    if s != 1.0: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def sombra(c, box, rad=24, a=90, dy=14):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = box; d.rounded_rectangle((x0, y0 + dy, x1, y1 + dy), rad, fill=(0, 0, 0, a))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(14)))

def view(im, cx, cy, z):
    w, h = W / z, H / z
    x0 = clamp((cx - w / 2) / max(1, W - w)) * (W - w); y0 = clamp((cy - h / 2) / max(1, H - h)) * (H - h)
    return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h)).convert("RGBA")

def oscurecer(c, col=(10, 14, 40), a=90): c.alpha_composite(Image.new("RGBA", (W, H), col + (int(a),)))

# ---------------------------------------------------------------- personajes
def mateo(c, kind, hx, hy, s, T, lid=None, blink=True):
    """Mateo con la cabeza centrada en (hx, hy). Plano cerrado: cara y pecho."""
    hab = lid is not None and talk(lid, T)
    put(c, f"mateo_{kind}_hab" if hab else f"mateo_{kind}", hx, hy + 498 * s, s)
    if hab: mouth(c, hx, hy + 150 * s, T, True, int(26 * s))
    if blink and kind in ("neutral", "timido", "triste", "susto") and (T % 3.7) < .11: parpadeo(c, hx, hy, s)

def cabeza(c, kind, hx, hy, s, T, lid=None):
    hab = lid is not None and talk(lid, T)
    put(c, f"cab_{kind}_hab" if hab else f"cab_{kind}", hx, hy + 138 * s, s)
    if hab: mouth(c, hx, hy + 150 * s, T, True, int(22 * s))
    if (T % 4.3) < .11: parpadeo(c, hx, hy, s)

def parpadeo(c, hx, hy, s):
    d = ImageDraw.Draw(c)
    for ex in (-75.5, 75.5):
        x, y = hx + ex * s, hy - 22 * s
        d.ellipse((x - 46 * s, y - 44 * s, x + 46 * s, y + 44 * s), fill=(243, 194, 155))
        d.line((x - 34 * s, y + 6 * s, x + 34 * s, y + 6 * s), fill=OL, width=max(3, int(7 * s)))

def maestra(c, hx, hy, s, T, lid=None):
    hab = lid is not None and talk(lid, T)
    put(c, "maestra_hab" if hab else "maestra", hx, hy + 400 * s, s)
    if hab: mouth(c, hx, hy + 112 * s, T, True, int(20 * s))

# ---------------------------------------------------------------- objetos
@lru_cache(1)
def nota_img():
    w, h = 880, 1120; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 18, fill=CREMA + (255,), outline=OL + (255,), width=7)
    d.rectangle((4, 4, w - 5, 150), fill=AZUL + (255,)); d.line((0, 150, w, 150), fill=OL, width=6)
    d.text((w / 2, 78), "PREESCOLAR · AVISO", font=font(F_BAL, 62), fill=CREMA, anchor="mm")
    f = font(F_AND, 54)
    d.text((70, 250), "Para la familia de Mateo:", font=f, fill=OL, anchor="lm")
    d.text((70, 370), "Mateo aún no escribe", font=f, fill=OL, anchor="lm")
    d.text((70, 450), "su nombre.", font=f, fill=OL, anchor="lm")
    d.text((70, 570), "Tiene 30 días. Si no…", font=f, fill=OL, anchor="lm")
    d.text((w / 2, 770), "REPITE", font=font(F_ANTON, 250), fill=ROJO, anchor="mm")
    d.text((70, 980), "Maestra Marta", font=font(F_HAND, 78), fill=AZUL, anchor="lm")
    d.line((60, 1030, 470, 1030), fill=(150, 150, 165), width=4)
    return im
NOTA_REPITE = (-330, 80, 330, 340)     # caja de "REPITE" respecto al centro de la nota (escala 1)

@lru_cache(4)
def sobre_img(texto="MATEO"):
    w, h = 820, 540; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 20, fill=(250, 238, 208, 255), outline=OL + (255,), width=8)
    d.line((6, 8, w / 2, h * .52, w - 6, 8), fill=(206, 186, 140), width=7)
    d.line((6, h - 8, w * .36, h * .42), fill=(222, 204, 160), width=5); d.line((w - 6, h - 8, w * .64, h * .42), fill=(222, 204, 160), width=5)
    d.ellipse((w / 2 - 56, h * .52 - 56, w / 2 + 56, h * .52 + 56), fill=ROJO + (255,), outline=OL + (255,), width=7)   # sello de lacre
    d.text((w / 2, h * .52), "★", font=font("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 60), fill=CREMA, anchor="mm")
    d.rounded_rectangle((w / 2 - 250, h - 190, w / 2 + 250, h - 56), 14, fill=CREMA + (255,), outline=OL + (255,), width=5)
    d.text((w / 2, h - 126), texto, font=font(F_AND, 104), fill=AZUL, anchor="mm")
    return im

@lru_cache(1)
def hoja_img():
    return R.layer("hoja").resize((940, 680), Image.LANCZOS)

def raya_pts(x0, x1, y, amp=16, seed=3, n=60):
    r = random.Random(seed); ph = r.uniform(0, 6)
    return [(x0 + (x1 - x0) * k / n, y + amp * math.sin(k * .42 + ph) + amp * .5 * math.sin(k * 1.13) + (k / n) * 26) for k in range(n + 1)]

def crayon(c, pts, w=20, col=(63, 174, 74)):
    if len(pts) < 2: return
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m); d.line(pts, fill=255, width=int(w), joint="curve")
    for p in (pts[0], pts[-1]): d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=255)
    m = Image.composite(_NOISE, Image.new("L", (W, H), 0), m)
    lay = Image.new("RGBA", (W, H), col + (0,)); lay.putalpha(m); c.alpha_composite(lay)

def mano(c, tip, T, s=.62):
    x, y = tip; jx = 1.6 * math.sin(T * 31); jy = 1.6 * math.cos(T * 27)
    put(c, "mano_crayola", x + 270 * s + jx, y + 78 * s + jy, s)

NOMBRES = ["ANA", "LUIS", "SOFÍA", "DIEGO", "EMMA", "JUAN", "LUCÍA", "BRUNO", "MÍA", "PABLO", "VALE", "IKER", "NORA", None,
           "HUGO", "ELSA", "DANI", "ABRIL", "GAEL", "ZOE", "RENATA", "SAMU"]
PASTEL = [(255, 226, 190), (206, 232, 255), (216, 245, 214), (255, 214, 224), (240, 226, 255), (255, 244, 190)]
TINTAS = [(214, 70, 60), (52, 110, 200), (50, 150, 80), (150, 80, 180), (224, 130, 30)]
def slot(i):
    r_, c_ = divmod(i, 4); n_row = 4 if r_ < 5 else 2
    x = 190 + c_ * 234 if n_row == 4 else 424 + c_ * 234
    return x, 560 + r_ * 178
HUECO = slot(13)

@lru_cache(1)
def pared_img():
    im = Image.new("RGBA", (W, H), (250, 236, 204, 255)); d = ImageDraw.Draw(im)
    for x in range(0, W, 120): d.line((x, 0, x, H), fill=(244, 228, 192), width=3)
    d.rectangle((0, 1700, W, H), fill=(214, 178, 132)); d.line((0, 1700, W, 1700), fill=OL, width=6)
    d.rounded_rectangle((150, 250, 930, 400), 26, fill=AZUL, outline=OL, width=7)
    d.text((W / 2, 322), "NUESTROS NOMBRES", font=font(F_BAL, 76), fill=CREMA, anchor="mm")
    d.rounded_rectangle((60, 440, 1020, 1620), 30, fill=(201, 152, 98), outline=(120, 80, 44), width=14)
    r = random.Random(11)
    for _ in range(900):
        x, y = r.uniform(76, 1004), r.uniform(456, 1604); d.ellipse((x, y, x + 4, y + 4), fill=(186, 138, 86))
    for i, nm in enumerate(NOMBRES):
        x, y = slot(i)
        if nm is None:
            for k in range(0, 204, 34):   # hueco: contorno punteado
                d.line((x - 102 + k, y - 70, x - 102 + k + 20, y - 70), fill=(110, 72, 40), width=6)
                d.line((x - 102 + k, y + 70, x - 102 + k + 20, y + 70), fill=(110, 72, 40), width=6)
            for k in range(0, 140, 34):
                d.line((x - 102, y - 70 + k, x - 102, y - 70 + k + 20), fill=(110, 72, 40), width=6)
                d.line((x + 102, y - 70 + k, x + 102, y - 70 + k + 20), fill=(110, 72, 40), width=6)
            continue
        card = Image.new("RGBA", (204, 140), (0, 0, 0, 0)); dc = ImageDraw.Draw(card)
        dc.rounded_rectangle((0, 0, 203, 139), 12, fill=PASTEL[i % 6] + (255,), outline=OL + (255,), width=5)
        sz = 62 if len(nm) <= 4 else (50 if len(nm) <= 5 else 40)
        dc.text((102, 78), nm, font=font(F_BAL, sz), fill=TINTAS[i % 5], anchor="mm")
        card = card.rotate(r.uniform(-4, 4), resample=Image.BICUBIC, expand=True)
        im.alpha_composite(card, (int(x - card.width / 2), int(y - card.height / 2)))
        d.ellipse((x - 12, y - 78, x + 12, y - 54), fill=ROJO, outline=OL, width=4)
    return im

@lru_cache(1)
def refri_img():
    im = Image.new("RGBA", (W, H), (236, 214, 178, 255)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((70, 120, 1010, 2100), 60, fill=(238, 242, 246), outline=OL, width=9)
    d.rounded_rectangle((110, 160, 970, 2100), 40, fill=(248, 250, 252))
    d.rounded_rectangle((120, 700, 160, 1180), 20, fill=(176, 184, 196), outline=OL, width=6)
    # hoja de Tomás: cinco letras perfectas
    a = Image.new("RGBA", (520, 400), (0, 0, 0, 0)); da = ImageDraw.Draw(a)
    da.rounded_rectangle((0, 0, 519, 399), 10, fill=CREMA + (255,), outline=OL + (255,), width=6)
    for k in range(3): da.line((30, 150 + k * 90, 490, 150 + k * 90), fill=(170, 200, 232), width=4)
    for k, ch in enumerate("TOMÁS"):
        da.text((72 + k * 94, 212), ch, font=font(F_BAL, 150), fill=TINTAS[k % 5], anchor="mm")
    da.text((440, 60), "★", font=font("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 76), fill=(240, 180, 30), anchor="mm")
    da.text((40, 352), "¡Muy bien!", font=font(F_HAND, 54), fill=ROJO, anchor="lm")
    a = a.rotate(-4, resample=Image.BICUBIC, expand=True); im.alpha_composite(a, (250, 430))
    d.ellipse((480, 420, 540, 480), fill=AMA, outline=OL, width=5)
    # hoja de Mateo: una raya
    b = Image.new("RGBA", (W, H), (0, 0, 0, 0)); db = ImageDraw.Draw(b)
    db.rounded_rectangle((330, 1010, 850, 1410), 10, fill=CREMA + (255,), outline=OL + (255,), width=6)
    for k in range(3): db.line((360, 1160 + k * 90, 820, 1160 + k * 90), fill=(170, 200, 232), width=4)
    crayon(b, raya_pts(380, 800, 1230, 14, 3), 18)
    b = b.rotate(5, center=(590, 1210), resample=Image.BICUBIC); im.alpha_composite(b)
    d.ellipse((560, 990, 620, 1050), fill=(80, 170, 110), outline=OL, width=5)
    return im
# ================================================================ DÍA 2
R.scaled = lru_cache(12)(R.scaled.__wrapped__)   # los zooms animados no deben llenar la memoria de capas escaladas
def WI(lid, i):
    cap = [x for x in LINEAS if x[0] == lid][0][3].split(); return R.word_times(lid, cap)[i][0]
DJ = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; PB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
VERDE = (63, 174, 74); AZULC = (52, 110, 200); PIEL = (243, 194, 155)

# ---------------------------------------------------------------- barra fija (píldora): días + letras M-A-T-E-O + "o repite el curso"
def _barra_img(n, on):
    K = 3; w, h = 650, 108; im = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    k = lambda v: tuple(int(x * K) for x in v); F = lambda p, s: font(p, s * K)
    d.rounded_rectangle(k((0, 0, 650, 108)), 54 * K, fill=(22, 28, 46, 238), outline=(255, 255, 255, 70), width=2 * K)
    d.ellipse(k((8, 8, 100, 100)), fill=ROJO + (255,)); d.text(k((54, 62)), str(n), font=F(F_ANTON, 46), fill=CREMA, anchor="mm"); d.text(k((54, 26)), "DÍA", font=F(PB, 15), fill=CREMA, anchor="mm")
    d.text(k((118, 25)), "APRENDE A ESCRIBIR SU NOMBRE", font=F(PB, 15), fill=(255, 255, 255, 200), anchor="lm")
    for i, ch in enumerate("MATEO"):
        x = 118 + i * 56; ok = ch in on
        d.rounded_rectangle(k((x, 42, x + 48, 92)), 12 * K, fill=IMAN[i] + (255,) if ok else (44, 51, 72, 255), outline=None if ok else (120, 128, 152, 255), width=2 * K)
        d.text(k((x + 24, 68)), ch, font=F(F_BAL, 38), fill=(255, 255, 255, 255) if ok else (128, 136, 160, 255), anchor="mm")
    d.line(k((416, 26, 416, 82)), fill=(255, 255, 255, 60), width=2 * K)
    d.text(k((526, 42)), "falta 1", font=F(F_HAND, 40), fill=(255, 209, 71), anchor="mm"); d.text(k((526, 74)), "episodio", font=F(F_HAND, 40), fill=(255, 209, 71), anchor="mm")
    w, h = int(w * 1.2), int(h * 1.2); im = im.resize((w, h), Image.LANCZOS); pad = 24; o = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    a = Image.new("L", o.size, 0); a.paste(im.split()[3].point(lambda v: v * 70 // 255), (pad, pad + 7)); a = a.filter(ImageFilter.GaussianBlur(9))
    o.paste((0, 0, 0, 255), (0, 0), a); o.alpha_composite(im, (pad, pad)); return o
IMAN = [(226, 72, 59), (245, 166, 35), (60, 160, 90), (63, 127, 208), (150, 90, 200)]
BARRA = _barra_img(DIAS_FALTAN, LETRAS_ON)
T_HUD = S("L02") - .1
def draw_hud(c, T):
    if T < T_HUD: return
    y = int(122 - 320 * (1 - ease((T - T_HUD) / .35)))
    if y >= 0: c.alpha_composite(BARRA, (10, y))
    elif -y < BARRA.height: c.alpha_composite(BARRA, (10, 0), (0, -y, BARRA.width, BARRA.height))

# ---------------------------------------------------------------- subtítulos palabra a palabra
T_FINAL = 1e9
def draw_caption(c, T):
    fin = T >= T_FINAL; cy, cx, maxw = (1110, 478, 800) if fin else (1372, 540, 900)
    for idx, (t0, t1, g, who, lid) in enumerate(CH):
        nxt0 = CH[idx + 1][0] if idx + 1 < len(CH) else 1e9
        if not (t0 - .04 <= T < t1 + .3) or T >= nxt0 - .04: continue
        d = ImageDraw.Draw(c); size = 104
        f = font(F_ANTON, size); sp = d.textlength(" ", font=f)
        widths = [d.textlength(p, font=f) for p, _, _ in g]; total = sum(widths) + sp * (len(g) - 1)
        if total > maxw:
            size = int(size * maxw / total); f = font(F_ANTON, size); sp = d.textlength(" ", font=f)
            widths = [d.textlength(p, font=f) for p, _, _ in g]; total = sum(widths) + sp * (len(g) - 1)
        x = cx - total / 2
        for (p, (ws, we), star), wd in zip(g, widths):
            if T >= ws - .04:
                k = .8 + .2 * back((T - ws + .04) / .13)
                d.text((x + wd / 2, cy), p, font=font(F_ANTON, size * k), fill=AMA if star else TIZA, anchor="mm", stroke_width=11, stroke_fill=(12, 16, 22))
            x += wd + sp
        return

# ---------------------------------------------------------------- utilidades del Día 2
def tomas(c, kind, hx, hy, s, T, lid=None):
    hab = lid is not None and talk(lid, T)
    put(c, "tomas_feliz_hab" if hab else f"tomas_{kind}", hx, hy + 498 * s, s)
    if hab: mouth(c, hx, hy + 150 * s, T, True, int(26 * s))

def manos(c, cx, cy, sep, r=56):
    d = ImageDraw.Draw(c)
    for sx in (-1, 1): d.ellipse((cx + sx * sep - r, cy - r, cx + sx * sep + r, cy + r), fill=PIEL, outline=OL, width=6)

LIB = os.path.join(HERE, "libro"); PM = (30, 30, 1212, 1010)
@lru_cache(4)
def _pag(name, box, w):
    im = Image.open(os.path.join(LIB, name)).convert("RGB").crop(box); return im.resize((w, int(w * im.height / im.width)), Image.LANCZOS)
def pagM(c, s, fx, fy, cx=540, cy=900):
    """Hoja real de la letra M (mitad de arriba) con el punto (fx, fy) de la página en (cx, cy). Devuelve la transformación página→pantalla."""
    w = int(round((PM[2] - PM[0]) * s / 2)) * 2; im = _pag("p022.png", PM, w); s = w / (PM[2] - PM[0])
    x0, y0 = cx - (fx - PM[0]) * s, cy - (fy - PM[1]) * s
    sombra(c, (x0, y0, x0 + im.width, y0 + im.height), 12, 110, 16); c.paste(im, (int(x0), int(y0)))
    return lambda p: (x0 + (p[0] - PM[0]) * s, y0 + (p[1] - PM[1]) * s), s

def _poli(pts, n=9, seed=1, j=2.2):
    r = random.Random(seed); out = []
    for (a, b) in zip(pts, pts[1:]):
        for k in range(n): out.append((a[0] + (b[0] - a[0]) * k / n + r.uniform(-j, j), a[1] + (b[1] - a[1]) * k / n + r.uniform(-j, j)))
    out.append(pts[-1]); return out
W_PTS = _poli([(204, 662), (220, 727), (237, 678), (254, 729), (272, 660)], 9, 4, 1.4)                      # sobre la 1.ª M punteada… al revés
M_STK = [_poli([(301, 722), (301, 666)], 9, 5, .8), _poli([(301, 666), (328, 704)], 9, 6, .8), _poli([(328, 704), (355, 666)], 9, 7, .8), _poli([(355, 666), (355, 722)], 9, 8, .8)]
M_PTS = [p for s_ in M_STK for p in s_]                                                                       # 2.ª M punteada, siguiendo los puntos
MP3_PTS = _poli([(392, 722), (392, 666), (418, 704), (445, 666), (445, 722)], 9, 11, 1.0)                     # 3.ª M punteada
ML_PTS = _poli([(494, 727), (497, 661), (528, 708), (559, 659), (563, 729)], 9, 12, 1.6)                      # ya sin puntos
M3_PTS = _poli([(606, 727), (609, 663), (632, 706), (655, 664), (678, 706), (701, 661), (705, 728)], 9, 9, 1.6)   # sin puntos… con tres montañas
def parcial(pts, u): return pts[:max(2, int(1 + (len(pts) - 1) * clamp(u)))] if u > 0 else []
def cray(c, tr, s, pts, col=VERDE, w=6.5):
    if len(pts) >= 2: crayon(c, [tr(p) for p in pts], max(6, w * s), col)

@lru_cache(None)
def hoja_mateo(n=2):
    """Recorte de su hoja (renglones de la M) con lo que lleva escrito."""
    box = (70, 540, 760, 770); im = Image.open(os.path.join(LIB, "p022.png")).convert("RGBA").crop(box); d = ImageDraw.Draw(im)
    for pts in ([W_PTS, M_PTS, MP3_PTS, ML_PTS, M3_PTS][:2 if n == 2 else 5]): d.line([(x - box[0], y - box[1]) for x, y in pts], fill=VERDE + (255,), width=7, joint="curve")
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(214, 190, 150, 255), width=5); return im

@lru_cache(1)
def hoja_tomas():
    im = hoja_img().copy(); d = ImageDraw.Draw(im); d.text((470, 330), "TOMÁS", font=font(F_AND, 190), fill=AZULC + (255,), anchor="mm"); return im

def icono_tarjeta(d, ix, iy, k, icono):
    if icono == "secreto":
        d.arc((ix - 62 * k, iy - 122 * k, ix + 62 * k, iy + 10 * k), 180, 360, fill=OL, width=max(4, int(22 * k)))
        d.rounded_rectangle((ix - 96 * k, iy - 50 * k, ix + 96 * k, iy + 96 * k), 22 * k, fill=AMA, outline=OL, width=max(3, int(7 * k)))
        d.ellipse((ix - 20 * k, iy - 4 * k, ix + 20 * k, iy + 36 * k), fill=OL); d.rectangle((ix - 8 * k, iy + 20 * k, ix + 8 * k, iy + 62 * k), fill=OL)
    elif icono == "comparar":   # dos hojas, una junto a la otra, y un ojo que va de una a otra
        for sx, col, t in ((-1, VERDE, "M"), (1, AZULC, "T")):
            x = ix + sx * 74 * k; d.rounded_rectangle((x - 58 * k, iy - 84 * k, x + 58 * k, iy + 70 * k), 10 * k, fill=CREMA, outline=OL, width=max(3, int(6 * k)))
            d.text((x, iy - 12 * k), t, font=font(F_AND, 96 * k), fill=col, anchor="mm")
        d.polygon([(ix - 26 * k, iy + 100 * k), (ix, iy + 84 * k), (ix, iy + 116 * k)], fill=OL); d.polygon([(ix + 26 * k, iy + 100 * k), (ix, iy + 84 * k), (ix, iy + 116 * k)], fill=OL)
    elif icono == "premio":     # paleta de dulce
        d.line((ix, iy + 10 * k, ix, iy + 124 * k), fill=OL, width=max(4, int(22 * k))); d.line((ix, iy + 10 * k, ix, iy + 120 * k), fill=CREMA, width=max(2, int(10 * k)))
        d.ellipse((ix - 88 * k, iy - 110 * k, ix + 88 * k, iy + 66 * k), fill=ROJO, outline=OL, width=max(3, int(8 * k)))
        d.arc((ix - 56 * k, iy - 78 * k, ix + 56 * k, iy + 34 * k), 200, 80, fill=CREMA, width=max(3, int(16 * k))); d.arc((ix - 24 * k, iy - 46 * k, ix + 24 * k, iy + 2 * k), 20, 260, fill=CREMA, width=max(3, int(12 * k)))
    elif icono == "sinpremio":  # el mismo dulce, tachado
        icono_tarjeta(d, ix, iy, k * .86, "premio"); d.ellipse((ix - 118 * k, iy - 124 * k, ix + 118 * k, iy + 112 * k), outline=OL, width=max(4, int(18 * k)))
        d.line((ix - 80 * k, iy - 88 * k, ix + 80 * k, iy + 76 * k), fill=OL, width=max(4, int(18 * k)))
    else:                       # corazón: a su ritmo
        r = 58 * k
        d.ellipse((ix - 2 * r, iy - 1.5 * r, ix, iy + .5 * r), fill=ROJO, outline=OL, width=max(3, int(7 * k))); d.ellipse((ix, iy - 1.5 * r, ix + 2 * r, iy + .5 * r), fill=ROJO, outline=OL, width=max(3, int(7 * k)))
        d.polygon([(ix - 1.86 * r, iy - .1 * r), (ix + 1.86 * r, iy - .1 * r), (ix, iy + 1.9 * r)], fill=ROJO)
        d.line([(ix - 1.86 * r, iy - .05 * r), (ix, iy + 1.9 * r), (ix + 1.86 * r, iy - .05 * r)], fill=OL, width=max(3, int(7 * k)), joint="curve")
        d.ellipse((ix - 1.5 * r, iy - 1.1 * r, ix - .9 * r, iy - .5 * r), fill=(255, 170, 160))
def tarjeta(lay, cx, cy, k, palabra, col, icono, rot, sub="¿MAÑANA?"):
    if k <= 0: return
    w, h = 400 * k, 560 * k; t = Image.new("RGBA", (int(w) + 8, int(h) + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.rounded_rectangle((0, 0, w, h), 34 * k, fill=CREMA + (255,), outline=OL + (255,), width=max(4, int(9 * k)))
    d.rounded_rectangle((22 * k, 22 * k, w - 22 * k, h * .6), 22 * k, fill=col + (255,))
    icono_tarjeta(d, w / 2, h * .32, k, icono)
    size = 92
    while d.textlength(palabra, font=font(F_ANTON, size * k)) > w - 44 * k: size -= 4
    d.text((w / 2, h * .74), palabra, font=font(F_ANTON, size * k), fill=OL, anchor="mm")
    d.text((w / 2, h * .9), sub, font=font(F_BAL, 40 * k), fill=(120, 120, 135), anchor="mm")
    t = t.rotate(rot, resample=Image.BICUBIC, expand=True); lay.alpha_composite(t, (int(cx - t.width / 2), int(cy - t.height / 2)))

def dos_lineas(c, cx, y, l1, l2, rot, k=1.0):
    if k <= 0: return
    lay = Image.new("RGBA", c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); f = font(F_BAL, 40 * k)
    w = max(d.textlength(l1, font=f), d.textlength(l2, font=f)) + 44 * k
    d.rounded_rectangle((cx - w / 2, y - 58 * k, cx + w / 2, y + 58 * k), 18, fill=CREMA + (255,), outline=OL + (255,), width=5)
    d.text((cx, y - 24 * k), l1, font=f, fill=OL, anchor="mm"); d.text((cx, y + 24 * k), l2, font=f, fill=OL, anchor="mm")
    c.alpha_composite(lay.rotate(rot, center=(cx, y), resample=Image.BICUBIC))

def chispas(c, cx, cy, T, t0, n=7, R_=300, seed=2):
    r = random.Random(seed)
    for i in range(n):
        a = r.uniform(0, 6.28); rr = R_ * r.uniform(.55, 1); k = pop(T, t0 + i * .06, .25)
        if k > 0: tiza(c, "✦", cx + rr * math.cos(a), cy + rr * math.sin(a) * .7, (60 + 50 * r.random()) * k * (1 + .15 * math.sin(T * 9 + i)), AMA, 0, f=DJ, stroke=2)

def mano(c, tip, T, s=.62, capa="mano_crayola"):
    x, y = tip; put(c, capa, x + 745.5 * s + 1.4 * math.sin(T * 31), y + 75 * s + 1.4 * math.cos(T * 27), s)

SC = []
def esc(t0, suave=False):
    def deco(fn): SC.append((t0, fn, suave)); return fn
    return deco
def _mesa(T, t0, zoom=1.0): return bg("bg_mesa", T, t0, 1.15 * zoom, 1.2 * zoom, 4, .45, .5)

# ================================================================ ESCENAS DEL DÍA 3 (un plano cada ~2 s)
HAR = (252, 250, 244); MAD2 = (150, 100, 56); NAR = (238, 124, 40); MORA = (150, 110, 200)

@lru_cache(None)
def _coment(i, w=730):
    """Comentario real del vídeo anterior (captura), recortado a su contenido, con esquinas redondas."""
    im = Image.open(os.path.join(HERE, "coment_d4", f"c{i}.jpg")).convert("RGB"); g = im.convert("L").point(lambda v: 255 if v < 244 else 0); bb = g.getbbox()
    im = im.crop((max(0, bb[0] - 26), max(0, bb[1] - 22), min(im.width, bb[2] + 26), min(im.height, bb[3] + 22))); full = Image.new("RGB", (1080, im.height), (255, 255, 255)); full.paste(im, (0, 0))
    full = full.resize((w, int(w * full.height / 1080)), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", full.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, full.width - 1, full.height - 1), 26, fill=255); full.putalpha(m); return full

def harina(c, T, t0, cx=500, cy=900, rx=430, ry=330, k=1.0):
    """Mancha de harina sobre la mesa (borde suave)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = random.Random(7)
    for i in range(26):
        a = i / 26 * 2 * PI_; rr = r.uniform(.82, 1.06) * k
        d.ellipse((cx + rx * rr * math.cos(a) - 120, cy + ry * rr * math.sin(a) - 120, cx + rx * rr * math.cos(a) + 120, cy + ry * rr * math.sin(a) + 120), fill=HAR + (255,))
    d.ellipse((cx - rx * k, cy - ry * k, cx + rx * k, cy + ry * k), fill=HAR + (255,))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.paste((90, 60, 30, 90), (0, 0), lay.split()[3]); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), (0, 10))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))

def surco(c, pts, w=46):
    """Lo que el dedo deja al pasar por la harina: se ve la madera."""
    if len(pts) < 2: return
    d = ImageDraw.Draw(c); d.line(pts, fill=MAD2, width=int(w), joint="curve")
    for p in (pts[0], pts[-1]): d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=MAD2)
    d.line([(x - 5, y - 6) for x, y in pts], fill=(232, 226, 212), width=5, joint="curve")

def dedo(c, tip, T, s=1.0):
    x, y = tip[0] + 2 * math.sin(T * 30), tip[1] + 2 * math.cos(T * 26); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon([(x + 150 * s, y + 250 * s), (x + 520 * s, y + 900 * s), (x + 900 * s, y + 700 * s), (x + 330 * s, y + 130 * s)], fill=(63, 127, 208, 255)); d.line([(x + 150 * s, y + 250 * s), (x + 520 * s, y + 900 * s)], fill=OL, width=7); d.line([(x + 330 * s, y + 130 * s), (x + 900 * s, y + 700 * s)], fill=OL, width=7)
    d.ellipse((x + 110 * s, y + 90 * s, x + 370 * s, y + 330 * s), fill=PIEL, outline=OL, width=7)
    d.line([(x + 14 * s, y + 14 * s), (x + 190 * s, y + 170 * s)], fill=OL, width=int(74 * s)); d.line([(x + 14 * s, y + 14 * s), (x + 190 * s, y + 170 * s)], fill=PIEL, width=int(60 * s))
    d.ellipse((x - 16 * s, y - 16 * s, x + 44 * s, y + 44 * s), fill=PIEL, outline=OL, width=6)
    c.alpha_composite(lay)

def letraM(x, y, w, h, seed, humps=2, j=5):
    P = [(x, y + h), (x + 4, y), (x + w / 2, y + h * .62), (x + w - 4, y - 4), (x + w, y + h)]
    return _poli(P, 8, seed, j)
HM = [letraM(120, 640, 250, 300, 21), letraM(470, 610, 240, 290, 22), letraM(150, 1010, 230, 250, 23), letraM(520, 1000, 200, 220, 24)]   # la mamá cuenta tres… y hay cuatro

def bolsa(c, cx, cy, s, rot):
    t = Image.new("RGBA", (420, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.polygon([(40, 120), (380, 120), (400, 540), (20, 540)], fill=(240, 226, 196)); d.line([(40, 120), (380, 120), (400, 540), (20, 540), (40, 120)], fill=OL, width=8)
    d.polygon([(40, 120), (90, 30), (330, 30), (380, 120)], fill=(226, 208, 172)); d.line([(40, 120), (90, 30), (330, 30), (380, 120)], fill=OL, width=8)
    d.rounded_rectangle((80, 230, 340, 400), 18, fill=ROJO, outline=OL, width=6); d.text((210, 314), "HARINA", font=font(F_ANTON, 62), fill=CREMA, anchor="mm")
    paste_rot(c, t, cx, cy, s, rot)

def brazos(c, hx, hy, s):
    """Brazos cruzados sobre el pecho."""
    d = ImageDraw.Draw(c); y = hy + 470 * s
    for sx in (-1, 1):
        ex, ey = hx - sx * 150 * s, y + 70 * s * (1 if sx < 0 else .2)
        d.line([(hx + sx * 250 * s, y - 40 * s), (ex, ey)], fill=OL, width=int(128 * s)); d.line([(hx + sx * 250 * s, y - 40 * s), (ex, ey)], fill=(63, 127, 208), width=int(112 * s))
        d.ellipse((ex - 58 * s, ey - 58 * s, ex + 58 * s, ey + 58 * s), fill=PIEL, outline=OL, width=6)

def manchas(c, hx, hy, s):
    d = ImageDraw.Draw(c)
    for dx, dy, r in ((-150, 120, 34), (120, 60, 26), (10, 20, 22), (170, 150, 20)): d.ellipse((hx + dx * s - r * s, hy + dy * s - r * s, hx + dx * s + r * s, hy + dy * s + r * s), fill=HAR)

def volando(c, x, y, rot, s=.6):
    d = ImageDraw.Draw(c)
    for i in range(3): d.line((x + 90 + i * 50, y - 60 + i * 44, x + 250 + i * 50, y - 130 + i * 44), fill=TIZA, width=9)
    put(c, "crayola", x, y, s, rot=rot)

BATA_ = (63, 127, 208); CREMA_ = (255, 253, 244)
def _ang(T):
    """Ángulos (brazo, antebrazo) del lanzamiento: se echa atrás y latiga hacia delante."""
    if T < .16: u = ease(T / .16); return -40 - 12 * u, -80 - 18 * u
    u = clamp((T - .16) / .13); u = 1 - (1 - u) ** 3; r = 5 * math.exp(-(T - .29) * 9) * math.cos((T - .29) * 26) if T > .29 else 0
    return -52 + 66 * u + r, -98 + 96 * u + r * 1.6
def brazo_tira(c, ox, oy, a1, a2, s, con_crayola):
    """Brazo que lanza, dibujado a 2x para que el borde salga limpio. Devuelve la posición de la mano."""
    K = 2; lay = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    P = lambda x, y: (x * K, y * K); w = 100 * s
    ex, ey = ox + 150 * s * math.cos(math.radians(a1)), oy + 150 * s * math.sin(math.radians(a1))
    ux, uy = math.cos(math.radians(a2)), math.sin(math.radians(a2)); L = 150 * s
    hx, hy = ex + L * ux, ey + L * uy; mx, my = hx + 36 * s * ux, hy + 36 * s * uy
    def seg(a, b, col, ww, cap=True):
        d.line(P(*a) + P(*b), fill=col, width=int(ww * K))
        if cap:
            for q in (a, b): d.ellipse((q[0] * K - ww * K / 2, q[1] * K - ww * K / 2, q[0] * K + ww * K / 2, q[1] * K + ww * K / 2), fill=col)
    for a, b in (((ox, oy), (ex, ey)), ((ex, ey), (hx, hy))): seg(a, b, OL, w + 14 * s)
    d.ellipse((mx * K - 53 * s * K, my * K - 51 * s * K, mx * K + 53 * s * K, my * K + 51 * s * K), fill=OL)
    for a, b in (((ox, oy), (ex, ey)), ((ex, ey), (hx, hy))): seg(a, b, BATA_, w)
    q0 = (hx - 62 * s * ux, hy - 62 * s * uy); seg(q0, (hx, hy), OL, w + 14 * s, False); seg((q0[0] + 6 * s * ux, q0[1] + 6 * s * uy), (hx - 6 * s * ux, hy - 6 * s * uy), CREMA_, w, False)
    d.ellipse((mx * K - 46 * s * K, my * K - 44 * s * K, mx * K + 46 * s * K, my * K + 44 * s * K), fill=PIEL)
    c.alpha_composite(lay.resize((W, H), Image.LANCZOS))
    if con_crayola: put(c, con_crayola if isinstance(con_crayola, str) else "crayola", mx + 30 * s * ux, my + 30 * s * uy, .62, rot=-a2)
    return mx, my

# ================================================================ ESCENAS DEL DÍA 4 — La M en el sofá (un plano cada ~2 s)
NEGRO = (24, 22, 30); VERDE_C = (86, 176, 110)

@lru_cache(8)
def fondo2(name): return R.layer(name)
def vista(name, cx, cy, z):
    """Encuadre de un fondo (capa 2x) centrado en (cx, cy) con zoom z. Devuelve la imagen y la transformación fondo→pantalla."""
    im = fondo2(name); w, h = 2 * W / z, 2 * H / z
    x0 = min(max(cx * 2 - w / 2, 0), 2 * W - w); y0 = min(max(cy * 2 - h / 2, 0), 2 * H - h)
    c = im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h)).convert("RGBA")
    return c, (lambda p: ((p[0] - x0 / 2) * z, (p[1] - y0 / 2) * z))
def trazo(c, pts, w, col=NEGRO):
    """Trazo de marcador (borde limpio: se dibuja a 2x)."""
    if len(pts) < 2: return
    K = 2; m = Image.new("L", (W * K, H * K), 0); d = ImageDraw.Draw(m); q = [(x * K, y * K) for x, y in pts]
    d.line(q, fill=255, width=int(w * K), joint="curve")
    for p in q[::3] + [q[-1]]: d.ellipse((p[0] - w * K / 2, p[1] - w * K / 2, p[0] + w * K / 2, p[1] + w * K / 2), fill=255)
    lay = Image.new("RGBA", (W, H), col + (255,)); lay.putalpha(m.resize((W, H), Image.LANCZOS)); c.alpha_composite(lay)

# la M del sofá (coordenadas del fondo bg_sala): sube, baja, sube, baja
MS = [_poli([(400, 1030), (398, 800)], 10, 41, 1.6), _poli([(398, 800), (540, 962)], 10, 42, 1.6), _poli([(540, 962), (682, 800)], 10, 43, 1.6), _poli([(682, 800), (684, 1030)], 10, 44, 1.6)]
MS_ALL = [p for s_ in MS for p in s_]
def sofa(cx, cy, z, u=1.0):
    c, tr = vista("bg_sala", cx, cy, z); pts = parcial(MS_ALL, u)
    if pts: trazo(c, [tr(p) for p in pts], 26 * z)
    return c, tr
def borroso(c, r=14, a=70):
    c = c.filter(ImageFilter.GaussianBlur(r)); oscurecer(c, (20, 18, 40), a); return c
def dulce_ico(c, x, y, s, tachado=0.0, rot=-12):
    put(c, "dulce", x, y, s, rot=rot)
    if tachado > 0:
        d = ImageDraw.Draw(c); r = 150 * s; u = clamp(tachado)
        d.line((x - r, y - r, x - r + 2 * r * u, y - r + 2 * r * u), fill=ROJO, width=int(26 * s) + 6)
        if u > .5: d.line((x + r, y - r, x + r - 2 * r * (u - .5) * 2, y - r + 2 * r * (u - .5) * 2), fill=ROJO, width=int(26 * s) + 6)

_ico3 = icono_tarjeta
def icono_tarjeta(d, ix, iy, k, icono):
    if icono == "castigo":      # el marcador, prohibido
        d.rounded_rectangle((ix - 96 * k, iy - 24 * k, ix + 40 * k, iy + 24 * k), 10 * k, fill=NEGRO, outline=OL, width=max(3, int(6 * k)))
        d.polygon([(ix + 40 * k, iy - 18 * k), (ix + 98 * k, iy), (ix + 40 * k, iy + 18 * k)], fill=(70, 66, 86), outline=OL)
        d.ellipse((ix - 118 * k, iy - 118 * k, ix + 118 * k, iy + 118 * k), outline=CREMA, width=max(4, int(20 * k)))
        d.line((ix - 82 * k, iy - 82 * k, ix + 82 * k, iy + 82 * k), fill=CREMA, width=max(4, int(20 * k)))
    elif icono == "celebrar":   # estrella con su M
        P = [(ix + (118 if i % 2 == 0 else 52) * k * math.sin(i * PI_ / 5), iy - (118 if i % 2 == 0 else 52) * k * math.cos(i * PI_ / 5)) for i in range(10)]
        d.polygon(P, fill=AMA, outline=OL); d.line(P + [P[0]], fill=OL, width=max(3, int(8 * k)), joint="curve")
        d.text((ix, iy + 4 * k), "M", font=font(F_AND, 96 * k), fill=OL, anchor="mm")
    else: _ico3(d, ix, iy, k, icono)

AB = (270, 270, 816, 1356)      # hueco de la puerta en bg_puerta
def puerta(T, cx, cy, z, abierta=1.0, papa=0.0, px=560):
    """La puerta de entrada: se abre (abierta 0→1) y papá aparece a contraluz con su sombra larga."""
    c, tr = vista("bg_puerta", cx, cy, z); d = ImageDraw.Draw(c)
    if abierta < .5:       # puerta cerrada: la hoja abierta del fondo no se ve
        a, b = tr((822, 180)), tr((1080, 1352)); d.rectangle((a[0], a[1], b[0], b[1]), fill=c.getpixel((int(tr((60, 300))[0]) if tr((60, 300))[0] > 0 else 4, int(tr((60, 300))[1]))))
    if papa > 0:
        s = .64 * z; fx, fy = tr((px, AB[3] - 6)); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).polygon([(fx - 150 * z, fy), (fx + 150 * z, fy), (fx - 80 * z, fy + 900 * z), (fx - 620 * z, fy + 900 * z)], fill=(20, 16, 40, int(120 * papa)))
        c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10))); put(c, "papa_silueta", fx, fy - 810 * s + 14 * (1 - papa), s, alpha=clamp(papa))
    if abierta < 1:
        a, b = tr((AB[0], AB[1])), tr((AB[0] + (AB[2] - AB[0]) * (1 - abierta), AB[3]))
        if b[0] - a[0] > 4:
            d = ImageDraw.Draw(c); d.rectangle((a[0], a[1], b[0], b[1]), fill=(176, 106, 52), outline=OL, width=7)
            d.rectangle((a[0] + 40 * z, a[1] + 60 * z, b[0] - 40 * z, a[1] + 480 * z), outline=(140, 82, 40), width=7) if b[0] - a[0] > 120 * z else None
            kx, ky = b[0] - 46 * z, (a[1] + b[1]) / 2 + 30 * z; d.ellipse((kx - 22 * z, ky - 22 * z, kx + 22 * z, ky + 22 * z), fill=AMA, outline=OL, width=5)
    return c

# ================================================================ ESCENAS DEL DÍA 5 — «Solo sabe una letra» (ganó CASTIGO). Fórmula de los virales:
# tú eres la mamá, vuelve Rex, un momento de ternura, el truco de la M paso a paso y un «¿Qué harías tú?» con pro y contra.
NEGRO = (24, 22, 30); VERDE_C = (86, 176, 110); REXV = (108, 196, 106); REXO = (46, 120, 62); NOCHE = (14, 18, 52)
SUB = "↑"; BAJ = "↓"

@lru_cache(None)
def hojaM(blancos=True, nombre=True, seed=61):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.alpha_composite(hoja_img(), (70, 600)); d = ImageDraw.Draw(lay)
    if nombre: d.text((130, 668), "Mi nombre:", font=font(F_AND, 46), fill=(120, 120, 140), anchor="lm")
    crayon(lay, letraM(170, 800, 240, 290, seed, j=4), 26, VERDE)
    if blancos:
        for k in range(4): d.line((480 + k * 118, 1092, 480 + k * 118 + 84, 1092), fill=(150, 150, 168), width=9)
    return lay.crop((60, 590, 1020, 1290))

def hoja_en(c, cx, cy, s=1.0, rot=0, blancos=True, sombra_=True):
    im = hojaM(blancos)
    if sombra_: sombra(c, (cx - 470 * s, cy - 340 * s, cx + 470 * s, cy + 340 * s), 8, 100, 16)
    paste_rot(c, im, cx, cy, s, rot)

def lagrimas(c, x, y, T, n=3, s=1.0):
    d = ImageDraw.Draw(c)
    for i in range(n):
        u = ((T * 1.3 + i / n) % 1); yy = y + 260 * s * u; xx = x + (i - 1) * 150 * s + 10 * math.sin(T * 5 + i); r = 15 * s * (1 - .4 * u)
        d.polygon([(xx, yy - 2.2 * r), (xx - r, yy), (xx + r, yy)], fill=(120, 190, 240)); d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(120, 190, 240), outline=(60, 120, 190), width=3)

def nino_sil(c, x, y, s, T, ph=0.0, col=(40, 46, 86), risa=True):
    """Compañero de clase a contraluz, riéndose (sin cara reconocible: el que importa es Mateo)."""
    y = y - 22 * s * abs(math.sin(T * 9 + ph)); d = ImageDraw.Draw(c); r = 118 * s
    d.rounded_rectangle((x - 170 * s, y + 90 * s, x + 170 * s, y + 700 * s), int(90 * s), fill=col)
    d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    d.pieslice((x - 40 * s, y - 168 * s, x + 80 * s, y - 60 * s), 180, 330, fill=col)
    if risa:
        for sx in (-1, 1): d.arc((x + sx * 48 * s - 26 * s, y - 34 * s, x + sx * 48 * s + 26 * s, y + 14 * s), 200, 340, fill=CREMA, width=max(3, int(8 * s)))
        d.chord((x - 52 * s, y + 4 * s, x + 52 * s, y + 84 * s), 0, 180, fill=CREMA)

def jaja(c, T, t0, pts, col=AMA):
    for i, (x, y, sz, rot) in enumerate(pts):
        k = pop(T, t0 + i * .12, .2)
        if k > 0: tiza(c, "JA", x + 6 * math.sin(T * 14 + i), y + 6 * math.cos(T * 11 + i), sz * k, col, rot, f=F_BAL, stroke=3, borde=True)

def brazo_mama(c, hx, hy, s, u=1.0):
    """Tu brazo (el de mamá) entra por la derecha y se apoya en su hombro."""
    K = 2; lay = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ex, ey = hx + 190 * s + 700 * (1 - u), hy + 330 * s; ox, oy = W + 160, ey + 260
    d.line((ox * K, oy * K, ex * K, ey * K), fill=OL, width=int(150 * s * K)); d.line((ox * K, oy * K, ex * K, ey * K), fill=(226, 120, 140), width=int(134 * s * K))
    d.ellipse(((ex - 80 * s) * K, (ey - 70 * s) * K, (ex + 70 * s) * K, (ey + 70 * s) * K), fill=PIEL, outline=OL, width=7 * K)
    c.alpha_composite(lay.resize((W, H), Image.LANCZOS))

def corazon(c, x, y, r, col=ROJO):
    if r <= 1: return
    K = 2; lay = Image.new("RGBA", (int(r * 5) * K, int(r * 5) * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); ix, iy = lay.width / 2, lay.height / 2; r2 = r * K
    d.ellipse((ix - 2 * r2, iy - 1.5 * r2, ix, iy + .5 * r2), fill=col, outline=OL, width=max(3, int(r2 * .12))); d.ellipse((ix, iy - 1.5 * r2, ix + 2 * r2, iy + .5 * r2), fill=col, outline=OL, width=max(3, int(r2 * .12)))
    d.polygon([(ix - 1.86 * r2, iy - .1 * r2), (ix + 1.86 * r2, iy - .1 * r2), (ix, iy + 1.9 * r2)], fill=col)
    d.line([(ix - 1.86 * r2, iy - .05 * r2), (ix, iy + 1.9 * r2), (ix + 1.86 * r2, iy - .05 * r2)], fill=OL, width=max(3, int(r2 * .12)), joint="curve")
    lay = lay.resize((lay.width // K, lay.height // K), Image.LANCZOS); c.alpha_composite(lay, (int(x - lay.width / 2), int(y - lay.height / 2)))

def corazones(c, cx, cy, T, t0, n=5, seed=3):
    r = random.Random(seed)
    for i in range(n):
        ph = r.uniform(0, 1); dx = r.uniform(-260, 260); u = ((T - t0) * .45 + ph) % 1
        if T - t0 < ph * .6: continue
        corazon(c, cx + dx + 20 * math.sin(T * 3 + i), cy - 420 * u, 26 * math.sin(PI_ * u) + 2)

@lru_cache(4)
def luz_img(cx, cy, rad, a):
    yy, xx = np.mgrid[0:H, 0:W]; dd = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / rad; al = np.clip(dd, 0, 1) ** 1.6 * a
    im = np.zeros((H, W, 4), np.uint8); im[..., 0], im[..., 1], im[..., 2] = NOCHE; im[..., 3] = al.astype(np.uint8); return Image.fromarray(im, "RGBA")
def noche(c, cx=540, cy=900, rad=900, a=200):
    c.alpha_composite(Image.new("RGBA", (W, H), (255, 190, 90, 18))); c.alpha_composite(luz_img(cx, cy, rad, a))

def huella(c, x, y, s, col=REXO, rot=0):
    lay = Image.new("RGBA", (int(220 * s), int(220 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); m = lay.width / 2
    d.ellipse((m - 52 * s, m - 14 * s, m + 52 * s, m + 78 * s), fill=col)
    for dx, dy in ((-62, -40), (0, -72), (62, -40)): d.ellipse((m + dx * s - 24 * s, m + dy * s - 28 * s, m + dx * s + 24 * s, m + dy * s + 28 * s), fill=col)
    if rot: lay = lay.rotate(rot, resample=Image.BICUBIC)
    c.alpha_composite(lay, (int(x - m), int(y - m)))

def pata(c, x, y, s, rot=0):
    """La patita de Rex."""
    lay = Image.new("RGBA", (int(420 * s), int(420 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); m = lay.width / 2
    d.line((m + 40 * s, m, m + 205 * s, m - 40 * s), fill=OL, width=int(128 * s)); d.line((m + 40 * s, m, m + 205 * s, m - 40 * s), fill=REXV, width=int(112 * s))
    d.ellipse((m - 100 * s, m - 82 * s, m + 84 * s, m + 82 * s), fill=REXV, outline=OL, width=max(4, int(8 * s)))
    for dy in (-46, 0, 46): d.ellipse((m - 128 * s, m + dy * s - 20 * s, m - 80 * s, m + dy * s + 20 * s), fill=CREMA, outline=OL, width=max(3, int(5 * s)))
    if rot: lay = lay.rotate(rot, resample=Image.BICUBIC)
    c.alpha_composite(lay, (int(x - m), int(y - m)))

BK = 1.55      # Bruno es más grande que Mateo
def bruno_(c, kind, hx, hy, s, T, lid=None):
    """Bruno: personaje propio (bruno_art.py) — grandote, rubio de punta, curita, le falta un diente, suéter morado de rayas. Cara y voz fijas."""
    hab = lid is not None and talk(lid, T)
    if hab: kind = "rie" if int(T * 9) % 2 == 0 else "rie2"
    put(c, f"bruno_{kind}", hx, hy + 498 * s * BK, s * BK)

def hoja_blanca(c, T, t0, dy=0):
    sombra(c, (110, 600 + dy, 970, 1250 + dy), 8, 110, 18); d = ImageDraw.Draw(c); d.rectangle((110, 600 + dy, 970, 1250 + dy), fill=CREMA, outline=(214, 190, 150), width=7)

def rex(c, x, y, s, T, rot=0): put(c, "dino", x, y + 4 * math.sin(T * 2.4), s, rot=rot)
def suelo(T, t0, cx=540, cy=1500, z=1.5):
    c, tr = vista("bg_cuarto", cx, cy, z); return c, tr

def hoja_blanca_mini(c, cx, cy, s, rot):
    n = Image.new("RGBA", (880, 660), (0, 0, 0, 0)); d = ImageDraw.Draw(n); d.rectangle((4, 4, 875, 655), fill=CREMA + (255,), outline=(214, 190, 150, 255), width=8); paste_rot(c, n, cx, cy, s, rot)

_ico4 = icono_tarjeta
def icono_tarjeta(d, ix, iy, k, icono):
    if icono == "hablar":       # dos globos de diálogo
        d.rounded_rectangle((ix - 120 * k, iy - 110 * k, ix + 50 * k, iy + 10 * k), 30 * k, fill=CREMA, outline=OL, width=max(3, int(7 * k)))
        d.polygon([(ix - 80 * k, iy + 6 * k), (ix - 96 * k, iy + 56 * k), (ix - 30 * k, iy + 6 * k)], fill=CREMA, outline=OL)
        for q in (-78, -36, 6): d.ellipse((ix + q * k - 11 * k, iy - 61 * k, ix + q * k + 11 * k, iy - 39 * k), fill=OL)
        d.rounded_rectangle((ix - 30 * k, iy - 10 * k, ix + 124 * k, iy + 96 * k), 28 * k, fill=AMA, outline=OL, width=max(3, int(7 * k)))
        d.polygon([(ix + 80 * k, iy + 92 * k), (ix + 104 * k, iy + 134 * k), (ix + 40 * k, iy + 92 * k)], fill=AMA, outline=OL)
    elif icono == "solo":       # escudo con estrella: se defiende él
        P = [(ix - 100 * k, iy - 110 * k), (ix + 100 * k, iy - 110 * k), (ix + 100 * k, iy + 10 * k), (ix, iy + 124 * k), (ix - 100 * k, iy + 10 * k)]
        d.polygon(P, fill=AMA, outline=OL); d.line(P + [P[0]], fill=OL, width=max(3, int(8 * k)), joint="curve")
        S_ = [(ix + (70 if i % 2 == 0 else 30) * k * math.sin(i * PI_ / 5), iy - 14 * k - (70 if i % 2 == 0 else 30) * k * math.cos(i * PI_ / 5)) for i in range(10)]
        d.polygon(S_, fill=CREMA, outline=OL)
    else: _ico4(d, ix, iy, k, icono)

def pro_contra(c, cx, y, pro, contra, k1, k2, rot=0):
    for txt, yy, col, sg, k in ((pro, y, VERDE_C, "+", k1), (contra, y + 80, ROJO, "–", k2)):
        if k <= 0: continue
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); f = font(F_BAL, 38 * k); w = d.textlength(txt, font=f) + 86 * k; x0 = cx - w / 2
        d.rounded_rectangle((x0, yy - 35 * k, x0 + w, yy + 35 * k), 16, fill=CREMA + (255,), outline=OL + (255,), width=5)
        d.ellipse((x0 + 8 * k, yy - 26 * k, x0 + 60 * k, yy + 26 * k), fill=col + (255,)); d.text((x0 + 34 * k, yy - 3 * k), sg, font=font(F_BAL, 50 * k), fill=CREMA, anchor="mm")
        d.text((x0 + 70 * k, yy), txt, font=f, fill=OL, anchor="lm"); c.alpha_composite(lay.rotate(rot, center=(cx, yy), resample=Image.BICUBIC))

# ================================================================ ESCENAS DEL DÍA 6 — «La abuela tampoco sabía» (ganó MAESTRA)
# Aprendido del Día 5: gancho de 3 s sin resumen, Rex antes del segundo 35, «mándaselo» dicho en voz en el momento tierno.
AK = 1.6      # la abuela es adulta: más grande que Mateo
def abuela(c, kind, hx, hy, s, T, lid=None):
    """La abuela Pilar: personaje propio (abuela_art.py). Cara y voz fijas para toda la temporada."""
    if lid is not None and talk(lid, T): kind = "habla" if int(T * 9) % 2 == 0 else "habla2"
    put(c, f"abuela_{kind}", hx, hy + 498 * s * AK + 3 * math.sin(T * 2.2), s * AK)

def globo(c, cx, cy, w, h, lineas, k=1.0, cola=(0, 1), rot=-3, sz=92):
    if k <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    d.rounded_rectangle((x0, y0, x1, y1), 56, fill=CREMA + (255,), outline=OL + (255,), width=8); tx = cx + cola[0] * w * .3
    d.polygon([(tx - 50, y1 - 8), (tx + cola[0] * 60, y1 + 110), (tx + 50, y1 - 8)], fill=CREMA + (255,)); d.line([(tx - 50, y1 - 2), (tx + cola[0] * 60, y1 + 110), (tx + 50, y1 - 2)], fill=OL + (255,), width=8)
    n = len(lineas)
    for i, (txt, col) in enumerate(lineas): d.text((cx, cy + (i - (n - 1) / 2) * sz * 1.15), txt, font=font(F_BAL, sz), fill=col, anchor="mm")
    lay = lay.rotate(rot, center=(cx, cy), resample=Image.BICUBIC)
    if k != 1:
        k = max(.05, k); sm = lay.resize((int(W * k), int(H * k)), Image.LANCZOS); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.alpha_composite(sm, (max(0, int(cx - cx * k)), max(0, int(cy - cy * k)))) if k <= 1 else lay.alpha_composite(sm.crop((int(cx * k - cx), int(cy * k - cy), int(cx * k - cx) + W, int(cy * k - cy) + H)))
    c.alpha_composite(lay)

@lru_cache(1)
def nota_rex():
    """La nota de Rex del Día 5, ya escrita (la que Mateo guarda como su secreto)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); put(lay, "nota", 540, 800, .9); r = random.Random(9)
    for txt, y in (("Hola, Mateo.", 470), ("Soy Rex.", 630), ("Yo no sé hacer la M.", 790), ("¿Me enseñas?", 950)):
        x = 230; t = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
        for ch in txt:
            sz = 92 + r.uniform(-9, 9); f = font(F_HAND, sz); d.text((x, y + r.uniform(-9, 9)), ch, font=f, fill=REXO + (255,), anchor="lm", stroke_width=2, stroke_fill=REXO + (255,)); x += d.textlength(ch, font=f) + r.uniform(0, 5) + (26 if ch == " " else 0)
        lay.alpha_composite(t)
    huella(lay, 760, 1130, 1.0, REXO, -14)
    return lay.crop((int(540 - 432), int(800 - 522), int(540 + 432), int(800 + 522)))

@lru_cache(4)
def hoja_M_mateo(k=1.0):
    """La hoja de M que Mateo le deja a Rex."""
    n = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(n); d.rectangle((110, 600, 970, 1250), fill=CREMA + (255,), outline=(214, 190, 150, 255), width=7)
    for i in range(3): crayon(n, letraM(190 + i * 250, 740, 190, 300, 30 + i, j=6), 24, VERDE)
    return n.crop((100, 590, 980, 1260))

def avion(c, x, y, s, rot=0):
    lay = Image.new("RGBA", (int(300 * s), int(300 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); m = lay.width / 2
    P = [(m - 120 * s, m - 20 * s), (m + 130 * s, m - 100 * s), (m + 20 * s, m + 120 * s), (m - 10 * s, m + 30 * s)]
    d.polygon(P, fill=CREMA, outline=OL); d.line(P + [P[0]], fill=OL, width=max(4, int(9 * s)), joint="curve"); d.line((m - 10 * s, m + 30 * s, m + 130 * s, m - 100 * s), fill=OL, width=max(4, int(8 * s)))
    c.alpha_composite(lay.rotate(rot, resample=Image.BICUBIC), (int(x - m), int(y - m)))

# ================================================================ ESCENAS DEL DÍA 7 — «Primera victoria» (ganó ABUELA)
# Para ti frío: gancho con pregunta abierta (M perfecta + llanto), sin resumen ni nombres; Rex y «mándale esto» hacia el segundo 35.
def Mperf(x, y, w, h, seed, j=1.2):
    return _poli([(x, y + h), (x, y), (x + w / 2, y + h * .62), (x + w, y), (x + w, y + h)], 12, seed, j)
def estrella(c, x, y, r, col=AMA, rot=0):
    if r <= 2: return
    K = 2; lay = Image.new("RGBA", (int(r * 2.6) * K, int(r * 2.6) * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); m = lay.width / 2
    P = [(m + (r if i % 2 == 0 else r * .45) * K * math.sin(i * PI_ / 5 + rot), m - (r if i % 2 == 0 else r * .45) * K * math.cos(i * PI_ / 5 + rot)) for i in range(10)]
    d.polygon(P, fill=col); d.line(P + [P[0]], fill=OL, width=max(4, int(r * .14)), joint="curve")
    lay = lay.resize((lay.width // K, lay.height // K), Image.LANCZOS); c.alpha_composite(lay, (int(x - lay.width / 2), int(y - lay.height / 2)))
def hojita(c, x0, y0, x1, y1):
    sombra(c, (x0, y0, x1, y1), 8, 110, 18); ImageDraw.Draw(c).rectangle((x0, y0, x1, y1), fill=CREMA, outline=(214, 190, 150), width=7)
def noche7(c, cx=540, cy=900, rad=1000, a=190): noche(c, cx, cy, rad, a)

# ================================================================ ESCENAS DEL DÍA 8 — «Pone mamá» (ganó SEGUIMOS)
# Estructura del vídeo de 1M: pelea de casa en 3 s · mamá inventa el buzón de Rex · el juego se repite · pasan los días (8 → 11)
# · «él solo agarra el crayón» · la maestra lo confirma · golpe final de Mateo y corte directo a un dilema moral. Sin pedir compartir.
CAJA = (184, 132, 84); CAJA_C = (214, 166, 112); CAJA_S = (150, 104, 62)
def caja(c, cx, cy, s=1.0, ranura=1.0, rex=1.0, dino=1.0, brillo=0.0):
    """El buzón de Rex: una caja de zapatos con una ranura y «REX» escrito con crayón."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); w, h, p = 290 * s, 170 * s, 110 * s
    sombra(c, (cx - w, cy + h - 30 * s, cx + w + p * .6, cy + h + 30 * s), 10, 110, 22)
    d.polygon([(cx + w, cy - h), (cx + w + p, cy - h - p * .55), (cx + w + p, cy + h - p * .55), (cx + w, cy + h)], fill=CAJA_S, outline=OL)
    d.polygon([(cx - w, cy - h), (cx - w + p, cy - h - p * .55), (cx + w + p, cy - h - p * .55), (cx + w, cy - h)], fill=CAJA_C, outline=OL)
    d.rectangle((cx - w, cy - h, cx + w, cy + h), fill=CAJA, outline=OL, width=max(4, int(8 * s)))
    for P in ([(cx + w, cy - h), (cx + w + p, cy - h - p * .55), (cx + w + p, cy + h - p * .55), (cx + w, cy + h)], [(cx - w, cy - h), (cx - w + p, cy - h - p * .55), (cx + w + p, cy - h - p * .55), (cx + w, cy - h)]):
        d.line(P + [P[0]], fill=OL, width=max(4, int(8 * s)), joint="curve")
    if ranura > 0:
        rw = 150 * s * clamp(ranura); rx, ry = cx + p * .5, cy - h - p * .275
        d.polygon([(rx - rw, ry + 12 * s), (rx - rw + 22 * s, ry - 12 * s), (rx + rw + 22 * s, ry - 12 * s), (rx + rw, ry + 12 * s)], fill=(50, 34, 26))
    n = int(clamp(rex) * 3 + .001)
    if n > 0: d.text((cx - 60 * s, cy - 6 * s), "REX"[:n], font=font(F_HAND, 230 * s), fill=VERDE, anchor="mm", stroke_width=max(2, int(4 * s)), stroke_fill=VERDE)
    c.alpha_composite(lay)
    if dino > 0: put(c, "dino", cx + 195 * s, cy + 70 * s, .2 * s * clamp(dino))
    if brillo > 0: chispas(c, cx, cy, brillo, 0, 6, int(330 * s), 61)
def ranura_xy(cx, cy, s=1.0): return cx + 110 * s * .5 + 10 * s, cy - 170 * s - 110 * s * .275

def sobre(c, x, y, s, rot=0, corazon_=True):
    lay = Image.new("RGBA", (int(360 * s), int(260 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); w, h = lay.width, lay.height
    d.rounded_rectangle((6, 6, w - 6, h - 6), int(14 * s), fill=(255, 253, 244), outline=OL, width=max(4, int(7 * s)))
    d.line([(8, 10), (w / 2, h * .58), (w - 8, 10)], fill=OL, width=max(3, int(6 * s)), joint="curve")
    if corazon_: r = 20 * s; d.ellipse((w / 2 - 2 * r, h * .58 - r, w / 2, h * .58 + r), fill=ROJO); d.ellipse((w / 2, h * .58 - r, w / 2 + 2 * r, h * .58 + r), fill=ROJO); d.polygon([(w / 2 - 1.86 * r, h * .58 + .3 * r), (w / 2 + 1.86 * r, h * .58 + .3 * r), (w / 2, h * .58 + 2.2 * r)], fill=ROJO)
    paste_rot(c, lay, x, y, 1.0, rot)

NX, NY, NS = 540, 800, .9
def nota_base(c, dy=0):
    sombra(c, (NX - 470 * NS, NY - 570 * NS + dy, NX + 470 * NS, NY + 570 * NS + dy), 10, 120, 20); put(c, "nota", NX, NY + dy, NS)
def mk_carta(lid, filas, seed, rojas=("M.", "A?")):
    r = random.Random(seed); out = []; cap = [x for x in LINEAS if x[0] == lid][0][3].split(); wt = R.word_times(lid, cap); d = ImageDraw.Draw(Image.new("L", (8, 8)))
    for txt, idx, y in filas:
        x = 230
        for w, wi in zip(txt.split(" "), idx):
            a, b = wt[wi]; a -= .12; b = max(b - .1, a + .12)
            for j, ch in enumerate(w):
                sz = 100 + r.uniform(-9, 9); wd = d.textlength(ch, font=font(F_HAND, sz))
                out.append((ch, x + wd / 2, y + r.uniform(-9, 9), r.uniform(-11, 11), sz, a + (b - a) * j / max(1, len(w)), w in rojas and ch in "MA")); x += wd + r.uniform(0, 5)
            x += 28
    return out
@lru_cache(None)
def _letra8(ch, sz, rot, col):
    t = Image.new("RGBA", (int(sz * 1.6), int(sz * 1.8)), (0, 0, 0, 0)); ImageDraw.Draw(t).text((t.width / 2, t.height / 2), ch, font=font(F_HAND, sz), fill=col + (255,), anchor="mm", stroke_width=2, stroke_fill=col + (255,))
    return t.rotate(rot, resample=Image.BICUBIC)
def carta(c, CT, T, t_hue, todo=False):
    tip = None
    for ch, x, y, rot, sz, t, roja in CT:
        if todo or T >= t:
            im = _letra8(ch, int(sz), round(rot), ROJO if roja else REXO); c.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
            if not todo and T < t + .14: tip = (x + 14, y + 26)
    if todo or T >= t_hue: huella(c, 760, 1110, 1.0 * (1 if todo else pop(T, t_hue, .25)), REXO, -14)
    return tip

# barra con los días que pasan dentro del vídeo (Día 8 → 11) y la A que se enciende al final
DIA_T = []          # (instante, días que faltan, letras encendidas) — se rellena más abajo
_BARRAS = {}
def draw_hud(c, T):
    if T < T_HUD: return
    n, on = DIAS_FALTAN, LETRAS_ON
    for t, nn, oo in DIA_T:
        if T >= t: n, on = nn, oo
    if (n, on) not in _BARRAS: _BARRAS[(n, on)] = _barra_img(n, on)
    B = _BARRAS[(n, on)]; y = int(122 - 320 * (1 - ease((T - T_HUD) / .35)))
    if y >= 0: c.alpha_composite(B, (10, y))
    elif -y < B.height: c.alpha_composite(B, (10, 0), (0, -y, B.width, B.height))
def dia(c, T, t, n):
    k = pop(T, t, .22)
    if k > 0 and T < t + 1.6: rotulo(c, f"DÍA {n}", 860, 330, 64, AMA, OL, 4, k=k)

# ================================================================ ESCENAS DEL DÍA 9 — «Papá no está de acuerdo» (ganó AÚN NO)
GRIS9 = (206, 204, 196)
def _rot9(pts, c0, ang): return [(c0[0] + (x - c0[0]) * math.cos(ang) - (y - c0[1]) * math.sin(ang), c0[1] + (x - c0[0]) * math.sin(ang) + (y - c0[1]) * math.cos(ang)) for x, y in pts]
def _letra9(i, ch, seed):
    x = 190 + i * 235; y = 920
    if ch == "M": return [letraM(x - 92, y - 112, 184, 228, seed, j=4)]
    return [_poli([(x - 84, y + 116), (x - 2, y - 116), (x + 84, y + 116)], 9, seed, 3.5), _poli([(x - 50, y + 42), (x + 50, y + 42)], 6, seed + 1, 3)]
L9 = [_letra9(0, "M", 31), _letra9(1, "A", 32), _letra9(2, "M", 33), _letra9(3, "A", 34)]
TORC9 = [_rot9(letraM(660 - 96, 920 - 112, 196, 232, 41, j=9), (660, 930), -.36)]
TIL9 = _poli([(876, 776), (948, 712)], 6, 51, 2)
def trazos9(c, strokes, u, col=VERDE, w=30, alpha=1.0):
    """Dibuja la letra trazo a trazo, como la escribe un niño con crayola; devuelve dónde va la punta."""
    if u <= 0: return None
    n = sum(len(st) for st in strokes); m = max(2, int(1 + (n - 1) * clamp(u))); tip = None
    dst = c if alpha >= 1 else Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for st in strokes:
        q = min(len(st), m); m -= q
        if q >= 2: crayon(dst, st[:q], w, col); tip = st[q - 1]
        if m <= 0: break
    if alpha < 1: dst.putalpha(dst.getchannel("A").point(lambda v: int(v * alpha))); c.alpha_composite(dst)
    return tip
def hoja9(c, prog, tilde=0.0, ghost=True, pulse=None, T=0.0):
    """La hoja con M-A-M-A escritas a crayola: prog = cuánto lleva de cada letra (0..1). Las que faltan, en fantasma."""
    if isinstance(prog, int): prog = [1.0 if i < prog else 0.0 for i in range(4)]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); hojita(lay, 60, 640, 1020, 1210); tip = None
    for i in range(4):
        if ghost and prog[i] < 1: trazos9(lay, L9[i], 1, GRIS9, 12)
        t_ = trazos9(lay, L9[i], prog[i])
        if 0 < prog[i] < 1: tip = t_
    if tilde > 0:
        t_ = trazos9(lay, [TIL9], tilde, VERDE, 26)
        if tilde < 1: tip = t_
    c.alpha_composite(lay); return tip
@lru_cache(8)
def hoja9_img(n_on, tilde):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); hoja9(lay, n_on, tilde, False); return lay.crop((40, 620, 1040, 1232))

def sombrero(c, hx, hy, k=1.0):
    if k <= 0: return
    d = ImageDraw.Draw(c); a = 64 * k
    d.polygon([(hx - a, hy + a * .55), (hx, hy - a * .85), (hx + a, hy + a * .55)], fill=AMA); d.line([(hx - a, hy + a * .55), (hx, hy - a * .85), (hx + a, hy + a * .55), (hx - a, hy + a * .55)], fill=OL, width=7, joint="curve")
    d.rounded_rectangle((hx - a * 1.35, hy + a * .48, hx + a * 1.35, hy + a * .8), 9, fill=AMA, outline=OL, width=6)

def intento(c, n, donde, k1, k2, col=AMA):
    if k1 > 0: rotulo(c, n + " INTENTO", 470, 390, 88, col, OL, -3, k=k1)
    if k2 > 0: rotulo(c, donde, 620, 520, 58, CREMA, OL, 3, k=k2)
def burbuja(c, x0, y, txt, k, col=CREMA, fg=OL, size=64):
    if k <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); f = font(F_BAL, size * k); w = d.textlength(txt, font=f) + 70 * k; h = size * k * 1.7
    d.rounded_rectangle((x0, y - h / 2, x0 + w, y + h / 2), int(h * .42), fill=col + (255,), outline=OL + (255,), width=6); d.polygon([(x0 + 8, y + h * .2), (x0 - 34, y + h * .55), (x0 + 40, y + h * .46)], fill=col + (255,))
    d.text((x0 + 35 * k, y), txt, font=f, fill=fg + (255,), anchor="lm"); c.alpha_composite(lay)
@lru_cache(4)
def mini10(ok):
    im = Image.new("RGBA", (200, 200), (248, 250, 252, 255)); d = ImageDraw.Draw(im); G = VERDE + (255,)
    for i, x in enumerate((30, 72, 114, 156)):
        if i % 2 == 0: d.line([(x - 16, 140), (x - 15, 76), (x, 112), (x + 15, 76), (x + 16, 140)], fill=G, width=8, joint="curve")
        else: d.line([(x - 15, 140), (x, 74), (x + 15, 140)], fill=G, width=8, joint="curve"); d.line((x - 9, 118, x + 9, 118), fill=G, width=7)
    if ok: d.line((158, 62, 176, 40), fill=G, width=8)
    d.rectangle((0, 0, 199, 199), outline=OL, width=7); return im
def cuadricula(c, T, t0, n, t_x=None, verde=None):
    for i in range(n):
        x = 165 + (i % 4) * 250; y = 720 + (i // 4) * 222; k = pop(T, t0 + .08 + i * .075, .2); sc = .98
        if n == 13: x = 140 + (i % 5 + (1 if i >= 10 else 0)) * 200; y = 720 + (i // 5) * 205; sc = .8
        if k <= 0: continue
        ok = verde is not None and i == n - 1
        paste_rot(c, mini10(ok), x, y, (sc if not ok else sc * 1.12) * k, (-4, 3, -2, 5)[i % 4])
        if ok and T >= verde:
            kk = pop(T, verde, .22); d = ImageDraw.Draw(c); d.ellipse((x + 50 - 44 * kk, y - 80 - 44 * kk, x + 50 + 44 * kk, y - 80 + 44 * kk), fill=VERDE_C, outline=OL, width=6); d.line([(x + 30, y - 80), (x + 46, y - 62), (x + 74, y - 98)], fill=CREMA, width=int(11 * kk) + 1, joint="curve")
        elif t_x is not None and T >= t_x + i * .04:
            kk = pop(T, t_x + i * .04, .15); d = ImageDraw.Draw(c); r = 34 * kk; xx, yy = x + 62, y - 62
            d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=ROJO, outline=OL, width=5); d.line((xx - r * .45, yy - r * .45, xx + r * .45, yy + r * .45), fill=CREMA, width=8); d.line((xx - r * .45, yy + r * .45, xx + r * .45, yy - r * .45), fill=CREMA, width=8)
# ================================================================ ESCENAS DEL DÍA 11 — «La T» (ganó LE CORRIGES CADA VEZ)
# La M y la A salen siempre bien; la que falla es la letra nueva. Todo se traza con la mano, palito a palito.
LY = 960; MX11, AX11, TX11 = 250, 500, 750
# ================================================================ ESCENAS DEL DÍA 11 — «La T» (ganó LE CORRIGES CADA VEZ)
# La M y la A salen siempre bien; la que falla es la letra nueva. Todo se traza con la mano, palito a palito.
LY = 960; MX11, AX11, TX11 = 250, 500, 750
def _A11(cx, cy, w, h, seed): return [_poli([(cx - w / 2, cy + h / 2), (cx, cy - h / 2), (cx + w / 2, cy + h / 2)], 9, seed, 3.2), _poli([(cx - w * .3, cy + h * .14), (cx + w * .3, cy + h * .14)], 6, seed + 1, 2.6)]
MA11 = [letraM(MX11 - 90, LY - 135, 180, 270, 41, j=3.5)] + _A11(AX11, LY, 176, 270, 42)
def T11(ang=0.0, dy=0.0, cx=TX11):
    """La T: un poste y su techo. ang = inclinación del conjunto (pivota en el pie); dy = cuánto se ha resbalado el techo."""
    pie = (cx, LY + 135); po = _poli([(cx, LY - 122), (cx, LY + 135)], 7, 43, 2.4); te = _poli([(cx - 98, LY - 135 + dy), (cx + 98, LY - 135 + dy)], 6, 44, 2.4)
    return [_rot9(po, pie, ang), _rot9(te, pie, ang)]
@lru_cache(1)
def hoja11():
    im = Image.new("RGBA", (W, H), (214, 170, 116, 255)); d = ImageDraw.Draw(im); r = random.Random(7)
    for i in range(26): y = r.randint(0, H); d.line((0, y, W, y + r.randint(-20, 20)), fill=(204, 158, 104), width=r.randint(3, 7))
    d.rounded_rectangle((84, 618, 1004, 1318), 18, fill=(60, 40, 30, 90)); d.rounded_rectangle((70, 600, 990, 1300), 18, fill=(252, 251, 246), outline=OL, width=7)
    for y in range(700, 1290, 98): d.line((80, y, 980, y), fill=(190, 214, 236), width=4)
    d.line((150, 606, 150, 1294), fill=(236, 150, 150), width=4); return im
def base11(c, T, t_u=None, ang=0.0, dy=0.0, mano_=True, cx=TX11):
    """La hoja con MA (siempre bien) y la T en el estado que toque: t_u = (avance del poste, avance del techo)."""
    trazos9(c, MA11, 1, VERDE, 26); tip = None
    if t_u:
        st = T11(ang, dy, cx)
        for s_, u in zip(st, t_u):
            t_ = trazos9(c, [s_], u, VERDE, 26)
            if 0 < u < 1: tip = t_
    if tip and mano_: mano(c, tip, T, .62, "mano_crayola")
@lru_cache(2)
def hoja_img11(con_t):
    c = hoja11().copy(); base11(c, 0, (1, 1) if con_t else None, mano_=False)
    im = c.crop((70, 720, 990, 1190)); ImageDraw.Draw(im).rectangle((0, 0, im.width - 1, im.height - 1), outline=OL, width=8); return im
def mal11(c, T, t, x, y):
    k = pop(T, t, .18)
    if k <= 0: return
    d = ImageDraw.Draw(c); r = 34 * k
    d.ellipse((x - r, y - r, x + r, y + r), fill=ROJO, outline=OL, width=5); d.line((x - r * .45, y - r * .45, x + r * .45, y + r * .45), fill=CREMA, width=8); d.line((x - r * .45, y + r * .45, x + r * .45, y - r * .45), fill=CREMA, width=8)
def fichas11(c, T, n_on, t_pop=None, y=900, s=1.0, dudas=0.0):
    """Las cinco fichas del nombre: las aprendidas en color, las que faltan en gris con «?»."""
    d = ImageDraw.Draw(c)
    for i, ch in enumerate("MATEO"):
        on = i < n_on; x = 540 + (i - 2) * 190 * s; k = 1.0
        if on and i == n_on - 1 and t_pop is not None: k = pop(T, t_pop, .3) or .0; on = k > 0; k = k if on else 1.0
        if not on and dudas: x += 7 * math.sin(T * 30 + i) * dudas
        a = 80 * s * (k if on else 1.0); col = IMAN[i] if on else (120, 124, 140)
        d.rounded_rectangle((x - a, y - a, x + a, y + a), int(24 * s), fill=col, outline=OL, width=9)
        d.text((x, y - 4), ch if on else "?", font=font(F_BAL, 110 * s * (k if on else 1.0)), fill=CREMA if on else (200, 204, 216), anchor="mm")

def movil(c, cx, cy, s, rot, pantalla):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); w, h = 300 * s, 600 * s
    d.rounded_rectangle((cx - w, cy - h, cx + w, cy + h), int(70 * s), fill=(28, 30, 44), outline=OL, width=10)
    d.rounded_rectangle((cx - w + 26 * s, cy - h + 60 * s, cx + w - 26 * s, cy + h - 60 * s), int(40 * s), fill=(44, 62, 104))
    pantalla(d, cx, cy, s); c.alpha_composite(lay.rotate(rot, center=(cx, cy), resample=Image.BICUBIC))
def silla(c, x, y, k):
    if k <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); M_ = (150, 92, 44); s = k
    for dx in (-90, 90): d.line((x + dx * s, y, x + dx * s, y + 210 * s), fill=OL, width=int(30 * s)); d.line((x + dx * s, y, x + dx * s, y + 204 * s), fill=M_, width=int(18 * s))
    d.line((x - 90 * s, y - 250 * s, x - 90 * s, y), fill=OL, width=int(30 * s)); d.line((x - 90 * s, y - 244 * s, x - 90 * s, y), fill=M_, width=int(18 * s))
    d.rounded_rectangle((x - 116 * s, y - 26 * s, x + 116 * s, y + 22 * s), int(12 * s), fill=(186, 120, 62), outline=OL, width=7)
    d.rounded_rectangle((x - 120 * s, y - 270 * s, x - 62 * s, y - 120 * s), int(12 * s), fill=(186, 120, 62), outline=OL, width=7); c.alpha_composite(lay)

# ================================================================ ESCENAS DEL DÍA 12 — «El calendario» (ganó MOSTRARLO YA)
# Primer fotograma: Mateo subido a la silla. Giro antes del s 12 (el audio de la maestra en altavoz). Centro: tres dinos encadenados.
CALW, CALH, CEL = 840, 880, 130
PIEL_S = (218, 162, 124); SOMB = (20, 16, 40)
def celda(i): return 30 + (i % 6 + .5) * CEL, 200 + (i // 6 + .5) * CEL
@lru_cache(8)
def cal_img(n_x=11, hoy=True):
    """El calendario de mamá: 30 cuadritos, una cruz roja por día pasado y el de hoy en amarillo."""
    im = Image.new("RGBA", (CALW, CALH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = random.Random(12)
    d.rounded_rectangle((0, 0, CALW - 1, CALH - 1), 24, fill=(252, 251, 246), outline=OL, width=8)
    d.rounded_rectangle((0, 0, CALW - 1, 176), 24, fill=ROJO, outline=OL, width=8); d.rectangle((4, 120, CALW - 5, 172), fill=ROJO); d.line((0, 176, CALW, 176), fill=OL, width=8)
    for x in (170, 420, 670): d.ellipse((x - 24, 14, x + 24, 62), fill=(120, 36, 30), outline=OL, width=5)
    d.text((CALW / 2, 112), "30 DÍAS", font=font(F_ANTON, 92), fill=CREMA, anchor="mm")
    for i in range(30):
        x, y = celda(i); a = CEL / 2
        d.rectangle((x - a, y - a, x + a, y + a), fill=(255, 240, 180) if (hoy and i == n_x) else (252, 251, 246), outline=(170, 176, 196), width=4)
        d.text((x - a + 12, y - a + 4), str(i + 1), font=font(F_BAL, 32), fill=(140, 146, 168), anchor="la")
        if i < n_x:
            j = lambda: r.uniform(-8, 8)
            d.line((x - 38 + j(), y - 28 + j(), x + 40 + j(), y + 46 + j()), fill=ROJO, width=13); d.line((x + 40 + j(), y - 28 + j(), x - 38 + j(), y + 46 + j()), fill=ROJO, width=13)
    if hoy: x, y = celda(n_x); d.rectangle((x - CEL / 2, y - CEL / 2, x + CEL / 2, y + CEL / 2), outline=AMA, width=9)
    return im
def calv(c, cx, cy, s, rot=0, n_x=11, hoy=True):
    """Pega el calendario centrado en (cx, cy) a escala s; devuelve la función cuadrito → pantalla."""
    sombra(c, (cx - CALW * s / 2, cy - CALH * s / 2, cx + CALW * s / 2, cy + CALH * s / 2), 20, 110, 18); paste_rot(c, cal_img(n_x, hoy), cx, cy, s, rot)
    return lambda i: (cx + (celda(i)[0] - CALW / 2) * s, cy + (celda(i)[1] - CALH / 2) * s)
def cal_en(c, i, px, py, s):
    """El calendario colocado para que el cuadrito i caiga en (px, py)."""
    return calv(c, px - (celda(i)[0] - CALW / 2) * s, py - (celda(i)[1] - CALH / 2) * s, s)
@lru_cache(1)
def _pared():
    c, tr = vista("bg_cocina", 540, 760, 1.5); c = borroso(c, 18, 70); c.alpha_composite(Image.new("RGBA", (W, H), (255, 200, 120, 26))); return c
def pared(a=0):
    c = _pared().copy()
    if a: oscurecer(c, (10, 14, 40), a)
    return c
def cruz(c, x, y, a, w=14, col=ROJO):
    d = ImageDraw.Draw(c); d.line((x - a, y - a * .85, x + a, y + a * 1.05), fill=col, width=int(w)); d.line((x + a, y - a * .85, x - a, y + a * 1.05), fill=col, width=int(w))
@lru_cache(64)
def _peg(k, rot):
    r = 56 * k; n = int(r * 2.8); lay = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); m = n / 2
    d.ellipse((m - r, m - r, m + r, m + r), fill=(255, 255, 255), outline=OL, width=max(3, int(5 * k))); d.ellipse((m - r + 9 * k, m - r + 9 * k, m + r - 9 * k, m + r - 9 * k), fill=(206, 236, 255))
    di = R.scaled("dino", round(.105 * k, 3)); lay.alpha_composite(di, (int(m - di.width / 2), int(m - di.height / 2 - 12 * k)))
    return lay.rotate(rot, resample=Image.BICUBIC) if rot else lay
def pegatina(c, x, y, k=1.0, rot=0):
    if k <= .05: return
    im = _peg(round(k, 2), int(rot)); c.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
@lru_cache(8)
def plancha_img(quedan=12):
    im = Image.new("RGBA", (460, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, 455, 595), 26, fill=(255, 250, 236), outline=OL, width=8); d.text((230, 52), "DINOS", font=font(F_BAL, 54), fill=VERDE, anchor="mm")
    for i in range(12):
        x, y = 90 + (i % 3) * 140, 150 + (i // 3) * 122
        if i >= 12 - quedan: pegatina(im, x, y, .92)
        else: d.ellipse((x - 50, y - 50, x + 50, y + 50), outline=(196, 190, 176), width=5)
    return im
def dedo12(c, tip, T, s=1.0, piel=PIEL, borde=PIEL_S, manga=AZUL, tiembla=1.5):
    """Un dedo que señala (entra desde abajo a la derecha). Sin contornos negros: piel con sombreado suave."""
    K = 2; n = int(1150 * s); lay = Image.new("RGBA", (n * K, n * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); q = lambda *v: tuple(a * s * K for a in v)
    man2 = tuple(int(v * .78) for v in manga)
    d.line(q(560, 600, 1200, 1240), fill=man2, width=int(292 * s * K)); d.line(q(560, 600, 1200, 1240), fill=manga, width=int(268 * s * K))
    d.line(q(505, 545, 560, 600), fill=(240, 240, 246) if manga != SOMB else SOMB, width=int(300 * s * K))
    d.ellipse(q(250, 262, 632, 644), fill=borde); d.ellipse(q(260, 270, 620, 630), fill=piel)                    # el puño
    for a, b in ((250, 470), (300, 548), (368, 606)): d.ellipse(q(a - 62, b - 62, a + 62, b + 62), fill=borde); d.ellipse(q(a - 55, b - 58, a + 55, b + 50), fill=piel)     # dedos doblados
    d.line(q(96, 96, 360, 360), fill=borde, width=int(112 * s * K)); d.ellipse(q(40, 40, 152, 152), fill=borde)   # el índice
    d.line(q(96, 96, 360, 360), fill=piel, width=int(98 * s * K)); d.ellipse(q(47, 47, 145, 145), fill=piel)
    if piel != SOMB: d.ellipse(q(58, 58, 112, 112), fill=(252, 220, 196))
    d.ellipse(q(432, 250, 590, 380), fill=borde); d.ellipse(q(438, 256, 584, 372), fill=piel)                      # el pulgar
    lay = lay.resize((n, n), Image.LANCZOS)
    c.alpha_composite(lay, (int(tip[0] - 60 * s + tiembla * math.sin(T * 31)), int(tip[1] - 60 * s + tiembla * math.cos(T * 27))))
def orejas(c, hx, hy, s, u=1.0):
    """Las manos de Mateo sobre las orejas (mismo trazo que el personaje)."""
    d = ImageDraw.Draw(c); M_ = (62, 126, 206)
    for sg in (-1, 1):
        ex, ey = hx + sg * (222 * s + 320 * s * (1 - u)), hy + 6 * s; ox, oy = hx + sg * 300 * s, hy + 520 * s
        d.line((ox, oy, ex + sg * 20 * s, ey + 70 * s), fill=OL, width=int(104 * s)); d.line((ox, oy, ex + sg * 20 * s, ey + 70 * s), fill=M_, width=int(88 * s))
        d.ellipse((ex - 70 * s, ey - 74 * s, ex + 70 * s, ey + 74 * s), fill=PIEL, outline=OL, width=max(4, int(6 * s)))
def ondas(c, x, y, T, t0, n=3, r0=120, dr=150, col=CREMA, a0=200, lado=1):
    """Ondas de sonido que salen de un punto."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(n):
        u = ((T - t0) * 1.5 + i / n) % 1; r = r0 + dr * n * u; al = int(a0 * (1 - u))
        d.arc((x - r, y - r, x + r, y + r), -55 if lado > 0 else 125, 55 if lado > 0 else 235, fill=col + (al,), width=16)
    c.alpha_composite(lay)


# ================================================================ ESCENAS DEL DÍA 13 — «Con fiebre» (ganó EXPLICARLE EL PLAZO)
# Primer fotograma: la sábana encendida por dentro con la sombra de Mateo. Giro temprano: el calendario descolgado en la cama.
# Segundo giro (s ~35): los tres dinos escondidos bajo la almohada. Solo dos intentos, y la crayola se cae (ninguna letra aprendida sale mal).
TELA = (104, 150, 226); TELA_O = (70, 108, 190); ROJO_C = (226, 96, 84)
@lru_cache(1)
def _carpa():
    """El interior de la sábana, iluminado por la linterna."""
    im = Image.new("RGBA", (W, H), TELA + (255,)); d = ImageDraw.Draw(im); r = random.Random(13)
    for i in range(9):
        x = -200 + i * 190 + r.randint(-40, 40); d.arc((x - 900, -500, x + 900, 2600), 250 + r.randint(-6, 6), 290 + r.randint(-6, 6), fill=TELA_O, width=r.randint(10, 22))
    for i in range(14):
        x, y = r.randint(40, 1040), r.randint(300, 1800); d.arc((x - 34, y - 26, x + 34, y + 26), 200, 340, fill=(238, 204, 96), width=9)
    yy, xx = np.mgrid[0:H, 0:W]; dd = np.sqrt((xx - 540) ** 2 + (yy - 980) ** 2) / 1100; al = (np.clip(1 - dd, 0, 1) ** 1.4 * 150).astype(np.uint8)
    g = np.zeros((H, W, 4), np.uint8); g[..., 0], g[..., 1], g[..., 2] = 255, 236, 170; g[..., 3] = al; im.alpha_composite(Image.fromarray(g, "RGBA"))
    im.alpha_composite(luz_img(540, 980, 1250, 150)); return im
def carpa(a=0):
    c = _carpa().copy()
    if a: oscurecer(c, (10, 14, 40), a)
    return c
def pano(c, hx, hy, s):
    """El paño húmedo en la frente y las mejillas de fiebre."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for sg in (-1, 1): d.ellipse((hx + sg * 128 * s - 62 * s, hy + 44 * s, hx + sg * 128 * s + 62 * s, hy + 124 * s), fill=(236, 70, 60, 95))
    c.alpha_composite(lay); d = ImageDraw.Draw(c)
    d.rounded_rectangle((hx - 172 * s, hy - 196 * s, hx + 172 * s, hy - 100 * s), int(30 * s), fill=(246, 250, 255), outline=OL, width=max(4, int(7 * s)))
    for dx in (-90, 0, 90): d.line((hx + dx * s, hy - 178 * s, hx + dx * s - 14 * s, hy - 118 * s), fill=(190, 214, 240), width=max(3, int(6 * s)))
def linterna(c, x, y, s, rot=0, haz=1.0, T=0):
    """La linterna y su haz."""
    lay = Image.new("RGBA", (int(900 * s), int(900 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); m = lay.width / 2
    if haz > 0:
        fl = 1 + .05 * math.sin(T * 23); d.polygon([(m + 60 * s, m - 34 * s), (m + 430 * s, m - 250 * s * fl), (m + 430 * s, m + 250 * s * fl), (m + 60 * s, m + 34 * s)], fill=(255, 240, 160, int(120 * haz)))
    d.rounded_rectangle((m - 190 * s, m - 34 * s, m + 20 * s, m + 34 * s), int(16 * s), fill=(232, 150, 46), outline=OL, width=max(3, int(6 * s)))
    d.polygon([(m + 14 * s, m - 34 * s), (m + 74 * s, m - 62 * s), (m + 74 * s, m + 62 * s), (m + 14 * s, m + 34 * s)], fill=(170, 176, 196), outline=OL)
    d.ellipse((m + 60 * s, m - 62 * s, m + 90 * s, m + 62 * s), fill=(255, 246, 190), outline=OL, width=max(3, int(5 * s))); d.rectangle((m - 110 * s, m - 44 * s, m - 70 * s, m - 30 * s), fill=OL)
    lay = lay.rotate(rot, resample=Image.BICUBIC); c.alpha_composite(lay, (int(x - m), int(y - m)))
@lru_cache(4)
def cal13_img():
    """El calendario del Día 13: cruces hasta el 11, y el 13 (hoy) en amarillo."""
    im = cal_img(11, False).copy(); d = ImageDraw.Draw(im); x, y = celda(12); a = CEL / 2
    d.rectangle((x - a, y - a, x + a, y + a), fill=(255, 240, 180), outline=AMA, width=9); d.text((x - a + 12, y - a + 4), "13", font=font(F_BAL, 32), fill=(140, 146, 168), anchor="la")
    return im
def cal13(c, cx, cy, s, rot=0, dinos=True, hoy=1.0):
    """El calendario con sus dinos (los del Día 12 y, si toca, el de hoy). Devuelve cuadrito → pantalla (sin giro)."""
    sombra(c, (cx - CALW * s / 2, cy - CALH * s / 2, cx + CALW * s / 2, cy + CALH * s / 2), 20, 110, 18); im = cal13_img()
    if dinos:
        im = im.copy()
        for i, r, dx, dy in ((8, 28, 10, 6), (11, 0, 0, 8), (4, -6, 0, 6)): x, y = celda(i); pegatina(im, x + dx, y + dy, 1.0, r)
        if hoy > 0: x, y = celda(12); pegatina(im, x, y + 8, round(hoy, 2), 0)
    paste_rot(c, im, cx, cy, s, rot)
    return lambda i: (cx + (celda(i)[0] - CALW / 2) * s, cy + (celda(i)[1] - CALH / 2) * s)
def cama13(c, cx, cy, s):
    """La cama vista desde arriba con Mateo dormido."""
    put(c, "mateo_duerme", cx, cy, s)
def zzz(c, x, y, T, t0, col=CREMA):
    for i in range(3):
        u = ((T - t0) * .5 + i / 3) % 1; tiza(c, "z", x + 70 * i + 40 * u, y - 60 * i - 90 * u, 70 + 34 * i, col, -12, alpha=int(255 * math.sin(PI_ * u)))


# ================================================================ ESCENAS DEL DÍA 14 — «La tarjeta de Tomás» (ganó PRACTICA UN POCO)
# Gancho a plena luz: Mateo con el dedo en el pastel. Mateo ESCRIBE y gana: M, A y T trazadas con el dedo y betún, una a una y bien.
# Segundo giro (s ~33): «Te faltan dos» y Tomás le agarra la mano. No se escriben la E ni la O.
ROSA = (240, 120, 165); ROSA_O = (206, 86, 132); CARD = (255, 250, 236); NARANJA = (242, 140, 44)
@lru_cache(1)
def _fiesta():
    c, tr = vista("bg_sala", 540, 800, 1.25); c = borroso(c, 10, 24); c.alpha_composite(Image.new("RGBA", (W, H), (255, 214, 150, 28))); d = ImageDraw.Draw(c); r = random.Random(14)
    pts = [(x, 330 + 70 * math.sin(math.pi * x / 1080)) for x in range(-20, 1101, 20)]; d.line(pts, fill=OL, width=6)
    for i, x in enumerate(range(20, 1080, 104)):
        y = 330 + 70 * math.sin(math.pi * x / 1080); col = (ROJO, AMA, AZUL, VERDE_C, ROSA)[i % 5]; d.polygon([(x - 42, y), (x + 42, y), (x, y + 96)], fill=col, outline=OL)
    for x, y, col in ((110, 700, ROJO), (970, 640, AZUL), (900, 790, AMA), (60, 900, VERDE_C)):
        d.line((x, y + 90, x + 14, y + 420), fill=OL, width=4); d.ellipse((x - 74, y - 92, x + 74, y + 92), fill=col, outline=OL, width=7); d.ellipse((x - 40, y - 60, x - 12, y - 24), fill=(255, 255, 255))
    return c
def fiesta(a=0):
    c = _fiesta().copy()
    if a: oscurecer(c, (10, 14, 40), a)
    return c
def pastel(c, cx, cy, s, T, hoyo=0.0):
    """El pastel de cumpleaños de Tomás, con sus velas (y el hoyo del dedo de Mateo)."""
    d = ImageDraw.Draw(c)
    d.ellipse((cx - 360 * s, cy + 60 * s, cx + 360 * s, cy + 190 * s), fill=(236, 240, 248), outline=OL, width=max(4, int(8 * s)))
    d.rounded_rectangle((cx - 270 * s, cy - 130 * s, cx + 270 * s, cy + 130 * s), int(30 * s), fill=(250, 222, 176), outline=OL, width=max(4, int(8 * s)))
    d.line((cx - 262 * s, cy + 10 * s, cx + 262 * s, cy + 10 * s), fill=(222, 170, 120), width=int(16 * s))
    d.rounded_rectangle((cx - 284 * s, cy - 196 * s, cx + 284 * s, cy - 96 * s), int(48 * s), fill=ROSA, outline=OL, width=max(4, int(8 * s)))
    for i, dx in enumerate((-220, -120, -10, 96, 200)):
        h = (44, 70, 36, 62, 48)[i]; d.ellipse((cx + dx * s - 30 * s, cy - 110 * s, cx + dx * s + 30 * s, cy - 110 * s + h * s), fill=ROSA, outline=OL, width=max(3, int(6 * s))); d.rectangle((cx + dx * s - 26 * s, cy - 118 * s, cx + dx * s + 26 * s, cy - 100 * s), fill=ROSA)
    for i, dx in enumerate((-150, 0, 150)):
        x = cx + dx * s; d.rounded_rectangle((x - 12 * s, cy - 300 * s, x + 12 * s, cy - 190 * s), int(6 * s), fill=(AZUL, AMA, VERDE_C)[i], outline=OL, width=max(3, int(5 * s)))
        f = 1 + .18 * math.sin(T * 17 + i * 2); d.ellipse((x - 16 * s, cy - 300 * s - 48 * s * f, x + 16 * s, cy - 296 * s), fill=(255, 196, 60), outline=OL, width=max(2, int(4 * s)))
    if hoyo > 0: x, y = cx + 150 * s, cy - 150 * s; d.ellipse((x - 46 * s * hoyo, y - 30 * s * hoyo, x + 46 * s * hoyo, y + 30 * s * hoyo), fill=ROSA_O, outline=OL, width=max(3, int(5 * s)))
def gorro(c, hx, hy, s, col=AZUL):
    d = ImageDraw.Draw(c); d.polygon([(hx - 110 * s, hy - 190 * s), (hx + 110 * s, hy - 190 * s), (hx + 10 * s, hy - 460 * s)], fill=col, outline=OL); d.line([(hx - 110 * s, hy - 190 * s), (hx + 110 * s, hy - 190 * s), (hx + 10 * s, hy - 460 * s), (hx - 110 * s, hy - 190 * s)], fill=OL, width=max(4, int(8 * s)))
    d.ellipse((hx - 22 * s, hy - 494 * s, hx + 42 * s, hy - 430 * s), fill=AMA, outline=OL, width=max(3, int(6 * s)))
    for k in range(3): d.ellipse((hx - 40 * s + k * 36 * s, hy - 270 * s - k * 50 * s, hx - 12 * s + k * 36 * s, hy - 242 * s - k * 50 * s), fill=AMA)
def dedo_betun(c, tip, T, s=.8, tiembla=1.5, manga=AZUL, betun=True):
    dedo12(c, tip, T, s, manga=manga, tiembla=tiembla)
    if betun: d = ImageDraw.Draw(c); d.ellipse((tip[0] - 34 * s, tip[1] - 34 * s, tip[0] + 40 * s, tip[1] + 40 * s), fill=ROSA, outline=ROSA_O, width=max(2, int(5 * s)))
@lru_cache(1)
def _tarjeta14():
    """La tarjeta de cumpleaños sobre la mesa de la fiesta (las letras de Mateo van en LY = 960)."""
    c = fiesta(30); d = ImageDraw.Draw(c); r = random.Random(41)
    sombra(c, (60, 540, 1020, 1200), 22, 120, 20); d = ImageDraw.Draw(c)
    d.rounded_rectangle((60, 540, 1020, 1200), 26, fill=CARD, outline=OL, width=8)
    for i in range(34):
        x = r.choice((r.randint(76, 150), r.randint(930, 1004))) if i % 2 else r.randint(80, 1000); y = r.randint(556, 1184) if i % 2 else r.choice((r.randint(552, 580), r.randint(1150, 1186)))
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(ROJO, AMA, AZUL, VERDE_C, ROSA)[i % 5])
    d.text((540, 612), "¡FELIZ CUMPLE, TOMÁS!", font=font(F_BAL, 66), fill=ROJO, anchor="mm"); d.line((150, 1118, 930, 1118), fill=(214, 206, 190), width=5)
    return c
def firmas14(c, T, ks=(1, 1, 1)):
    for (txt, x, y, sz, col, rot), k in zip((("Papá", 230, 726, 76, (40, 70, 150), -6), ("Abuela Pilar", 545, 736, 62, (130, 70, 160), 3), ("Mamá", 870, 722, 76, (190, 50, 50), -4)), ks):
        if k > 0: tiza(c, txt, x, y, sz * k, col, rot)
T14 = T11()
def tarjeta14(T, um=1.0, ua=(1.0, 1.0), ut=(1.0, 1.0), ks=(1, 1, 1), dedo=True, ds=.8):
    """La tarjeta con las firmas y las letras de Mateo en betún, trazadas con el dedo. Devuelve (lienzo, punta)."""
    c = _tarjeta14().copy(); firmas14(c, T, ks); tip = None
    for st, u in (([MA11[0]], um), ([MA11[1]], ua[0]), ([MA11[2]], ua[1]), ([T14[0]], ut[0]), ([T14[1]], ut[1])):
        t_ = trazos9(c, st, u, ROSA, 30)
        if 0 < u < 1: tip = t_
    if tip and dedo: dedo_betun(c, (tip[0] - 6, tip[1] - 6), T, ds)
    return c, tip
def agarre(c, x, y, s=1.0, u=1.0):
    """La mano de Tomás (manga naranja) que agarra el puño de Mateo. Sin contornos negros."""
    K = 2; n = int(1300 * s); lay = Image.new("RGBA", (n * K, n * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); q = lambda *v: tuple(a * s * K for a in v); m = 650
    d.line(q(m + 150, m - 110, m + 900, m - 620), fill=(206, 112, 30), width=int(300 * s * K)); d.line(q(m + 150, m - 110, m + 900, m - 620), fill=NARANJA, width=int(276 * s * K))
    d.ellipse(q(m - 196, m - 166, m + 196, m + 166), fill=PIEL_S); d.ellipse(q(m - 186, m - 158, m + 186, m + 152), fill=PIEL)
    for a, b in ((-150, 70), (-84, 128), (-6, 150), (74, 136)): d.ellipse(q(m + a - 60, m + b - 56, m + a + 60, m + b + 56), fill=PIEL_S); d.ellipse(q(m + a - 53, m + b - 54, m + a + 53, m + b + 44), fill=PIEL)
    d.ellipse(q(m - 210, m - 110, m - 80, m + 10), fill=PIEL_S); d.ellipse(q(m - 203, m - 104, m - 87, m + 2), fill=PIEL)
    lay = lay.resize((n, n), Image.LANCZOS); off = 520 * (1 - u); c.alpha_composite(lay, (int(x - m * s + off), int(y - m * s - off * .7)))
def brillo14(c, x, y, T, t0): chispas(c, x, y, T, t0, 6, 220, int(x))


# ================================================================ ESCENAS DEL DÍA 15 — «La mitad» (ganó DEJAS QUE TOMÁS AYUDE)
# Gancho a plena luz: Mateo escondido debajo de la mesa, con su examen a medias a la vista. Enlace con el Día 14 en UNA frase.
# Mateo ESCRIBE y gana: M, A y T trazadas con la crayola, una a una y bien. Giro: las dos rayitas vacías. Gesto tierno antes de la pregunta.
def WW(lid, sub, n=0):
    """Instante de la n-ésima palabra del subtítulo que empieza por «sub» (para no contar índices a mano)."""
    cap = next(l[3] for l in LINEAS if l[0] == lid).split(); hits = [i for i, w in enumerate(cap) if w.lstrip("¿¡«*").lower().startswith(sub.lower())]
    return WI(lid, hits[n])
MANT = (232, 84, 74); MAD3 = (172, 114, 64); MAD4 = (132, 84, 46); PANT = (58, 78, 140); SUETER = (226, 120, 140); SUETER_S = (196, 92, 114)
@lru_cache(1)
def _cocina():
    c, tr = vista("bg_cocina", 540, 820, 1.2); return borroso(c, 8, 14)
def cocina(a=0):
    c = _cocina().copy()
    if a: oscurecer(c, (10, 14, 40), a)
    return c
@lru_cache(1)
def _bajo():
    """Debajo de la mesa de la cocina: el tablero y el mantel arriba, las patas a los lados, el suelo de baldosas."""
    c, tr = vista("bg_cocina", 540, 1150, 1.5); c = borroso(c, 12, 46); d = ImageDraw.Draw(c)
    d.rectangle((0, 1480, W, H), fill=(204, 170, 130))
    for x in range(-200, W + 400, 190): d.line((x, 1480, x - 180, H), fill=(176, 142, 104), width=5)
    for y in (1480, 1610, 1780): d.line((0, y, W, y), fill=(176, 142, 104), width=5)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((60, 1500, 1020, 1800), fill=(20, 14, 30, 110)); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(34))); d = ImageDraw.Draw(c)
    for x in (64, 1016):
        d.rectangle((x - 48, 600, x + 48, 1720), fill=MAD3, outline=OL, width=8); d.rectangle((x - 40, 608, x - 16, 1712), fill=MAD4)
    d.rectangle((-10, 236, W + 10, 420), fill=MAD3, outline=OL, width=8); d.line((0, 292, W, 292), fill=MAD4, width=6)
    for i, x in enumerate(range(-20, W + 20, 108)):
        col = MANT if i % 2 else CREMA; P = [(x, 420), (x, 596), (x + 54, 660), (x + 108, 596), (x + 108, 420)]; d.polygon(P, fill=col); d.line(P, fill=OL, width=6)
    d.line((0, 420, W, 420), fill=OL, width=8)
    return c
def bajo(a=0):
    c = _bajo().copy()
    if a: oscurecer(c, (40, 24, 30), a)
    return c
def rodillas(c, hx, hy, s):
    """Mateo sentado en el suelo, abrazándose las rodillas."""
    d = ImageDraw.Draw(c)
    for dx in (-150, 150):
        x = hx + dx * s; y = hy + 640 * s; d.rounded_rectangle((x - 124 * s, y - 120 * s, x + 124 * s, y + 900 * s), int(116 * s), fill=PANT, outline=OL, width=max(4, int(8 * s)))
    for dx in (-150, 150):
        x = hx + dx * s; y = hy + 560 * s; d.ellipse((x - 66 * s, y - 52 * s, x + 66 * s, y + 52 * s), fill=PIEL, outline=OL, width=max(3, int(6 * s)))
L15Y = 980; SX15 = (190, 365, 540, 715, 890)
M15 = [letraM(SX15[0] - 62, L15Y - 105, 124, 215, 51, j=2.6)]
A15 = _A11(SX15[1], L15Y + 2, 128, 215, 52)
T15 = [_poli([(SX15[2], L15Y - 96), (SX15[2], L15Y + 110)], 7, 53, 2.2), _poli([(SX15[2] - 70, L15Y - 106), (SX15[2] + 70, L15Y - 106)], 6, 54, 2.2)]
@lru_cache(2)
def _examen(cab=True):
    """La hoja del examen de prueba sobre la mesa: «Mi nombre:» y cinco rayitas (las letras de Mateo van en L15Y)."""
    im = Image.new("RGBA", (W, H), (214, 170, 116, 255)); d = ImageDraw.Draw(im); r = random.Random(15)
    for i in range(26): y = r.randint(0, H); d.line((0, y, W, y + r.randint(-20, 20)), fill=(204, 158, 104), width=r.randint(3, 7))
    d.rounded_rectangle((64, 598, 1044, 1338), 18, fill=(150, 112, 74)); d.rounded_rectangle((50, 580, 1030, 1320), 18, fill=(252, 251, 246), outline=OL, width=7)
    if cab: d.rounded_rectangle((90, 612, 690, 712), 16, fill=ROJO, outline=OL, width=6); d.text((390, 660), "EXAMEN DE PRUEBA", font=font(F_BAL, 56), fill=CREMA, anchor="mm")
    d.text((98, 786), "Mi nombre:", font=font(F_HAND, 78), fill=(70, 80, 120), anchor="lm")
    for x in SX15: d.line((x - 72, L15Y + 150, x + 72, L15Y + 150), fill=(120, 140, 180), width=8)
    return im
def examen15(T, um=1.0, ua=(1.0, 1.0), ut=(1.0, 1.0), mano_=True, cab=True):
    """La hoja con las letras de Mateo trazadas a crayola, palito a palito. Devuelve (lienzo, punta)."""
    c = _examen(cab).copy(); tip = None
    for st, u in (([M15[0]], um), ([A15[0]], ua[0]), ([A15[1]], ua[1]), ([T15[0]], ut[0]), ([T15[1]], ut[1])):
        t_ = trazos9(c, st, u, VERDE, 24)
        if 0 < u < 1: tip = t_
    if tip and mano_: mano(c, tip, T, .62, "mano_crayola")
    return c, tip
@lru_cache(2)
def _mini15(n):
    im, _ = examen15(0, 1 if n else 0, (1, 1) if n else (0, 0), (1, 1) if n else (0, 0), False); im = im.crop((50, 580, 1030, 1320))
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 18, fill=255); im.putalpha(m); return im
def mini15(c, cx, cy, s, rot, n=3): paste_rot(c, _mini15(n), cx, cy, s, rot)
def vacias15(c, T, col=ROJO):
    """Las dos rayitas vacías, marcadas con un recuadro discontinuo que late."""
    d = ImageDraw.Draw(c); x0, x1, y0, y1 = SX15[3] - 96, SX15[4] + 96, L15Y - 140, L15Y + 180; w = 7 + int(3 * (1 + math.sin(T * 10)))
    for x in range(int(x0), int(x1) - 20, 54): d.line((x, y0, x + 30, y0), fill=col, width=w); d.line((x, y1, x + 30, y1), fill=col, width=w)
    for y in range(int(y0), int(y1) - 20, 54): d.line((x0, y, x0, y + 30), fill=col, width=w); d.line((x1, y, x1, y + 30), fill=col, width=w)
def hombro15(c, T, u=1.0, s=1.25):
    """Tu hombro (el de mamá, suéter rosa) y Mateo apoyando la cabeza en él."""
    a = -19 * u; hx, hy = 400 + 90 * u, 1010 + 40 * u
    put(c, "mateo_timido", hx, hy + 498 * s, s, rot=a)
    K = 2; lay = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); ox = 380 * (1 - u)
    d.ellipse(((560 + ox) * K, 1150 * K, (1640 + ox) * K, 2500 * K), fill=SUETER_S); d.ellipse(((574 + ox) * K, 1166 * K, (1640 + ox) * K, 2500 * K), fill=SUETER)
    for i in range(1, 9): d.arc(((574 + ox + i * 62) * K, (1166 + i * 46) * K, (1640 + ox + i * 62) * K, 2500 * K), 180, 262, fill=SUETER_S, width=5 * K)
    c.alpha_composite(lay.resize((W, H), Image.LANCZOS))


# ================================================================ ESCENAS DEL DÍA 16 — «La E fea» (ganó APRENDER JUGANDO)
# MOLDE de los Días 10 y 11: letra NUEVA con error → corrección → truco dicho en voz; carta de Rex como juego; tres intentos; papá mudo en la puerta;
# victoria de Mateo (la E se enciende en la barra); giro (la tacha: se apaga); votación. Sin repaso del día anterior.
PEINE = (58, 188, 198); PEINE_S = (34, 142, 156); VERDE_T = (30, 112, 52); L16 = 960; EX16 = (230, 540, 850)
def _e16(X, dys, seed, esc=False):
    """Trazos de una E a crayola en la columna X: el palo y un diente por cada desplazamiento de «dys»; «esc» añade el que se escapa de la raya."""
    st = [_poli([(X - 72, L16 - 152), (X - 72, L16 + 152)], 8, seed, 2.2)]
    for i, dy in enumerate(dys): st.append(_poli([(X - 72, L16 + dy), (X + 84, L16 + dy + (i % 2) * 4)], 6, seed + 1 + i, 2.0))
    if esc: st.append(_poli([(X - 72, L16 + 120), (X + 30, L16 + 176), (X + 118, L16 + 262)], 5, seed + 9, 2.4))
    return st
E16A = _e16(EX16[0], (-152, -76, 0, 76, 152), 161)          # 1.er intento: cinco dientes
E16B = _e16(EX16[1], (-152, 0), 171, esc=True)               # 2.º: dos dientes y uno que se escapa de la raya
E16C = _e16(EX16[2], (-152, 0, 152), 181)                    # 3.º: el palo derecho y tres dientes
E16G = _e16(540, (-152, -76, 0, 76, 152), 191)               # la del gancho, en el centro de su hoja
def _zig(X, seed): return [_poli([(X - 120, L16 - 180), (X + 124, L16 - 96), (X - 118, L16 - 20), (X + 126, L16 + 62), (X - 116, L16 + 140), (X + 122, L16 + 196)], 7, seed, 7)]
Z16C = _zig(EX16[2], 201); Z16G = _zig(540, 211)
@lru_cache(1)
def _hoja16():
    """La hoja de practicar sobre la mesa: una sola raya para escribir y su guía de arriba."""
    im = Image.new("RGBA", (W, H), (214, 170, 116, 255)); d = ImageDraw.Draw(im); r = random.Random(16)
    for i in range(26): y = r.randint(0, H); d.line((0, y, W, y + r.randint(-20, 20)), fill=(204, 158, 104), width=r.randint(3, 7))
    d.rounded_rectangle((64, 598, 1044, 1338), 18, fill=(150, 112, 74)); d.rounded_rectangle((50, 580, 1030, 1320), 18, fill=(252, 251, 246), outline=OL, width=7)
    d.line((90, L16 + 168, 990, L16 + 168), fill=(120, 140, 180), width=8)
    for x in range(96, 990, 44): d.line((x, L16 - 170, x + 22, L16 - 170), fill=(190, 200, 224), width=5)
    return im
def hoja16(T, us=((), (), ()), tach=0.0, mano_=True, gancho=None):
    """La hoja con los intentos trazados a crayola, palito a palito. us = avance de cada trazo por intento; devuelve (lienzo, punta)."""
    c = _hoja16().copy(); tip = None
    if gancho is not None:
        ug, uz = gancho
        for st, u in zip(E16G, ug):
            t_ = trazos9(c, [st], u, VERDE, 24)
            if 0 < u < 1: tip = t_
        t_ = trazos9(c, Z16G, uz, VERDE_T, 26)
        if 0 < uz < 1: tip = t_
    else:
        for E, u_s in zip((E16A, E16B, E16C), us):
            for st, u in zip(E, u_s):
                t_ = trazos9(c, [st], u, VERDE, 24)
                if 0 < u < 1: tip = t_
        if tach > 0:
            t_ = trazos9(c, Z16C, tach, VERDE_T, 26)
            if 0 < tach < 1: tip = t_
    if tip and mano_: mano(c, tip, T, .62, "mano_crayola")
    return c, tip
F6 = (1,) * 6; F4 = (1,) * 4
def seq(T, t0, n, d=.3, g=.06): return tuple(u_(T, t0 + i * (d + g), d) for i in range(n))
@lru_cache(4)
def _mini16(k):
    """Recorte de la hoja para enseñarla en la mano: 0 = la del gancho tachada, 1 = los tres intentos, 2 = los tres con la buena tachada."""
    im, _ = hoja16(0, gancho=((1,) * 6, 1), mano_=False) if k == 0 else hoja16(0, (F6, F4, F4), 1.0 if k == 2 else 0, False)
    im = im.crop((50, 580, 1030, 1320)); m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 18, fill=255); im.putalpha(m); return im
def mini16(c, cx, cy, s, rot, k=1): paste_rot(c, _mini16(k), cx, cy, s, rot)
@lru_cache(4)
def _peine(n, roto):
    """Un peine de juguete visto de lado: el lomo y sus dientes hacia la derecha (con 3 dientes es una E)."""
    K = 2; im = Image.new("RGBA", (420 * K, 520 * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = random.Random(n)
    ys = [70 + i * (380 / max(1, n - 1)) for i in range(n)]
    for i, y in enumerate(ys):
        L = 250 if not roto else (250, 110, 230, 60, 250, 150)[i % 6]
        d.rounded_rectangle((90 * K, (y - 26) * K, (90 + L) * K, (y + 26) * K), 24 * K, fill=PEINE, outline=OL, width=7 * K)
    d.rounded_rectangle((40 * K, 24 * K, 130 * K, 496 * K), 40 * K, fill=PEINE, outline=OL, width=7 * K); d.rounded_rectangle((54 * K, 44 * K, 76 * K, 476 * K), 10 * K, fill=PEINE_S)
    return im.resize((420, 520), Image.LANCZOS)
def peine(c, cx, cy, s, rot=0, n=3, roto=False): paste_rot(c, _peine(n, roto), cx, cy, s, rot)


# ================================================================ ESCENAS DEL DÍA 20 — «En tinta» (ganó QUE LO ESCRIBA YA EN PAPEL). Penúltimo: la serie acaba en el Día 21.
# Todo nuevo: la banca del parque, la hoja arrancada de la agenda, la pluma azul y los columpios. El truco se dice UNA vez y encima de Mateo escribiendo;
# de ahí, directo al giro de Bruno (para tapar el bache del segundo 35–39 del Día 19). Las letras le salen bien siempre: fallan la hoja y el viento.
from PIL import ImageChops
TINTA = (36, 72, 176); TEAL = (62, 152, 142); TEAL2 = (40, 112, 106); PAPEL = (252, 248, 236); MORADO = (126, 87, 194); ROSA_M = (236, 128, 150)
HX0, HY0, HX1, HY1 = 90, 610, 990, 1270
def tramos(T, t0, t1, n, g=.04):
    d = (t1 - t0) / n; return [u_(T, t0 + i * d, max(.08, d - g)) for i in range(n)]
def L20(ch, cx, base, h, w, seed):
    j = 2.0
    if ch == "M": return [letraM(cx - w / 2, base - h, w, h, seed, j=2.2)]
    if ch == "A": return [_poli([(cx - w / 2, base), (cx, base - h), (cx + w / 2, base)], 9, seed, j), _poli([(cx - w * .3, base - h * .36), (cx + w * .3, base - h * .36)], 6, seed + 1, 1.6)]
    if ch == "T": return [_poli([(cx, base - h), (cx, base)], 7, seed, 1.6), _poli([(cx - w / 2, base - h), (cx + w / 2, base - h)], 6, seed + 1, 1.6)]
    x = cx - w / 2; return [_poli([(x, base - h), (x, base)], 8, seed, 1.6)] + [_poli([(x, y), (x + w, y + 2)], 6, seed + 1 + i, 1.5) for i, y in enumerate((base - h, base - h / 2, base))]
def _elipse(cx, cy, rx, ry, a0, a1, n=44, seed=1, j=2.0):
    r = random.Random(seed); return [(cx - rx * math.sin(math.radians(a0 + (a1 - a0) * i / n)) + r.uniform(-j, j), cy - ry * math.cos(math.radians(a0 + (a1 - a0) * i / n)) + r.uniform(-j, j)) for i in range(n + 1)]
B20, H20 = 1100, 250; CX20 = (215, 388, 552, 706, 872)
N20 = [st for i, (ch, x) in enumerate(zip("MATE", CX20)) for st in L20(ch, x, B20, H20, 128, 900 + i * 7)] + [_elipse(CX20[4], B20 - H20 / 2, 66, H20 / 2, 0, 360, 44, 931, 1.6)]      # 10 trazos: M(1) A(2) T(2) E(4) O(1)
CAMINO = [p for st in N20 for p in st]
@lru_cache(1)
def _tabla():
    """La banca del parque vista desde arriba: tablones verde azulado, con veta y tornillos."""
    im = Image.new("RGBA", (W, H), TEAL2 + (255,)); d = ImageDraw.Draw(im); r = random.Random(20)
    for i, y in enumerate(range(-40, H, 262)):
        col = tuple(int(v * (1 + .05 * ((i % 2) * 2 - 1))) for v in TEAL); d.rounded_rectangle((-30, y, W + 30, y + 240), 26, fill=col)
        for k in range(9): yy = y + r.randint(20, 220); x0 = r.randint(-100, W); d.line((x0, yy, x0 + r.randint(200, 620), yy + r.randint(-6, 6)), fill=tuple(int(v * .9) for v in col), width=5)
        for x in (70, W - 70): d.ellipse((x - 17, y + 103, x + 17, y + 137), fill=(180, 190, 196), outline=(60, 80, 84), width=5); d.line((x - 9, y + 120, x + 9, y + 120), fill=(60, 80, 84), width=4)
    return im
@lru_cache(1)
def _hoja20():
    """Una hoja arrancada de tu agenda: borde izquierdo rasgado, renglones azules y una fecha impresa."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); r = random.Random(21)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((HX0 + 10, HY0 + 22, HX1 + 14, HY1 + 26), fill=(10, 40, 40, 120)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); d = ImageDraw.Draw(im)
    P = [(HX1, HY0), (HX1, HY1)] + [(HX0 + (r.randint(0, 20) if i % 2 else r.randint(14, 34)), HY1 - i * (HY1 - HY0) / 22) for i in range(23)]
    d.polygon(P, fill=PAPEL); d.line(P + [P[0]], fill=(214, 200, 170), width=4)
    for y in range(HY0 + 128, HY1 - 20, 82): d.line((HX0 + 44, y, HX1 - 18, y), fill=(196, 214, 238), width=4)
    d.line((HX0 + 44, HY0 + 84, HX1 - 18, HY0 + 84), fill=(232, 150, 150), width=5); d.text((HX1 - 34, HY0 + 46), "NOTAS", font=font(F_BAL, 40), fill=(170, 176, 196), anchor="rm")
    return im
def tinta(c, items, w=15, col=TINTA):
    d = ImageDraw.Draw(c); tip = None
    for pts, u in items:
        if u <= 0: continue
        q = parcial(pts, u)
        if len(q) >= 2:
            d.line(q, fill=col, width=w, joint="curve")
            for p in (q[0], q[-1]): d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=col)
            if 0 < u < 1: tip = q[-1]
    return tip
def pluma(c, tip, T, s=.8, manga=AZUL, tiembla=1.2):
    """La mano de Mateo con tu pluma azul (entra desde abajo a la derecha). Sin contornos negros."""
    K = 2; n = int(1150 * s); lay = Image.new("RGBA", (n * K, n * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); q = lambda *v: tuple(a * s * K for a in v)
    man2 = tuple(int(v * .78) for v in manga)
    d.line(q(560, 600, 1200, 1240), fill=man2, width=int(292 * s * K)); d.line(q(560, 600, 1200, 1240), fill=manga, width=int(268 * s * K))
    d.line(q(505, 545, 560, 600), fill=(240, 240, 246), width=int(300 * s * K))
    d.line(q(64, 64, 118, 118), fill=(120, 126, 140), width=int(20 * s * K)); d.line(q(110, 110, 150, 150), fill=(196, 202, 214), width=int(40 * s * K))      # punta y boquilla
    d.line(q(146, 146, 520, 520), fill=(26, 52, 130), width=int(72 * s * K)); d.line(q(152, 140, 516, 504), fill=(52, 96, 210), width=int(46 * s * K))        # el cuerpo azul
    d.ellipse(q(250, 262, 632, 644), fill=PIEL_S); d.ellipse(q(260, 270, 620, 630), fill=PIEL)                                                                # el puño
    for a, b in ((250, 470), (300, 548), (368, 606)): d.ellipse(q(a - 62, b - 62, a + 62, b + 62), fill=PIEL_S); d.ellipse(q(a - 55, b - 58, a + 55, b + 50), fill=PIEL)
    d.line(q(262, 240, 372, 330), fill=PIEL_S, width=int(104 * s * K)); d.ellipse(q(210, 188, 314, 292), fill=PIEL_S)                                         # el índice, encima de la pluma
    d.line(q(262, 240, 372, 330), fill=PIEL, width=int(90 * s * K)); d.ellipse(q(217, 195, 307, 285), fill=PIEL); d.ellipse(q(228, 204, 270, 246), fill=(252, 220, 196))
    d.ellipse(q(300, 330, 440, 452), fill=PIEL_S); d.ellipse(q(306, 336, 434, 446), fill=PIEL)                                                                # el pulgar
    lay = lay.resize((n, n), Image.LANCZOS)
    c.alpha_composite(lay, (int(tip[0] - 64 * s + tiembla * math.sin(T * 31)), int(tip[1] - 64 * s + tiembla * math.cos(T * 27))))
def piedra(c, x, y, k=1.0):
    if k <= 0: return
    d = ImageDraw.Draw(c); r = 64 * k; d.ellipse((x - r * 1.25 + 8, y - r + 14, x + r * 1.25 + 8, y + r + 14), fill=(20, 60, 60)); d.ellipse((x - r * 1.25, y - r, x + r * 1.25, y + r), fill=(150, 150, 158)); d.ellipse((x - r * .9, y - r * .8, x + r * .5, y + r * .1), fill=(182, 182, 190))
def mesa20(T, items=(), mano_=None, ghost=0.0, dx=0, dy=0, rot=0, rip=0.0, peso=0.0, tipx=None, hoja=True):
    """La hoja sobre la banca. items = [(trazo, avance)]; ghost = cuánto camino ha marcado el dedo; devuelve (lienzo, punta)."""
    c = _tabla().copy(); tip = None
    if hoja:
        lay = _hoja20().copy(); d = ImageDraw.Draw(lay)
        if ghost > 0:
            m = max(2, int(len(CAMINO) * clamp(ghost)))
            for i in range(0, m, 2): x, y = CAMINO[i]; d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(178, 190, 212))
            if ghost < 1: tip = CAMINO[m - 1]
        t2 = tinta(lay, items); tip = t2 or tip
        if rip > 0:                                  # la punta atraviesa el papel: un desgarrón que deja ver la banca
            x, y = RIP; L = 170 * rip; P = [(x - 14, y - 10), (x + L * .3, y - 44 * rip), (x + L * .55, y - 12), (x + L, y - 60 * rip), (x + L * .8, y + 26 * rip), (x + L * .45, y + 54 * rip), (x + L * .2, y + 22), (x - 10, y + 16)]
            d.polygon(P, fill=TEAL2); d.line(P + [P[0]], fill=(196, 182, 150), width=5, joint="curve"); d.polygon([(x + L * .3, y - 44 * rip), (x + L * .55, y - 12), (x + L * .5, y - 70 * rip)], fill=(236, 228, 208))
            for a_ in (-.9, .3, 1.5): d.line((x + L, y - 40 * rip, x + L + 90 * rip * math.cos(a_), y - 40 * rip + 90 * rip * math.sin(a_)), fill=(190, 176, 146), width=4)
        if rot or dx or dy: lay = lay.rotate(rot, center=(540, 940), translate=(dx, dy), resample=Image.BICUBIC)
        c.alpha_composite(lay)
    piedra(c, 900, 668, peso)
    if tipx is not None: tip = tipx
    if tip and mano_ == "p": pluma(c, tip, T)
    elif tip and mano_ == "d": dedo12(c, tip, T, .8, manga=AZUL)
    return c, tip
def nombre20(us=None): return [(st, 1 if us is None else us[i]) for i, st in enumerate(N20)]
# ---- el parque
@lru_cache(4)
def _parque(blur=0, tarde=False):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im); r = random.Random(22)
    for y in range(H): k = clamp(y / 980); d.line((0, y, W, y), fill=(int(128 + 92 * k), int(196 + 44 * k), int(238 + 10 * k)))
    for cx, cy, s in ((240, 470, 1.0), (760, 600, .8), (980, 440, .6)):
        for dx_, dy_, rr in ((-90, 10, 60), (-30, -24, 80), (50, -8, 70), (110, 14, 52)): d.ellipse((cx + dx_ * s - rr * s, cy + dy_ * s - rr * s * .7, cx + dx_ * s + rr * s, cy + dy_ * s + rr * s * .7), fill=(255, 255, 255))
    for i in range(9):
        x = -60 + i * 150 + r.randint(-30, 30); h = r.randint(230, 360); g = r.randint(-14, 14); d.rectangle((x + 54, 930 - h * .3, x + 76, 990), fill=(96, 70, 50)); d.ellipse((x - 40, 930 - h, x + 170, 930 - h * .2), fill=(46 + g, 132 + g, 84 + g)); d.ellipse((x, 930 - h * 1.05, x + 120, 930 - h * .5), fill=(62 + g, 152 + g, 98 + g))
    for y in range(960, H): k = (y - 960) / (H - 960); d.line((0, y, W, y), fill=(int(108 - 26 * k), int(190 - 40 * k), int(98 - 26 * k)))
    d.polygon([(0, 1500), (0, 1380), (420, 1180), (760, 1090), (W, 1060), (W, 1130), (700, 1210), (360, 1420), (140, H), (0, H)], fill=(226, 206, 160))
    for i in range(46): x, y = r.randint(0, W), r.randint(1000, H); d.line((x, y, x + 5, y - 22), fill=(72, 150, 78), width=5)
    for x, y, col in ((120, 1080, (250, 220, 90)), (300, 1010, (250, 250, 250)), (620, 1300, (240, 130, 150)), (940, 1240, (250, 220, 90)), (860, 1420, (250, 250, 250))):
        for a_ in range(5): d.ellipse((x + 12 * math.cos(a_ * 1.256) - 8, y + 12 * math.sin(a_ * 1.256) - 8, x + 12 * math.cos(a_ * 1.256) + 8, y + 12 * math.sin(a_ * 1.256) + 8), fill=col)
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(240, 170, 60))
    # los columpios, al fondo
    d.ellipse((560, 1050, 1060, 1110), fill=(206, 186, 140))
    for x0, x1 in ((600, 560), (600, 650), (1010, 960), (1010, 1052)): d.line((x0, 660, x1, 1090), fill=(196, 60, 52), width=18)
    d.line((590, 660, 1020, 660), fill=(226, 72, 59), width=24)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    if tarde: im.alpha_composite(Image.new("RGBA", (W, H), (255, 190, 120, 50)))
    return im
def columpio(c, x, T, largo=300, ancho=62, fase=0.0, amp=.1, top=672, w=7):
    """Un columpio colgando del travesaño; devuelve dónde queda el asiento."""
    a = amp * math.sin(T * 1.9 + fase); sx, sy = x + largo * math.sin(a), top + largo * math.cos(a); d = ImageDraw.Draw(c)
    for k in (-1, 1): d.line((x + k * ancho * .8, top, sx + k * ancho, sy), fill=(90, 96, 110), width=w)
    d.rounded_rectangle((sx - ancho - 12, sy - 10, sx + ancho + 12, sy + 12), 8, fill=(250, 200, 70), outline=(150, 110, 30), width=4)
    return sx, sy
def bruno20(c, kind, hx, hy, s, T, lid=None):
    hab = lid is not None and talk(lid, T)
    if kind == "timido" and hab and int(T * 9) % 2 == 0: kind = "timido_hab"
    put(c, f"bruno_{kind}", hx, hy + 498 * s * BK, s * BK)
def banco(kind, hx, hy, s, T, lid=None, blur=9, tarde=False):
    """Mateo sentado en la banca: el respaldo de tablones detrás y el parque desenfocado."""
    c = _parque(blur, tarde).copy(); d = ImageDraw.Draw(c)
    for i in range(4):
        y = hy + (150 + i * 215) * s; d.rounded_rectangle((-40, y + 12, W + 40, y + 190 * s + 12), 30, fill=(24, 78, 74)); d.rounded_rectangle((-40, y, W + 40, y + 190 * s), 30, fill=TEAL if i % 2 == 0 else (56, 142, 132))
        for x in (90, W - 90): d.ellipse((x - 15, y + 95 * s - 15, x + 15, y + 95 * s + 15), fill=(180, 190, 196), outline=(60, 80, 84), width=4)
    mateo(c, kind, hx, hy, s, T, lid, blink=False)
    return c
def hoja_mini20(c, cx, cy, s, rot, us=None, garab=False):
    lay = _hoja20().copy()
    if us is not False: tinta(lay, nombre20(us))
    if garab: tinta(lay, [(GARAB20, 1), (GARAB20B, 1)], 16, (226, 130, 40))
    paste_rot(c, lay.crop((HX0 - 30, HY0 - 30, HX1 + 40, HY1 + 50)), cx, cy, s, rot)
def viento(c, T, t0, k=1.0, y0=640, y1=1260):
    d = ImageDraw.Draw(c)
    for i in range(7):
        q = ((T - t0) * 1.7 + i * .37) % 1; y = y0 + (y1 - y0) * ((i * 37) % 100) / 100; x = -200 + 1500 * q
        P = [(x + j * 34, y + 16 * math.sin(j * .7 + i)) for j in range(9)]; d.line(P, fill=(255, 255, 255), width=int(9 * k * math.sin(PI_ * q) + 2), joint="curve")
def hojas_arbol(c, T, t0, n=6):
    d = ImageDraw.Draw(c)
    for i in range(n):
        q = ((T - t0) * .9 + i / n) % 1; x = -80 + 1300 * q; y = 700 + ((i * 97) % 520) + 60 * math.sin(q * 9 + i); a = T * 6 + i
        d.polygon([(x + 26 * math.cos(a), y + 26 * math.sin(a)), (x + 12 * math.cos(a + 1.6), y + 12 * math.sin(a + 1.6)), (x - 26 * math.cos(a), y - 26 * math.sin(a)), (x - 12 * math.cos(a + 1.6), y - 12 * math.sin(a + 1.6))], fill=((226, 150, 50), (120, 180, 70), (240, 190, 60))[i % 3])

# ---------------------------------------------------------------- 1 · gancho: tu hijo por fin escribió su nombre en papel… y el niño que se burlaba de él le pidió ayuda
T_Y1 = WW("L01", "y") - .12; T_LEP = WW("L01", "le") - .1
@esc(0)
def gancho20(T, t0):
    us = [1] * 5 + tramos(T, -.1, T_Y1 - .25, 5); c, _ = mesa20(T, nombre20(us), "p", peso=1); c = view(c, 560, 960, 1.16 - .1 * u_(T, 0, 3.5))
    p = 1 + .05 * math.exp(-T * 6) * math.cos(T * 22); rotulo(c, "POR FIN: SU NOMBRE", 440, 378, 80, AMA, OL, -3, k=p)
    k = pop(T, WW("L01", "en") - .1, .22)
    if k > 0: rotulo(c, "EN PAPEL", 700, 498, 84, CREMA, OL, 3, k=k)
    return c
@esc(T_Y1)
def ayuda20(T, t0):
    c = _parque(9).copy(); x = 1250 - 690 * ease(u_(T, t0, .45)); bruno20(c, "timido", x, 800, 1.0, T); hoja_blanca_mini(c, x, 1190 + 5 * math.sin(T * 5), .5, -4)
    d = ImageDraw.Draw(c)
    for k_ in (-1, 1): d.ellipse((x + k_ * 225 - 50, 1150, x + k_ * 225 + 50, 1250), fill=(250, 214, 182), outline=OL, width=6)
    c = view(c, 540, 940, 1.0 + .1 * u_(T, t0, 2)); k = pop(T, t0 + .05, .22)
    if k > 0: rotulo(c, "…Y EL QUE SE BURLABA DE ÉL", 540, 385, 60, MORADO, CREMA, -3, k=k)
    k = pop(T, T_LEP, .22)
    if k > 0: rotulo(c, "¡LE PIDIÓ AYUDA!", 540, 505, 84, ROJO, CREMA, 3, k=k)
    return c

# ---------------------------------------------------------------- 2 · «¿Yo? ¿Enseñarle a Bruno?»
T_ENS = WW("L02", "enseñarle") - .1
@esc(S("L02") - .12)
def yo20(T, t0):
    c = banco("susto", 540, 900, 1.15 + .05 * u_(T, t0, 1), T, "L02"); k = pop(T, t0 + .05, .22)
    if k > 0: rotulo(c, "«¿YO?", 540, 390, 130, AMA, OL, -3, k=k)
    return c
@esc(T_ENS)
def ensenarle20(T, t0):
    c = banco("susto", 500, 960, 1.5 + .06 * u_(T, t0, 2), T, "L02"); k = pop(T, t0 + .05, .22)
    if k > 0: rotulo(c, "¿ENSEÑARLE A BRUNO?»", 540, 390, 76, CREMA, OL, 3, k=k)
    return c

# ---------------------------------------------------------------- 3 · le pediste que lo escribiera ya en papel. En la banca del parque, con la pluma de tu bolsa
T_ENLA = WW("L03", "en", 1) - .12; T_CON = WW("L03", "con") - .12
def banca_lejos(c, x, y, k=1.0):
    d = ImageDraw.Draw(c); q = lambda *v: tuple(a * k for a in v)
    for lx in (-250, 250): d.rectangle((x + (lx - 16) * k, y - 40 * k, x + (lx + 16) * k, y + 230 * k), fill=(40, 46, 60))
    for i in range(3): d.rounded_rectangle((x - 300 * k, y - (260 - i * 82) * k, x + 300 * k, y - (196 - i * 82) * k), 12, fill=TEAL if i % 2 == 0 else (56, 142, 132), outline=TEAL2, width=4)
    d.rounded_rectangle((x - 320 * k, y + 20 * k, x + 320 * k, y + 78 * k), 12, fill=TEAL, outline=TEAL2, width=4)
def sentado(c, capa, hx, hy, s, corte):
    t = Image.new("RGBA", (W, H), (0, 0, 0, 0)); put(t, capa, hx, hy + 498 * s, s); t.paste((0, 0, 0, 0), (0, int(corte), W, H)); c.alpha_composite(t)
    ImageDraw.Draw(c).rounded_rectangle((hx - 300, corte - 14, hx + 300, corte + 40), 12, fill=TEAL, outline=TEAL2, width=4)
@esc(S("L03") - .15)
def pediste20(T, t0):
    c = _parque().copy(); banca_lejos(c, 330, 1190, .9); sentado(c, "mateo_neutral", 330, 1010, .34, 1236)
    c = view(c, 540 - 160 * ease(u_(T, t0, 2.2)), 1020, 1.0 + .45 * ease(u_(T, t0, 2.2))); k = pop(T, t0 + .06, .22)
    if k > 0: rotulo(c, "«ESCRÍBELO YA EN PAPEL»", 540, 390, 66, AMA, OL, -3, k=k)
    return c
@esc(T_ENLA)
def enbanca20(T, t0):
    e = ease(u_(T, t0 + .05, .5)); c, _ = mesa20(T, (), dx=int(900 * (1 - e)), rot=14 * (1 - e)); c = view(c, 540, 940, 1.0 + .08 * u_(T, t0, 2)); k = pop(T, t0 + .05, .22)
    if k > 0: rotulo(c, "EN LA BANCA DEL PARQUE", 540, 395, 66, CREMA, OL, 3, k=k)
    return c
@lru_cache(1)
def _bolsa20():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.arc((300, 560, 780, 1080), 180, 360, fill=(150, 60, 84), width=44)
    d.rounded_rectangle((170, 850, 910, 1420), 110, fill=(214, 96, 124), outline=(130, 48, 72), width=10); d.rounded_rectangle((170, 850, 910, 1010), 80, fill=(190, 78, 106), outline=(130, 48, 72), width=10)
    d.ellipse((498, 960, 582, 1044), fill=(250, 212, 90), outline=(150, 110, 30), width=7)
    for x in range(230, 870, 60): d.line((x, 1040, x + 24, 1040), fill=(240, 150, 170), width=6)
    return im
def pluma_suelta(c, cx, cy, rot, k=1.0):
    t = Image.new("RGBA", (560, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.rounded_rectangle((90, 28, 540, 92), 30, fill=(26, 52, 130)); d.rounded_rectangle((96, 34, 534, 70), 22, fill=(52, 96, 210)); d.polygon([(90, 30), (20, 60), (90, 90)], fill=(196, 202, 214)); d.polygon([(40, 51), (4, 60), (40, 69)], fill=(90, 96, 110))
    d.rounded_rectangle((400, 14, 520, 32), 8, fill=(196, 202, 214)); paste_rot(c, t, cx, cy, k, rot)
@esc(T_CON)
def bolsa20(T, t0):
    c = borroso(_tabla().copy(), 5, 40); u = ease(u_(T, t0 + .1, .7)); pluma_suelta(c, 640 + 40 * u, 900 - 250 * u, 68 - 6 * u, 1.15); c.alpha_composite(_bolsa20())
    c = view(c, 560, 940, 1.05 + .1 * u_(T, t0, 2)); k = pop(T, t0 + .05, .22)
    if k > 0: rotulo(c, "CON LA PLUMA DE TU BOLSA", 540, 395, 62, (52, 96, 210), CREMA, -3, k=k)
    return c

# ---------------------------------------------------------------- 4 · la maestra quiere colgar su nombre en la puerta del salón. Escrito por él
T_ENLP = WW("L04", "en") - .12; T_ESC = WW("L04", "escrito") - .12
TARJ = [("ANA", 330, 760), ("LEO", 590, 770), ("SOFI", 850, 755), ("DANI", 330, 990), ("", 590, 1000), ("LUPE", 850, 985)]
@lru_cache(1)
def _puerta20():
    im = Image.new("RGBA", (W, H), (250, 232, 190, 255)); d = ImageDraw.Draw(im); r = random.Random(24)
    d.rectangle((0, 1560, W, H), fill=(206, 170, 120)); d.rectangle((0, 1540, W, 1566), fill=(170, 130, 86))
    d.rounded_rectangle((150, 330, 1040, 1560), 18, fill=(120, 78, 50)); d.rounded_rectangle((176, 356, 1014, 1560), 12, fill=(232, 120, 66)); d.rounded_rectangle((176, 356, 1014, 1560), 12, outline=(150, 70, 36), width=8)
    d.rounded_rectangle((430, 420, 760, 600), 20, fill=(190, 226, 240), outline=(150, 70, 36), width=10); d.text((595, 510), "SALÓN 2", font=font(F_BAL, 66), fill=(60, 90, 130), anchor="mm")
    d.ellipse((930, 1150, 990, 1210), fill=(250, 212, 90), outline=(150, 110, 30), width=6)
    d.line((210, 690, 980, 680), fill=(250, 250, 250), width=7); d.line((210, 920, 980, 910), fill=(250, 250, 250), width=7)
    cols = [(255, 214, 120), (170, 220, 250), (250, 180, 190), (180, 230, 170), (255, 253, 244), (220, 196, 250)]
    for i, (nm, x, y) in enumerate(TARJ):
        t = Image.new("RGBA", (240, 190), (0, 0, 0, 0)); dt = ImageDraw.Draw(t); dt.rounded_rectangle((6, 30, 234, 184), 14, fill=cols[i], outline=OL, width=6); dt.rectangle((104, 4, 136, 54), fill=(226, 72, 59), outline=OL, width=4)
        if nm: dt.text((120, 112), nm, font=font(F_HAND, 78), fill=(40, 60, 150), anchor="mm")
        t = t.rotate(r.uniform(-6, 6), resample=Image.BICUBIC, expand=True); im.alpha_composite(t, (x - t.width // 2, y - 110))
    return im
def _vacia(c, T, k=1.0):
    d = ImageDraw.Draw(c); p = 1 + .08 * math.sin(T * 9); d.rounded_rectangle((590 - 126 * p, 1008 - 86 * p, 590 + 126 * p, 1008 + 86 * p), 20, outline=ROJO, width=int(10 * k))
    tiza(c, "?", 590, 1010, 110 * k, ROJO, -6, f=F_BAL, stroke=3, borde=True)
@esc(S("L04") - .15)
def puerta20(T, t0):
    c = _puerta20().copy(); c = view(c, 590, 960, 1.0 + .12 * u_(T, t0, 2)); k = pop(T, t0 + .06, .22)
    if k > 0: rotulo(c, "LA MAESTRA QUIERE SU NOMBRE", 540, 388, 56, AMA, OL, -3, k=k)
    return c
@esc(T_ENLP)
def colgar20(T, t0):
    c = _puerta20().copy(); _vacia(c, T, pop(T, t0 + .3, .25)); c = view(c, 590, 900, 1.38 + .1 * u_(T, t0, 2)); k = pop(T, t0 + .05, .22)
    if k > 0: rotulo(c, "EN LA PUERTA DEL SALÓN", 540, 390, 66, CREMA, OL, 3, k=k)
    return c
@esc(T_ESC)
def porel20(T, t0):
    c = _puerta20().copy(); _vacia(c, T); c = view(c, 590, 1000, 2.0 + .15 * u_(T, t0, 2)); k = pop(T, t0 + .05, .22)
    if k > 0: rotulo(c, "ESCRITO POR ÉL", 540, 392, 96, ROJO, CREMA, -3, k=k)
    return c

# ---------------------------------------------------------------- 5 · primer intento: aprieta tanto que rompe la hoja
T_APR = WW("L05", "aprieta") - .12; T_ROM = WW("L05", "rompe") - .12
UM5 = .62; RIP = N20[0][int((len(N20[0]) - 1) * UM5)]
def _c5(T): return mesa20(T, [(N20[0], UM5 * u_(T, S("L05") + .15, T_ROM - S("L05") - .1))], "p", rip=pop(T, T_ROM + .05, .16), peso=1, tipx=RIP if T >= T_ROM else None)
@esc(S("L05") - .15)
def intento1_20(T, t0):
    c, _ = _c5(T); c = view(c, 420, 980, 1.25 + .1 * u_(T, t0, 2)); rotulo(c, "INTENTO 1", 400, 395, 100, AMA, OL, -3, k=pop(T, t0 + .05, .22) or .01)
    return c
@esc(T_APR, True)
def aprieta20(T, t0):
    c, tip = _c5(T); d = ImageDraw.Draw(c)
    if tip:
        for a_ in (2.6, 3.3, 4.0, 4.7): r0 = 34 + 8 * math.sin(T * 30); d.line((tip[0] + r0 * math.cos(a_), tip[1] + r0 * math.sin(a_), tip[0] + (r0 + 46) * math.cos(a_), tip[1] + (r0 + 46) * math.sin(a_)), fill=ROJO, width=9)
    c = view(c, 330, 1000, 1.85); rotulo(c, "APRIETA DEMASIADO…", 440, 395, 70, CREMA, OL, 3, k=pop(T, t0 + .05, .22) or .01)
    return c
@esc(T_ROM)
def rompe20(T, t0):
    c, _ = _c5(T); mal11(c, T, t0 + .3, 520, 800); c = view(c, 400, 990, 1.5 + .1 * u_(T, t0, 2)); k = pop(T, t0 + .04, .22)
    if k > 0: rotulo(c, "¡ROMPE LA HOJA!", 540, 395, 96, ROJO, CREMA, -3, k=k)
    return c

# ---------------------------------------------------------------- 6 · segundo: el viento se la lleva a media letra
T_VIE = WW("L06", "viento") - .12; T_SELA = WW("L06", "se") - .1; T_AMED = WW("L06", "a") - .1
def _us6(T): return [1, 1, 1] + [u_(T, S("L06") + .05, T_SELA - S("L06") - .1), 0, 0, 0, 0, 0, 0]
@esc(S("L06") - .15)
def intento2_20(T, t0):
    q = T >= T_VIE; c, _ = mesa20(T, nombre20(_us6(T)), "p", rot=(2.5 * math.sin(T * 34) if q else 0), dx=(int(8 * math.sin(T * 27)) if q else 0))
    if q: viento(c, T, T_VIE)
    c = view(c, 470, 980, 1.3 + .06 * u_(T, t0, 2))
    if not q: rotulo(c, "INTENTO 2", 400, 395, 100, AMA, OL, 3, k=pop(T, t0 + .05, .22) or .01)
    else: rotulo(c, "EL VIENTO…", 400, 395, 96, CREMA, OL, -3, k=pop(T, T_VIE, .22) or .01)
    return c
TIP6 = N20[3][len(N20[3]) // 2]
@esc(T_SELA, True)
def vuela20(T, t0):
    e = u_(T, t0, 1.7) ** 1.7; c, _ = mesa20(T, nombre20(_us6(T_SELA)), dx=int(1250 * e), dy=int(-760 * e), rot=-70 * e); viento(c, T, T_VIE); hojas_arbol(c, T, t0 - .4)
    pluma(c, (TIP6[0] + 6 * math.sin(T * 20), TIP6[1] - 30 * u_(T, t0, .3)), T); c = view(c, 540, 960, 1.12)
    rotulo(c, "¡SE LA LLEVA!", 420, 395, 100, ROJO, CREMA, 3, k=pop(T, t0 + .04, .22) or .01)
    return c
@esc(T_AMED)
def cielo20(T, t0):
    c = _parque().copy(); u = u_(T, t0 - .2, 1.9); x = 260 + 720 * u; y = 900 - 420 * math.sin(PI_ * u * .8); hoja_mini20(c, x, y, .26, -30 - 300 * u, _us6(T_SELA)); viento(c, T, T_VIE, .8, 520, 1000); hojas_arbol(c, T, t0 - 1, 5)
    banca_lejos(c, 340, 1250, .8); sentado(c, "mateo_susto", 340, 1085, .32, 1290)
    c = view(c, 500 + 120 * u, 940, 1.15); k = pop(T, t0 + .05, .22)
    if k > 0: rotulo(c, "…A MEDIA LETRA", 540, 392, 86, AMA, OL, -3, k=k)
    return c

# ---------------------------------------------------------------- 7 · «¡En el vidrio era más fácil!»
T_VID = WW("L07", "vidrio") - .1
def mini_vidrio(c, cx, cy, k):
    if k <= 0: return
    t = Image.new("RGBA", (460, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(t); d.rounded_rectangle((6, 6, 454, 324), 60, fill=(26, 28, 38)); d.rounded_rectangle((26, 26, 434, 304), 44, fill=(214, 226, 236))
    d.text((230, 165), "MATEO", font=font(F_HAND, 120), fill=(96, 130, 160), anchor="mm"); paste_rot(c, t, cx, cy, k, 5)
@esc(S("L07") - .12)
def vidrio20(T, t0):
    q = T >= T_VID; c = banco("enojado", 380 if q else 540, 930 - 10 * abs(math.sin(T * 9)), 1.15 + .05 * u_(T, t0, 2), T, "L07"); k = pop(T, T_VID, .25)
    if k > 0:
        d = ImageDraw.Draw(c)
        for i, (x, y, r) in enumerate(((640, 800, 16), (690, 740, 24))): d.ellipse((x - r * k, y - r * k, x + r * k, y + r * k), fill=CREMA, outline=OL, width=5)
        mini_vidrio(c, 830, 640, k * .9)
    rotulo(c, "«¡EN EL VIDRIO ERA MÁS FÁCIL!»", 540, 390, 56, AMA, OL, -3, k=pop(T, t0 + .05, .22) or .01)
    return c

# ---------------------------------------------------------------- 8 · el truco: primero con el dedo, sin pluma. Después la pluma sigue el mismo camino (se dice MIENTRAS lo hace)
T_PRIM = WW("L08", "primero") - .12; T_SIN = WW("L08", "sin") - .12; T_DESP = WW("L08", "después") - .12; T_SIG = WW("L08", "sigue") - .12; T_FIN8 = S("L09") - .16
def _ug(T): return u_(T, T_PRIM + .1, T_DESP - T_PRIM - .15)
def _us8(T): return tramos(T, T_DESP + .12, T_FIN8, 10, .02)
@esc(S("L08") - .15)
def truco20(T, t0):
    c, _ = mesa20(T, (), peso=pop(T, t0 + .12, .25)); c = view(c, 540, 940, 1.0 + .12 * u_(T, t0, 1.2)); rotulo(c, "EL TRUCO", 540, 395, 120, ROJO, CREMA, -3, k=pop(T, t0 + .05, .22) or .01)
    return c
@esc(T_PRIM, True)
def dedo20(T, t0):
    c, tip = mesa20(T, (), "d", ghost=_ug(T), peso=1); x = tip[0] if tip else 872; c = view(c, 270 + x * .5, 990, 1.5)
    rotulo(c, "1 · PRIMERO CON EL DEDO", 440, 392, 64, AMA, OL, 3, k=pop(T, t0 + .05, .22) or .01)
    k = pop(T, T_SIN, .22)
    if k > 0: rotulo(c, "SIN PLUMA", 700, 502, 70, CREMA, OL, -3, k=k)
    return c
@esc(T_DESP, True)
def pluma20(T, t0):
    c, tip = mesa20(T, nombre20(_us8(T)), "p", ghost=1, peso=1); x = tip[0] if tip else 872
    c = view(c, 250 + x * .52, 1000, 1.62) if T < T_SIG else view(c, 600, 960, 1.22 + .05 * u_(T, T_SIG, 2))
    rotulo(c, "2 · DESPUÉS, LA PLUMA", 430, 392, 68, (52, 96, 210), CREMA, -3, k=pop(T, t0 + .05, .22) or .01)
    k = pop(T, T_SIG, .22)
    if k > 0: rotulo(c, "SIGUE EL MISMO CAMINO", 600, 502, 60, CREMA, OL, 3, k=k)
    return c

# ---------------------------------------------------------------- 9 · «¡Me salió! ¡En papel de verdad!»
T_EN9 = WW("L09", "en") - .1
@esc(S("L09") - .12)
def salio20(T, t0):
    c = banco("feliz", 540, 900 - 26 * abs(math.sin(T * 9)), 1.25 + .06 * u_(T, t0, 2), T, "L09"); k = pop(T, t0 + .05, .22)
    if k > 0: rotulo(c, "«¡ME SALIÓ!", 540, 390, 124, AMA, OL, -3, k=k)
    return c
@esc(T_EN9)
def verdad20(T, t0):
    c, _ = mesa20(T, nombre20(), peso=1); chispas(c, 540, 960, T, t0 + .05, 8, 440, 201); c = view(c, 540, 950, 1.0 + .14 * u_(T, t0, 2)); k = pop(T, t0 + .04, .22)
    if k > 0: rotulo(c, "¡EN PAPEL DE VERDAD!»", 540, 395, 74, VERDE_C, CREMA, 3, k=k)
    return c

# ---------------------------------------------------------------- 10 · su nombre. En tinta. Ya no se borra
T_ENT = WW("L10", "en") - .12; T_YANO = WW("L10", "ya") - .12
@esc(S("L10") - .15, True)
def sunombre20(T, t0):
    c, _ = mesa20(T, nombre20(), peso=1); u = ease(u_(T, t0, T_ENT - t0)); c = view(c, 360 + 380 * u, 980, 1.7); rotulo(c, "SU NOMBRE", 540, 395, 110, CREMA, OL, -3, k=pop(T, t0 + .05, .22) or .01)
    return c
@esc(T_ENT)
def entinta20(T, t0):
    c, _ = mesa20(T, nombre20(), peso=1); d = ImageDraw.Draw(c); x = 300 + 700 * ((T - t0) * .8 % 1)      # un brillo que recorre la tinta
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).polygon([(x, 800), (x + 70, 800), (x - 40, 1130), (x - 110, 1130)], fill=(255, 255, 255, 90)); c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10)))
    c = view(c, 640, 990, 1.75 + .12 * u_(T, t0, 1.5)); k = pop(T, t0 + .05, .22)
    if k > 0: rotulo(c, "EN TINTA", 540, 395, 124, (52, 96, 210), CREMA, 3, k=k)
    return c
@esc(T_YANO)
def noborra20(T, t0):
    x = 540 + 300 * math.sin((T - t0) * 8); c, _ = mesa20(T, nombre20(), "d", peso=1, tipx=(x, 985)); k = pop(T, t0 + .75, .25)
    if k > 0:
        d = ImageDraw.Draw(c); r = 70 * k; d.ellipse((880 - r, 760 - r, 880 + r, 760 + r), fill=VERDE_C, outline=OL, width=6); d.line([(880 - r * .45, 760), (880 - r * .1, 760 + r * .38), (880 + r * .5, 760 - r * .34)], fill=CREMA, width=int(16 * k), joint="curve")
    c = view(c, 540, 960, 1.18 + .06 * u_(T, t0, 2)); k = pop(T, t0 + .05, .22)
    if k > 0: rotulo(c, "YA NO SE BORRA", 540, 395, 92, VERDE_C, CREMA, -3, k=k)
    return c

# ---------------------------------------------------------------- 11 · y entonces lo ves. Bruno. Lleva un rato mirando desde los columpios
T_BRU = WW("L11", "bruno") - .12; T_LLE = WW("L11", "lleva") - .12; T_DES = WW("L11", "desde") - .12
def bruno_columpio(c, T, x, s, largo, amp=.06, hoja=True, lid=None, top=672):
    sx, sy = columpio(c, x, T, largo, 150 * s, 0, amp, top, max(5, int(16 * s))); d = ImageDraw.Draw(c)
    for k_ in (-1, 1):                           # las piernas colgando y los tenis
        d.rounded_rectangle((sx + k_ * 62 * s - 46 * s, sy, sx + k_ * 62 * s + 46 * s, sy + 190 * s), int(30 * s), fill=(58, 78, 140), outline=OL, width=max(2, int(6 * s))); d.rounded_rectangle((sx + k_ * 62 * s - 54 * s, sy + 170 * s, sx + k_ * 62 * s + 62 * s, sy + 236 * s), int(26 * s), fill=CREMA, outline=OL, width=max(2, int(6 * s)))
    t = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bruno20(t, "timido", sx, sy - 520 * s, s * .9, T, lid); t.paste((0, 0, 0, 0), (0, int(sy + 4), W, H)); c.alpha_composite(t)
    d.rounded_rectangle((sx - 190 * s, sy - 16 * s, sx + 190 * s, sy + 18 * s), 8, fill=(250, 200, 70), outline=(150, 110, 30), width=4)
    if hoja: hoja_blanca_mini(c, sx, sy - 130 * s, .42 * s, -5)
    return sx, sy
@esc(S("L11") - .15)
def loves20(T, t0):
    c = _parque().copy(); columpio(c, 690, T, 300, 60, 1.2, .16); bruno_columpio(c, T, 900, .3, 300, .05, hoja=False)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); d.rounded_rectangle((-60, 1500, 520, 1600), 30, fill=TEAL); d.rounded_rectangle((-60, 1620, 520, 1720), 30, fill=(56, 142, 132)); c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(8)))
    u = ease(u_(T, t0, T_BRU - t0)); c = view(c, 540 + 300 * u, 940 - 20 * u, 1.0 + .75 * u); k = pop(T, t0 + .06, .22)
    if k > 0: rotulo(c, "Y ENTONCES LO VES…", 540, 392, 74, CREMA, OL, -3, k=k)
    return c
@esc(T_BRU)
def bruno_cara20(T, t0):
    c = _parque(10).copy(); d = ImageDraw.Draw(c)
    for x in (150, 930): d.line((x, 0, x - 20 + 40 * (x > 540), H), fill=(90, 96, 110), width=22)
    bruno20(c, "timido", 540, 900, 1.2 + .06 * u_(T, t0, 2), T); k = pop(T, t0 + .04, .22)
    if k > 0: rotulo(c, "BRUNO", 540, 392, 150, MORADO, CREMA, 3, k=k)
    return c
@esc(T_LLE)
def rato20(T, t0):
    c = _parque(4).copy(); d = ImageDraw.Draw(c); d.line((0, 500, W, 500), fill=(226, 72, 59), width=40)
    columpio(c, 200, T, 640, 120, 1.2, .12, 500, 12); bruno_columpio(c, T, 620, 1.0, 780, .05, top=500); c = view(c, 590, 940, 1.0 + .12 * u_(T, t0, 3)); k = pop(T, t0 + .05, .22)
    if k > 0: rotulo(c, "LLEVA UN RATO MIRANDO", 540, 392, 66, AMA, OL, -3, k=k)
    return c

# ---------------------------------------------------------------- 12 · «¿Me escribes el mío? Yo no sé hacerlo.»
T_YO12 = WW("L12", "yo") - .1
GARAB20 = _poli([(300, 1080), (330, 820), (470, 800), (380, 950), (520, 980), (330, 1100), (430, 1010), (300, 900)], 9, 941, 7); GARAB20B = _poli([(600, 860), (760, 1090), (640, 1060), (800, 880)], 8, 942, 7)
@esc(S("L12") - .12)
def mio20(T, t0):
    c = _parque(10).copy(); bruno20(c, "timido", 540, 800, 1.0 + .04 * u_(T, t0, 2), T, "L12"); hoja_blanca_mini(c, 540, 1215 + 5 * math.sin(T * 5), .5, 4); d = ImageDraw.Draw(c)
    for k_ in (-1, 1): d.ellipse((540 + k_ * 225 - 50, 1170, 540 + k_ * 225 + 50, 1270), fill=(250, 214, 182), outline=OL, width=6)
    k = pop(T, t0 + .05, .22)
    if k > 0: rotulo(c, "«¿ME ESCRIBES EL MÍO?", 540, 390, 70, MORADO, CREMA, -3, k=k)
    return c
@esc(T_YO12)
def nose20(T, t0):
    c = borroso(_parque(10).copy(), 2, 50); hoja_mini20(c, 540, 960, .92, -4, False, True); mal11(c, T, t0 + .35, 860, 760); d = ImageDraw.Draw(c)
    for x, y in ((150, 1150), (930, 1130)): d.ellipse((x - 70, y - 70, x + 70, y + 70), fill=(250, 214, 182), outline=OL, width=7); d.rounded_rectangle((x - 80 + (120 if x > 540 else -160), y + 10, x + 80 + (160 if x > 540 else -120), y + 150), 50, fill=MORADO, outline=OL, width=7)
    c = view(c, 540, 950, 1.0 + .12 * u_(T, t0, 2)); k = pop(T, t0 + .05, .22)
    if k > 0: rotulo(c, "YO NO SÉ HACERLO»", 540, 390, 80, CREMA, OL, 3, k=k)
    return c

# ---------------------------------------------------------------- 13 · por eso se reía. Él tampoco sabía
T_EL13 = WW("L13", "él") - .12
@esc(S("L13") - .15)
def reia20(T, t0):
    c = Image.new("RGBA", (W, H), (196, 170, 130, 255)); put(c, "bruno_rie" if int(T * 8) % 2 == 0 else "bruno_rie2", 540, 930 + 498 * 1.05 * BK + 8 * math.sin(T * 18), 1.05 * BK)
    for i, (x, y, rr) in enumerate(((170, 620, -14), (930, 640, 12), (160, 1180, 8))):
        k = pop(T, t0 + .1 + i * .18, .2)
        if k > 0: tiza(c, "JA", x, y, 120 * k, CREMA, rr, f=F_BAL, stroke=4, borde=True)
    c.alpha_composite(Image.new("RGBA", (W, H), (120, 84, 40, 70))); c = view(c, 540, 930, 1.0 + .1 * u_(T, t0, 2)); k = pop(T, t0 + .05, .22)
    if k > 0: rotulo(c, "POR ESO SE REÍA…", 540, 390, 84, CREMA, OL, -3, k=k)
    return c
@esc(T_EL13)
def tampoco20(T, t0):
    c = _parque(10, True).copy(); bruno20(c, "timido", 540, 900, 1.1 + .14 * u_(T, t0, 2.5), T); k = pop(T, t0 + .05, .22)
    if k > 0: rotulo(c, "ÉL TAMPOCO SABÍA", 540, 390, 84, ROJO, CREMA, 3, k=k)
    return c

# ---------------------------------------------------------------- 14 · «Mami… ¿le enseño?»
T_LE14 = WW("L14", "le") - .1
@esc(S("L14") - .12)
def mami20(T, t0):
    c = banco("timido", 540, 900, 1.2 + .05 * u_(T, t0, 2), T, "L14", tarde=True); k = pop(T, t0 + .05, .22)
    if k > 0: rotulo(c, "«MAMI…", 540, 390, 120, AMA, OL, -3, k=k)
    return c
@esc(T_LE14)
def leenseno20(T, t0):
    c = _parque(9, True).copy(); bruno20(c, "timido", 800, 840, .8, T); mateo(c, "timido", 290, 900, .92, T, "L14", blink=False); pluma_suelta(c, 590, 1190 + 6 * math.sin(T * 5), -24, .8)
    c = view(c, 540, 950, 1.0 + .1 * u_(T, t0, 2)); k = pop(T, t0 + .05, .22)
    if k > 0: rotulo(c, "¿LE ENSEÑO?»", 540, 390, 116, CREMA, OL, 3, k=k)
    return c

# ---------------------------------------------------------------- 15 · ¿dejas que le enseñe… o primero que Bruno pida perdón? (acaba aquí)
T_Q = S("L15") - .1; T_O15 = WW("L15", "o") - .12
def _chips(c, T):
    k = pop(T, T_Q + .05, .25)
    if k > 0: rotulo(c, "¿DEJAS QUE LE ENSEÑE…", 540, 385, 70, (52, 96, 210), CREMA, -3, k=k)
    k = pop(T, T_O15, .25)
    if k > 0: rotulo(c, "…O PRIMERO QUE PIDA PERDÓN?", 540, 505, 56, ROJO, CREMA, 3, k=k)
@esc(T_Q)
def ensene20(T, t0):
    c = _tabla().copy(); hoja_mini20(c, 330, 900, .52, -8); hoja_blanca_mini(c, 780, 1010, .5, 6); u = ease(u_(T, t0 + .1, 1.2)); pluma_suelta(c, 420 + 200 * u, 1180 - 60 * u, -150 + 10 * math.sin(T * 4), 1.0)
    d = ImageDraw.Draw(c); r = 60 + 10 * math.sin(T * 8); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse((780 - r * 3, 1010 - r * 2.2, 780 + r * 3, 1010 + r * 2.2), outline=AMA + (220,), width=12); c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3)))
    c = view(c, 550, 1000, 1.05 + .08 * u_(T, t0, 2)); _chips(c, T)
    return c
@esc(T_O15)
def perdon20(T, t0):
    c = _parque(10, True).copy(); bruno20(c, "timido", 540, 960, 1.1 + .07 * u_(T, t0, 2), T); _chips(c, T)
    return c

DIA_T[:] = []
SC.sort(key=lambda x: x[0])
SCENES = [(t, f) for t, f, s_ in SC]; SUAVES = {t for t, f, s_ in SC if s_}
IMPACTS = [.05, T_LEP, T_ROM + .08, T_SELA + .1, T_FIN8, T_EN9, T_YANO + .75, T_BRU, T_EL13, T_O15]

def hblur(im, k):
    if k < 2: return im
    return im.resize((max(1, W // k), H), Image.BILINEAR).resize((W, H), Image.BILINEAR)

TW = .16
def frame(T):
    idx = max(i for i, (t, f) in enumerate(SCENES) if T >= t)
    t0, fn = SCENES[idx]; c = fn(T, t0)
    u = (T - t0) / TW
    if idx > 0 and u < 1 and t0 not in SUAVES:      # barrido rápido entre escenas (nunca fundido a negro)
        e = ease(u); pt, pf = SCENES[idx - 1]; prev = pf(T, pt); k = int(2 + 20 * math.sin(PI_ * u))
        canvas = Image.new("RGBA", (W, H), PIZ2 + (255,))
        canvas.alpha_composite(hblur(prev, k), (int(-W * e), 0)); canvas.alpha_composite(hblur(c, k), (int(W * (1 - e)), 0))
        c = canvas
    punch = sum(.028 * math.exp(-(T - ch[0]) * 9) for ch in CH if 0 <= T - ch[0] < .5)
    zz = 1 + punch
    amp = sum(15 * math.exp(-(T - ti) * 7) for ti in IMPACTS if 0 <= T - ti < .6)
    if zz > 1.002 or amp > .6:
        zz += .035 if amp > .6 else 0
        cc = c.resize((int(W * zz), int(H * zz)), Image.BILINEAR)
        ox = (cc.width - W) / 2 + amp * math.sin(T * 95); oy = (cc.height - H) / 2 + amp * math.cos(T * 71)
        c = cc.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
    draw_hud(c, T); draw_caption(c, T)
    return c.convert("RGB")

def render_scene(i, out):
    t0 = SCENES[i][0]; t1 = SCENES[i + 1][0] if i + 1 < len(SCENES) else TOTAL
    f0, f1 = round(t0 * FPS), round(t1 * FPS); tmp = out + ".part.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(f0, f1): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.replace(tmp, out)

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "still":
        for t in sys.argv[2:]: frame(float(t)).save(os.path.join(TMP, f"f_{float(t):06.2f}.jpg"), quality=86)
    elif cmd == "info":
        print(json.dumps({k: [round(a, 2), round(b, 2)] for k, (a, b) in TL.items()}), round(TOTAL, 2))
        print(len(SCENES), [(round(t, 2), f.__name__) for t, f in SCENES])
    elif cmd == "mid":
        for i, (t, f) in enumerate(SCENES):
            t1 = SCENES[i + 1][0] if i + 1 < len(SCENES) else TOTAL; frame(t + (t1 - t) * .72).save(os.path.join(TMP, f"m{i:02d}_{f.__name__}.jpg"), quality=80)
    elif cmd == "scenes":
        from multiprocessing import Pool
        ids = [int(x) for x in sys.argv[2:]] or list(range(len(SCENES)))
        with Pool(2) as pool: pool.starmap(render_scene, [(i, os.path.join(TMP, f"s{i:02d}.mp4")) for i in ids])




