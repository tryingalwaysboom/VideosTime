"""Cuenta nueva · «La carta de Mateo» · DÍA 3 — La abuela (render, episodio 208). Cabeza heredada del Día 2 (206). Base heredada: DÍA 15 — La mitad (ganó DEJAS QUE TOMÁS AYUDE).
Mundo visual nuevo (pizarra verde, tiza amarilla, rojo de corrección), barra FALTAN X DÍAS + imanes M-A-T-E-O,
subtítulos palabra a palabra y cierre con dos tarjetas de una palabra.
Uso: python3 render_d1.py still 1 5 | scenes [i...] | info"""
import os, sys, math, json, subprocess, random
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_d208"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_d208")
sys.path.insert(0, HERE)
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import ImageOps
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

R.LAY = os.path.join(HERE, "layers"); R.layer.cache_clear(); R.scaled.cache_clear()
TMP = os.path.join(HERE, "tmp_d208"); os.makedirs(TMP, exist_ok=True)
W, H, FPS = R.W, R.H, R.FPS
put, ease, clamp, back, font, mouth, bg = R.put, R.ease, R.clamp, R.back, R.font, R.mouth, R.bg
F_ANTON = R.F_ANTON
MF = os.path.join(HERE, "..", "mateo-pov", "fonts")
F_HAND = os.path.join(MF, "Caveat.ttf"); F_BAL = os.path.join(MF, "Baloo2-ExtraBold.ttf"); F_AND = os.path.join(MF, "Andika-Bold.ttf")
PI_ = math.pi
OL = (29, 22, 48); PIZ = (36, 82, 66); PIZ2 = (25, 60, 48); TIZA = (246, 244, 232); AMA = (255, 212, 84)
ROJO = (226, 72, 59); CREMA = (255, 253, 244); AZUL = (63, 127, 208); MADERA = (176, 122, 72)
DIAS_FALTAN = 3; LETRAS_ON = "NADA"

# ---------------------------------------------------------------- tiempos
R.GAP.clear()
BASE = {f"L{i:02d}": .25 for i in range(2, 16)}; BASE.update({"L04": .3, "L05": .7, "L06": .3, "L07": 1.6, "L08": .8, "L09": 1.6, "L10": .3, "L11": .6, "L12": .3, "L13": .6, "L14": .3, "L15": .7})
FLEX = tuple(f"L{i:02d}" for i in range(2, 16))
COLA = .35
R.GAP.update(BASE); _tl, _ = R.timeline(); _fin = _tl["L15"][1] - .1 + COLA
OBJ = max(64.0, float(math.ceil(_fin)))                                                 # segundos enteros, sin relleno (guía, 26 nov)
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


# ================================================================ «LA CARTA DE MATEO» · DÍA 1 — «Empezó por el final»
# Mundo visual nuevo (guía de la serie): noche azul, luz dorada del árbol, motas de luz, rótulos de etiqueta de regalo,
# barra con los huecos de la carta y «faltan N noches», Mateo con suéter navideño. Nada de pizarra, bata ni cartulina.
from PIL import ImageChops
NOCHE = (16, 24, 62); NOCHE2 = (34, 34, 86); ORO = (255, 206, 96); ORO_D = (214, 150, 40); ROJO_N = (204, 44, 52); VERDE_N = (36, 122, 84); PAPEL = (253, 246, 228); GRAF = (56, 58, 84)
ROSA_M = (236, 128, 150); NOCHES = 13 - DIAS_FALTAN
def tramos(T, t0, t1, n, g=.04):
    d = (t1 - t0) / n; return [u_(T, t0 + i * d, max(.08, d - g)) for i in range(n)]
def rotulo(c, s, cx, cy, size, fill=CREMA, fg=OL, rot=0, f=None, pad=22, k=1.0):
    """Etiqueta de regalo: punta a la izquierda, ojal y cordón dorado."""
    if k <= 0: return
    f_ = font(f or F_BAL, size * k); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    tw = d.textlength(s, font=f_); h = size * k * 1.3; x0 = cx - tw / 2 - pad - 40 * k; x1 = cx + tw / 2 + pad
    P = [(x0 + 34 * k, cy - h / 2), (x1, cy - h / 2), (x1, cy + h / 2), (x0 + 34 * k, cy + h / 2), (x0, cy)]
    d.polygon([(x + 5, y + 8) for x, y in P], fill=(6, 8, 30, 120)); d.polygon(P, fill=fill + (255,)); d.line(P + [P[0]], fill=ORO_D + (255,), width=max(3, int(5 * k)), joint="curve")
    d.line((x0 + 30 * k, cy, x0 - 26 * k, cy - 34 * k), fill=ORO + (255,), width=max(3, int(5 * k))); r = 9 * k; d.ellipse((x0 + 30 * k - r, cy - r, x0 + 30 * k + r, cy + r), fill=NOCHE + (255,), outline=ORO_D + (255,), width=3)
    d.text((cx + 8 * k, cy), s, font=f_, fill=fg + (255,), anchor="mm")
    if rot: lay = lay.rotate(rot, center=(cx, cy), resample=Image.BICUBIC)
    c.alpha_composite(lay)
PALABRAS = (4, 4, 2, 4, 1, 4)          # NADA PARA MÍ. TRAE A PAPÁ. — huecos; ninguna letra se destapa antes de que Mateo la escriba
def _barra_img(n, on):
    K = 3; w, h = 650, 108; im = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    k = lambda v: tuple(int(x * K) for x in v); F = lambda p, s: font(p, s * K)
    d.rounded_rectangle(k((0, 0, 650, 108)), 54 * K, fill=(14, 20, 54, 242), outline=ORO + (190,), width=2 * K)
    d.ellipse(k((8, 8, 100, 100)), fill=ROJO_N + (255,), outline=ORO + (255,), width=2 * K); d.text(k((54, 62)), str(n), font=F(F_ANTON, 46), fill=CREMA, anchor="mm"); d.text(k((54, 26)), "DÍA", font=F(PB, 15), fill=CREMA, anchor="mm")
    d.text(k((118, 25)), "LA CARTA DE MATEO A SANTA", font=F(PB, 15), fill=(255, 255, 255, 210), anchor="lm"); x = 118
    for i, nl in enumerate(PALABRAS):
        for j in range(nl): d.rounded_rectangle(k((x, 80, x + 10, 85)), 2 * K, fill=ORO + (235,)); x += 13
        if i in (2, 5): d.ellipse(k((x - 1, 79, x + 5, 85)), fill=CREMA + (240,))
        x += 9
    d.line(k((424, 26, 424, 82)), fill=(255, 255, 255, 60), width=2 * K)
    d.text(k((534, 42)), f"faltan {NOCHES}", font=F(F_HAND, 40), fill=ORO, anchor="mm"); d.text(k((534, 74)), "noches", font=F(F_HAND, 40), fill=ORO, anchor="mm")
    w, h = int(w * 1.2), int(h * 1.2); im = im.resize((w, h), Image.LANCZOS); pad = 24; o = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    a = Image.new("L", o.size, 0); a.paste(im.split()[3].point(lambda v: v * 70 // 255), (pad, pad + 7)); a = a.filter(ImageFilter.GaussianBlur(9))
    o.paste((0, 0, 0, 255), (0, 0), a); o.alpha_composite(im, (pad, pad)); return o
_BARRAS.clear()
def motas(c, T, n=22):
    """Motas de luz dorada que flotan hacia arriba y parpadean."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = random.Random(101)
    for i in range(n):
        x0, y0, sp, ph, rr = r.uniform(0, W), r.uniform(0, H), r.uniform(18, 46), r.uniform(0, 6.28), r.uniform(5, 13)
        x = x0 + 26 * math.sin(T * .7 + ph); y = (y0 - T * sp) % H; a = int(120 + 110 * math.sin(T * 2.2 + ph))
        d.ellipse((x - rr * 2.2, y - rr * 2.2, x + rr * 2.2, y + rr * 2.2), fill=ORO + (max(0, a // 5),)); d.ellipse((x - rr * .6, y - rr * .6, x + rr * .6, y + rr * .6), fill=(255, 240, 200, max(0, a)))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2)))
_hud_base = draw_hud
def draw_hud(c, T): motas(c, T); _hud_base(c, T)
def nav(c, kind, hx, hy, s, T, lid=None):
    hab = lid is not None and talk(lid, T)
    put(c, f"nav_{kind}_hab" if hab else f"nav_{kind}", hx, hy + 498 * s, s)
    if hab: mouth(c, hx, hy + 150 * s, T, True, int(26 * s))
def luces(d, pts, T, r=15, k=1.0):
    cols = (ORO, (255, 90, 80), (110, 220, 140), (120, 180, 255))
    for i, (x, y) in enumerate(pts):
        a = .55 + .45 * math.sin(T * 3.1 + i * 1.7); col = cols[i % 4]; R_ = r * k
        d.ellipse((x - R_ * 3, y - R_ * 3, x + R_ * 3, y + R_ * 3), fill=col + (int(60 * a),)); d.ellipse((x - R_, y - R_, x + R_, y + R_), fill=tuple(min(255, v + 60) for v in col) + (int(255 * (.6 + .4 * a)),))
# ---- la sala de noche: pared azul, el árbol a medio poner, la caja de esferas y la lámpara
ARBOL = [(790 + 150 * math.sin(i * 2.4) * (.3 + i / 16), 1180 - i * 34) for i in range(0, 11)]
@lru_cache(4)
def _sala(blur=0):
    im = Image.new("RGBA", (W, H), NOCHE + (255,)); d = ImageDraw.Draw(im)
    for y in range(H): k = y / H; d.line((0, y, W, y), fill=(int(20 + 26 * k), int(28 + 14 * k), int(70 + 26 * k)))
    d.rectangle((0, 1420, W, H), fill=(60, 36, 44)); d.rectangle((0, 1420, W, 1440), fill=(40, 22, 32))
    d.ellipse((-200, 1500, 900, 1900), fill=(150, 34, 46)); d.ellipse((-150, 1530, 850, 1870), outline=(240, 214, 160), width=10)          # el tapete
    d.rectangle((60, 520, 420, 980), fill=(10, 14, 44)); d.rectangle((60, 520, 420, 980), outline=(214, 190, 150), width=16); d.line((240, 520, 240, 980), fill=(214, 190, 150), width=10); d.line((60, 750, 420, 750), fill=(214, 190, 150), width=10)   # la ventana
    for x, y in ((120, 600), (330, 640), (170, 860), (360, 900)): d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(255, 250, 220))
    for i, (yy, ww) in enumerate(((1280, 330), (1120, 280), (960, 226), (810, 170), (680, 112))):                                        # el árbol
        d.polygon([(790 - ww, yy), (790, yy - 300), (790 + ww, yy)], fill=(24 + i * 3, 98 + i * 6, 70 + i * 3))
    d.rectangle((760, 1280, 820, 1430), fill=(92, 60, 44)); d.rounded_rectangle((560, 1340, 760, 1470), 14, fill=(170, 120, 70), outline=(110, 74, 40), width=7)
    for i, col in enumerate(((226, 60, 60), ORO, (80, 150, 230))): d.ellipse((580 + i * 58, 1310, 632 + i * 58, 1362), fill=col, outline=(30, 20, 40), width=4)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(g); dg.ellipse((440, 760, 1240, 1560), fill=(255, 190, 90, 70)); dg.ellipse((-300, 200, 500, 1000), fill=(90, 120, 255, 40)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return im
def sala(kind, hx, hy, s, T, lid=None, blur=7, z=1.0):
    c = _sala(blur).copy(); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); luces(ImageDraw.Draw(lay), ARBOL, T, 13); c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3 + blur * .4)))
    nav(c, kind, hx, hy, s, T, lid)
    return c
# ---- la carta, vista desde arriba: sobre el tapete, apoyada en un cuento
CX0, CY0, CX1, CY1 = 110, 560, 970, 1300
@lru_cache(1)
def _tapete():
    im = Image.new("RGBA", (W, H), (132, 28, 42, 255)); d = ImageDraw.Draw(im); r = random.Random(102)
    for i in range(900): x, y = r.randint(0, W), r.randint(0, H); d.line((x, y, x + r.randint(-8, 8), y + r.randint(8, 22)), fill=(r.randint(112, 150), r.randint(20, 40), r.randint(34, 54)), width=3)
    for y0 in (150, 1700):
        d.rectangle((0, y0, W, y0 + 70), fill=(236, 210, 160))
        for x in range(0, W, 90): d.polygon([(x, y0 + 35), (x + 45, y0 + 4), (x + 90, y0 + 35), (x + 45, y0 + 66)], fill=VERDE_N)
    d.rounded_rectangle((52, 506, 1034, 1368), 26, fill=(18, 50, 44)); d.rounded_rectangle((40, 490, 1022, 1352), 26, fill=(28, 96, 74), outline=(14, 50, 40), width=8)       # el cuento que usa de mesa
    d.rounded_rectangle((70, 520, 992, 1322), 14, outline=ORO_D, width=5)
    d.ellipse((860, 1420, 990, 1550), fill=(226, 60, 60), outline=(90, 16, 26), width=6); d.ellipse((890, 1440, 930, 1480), fill=(255, 170, 160)); d.rectangle((912, 1400, 938, 1426), fill=ORO_D)   # una esfera que rodó hasta aquí
    return im
@lru_cache(1)
def _luz_piso():
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g); d.ellipse((500, 200, 1500, 1200), fill=(255, 196, 96, 74)); d.ellipse((-500, 1000, 600, 2200), fill=(20, 30, 110, 96)); return g.filter(ImageFilter.GaussianBlur(150))
@lru_cache(1)
def _carta():
    """La hoja de la carta: papel crema con cenefa de bastón de caramelo. Es la misma en toda la serie."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((CX0 + 10, CY0 + 20, CX1 + 14, CY1 + 26), fill=(4, 20, 16, 150)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(im); d.rectangle((CX0, CY0, CX1, CY1), fill=PAPEL)
    b = Image.new("RGBA", (W, H), (0, 0, 0, 0)); db = ImageDraw.Draw(b)
    for x in range(CX0 - 800, CX1 + 60, 44): db.polygon([(x, CY1), (x + 22, CY1), (x + 22 + 760, CY0), (x + 760, CY0)], fill=ROJO_N + (255,))
    m = Image.new("L", (W, H), 0); dm = ImageDraw.Draw(m); dm.rectangle((CX0, CY0, CX1, CY1), fill=255); dm.rectangle((CX0 + 18, CY0 + 18, CX1 - 18, CY1 - 18), fill=0); im.paste(b, (0, 0), ImageChops.multiply(m, b.getchannel("A")))
    d = ImageDraw.Draw(im); d.rectangle((CX0 + 18, CY0 + 18, CX1 - 18, CY1 - 18), outline=(226, 206, 170), width=3)
    for y in (760, 930, 1100, 1250): d.line((CX0 + 60, y, CX1 - 60, y), fill=(226, 214, 190), width=3)
    return im
def LN(ch, cx, base, h, w, seed):
    j = 1.5
    if ch == "M": return [letraM(cx - w / 2, base - h, w, h, seed, j=1.7)]
    if ch == "A": return [_poli([(cx - w / 2, base), (cx, base - h), (cx + w / 2, base)], 9, seed, j), _poli([(cx - w * .3, base - h * .36), (cx + w * .3, base - h * .36)], 6, seed + 1, 1.2)]
    if ch == "T": return [_poli([(cx, base - h), (cx, base)], 7, seed, 1.2), _poli([(cx - w / 2, base - h), (cx + w / 2, base - h)], 6, seed + 1, 1.2)]
    x = cx - w / 2; return [_poli([(x, base - h), (x, base)], 8, seed, 1.2)] + [_poli([(x, y), (x + w, y + 2)], 6, seed + 1 + i, 1.1) for i, y in enumerate((base - h, base - h / 2, base))]
def _oval(cx, cy, rx, ry, n=40, seed=1, j=1.3):
    r = random.Random(seed); return [(cx - rx * math.sin(6.2832 * i / n) + r.uniform(-j, j), cy - ry * math.cos(6.2832 * i / n) + r.uniform(-j, j)) for i in range(n + 1)]
FB, FH = 1242, 132; FX = (330, 440, 545, 645, 752)
FIRMA = [st for i, (ch, x) in enumerate(zip("MATE", FX)) for st in LN(ch, x, FB, FH, 78, 1010 + i * 7)] + [_oval(FX[4], FB - FH / 2, 42, FH / 2, 40, 1041)]      # 10 trazos
RAYA_F = _poli([(280, FB + 26), (800, FB + 20)], 12, 1050, 2)
# el dibujo que borra (la primera pista): una figura alta con gorra y una pequeña, de la mano
def _mono(x, y, r, alto, seed, gorra=False):
    S_ = [_oval(x, y, r, r, 22, seed, 2), _poli([(x, y + r), (x, y + r + alto)], 6, seed + 1, 2), _poli([(x - r * 1.5, y + r + alto * .35), (x + r * 1.5, y + r + alto * .3)], 6, seed + 2, 2),
          _poli([(x, y + r + alto), (x - r * 1.1, y + r + alto * 1.7)], 5, seed + 3, 2), _poli([(x, y + r + alto), (x + r * 1.1, y + r + alto * 1.7)], 5, seed + 4, 2)]
    if gorra: S_.append(_poli([(x - r * 1.1, y - r * .5), (x + r * 1.8, y - r * .62)], 5, seed + 5, 2))
    return S_
DIBUJO = _mono(420, 700, 44, 150, 1060, True) + _mono(640, 790, 32, 104, 1070) + [_poli([(486, 800), (592, 860)], 5, 1080, 2)]
def grafito(c, items, w=11, col=GRAF, alpha=1.0):
    dst = c if alpha >= 1 else Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(dst); tip = None
    for pts, u in items:
        if u <= 0: continue
        q = parcial(pts, u)
        if len(q) >= 2:
            d.line(q, fill=col, width=w, joint="curve")
            for p in (q[0], q[-1]): d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=col)
            if 0 < u < 1: tip = q[-1]
    if alpha < 1: dst.putalpha(dst.getchannel("A").point(lambda v: int(v * max(0, alpha)))); c.alpha_composite(dst)
    return tip
def lapiz(c, tip, T, s=.8, manga=ROJO_N, tiembla=1.2):
    """La mano de Mateo con el lápiz rojo (entra desde abajo a la derecha). Sin contornos negros."""
    K = 2; n = int(1150 * s); lay = Image.new("RGBA", (n * K, n * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); q = lambda *v: tuple(a * s * K for a in v)
    man2 = tuple(int(v * .78) for v in manga)
    d.line(q(560, 600, 1200, 1240), fill=man2, width=int(292 * s * K)); d.line(q(560, 600, 1200, 1240), fill=manga, width=int(268 * s * K))
    d.line(q(505, 545, 560, 600), fill=(250, 244, 230), width=int(300 * s * K))
    d.polygon([q(60, 60), q(140, 104), q(104, 140)], fill=(236, 200, 152)); d.polygon([q(60, 60), q(92, 76), q(76, 92)], fill=(50, 50, 66))                 # madera y mina
    d.line(q(124, 124, 520, 520), fill=(150, 26, 34), width=int(64 * s * K)); d.line(q(128, 120, 516, 508), fill=(226, 54, 58), width=int(40 * s * K))          # el lápiz rojo
    d.ellipse(q(250, 262, 632, 644), fill=PIEL_S); d.ellipse(q(260, 270, 620, 630), fill=PIEL)
    for a, b in ((250, 470), (300, 548), (368, 606)): d.ellipse(q(a - 62, b - 62, a + 62, b + 62), fill=PIEL_S); d.ellipse(q(a - 55, b - 58, a + 55, b + 50), fill=PIEL)
    d.line(q(262, 240, 372, 330), fill=PIEL_S, width=int(104 * s * K)); d.ellipse(q(210, 188, 314, 292), fill=PIEL_S)
    d.line(q(262, 240, 372, 330), fill=PIEL, width=int(90 * s * K)); d.ellipse(q(217, 195, 307, 285), fill=PIEL); d.ellipse(q(228, 204, 270, 246), fill=(252, 220, 196))
    d.ellipse(q(300, 330, 440, 452), fill=PIEL_S); d.ellipse(q(306, 336, 434, 446), fill=PIEL)
    lay = lay.resize((n, n), Image.LANCZOS)
    c.alpha_composite(lay, (int(tip[0] - 64 * s + tiembla * math.sin(T * 31)), int(tip[1] - 64 * s + tiembla * math.cos(T * 27))))
def firma(us=None): return [(st, 1 if us is None else us[i]) for i, st in enumerate(FIRMA)]
def piso(T, items=(), mano_=None, tipx=None, dibujo=0.0, borrado=0.0, brillo=0.0, raya=0.0, tiembla=1.2, pista=True):
    """La carta sobre el cuento. items = [(trazo, avance)]; dibujo/borrado = el intento 1; brillo = la letra recién escrita reluce en dorado."""
    c = _tapete().copy(); lay = _carta().copy(); tip = None
    if dibujo > 0:
        us = tramos(1.0 * dibujo, 0, 1, len(DIBUJO), .0); a = 1 - .972 * borrado
        t2 = grafito(lay, [(st, us[i]) for i, st in enumerate(DIBUJO)], 9, (86, 88, 110), a); tip = t2 or tip
    elif pista: grafito(lay, [(st, 1) for st in DIBUJO], 9, (86, 88, 110), .028)                # queda la sombra de lo que borró
    if brillo > 0 and items:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); grafito(g, items, 34, ORO); g = g.filter(ImageFilter.GaussianBlur(14)); g.putalpha(g.getchannel("A").point(lambda v: int(v * min(1, brillo)))); lay.alpha_composite(g)
    t2 = grafito(lay, items); tip = t2 or tip
    if raya > 0: t3 = grafito(lay, [(RAYA_F, raya)], 8); tip = t3 or tip
    c.alpha_composite(lay); c.alpha_composite(_luz_piso())
    if tipx is not None: tip = tipx
    if tip and mano_ == "l": lapiz(c, tip, T, tiembla=tiembla)
    elif tip and mano_ == "d": dedo12(c, tip, T, .8, manga=ROJO_N)
    return c, tip
def carta_mini(c, cx, cy, s, rot, items=()):
    lay = _carta().copy(); grafito(lay, items); paste_rot(c, lay.crop((CX0 - 30, CY0 - 30, CX1 + 40, CY1 + 50)), cx, cy, s, rot)
# ---- la ventana de noche, con la guirnalda
GUIR = [(170 + i * 62, 470 + 56 * math.sin(i * .52) ** 2 + (30 if i % 2 else 0)) for i in range(13)]
@lru_cache(2)
def _ventana():
    im = Image.new("RGBA", (W, H), (28, 30, 76, 255)); d = ImageDraw.Draw(im); r = random.Random(103)
    for y in range(H): k = y / H; d.line((0, y, W, y), fill=(int(30 + 14 * k), int(30 + 10 * k), int(78 + 14 * k)))
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); do = ImageDraw.Draw(out)
    for y in range(520, 1340): k = (y - 520) / 820; do.line((150, y, 930, y), fill=(int(8 + 22 * k), int(12 + 26 * k), int(46 + 50 * k)))
    for i in range(46): x, y, rr = r.randint(160, 920), r.randint(530, 1000), r.uniform(1.5, 4.5); do.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 250, 225))
    do.ellipse((700, 580, 840, 720), fill=(255, 240, 200)); do.ellipse((668, 566, 800, 698), fill=(12, 18, 56))                                   # la luna
    for x, w_, h_ in ((150, 220, 230), (390, 180, 300), (600, 200, 210), (790, 150, 270)):
        do.rectangle((x, 1340 - h_, x + w_, 1340), fill=(16, 18, 48)); do.polygon([(x - 10, 1340 - h_), (x + w_ / 2, 1340 - h_ - 70), (x + w_ + 10, 1340 - h_)], fill=(12, 14, 40))
        for wx in (x + 36, x + w_ - 76): do.rectangle((wx, 1340 - h_ + 60, wx + 40, 1340 - h_ + 116), fill=(255, 206, 110))
    out = out.filter(ImageFilter.GaussianBlur(3)); im.alpha_composite(out); d = ImageDraw.Draw(im)
    d.rectangle((130, 500, 950, 1360), outline=(232, 214, 180), width=30); d.line((540, 500, 540, 1360), fill=(232, 214, 180), width=20); d.line((130, 900, 950, 900), fill=(232, 214, 180), width=20)
    d.rectangle((90, 1350, 990, 1410), fill=(200, 170, 130)); d.rectangle((90, 1410, 990, 1430), fill=(140, 110, 80))
    for x0, sg in ((0, 1), (W, -1)): d.polygon([(x0, 380), (x0 + sg * 190, 380), (x0 + sg * 120, 900), (x0 + sg * 200, 1500), (x0, 1500)], fill=(150, 34, 46)); d.line([(x0 + sg * 190, 380), (x0 + sg * 120, 900), (x0 + sg * 200, 1500)], fill=(110, 20, 34), width=10, joint="curve")
    d.line(GUIR, fill=(30, 60, 40), width=7, joint="curve")
    return im
def ventana(T, items=None, hoja=1.0, z=1.0):
    c = _ventana().copy(); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); luces(ImageDraw.Draw(lay), GUIR, T, 17); c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2)))
    if items is not None and hoja > 0: carta_mini(c, 540, 1130 + 400 * (1 - hoja), .56, -4, items)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((240, 300, 840, 760), fill=(255, 200, 100, 46)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
    return c
def flecha(c, x, y0, y1, u, col=ORO, w=16):
    if u <= 0: return
    d = ImageDraw.Draw(c); y = y0 + (y1 - y0) * clamp(u)
    for yy in range(int(y0), int(y), 46): d.line((x, yy, x, min(y, yy + 26)), fill=col, width=w)
    d.polygon([(x - 44, y - 10), (x + 44, y - 10), (x, y + 56)], fill=col)

# ================================================================ «LA CARTA DE MATEO» · DÍA 2 — «La N al revés» (ganó LE GUÍAS LA MANO)
# Escenario y material nuevos (guía): el camión de regreso a casa, el boleto y la mochila; plumón verde. Nada de la sala ni del tapete.
# Gancho para Para ti: la «И» en el boleto desde el fotograma 0, sin rótulo de clase; el objetivo sale con L03 (hacia el seg. 5).
VERDE_P = (36, 164, 84); VERDE_PD = (22, 112, 56); MOCHI = (232, 116, 44); MOCHI_D = (186, 82, 30); TELA_B = (44, 84, 150); TELA_BD = (28, 56, 110)
# ---- la barra: ahora destapa las letras que Mateo ya escribió en la carta
def _barra_img(n, on):
    K = 3; w, h = 650, 108; im = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    k = lambda v: tuple(int(x * K) for x in v); F = lambda p, s: font(p, s * K)
    d.rounded_rectangle(k((0, 0, 650, 108)), 54 * K, fill=(14, 20, 54, 242), outline=ORO + (190,), width=2 * K)
    d.ellipse(k((8, 8, 100, 100)), fill=ROJO_N + (255,), outline=ORO + (255,), width=2 * K); d.text(k((54, 62)), str(n), font=F(F_ANTON, 46), fill=CREMA, anchor="mm"); d.text(k((54, 26)), "DÍA", font=F(PB, 15), fill=CREMA, anchor="mm")
    d.text(k((118, 25)), "LA CARTA DE MATEO A SANTA", font=F(PB, 15), fill=(255, 255, 255, 210), anchor="lm"); x = 118; idx = 0
    for i, nl in enumerate(PALABRAS):
        for j in range(nl):
            if idx < len(on): d.text(k((x + 5, 66)), on[idx], font=F(F_BAL, 24), fill=ORO, anchor="mm")
            else: d.rounded_rectangle(k((x, 80, x + 10, 85)), 2 * K, fill=ORO + (235,))
            x += 13; idx += 1
        if i in (2, 5): d.ellipse(k((x - 1, 79, x + 5, 85)), fill=CREMA + (240,))
        x += 9
    d.line(k((424, 26, 424, 82)), fill=(255, 255, 255, 60), width=2 * K)
    d.text(k((534, 42)), f"faltan {NOCHES}", font=F(F_HAND, 40), fill=ORO, anchor="mm"); d.text(k((534, 74)), "noches", font=F(F_HAND, 40), fill=ORO, anchor="mm")
    w, h = int(w * 1.2), int(h * 1.2); im = im.resize((w, h), Image.LANCZOS); pad = 24; o = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    a = Image.new("L", o.size, 0); a.paste(im.split()[3].point(lambda v: v * 70 // 255), (pad, pad + 7)); a = a.filter(ImageFilter.GaussianBlur(9))
    o.paste((0, 0, 0, 255), (0, 0), a); o.alpha_composite(im, (pad, pad)); return o
_BARRAS.clear()
# ---- las letras con plumón: N bien, И al revés y la «reja» de tres palitos
def Nn(cx, base, h, w, seed, j=1.6):
    x0, x1 = cx - w / 2, cx + w / 2
    return [_poli([(x0, base), (x0, base - h)], 8, seed, j), _poli([(x0, base - h), (x1, base)], 10, seed + 1, j), _poli([(x1, base), (x1, base - h)], 8, seed + 2, j)]
def Ninv(cx, base, h, w, seed, j=2.2):
    x0, x1 = cx - w / 2, cx + w / 2
    return [_poli([(x0, base), (x0, base - h)], 8, seed, j), _poli([(x0, base), (x1, base - h)], 10, seed + 1, j), _poli([(x1, base), (x1, base - h)], 8, seed + 2, j)]
def reja(cx, base, h, w, seed):
    return [_poli([(cx + dx, base), (cx + dx, base - h)], 8, seed + i, 2.4) for i, dx in enumerate((-w / 2, 0, w / 2))]
def plumon(c, items, w=24, col=VERDE_P, alpha=1.0): return grafito(c, items, w, col, alpha)
def mano_plumon(c, tip, T, s=.8, manga=ROJO_N, tiembla=1.2):
    """La mano de Mateo con el plumón verde (entra desde abajo a la derecha). Sin contornos negros."""
    K = 2; n = int(1150 * s); lay = Image.new("RGBA", (n * K, n * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); q = lambda *v: tuple(a * s * K for a in v)
    man2 = tuple(int(v * .78) for v in manga)
    d.line(q(560, 600, 1200, 1240), fill=man2, width=int(292 * s * K)); d.line(q(560, 600, 1200, 1240), fill=manga, width=int(268 * s * K))
    d.line(q(505, 545, 560, 600), fill=(250, 244, 230), width=int(300 * s * K))
    d.polygon([q(54, 54), q(150, 104), q(104, 150)], fill=VERDE_PD)                                                           # la punta de fieltro
    d.line(q(118, 118, 540, 540), fill=(18, 92, 46), width=int(92 * s * K)); d.line(q(122, 114, 536, 528), fill=VERDE_P, width=int(70 * s * K))   # el plumón
    d.line(q(180, 160, 470, 450), fill=(240, 250, 240), width=int(14 * s * K))
    d.ellipse(q(250, 262, 632, 644), fill=PIEL_S); d.ellipse(q(260, 270, 620, 630), fill=PIEL)
    for a, b in ((250, 470), (300, 548), (368, 606)): d.ellipse(q(a - 62, b - 62, a + 62, b + 62), fill=PIEL_S); d.ellipse(q(a - 55, b - 58, a + 55, b + 50), fill=PIEL)
    d.line(q(262, 240, 372, 330), fill=PIEL_S, width=int(104 * s * K)); d.ellipse(q(210, 188, 314, 292), fill=PIEL_S)
    d.line(q(262, 240, 372, 330), fill=PIEL, width=int(90 * s * K)); d.ellipse(q(217, 195, 307, 285), fill=PIEL); d.ellipse(q(228, 204, 270, 246), fill=(252, 220, 196))
    d.ellipse(q(300, 330, 440, 452), fill=PIEL_S); d.ellipse(q(306, 336, 434, 446), fill=PIEL)
    lay = lay.resize((n, n), Image.LANCZOS)
    c.alpha_composite(lay, (int(tip[0] - 64 * s + tiembla * math.sin(T * 31)), int(tip[1] - 64 * s + tiembla * math.cos(T * 27))))
def mano_mama(c, tip, T, s=1.08):
    """Tu mano, encima de la suya: entra un poco más abajo y a la derecha del plumón. Manga rosa, como en el Día 1."""
    dedo12(c, (tip[0] + 150, tip[1] + 120), T, s, piel=(240, 186, 150), borde=(214, 156, 122), manga=ROSA_M, tiembla=.8)
# ---- el boleto del camión, sobre la mochila
@lru_cache(1)
def _mochila():
    im = Image.new("RGBA", (W, H), MOCHI + (255,)); d = ImageDraw.Draw(im); r = random.Random(202)
    for i in range(1400): x, y = r.randint(0, W), r.randint(0, H); d.line((x, y, x + 6, y), fill=(r.randint(212, 240), r.randint(100, 128), r.randint(34, 52)), width=2)
    for y0 in (240, 1660):
        d.rounded_rectangle((-20, y0, W + 20, y0 + 90), 20, fill=MOCHI_D); d.line((0, y0 + 45, W, y0 + 45), fill=(80, 84, 96), width=14)
        for x in range(0, W, 22): d.line((x, y0 + 36, x + 10, y0 + 54), fill=(150, 154, 166), width=6)
    for y in (380, 1560): d.line((40, y, W - 40, y), fill=(250, 200, 150), width=5)
    return im
BX0, BY0, BX1, BY1 = 150, 650, 930, 1150
@lru_cache(1)
def _boleto():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((BX0 + 12, BY0 + 22, BX1 + 16, BY1 + 28), fill=(60, 24, 8, 150)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im); d.rectangle((BX0, BY0, BX1, BY1), fill=(252, 238, 176))
    for x in range(BX0, BX1, 26): d.ellipse((x + 6, BY0 - 9, x + 20, BY0 + 9), fill=(0, 0, 0, 0)); d.ellipse((x + 6, BY1 - 9, x + 20, BY1 + 9), fill=(0, 0, 0, 0))
    d.rectangle((BX0, BY0, BX0 + 120, BY1), fill=(244, 214, 120)); d.line((BX0 + 120, BY0 + 10, BX0 + 120, BY1 - 10), fill=(200, 170, 90), width=4)
    f = font(PB, 30); d.text((BX0 + 60, (BY0 + BY1) / 2), "Nº 0417", font=f, fill=(150, 120, 60), anchor="mm")
    d.text((BX0 + 160, BY0 + 30), "BOLETO · RUTA 14", font=font(PB, 34), fill=(150, 120, 60), anchor="lm"); d.text((BX1 - 30, BY0 + 30), "$ 12.00", font=font(PB, 34), fill=(150, 120, 60), anchor="rm")
    d.line((BX0 + 160, BY0 + 66, BX1 - 30, BY0 + 66), fill=(220, 196, 130), width=3)
    return im
def boleto(T, items=(), mano_=None, tipx=None, brillo=0.0, guia=False, z_mochila=True):
    c = _mochila().copy(); lay = _boleto().copy(); tip = None
    if brillo > 0 and items:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); plumon(g, items, 54, ORO); g = g.filter(ImageFilter.GaussianBlur(16)); g.putalpha(g.getchannel("A").point(lambda v: int(v * min(1, brillo)))); lay.alpha_composite(g)
    t2 = plumon(lay, items); tip = t2 or tip
    c.alpha_composite(lay)
    if tipx is not None: tip = tipx
    if tip and mano_ in ("p", "pm"): mano_plumon(c, tip, T)
    if tip and mano_ == "pm": mano_mama(c, tip, T)
    return c, tip
NB = (640, 1080, 300, 230)          # la N del boleto: centro x, línea base, alto, ancho
def num(c, n, x, y, k=1.0, col=ORO):
    if k <= 0: return
    d = ImageDraw.Draw(c); r = 34 * k; d.ellipse((x - r, y - r, x + r, y + r), fill=col, outline=OL, width=5); d.text((x, y + 2), str(n), font=font(F_BAL, 46 * k), fill=OL, anchor="mm")
def flecha_up(c, x, y0, y1, u, col=ORO, w=16):
    """Flecha punteada que SUBE de y0 a y1 (y1 < y0)."""
    if u <= 0: return
    d = ImageDraw.Draw(c); y = y0 - (y0 - y1) * clamp(u)
    for yy in range(int(y0), int(y), -46): d.line((x, yy, x, max(y, yy - 26)), fill=col, width=w)
    d.polygon([(x - 40, y + 10), (x + 40, y + 10), (x, y - 50)], fill=col)
def cruz(c, x, y, a, w=16, col=ROJO):
    if a <= 0: return
    d = ImageDraw.Draw(c); r = 60 * a; d.line((x - r, y - r, x + r, y + r), fill=col, width=w); d.line((x - r, y + r, x + r, y - r), fill=col, width=w)
def palomita(c, x, y, a, w=18, col=VERDE_P):
    if a <= 0: return
    d = ImageDraw.Draw(c); r = 60 * a; d.line([(x - r, y), (x - r * .3, y + r * .7), (x + r, y - r * .8)], fill=col, width=w, joint="curve")
# ---- el camión por dentro: ventana con la ciudad que pasa (luces de Navidad), asientos azules y el tubo amarillo
@lru_cache(1)
def _ciudad():
    Wc = 2600; im = Image.new("RGBA", (Wc, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = random.Random(204)
    for y in range(700): k = y / 700; d.line((0, y, Wc, y), fill=(int(40 + 190 * k ** 2), int(56 + 80 * k), int(130 - 30 * k)))       # cielo de atardecer
    x = 0
    while x < Wc:
        w_, h_ = r.randint(150, 300), r.randint(220, 480); col = r.choice(((40, 36, 76), (54, 44, 88), (34, 40, 70)))
        d.rectangle((x, 700 - h_, x + w_, 700), fill=col)
        for wy in range(700 - h_ + 30, 660, 56):
            for wx in range(x + 20, x + w_ - 30, 46):
                if r.random() < .6: d.rectangle((wx, wy, wx + 24, wy + 30), fill=(255, 214, 120) if r.random() < .8 else (255, 150, 110))
        pts = [(x + i * w_ / 8, 700 - h_ + 10 + 16 * math.sin(i * 1.3) ** 2) for i in range(9)]; d.line(pts, fill=(30, 40, 30), width=4)
        for i, p in enumerate(pts): d.ellipse((p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7), fill=(ORO, (255, 90, 80), (110, 220, 140), (120, 180, 255))[i % 4])
        x += w_ + r.randint(10, 60)
    for xx in range(100, Wc, 520): d.rectangle((xx, 380, xx + 10, 700), fill=(24, 24, 40)); d.ellipse((xx - 26, 360, xx + 36, 410), fill=(255, 230, 160))
    return im
VX0, VY0, VX1, VY1 = 70, 430, 1010, 1010
@lru_cache(2)
def _bus_dentro(blur=0):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, H), fill=(214, 206, 186)); d.rectangle((0, 0, W, 300), fill=(232, 228, 214))
    for x in range(40, W, 240): d.rounded_rectangle((x, 150, x + 170, 190), 18, fill=(255, 246, 210))                            # luces del techo
    d.line((0, 330, W, 330), fill=(160, 150, 130), width=8); [d.ellipse((x - 14, 330, x + 14, 380), outline=(170, 160, 140), width=8) for x in range(150, W, 260)]   # agarraderas
    d.rounded_rectangle((VX0 - 24, VY0 - 24, VX1 + 24, VY1 + 24), 52, fill=(120, 124, 136)); d.rounded_rectangle((VX0, VY0, VX1, VY1), 40, fill=(0, 0, 0, 0))
    d.line((540, VY0, 540, VY1), fill=(120, 124, 136), width=22)
    d.rectangle((0, VY1 + 24, W, H), fill=(196, 186, 164))
    d.rounded_rectangle((-60, 1060, 760, 1520), 70, fill=TELA_BD); d.rounded_rectangle((-50, 1070, 750, 1500), 62, fill=TELA_B)        # respaldo del asiento
    r = random.Random(205)
    for i in range(160): x, y = r.randint(0, 740), r.randint(1090, 1480); d.rectangle((x, y, x + 12, y + 12), fill=(64, 110, 180))
    d.rectangle((940, 0, 976, H), fill=(242, 196, 40)); d.rectangle((946, 0, 956, H), fill=(255, 230, 120))                        # el tubo amarillo
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return im
@lru_cache(2)
def _asiento_frente(blur=0):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((-80, 1500, 1160, 2100), 90, fill=TELA_BD); d.rounded_rectangle((-70, 1512, 1150, 2100), 82, fill=TELA_B); r = random.Random(206)
    for i in range(220): x, y = r.randint(0, W), r.randint(1530, H); d.rectangle((x, y, x + 14, y + 14), fill=(64, 110, 180))
    d.rounded_rectangle((-70, 1500, 1150, 1560), 30, fill=(70, 120, 196))
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return im
def bus(T, blur=0, gente=None):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 255)); C = _ciudad(); off = int((T * 230) % (C.width - (VX1 - VX0)))
    c.alpha_composite(C.crop((off, 0, off + VX1 - VX0, 700)).resize((VX1 - VX0, VY1 - VY0)), (VX0, VY0))
    if blur: c = c.filter(ImageFilter.GaussianBlur(blur))
    c.alpha_composite(_bus_dentro(blur))
    if gente: gente(c)
    return c
def senora(c, x, y, s=1.0, T=0.0, mira=1):
    """La señora del asiento de al lado, en silueta cálida (como papá: sin cara). Abrigo vino, bufanda verde, bolsa con una nochebuena."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); q = lambda v: v * s; b = 4 * math.sin(T * 2.2)
    d.rounded_rectangle((x - q(190), y + q(150) + b, x + q(190), y + q(900)), int(q(120)), fill=(120, 44, 62))                   # el abrigo
    d.polygon([(x - q(120), y + q(150) + b), (x + q(120), y + q(150) + b), (x + q(60), y + q(260) + b), (x - q(60), y + q(260) + b)], fill=(40, 130, 90))  # la bufanda
    d.ellipse((x - q(105), y - q(110) + b, x + q(105), y + q(160) + b), fill=(64, 46, 70))                                       # la cabeza (silueta)
    d.ellipse((x - q(70) + mira * q(40), y - q(200) + b, x + q(70) + mira * q(40), y - q(60) + b), fill=(54, 38, 60))            # el chongo
    d.rounded_rectangle((x + q(90), y + q(520), x + q(330), y + q(820)), 20, fill=(236, 220, 190)); d.arc((x + q(140), y + q(430), x + q(280), y + q(600)), 180, 360, fill=(160, 130, 100), width=int(q(14)))
    for i in range(5): a = i * 1.2566; d.ellipse((x + q(210) + q(60) * math.cos(a) - q(34), y + q(500) + q(60) * math.sin(a) - q(34), x + q(210) + q(60) * math.cos(a) + q(34), y + q(500) + q(60) * math.sin(a) + q(34)), fill=(214, 40, 52))
    d.ellipse((x + q(190), y + q(480), x + q(230), y + q(520)), fill=ORO)
    c.alpha_composite(lay)
def sentado(c, kind, hx, hy, s, T, lid=None, blur=0, mochila=False, abraza=False):
    nav(c, kind, hx, hy, s, T, lid)
    if mochila or abraza:
        d = ImageDraw.Draw(c); w = 330 * s; y0 = hy + (300 if abraza else 470) * s
        d.rounded_rectangle((hx - w / 2, y0, hx + w / 2, y0 + 300 * s), int(60 * s), fill=MOCHI_D); d.rounded_rectangle((hx - w / 2 + 10 * s, y0 + 10 * s, hx + w / 2 - 10 * s, y0 + 290 * s), int(54 * s), fill=MOCHI)
        d.line((hx - w / 2 + 30 * s, y0 + 110 * s, hx + w / 2 - 30 * s, y0 + 110 * s), fill=(80, 84, 96), width=int(10 * s)); d.ellipse((hx + 60 * s, y0 + 170 * s, hx + 130 * s, y0 + 240 * s), fill=(64, 160, 90))
        if abraza:
            for sg in (-1, 1): d.ellipse((hx + sg * 120 * s - 46 * s, y0 + 120 * s, hx + sg * 120 * s + 46 * s, y0 + 210 * s), fill=PIEL)
    c.alpha_composite(_asiento_frente(blur))
# ---- la carta en el camión: sobre la mochila, con la firma, la primera estrella y lo que escribe
NAB = (760, 260, 150, 112)           # «NA»: línea base, x de la N, alto, ancho de cada letra (1.er renglón de la carta)
def NA_items(us=(1, 1, 1, 1, 1)):
    cx = NAB[1]; S_ = Nn(cx, NAB[0], NAB[2], NAB[3], 2201) + LN("A", cx + NAB[3] + 50, NAB[0], NAB[2], NAB[3] + 10, 2210)
    return [(st, us[i]) for i, st in enumerate(S_)]
def carta_bus(T, na=None, mano_=None, tapa=0.0, estrella_=1.0, brillo=0.0):
    c = _mochila().copy(); lay = _carta().copy(); grafito(lay, firma()); tip = None
    if estrella_ > 0: estrella(lay, 870, 1170, 52 * estrella_, ORO, .2)
    if na:
        if brillo > 0:
            g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); plumon(g, na, 50, ORO); g = g.filter(ImageFilter.GaussianBlur(14)); g.putalpha(g.getchannel("A").point(lambda v: int(v * min(1, brillo)))); lay.alpha_composite(g)
        tip = plumon(lay, na, 20)
    c.alpha_composite(lay)
    if tip and mano_ == "p": mano_plumon(c, tip, T)
    if tapa > 0:                                                         # la mochila sube desde abajo y tapa todo menos el primer renglón
        y = int(H - (H - 800) * ease(clamp(tapa))); d = ImageDraw.Draw(c)
        d.rounded_rectangle((20, y, 1060, y + 1300), 90, fill=MOCHI_D); d.rounded_rectangle((32, y + 12, 1048, y + 1290), 82, fill=MOCHI)
        d.line((70, y + 90, 1010, y + 90), fill=(80, 84, 96), width=16)
        for x in range(70, 1010, 24): d.line((x, y + 80, x + 12, y + 100), fill=(150, 154, 166), width=6)
        d.rounded_rectangle((360, y + 200, 720, y + 340), 30, fill=MOCHI_D)
    return c, tip
# ---- la ventana de casa por la mañana, con la carta y la primera estrella
@lru_cache(1)
def _manana():
    im = _ventana().copy(); g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for y in range(520, 1340): k = (y - 520) / 820; d.line((150, y, 930, y), fill=(int(150 + 100 * k), int(190 + 30 * k), int(240 - 40 * k), 232))
    d.ellipse((620, 980, 900, 1260), fill=(255, 236, 170, 255)); im.alpha_composite(g)
    for x, w_, h_ in ((150, 220, 230), (390, 180, 300), (600, 200, 210), (790, 150, 270)): ImageDraw.Draw(im).rectangle((x, 1340 - h_, x + w_, 1340), fill=(120, 110, 150))
    dd = ImageDraw.Draw(im); dd.rectangle((130, 500, 950, 1360), outline=(232, 214, 180), width=30); dd.line((540, 500, 540, 1360), fill=(232, 214, 180), width=20); dd.line((130, 900, 950, 900), fill=(232, 214, 180), width=20)
    l2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(l2).ellipse((300, 700, 1100, 1500), fill=(255, 220, 150, 70)); im.alpha_composite(l2.filter(ImageFilter.GaussianBlur(100)))
    return im
def manana(T, estrella_=1.0, z=1.0):
    c = _manana().copy(); lay = _carta().copy(); grafito(lay, firma())
    if estrella_ > 0: estrella(lay, 870, 1170, 52 * estrella_, ORO, .2 + .05 * math.sin(T * 3))
    paste_rot(c, lay.crop((CX0 - 30, CY0 - 30, CX1 + 40, CY1 + 50)), 540, 1130, .56, -4)
    return c
@lru_cache(1)
def _calido():
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((90, 300, 990, 1300), fill=(255, 196, 110, 70)); return g.filter(ImageFilter.GaussianBlur(140))
def calido(c, a=1.0):
    if a > 0: g = _calido().copy(); g.putalpha(g.getchannel("A").point(lambda v: int(v * a))); c.alpha_composite(g)
def _chips2(c, T, t_q, t_o):
    k = pop(T, t_q + .05, .25)
    if k > 0: rotulo(c, "¿CONTESTAS TÚ POR ÉL…", 556, 388, 72, VERDE_N, CREMA, -3, k=k)
    k = pop(T, t_o, .25)
    if k > 0: rotulo(c, "…O QUE CONTESTE ÉL, SI QUIERE?", 556, 512, 52, ROJO_N, CREMA, 3, k=k)


# ---- la barra GRANDE (desde el Día 3, pedido de Wal del 4 dic: «el texto de la barra se ve muy pequeño»)
# Casi todo el ancho, dentro de la zona segura; título al doble, letras y huecos más grandes, «faltan N noches» más grande.
def _barra_img(n, on):
    K = 2; w, h = 1010, 168; im = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    k = lambda v: tuple(int(x * K) for x in v); F = lambda p, s: font(p, s * K)
    d.rounded_rectangle(k((0, 0, w, h)), 84 * K, fill=(14, 20, 54, 245), outline=ORO + (210,), width=3 * K)
    d.ellipse(k((10, 10, 148, 148 + 10)), fill=ROJO_N + (255,), outline=ORO + (255,), width=3 * K); d.text(k((79, 104)), str(n), font=F(F_ANTON, 70), fill=CREMA, anchor="mm"); d.text(k((79, 46)), "DÍA", font=F(PB, 24), fill=CREMA, anchor="mm")
    d.text(k((172, 40)), "LA CARTA DE MATEO A SANTA", font=F(PB, 30), fill=(255, 255, 255, 235), anchor="lm"); x = 172; idx = 0
    for i, nl in enumerate(PALABRAS):
        for j in range(nl):
            if idx < len(on): d.text(k((x + 9, 104)), on[idx], font=F(F_BAL, 40), fill=ORO, anchor="mm")
            else: d.rounded_rectangle(k((x, 120, x + 17, 128)), 3 * K, fill=ORO + (240,))
            x += 25; idx += 1
        if i in (2, 5): d.ellipse(k((x - 2, 118, x + 8, 128)), fill=CREMA + (245,))
        x += 12
    d.line(k((800, 30, 800, 140)), fill=(255, 255, 255, 70), width=2 * K)
    d.text(k((903, 60)), f"faltan {NOCHES}", font=F(F_HAND, 50), fill=ORO, anchor="mm"); d.text(k((903, 108)), "noches", font=F(F_HAND, 50), fill=ORO, anchor="mm")
    im = im.resize((w, h), Image.LANCZOS); pad = 24; o = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    a = Image.new("L", o.size, 0); a.paste(im.split()[3].point(lambda v: v * 70 // 255), (pad, pad + 7)); a = a.filter(ImageFilter.GaussianBlur(9))
    o.paste((0, 0, 0, 255), (0, 0), a); o.alpha_composite(im, (pad, pad)); return o
_BARRAS.clear()

# ================================================================ CUENTA NUEVA · «LA CARTA DE MATEO» · DÍA 2 — «La D en el carro»
# UN SOLO lugar y momento: el carro, de noche, llevando a papá a la panadería. Plumón morado sobre un cuento, en las piernas de Mateo.
# Giro a mitad: semáforo en rojo, frenazo → la D sale como una P. Niños: el plumón le pinta la nariz (se ve desde L04; nadie lo dice hasta L13).
# Chispa: se queda con el gorro de panadero de papá y no se lo quiere quitar («¿ternura o señal?»).
NOCHES = 19
MOR_L = (156, 92, 214); MOR_D = (98, 50, 156); ASI = (58, 62, 86); ASI_D = (38, 40, 58); ASI_L = (80, 86, 114)
CARRO = (64, 112, 176); CARRO_D = (40, 74, 126); SEMA_R = (255, 60, 54); SEMA_V = (60, 230, 120)
AZ_L = (52, 98, 200); AZ_LD = (30, 60, 140)
def brazos_tapan(c, u):
    """Los dos brazos de Mateo (suéter rojo) entran por las esquinas de abajo y las manos, planas, tapan la hoja. Sin contornos."""
    e = ease(clamp(u)); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for sg in (-1, 1):
        x0, y0 = 540 + sg * 760, 2150; x1, y1 = 540 + sg * (210 + 300 * (1 - e)), 2150 - 1170 * e
        d.line((x0, y0, x1, y1), fill=(150, 26, 34), width=196); d.line((x0, y0, x1, y1), fill=ROJO_N, width=176)
        for k_, col in ((.22, (250, 244, 230)), (.3, (40, 130, 80))):
            xx, yy = x1 + (x0 - x1) * k_, y1 + (y0 - y1) * k_; dx, dy = (y0 - y1), -(x0 - x1); n = math.hypot(dx, dy); dx, dy = dx / n * 88, dy / n * 88
            d.line((xx - dx, yy - dy, xx + dx, yy + dy), fill=col, width=20)
        hx, hy = x1 - sg * 30, y1 - 70                                                  # la mano, plana sobre la hoja (dorso)
        d.ellipse((hx - 105, hy - 92, hx + 105, hy + 96), fill=PIEL_S); d.ellipse((hx - 98, hy - 86, hx + 98, hy + 88), fill=PIEL)
        for i, (fx, L) in enumerate(((-66, 120), (-22, 140), (22, 134), (64, 110))):
            x = hx + fx; d.rounded_rectangle((x - 21, hy - 60 - L, x + 21, hy - 40), 21, fill=PIEL_S); d.rounded_rectangle((x - 18, hy - 58 - L, x + 18, hy - 40), 18, fill=PIEL)
            d.ellipse((x - 10, hy - 52 - L, x + 10, hy - 34 - L), fill=(252, 222, 200))
        tx = hx - sg * 112; d.line((hx - sg * 70, hy + 30, tx, hy - 40), fill=PIEL_S, width=46); d.line((hx - sg * 70, hy + 30, tx, hy - 40), fill=PIEL, width=38)
    c.alpha_composite(lay)
def oscuro(c, a=.82):
    c.alpha_composite(Image.new("RGBA", (W, H), (4, 6, 24, int(255 * a))))
_rot_ = lambda v, k: tuple(int(x * k) for x in v)

def mano_mor(c, tip, T, s=.8, manga=ROJO_N, tiembla=1.2):
    """La mano de Mateo con el plumón morado (entra desde abajo a la derecha). Sin contornos negros."""
    K = 2; n = int(1150 * s); lay = Image.new("RGBA", (n * K, n * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); q = lambda *v: tuple(a * s * K for a in v)
    man2 = tuple(int(v * .78) for v in manga)
    d.line(q(560, 600, 1200, 1240), fill=man2, width=int(292 * s * K)); d.line(q(560, 600, 1200, 1240), fill=manga, width=int(268 * s * K))
    d.line(q(505, 545, 560, 600), fill=(250, 244, 230), width=int(300 * s * K))
    d.polygon([q(52, 52), q(150, 100), q(100, 150)], fill=MOR_D)                                                # la punta del plumón
    d.line(q(112, 112, 520, 520), fill=(236, 232, 244), width=int(78 * s * K)); d.line(q(118, 106, 512, 500), fill=(250, 248, 255), width=int(50 * s * K))
    d.line(q(112, 112, 200, 200), fill=MOR_L, width=int(84 * s * K))                                             # el capuchón trasero morado
    d.ellipse(q(250, 262, 632, 644), fill=PIEL_S); d.ellipse(q(260, 270, 620, 630), fill=PIEL)
    for a, b in ((250, 470), (300, 548), (368, 606)): d.ellipse(q(a - 62, b - 62, a + 62, b + 62), fill=PIEL_S); d.ellipse(q(a - 55, b - 58, a + 55, b + 50), fill=PIEL)
    d.line(q(262, 240, 372, 330), fill=PIEL_S, width=int(104 * s * K)); d.ellipse(q(210, 188, 314, 292), fill=PIEL_S)
    d.line(q(262, 240, 372, 330), fill=PIEL, width=int(90 * s * K)); d.ellipse(q(217, 195, 307, 285), fill=PIEL); d.ellipse(q(228, 204, 270, 246), fill=(252, 220, 196))
    d.ellipse(q(300, 330, 440, 452), fill=PIEL_S); d.ellipse(q(306, 336, 434, 446), fill=PIEL)
    lay = lay.resize((n, n), Image.LANCZOS)
    x, y = int(tip[0] - 64 * s + tiembla * math.sin(T * 31)), int(tip[1] - 64 * s + tiembla * math.cos(T * 27))
    cx, cy = max(0, -x), max(0, -y)
    if cx < lay.width and cy < lay.height: c.alpha_composite(lay.crop((cx, cy, lay.width, lay.height)), (x + cx, y + cy))
def mano_mama(c, tip, T, k=1.0):
    """Tu mano (adulta, manga verde) encima de la de Mateo, guiándola. Sin contornos."""
    if k <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x, y = tip[0] + 330 + 300 * (1 - ease(k)), tip[1] + 300 + 260 * (1 - ease(k))
    SK, SKS = (236, 186, 150), (210, 154, 120)
    d.line((x + 120, y + 80, x + 700, y + 760), fill=(24, 84, 70), width=250); d.line((x + 120, y + 80, x + 700, y + 760), fill=(36, 112, 92), width=226)
    d.line((x + 70, y + 30, x + 150, y + 110), fill=(250, 244, 230), width=240)
    d.ellipse((x - 140, y - 120, x + 140, y + 120), fill=SKS); d.ellipse((x - 132, y - 112, x + 132, y + 110), fill=SK)
    for i, (dx, dy, L) in enumerate(((-150, -30, 105), (-130, -90, 120), (-80, -130, 112), (-20, -150, 92))):
        a = math.atan2(dy, dx); ex, ey = x + dx * .6 + L * math.cos(a), y + dy * .6 + L * math.sin(a)
        d.line((x + dx * .6, y + dy * .6, ex, ey), fill=SKS, width=58); d.ellipse((ex - 29, ey - 29, ex + 29, ey + 29), fill=SKS)
        d.line((x + dx * .6, y + dy * .6, ex, ey), fill=SK, width=50); d.ellipse((ex - 25, ey - 25, ex + 25, ey + 25), fill=SK); d.ellipse((ex - 12, ey - 14, ex + 10, ey + 6), fill=(250, 214, 190))
    d.line((x + 40, y + 90, x - 90, y + 150), fill=SKS, width=66); d.line((x + 40, y + 90, x - 90, y + 150), fill=SK, width=56)
    c.alpha_composite(lay)

# ---- luz de los faroles que pasa por dentro del carro (movimiento constante)
@lru_cache(1)
def _banda():
    g = Image.new("RGBA", (W * 2, H), (0, 0, 0, 0)); ImageDraw.Draw(g).polygon([(700, 0), (1100, 0), (700, H), (300, H)], fill=(255, 176, 90, 70)); return g.filter(ImageFilter.GaussianBlur(70))
def barrido(c, T, per=2.6, a=1.0, off=0.0):
    if a <= 0: return
    u = ((T + off) % per) / per; x = int(-1400 + 2600 * u); g = _banda()
    if a < 1: g = g.copy(); g.putalpha(g.getchannel("A").point(lambda v: int(v * a)))
    c.alpha_composite(g, (x, 0))
T_ROJO = S("L08") - .5; T_VERDE = E("L11") + .3
def rojo_k(T): return clamp((T - T_ROJO) / .2) * (1 - clamp((T - T_VERDE) / .3))
@lru_cache(2)
def _glow(col, side):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); x = -300 if side < 0 else 500; ImageDraw.Draw(g).ellipse((x, -400, x + 900, 900), fill=col + (110,)); return g.filter(ImageFilter.GaussianBlur(160))
def semaforo_luz(c, T, side=1):
    k = rojo_k(T)
    if k > 0: g = _glow(SEMA_R, side).copy(); g.putalpha(g.getchannel("A").point(lambda v: int(v * k))); c.alpha_composite(g)
    kv = clamp((T - T_VERDE) / .3) * (1 - clamp((T - T_VERDE - 2.2) / .6))
    if kv > 0: g = _glow(SEMA_V, side).copy(); g.putalpha(g.getchannel("A").point(lambda v: int(v * kv * .8))); c.alpha_composite(g)
def nieve(c, T, n=50, seed=5, box=(0, 0, W, H), vx=-40, sp=110):
    d = ImageDraw.Draw(c); r = random.Random(seed); x0, y0, x1, y1 = box
    for i in range(n):
        x = x0 + (r.uniform(0, x1 - x0) + T * vx * r.uniform(.6, 1.4)) % (x1 - x0); y = y0 + (r.uniform(0, y1 - y0) + T * sp * r.uniform(.6, 1.3)) % (y1 - y0); rr = r.uniform(3, 8)
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(240, 244, 255, 200))

# ---- el asiento de atrás: Mateo en su silla, con el cinturón, y la ventana de atrás con la ciudad que se aleja
VX0, VY0, VX1, VY1 = 120, 150, 960, 640
@lru_cache(1)
def _atras():
    im = Image.new("RGBA", (W, H), (22, 24, 40, 255)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((VX0 - 30, VY0 - 30, VX1 + 30, VY1 + 30), 90, fill=(14, 14, 24))
    d.rounded_rectangle((40, 560, 1040, 1520), 120, fill=ASI); d.rounded_rectangle((40, 560, 1040, 1520), 120, outline=ASI_L, width=6)
    for x in (220, 860): d.line((x, 640, x, 1500), fill=ASI_D, width=10)
    for hx in (130, 950): d.rounded_rectangle((hx - 100, 470, hx + 100, 640), 60, fill=ASI_L); d.rounded_rectangle((hx - 100, 470, hx + 100, 640), 60, outline=ASI, width=6)
    d.rounded_rectangle((0, 1480, W, H + 80), 70, fill=ASI_D)
    d.rounded_rectangle((300, 470, 780, 1700), 140, fill=(36, 92, 150)); d.rounded_rectangle((330, 500, 750, 1700), 120, fill=(46, 112, 176))     # la silla de Mateo (booster)
    d.rounded_rectangle((250, 900, 360, 1560), 50, fill=(30, 80, 132)); d.rounded_rectangle((720, 900, 830, 1560), 50, fill=(30, 80, 132))       # las alas de la silla
    return im
@lru_cache(1)
def _ciudad():
    im = Image.new("RGBA", (W * 2, VY1 - VY0), (0, 0, 0, 255)); d = ImageDraw.Draw(im); h = im.height; r = random.Random(52)
    for y in range(h): k = y / h; d.line((0, y, im.width, y), fill=(int(16 + 30 * k), int(22 + 26 * k), int(60 + 40 * k)))
    for i in range(26):
        x = r.randint(0, im.width); bw = r.randint(90, 200); bh = r.randint(140, 360); col = (r.randint(24, 40), r.randint(26, 44), r.randint(58, 80))
        d.rectangle((x, h - bh, x + bw, h), fill=col)
        for wy in range(h - bh + 24, h - 30, 48):
            for wx in range(x + 18, x + bw - 18, 40):
                if r.random() < .55: d.rectangle((wx, wy, wx + 18, wy + 22), fill=(255, 214, 140) if r.random() < .8 else (140, 200, 255))
    for x in range(0, im.width, 64):
        col = (ORO, (255, 90, 80), (110, 220, 140), (120, 180, 255))[(x // 64) % 4]; y = 40 + 20 * math.sin(x / 140)
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=col)
    d.rectangle((0, h - 40, im.width, h), fill=(60, 64, 84))
    return im
def atras(T, kind="feliz", lid=None, hx=540, hy=860, s=1.25, gorro_=0.0, nariz=None, carta_=False, abraza=False, txt=""):
    c = _atras().copy(); off = int((T * 160) % W); ci = _ciudad().crop((off, 0, off + (VX1 - VX0), VY1 - VY0))
    m = Image.new("L", ci.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, ci.width, ci.height), 70, fill=255); c.paste(ci, (VX0, VY0), m)
    nieve(c, T, 26, 3, (VX0, VY0, VX1, VY1), 90, 70)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle((VX0, VY0, VX1, VY1), 70, fill=(120, 150, 220, 34)); c.alpha_composite(g)
    by = 5 * math.sin(T * 8.3) + 3 * math.sin(T * 13.1)
    if nariz is None: nariz = T >= T_NARIZ
    nav(c, kind, hx, hy + by, s, T, lid)
    if nariz: nariz_mor(c, hx, hy + by, s)
    if gorro_ > 0: gorro(c, hx, hy + by, s, gorro_)
    cinturon(c, hx, hy + by, s)
    if carta_: carta_mano(c, hx, hy + by, s, T, txt)
    calido(c, .5); barrido(c, T); semaforo_luz(c, T, -1)
    return c
def cinturon(c, hx, hy, s):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); a = (hx - 250 * s, hy + 330 * s); b = (hx + 260 * s, hy + 900 * s)
    d.line((a, b), fill=(70, 72, 86), width=int(70 * s)); d.line((a, b), fill=(112, 116, 134), width=int(56 * s))
    for i in range(1, 9): t = i / 9; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; d.line((x - 18 * s, y + 16 * s, x + 18 * s, y - 16 * s), fill=(96, 100, 118), width=4)
    d.rounded_rectangle((b[0] - 50 * s, b[1] - 40 * s, b[0] + 50 * s, b[1] + 40 * s), int(14 * s), fill=(196, 198, 210)); d.rectangle((b[0] - 30 * s, b[1] - 12 * s, b[0] + 30 * s, b[1] + 12 * s), fill=(214, 56, 50))
    c.alpha_composite(lay)
def nariz_mor(c, hx, hy, s):
    d = ImageDraw.Draw(c); x, y = hx - 9 * s, hy + 66 * s; r = 17 * s
    d.ellipse((x - r, y - r * .9, x + r, y + r * .9), fill=MOR_L + (235,)); d.ellipse((x - r * .45, y - r * .55, x + r * .05, y - r * .1), fill=(214, 180, 250, 200))
def gorro(c, hx, hy, s, u=1.0):
    """El gorro de panadero de papá: blanco, enorme; le tapa las cejas. u: baja desde arriba al ponérselo."""
    e = ease(clamp(u)); dy = -700 * s * (1 - e); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bx0, bx1, by0, by1 = hx - 240 * s, hx + 240 * s, hy - 175 * s + dy, hy - 55 * s + dy
    for (px, py, pr) in ((-150, -250, 130), (0, -290, 150), (150, -250, 130), (-75, -360, 115), (80, -365, 115), (0, -420, 100)):
        x, y, r = hx + px * s, hy + py * s + dy, pr * s
        d.ellipse((x - r, y - r, x + r, y + r), fill=(206, 210, 222)); d.ellipse((x - r * .94, y - r * .96, x + r * .92, y + r * .9), fill=(246, 246, 250))
    d.rounded_rectangle((bx0, by0, bx1, by1), int(30 * s), fill=(206, 210, 222)); d.rounded_rectangle((bx0 + 6 * s, by0 + 4 * s, bx1 - 6 * s, by1 - 10 * s), int(26 * s), fill=(252, 252, 255))
    for i in range(1, 7): x = bx0 + (bx1 - bx0) * i / 7; d.line((x, by0 + 16 * s, x, by1 - 18 * s), fill=(224, 226, 236), width=max(2, int(6 * s)))
    d.text((hx, (by0 + by1) / 2), "PAN", font=font(F_BAL, 64 * s), fill=(214, 150, 40), anchor="mm")
    lay = lay.rotate(-6 * e, center=(hx, hy), resample=Image.BICUBIC); c.alpha_composite(lay)
def carta_mano(c, hx, hy, s, T, txt=""):
    """Mateo abraza la carta doblada contra el pecho (las dos manos encima)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x, y = hx + 10 * s, hy + 600 * s
    d.polygon([(x - 190 * s, y - 120 * s), (x + 190 * s, y - 150 * s), (x + 210 * s, y + 170 * s), (x - 170 * s, y + 200 * s)], fill=PAPEL)
    for xx in range(int(x - 190 * s), int(x + 200 * s), int(26 * s)): d.line((xx, y + 168 * s, xx + 18 * s, y + 186 * s), fill=ROJO_N, width=int(9 * s))
    d.text((x, y + 10 * s), txt, font=font(F_HAND, 120 * s), fill=MOR_D, anchor="mm") if txt else None
    for sg in (-1, 1):
        ex, ey = x + sg * 200 * s, y + 40 * s; d.ellipse((ex - 70 * s, ey - 62 * s, ex + 70 * s, ey + 62 * s), fill=PIEL_S); d.ellipse((ex - 64 * s, ey - 56 * s, ex + 64 * s, ey + 56 * s), fill=PIEL)
    c.alpha_composite(lay)

# ---- el regazo: la carta sobre un cuento, en sus piernas; el plumón morado
@lru_cache(1)
def _regazo():
    im = Image.new("RGBA", (W, H), ASI_D + (255,)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((-60, 300, 1140, 2000), 260, fill=(176, 36, 44)); r = random.Random(61)
    for y in range(320, H, 36):
        for x in range(0, W, 36): d.arc((x, y, x + 36, y + 30), 200, 340, fill=(150, 26, 36), width=4)
    d.rounded_rectangle((60, 500, 1030, 1380), 26, fill=(18, 50, 90)); d.rounded_rectangle((44, 484, 1018, 1364), 26, fill=(36, 92, 156), outline=(20, 56, 104), width=8)
    estrella(im, 960, 1330, 34, ORO, .3)
    im.alpha_composite(_carta())
    return im
NA_N = Nn(270, 740, 150, 110, 2501); NA_A = LN("A", 440, 740, 150, 120, 2510)
def _arco(cx, cy, rx, ry, a0, a1, n=18, seed=1, j=1.0):
    r = random.Random(seed); return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)) + r.uniform(-j, j), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)) + r.uniform(-j, j)) for i in range(n + 1)]
D_PAL = _poli([(570, 590), (570, 740)], 9, 2521, 1.2)
P_LOOP = _arco(570, 629, 84, 39, -90, 90, 18, 2522, 1.4) + [(568, 670), (566, 674)]
D_FIX = _arco(570, 665, 102, 75, -35, 90, 20, 2523, 1.4)
A2 = LN("A", 790, 740, 150, 120, 2531)
def regazo(T, pal=1.0, loop=1.0, fix=1.0, mano_=False, mama=0.0, brillo=(0, 0, 0), sacude=0.0, a2=(0, 0), b4=0.0):
    c = _regazo().copy(); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bt = 0
    for i, (sts, b) in enumerate(((NA_N, brillo[0]), (NA_A, brillo[1]), ([D_PAL, P_LOOP, D_FIX], brillo[2]))):
        if b > 0:
            g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); grafito(g, [(st, 1 if i < 2 else (pal, loop, fix)[k]) for k, st in enumerate(sts)], 44, ORO); g = g.filter(ImageFilter.GaussianBlur(14)); g.putalpha(g.getchannel("A").point(lambda v: int(v * min(1, b)))); lay.alpha_composite(g)
    grafito(lay, [(st, 1) for st in NA_N + NA_A], 13, AZ_LD)                                                       # la N y la A del Día 1 (lápiz azul)
    if b4 > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); grafito(g, [(A2[0], a2[0]), (A2[1], a2[1])], 44, ORO); g = g.filter(ImageFilter.GaussianBlur(14)); g.putalpha(g.getchannel("A").point(lambda v: int(v * min(1, b4)))); lay.alpha_composite(g)
    tip = grafito(lay, [(D_PAL, pal), (P_LOOP, loop), (D_FIX, fix)], 17, MOR_D)
    tip2 = grafito(lay, [(A2[0], a2[0]), (A2[1], a2[1])], 17, MOR_D)
    if a2[0] > 0 and fix >= 1:
        tip = tip2 if tip2 is not None else (A2[1][-1] if a2[1] > 0 else A2[0][-1])
    c.alpha_composite(lay)
    if mano_:
        if tip is None: tip = D_FIX[-1] if fix > 0 else (D_FIX[0] if mama > 0 else P_LOOP[-1]) if loop > 0 else D_PAL[-1] if pal > 0 else D_PAL[0]
        mano_mor(c, tip, T, .72, tiembla=1.2 + 9 * sacude)
        mano_mama(c, tip, T, mama)
    calido(c, .4); barrido(c, T, off=.7); semaforo_luz(c, T)
    return c, tip

# ---- adelante: el parabrisas, tus manos en el volante y papá en el asiento del copiloto
@lru_cache(1)
def _frente_bg():
    im = Image.new("RGBA", (W, H), (14, 14, 26, 255)); d = ImageDraw.Draw(im)
    d.polygon([(70, 240), (1010, 240), (1060, 1180), (20, 1180)], fill=(18, 24, 58))
    d.polygon([(70, 760), (1010, 760), (1060, 1180), (20, 1180)], fill=(44, 46, 60)); d.polygon([(470, 760), (610, 760), (1060, 1180), (20, 1180)], fill=(56, 58, 74))
    for x, y, bw, bh in ((70, 520, 160, 240), (230, 580, 120, 180), (780, 540, 230, 220), (700, 610, 90, 150)):
        d.rectangle((x, y, x + bw, y + bh), fill=(28, 32, 64))
        for wy in range(y + 20, y + bh - 20, 40):
            for wx in range(x + 14, x + bw - 14, 34): d.rectangle((wx, wy, wx + 14, wy + 18), fill=(255, 214, 140))
    d.rectangle((0, 1180, W, H), fill=(24, 22, 32)); d.rounded_rectangle((-40, 1160, 1120, 1320), 60, fill=(34, 32, 44))
    for gx in (250, 360): d.ellipse((gx - 46, 1200, gx + 46, 1292), outline=(255, 150, 60), width=5); d.line((gx, 1246, gx + 28, 1218), fill=(255, 190, 120), width=4)
    d.rounded_rectangle((480, 1190, 600, 1280), 18, fill=(10, 30, 46)); d.text((540, 1235), "19:52", font=font(F_ANTON, 44), fill=(120, 220, 255), anchor="mm")
    return im
def _calle_luces(c, T, box):
    d = ImageDraw.Draw(c); x0, y0, x1, y1 = box
    for j, yy in enumerate((330, 470)):
        for i in range(14):
            x = x0 + ((i * 90 + T * 60 * (1 + j)) % (x1 - x0)); y = yy + 26 * math.sin((x - x0) / 150 + j)
            col = (ORO, (255, 90, 80), (110, 220, 140), (120, 180, 255))[(i + j) % 4]; a = .6 + .4 * math.sin(T * 3 + i)
            d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=col + (int(60 * a),)); d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=col)
def frente(T, papa_hab=None, gira=0.0, sema=None, panaderia=False, gorro_papa=False, panza=0.0, mueve=True, gente=True):
    c = _frente_bg().copy(); d = ImageDraw.Draw(c)
    sp = 0 if not mueve else 1
    for i in range(6):                                                                                    # rayas del carril que vienen hacia ti
        u = ((i / 6) + T * .45 * sp) % 1; y = 770 + 410 * u * u; w_ = 6 + 30 * u * u; h_ = 10 + 60 * u * u
        d.polygon([(540 - w_, y), (540 + w_, y), (540 + w_ * 1.1, y + h_), (540 - w_ * 1.1, y + h_)], fill=(236, 226, 170))
    if panaderia:
        d.rectangle((640, 420, 1010, 780), fill=(156, 92, 60)); d.rectangle((680, 560, 980, 770), fill=(255, 214, 140)); d.rectangle((640, 430, 1010, 500), fill=(120, 40, 40))
        d.text((825, 466), "PANADERÍA", font=font(F_BAL, 46), fill=CREMA, anchor="mm")
        for i in range(5): d.ellipse((700 + i * 55, 690, 750 + i * 55, 730), fill=(196, 128, 60))
    _calle_luces(c, T, (70, 240, 1010, 760)); nieve(c, T, 40, 9, (70, 240, 1010, 1160), -20, 160)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).polygon([(330, 1180), (750, 1180), (620, 800), (460, 800)], fill=(255, 240, 190, 60)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(30)))
    if sema:
        d = ImageDraw.Draw(c); d.line((540, 240, 540, 300), fill=(20, 20, 26), width=10); d.rounded_rectangle((480, 300, 600, 600), 24, fill=(22, 22, 28))
        for i, col in enumerate(((255, 60, 54), (255, 190, 40), (60, 230, 120))):
            on = (sema == "rojo" and i == 0) or (sema == "verde" and i == 2); y = 350 + i * 100
            if on: g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((420, y - 120, 660, y + 120), fill=col + (120,)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(40)))
            ImageDraw.Draw(c).ellipse((508, y - 34, 572, y + 34), fill=col if on else _rot_(col, .25))
    if not gente: return c
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); SIL = (28, 26, 46); RIM = (255, 190, 110)
    d.rounded_rectangle((90, 860, 470, 1500), 90, fill=(40, 40, 56)); d.rounded_rectangle((610, 860, 990, 1500), 90, fill=(40, 40, 56))       # respaldos
    hx, hy = 300, 980                                                                                     # tú, de espaldas: pelo con moño
    d.ellipse((hx - 128, hy - 140, hx + 128, hy + 130), fill=(84, 52, 36)); d.ellipse((hx - 60, hy - 230, hx + 60, hy - 110), fill=(84, 52, 36)); d.rounded_rectangle((hx - 190, hy + 100, hx + 190, hy + 420), 120, fill=(36, 112, 92))
    px = 800 - 30 * gira; py = 975 - (6 if papa_hab is not None and talk(papa_hab, T) else 0) * abs(math.sin(T * 14))
    d.ellipse((px - 132, py - 142, px + 132, py + 132), fill=RIM); d.rounded_rectangle((px - 226, py + 92, px + 226, py + 470), 130, fill=RIM)
    d.ellipse((px - 124, py - 134, px + 124, py + 124), fill=SIL); d.rounded_rectangle((px - 218, py + 100, px + 218, py + 470), 124, fill=SIL)
    if gira > 0:                                                                                          # gira la cabeza: perfil (nariz y oreja)
        d.polygon([(px - 120, py - 10), (px - 120 - 46 * gira, py + 18), (px - 116, py + 40)], fill=SIL); d.ellipse((px - 20, py - 30, px + 30, py + 34), fill=(46, 42, 70))
    if panza > 0:                                                                                         # «como yo»: la panza redonda de papá
        k = back(panza); d.ellipse((px - 160 - 170 * k, py + 210, px + 70, py + 470 + 30 * k), fill=RIM); d.ellipse((px - 150 - 170 * k, py + 220, px + 60, py + 460 + 30 * k), fill=SIL)
    if gorro_papa: d.ellipse((px - 60, py + 300, px + 80, py + 420), fill=(246, 246, 250)); d.ellipse((px - 40, py + 240, px + 70, py + 340), fill=(246, 246, 250))
    c.alpha_composite(lay)
    d = ImageDraw.Draw(c); wx, wy = 300, 1340                                                              # el volante y tus manos (sin contornos)
    d.ellipse((wx - 250, wy - 250, wx + 250, wy + 250), outline=(30, 30, 40), width=42); d.ellipse((wx - 70, wy - 60, wx + 70, wy + 60), fill=(30, 30, 40))
    for sg in (-1, 1):
        ex, ey = wx + sg * 220, wy - 140; bx_ = wx + sg * 90; d.line((ex, ey, bx_, H + 60), fill=(30, 96, 78), width=120); d.line((ex, ey, bx_, H + 60), fill=(36, 112, 92), width=104)
        d.ellipse((ex - 64, ey - 70, ex + 64, ey + 60), fill=(210, 154, 120)); d.ellipse((ex - 58, ey - 64, ex + 58, ey + 54), fill=(236, 186, 150))
    calido(c, .3); semaforo_luz(c, T)
    return c

# ---- el retrovisor: Mateo, al revés como en un espejo
def espejo(T, **kw):
    fondo = _frente_bg().copy(); _calle_luces(fondo, T, (70, 240, 1010, 760)); fondo = fondo.filter(ImageFilter.GaussianBlur(16))
    a = atras(T, **kw); hx, hy = kw.get("hx", 540), kw.get("hy", 860)
    cara = a.crop((hx - 430, hy - 520, hx + 430, hy + 300)).transpose(Image.FLIP_LEFT_RIGHT).resize((800, 762), Image.BILINEAR)
    d = ImageDraw.Draw(fondo); d.line((540, 0, 540, 520), fill=(20, 20, 26), width=40)
    d.rounded_rectangle((110, 500, 970, 1300), 120, fill=(18, 18, 24)); m = Image.new("L", cara.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 800, 762), 100, fill=255)
    fondo.paste(cara, (140, 520), m)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).polygon([(160, 540), (420, 540), (160, 900)], fill=(255, 255, 255, 34)); fondo.alpha_composite(g)
    calido(fondo, .3); semaforo_luz(fondo, T)
    return fondo

# ---- afuera: la calle nevada; el carro (de lado) y, al final, la panadería con luz
@lru_cache(1)
def _calle_bg():
    im = Image.new("RGBA", (W * 3, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im); r = random.Random(71)
    for y in range(H): k = y / H; d.line((0, y, im.width, y), fill=(int(14 + 26 * k), int(20 + 22 * k), int(56 + 36 * k)))
    for i in range(40): x, y = r.randint(0, im.width), r.randint(0, 700); d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(255, 250, 220))
    x = 0
    while x < im.width:
        bw = r.randint(260, 420); bh = r.randint(420, 760); col = (r.randint(40, 70), r.randint(36, 56), r.randint(70, 100))
        d.rectangle((x, 1300 - bh, x + bw, 1300), fill=col); d.polygon([(x - 20, 1300 - bh), (x + bw / 2, 1300 - bh - 150), (x + bw + 20, 1300 - bh)], fill=(240, 244, 255))
        for wy in range(1300 - bh + 60, 1260, 120):
            for wx in range(x + 40, x + bw - 60, 110): d.rectangle((wx, wy, wx + 60, wy + 70), fill=(255, 214, 140) if r.random() < .7 else (40, 50, 90))
        x += bw + r.randint(20, 60)
    d.rectangle((0, 1300, im.width, 1380), fill=(230, 236, 250)); d.rectangle((0, 1380, im.width, H), fill=(42, 44, 58))
    for x in range(0, im.width, 260): d.rectangle((x, 1640, x + 140, 1660), fill=(236, 226, 170))
    for x in range(0, im.width, 64):
        col = (ORO, (255, 90, 80), (110, 220, 140), (120, 180, 255))[(x // 64) % 4]; y = 300 + 30 * math.sin(x / 180); d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=col)
    return im
def carro_lado(c, x, y, T, rueda=True, s=1.0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); q = lambda *v: tuple(x + a * s if i % 2 == 0 else y + a * s for i, a in enumerate(v))
    d.ellipse(q(-330, 120, 330, 200), fill=(0, 0, 0, 90))
    d.rounded_rectangle(q(-340, -40, 340, 130), int(60 * s), fill=CARRO); d.polygon([q(-220, -40), q(-150, -190), q(170, -190), q(250, -40)], fill=CARRO)
    d.polygon([q(-196, -46), q(-140, -170), q(-10, -170), q(-10, -46)], fill=(255, 214, 150)); d.polygon([q(10, -46), q(10, -170), q(160, -170), q(226, -46)], fill=(255, 214, 150))
    d.ellipse(q(80, -150, 150, -80), fill=(84, 52, 36)); d.ellipse(q(-120, -150, -40, -70), fill=(28, 26, 46))       # siluetas de adentro
    d.rectangle(q(-340, 30, 340, 46), fill=CARRO_D); d.ellipse(q(300, -10, 352, 40), fill=(255, 244, 200)); d.rectangle(q(-344, 0, -320, 40), fill=(226, 54, 50))
    for wx in (-200, 200):
        d.ellipse(q(wx - 76, 64, wx + 76, 216), fill=(22, 22, 28)); d.ellipse(q(wx - 40, 100, wx + 40, 180), fill=(170, 176, 190))
        if rueda:
            for k in range(3): a = -T * 9 + k * 2.09; d.line(q(wx, 140, wx + 36 * math.cos(a), 140 + 36 * math.sin(a)), fill=(90, 94, 110), width=int(8 * s))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).polygon([q(340, 10), q(900, -80), q(900, 160)], fill=(255, 240, 190, 70)); lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(24)), (0, 0))
    c.alpha_composite(lay)
def panaderia(c, x, T):
    d = ImageDraw.Draw(c); d.rectangle((x, 640, x + 620, 1300), fill=(150, 88, 58)); d.polygon([(x - 30, 640), (x + 310, 470), (x + 650, 640)], fill=(240, 244, 255))
    d.rectangle((x + 440, 380, x + 520, 600), fill=(120, 70, 50))
    for i in range(3): y = 340 - ((T * 60 + i * 70) % 210); d.ellipse((x + 450 + 14 * math.sin(T + i), y - 40, x + 530 + 14 * math.sin(T + i), y + 30), fill=(150, 150, 176))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((x - 100, 800, x + 720, 1500), fill=(255, 200, 110, 110)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
    d = ImageDraw.Draw(c); d.rectangle((x + 40, 900, x + 380, 1220), fill=(255, 214, 140)); d.rectangle((x + 430, 920, x + 580, 1300), fill=(255, 226, 170))
    for i in range(6): d.ellipse((x + 60 + i * 52, 1150, x + 110 + i * 52, 1200), fill=(196, 128, 60))
    for i in range(3): d.ellipse((x + 80 + i * 100, 1060, x + 160 + i * 100, 1110), fill=(214, 150, 70))
    for i in range(9): d.rectangle((x + i * 70, 760, x + i * 70 + 35, 840), fill=(214, 54, 50)); d.rectangle((x + i * 70 + 35, 760, x + i * 70 + 70, 840), fill=CREMA)
    d.rounded_rectangle((x + 100, 660, x + 520, 750), 20, fill=(70, 36, 28)); d.text((x + 310, 705), "PANADERÍA", font=font(F_BAL, 64), fill=ORO, anchor="mm")
def calle(T, t0, scroll=True, x_pan=None, car_x=540, para=0.0):
    off = int((T * 420 if scroll else 0) % (W * 2)); c = _calle_bg().crop((off, 0, off + W, H))
    if x_pan is not None: panaderia(c, x_pan, T)
    nieve(c, T, 60, 11, (0, 0, W, H), -180 if scroll else -30, 140)
    carro_lado(c, car_x, 1640 + 3 * math.sin(T * 10) * (1 - para), T, scroll or para < 1)
    calido(c, .3)
    return c

# ---- la ventana de al lado: papá entra a la panadería y te dice adiós
def ventana(T, t0, papa_x=560, adios=True, lejos=0.0):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 255)); fuera = _calle_bg().crop((W, 0, W * 2, H)); panaderia(fuera, 230 - int(700 * ease(lejos)), T)
    if lejos < .5:
        put(fuera, "papa_silueta", papa_x, 1010 + 200 * lejos, .55)
        if adios:
            d = ImageDraw.Draw(fuera); a = math.sin(T * 7) * .5; hx, hy = papa_x + 130, 640
            ax = hx + 50 * math.sin(a); d.line((papa_x + 60, 760, ax, hy), fill=(30, 26, 50), width=44); d.ellipse((ax - 36, hy - 40, ax + 36, hy + 32), fill=(30, 26, 50))
    nieve(fuera, T, 50, 13, (0, 0, W, H), -30, 120)
    fuera = fuera.resize((int(W * 1.15), int(H * 1.15)), Image.BILINEAR).crop((80, 120, 80 + W, 120 + H))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle((90, 300, 990, 1500), 140, fill=255); c.paste(fuera, (0, 0), m)
    d = ImageDraw.Draw(c); d.rectangle((0, 1500, W, H), fill=ASI_D); d.rounded_rectangle((60, 1440, 1020, 1580), 40, fill=(52, 54, 70))
    vaho = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(vaho).rounded_rectangle((90, 300, 990, 1500), 140, outline=(200, 210, 230, 120), width=120); c.alpha_composite(vaho.filter(ImageFilter.GaussianBlur(50)))
    return c

# ---- la encuesta de ayer
def encuesta(c, T, t0):
    k = pop(T, t0, .3)
    if k <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x0, y0, x1, y1 = 130, 640, 950, 1160
    d.rounded_rectangle((x0 + 8, y0 + 14, x1 + 8, y1 + 14), 40, fill=(0, 0, 0, 110)); d.rounded_rectangle((x0, y0, x1, y1), 40, fill=CREMA + (255,), outline=ORO_D + (255,), width=6)
    d.text((540, y0 + 74), "AYER VOTARON", font=font(F_BAL, 58), fill=OL, anchor="mm")
    for i, (txt, pct, col) in enumerate((("LE AYUDAS", 75, VERDE_N), ("QUE LA HAGA SOLO", 25, ROJO_N))):
        by = y0 + 170 + i * 150; u = ease(u_(T, t0 + .3 + i * .15, .9))
        d.rounded_rectangle((x0 + 50, by, x1 - 50, by + 104), 52, fill=(230, 224, 210)); d.rounded_rectangle((x0 + 50, by, x0 + 50 + (x1 - x0 - 100) * pct / 100 * u + 1, by + 104), 52, fill=col)
        d.text((x0 + 90, by + 52), txt, font=font(F_BAL, 46), fill=CREMA if pct > 50 else OL, anchor="lm"); d.text((x1 - 90, by + 52), f"{int(pct * u)} %", font=font(F_ANTON, 56), fill=OL, anchor="rm")
    if k < 1: lay = lay.resize((int(W * k), int(H * k)), Image.BILINEAR); c.alpha_composite(lay, (int(W * (1 - k) / 2), int(H * (1 - k) / 2)))
    else: c.alpha_composite(lay)

# ---- papá con cara: se gira desde el asiento del copiloto (mismo estilo que Mateo: piel, contorno y pelo de su paleta)
P_PIEL, P_PIEL_S, P_OL, P_PELO, P_PELO_D, P_CHAQ, P_CHAQ_D = (243, 194, 155), (216, 153, 111), (29, 22, 48), (74, 46, 30), (47, 28, 18), (46, 66, 112), (32, 46, 82)
def papa_cara(c, cx, cy, s, T, lid=None, expr="feliz", panza=0.0, gorro_mano=0.0):
    K = 2; n = int(900 * s); lay = Image.new("RGBA", (n * K, int(n * 1.25) * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = n * K / 2, n * K * .42; q = lambda *v: tuple((ox if i % 2 == 0 else oy) + a * s * K for i, a in enumerate(v)); w = lambda v: max(1, int(v * s * K))
    # cuerpo: chaqueta azul de trabajo con la camiseta blanca de panadero
    bulge = 120 * back(panza) if panza > 0 else 0
    d.rounded_rectangle(q(-360 - bulge * .2, 190, 360 + bulge * .2, 760), w(170), fill=P_CHAQ, outline=P_OL, width=w(7))
    if bulge: d.ellipse(q(-250 - bulge, 380, 250 + bulge, 820), fill=P_CHAQ, outline=P_OL, width=w(7)); d.rectangle(q(-240 - bulge, 380, 240 + bulge, 520), fill=P_CHAQ)
    d.polygon([q(-95, 196), q(95, 196), q(0, 340)], fill=(250, 248, 240), outline=P_OL, width=w(6))
    d.line(q(-95, 196, -30, 420), fill=P_CHAQ_D, width=w(14)); d.line(q(95, 196, 30, 420), fill=P_CHAQ_D, width=w(14))
    d.rectangle(q(-58, 110, 58, 215), fill=P_PIEL_S); d.line(q(-58, 110, -58, 205), fill=P_OL, width=w(6)); d.line(q(58, 110, 58, 205), fill=P_OL, width=w(6))
    # orejas y cabeza
    for sg in (-1, 1): d.ellipse(q(sg * 158 - 36, -40, sg * 158 + 36, 52), fill=P_PIEL, outline=P_OL, width=w(6)); d.ellipse(q(sg * 158 - 16, -18, sg * 158 + 14, 30), fill=P_PIEL_S)
    d.rounded_rectangle(q(-162, -200, 162, 190), w(150), fill=P_PIEL, outline=P_OL, width=w(7))
    barba = Image.new("L", lay.size, 0); ImageDraw.Draw(barba).ellipse(q(-150, -40, 150, 186), fill=150); ImageDraw.Draw(barba).ellipse(q(-112, -120, 112, 100), fill=0)
    lay.paste(Image.new("RGBA", lay.size, (176, 128, 96, 255)), (0, 0), barba); d = ImageDraw.Draw(lay)
    d.rounded_rectangle(q(-162, -200, 162, 190), w(150), outline=P_OL, width=w(7))
    # pelo (mismo castaño que Mateo): volumen arriba, raya al lado y mechones
    hp = [q(-166, -40), q(-174, -120), q(-150, -190), q(-96, -236), q(-20, -252), q(60, -246), q(124, -214), q(166, -156), q(172, -60), q(150, -86), q(132, -128),
          q(70, -140), q(20, -120), q(-30, -150), q(-90, -128), q(-136, -96), q(-150, -40)]
    d.polygon(hp, fill=P_PELO, outline=P_OL, width=w(7))
    for a_, b_ in (((-110, -200), (-40, -150)), ((-20, -232), (40, -170)), ((60, -226), (120, -170))): d.line(q(*a_, *b_), fill=P_PELO_D, width=w(9))
    d.polygon([q(-60, -244), q(-20, -292), q(10, -246)], fill=P_PELO, outline=P_OL, width=w(6))
    # cejas, ojos, nariz, mejillas y boca
    sube = 14 if expr == "sorpresa" else 0
    for sg in (-1, 1): d.line(q(sg * 96, -82 - sube, sg * 28, -96 - sube), fill=P_PELO_D, width=w(20))
    if expr == "risa":
        for sg in (-1, 1): d.arc(q(sg * 62 - 34, -54, sg * 62 + 34, 4), 200, 340, fill=P_OL, width=w(9))
    else:
        for sg in (-1, 1):
            ex = sg * 62; d.ellipse(q(ex - 32, -62, ex + 32, 6), fill=(255, 253, 244), outline=P_OL, width=w(6))
            mx = 6 * math.sin(T * .9); d.ellipse(q(ex - 17 + mx, -44, ex + 17 + mx, -6), fill=(96, 58, 34)); d.ellipse(q(ex - 9 + mx, -34, ex + 9 + mx, -14), fill=P_OL); d.ellipse(q(ex - 4 + mx, -38, ex + 3 + mx, -31), fill=(255, 255, 255))
    d.ellipse(q(-24, 4, 24, 58), fill=P_PIEL_S); d.arc(q(-24, 4, 24, 58), 20, 160, fill=P_OL, width=w(5))
    for sg in (-1, 1): d.ellipse(q(sg * 98 - 34, 34, sg * 98 + 34, 72), fill=(241, 140, 131))
    if lid is not None and talk(lid, T):
        a = .35 + .65 * abs(math.sin(T * 15)); d.ellipse(q(-46, 88, 46, 100 + 52 * a), fill=(122, 30, 44), outline=P_OL, width=w(6)); d.ellipse(q(-26, 104 + 30 * a, 26, 98 + 50 * a), fill=(234, 129, 119))
        d.chord(q(-40, 90, 40, 112), 180, 360, fill=(255, 253, 244))
    elif expr == "risa": d.chord(q(-62, 70, 62, 160), 0, 180, fill=(122, 30, 44), outline=P_OL, width=w(6)); d.chord(q(-50, 74, 50, 100), 0, 180, fill=(255, 253, 244))
    else: d.arc(q(-56, 62, 56, 130), 25, 155, fill=P_OL, width=w(8))
    lay = lay.resize((n, int(n * 1.25)), Image.LANCZOS)
    c.alpha_composite(lay, (int(cx - n / 2), int(cy - n * .42)))
def mano_adulto(c, x, y, s=1.0, ang=-.35, manga=P_CHAQ):
    """Mano de papá (dorso, mano derecha), sin contornos: palma de 5 lados, dedos juntos (el medio el más largo), pulgar bajo a ~40°."""
    SK, SKS = (243, 194, 155), (216, 153, 111); K = 2; n = int(520 * s)
    lay = Image.new("RGBA", (n * K, n * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); o = n * K / 2
    q = lambda px, py: (o + px * s * K, o + py * s * K)
    d.line([q(10, 120), q(40, 260)], fill=_rot_(manga, .8), width=int(150 * s * K)); d.line([q(10, 120), q(40, 260)], fill=manga, width=int(134 * s * K))
    palma = [q(-62, -40), q(-20, -58), q(30, -56), q(66, -36), q(60, 52), q(-56, 58)]
    nud = [(-48, -44, 70), (-16, -54, 84), (18, -52, 78), (50, -40, 62)]
    for col, gr in ((SKS, 6), (SK, 0)):
        d.polygon([q(px + (gr if px > 0 else -gr), py) for px, py in [(-62, -40), (-20, -58), (30, -56), (66, -36), (60, 52), (-56, 58)]], fill=col)
        for fx, fy, L in nud:
            ex, ey = fx + 6, fy - L; d.line([q(fx, fy), q(ex, ey)], fill=col, width=int((30 + gr) * s * K)); d.ellipse([*q(ex - 15 - gr / 2, ey - 15 - gr / 2), *q(ex + 15 + gr / 2, ey + 15 + gr / 2)], fill=col)
        d.line([q(-50, 40), q(-104, -4), q(-122, -40)], fill=col, width=int((34 + gr) * s * K), joint="curve"); d.ellipse([*q(-138 - gr / 2, -56 - gr / 2), *q(-106 + gr / 2, -24 + gr / 2)], fill=col)
    for fx, fy, L in nud: d.ellipse([*q(fx - 7, fy - L + 2), *q(fx + 13, fy - L + 16)], fill=(250, 222, 200))
    lay = lay.rotate(math.degrees(-ang), resample=Image.BICUBIC).resize((n, n), Image.LANCZOS)
    c.alpha_composite(lay, (int(x - n / 2), int(y - n / 2)))
@lru_cache(4)
def _fondo_papa(pan):
    return frente(0, panaderia=pan, mueve=False, gente=False).filter(ImageFilter.GaussianBlur(10))
def papa_gira(T, lid=None, expr="feliz", panza=0.0, pan=False, sema=None, gorro_=0.0, s=1.3, cx=600, cy=860):
    """Papá gira la cabeza hacia el asiento de atrás: se le ve la cara. Detrás, el parabrisas de noche."""
    c = _fondo_papa(pan).copy(); _calle_luces(c, T, (70, 240, 1010, 760)); nieve(c, T, 30, 19, (70, 240, 1010, 1160), -20, 140)
    d = ImageDraw.Draw(c); d.rounded_rectangle((330, 700, 1100, 2100), 150, fill=(44, 44, 60)); d.rounded_rectangle((330, 700, 1100, 2100), 150, outline=(64, 64, 84), width=8)
    d.rounded_rectangle((560, 520, 860, 720), 70, fill=(52, 52, 70))
    by = 4 * math.sin(T * 8.3)
    papa_cara(c, cx, cy + by, s, T, lid, expr, panza)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).line((cx - 330 * s, cy + 250 * s, cx + 120 * s, cy + 900 * s), fill=(70, 72, 86), width=int(56 * s)); c.alpha_composite(lay)
    if panza > 0: mano_adulto(c, cx - 40 + 18 * math.sin(T * 14), cy + 560 * s + by, .95)
    if gorro_ > 0:
        u = ease(clamp(gorro_)); gx, gy = cx - 40 - 150 * u, cy + 380 - 220 * u
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gorro(g, gx, gy + 330 * .6, .6, 1); c.alpha_composite(g); mano_adulto(c, gx + 110, gy + 150, .9)
    else: mano_adulto(c, cx - 330, cy + 330 + by, .9)
    calido(c, .35); barrido(c, T, off=1.3)
    if sema: semaforo_luz(c, T)
    return c

# ================================================================ CUENTA NUEVA · «LA CARTA DE MATEO» · DÍA 3 — «La abuela» (episodio 208)
# UN lugar: el baño de noche mientras se llena la tina (azulejos aqua, cenefa roja, ventanita con nieve, vapor). Lápiz VERDE.
# Truco: la P en el espejo empañado (un palito + media panza arriba). Niños: la espuma se come la hoja y le queda barba de Santa.
# Giro: llega la abuela, abre el seguro desde afuera y lee «Nada p…». Pregunta nueva: «¿Nada p… qué?».
NOCHES = 18
AZT = (172, 216, 222); AZT_D = (138, 186, 196); ESM = (248, 250, 252); ESM_S = (204, 216, 228); AGUA = (118, 188, 214); AGUA_D = (84, 150, 186)
VERDE_P = (36, 164, 84); VERDE_PD = (22, 112, 56); MADERA3 = (170, 112, 66); MADERA3_D = (128, 80, 44); LATON = (222, 176, 80); LATON_D = (164, 120, 40)
LILA = (190, 148, 214)
T_HUD = S("L02") - .1

@lru_cache(3)
def _pared3(blur=0):
    im = Image.new("RGBA", (W, H), AZT + (255,)); d = ImageDraw.Draw(im)
    for row, y in enumerate(range(0, H, 120)):
        off = 60 if row % 2 else 0
        for x in range(-off, W + 120, 120):
            col = (250, 246, 236) if row == 5 and (x // 120) % 2 == 0 else ROJO_N if row == 5 else AZT if (x // 120 + row) % 5 else (186, 226, 230)
            d.rectangle((x + 3, y + 3, x + 117, y + 117), fill=col)
            if row != 5: d.line((x + 14, y + 16, x + 44, y + 16), fill=(214, 240, 242), width=5)
    d.rectangle((0, 0, W, H), outline=None)
    for x in range(0, W, 120): d.line((x + (60 if False else 0), 0, x, 0), fill=AZT_D)
    d.rounded_rectangle((690, 230, 990, 560), 22, fill=(14, 22, 60))                                     # la ventanita: noche con nieve
    r = random.Random(31)
    for i in range(26): x, y = r.randint(706, 974), r.randint(246, 544); rr = r.uniform(2, 5); d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(240, 244, 255))
    d.rectangle((690, 500, 990, 560), fill=(236, 240, 250))
    d.rounded_rectangle((690, 230, 990, 560), 22, outline=ESM, width=18); d.line((840, 230, 840, 560), fill=ESM, width=12); d.line((690, 395, 990, 395), fill=ESM, width=12)
    d.rounded_rectangle((50, 230, 330, 270), 14, fill=(200, 206, 214)); d.rectangle((60, 270, 320, 640), fill=ROJO_N)        # la toalla roja con rayas verdes
    for y in (560, 590): d.rectangle((60, y, 320, y + 16), fill=VERDE_N)
    for x in range(66, 320, 22): d.line((x, 640, x, 662), fill=ROJO_N, width=8)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(g); dg.ellipse((-300, -200, 800, 900), fill=(255, 214, 150, 90)); dg.ellipse((500, 900, 1500, 1900), fill=(40, 70, 140, 70))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(160)))
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return im

def burbuja3(d, x, y, r, a=255):
    """Una burbuja de espuma: blanca, sombra azulada abajo, brillo arriba. Sin contorno negro."""
    if r < 2: return
    d.ellipse((x - r, y - r, x + r, y + r), fill=(206, 224, 236, a)); d.ellipse((x - r * .94, y - r, x + r * .9, y + r * .82), fill=(252, 253, 255, a))
    d.ellipse((x - r * .55, y - r * .62, x - r * .1, y - r * .22), fill=(255, 255, 255, a)); d.ellipse((x + r * .2, y + r * .2, x + r * .5, y + r * .5), fill=(220, 236, 246, a))
@lru_cache(8)
def _espuma_pts(seed, n, x0, y0, x1, y1, rmin, rmax):
    r = random.Random(seed); return [(r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(rmin, rmax), r.uniform(0, 6.28)) for _ in range(n)]
def espuma(c, T, box, n, seed, rmin=18, rmax=60, keep=lambda x, y: True, alpha=1.0, wob=4):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x, y, rr, ph in sorted(_espuma_pts(seed, n, *box, rmin, rmax), key=lambda p: p[1]):
        if keep(x, y): burbuja3(d, x + wob * math.sin(T * 2 + ph), y + wob * math.cos(T * 1.7 + ph), rr * (1 + .04 * math.sin(T * 3 + ph)), int(255 * alpha))
    c.alpha_composite(lay)
def vapor(c, T, n=7, seed=8, a=60):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = random.Random(seed)
    for i in range(n):
        x0, sp, ph, rr = r.uniform(80, 1000), r.uniform(40, 90), r.uniform(0, 1), r.uniform(120, 220)
        u = (T * sp / 1400 + ph) % 1; x = x0 + 80 * math.sin(T * .6 + i); y = 1300 - 1300 * u
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 255, 255, int(a * math.sin(PI_ * u))))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(50)))
def patito(c, x, y, s, T, rot=0):
    lay = Image.new("RGBA", (int(420 * s), int(360 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); q = lambda *v: tuple(a * s for a in v)
    d.ellipse(q(30, 150, 330, 330), fill=(230, 176, 30)); d.ellipse(q(36, 146, 322, 316), fill=(255, 210, 50))
    d.ellipse(q(180, 30, 340, 190), fill=(230, 176, 30)); d.ellipse(q(184, 28, 334, 180), fill=(255, 214, 60))
    d.polygon([q(320, 100), q(410, 118), q(318, 146)], fill=(240, 120, 40)); d.ellipse(q(262, 80, 292, 110), fill=(30, 30, 40)); d.ellipse(q(270, 86, 280, 96), fill=(255, 255, 255))
    d.ellipse(q(70, 190, 190, 270), fill=(240, 194, 40))
    paste_rot(c, lay, x, y + 8 * math.sin(T * 2.6), 1.0, rot + 6 * math.sin(T * 1.9))

def mano_verde(c, tip, T, s=.8, manga=ROJO_N, tiembla=1.2, gira=0):
    """La mano de Mateo con el lápiz VERDE (entra desde abajo a la derecha). Sin contornos negros."""
    K = 2; n = int(1150 * s); lay = Image.new("RGBA", (n * K, n * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); q = lambda *v: tuple(a * s * K for a in v)
    man2 = tuple(int(v * .78) for v in manga)
    d.line(q(560, 600, 1200, 1240), fill=man2, width=int(292 * s * K)); d.line(q(560, 600, 1200, 1240), fill=manga, width=int(268 * s * K))
    d.line(q(505, 545, 560, 600), fill=(250, 244, 230), width=int(300 * s * K))
    d.polygon([q(40, 40), q(150, 92), q(92, 150)], fill=(236, 200, 150)); d.polygon([q(40, 40), q(84, 62), q(62, 84)], fill=VERDE_PD)     # la punta afilada
    d.line(q(118, 118, 540, 540), fill=VERDE_PD, width=int(66 * s * K)); d.line(q(122, 112, 534, 524), fill=VERDE_P, width=int(44 * s * K))
    d.ellipse(q(250, 262, 632, 644), fill=PIEL_S); d.ellipse(q(260, 270, 620, 630), fill=PIEL)
    for a, b in ((250, 470), (300, 548), (368, 606)): d.ellipse(q(a - 62, b - 62, a + 62, b + 62), fill=PIEL_S); d.ellipse(q(a - 55, b - 58, a + 55, b + 50), fill=PIEL)
    d.line(q(262, 240, 372, 330), fill=PIEL_S, width=int(104 * s * K)); d.ellipse(q(210, 188, 314, 292), fill=PIEL_S)
    d.line(q(262, 240, 372, 330), fill=PIEL, width=int(90 * s * K)); d.ellipse(q(217, 195, 307, 285), fill=PIEL); d.ellipse(q(228, 204, 270, 246), fill=(252, 220, 196))
    d.ellipse(q(300, 330, 440, 452), fill=PIEL_S); d.ellipse(q(306, 336, 434, 446), fill=PIEL)
    lay = lay.resize((n, n), Image.LANCZOS)
    if gira:                                                                    # gira la mano alrededor de la punta del lápiz
        big = Image.new("RGBA", (2 * n, 2 * n), (0, 0, 0, 0)); big.alpha_composite(lay, (int(n - 46 * s), int(n - 46 * s)))
        lay = big.rotate(gira, center=(n, n), resample=Image.BICUBIC); tip = (tip[0] - n + 46 * s, tip[1] - n + 46 * s)
    x, y = int(tip[0] - 46 * s + tiembla * math.sin(T * 31)), int(tip[1] - 46 * s + tiembla * math.cos(T * 27))
    cx, cy = max(0, -x), max(0, -y)
    if cx < lay.width and cy < lay.height: c.alpha_composite(lay.crop((cx, cy, lay.width, lay.height)), (x + cx, y + cy))

# ---- la tina, vista de frente (Mateo arrodillado detrás del borde del fondo)
RIM = 1050
@lru_cache(1)
def _tina_fg():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((-60, RIM, W + 60, RIM + 96), 44, fill=ESM_S); d.rounded_rectangle((-60, RIM - 6, W + 60, RIM + 70), 40, fill=ESM)
    for y in range(RIM + 96, 1560): k = (y - RIM - 96) / 470; d.line((0, y, W, y), fill=tuple(int(a + (b - a) * k) for a, b in zip(AGUA, AGUA_D)))
    d.rectangle((0, 1560, W, H), fill=(120, 96, 120)); d.rounded_rectangle((-60, 1530, W + 60, 1700), 60, fill=ESM_S); d.rounded_rectangle((-60, 1520, W + 60, 1660), 56, fill=ESM)
    d.line((60, 1570, 1020, 1570), fill=(255, 255, 255), width=10)
    return im
def grifo(c, T, x=890, y=880, s=1.0, chorro=True):
    d = ImageDraw.Draw(c)
    if chorro:
        for i in range(5):
            xx = x + 70 * s + (i - 2) * 6 * s; d.line((xx, y + 70 * s, xx + 2 * math.sin(T * 20 + i), RIM + 160), fill=(214, 238, 250, 220), width=int(10 * s))
        for i in range(6):
            yy = y + 80 * s + ((T * 900 + i * 60) % (RIM + 150 - y - 80 * s)); d.ellipse((x + 62 * s, yy - 14, x + 78 * s, yy + 14), fill=(255, 255, 255))
    d.rounded_rectangle((x - 40 * s, y - 40 * s, x + 30 * s, y + 30 * s), int(14 * s), fill=(150, 160, 178)); d.rounded_rectangle((x - 36 * s, y - 38 * s, x + 26 * s, y + 20 * s), int(12 * s), fill=(214, 222, 234))
    d.line((x, y - 4 * s, x + 70 * s, y - 4 * s), fill=(150, 160, 178), width=int(44 * s)); d.line((x, y - 10 * s, x + 70 * s, y - 10 * s), fill=(226, 232, 242), width=int(28 * s))
    d.rounded_rectangle((x + 50 * s, y - 26 * s, x + 90 * s, y + 70 * s), int(16 * s), fill=(190, 198, 214))
    for kx, col in ((-120, (220, 70, 70)), (150, (70, 130, 220))): d.ellipse((x + kx * s - 34 * s, y - 34 * s, x + kx * s + 34 * s, y + 34 * s), fill=(200, 206, 220)); d.ellipse((x + kx * s - 16 * s, y - 16 * s, x + kx * s + 16 * s, y + 16 * s), fill=col)
def hojita3(c, x, y, s=1.0, txt="NADA", rot=0):
    """La carta, chiquita, acostada en el borde de la tina."""
    lay = Image.new("RGBA", (int(400 * s), int(200 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon([(30 * s, 20 * s), (370 * s, 10 * s), (390 * s, 170 * s), (10 * s, 180 * s)], fill=PAPEL)
    for xx in range(int(20 * s), int(380 * s), int(18 * s)): d.line((xx, 170 * s, xx + 12 * s, 158 * s), fill=ROJO_N, width=max(2, int(6 * s)))
    if txt: d.text((200 * s, 90 * s), txt, font=font(F_HAND, 92 * s), fill=MOR_D, anchor="mm")
    paste_rot(c, lay, x, y, 1.0, rot)
def manita(c, x, y, s=1.0, lapiz_=True, rot=0):
    """La manita de Mateo asomando por encima del borde, con el lápiz verde. Sin contornos."""
    lay = Image.new("RGBA", (int(300 * s), int(420 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); q = lambda *v: tuple(a * s for a in v)
    d.rounded_rectangle(q(80, 250, 220, 420), int(50 * s), fill=ROJO_N)
    if lapiz_: d.line(q(150, 230, 150, 30), fill=VERDE_PD, width=int(34 * s)); d.line(q(146, 230, 146, 34), fill=VERDE_P, width=int(22 * s)); d.polygon([q(134, 40), q(166, 40), q(150, 0)], fill=(236, 200, 150))
    d.ellipse(q(70, 160, 230, 300), fill=PIEL_S); d.ellipse(q(76, 164, 224, 292), fill=PIEL)
    for i in range(4): d.ellipse(q(80 + i * 36, 140, 124 + i * 36, 190), fill=PIEL)
    paste_rot(c, lay, x, y, 1.0, rot)
def boca_o(c, hx, hy, s):
    d = ImageDraw.Draw(c); x, y = hx - 4 * s, hy + 150 * s; d.ellipse((x - 62 * s, y - 26 * s, x + 62 * s, y + 30 * s), fill=PIEL)
    d.ellipse((x - 24 * s, y - 24 * s, x + 24 * s, y + 26 * s), fill=(29, 22, 48)); d.ellipse((x - 18 * s, y - 18 * s, x + 18 * s, y + 20 * s), fill=(120, 34, 48))
    for i, (ox, oy) in enumerate(((-150, -4), (150, -4))): d.ellipse((x + ox * s * .9 - 40 * s, y - 90 * s, x + ox * s * .9 + 40 * s, y - 30 * s), fill=(244, 160, 150, 0))
def barba(c, T, hx, hy, s, k=1.0):
    if k <= 0: return
    e = ease(clamp(k)); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = random.Random(77)
    for i in range(38):
        a = r.uniform(.15, PI_ - .15); rr = r.uniform(.55, 1.0); x = hx + 190 * s * math.cos(a) * rr; y = hy + 150 * s + 150 * s * math.sin(a) * rr
        burbuja3(d, x, y, r.uniform(22, 44) * s * e)
    burbuja3(d, hx - 9 * s, hy + 66 * s, 30 * s * e); c.alpha_composite(lay)
def bano(T, kind="concentra", lid=None, hx=400, hy=760, s=1.1, txt="NADA", hoja=True, manita_=True, nivel=.4, burb=0.0, barba_=0.0, sopla=False, hoja_alza=0.0, sacude=0.0):
    c = _pared3().copy(); grifo(c, T)
    by = 4 * math.sin(T * 2.3) + sacude * 14 * math.sin(T * 40)
    nav(c, kind, hx, hy + by, s, T, lid)
    if sopla: boca_o(c, hx, hy + by, s)
    barba(c, T, hx, hy + by, s, barba_)
    if hoja_alza > 0:
        e = ease(hoja_alza); hojita3(c, hx + 330, RIM - 80 - 420 * e, 1.0, txt, 8 * e); manita(c, hx + 160, RIM - 40 - 400 * e, .62, False, 20); manita(c, hx + 510, RIM - 60 - 420 * e, .62, False, -20)
    c.alpha_composite(_tina_fg())
    if hoja and hoja_alza <= 0: hojita3(c, hx + 250, RIM + 6, 1.0, txt, -3)
    if manita_ and hoja_alza <= 0: manita(c, hx + 330 + 6 * math.sin(T * 9), RIM - 60, .8, True, -18)
    top = 1500 - 360 * nivel
    espuma(c, T, (-40, top, W + 40, 1530), int(70 + 90 * nivel), 401, 30, 78)
    if burb > 0: espuma(c, T, (-40, RIM - 170 * burb, W + 40, RIM + 140), int(60 * burb), 402, 26, 70)
    patito(c, 760 + 40 * math.sin(T * .7), top - 40, .55, T)
    vapor(c, T); calido(c, .35)
    return c
def cerca3(T, kind="feliz", lid=None, hx=540, hy=820, s=1.3, abraza=False, barba_=0.0, sopla=False, sacude=0.0, lapiz_=False):
    """Mateo de cerca, fondo de azulejos desenfocado con vapor."""
    c = _pared3(12).copy(); by = 4 * math.sin(T * 2.3) + sacude * 16 * math.sin(T * 40)
    nav(c, kind, hx, hy + by, s, T, lid)
    if sopla: boca_o(c, hx, hy + by, s)
    barba(c, T, hx, hy + by, s, barba_)
    if abraza: carta_mano(c, hx, hy + by, s, T, "")
    if lapiz_: manita(c, hx + 300 * s, hy + 330 * s + by, s * .9, True, -10)
    vapor(c, T, 5, 9, 70); calido(c, .45)
    return c

# ---- la carta de cerca, acostada en el borde de la tina (la misma hoja de toda la serie)
P3_PAL = _poli([(890, 592), (890, 740)], 9, 2801, 1.2)
P3_LOOP = _arco(890, 630, 52, 38, -90, 90, 18, 2802, 1.3) + [(888, 668), (886, 671)]
LETRAS_X = (270, 440, 600, 790, 900)
GIRA_MV = -45
@lru_cache(1)
def _borde3():
    im = Image.new("RGBA", (W, H), ESM + (255,)); d = ImageDraw.Draw(im)
    for y in range(H): k = y / H; d.line((0, y, W, y), fill=(int(246 - 16 * k), int(248 - 12 * k), int(252 - 8 * k)))
    d.ellipse((380, 1380, 1700, 2600), fill=AGUA); d.ellipse((420, 1420, 1680, 2560), fill=AGUA_D)
    d.rounded_rectangle((40, 1500, 300, 1640), 50, fill=(236, 150, 180)); d.rounded_rectangle((52, 1506, 288, 1620), 46, fill=(250, 186, 206))          # el jabón rosa
    return im
def hoja3(T, p=(1, 1), cubre=0.0, sopla=0.0, brillo=0.0, mano_=False, dedo=None, mov=None):
    c = _borde3().copy(); lay = _carta().copy()
    if brillo > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); grafito(g, [(st, 1) for st in NA_N + NA_A + [D_PAL, P_LOOP, D_FIX] + A2] + [(P3_PAL, p[0]), (P3_LOOP, p[1])], 44, ORO)
        g = g.filter(ImageFilter.GaussianBlur(14)); g.putalpha(g.getchannel("A").point(lambda v: int(v * min(1, brillo)))); lay.alpha_composite(g)
    grafito(lay, [(st, 1) for st in NA_N + NA_A], 13, AZ_LD)
    grafito(lay, [(st, 1) for st in [D_PAL, P_LOOP, D_FIX] + A2], 17, MOR_D)
    grafito(lay, [(P3_PAL, p[0]), (P3_LOOP, p[1])], 15, VERDE_PD)
    if mov: lay = lay.rotate(mov[2], center=(540, 930), translate=(mov[0], mov[1]), resample=Image.BICUBIC)
    c.alpha_composite(lay)
    patito(c, 860 + 30 * math.sin(T * .8), 1620, .9, T, -8)
    espuma(c, T, (480, 1380, 1100, 1640), 40, 403, 30, 70)
    if mano_:
        tip = parcial(P3_LOOP, p[1])[-1] if p[1] > 0 else parcial(P3_PAL, p[0])[-1] if p[0] > 0 else P3_PAL[0]
        mano_verde(c, tip, T, .72, gira=GIRA_MV)
    if dedo is not None: dedo12(c, dedo, T, .62, piel=(240, 200, 170), borde=(214, 164, 132), manga=LILA, tiembla=.8)
    if cubre > 0 or sopla > 0:
        pts = _espuma_pts(404, 170, 60, 460, 1060, 1360, 34, 92); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for i, (x, y, rr, ph) in enumerate(sorted(pts, key=lambda q_: -(q_[0] + q_[1]))):
            if i / len(pts) > cubre: continue
            sp = .6 + (ph / 6.28); dx, dy = -900 * sopla * sp, -1100 * sopla * sp; a = 1 - clamp(sopla * 1.4 * sp)
            if a > 0: burbuja3(d, x + dx + 4 * math.sin(T * 2 + ph), y + dy + 4 * math.cos(T * 2 + ph), rr * (1 + .3 * sopla), int(255 * a))
        c.alpha_composite(lay)
    return c

# ---- el espejo empañado: la tarjeta del truco (el dedo dibuja la P en el vapor)
@lru_cache(1)
def _espejo3():
    c = _pared3(16).copy(); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse((150, 500, 930, 1500), fill=(0, 0, 0, 70)); d.ellipse((140, 480, 940, 1480), fill=(214, 220, 232)); d.ellipse((168, 508, 912, 1452), fill=(64, 92, 120))
    d.ellipse((260, 640, 820, 1500), fill=(80, 112, 140)); d.ellipse((380, 700, 700, 1000), fill=(96, 126, 152))       # tu reflejo, borroso
    c.alpha_composite(lay); return c
@lru_cache(1)
def _vaho():
    m = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(m); d.ellipse((168, 508, 912, 1452), fill=(236, 242, 248, 228))
    r = random.Random(5)
    for i in range(240): x, y = r.uniform(200, 880), r.uniform(540, 1420); rr = r.uniform(3, 9); d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 255, 255, 240))
    return m
EP_X, EP_Y0, EP_Y1 = 430, 650, 1050
EP_PAL = [(EP_X, EP_Y0 + (EP_Y1 - EP_Y0) * i / 20) for i in range(21)]
EP_PAN = [(EP_X + 190 * math.cos(math.radians(-90 + 180 * i / 30)), EP_Y0 + 105 + 105 * math.sin(math.radians(-90 + 180 * i / 30))) for i in range(31)]
T_PAL6 = WW("L06", "palito") - .1; T_PAN6 = WW("L06", "media") - .1; T_ARR6 = WW("L06", "arriba") - .05
def espejo3(T, t0):
    c = _espejo3().copy(); vaho = _vaho().copy(); m = Image.new("L", (W, H), 0); dm = ImageDraw.Draw(m)
    up, un = ease(u_(T, T_PAL6, .7)), ease(u_(T, T_PAN6, T_ARR6 - T_PAN6 + .2))
    for pts, u in ((EP_PAL, up), (EP_PAN, un)):
        q = parcial(pts, u)
        if len(q) >= 2:
            dm.line(q, fill=255, width=64, joint="curve")
            for p_ in (q[0], q[-1]): dm.ellipse((p_[0] - 32, p_[1] - 32, p_[0] + 32, p_[1] + 32), fill=255)
    if up >= 1:
        for k, gx in enumerate((EP_X - 14, EP_X + 12)): gl = clamp((T - T_PAL6 - .7) * .5) * (60 + 40 * k); dm.line((gx, EP_Y1 + 20, gx, EP_Y1 + 20 + gl), fill=255, width=14)       # gotitas que escurren
    va = vaho.getchannel("A"); va = ImageChops.subtract(va, m.filter(ImageFilter.GaussianBlur(3))); vaho.putalpha(va); c.alpha_composite(vaho)
    if T >= T_ARR6:                                                                                          # «arriba»: la mitad de arriba se ilumina
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle((EP_X - 60, EP_Y0 - 50, EP_X + 240, EP_Y0 + 260), 40, outline=ORO + (int(255 * pop(T, T_ARR6, .25) / 1.1),), width=14); c.alpha_composite(g)
        k = pop(T, T_ARR6, .22)
        if k > 0: rotulo(c, "ARRIBA", 800, 760, 58 * k + 1, ORO, OL, 6, k=1)
    tip = None
    if 0 < un < 1: tip = parcial(EP_PAN, un)[-1]
    elif 0 < up < 1: tip = parcial(EP_PAL, up)[-1]
    if tip: dedo12(c, (tip[0] - 20, tip[1] - 20), T, .7, manga=ROJO_N, tiembla=.6)
    f = font(F_BAL, 64); d = ImageDraw.Draw(c)
    if T >= T_PAL6 + .1: d.text((540, 1170), "UN PALITO", font=f, fill=VERDE_PD, anchor="mm", stroke_width=8, stroke_fill=CREMA)
    if T >= T_PAN6 + .1: d.text((540, 1248), "+ MEDIA PANZA", font=f, fill=ROJO_N, anchor="mm", stroke_width=8, stroke_fill=CREMA)
    vapor(c, T, 4, 12, 50)
    kk = pop(T, t0 + .05, .22)
    if kk > 0: rotulo(c, "EL TRUCO DE LA P", 556, 420, 84, VERDE_N, CREMA, -3, k=kk)
    return c

# ---- el seguro de la puerta (de cerca) y el letrero de Mateo
def seguro3(T, giro=0.0, dedo_=None, letrero=True):
    c = Image.new("RGBA", (W, H), MADERA3 + (255,)); d = ImageDraw.Draw(c)
    for x in range(0, W, 9): d.line((x, 0, x + 18 * math.sin(x / 70), H), fill=tuple(v - 10 + int(10 * math.sin(x / 23)) for v in MADERA3), width=4)
    d.rectangle((90, 160, 990, 760), outline=MADERA3_D, width=16); d.rectangle((90, 1060, 990, 1760), outline=MADERA3_D, width=16)
    if letrero:
        lay = Image.new("RGBA", (560, 330), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); dl.rectangle((10, 20, 550, 320), fill=PAPEL)
        dl.text((280, 120), "NO PASAR", font=font(F_HAND, 120), fill=ROJO_N, anchor="mm"); dl.text((280, 240), "— MATEO —", font=font(F_HAND, 84), fill=VERDE_PD, anchor="mm")
        dl.rectangle((230, 0, 330, 40), fill=(250, 240, 200, 200)); paste_rot(c, lay, 560, 640, .9, -4)
    cx, cy = 560, 1000
    d.rounded_rectangle((cx - 120, cy - 300, cx + 120, cy + 300), 60, fill=LATON_D); d.rounded_rectangle((cx - 108, cy - 290, cx + 108, cy + 288), 54, fill=LATON)
    d.ellipse((cx - 190, cy - 190, cx + 190, cy + 190), fill=LATON_D); d.ellipse((cx - 180, cy - 184, cx + 176, cy + 176), fill=LATON); d.ellipse((cx - 120, cy - 130, cx - 30, cy - 40), fill=(250, 224, 150))
    a = math.radians(90 * ease(clamp(giro))); L = 110; bx, by = L * math.cos(a), L * math.sin(a)
    d.line((cx - bx, cy - by, cx + bx, cy + by), fill=LATON_D, width=54); d.line((cx - bx, cy - by - 6, cx + bx, cy + by - 6), fill=(252, 216, 120), width=36)
    if dedo_ is not None: dedo12(c, dedo_, T, .8, manga=ROJO_N)
    calido(c, .4)
    return c

# ---- un recuerdo: la P de ayer (salió sin querer en el carro), como foto instantánea
@lru_cache(1)
def _foto_ayer():
    r_, _ = regazo(0.0, 1, 1, 0); ph = r_.crop((150, 470, 980, 960)).resize((660, 390), Image.LANCZOS)
    im = Image.new("RGBA", (740, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 740, 600), fill=(250, 248, 240)); im.paste(ph, (40, 40))
    d.ellipse((338, 96, 476, 294), outline=ROJO_N, width=10); d.text((370, 520), "ayer, en el carro", font=font(F_HAND, 76), fill=OL, anchor="mm")
    return im
def ayer3(T, t0):
    c = _pared3(20).copy(); oscuro(c, .25); k = ease(u_(T, t0, .35))
    paste_rot(c, _foto_ayer(), 540, 860 + 300 * (1 - k), .98 + .04 * u_(T, t0, 2), -5 + 3 * (1 - k))
    kk = pop(T, t0 + .2, .22)
    if kk > 0: rotulo(c, "LA P… ¡SIN QUERER!", 556, 420, 84, MOR_D, CREMA, 3, k=kk)
    return c

# ---- la entrada de la casa (la abuela llega) y la puerta del baño que se abre
@lru_cache(1)
def _entrada():
    im = Image.new("RGBA", (W, H), (236, 204, 150, 255)); d = ImageDraw.Draw(im)
    d.rectangle((0, 1240, W, H), fill=(150, 92, 56)); d.rectangle((0, 1000, W, 1240), fill=(206, 166, 110)); d.line((0, 1000, W, 1000), fill=(160, 120, 70), width=14)
    d.rectangle((250, 300, 830, 1260), fill=(20, 26, 66))                                                          # la puerta abierta: noche
    r = random.Random(9)
    for i in range(30): x, y = r.randint(270, 810), r.randint(320, 900); d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(240, 244, 255))
    d.rectangle((250, 1060, 830, 1260), fill=(232, 238, 248)); d.rectangle((230, 280, 850, 300), fill=(120, 76, 44)); d.rectangle((230, 280, 250, 1260), fill=(120, 76, 44)); d.rectangle((830, 280, 850, 1260), fill=(120, 76, 44))
    d.polygon([(830, 300), (1010, 240), (1010, 1330), (830, 1260)], fill=(46, 112, 80)); d.ellipse((960, 760, 990, 790), fill=LATON)
    d.ellipse((860, 560, 990, 690), outline=(30, 110, 60), width=34); d.polygon([(915, 690), (895, 750), (925, 720), (955, 750), (935, 690)], fill=ROJO_N)          # la corona
    for x in (60, 1020): d.rectangle((x - 20, 1100, x + 20, 1240), fill=(150, 96, 54))
    return im
def entrada3(T, t0, x_ab=540, s_ab=.5, kind="habla", lid=None, z=1.0):
    c = _entrada().copy(); nieve(c, T, 30, 4, (250, 300, 830, 1260), -30, 120)
    abuela(c, kind, x_ab, 640, s_ab, T, lid)
    calido(c, .5); return c
@lru_cache(1)
def _pasillo():
    im = Image.new("RGBA", (W, H), (240, 206, 150, 255)); d = ImageDraw.Draw(im); d.rectangle((0, 1200, W, H), fill=(170, 110, 66))
    for x in range(0, W, 140): d.line((x, 1200, x - 200, H), fill=(146, 92, 54), width=6)
    d.rectangle((640, 300, 980, 700), fill=(250, 240, 220)); d.rectangle((640, 300, 980, 700), outline=(160, 110, 60), width=14)
    for i, col in enumerate((ROJO_N, ORO, VERDE_N, (80, 140, 220))): d.ellipse((680 + i * 74, 380, 730 + i * 74, 430), fill=col)            # un cuadro con esferas
    return im
def puerta_bano(T, abre=0.0, kind="habla", lid=None, x_ab=560):
    """Desde dentro del baño: la puerta se abre hacia ti y aparece la abuela en el pasillo."""
    c = _pared3(6).copy(); x0, x1, y0, y1 = 250, 830, 260, 1500
    hueco = _pasillo().crop((0, 0, W, H)).copy(); abuela(hueco, kind, x_ab, 660, .5, T, lid); calido(hueco, .6)
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle((x0, y0, x1, y1), fill=255); c.paste(hueco, (0, 0), m)
    e = ease(clamp(abre)); xe = x1 - (x1 - x0) * (1 - e) - 0; d = ImageDraw.Draw(c)
    w_ = (x1 - x0) * (1 - e) + 200 * e                                                                    # la hoja de la puerta gira hacia ti
    P = [(x0 - 10 * e, y0 - 60 * e), (x0 + w_, y0 + 20 * e), (x0 + w_, y1 - 20 * e), (x0 - 10 * e, y1 + 60 * e)]
    d.polygon(P, fill=MADERA3); d.line(P + [P[0]], fill=MADERA3_D, width=12)
    kx = x0 + w_ - 70 * (1 - e) - 30 * e; d.ellipse((kx - 34, 880 - 34, kx + 34, 880 + 34), fill=LATON)
    d.rectangle((x0 - 30, y0 - 30, x1 + 30, y0), fill=ESM); d.rectangle((x0 - 30, y0, x0, y1), fill=ESM); d.rectangle((x1, y0, x1 + 30, y1), fill=ESM)
    vapor(c, T, 5, 13, 70); return c
def abuela_hoja(T, kind="habla", lid=None, alza=1.0, hx=540, s=.62):
    """La abuela sostiene la carta frente a ella: vemos el revés (las letras se trasparentan al revés)."""
    c = _pared3(14).copy(); vapor(c, T, 5, 14, 60)
    abuela(c, kind, hx, 600, s, T, lid)
    e = ease(clamp(alza)); y = 1080 - 220 * e; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon([(hx - 260, y - 150), (hx + 250, y - 170), (hx + 270, y + 220), (hx - 250, y + 240)], fill=(246, 238, 220))
    for xx in range(int(hx - 250), int(hx + 260), 26): d.line((xx, y + 226, xx + 18, y + 210), fill=ROJO_N, width=9)
    tx = Image.new("RGBA", (500, 200), (0, 0, 0, 0)); ImageDraw.Draw(tx).text((250, 100), "NADA P", font=font(F_HAND, 150), fill=MOR_D + (70,), anchor="mm"); tx = ImageOps.mirror(tx)
    lay.alpha_composite(tx, (int(hx - 250), int(y - 110)))
    for sg in (-1, 1): ex, ey = hx + sg * 262, y + 30; d.ellipse((ex - 58, ey - 54, ex + 58, ey + 54), fill=(214, 164, 132)); d.ellipse((ex - 52, ey - 50, ex + 52, ey + 48), fill=(240, 200, 170))
    c.alpha_composite(lay); calido(c, .4); return c

# ================================================================ tiempos de las acciones
T_SEG = WW("L02", "seguro") + .15                                     # clic del seguro
T_P0 = E("L06") + .15; T_P1 = T_P0 + .55; T_P2 = S("L07") - .35      # Mateo escribe la P: palito… y media panza
def p_us(T): return (ease(u_(T, T_P0, T_P1 - T_P0)), ease(u_(T, T_P1 + .05, T_P2 - T_P1 - .05)))
T_CUBRE = S("L07") - .3; T_SOPLA = S("L08") + .2; T_REVELA = WW("L08", "ahí") - .1
T_TIMBRE = E("L08") + .45; T_ABRE = WW("L10", "estoy") + .2
T_NADA13 = S("L13"); T_P13 = WW("L13", "p")

# ---------------------------------------------------------------- L01 · gancho: la carta se resbala hacia el agua (fotograma 0)
@esc(0)
def gancho1(T, t0):
    """Fotograma 0 ya en acción: la carta resbala por el borde mojado, la espuma sube a tragársela, salpica… y la manita la atrapa."""
    T_AG = WW("L01", "mojar") - .35                                        # la manita la atrapa justo antes de «mojar»
    cae = ease(u_(T, -.6, T_AG + .6)); sube = ease(u_(T, T_AG, .45))
    dx, dy, rot = -40 + 50 * cae - 30 * sube, 40 + 430 * cae - 380 * sube, -3 - 11 * cae + 9 * sube
    c = hoja3(T, (0, 0), mov=(dx, dy, rot))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = random.Random(23)     # gotas que salpican
    for i in range(22):
        ph = r.uniform(0, .9); u = (T * 1.3 + ph) % 1; x0 = r.uniform(250, 1000); vx = r.uniform(-260, 260); vy = r.uniform(700, 1100)
        x, y = x0 + vx * u, 1380 - vy * u + 1300 * u * u; rr = r.uniform(9, 20)
        d.ellipse((x - rr, y - rr * 1.3, x + rr, y + rr * 1.3), fill=(200, 232, 248, 230)); d.ellipse((x - rr * .4, y - rr * .9, x, y - rr * .3), fill=(255, 255, 255, 255))
    c.alpha_composite(lay)
    ola = ease(u_(T, -.6, T_AG + .5)) * (1 - .5 * sube)                                       # la espuma sube por la hoja
    espuma(c, T, (-60, 1640 - 300 * ola, W + 60, 1760), int(40 + 50 * ola), 405, 30, 74, wob=7)
    hx, hy = 950 + dx, 430 + dy
    if T >= T_AG - .25:
        k = ease(u_(T, T_AG - .25, .25)); manita(c, hx + 160 * (1 - k), hy - 380 * (1 - k), 1.45, False, 200)
    sh = 10 * (1 - u_(T, 0, .6)) + (14 if T_AG <= T < T_AG + .15 else 0)
    c = view(c, 540 + sh * math.sin(T * 60), 880 + .75 * dy + sh * math.cos(T * 53), 1.1 + .06 * cae)
    k = pop(T, -.3, .2)
    if k > 0: rotulo(c, "SU CARTA A SANTA… ¡EN LA TINA!", 556, 420, 64, ROJO_N, CREMA, -3, k=k)
    return c
@esc(WW("L01", "mojar") - .1)
def alza1(T, t0):
    c = bano(T, "susto", "L01", hoja_alza=u_(T, t0, .45), nivel=.55, hx=420); c = view(c, 520, 900, 1.15 + .05 * u_(T, t0, 1.5)); return c

# ---------------------------------------------------------------- L02 · «Escribe en el baño mientras se llena la tina… porque es el único cuarto con seguro.»
@esc(S("L02") - .12)
def bano2(T, t0):
    c = bano(T, "concentra", nivel=.3 + .1 * u_(T, t0, 3)); c = view(c, 540, 900, 1.02 + .06 * u_(T, t0, 2.4)); return c
@esc(WW("L02", "tina") - .12)
def grifo2(T, t0):
    c = bano(T, "concentra", hx=260, nivel=.45 + .15 * u_(T, t0, 2)); c = view(c, 960, 1100, 1.9 - .15 * ease(u_(T, t0, 1.8))); return c
@esc(WW("L02", "seguro") - .25)
def seguro2(T, t0):
    g = ease(u_(T, T_SEG, .18)); c = seguro3(T, g, dedo_=(560 + 60, 1000 + 40 - 20 * ease(u_(T, t0, .3))))
    c = view(c, 560, 860, 1.12 + .05 * u_(T, t0, 1.5))
    k = pop(T, T_SEG, .22)
    if k > 0: rotulo(c, "¡CLIC! CON SEGURO", 556, 420, 92, ORO, OL, 3, k=k)
    return c

# ---------------------------------------------------------------- L03 · «Y tú por fin le preguntas: ¿por qué le pides NADA a Santa?»
@esc(S("L03") - .12)
def pregunta3(T, t0):
    c = cerca3(T, "neutral", hy=860, lapiz_=True); c = view(c, 540, 900, 1.15 + .08 * u_(T, t0, 2.6))
    return c
@esc(WW("L03", "por", 1) - .12)
def porque3(T, t0):
    c = cerca3(T, "neutral", hy=820, s=1.5); c = view(c, 540, 760, 1.35 + .1 * u_(T, t0, 1.5))
    k = pop(T, t0 + .05, .22)
    if k > 0: rotulo(c, "¿POR QUÉ «NADA»?", 556, 420, 100, CREMA, OL, -3, k=k)
    return c
@esc(WW("L03", "nada") - .12)
def nada3(T, t0):
    c = hoja3(T, (0, 0), brillo=.6 * ease(u_(T, t0, .4))); c = view(c, 520, 680, 1.45 + .1 * u_(T, t0, 2)); return c

# ---------------------------------------------------------------- L04 · «Porque lo que yo quiero… no se compra.»
@esc(S("L04") - .12)
def quiero4(T, t0):
    c = cerca3(T, "timido", "L04", hy=840, s=1.45); calido(c, .5); c = view(c, 540, 820, 1.25 + .1 * u_(T, t0, 2.5)); return c
@esc(WW("L04", "no") - .12)
def compra4(T, t0):
    c = cerca3(T, "feliz", hy=760, s=1.2, abraza=True); calido(c, .8); c = view(c, 540, 980, 1.1 + .06 * u_(T, t0, 2.5))
    if T > t0 + .2: corazones(c, 540, 520, T, t0 + .2, 5, 8)
    k = pop(T, WW("L04", "compra") - .05, .22)
    if k > 0: rotulo(c, "«NO SE COMPRA»", 556, 420, 110, ORO, OL, 3, k=k)
    return c

# ---------------------------------------------------------------- L05 · «¡Hoy toca la P! ¡Ayer ya me salió sin querer!»
@esc(S("L05") - .12)
def hoy5(T, t0):
    c = cerca3(T, "travieso", "L05", hy=820, s=1.25, lapiz_=True, sacude=.3 * (1 - u_(T, t0, .6))); c = view(c, 560, 900, 1.12 + .06 * u_(T, t0, 2))
    k = pop(T, WW("L05", "P") - .05, .22)
    if k > 0: rotulo(c, "¡HOY: LA P!", 556, 420, 120, VERDE_N, CREMA, -3, k=k)
    return c
@esc(WW("L05", "ayer") - .12)
def ayer5(T, t0): return ayer3(T, t0)

# ---------------------------------------------------------------- L06 · el truco en el espejo empañado
@esc(S("L06") - .12)
def truco6(T, t0): return espejo3(T, t0)

# ---------------------------------------------------------------- Mateo escribe la P (lápiz verde), sin voz encima
@esc(T_P0 - .15)
def escribe6(T, t0):
    c = hoja3(T, p_us(T), mano_=T < T_P2 + .05); c = view(c, 600, 820, 1.25 + .06 * u_(T, t0, 2)); return c

# ---------------------------------------------------------------- L07 · «¡Las burbujas se comieron la hoja!» (momento de los niños)
@esc(T_CUBRE)
def cubre7(T, t0):
    c = hoja3(T, (1, 1), cubre=ease(u_(T, t0, 1.2))); c = view(c, 620, 760, 1.3 - .1 * ease(u_(T, t0, 1.2)))
    k = pop(T, WW("L07", "burbujas") - .05, .22)
    if k > 0: rotulo(c, "¡SE LA COMIERON!", 556, 420, 100, ROJO_N, CREMA, -3, k=k)
    return c
@esc(WW("L07", "comieron") - .12)
def susto7(T, t0):
    c = bano(T, "susto", "L07", nivel=.85, burb=.6 + .3 * u_(T, t0, 1.5), hoja=False); c = view(c, 520, 880, 1.2 + .06 * u_(T, t0, 1.5)); return c

# ---------------------------------------------------------------- L08 · «Sopla la espuma… y ahí sigue: NADA P.»
@esc(S("L08") - .12)
def sopla8(T, t0):
    c = cerca3(T, "neutral", hy=840, s=1.3, sopla=True)
   
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = random.Random(12)
    for i in range(26):
        u = clamp((T - t0) * .7 - i * .02); x = 600 + r.uniform(-20, 40) + (300 + 600 * r.random()) * u; y = 1040 - r.uniform(-30, 60) - 260 * u * r.uniform(.2, 1.2)
        if u > 0: burbuja3(d, x, y, r.uniform(16, 40) * (1 - .3 * u), int(255 * (1 - u)))
    c.alpha_composite(lay); c = view(c, 560, 880, 1.2 + .05 * u_(T, t0, 2)); return c
@esc(T_REVELA)
def revela8(T, t0):
    c = hoja3(T, (1, 1), cubre=1, sopla=ease(u_(T, t0 - .3, 1.2)), brillo=.8 * ease(u_(T, WW("L08", "NADA") - .1, .4))); c = view(c, 590, 700, 1.2 + .08 * u_(T, t0, 2))
    if T >= WW("L08", "NADA"): chispas(c, 600, 680, T, WW("L08", "NADA"), 9, 380, 31)
    k = pop(T, WW("L08", "NADA") - .05, .22)
    if k > 0: rotulo(c, "NADA P…", 556, 420, 130, ORO, OL, 3, k=k)
    return c

# ---------------------------------------------------------------- la barba de Santa… ¡y suena el timbre!
@esc(E("L08") + .1)
def barba8(T, t0):
    c = cerca3(T, "feliz", hy=800, s=1.3, barba_=u_(T, t0 - .2, .5), sacude=0); c = view(c, 540, 900, 1.15 + .05 * u_(T, t0, 2))
    k = pop(T, T_TIMBRE, .2)
    if k > 0: rotulo(c, "¡DING DONG!", 556, 420, 120, ROJO_N, CREMA, -4, k=k)
    return c

# ---------------------------------------------------------------- L09 · la abuela: «¡Llegó la abuela! ¿Dónde está mi nieto?»
@esc(S("L09") - .12)
def llega9(T, t0):
    c = entrada3(T, t0, 540, .46, "sonrie", "L09"); c = view(c, 540, 900, 1.05 + .07 * u_(T, t0, 2))
    k = pop(T, t0 + .15, .22)
    if k > 0: rotulo(c, "¡LLEGÓ LA ABUELA!", 556, 420, 92, LILA, OL, 3, k=k)
    return c
@esc(WW("L09", "dónde") - .12)
def busca9(T, t0):
    u = ease(u_(T, t0, 1.6)); c = _pasillo().copy(); abuela(c, "habla", 320 + 260 * u, 640 + 30 * math.sin(T * 6), .55 + .1 * u, T, "L09"); calido(c, .5)
    c = view(c, 540, 900, 1.08 + .05 * u); return c

# ---------------------------------------------------------------- L10 · «¡Abuela, no pases! ¡Estoy en el baño!» — y el seguro gira solo
@esc(S("L10") - .12)
def nopases10(T, t0):
    c = bano(T, "susto", "L10", barba_=1, nivel=.6, hx=440, sacude=.5, manita_=False, txt="NADA P"); c = view(c, 520, 880, 1.15 + .05 * u_(T, t0, 1.5)); return c
@esc(T_ABRE - .3)
def abre10(T, t0):
    c = seguro3(T, 1 - ease(u_(T, T_ABRE, .5)), letrero=False); c = view(c, 560, 1000, 1.5 + .1 * u_(T, t0, 1.2))
    k = pop(T, T_ABRE + .45, .22)
    if k > 0: rotulo(c, "¡LO ABRIÓ DESDE AFUERA!", 556, 420, 74, ROJO_N, CREMA, 3, k=k)
    return c

# ---------------------------------------------------------------- L11 · «¿Y esa hojita? A ver, déjame leer…»
@esc(S("L11") - .12)
def asoma11(T, t0):
    c = puerta_bano(T, u_(T, t0, .6), "habla", "L11"); c = view(c, 540, 900, 1.08 + .06 * u_(T, t0, 2))
    k = pop(T, WW("L11", "hojita") - .05, .22)
    if k > 0: rotulo(c, "«¿Y ESA HOJITA?»", 556, 420, 96, CREMA, OL, -3, k=k)
    return c
@esc(WW("L11", "a") - .12)
def toma11(T, t0):
    c = abuela_hoja(T, "habla", "L11", u_(T, t0, .5)); c = view(c, 540, 860, 1.05 + .06 * u_(T, t0, 2)); return c

# ---------------------------------------------------------------- L12 · «¡Es secreta! ¡Es para Santa!»
@esc(S("L12") - .12)
def secreta12(T, t0):
    c = cerca3(T, "susto", "L12", hy=880 - 60 * abs(math.sin(T * 7)), s=1.2, barba_=1); c = view(c, 540, 860, 1.12)
    k = pop(T, WW("L12", "secreta") - .05, .22)
    if k > 0: rotulo(c, "¡ES SECRETA!", 556, 420, 110, ROJO_N, CREMA, -3, k=k)
    return c
@esc(WW("L12", "para") - .12)
def alta12(T, t0):
    c = abuela_hoja(T, "sonrie", None, 1.0 + .15 * math.sin(T * 3)); c = view(c, 540, 760, 1.15 + .05 * u_(T, t0, 2))
    k = pop(T, t0 + .1, .22)
    if k > 0: rotulo(c, "¡ES PARA SANTA!", 556, 420, 100, VERDE_N, CREMA, 3, k=k)
    return c

# ---------------------------------------------------------------- L13 · la abuela lee: «Nada p…» ¿Nada p… qué, mijito?
def dedo13(T):
    for t_a, d_ in ((S("L13"), WW("L13", "p") - S("L13") + .3), (WW("L13", "nada", 1), WW("L13", "p", 1) - WW("L13", "nada", 1) + .3)):
        if t_a <= T < t_a + d_ + .6:
            u = clamp((T - t_a) / d_); i = u * 4; j = min(3, int(i)); f = i - j
            x = LETRAS_X[j] + (LETRAS_X[j + 1] - LETRAS_X[j]) * ease(f); return (x, 790)
    return (LETRAS_X[-1], 790)
@esc(S("L13") - .12)
def lee13(T, t0):
    c = hoja3(T, (1, 1), dedo=dedo13(T)); c = view(c, 560, 760, 1.3 + .08 * u_(T, t0, 2)); return c
@esc(WW("L13", "qué") - .12)
def que13(T, t0):
    c = abuela_hoja(T, "sorpresa", "L13", 1.0, s=.72); c = view(c, 540, 640, 1.3 + .1 * u_(T, t0, 1.5))
    k = pop(T, t0 + .05, .22)
    if k > 0: rotulo(c, "«¿NADA P… QUÉ?»", 556, 420, 104, ORO, OL, 3, k=k)
    return c

# ---------------------------------------------------------------- L14 · «¡Todavía no la termino!» (se la quita y la abraza)
@esc(S("L14") - .12)
def quita14(T, t0):
    c = cerca3(T, "travieso", "L14", hy=800, s=1.2, abraza=True, barba_=1); c = view(c, 540, 960, 1.15 + .05 * u_(T, t0, 2))
    k = pop(T, WW("L14", "termino") - .05, .22)
    if k > 0: rotulo(c, "¡TODAVÍA NO!", 556, 420, 110, ROJO_N, CREMA, -3, k=k)
    return c

# ---------------------------------------------------------------- L15 · el dilema
T_Q15 = S("L15") - .12; T_O15 = WW("L15", "o") - .12
def _chips15(c, T):
    k = pop(T, T_Q15 + .05, .25)
    if k > 0: rotulo(c, "¿LA ABUELA LE AYUDA…", 556, 410, 72, LILA, OL, -3, k=k)
    k = pop(T, T_O15, .25)
    if k > 0: rotulo(c, "…O LA TERMINA SOLITO?", 556, 540, 72, ROJO_N, CREMA, 3, k=k)
@esc(T_Q15)
def dos15(T, t0):
    c = _pared3(14).copy(); abuela(c, "sonrie", 260, 700, .5, T); nav(c, "timido", 810, 900, .95, T); barba(c, T, 810, 900, .95, 1); carta_mano(c, 810, 900, .95, T, "")
    vapor(c, T, 5, 15, 60); calido(c, .5); c = view(c, 540, 1000, 1.02 + .06 * u_(T, t0, 2.5)); _chips15(c, T); return c
@esc(WW("L15", "siguiente") - .12)
def abue15(T, t0):
    c = _pared3(14).copy(); abuela(c, "sonrie", 520, 640, .66, T); vapor(c, T, 5, 16, 60)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x, y = 780, 1060 + 10 * math.sin(T * 3)      # le ofrece el lápiz verde
    d.line((x - 120, y + 90, x + 60, y - 150), fill=VERDE_PD, width=40); d.line((x - 118, y + 84, x + 58, y - 152), fill=VERDE_P, width=26); d.polygon([(x + 48, y - 166), (x + 80, y - 140), (x + 92, y - 196)], fill=(236, 200, 150))
    d.ellipse((x - 150, y + 20, x - 30, y + 140), fill=(214, 164, 132)); d.ellipse((x - 146, y + 22, x - 34, y + 132), fill=(240, 200, 170)); c.alpha_composite(lay)
    calido(c, .4); c = view(c, 560, 800, 1.2 + .06 * u_(T, t0, 2)); _chips15(c, T); return c
@esc(T_O15)
def final15(T, t0):
    c = hoja3(T, (1, 1), brillo=.35); c = view(c, 600, 700, 1.25 + .12 * u_(T, t0, 3)); _chips15(c, T); return c

DIA_T[:] = [(T_P2, DIAS_FALTAN, "NADAP")]
_BARRAS.clear()

SC.sort(key=lambda x: x[0])

SCENES = [(t, f) for t, f, s_ in SC]; SUAVES = {t for t, f, s_ in SC if s_}
IMPACTS = [.03, T_SEG, T_CUBRE + .3, T_TIMBRE, T_ABRE, S("L14")]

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
        with Pool(4) as pool: pool.starmap(render_scene, [(i, os.path.join(TMP, f"s{i:02d}.mp4")) for i in ids])





