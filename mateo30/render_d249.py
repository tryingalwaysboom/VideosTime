"""Cuenta nueva · «La carta de Mateo» · DÍA 6 v2 — El sombrerito (render, episodio 213). Cabeza y tiempos heredados del Día 2 (206). Base heredada: DÍA 15 — La mitad (ganó DEJAS QUE TOMÁS AYUDE).
Mundo visual nuevo (pizarra verde, tiza amarilla, rojo de corrección), barra FALTAN X DÍAS + imanes M-A-T-E-O,
subtítulos palabra a palabra y cierre con dos tarjetas de una palabra.
Uso: python3 render_d1.py still 1 5 | scenes [i...] | info"""
import os, sys, math, json, subprocess, random
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_d249"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_d249")
sys.path.insert(0, HERE)
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import ImageOps
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

R.LAY = os.path.join(HERE, "layers"); R.layer.cache_clear(); R.scaled.cache_clear()
TMP = os.path.join(HERE, "tmp_d249"); os.makedirs(TMP, exist_ok=True)
W, H, FPS = R.W, R.H, R.FPS
put, ease, clamp, back, font, mouth, bg = R.put, R.ease, R.clamp, R.back, R.font, R.mouth, R.bg
F_ANTON = R.F_ANTON
MF = os.path.join(HERE, "..", "mateo-pov", "fonts")
F_HAND = os.path.join(MF, "Caveat.ttf"); F_BAL = os.path.join(MF, "Baloo2-ExtraBold.ttf"); F_AND = os.path.join(MF, "Andika-Bold.ttf")
PI_ = math.pi
OL = (29, 22, 48); PIZ = (36, 82, 66); PIZ2 = (25, 60, 48); TIZA = (246, 244, 232); AMA = (255, 212, 84)
ROJO = (226, 72, 59); CREMA = (255, 253, 244); AZUL = (63, 127, 208); MADERA = (176, 122, 72)
DIAS_FALTAN = 6; LETRAS_ON = "NADAPARAM"

# ---------------------------------------------------------------- tiempos
R.GAP.clear()
BASE = {f"L{i:02d}": .06 for i in range(2, 16)}; BASE.update({"L15": .12})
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

def sost_mini(c, x, y, s=.4, rot=-3):
    carta_mini(c, x, y, s, rot, arr=1, sombra=False); d = ImageDraw.Draw(c); w = 445 * s
    for sg in (-1, 1):
        ex, ey = x + sg * w, y + 30 * s; d.ellipse((ex - 70 * s * 1.6, ey - 62 * s * 1.6, ex + 70 * s * 1.6, ey + 62 * s * 1.6), fill=PIEL_S); d.ellipse((ex - 64 * s * 1.6, ey - 56 * s * 1.6, ex + 64 * s * 1.6, ey + 56 * s * 1.6), fill=PIEL)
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
            if idx < len(on.replace(".", "")): d.text(k((x + 9, 104)), on.replace(".", "")[idx], font=F(F_BAL, 40), fill=ORO, anchor="mm")
            else: d.rounded_rectangle(k((x, 120, x + 17, 128)), 3 * K, fill=ORO + (240,))
            x += 25; idx += 1
        if i in (2, 5): d.ellipse(k((x - 2, 116, x + 10, 128)) if (i == 2 and "." in on) else k((x - 2, 118, x + 8, 128)), fill=ORO + (255,) if (i == 2 and "." in on) else CREMA + (245,))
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
    if expr == "cansado":
        for sg in (-1, 1): ex = sg * 62; d.chord(q(ex - 34, -64, ex + 34, 8), 180, 360, fill=P_PIEL, outline=P_OL, width=w(6)); d.arc(q(ex - 30, 4, ex + 30, 26), 20, 160, fill=(150, 110, 100), width=w(5))
    if expr == "emocion":
        for sg in (-1, 1): ex = sg * 62; d.arc(q(ex - 32, -62, ex + 32, 6), 20, 160, fill=(150, 200, 255), width=w(8))
        ty = 20 + 60 * ((T * .5) % 1); d.ellipse(q(-62 - 12, ty, -62 + 12, ty + 28), fill=(170, 220, 255))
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


# ================================================================ DÍA 5 (210): helpers heredados del Día 4 (mano con lápiz, manita)
NAR = (244, 124, 32); NAR_D = (190, 82, 18)
def mano_crayon(c, tip, T, s=.8, manga=ROJO_N, tiembla=1.2, gira=0, col=None, cold=None):
    col = col or NAR; cold = cold or NAR_D
    """La mano de Mateo con el lápiz VERDE (entra desde abajo a la derecha). Sin contornos negros."""
    K = 2; n = int(1150 * s); lay = Image.new("RGBA", (n * K, n * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); q = lambda *v: tuple(a * s * K for a in v)
    man2 = tuple(int(v * .78) for v in manga)
    d.line(q(560, 600, 1200, 1240), fill=man2, width=int(292 * s * K)); d.line(q(560, 600, 1200, 1240), fill=manga, width=int(268 * s * K))
    d.line(q(505, 545, 560, 600), fill=(250, 244, 230), width=int(300 * s * K))
    d.polygon([q(40, 40), q(150, 92), q(92, 150)], fill=(236, 200, 150)); d.polygon([q(40, 40), q(84, 62), q(62, 84)], fill=cold)     # la punta afilada
    d.line(q(118, 118, 540, 540), fill=cold, width=int(66 * s * K)); d.line(q(122, 112, 534, 524), fill=col, width=int(44 * s * K))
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
def manita(c, x, y, s=1.0, lapiz_=True, rot=0, col=None, cold=None):
    col = col or NAR; cold = cold or NAR_D
    """La manita de Mateo asomando por encima del borde, con el lápiz verde. Sin contornos."""
    lay = Image.new("RGBA", (int(300 * s), int(420 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); q = lambda *v: tuple(a * s for a in v)
    d.rounded_rectangle(q(80, 250, 220, 420), int(50 * s), fill=ROJO_N)
    if lapiz_: d.line(q(150, 230, 150, 30), fill=cold, width=int(34 * s)); d.line(q(146, 230, 146, 34), fill=col, width=int(22 * s)); d.polygon([q(134, 40), q(166, 40), q(150, 0)], fill=(236, 200, 150))
    d.ellipse(q(70, 160, 230, 300), fill=PIEL_S); d.ellipse(q(76, 164, 224, 292), fill=PIEL)
    for i in range(4): d.ellipse(q(80 + i * 36, 140, 124 + i * 36, 190), fill=PIEL)
    paste_rot(c, lay, x, y, 1.0, rot)

# ================================================================ DÍA 6 (211): detrás del telón del ensayo de la pastorela
# UN lugar: bastidores de la escuela, telón rojo de terciopelo, luz del escenario colándose, utilería de cartón (estrella de Belén).
# Mateo disfrazado de BORREGO + papá (con su gorro de panadero, se asoma por el telón) + tú. Lápiz ROJO de la maestra.
NOCHES = 15
LAPIZ = (230, 60, 70); LAPIZ_D = (170, 30, 44); GRAF = (70, 72, 84); MANGA_MAMA = (46, 110, 80)
ROJO_I = (214, 40, 64); TELON = (156, 22, 40); TELON_D = (112, 12, 28); TELON_L = (196, 44, 60); LANA = (250, 248, 240); LANA_S = (222, 218, 210)
T_HUD = S("L02") - .1

def borrego(c, hx, hy, s, T, orejas=0.0):
    """Capucha de borrego encima de Mateo: rizos de lana pegados a la cabeza, orejitas rosas y chaleco de lana. Sin contornos negros."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); cx, cy = hx, hy - 50 * s
    def rizo(x, y, rr):
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=LANA_S); d.ellipse((x - rr * .88, y - rr * .92, x + rr * .84, y + rr * .78), fill=LANA)
    for sg in (-1, 1):                                                                          # orejas colgando a los lados
        ex, ey = cx + sg * 250 * s, cy + 40 * s; caida = 26 * s * orejas + 6 * s * math.sin(T * 4 + sg)
        d.ellipse((ex - 40 * s + sg * 22 * s, ey - 20 * s + caida, ex + 40 * s + sg * 22 * s, ey + 70 * s + caida), fill=(232, 180, 188))
        d.ellipse((ex - 24 * s + sg * 22 * s, ey - 4 * s + caida, ex + 24 * s + sg * 22 * s, ey + 54 * s + caida), fill=(246, 212, 216))
    for i in range(22):                                                                         # el gorro de lana: rizos chiquitos abrazando la cabeza
        a = math.radians(-8 + i * 196 / 21); rr = (40 + 5 * math.sin(i * 2.1)) * s
        rizo(cx + 232 * s * math.cos(a), cy - 232 * s * math.sin(a), rr)
    for i in range(9):
        a = math.radians(30 + i * 120 / 8); rizo(cx + 196 * s * math.cos(a), cy - 236 * s * math.sin(a), 34 * s)
    d.rounded_rectangle((hx - 200 * s, hy + 320 * s, hx + 200 * s, hy + 620 * s), int(90 * s), fill=LANA_S)      # chaleco de lana
    for row in range(5):
        for col in range(6):
            x = hx + (-165 + col * 66 + (row % 2) * 33) * s; y = hy + (350 + row * 60) * s
            if abs(x - hx) < 200 * s: rizo(x, y, 36 * s)
    c.alpha_composite(lay)
def oveja(c, kind, hx, hy, s, T, lid=None, orejas=0.0):
    nav(c, kind, hx, hy, s, T, lid); borrego(c, hx, hy, s, T, orejas)
def gorro(c, cx, cy, s, rot=0.0):
    """Gorro de panadero de papá (blanco, inflado), encima de su cabeza."""
    n = int(520 * s); lay = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); o = n / 2; q = lambda *v: tuple(o + a * s for a in v)
    for x, y, rr in ((-110, -60, 100), (0, -100, 112), (110, -60, 100), (-50, -150, 86), (60, -150, 86)):
        d.ellipse(q(x - rr, y - rr, x + rr, y + rr), fill=(226, 224, 230)); d.ellipse(q(x - rr * .9, y - rr * .94, x + rr * .86, y + rr * .8), fill=(252, 252, 255))
    d.rounded_rectangle(q(-160, -20, 160, 70), int(26 * s), fill=(236, 236, 242)); d.rounded_rectangle(q(-160, -20, 160, 20), int(20 * s), fill=(252, 252, 255))
    paste_rot(c, lay, cx, cy - 245 * s, 1.0, rot)
def papa_g(c, cx, cy, s, T, lid=None, expr="feliz", rot=0.0):
    papa_cara(c, cx, cy, s, T, lid, expr); gorro(c, cx, cy, s, rot)

@lru_cache(2)
def _telon(blur=0):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    for y in range(H): k = y / H; d.line((0, y, W, y), fill=(int(22 + 20 * k), int(16 + 14 * k), int(40 + 20 * k)))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(g); dg.polygon([(430, 0), (650, 0), (900, 1300), (180, 1300)], fill=(255, 226, 150, 70)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(60)))   # luz del escenario
    for x in (90, 300, 820, 1000): d.line((x, 0, x + 10, 1200), fill=(150, 124, 90), width=6)                                                # cuerdas de tramoya
    for sg, x0 in ((-1, -60), (1, 700)):                                                                                                     # el telón: pliegues
        for i in range(8):
            x = x0 + i * 60; col = TELON_L if i % 2 == 0 else TELON
            d.polygon([(x, 120), (x + 66, 120), (x + 74 + 10 * sg, 1320), (x - 6 + 10 * sg, 1320)], fill=col)
            d.line((x + 30, 140, x + 34 + 6 * sg, 1300), fill=TELON_D, width=8)
    d.rectangle((0, 60, W, 210), fill=TELON_D); 
    for x in range(0, W, 80): d.chord((x - 10, 120, x + 90, 300), 0, 180, fill=TELON)
    for x in range(0, W, 26): d.line((x, 280, x + 6, 318), fill=ORO_D, width=6)                                                               # fleco dorado
    d.rectangle((0, 1300, W, H), fill=(120, 80, 50))                                                                                         # tablas del escenario
    for y in range(1300, H, 90): d.line((0, y, W, y), fill=(96, 62, 38), width=5)
    for y in range(1300, H, 90):
        for x in range(-50 + (y // 90 % 2) * 160, W, 320): d.line((x, y, x, y + 90), fill=(96, 62, 38), width=4)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return im
FOCOS6 = [(i * 72 + 10, 360 + 18 * math.sin(i * .7)) for i in range(16)]
def telon(T, blur=0, estrella_k=0.35):
    c = _telon(blur).copy(); d = ImageDraw.Draw(c); d.line(FOCOS6, fill=(40, 50, 30), width=5); luces(d, FOCOS6, T, 12)
    if estrella_k > 0:                                                                                                                     # la estrella de Belén de cartón
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); x, y = 540, 600 + 10 * math.sin(T * 1.4); ImageDraw.Draw(lay).line((x, 210, x, y - 120), fill=(230, 220, 200), width=4)
        estrella(lay, x, y, 120, ORO, 8 * math.sin(T * 1.1)); c.alpha_composite(lay)
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((x - 260, y - 260, x + 260, y + 260), fill=ORO + (int(90 * estrella_k),)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(70)))
    return c

# ---- la carta (la misma hoja de toda la serie), sobre el baúl de disfraces
P4_PAL = _poli([(160, 762), (160, 910)], 9, 3021, 1.2)
P4_LOOP = _arco(160, 800, 36, 38, -90, 90, 18, 3022, 1.3) + [(158, 838), (156, 841)]
A_L2 = LN("A", 270, 910, 150, 120, 2901)
R_PAL = _poli([(410, 762), (410, 910)], 9, 2911, 1.2)
R_LOOP = _arco(410, 799, 76, 38, -90, 90, 18, 2912, 1.3) + [(408, 836), (406, 839)]
R_LEG = _poli([(420, 838), (490, 910)], 8, 2913, 1.2)
A_L3 = LN("A", 588, 910, 150, 120, 2921)
M_L2 = LN("M", 772, 910, 150, 140, 3011)
I_PAL = _poli([(892, 800), (892, 910)], 8, 3101, 1.0)                     # la Í, apretadita en la orilla (el lápiz rojo de la maestra)
I_TIL = _poli([(874, 790), (908, 744)], 6, 3102, .8)
LINEA2 = [P4_PAL, P4_LOOP] + A_L2 + [R_PAL, R_LOOP, R_LEG] + A_L3
@lru_cache(1)
def _baul_top():
    im = Image.new("RGBA", (W, H), (120, 72, 46, 255)); d = ImageDraw.Draw(im)
    for y in range(0, H, 140): d.rectangle((0, y + 118, W, y + 140), fill=(92, 52, 32))
    for y in range(0, H, 35): d.line((0, y, W, y + 5), fill=(132, 82, 52), width=2)
    for x, y in ((60, 1440), (900, 1500)): d.ellipse((x - 70, y - 70, x + 70, y + 70), outline=ORO, width=14)        # aureolas de ángel de la pastorela
    for i in range(14): d.line((80 + i * 70, 1700 + 30 * math.sin(i), 120 + i * 70, 1720 + 30 * math.cos(i)), fill=(80, 200, 140), width=12)   # escarcha
    im.alpha_composite(_carta()); return im
def carta6(T, i_=1.0, til=0.0, brillo=0.0, dedo=None, mano_=None, glow=0.0):
    c = _baul_top().copy(); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if brillo > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); grafito(g, [(st, 1) for st in NA_N + NA_A + [D_PAL, P_LOOP, D_FIX] + A2 + LINEA2 + M_L2] + [(I_PAL, i_), (I_TIL, til)], 44, ORO)
        g = g.filter(ImageFilter.GaussianBlur(14)); g.putalpha(g.getchannel("A").point(lambda v: int(v * min(1, brillo)))); lay.alpha_composite(g)
    grafito(lay, [(st, 1) for st in NA_N + NA_A], 13, AZ_LD); grafito(lay, [(st, 1) for st in [D_PAL, P_LOOP, D_FIX] + A2], 17, MOR_D)
    grafito(lay, [(P4_PAL, 1), (P4_LOOP, 1)], 15, VERDE_PD); grafito(lay, [(st, 1) for st in A_L2 + [R_PAL, R_LOOP, R_LEG] + A_L3], 21, NAR)
    grafito(lay, [(st, 1) for st in M_L2], 12, GRAF); grafito(lay, [(I_PAL, i_), (I_TIL, til)], 22, ROJO_I)
    c.alpha_composite(lay); d = ImageDraw.Draw(c)
    if glow > 0: d.rounded_rectangle((120, 560, 965, 935), 34, outline=ORO + (int(255 * min(1, glow)),), width=10)
    if dedo is not None: dedo12(c, dedo, T, .75, manga=MANGA_MAMA, tiembla=.6)
    if mano_ is not None: mano_crayon(c, mano_, T, .7, gira=-45, col=LAPIZ, cold=LAPIZ_D)
    calido(c, .3); return c
def carta_sost(c, hx, hy, s, T, mi=False, reves=False, yc=None):
    """Mateo sostiene la carta: de frente se ven las letras; escondida, el revés con las letras trasparentadas (nunca en blanco)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x, y = hx + 10 * s, (yc if yc is not None else hy + 560 * s)
    d.polygon([(x - 250 * s, y - 170 * s), (x + 250 * s, y - 190 * s), (x + 262 * s, y + 200 * s), (x - 236 * s, y + 220 * s)], fill=PAPEL)
    for xx in range(int(x - 240 * s), int(x + 250 * s), int(26 * s)): d.line((xx, y + 196 * s, xx + 18 * s, y + 212 * s), fill=ROJO_N, width=int(9 * s))
    if reves:
        tx = Image.new("RGBA", (int(520 * s), int(380 * s)), (0, 0, 0, 0)); dt = ImageDraw.Draw(tx)
        dt.text((260 * s, 120 * s), "NADA", font=font(F_HAND, 110 * s), fill=MOR_D + (60,), anchor="mm"); dt.text((60 * s, 260 * s), "PARA M", font=font(F_HAND, 100 * s), fill=NAR_D + (60,), anchor="lm")
        lay.alpha_composite(ImageOps.mirror(tx), (int(x - 260 * s), int(y - 190 * s)))
    else:
        d.text((x, y - 70 * s), "NADA", font=font(F_HAND, 110 * s), fill=MOR_D, anchor="mm")
        f2 = font(F_HAND, 100 * s); x2 = x - (215 if not mi else 235) * s; d.text((x2, y + 70 * s), "PARA M", font=f2, fill=NAR_D, anchor="lm")
        if mi: d.text((x2 + d.textlength("PARA M", font=f2) + 4 * s, y + 70 * s), "I" if mi == "MI" else "Í", font=f2, fill=ROJO_I, anchor="lm")
    for sg in (-1, 1):
        ex, ey = x + sg * 250 * s, y + 20 * s; d.ellipse((ex - 70 * s, ey - 62 * s, ex + 70 * s, ey + 62 * s), fill=PIEL_S); d.ellipse((ex - 64 * s, ey - 56 * s, ex + 64 * s, ey + 56 * s), fill=PIEL)
    c.alpha_composite(lay)

# ---- la hojita de práctica: una I grandota (el sombrero se ensaya aquí, no en la carta)
HI_PAL = _poli([(540, 700), (540, 1180)], 10, 3201, 1.6)
HI_MAL = _poli([(470, 470), (600, 610)], 8, 3202, 1.3)                    # el sombrero al revés (baja hacia la derecha)
HI_OK = _poli([(470, 610), (600, 470)], 8, 3203, 1.3)                     # la tilde bien: sube hacia la derecha, como una resbaladilla
def hoja6(T, pal=1.0, mal=0.0, borra=0.0, ok=0.0, mano_=None, falta=False, brillo=0.0, flecha=0.0):
    c = _baul_top().copy(); oscuro(c, .15); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon([(150, 330), (950, 300), (980, 1330), (120, 1360)], fill=(0, 0, 0, 80)); d.polygon([(140, 310), (940, 280), (965, 1310), (110, 1340)], fill=PAPEL)
    for yy in range(420, 1300, 110): d.line((150, yy, 940, yy - 8), fill=(190, 210, 236), width=4)
    c.alpha_composite(lay); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if brillo > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); grafito(g, [(HI_PAL, pal), (HI_OK, ok)], 70, ORO); g = g.filter(ImageFilter.GaussianBlur(20)); g.putalpha(g.getchannel("A").point(lambda v: int(v * brillo))); lay.alpha_composite(g)
    grafito(lay, [(HI_PAL, pal)], 34, ROJO_I)
    if mal > 0 and borra < 1:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); grafito(g, [(HI_MAL, mal)], 30, ROJO_I); g.putalpha(g.getchannel("A").point(lambda v: int(v * (1 - borra)))); lay.alpha_composite(g)
    grafito(lay, [(HI_OK, ok)], 30, ROJO_I); c.alpha_composite(lay); d = ImageDraw.Draw(c)
    if falta:                                                                                         # el sombrero que falta: punteado
        for i in range(8): u0, u1 = i / 8, i / 8 + .06; d.line((470 + 130 * u0, 610 - 140 * u0, 470 + 130 * u1, 610 - 140 * u1), fill=(160, 160, 170), width=12)
        d.text((680, 470), "?", font=font(F_BAL, 150), fill=ROJO_N, anchor="mm")
    if 0 < borra < 1:
        r = random.Random(int(T * 20))
        for i in range(12): x, y = 535 + r.uniform(-70, 70), 540 + r.uniform(-70, 70); d.ellipse((x - 8, y - 6, x + 8, y + 6), fill=(240, 160, 180))
    if flecha > 0:                                                                                    # la flecha de la resbaladilla
        e = clamp(flecha); x0, y0, x1, y1 = 420, 700, 420 + 260 * e, 700 - 280 * e
        d.line((x0, y0, x1, y1), fill=VERDE_N, width=14)
        if e > .9: d.polygon([(x1 + 10, y1 - 12), (x1 - 40, y1 + 4), (x1 - 4, y1 + 42)], fill=VERDE_N)
    if mano_ is not None: mano_crayon(c, mano_, T, .8, gira=-45, col=LAPIZ, cold=LAPIZ_D)
    calido(c, .3); return c

# ---- la tarjeta del truco: la resbaladilla
def truco6(T, t0):
    c = _telon(18).copy(); oscuro(c, .3); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((110, 560, 970, 1290), 50, fill=(0, 0, 0, 90)); d.rounded_rectangle((96, 540, 956, 1270), 50, fill=(196, 226, 246)); d.rounded_rectangle((126, 570, 926, 1240), 40, fill=(226, 240, 250))
    c.alpha_composite(lay); d = ImageDraw.Draw(c); e = ease(u_(T, t0 + .1, .5))
    d.polygon([(250, 1100), (290, 1100), (700, 700), (660, 700)], fill=(248, 160, 40)); d.line((660, 700, 660, 1100), fill=(120, 130, 150), width=14)   # la resbaladilla
    for k in range(6): d.line((640 + 0, 720 + k * 64, 690, 720 + k * 64), fill=(120, 130, 150), width=10)
    bx = 290 + 360 * e; by = 1060 - 350 * e; d.ellipse((bx - 34, by - 34, bx + 34, by + 34), fill=LANA); d.ellipse((bx - 20, by - 50, bx + 4, by - 24), fill=(236, 190, 196))   # un borreguito sube
    if e > .3: d.line((300, 1010, 300 + 340 * e, 1010 - 330 * e), fill=VERDE_N, width=12)
    f = font(F_BAL, 64); d.text((560, 640), "SUBE HACIA LA DERECHA", font=font(F_BAL, 50), fill=VERDE_N, anchor="mm", stroke_width=7, stroke_fill=CREMA)
    d.text((800, 950), "´", font=font(F_BAL, 300), fill=ROJO_I, anchor="mm")
    k = pop(T, t0 + .05, .22)
    if k > 0: rotulo(c, "LA TILDE = RESBALADILLA", 556, 420, 72, VERDE_N, CREMA, -3, k=k)
    return c

# ================================================================ DÍA 6 v2: la carta siempre a la vista, el bastón del pastor, ¿Santa o el Niño Dios?
I_MAL = _poli([(874, 744), (908, 790)], 6, 3103, .8)                        # el sombrerito al revés (baja hacia la derecha)
def carta7(T, til=0.0, mal=0.0, borra=0.0, brillo=0.0, glow=0.0, dedo=None, mano_=None, fantasma=False, flecha=0.0):
    c = carta6(T, i_=1, til=til, brillo=brillo, dedo=None, mano_=None, glow=glow); d = ImageDraw.Draw(c)
    if mal > 0 and borra < 1:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); grafito(g, [(I_MAL, mal)], 18, ROJO_I); g.putalpha(g.getchannel("A").point(lambda v: int(v * (1 - borra)))); c.alpha_composite(g)
    if 0 < borra < 1:
        r = random.Random(int(T * 20))
        for i in range(10): x, y = 890 + r.uniform(-40, 40), 766 + r.uniform(-40, 50); d.ellipse((x - 6, y - 5, x + 6, y + 5), fill=(240, 160, 180))
    if fantasma:                                                                                       # el sombrerito que falta: punteado y un «?»
        for i in range(4): u0, u1 = i / 4, i / 4 + .13; d.line((874 + 34 * u0, 790 - 46 * u0, 874 + 34 * u1, 790 - 46 * u1), fill=(120, 120, 135), width=10)
        r = 62 + 6 * math.sin(T * 8)
        for k in range(12): a0 = k * 30 + T * 40; d.arc((892 - r, 800 - r, 892 + r, 800 + r), a0, a0 + 16, fill=ROJO_N, width=8)
        d.text((892, 708), "?", font=font(F_BAL, 72), fill=ROJO_N, anchor="mm", stroke_width=7, stroke_fill=CREMA)
    if flecha > 0:
        e = clamp(flecha); d.line((818, 840, 818 + 70 * e, 840 - 90 * e), fill=VERDE_N, width=10)
        if e > .9: d.polygon([(896, 742), (870, 752), (888, 772)], fill=VERDE_N)
    if dedo is not None: dedo12(c, dedo, T, .75, manga=MANGA_MAMA, tiembla=.6)
    if mano_ is not None: mano_crayon(c, mano_, T, .7, gira=-45, col=LAPIZ, cold=LAPIZ_D)
    return c
def cayado(c, x, y, s, ang, T=0.0, col=(176, 116, 60), cold=(214, 162, 96)):
    """El bastón del pastor de la pastorela, recargado de ladito (ang en grados desde la vertical, + = hacia la derecha)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); a = math.radians(ang); L = 900 * s
    tx, ty = x + L * math.sin(a), y - L * math.cos(a)
    d.line((x, y, tx, ty), fill=col, width=int(38 * s)); d.line((x + 6 * s, y, tx + 6 * s, ty), fill=cold, width=int(14 * s))
    r = 90 * s; cx, cy = tx + r * math.cos(a), ty + r * math.sin(a)                                    # el gancho de arriba
    d.arc((cx - r, cy - r, cx + r, cy + r), int(180 + ang), int(360 + ang), fill=col, width=int(38 * s))
    d.ellipse((x - 26 * s, y - 10 * s, x + 26 * s, y + 20 * s), fill=(90, 54, 30)); c.alpha_composite(lay)

# ================================================================ DÍA 6 v3 (214): la cocina de casa, de noche, con la olla de ponche
# Molde fijo del Día 5. Gancho gracioso: la I con un sombrero de charro gigante. Truco: la rajita de canela del ponche.
BARRO = (176, 88, 52); BARRO_D = (130, 60, 34); PONCHE = (196, 110, 52); CANELA = (150, 84, 40); CANELA_D = (110, 58, 26)
BOLILLO = (226, 170, 96); BOLILLO_D = (190, 128, 60); CHARRO = (58, 40, 34); CHARRO_L = (92, 64, 50)
@lru_cache(2)
def _cocina(blur=0):
    c, tr = vista("bg_cocina", 540, 960, 1.0); d = ImageDraw.Draw(c)
    d.rectangle((60, 290, 565, 780), fill=(22, 30, 64))                                                     # la ventana, de noche
    r = random.Random(6)
    for i in range(26): x, y = r.uniform(80, 545), r.uniform(310, 760); rr = r.uniform(2, 5); d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 246, 210))
    d.ellipse((380, 350, 470, 440), fill=(250, 240, 200)); d.ellipse((400, 340, 490, 430), fill=(22, 30, 64))   # luna
    d.line((312, 290, 312, 780), fill=(240, 236, 228), width=14); d.line((60, 535, 565, 535), fill=(240, 236, 228), width=14)
    c.alpha_composite(Image.new("RGBA", (W, H), (20, 24, 60, 120)))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((-100, 500, 1200, 1700), fill=(255, 190, 110, 110)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(170)))
    if blur: c = c.filter(ImageFilter.GaussianBlur(blur))
    return c
def olla(c, cx, cy, s, T, ola=0.0):
    """La olla de barro del ponche (con asas), vista de lado, con vapor."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for sg in (-1, 1): d.ellipse((cx + sg * 230 * s - 40 * s, cy - 60 * s, cx + sg * 230 * s + 40 * s, cy + 40 * s), outline=BARRO_D, width=int(18 * s))
    d.ellipse((cx - 230 * s, cy - 120 * s, cx + 230 * s, cy + 260 * s), fill=BARRO); d.chord((cx - 230 * s, cy - 120 * s, cx + 230 * s, cy + 260 * s), 20, 160, fill=BARRO_D)
    for i in range(5): x = cx - 160 * s + i * 80 * s; d.ellipse((x - 14 * s, cy + 60 * s, x + 14 * s, cy + 88 * s), fill=(240, 220, 170))   # puntitos pintados
    d.ellipse((cx - 190 * s, cy - 150 * s, cx + 190 * s, cy - 70 * s), fill=BARRO_D); d.ellipse((cx - 170 * s, cy - 140 * s, cx + 170 * s, cy - 82 * s), fill=PONCHE)
    for i, (dx, col) in enumerate(((-90, (250, 200, 60)), (-20, (236, 170, 60)), (60, (250, 206, 90)), (120, (200, 70, 60)))):
        y = cy - 112 * s + 6 * math.sin(T * 3 + i); d.ellipse((cx + dx * s - 26 * s, y - 16 * s, cx + dx * s + 26 * s, y + 16 * s), fill=col)
    d.line((cx - 40 * s, cy - 126 * s, cx + 60 * s, cy - 150 * s), fill=CANELA, width=int(16 * s))
    if ola > 0:                                                                                               # ¡la ola del susto!
        e = math.sin(PI_ * clamp(ola))
        for i in range(9):
            a = -PI_ * (.15 + .7 * i / 8); R_ = 160 * s * e
            x, y = cx + R_ * math.cos(a) * 1.3, cy - 120 * s + R_ * math.sin(a); d.ellipse((x - 18 * s, y - 18 * s, x + 18 * s, y + 18 * s), fill=PONCHE)
    c.alpha_composite(lay); vapor(c, cx, cy - 160 * s, s, T)
def vapor(c, cx, cy, s, T):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(4):
        u = (T * .4 + i / 4) % 1; x = cx + (i - 1.5) * 60 * s + 30 * s * math.sin(T * 2 + i); y = cy - 260 * s * u
        rr = (30 + 40 * u) * s; d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 255, 255, int(90 * math.sin(PI_ * u))))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10 * s + 1)))
def cocina(T, blur=0, olla_=True, ola=0.0):
    c = _cocina(blur).copy()
    d = ImageDraw.Draw(c); luces(d, [(70 + i * 62, 290 + 14 * math.sin(i * 1.3)) for i in range(9)], T, 10)
    if olla_: olla(c, 860, 1250, .62, T, ola)
    return c
def sombrero(c, cx, cy, s, rot=0.0, a=1.0):
    """Un sombrero de charro gigante (ala ancha con bordado dorado)."""
    n = int(900 * s); lay = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); o = n / 2; q = lambda *v: tuple(o + x * s for x in v)
    d.ellipse(q(-420, 30, 420, 190), fill=CHARRO); d.ellipse(q(-400, 40, 400, 170), fill=CHARRO_L)
    for k in range(18): ang = k / 18 * 2 * PI_; x, y = 360 * math.cos(ang), 110 + 64 * math.sin(ang); d.ellipse(q(x - 12, y - 12, x + 12, y + 12), fill=ORO)
    for sg in (-1, 1): d.chord(q(sg * 420 - 90, -10, sg * 420 + 90, 170), 90 + sg * 90 - 90, 270 + sg * 90 - 90, fill=CHARRO)   # el ala doblada hacia arriba
    d.ellipse(q(-150, -170, 150, 130), fill=CHARRO); d.rectangle(q(-150, -20, 150, 110), fill=CHARRO); d.ellipse(q(-120, -150, 20, 60), fill=CHARRO_L)
    for k in range(5): d.arc(q(-120, -140 + k * 6, 120, 40 + k * 6), 200, 340, fill=ORO, width=max(2, int(5 * s)))
    d.rectangle(q(-150, 60, 150, 100), fill=ORO)
    for k in range(7): x = -120 + k * 40; d.ellipse(q(x - 10, 70, x + 10, 90), fill=ROJO_N)
    if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    paste_rot(c, lay, cx, cy, 1.0, rot)
def bolillo(c, cx, cy, s, rot=0.0, mordida=0.0):
    n = int(400 * s); lay = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); o = n / 2; q = lambda *v: tuple(o + x * s for x in v)
    d.ellipse(q(-160, -70, 160, 70), fill=BOLILLO_D); d.ellipse(q(-150, -74, 150, 56), fill=BOLILLO)
    d.line([q(-100, 0), q(-30, -16), q(40, -10), q(100, -24)], fill=(250, 226, 170), width=int(16 * s))
    if mordida > 0:
        for k in range(int(3 * mordida)): bx = 140 - k * 40; d.ellipse(q(bx - 40, -60, bx + 40, 20), fill=(0, 0, 0, 0))
    paste_rot(c, lay, cx, cy, 1.0, rot)
def rajita(c, x, y, s, ang):
    """Una rajita de canela de verdad (enrolladita), inclinada ang grados (+ = sube a la derecha)."""
    n = int(700 * s); lay = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); o = n / 2
    d.rounded_rectangle((o - 260 * s, o - 34 * s, o + 260 * s, o + 34 * s), int(30 * s), fill=CANELA)
    for k in range(6): xx = o - 220 * s + k * 88 * s; d.line((xx, o - 30 * s, xx + 20 * s, o + 30 * s), fill=CANELA_D, width=int(6 * s))
    d.ellipse((o + 222 * s, o - 34 * s, o + 290 * s, o + 34 * s), fill=CANELA_D); d.arc((o + 234 * s, o - 22 * s, o + 278 * s, o + 22 * s), 0, 300, fill=CANELA, width=int(8 * s))
    paste_rot(c, lay, x, y, 1.0, ang)
# ---- la carta en la mesa: con el sombrerote, borrado con migas, con la tilde al revés o bien
HAT_X, HAT_Y = 600, 790
def carta8(T, hat=1.0, mal=0.0, borra=0.0, til=0.0, brillo=0.0, glow=0.0, mano_=None, flecha=0.0):
    c = carta7(T, til=til, mal=mal, borra=borra, brillo=brillo, glow=glow, flecha=flecha)
    if hat > 0:
        sombrero(c, HAT_X + 8 * math.sin(T * 4) * hat, HAT_Y, 1.05, 4 * math.sin(T * 3), a=hat)
        if hat < 1:
            r = random.Random(int(T * 20)); d = ImageDraw.Draw(c)
            for i in range(26): x, y = HAT_X + r.uniform(-400, 400), HAT_Y + r.uniform(-160, 160); d.ellipse((x - 7, y - 6, x + 7, y + 6), fill=(240, 160, 180))
    if mano_ is not None: mano_crayon(c, mano_, T, .7, gira=-45, col=LAPIZ, cold=LAPIZ_D)
    return c
def carta_hat(c, hx, hy, s, T, yc, hat=True, mi="MI"):
    carta_sost(c, hx, hy, s, T, mi=mi, yc=yc)
    if hat: sombrero(c, hx + 20 * s, yc - 10 * s, .62 * s, -6 + 5 * math.sin(T * 5))
# ---- el cuarto de Mateo: estrellitas que brillan en el techo
@lru_cache(1)
def _cuarto():
    c, tr = vista("bg_cuarto", 540, 960, 1.0); c.alpha_composite(Image.new("RGBA", (W, H), (14, 18, 52, 150)))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((560, 700, 1300, 1500), fill=(255, 190, 110, 120)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(140)))
    return c
def estrellitas(c, T, k=1.0, n=22):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); r = random.Random(12)
    for i in range(n):
        x, y = r.uniform(60, 1020), r.uniform(300, 1500); a = .6 + .4 * math.sin(T * 2 + i); estrella(lay, x, y, r.uniform(18, 34) * k, (230, 255, 170), 10 * i)
    g = lay.filter(ImageFilter.GaussianBlur(8)); c.alpha_composite(g); c.alpha_composite(lay)
def cobija(c, hx, hy, s):
    d = ImageDraw.Draw(c); d.rounded_rectangle((hx - 420 * s, hy + 330 * s, hx + 420 * s, hy + 1200 * s), int(50 * s), fill=(206, 56, 62)); d.rectangle((hx - 420 * s, hy + 330 * s, hx + 420 * s, hy + 380 * s), fill=(240, 240, 250))
    for i in range(4): d.arc((hx - 300 * s + i * 170 * s, hy + 480 * s, hx - 240 * s + i * 170 * s, hy + 540 * s), 180, 360, fill=ORO, width=int(8 * s))
def cama_arriba(c, T, carta=True, zoom=1.45, cx=540, cy=960):
    c.paste((70, 50, 44), (0, 0, W, H)); d0 = ImageDraw.Draw(c)
    for y in range(0, H, 120): d0.line((0, y, W, y), fill=(56, 40, 34), width=6)
    put(c, "nav_duerme", cx, cy, .5 * zoom)
    if carta:                                                                                   # la carta bajo su bracito, encima de la cobija
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x, y, s = cx + 40 * zoom, cy + 160 * zoom, .55 * zoom
        d.polygon([(x - 200 * s, y - 150 * s), (x + 210 * s, y - 170 * s), (x + 220 * s, y + 160 * s), (x - 190 * s, y + 175 * s)], fill=PAPEL)
        d.text((x, y - 60 * s), "NADA", font=font(F_HAND, int(90 * s)), fill=MOR_D, anchor="mm"); d.text((x, y + 60 * s), "PARA MÍ", font=font(F_HAND, int(80 * s)), fill=NAR_D, anchor="mm")
        c.alpha_composite(lay.rotate(-8, center=(x, y), resample=Image.BICUBIC))
    c.alpha_composite(Image.new("RGBA", (W, H), (14, 18, 52, 70)))

# ================================================================ DÍA 7 (217): la lavandería de noche, sobre la secadora caliente
# Guion de Wal. Truco: el punto final («cuando ya dijiste todo»), con el botón redondo de la secadora. Niños: calcetines volando.
# Debate mexicano: «¡ahorita!». Dilema: ¿hablas con papá o guardas el secreto?
NOCHES = 14; DIAS_FALTAN = 7; LETRAS_ON = "NADAPARAMÍ"
BOLI = (40, 74, 170); BOLI_D = (24, 44, 110); TINTA = (30, 50, 130); BLANCO_L = (246, 246, 244); BLANCO_S = (214, 216, 220)
SOCKS = [(232, 70, 80), (70, 150, 220), (250, 200, 60), (120, 200, 120), (200, 120, 220), (250, 150, 60)]
PUNTO = (924, 902)
@lru_cache(4)
def _lava(blur=0):
    c = Image.new("RGBA", (W, H), (176, 210, 206, 255)); d = ImageDraw.Draw(c)
    for y in range(0, 1200, 60): d.line((0, y, W, y), fill=(160, 196, 192), width=3)
    for x in range(0, W, 60): d.line((x, 0, x, 1200), fill=(160, 196, 192), width=3)
    for y in range(1180, H, 90):
        for x in range(0, W, 90): d.rectangle((x, y, x + 90, y + 90), fill=(214, 206, 196) if ((x + y) // 90) % 2 else (190, 180, 170))
    d.rectangle((40, 290, 360, 720), fill=(240, 236, 228)); d.rectangle((60, 310, 340, 700), fill=(22, 30, 64))
    r = random.Random(7)
    for i in range(18): x, y = r.uniform(70, 330), r.uniform(320, 690); rr = r.uniform(2, 5); d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 246, 210))
    d.line((200, 310, 200, 700), fill=(240, 236, 228), width=10)
    for i in range(3):
        x0 = 400 + i * 225; d.rounded_rectangle((x0, 620, x0 + 205, 1180), 24, fill=BLANCO_L, outline=BLANCO_S, width=6); d.rectangle((x0 + 14, 640, x0 + 191, 700), fill=(200, 206, 214))
        d.ellipse((x0 + 150, 655, x0 + 176, 681), fill=(232, 70, 80)); d.ellipse((x0 + 22, 790, x0 + 183, 951), fill=(200, 204, 210)); d.ellipse((x0 + 36, 804, x0 + 169, 937), fill=(60, 80, 110))
    d.rounded_rectangle((300, 110, 780, 150), 20, fill=(250, 252, 240)); c.alpha_composite(Image.new("RGBA", (W, H), (20, 24, 60, 70)))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((100, 0, 980, 700), fill=(255, 250, 220, 120)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
    if blur: c = c.filter(ImageFilter.GaussianBlur(blur))
    return c
def ropa_gira(c, cx, cy, r, T, k=1.0):
    d = ImageDraw.Draw(c)
    for i in range(6):
        a = T * 3 * k + i * 1.05; x, y = cx + r * .5 * math.cos(a), cy + r * .5 * math.sin(a); rr = r * .32
        d.ellipse((x - rr, y - rr * .7, x + rr, y + rr * .7), fill=SOCKS[i])
def lava(T, blur=0):
    c = _lava(blur).copy(); d = ImageDraw.Draw(c)
    if not blur:
        for i in range(3): ropa_gira(c, 400 + i * 225 + 102, 870, 60, T + i)
    luces(d, [(70 + i * 40, 300 + 10 * math.sin(i * 1.4)) for i in range(8)], T, 8)
    return c
def secadora(c, T, top=1240, puerta=True, calor=True):
    """La secadora de enfrente (donde escribe Mateo), con su puerta redonda y la tapa caliente."""
    d = ImageDraw.Draw(c); d.polygon([(110, top + 60), (970, top + 60), (930, top), (150, top)], fill=(236, 238, 240), outline=BLANCO_S); d.rectangle((110, top + 60, 970, H), fill=BLANCO_L, outline=BLANCO_S, width=6)
    d.rectangle((130, top + 80, 950, top + 150), fill=(206, 212, 220)); d.ellipse((820, top + 92, 868, top + 140), fill=(220, 50, 60)); d.text((844, top + 116), "FIN", font=font(F_BAL, 20), fill=CREMA, anchor="mm")
    if puerta: d.ellipse((330, top + 210, 750, top + 630), fill=(200, 204, 210)); d.ellipse((360, top + 240, 720, top + 600), fill=(50, 70, 104)); ropa_gira(c, 540, top + 420, 170, T, 1.4)
    if calor:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        for i in range(5):
            x = 230 + i * 150; pts = [(x + 14 * math.sin(T * 4 + i + y / 30), top - 40 - y) for y in range(0, 160, 10)]; dl.line(pts, fill=(255, 220, 180, 110), width=6)
        c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3)))
def hoja_top(c, T, x, y, s, punto=0.0, mancha=0.0):
    """La hoja acostada encima de la secadora, vista un poco desde arriba."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon([(x - 230 * s, y + 70 * s), (x + 230 * s, y + 70 * s), (x + 200 * s, y - 80 * s), (x - 200 * s, y - 80 * s)], fill=PAPEL, outline=(200, 190, 170))
    d.text((x, y - 40 * s), "NADA", font=font(F_HAND, int(56 * s)), fill=TINTA, anchor="mm"); d.text((x - 10 * s, y + 30 * s), "PARA MÍ", font=font(F_HAND, int(56 * s)), fill=TINTA, anchor="mm")
    bx = d.textbbox((x - 10 * s, y + 30 * s), "PARA MÍ", font=font(F_HAND, int(56 * s)), anchor="mm")
    if mancha > 0: rr = 18 * s * mancha; d.ellipse((bx[2] + 4 * s - rr, bx[3] - 10 * s - rr, bx[2] + 4 * s + rr, bx[3] - 10 * s + rr), fill=TINTA)
    if punto > 0: rr = 5 * s * back(punto); d.ellipse((bx[2] + 6 * s - rr, bx[3] - 8 * s - rr, bx[2] + 6 * s + rr, bx[3] - 8 * s + rr), fill=TINTA)
    c.alpha_composite(lay)
def carta9(T, punto=0.0, mancha=0.0, limpia=0.0, brillo=0.0, glow=0.0, fantasma=False, mano_=None):
    """La carta de cerca: NADA / PARA MÍ, con la mancha de tinta o el punto final."""
    c = carta7(T, til=1, brillo=brillo, glow=glow); d = ImageDraw.Draw(c); px, py = PUNTO
    if mancha > 0 and limpia < 1:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); r = random.Random(3); rr = 34 * back(clamp(mancha))
        dl.ellipse((px - rr, py - rr, px + rr, py + rr), fill=TINTA)
        for i in range(7): a = r.uniform(0, 6.28); q = rr * r.uniform(.8, 1.3); e = 9 * clamp(mancha); dl.ellipse((px + q * math.cos(a) - e, py + q * math.sin(a) - e, px + q * math.cos(a) + e, py + q * math.sin(a) + e), fill=TINTA)
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * (1 - clamp(limpia))))); c.alpha_composite(lay)
    if punto > 0: rr = 11 * back(clamp(punto)); d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=TINTA)
    if fantasma:
        rad = 40 + 5 * math.sin(T * 8)
        for k in range(10): a0 = k * 36 + T * 50; d.arc((px - rad, py - rad, px + rad, py + rad), a0, a0 + 18, fill=ROJO_N, width=7)
        d.text((px, py - 76), "?", font=font(F_BAL, 64), fill=ROJO_N, anchor="mm", stroke_width=6, stroke_fill=CREMA)
    if mano_ is not None: mano_crayon(c, mano_, T, .7, gira=-45, col=BOLI, cold=BOLI_D)
    return c
def calcetin(c, x, y, s, rot, col):
    n = int(300 * s) + 2; lay = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); o = n / 2; q = lambda *v: tuple(o + a * s for a in v)
    d.rounded_rectangle(q(-40, -110, 40, 50), int(30 * s), fill=col); d.rounded_rectangle(q(-40, 10, 110, 70), int(30 * s), fill=col)
    d.rectangle(q(-40, -110, 40, -80), fill=CREMA); d.line(q(-40, -40, 40, -40), fill=CREMA, width=max(2, int(10 * s)))
    paste_rot(c, lay, x, y, 1.0, rot)
def vuelan(c, T, t0, ox, oy, n=6, s=.6, seed=4, sale=1.0):
    r = random.Random(seed)
    for i in range(n):
        vx, vy = r.uniform(-700, 700), r.uniform(-1500, -1000); t = T - t0 - i * .06
        if t <= 0: continue
        x, y = ox + vx * t, oy + vy * t + 1300 * t * t
        if y < H + 200: calcetin(c, x, y, s, t * 500 * (1 if i % 2 else -1), SOCKS[i % 6])
def dedo_labios(c, x, y, s=1.0):
    d = ImageDraw.Draw(c); d.rounded_rectangle((x - 18 * s, y - 70 * s, x + 18 * s, y + 60 * s), int(18 * s), fill=P_PIEL); d.ellipse((x - 12 * s, y - 66 * s, x + 12 * s, y - 46 * s), fill=(250, 230, 220))
    d.rounded_rectangle((x - 46 * s, y + 40 * s, x + 46 * s, y + 140 * s), int(30 * s), fill=P_PIEL)
def bolsa_pan(c, x, y, s, T):
    d = ImageDraw.Draw(c); d.polygon([(x - 120 * s, y - 120 * s), (x + 120 * s, y - 120 * s), (x + 140 * s, y + 160 * s), (x - 140 * s, y + 160 * s)], fill=(210, 180, 130), outline=(170, 140, 96))
    for i in range(3): bolillo(c, x - 70 * s + i * 70 * s, y - 130 * s - 10 * (i % 2) * s, .45 * s, -20 + 20 * i)
    vapor(c, x, y - 170 * s, s, T)

# ================================================================ DÍA 8 (218): la posada del barrio, de noche — «TRAE»
# Guion de Wal. Truco: bajar de renglón y volver al principio (como las tiras de papel picado). Debate: el «bolo» de la posada.
NOCHES = 13; DIAS_FALTAN = 8; LETRAS_ON = "NADAPARAMÍ."
PICADO = [(236, 70, 120), (250, 180, 40), (60, 170, 220), (120, 200, 90), (240, 120, 40), (170, 90, 210)]
MURO = [(232, 128, 150), (244, 204, 96), (84, 174, 172), (214, 110, 80)]
def picado(c, y, T, x0=-40, x1=1120, n=10, seed=0, k=1.0):
    d = ImageDraw.Draw(c); pts = [(x0 + (x1 - x0) * i / 40, y + 40 * math.sin(math.pi * i / 40)) for i in range(41)]; d.line(pts, fill=(240, 236, 228), width=4)
    for i in range(n):
        u = (i + .5) / n; x = x0 + (x1 - x0) * u; yy = y + 40 * math.sin(math.pi * u) + 4; sw = 6 * math.sin(T * 2 + i + seed)
        col = PICADO[(i + seed) % 6]; w = (x1 - x0) / n * .8 * k
        d.polygon([(x - w / 2, yy), (x + w / 2, yy), (x + w / 2 + sw, yy + 110 * k), (x - w / 2 + sw, yy + 110 * k)], fill=col)
        for j in range(3): cx_ = x - w / 4 + j * w / 4 + sw / 2; d.ellipse((cx_ - 7, yy + 40 * k, cx_ + 7, yy + 54 * k), fill=(30, 30, 60))
        d.polygon([(x - w / 2 + sw, yy + 110 * k), (x + w / 2 + sw, yy + 110 * k), (x + sw, yy + 126 * k)], fill=col)
def pinata(c, x, y, r, T):
    """La piñata de estrella de siete picos, colgando."""
    d = ImageDraw.Draw(c); d.line((x, 0, x, y - r * .5), fill=(200, 190, 170), width=4); a0 = .3 * math.sin(T * 1.5)
    for i in range(7):
        a = a0 + i * 2 * math.pi / 7 - math.pi / 2; tx, ty = x + r * 2.1 * math.cos(a), y + r * 2.1 * math.sin(a)
        b1, b2 = a - .32, a + .32; d.polygon([(x + r * .8 * math.cos(b1), y + r * .8 * math.sin(b1)), (tx, ty), (x + r * .8 * math.cos(b2), y + r * .8 * math.sin(b2))], fill=PICADO[i % 6])
        d.line((tx, ty, tx + 18 * math.cos(a + .5), ty + 40), fill=PICADO[(i + 2) % 6], width=5)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(250, 200, 60)); d.ellipse((x - r * .6, y - r * .6, x + r * .6, y + r * .6), fill=(236, 70, 120))
def farol(c, x, y, s, T, col):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((x - 90 * s, y - 90 * s, x + 90 * s, y + 90 * s), fill=col + (120,)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(30 * s)))
    d = ImageDraw.Draw(c); d.ellipse((x - 46 * s, y - 56 * s, x + 46 * s, y + 56 * s), fill=col); d.rectangle((x - 22 * s, y - 66 * s, x + 22 * s, y - 54 * s), fill=(60, 50, 40)); d.line((x, y - 66 * s, x, y - 120 * s), fill=(60, 50, 40), width=3)
    for k in (-1, 1): d.arc((x - 46 * s, y - 56 * s, x + 46 * s, y + 56 * s), 90 + k * 60, 270 + k * 60, fill=tuple(int(v * .8) for v in col), width=2)
@lru_cache(4)
def _posada(blur=0):
    c = Image.new("RGBA", (W, H), (18, 22, 56, 255)); d = ImageDraw.Draw(c); r = random.Random(8)
    for i in range(40): x, y = r.uniform(0, W), r.uniform(0, 560); rr = r.uniform(1.5, 4); d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 246, 210))
    for i, (x0, x1) in enumerate(((-20, 300), (300, 620), (620, 860), (860, 1100))):
        top = 520 + 40 * (i % 2); d.rectangle((x0, top, x1, 1260), fill=MURO[i]); d.rectangle((x0, top, x1, top + 24), fill=tuple(int(v * .8) for v in MURO[i]))
        wx = (x0 + x1) / 2; d.rounded_rectangle((wx - 70, top + 90, wx + 70, top + 260), 14, fill=(255, 214, 130)); d.line((wx, top + 90, wx, top + 260), fill=tuple(int(v * .7) for v in MURO[i]), width=8)
    d.rectangle((0, 1260, W, H), fill=(170, 96, 70))
    for y in range(1260, H, 80):
        for x in range(0, W, 120): d.rectangle((x + (60 if (y // 80) % 2 else 0), y, x + 114 + (60 if (y // 80) % 2 else 0), y + 74), outline=(150, 82, 60), width=4)
    c.alpha_composite(Image.new("RGBA", (W, H), (20, 24, 60, 60)))
    if blur: c = c.filter(ImageFilter.GaussianBlur(blur))
    return c
def posada(T, blur=0, pin=True):
    c = _posada(blur).copy()
    if blur < 10:
        picado(c, 250, T, seed=0); picado(c, 420, T, seed=3)
        if pin: pinata(c, 760, 640, 55, T)
        farol(c, 160, 700, 1.0, T, (250, 120, 60)); farol(c, 940, 760, .9, T, (250, 200, 80))
    luces(ImageDraw.Draw(c), [(40 + i * 90, 160 + 20 * math.sin(i)) for i in range(12)], T, 9)
    return c
def puerta_luz(c, x0=600, x1=1000, y0=560):
    d = ImageDraw.Draw(c); d.rectangle((x0 - 24, y0 - 24, x1 + 24, H), fill=(110, 70, 46)); d.rectangle((x0, y0, x1, H), fill=(255, 206, 130))
def bolo(c, x, y, s, rot=0):
    """El bolo de la posada: bolsita de red con dulces, cacahuates y una mandarina."""
    n = int(360 * s) + 2; lay = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); o = n / 2; q = lambda *v: tuple(o + a * s for a in v)
    d.polygon([q(-90, -60), q(90, -60), q(120, 110), q(-120, 110)], fill=(250, 250, 240, 120))
    for i, (cx_, cy_, col) in enumerate(((-50, 40, (250, 150, 40)), (30, 50, (236, 70, 120)), (70, 0, (60, 170, 220)), (-20, -20, (250, 200, 60)), (0, 80, (180, 120, 70)))): d.ellipse(q(cx_ - 34, cy_ - 30, cx_ + 34, cy_ + 30), fill=col)
    for k in range(-100, 120, 26): d.line(q(k, -60, k + 30, 110), fill=(240, 240, 240), width=2); d.line(q(k + 30, -60, k, 110), fill=(240, 240, 240), width=2)
    d.polygon([q(-90, -60), q(90, -60), q(30, -100), q(-30, -100)], fill=(236, 70, 120)); d.ellipse(q(-24, -120, 24, -84), fill=(236, 70, 120))
    paste_rot(c, lay, x, y, 1.0, rot)
def bengala(c, x, y, T, s=1.0, ang=-20):
    d = ImageDraw.Draw(c); a = math.radians(ang); tx, ty = x + 260 * s * math.sin(a), y - 260 * s * math.cos(a)
    d.line((x, y, tx, ty), fill=(120, 120, 130), width=int(8 * s)); r = random.Random(int(T * 30))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    for i in range(26):
        b = r.uniform(0, 6.28); L = r.uniform(30, 110) * s; dl.line((tx, ty, tx + L * math.cos(b), ty + L * math.sin(b)), fill=(255, r.randint(200, 255), r.randint(120, 220)), width=3)
    dl.ellipse((tx - 22 * s, ty - 22 * s, tx + 22 * s, ty + 22 * s), fill=(255, 250, 220)); c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1))); c.alpha_composite(lay)
# ---- DÍA 8 v2 (219): la carta. TRA apretujado al final del renglón 2 y la E colgando FUERA de la hoja; un intento malo en el renglón 3; TRAE bien.
from PIL import ImageOps
def _R(x, base, h, seed):
    return [_poli([(x, base - h), (x, base)], 9, seed, 1.2), _arco(x, base - h * .74, h * .5, h * .25, -90, 90, 18, seed + 1, 1.3), _poli([(x + 8, base - h * .48), (x + h * .48, base)], 8, seed + 2, 1.2)]
def _rota(strokes, px, py, ang):
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    return [[(px + (x - px) * ca - (y - py) * sa, py + (x - px) * sa + (y - py) * ca) for x, y in st] for st in strokes]
B2 = 905; B3 = 1130; H3 = 140
# 1er intento: renglón 3, empieza a la mitad → TRA dentro de la hoja y la E fuera, colgando. 2º intento: renglón 4, otra vez a la mitad → la E se sale otra vez.
B4 = 1258
TRA2 = LN("T", 620, B3, 120, 96, 4101) + _R(700, B3, 120, 4111) + LN("A", 870, B3, 120, 100, 4121)
E_OUT = LN("E", 1052, B3 + 6, 116, 60, 4131); E_PIV = (1022, B3 - 112)
MAL3 = LN("T", 620, B4, 100, 84, 4201) + _R(696, B4, 100, 4211) + LN("A", 868, B4, 100, 90, 4221)
E_MAL = LN("E", 1046, B4 + 12, 100, 54, 4231)
TRAE3 = LN("T", 230, B3, H3, 110, 4001) + _R(330, B3, H3, 4011) + LN("A", 500, B3, H3, 120, 4021) + LN("E", 640, B3, H3, 96, 4031)
STAR_C = (912, 642); STAR_K = (178, 1226); STAR_R = 50
MANGA_M = (36, 112, 92)
def colg(T, k=1.0): return -k * (30 + 10 * math.sin(T * 3.2))
def dedo_mama(c, tip, T, s=.75):
    """Tu dedo (manga verde) entra desde abajo a la IZQUIERDA (espejo del dedo de Mateo)."""
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dedo12(g, (W - tip[0], tip[1]), T, s, manga=MANGA_M, tiembla=.3); c.alpha_composite(ImageOps.mirror(g))
WX = 1400
@lru_cache(1)
def _tira_madera():
    return _baul_top().crop((1068, 0, 1070, H)).resize((WX - W, H), Image.NEAREST)
def ancho(c):
    """La mesa sigue a la derecha: la carta en un lienzo de 1400 px para que lo que se sale de la hoja se vea entero."""
    w = Image.new("RGBA", (WX, H)); w.paste(c, (0, 0)); w.paste(_tira_madera(), (W, 0)); return w
def vx(im, cx, cy, z):
    w, h = W / z, H / z; IW = im.size[0]
    x0 = clamp((cx - w / 2) / max(1, IW - w)) * (IW - w); y0 = clamp((cy - h / 2) / max(1, H - h)) * (H - h)
    return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h)).convert("RGBA")
def carta11(T, tra2=0.0, e_out=0.0, ang=None, mal3=0.0, e_mal=0.0, borra=0.0, trae=0.0, star=1.0, star_xy=None, lift=0.0, brillo=0.0, glow=0.0, flecha=0.0, dedo_m=None, mano_=None, dedo_k=None):
    c = ancho(carta9(T, punto=1, brillo=brillo, glow=glow)); lay = Image.new("RGBA", (WX, H), (0, 0, 0, 0))
    if borra < 1:
        g = Image.new("RGBA", (WX, H), (0, 0, 0, 0))
        if tra2 > 0: n = len(TRA2); grafito(g, [(st, clamp(tra2 * n - i)) for i, st in enumerate(TRA2)], 13, VERDE_PD)
        if e_out > 0: grafito(g, [(st, e_out) for st in _rota(E_OUT, *E_PIV, colg(T) if ang is None else ang)], 13, VERDE_PD)
        if mal3 > 0: n = len(MAL3); grafito(g, [(st, clamp(mal3 * n - i)) for i, st in enumerate(MAL3)], 18, VERDE_PD)
        if e_mal > 0: grafito(g, [(st, e_mal) for st in E_MAL], 18, VERDE_PD)
        if borra > 0: g.putalpha(g.getchannel("A").point(lambda v: int(v * (1 - borra))))
        lay.alpha_composite(g)
    if 0 < borra < 1:
        d = ImageDraw.Draw(lay); r = random.Random(int(T * 20))
        for i in range(16):
            x, y = (880, 1070) if i % 2 else (880, 1210); x += r.uniform(-120, 120); x += r.uniform(-70, 70); y += r.uniform(-50, 50); d.ellipse((x - 6, y - 5, x + 6, y + 5), fill=(240, 160, 180))
    if trae > 0: n = len(TRAE3); grafito(lay, [(st, clamp(trae * n - i)) for i, st in enumerate(TRAE3)], 18, VERDE_PD)
    if flecha > 0:
        d = ImageDraw.Draw(lay); e = ease(clamp(flecha)); pts = [(1060, 1150), (1000, 1190), (700, 1196), (190, 1200), (150, 1230)]
        q = parcial(pts, e)
        if len(q) > 1: d.line(q, fill=ROJO_N, width=12, joint="curve")
        if e > .95: d.polygon([(124, 1214), (166, 1238), (126, 1262)], fill=ROJO_N)
    c.alpha_composite(lay)
    if star > 0:
        x, y = star_xy or STAR_C; rr = STAR_R * star * (1 + .35 * lift)
        if lift > 0:
            sh = Image.new("RGBA", (WX, H), (0, 0, 0, 0)); estrella(sh, x + 26 * lift, y + 34 * lift, rr, (60, 40, 20), 8 * math.sin(T * 2)); sh.putalpha(sh.getchannel("A").point(lambda v: int(v * .35))); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
        g = Image.new("RGBA", (WX, H), (0, 0, 0, 0)); estrella(g, x, y, rr, ORO, 8 * math.sin(T * 2)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(16))); c.alpha_composite(g)
    if dedo_m is not None: dedo_mama(c, dedo_m, T)
    if dedo_k is not None: dedo12(c, dedo_k, T, .72, manga=ROJO_N, tiembla=.3)
    if mano_ is not None: mano_crayon(c, mano_, T, .7, gira=-45, col=BOLI, cold=BOLI_D)
    return c
def tip_de(strokes, u):
    n = len(strokes); i = min(n - 1, int(u * n)); return parcial(strokes[i], clamp(u * n - i))[-1] if 0 < u < 1 else None

# ================================================================ DÍA 9 (220) — «A» · el parque: resbaladilla, arenero y viento. La carta se vuela y vuelve arrugada.
NOCHES = 12; DIAS_FALTAN = 9; LETRAS_ON = "NADAPARAMÍ.TRAE"
ROJO_L = (214, 44, 48); ARENA = (232, 206, 150); ARENA_D = (204, 172, 112); TOBO = (240, 150, 40); TOBO_D = (196, 108, 24)
A_ROJA = LN("A", 846, B3, H3, 120, 5001)
def _cruz(r):
    pts = [(r.uniform(140, 940), r.uniform(590, 1270))]; a = r.uniform(0, 6.28)
    for i in range(4): pts.append((pts[-1][0] + 160 * math.cos(a), pts[-1][1] + 160 * math.sin(a))); a += r.uniform(-.6, .6)
    return pts
_ARR = [_cruz(random.Random(900 + i)) for i in range(11)]
def arrugas(c, k=1.0, sol=0.0, T=0.0):
    """Pliegues de papel arrugado: una línea clara y una sombra al lado; con sol, destellos que corren por los pliegues."""
    if k <= 0: return
    lay = Image.new("RGBA", (c.size[0], H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i, P in enumerate(_ARR):
        P = [(x, y) for x, y in P if 120 < x < 960 and 575 < y < 1290]
        if len(P) < 2: continue
        d.line([(x + 5, y + 6) for x, y in P], fill=(150, 120, 80, int(90 * k)), width=7, joint="curve")
        d.line(P, fill=(255, 255, 255, int(170 * k)), width=4, joint="curve")
    for i in range(9):
        r = random.Random(40 + i); x, y = r.uniform(150, 930), r.uniform(600, 1260); d.polygon([(x, y), (x + r.uniform(40, 90), y + r.uniform(-30, 30)), (x + r.uniform(10, 60), y + r.uniform(30, 80))], fill=(120, 90, 50, int(26 * k)))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.2)))
    if sol > 0:
        for i, P in enumerate(_ARR):
            q = (T * .7 + i * .29) % 1; j = min(len(P) - 2, int(q * (len(P) - 1))); f = q * (len(P) - 1) - j
            x = P[j][0] + (P[j + 1][0] - P[j][0]) * f; y = P[j][1] + (P[j + 1][1] - P[j][1]) * f
            if 120 < x < 960 and 575 < y < 1290: estrella(c, x, y, 16 * sol * (.6 + .4 * math.sin(T * 9 + i)), CREMA, T * 2)
def granos(c, k=1.0):
    d = ImageDraw.Draw(c); r = random.Random(7)
    for i in range(int(70 * k)): x, y = r.uniform(140, 940), r.uniform(1180, 1290) if i % 3 else r.uniform(600, 1290); d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=ARENA_D)
def carta12(T, a=1.0, arr=1.0, sol=0.0, arena=1.0, brillo=0.0, glow=0.0, dedo_m=None, dedo_k=None, circ=0.0, limpia=False):
    """La carta del Día 9: NADA PARA MÍ. TRAE + la A roja; la estrella en la esquina; arrugada y con arena."""
    c = ancho(carta9(T, punto=1, brillo=brillo, glow=glow) if not limpia else _baul_top().copy())
    if not limpia:
        lay = Image.new("RGBA", (WX, H), (0, 0, 0, 0)); grafito(lay, [(st, 1) for st in TRAE3], 18, VERDE_PD)
        if a > 0: grafito(lay, [(st, clamp(a * len(A_ROJA) - i)) for i, st in enumerate(A_ROJA)], 20, ROJO_L)
        c.alpha_composite(lay)
        g = Image.new("RGBA", (WX, H), (0, 0, 0, 0)); x, y = STAR_K; estrella(g, x, y, STAR_R, ORO, 8 * math.sin(T * 2)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(14))); c.alpha_composite(g)
        arrugas(c, arr, sol, T); granos(c, arena)
        if circ > 0:
            d = ImageDraw.Draw(c); k = back(clamp(circ)); d.ellipse((846 - 110 * k, 1060 - 120 * k, 846 + 110 * k, 1060 + 110 * k), outline=ORO, width=12)
    if dedo_m is not None: dedo_mama(c, dedo_m, T)
    if dedo_k is not None: dedo12(c, dedo_k, T, .72, manga=ROJO_N, tiembla=.3)
    return c
@lru_cache(8)
def _mini(arr10, limpia=False):
    c = carta12(0, arr=arr10 / 10, limpia=limpia); return c.crop((96, 548, 986, 1316))
def carta_mini(c, cx, cy, s, rot, arr=1.0, sombra=True, limpia=False):
    im = _mini(int(round(arr * 10)), limpia)
    if sombra:
        sh = Image.new("RGBA", im.size, (40, 30, 20, 90)); sh.putalpha(im.getchannel("A").point(lambda v: v * 90 // 255)); paste_rot(c, sh, cx + 18 * s, cy + 26 * s, s, rot)
    paste_rot(c, im, cx, cy, s, rot)

@lru_cache(3)
def _parque9(blur=0):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im); r = random.Random(29)
    for y in range(H): k = clamp(y / 980); d.line((0, y, W, y), fill=(int(120 + 96 * k), int(190 + 48 * k), int(240 + 8 * k)))
    d.ellipse((800, 230, 980, 410), fill=(255, 226, 120)); d.ellipse((830, 260, 950, 380), fill=(255, 240, 170))
    for cx, cy, s in ((200, 420, 1.0), (640, 560, .8)):
        for dx_, dy_, rr in ((-90, 10, 60), (-30, -24, 80), (50, -8, 70), (110, 14, 52)): d.ellipse((cx + dx_ * s - rr * s, cy + dy_ * s - rr * s * .7, cx + dx_ * s + rr * s, cy + dy_ * s + rr * s * .7), fill=(255, 255, 255))
    for i in range(8):
        x = -60 + i * 160 + r.randint(-30, 30); h = r.randint(220, 330); g = r.randint(-14, 14); d.rectangle((x + 54, 930 - h * .3, x + 76, 990), fill=(96, 70, 50)); d.ellipse((x - 40, 930 - h, x + 170, 930 - h * .2), fill=(46 + g, 132 + g, 84 + g)); d.ellipse((x, 930 - h * 1.05, x + 120, 930 - h * .5), fill=(62 + g, 152 + g, 98 + g))
    for y in range(960, H): k = (y - 960) / (H - 960); d.line((0, y, W, y), fill=(int(108 - 26 * k), int(190 - 40 * k), int(98 - 26 * k)))
    d.ellipse((-200, 1180, 1300, 2300), fill=ARENA); d.ellipse((-160, 1210, 1260, 2280), fill=(238, 214, 160))
    for i in range(80): x, y = r.randint(0, W), r.randint(1260, H); d.ellipse((x - 3, y - 2, x + 3, y + 2), fill=ARENA_D)
    # la resbaladilla (tobogán) a la izquierda
    d.line((150, 1200, 150, 660), fill=(90, 96, 110), width=20); d.line((330, 1200, 330, 660), fill=(90, 96, 110), width=20)
    for y in range(720, 1180, 70): d.line((150, y, 330, y), fill=(90, 96, 110), width=12)
    d.rounded_rectangle((120, 630, 360, 680), 14, fill=TOBO_D); d.polygon([(330, 650), (380, 650), (900, 1240), (840, 1270)], fill=TOBO_D); d.polygon([(330, 640), (372, 640), (880, 1222), (838, 1240)], fill=TOBO)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return im
def parque9(blur=0): return _parque9(blur).copy()
def viento9(c, T, t0, k=1.0, y0=560, y1=1400):
    d = ImageDraw.Draw(c)
    for i in range(6):
        q = ((T - t0) * 1.8 + i * .37) % 1; y = y0 + (y1 - y0) * ((i * 37) % 100) / 100; x = -200 + 1500 * q
        P = [(x + j * 34, y + 16 * math.sin(j * .7 + i)) for j in range(9)]; d.line(P, fill=(255, 255, 255), width=int(8 * k * math.sin(PI_ * q) + 2), joint="curve")
def nav_rot(c, kind, hx, hy, s, T, rot, lid=None):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); nav(g, kind, hx, hy, s, T, lid); c.alpha_composite(g.rotate(rot, center=(hx, hy + 300 * s), resample=Image.BICUBIC))
def lapiz_rojo(c, tip, T, s=.8): mano_crayon(c, tip, T, s, gira=-40, col=ROJO_L, cold=(150, 26, 30))
def casa_ic(c, x, y, s):
    d = ImageDraw.Draw(c); d.polygon([(x - 150 * s, y - 20 * s), (x, y - 150 * s), (x + 150 * s, y - 20 * s)], fill=ROJO_N, outline=OL, width=8)
    d.rectangle((x - 120 * s, y - 20 * s, x + 120 * s, y + 170 * s), fill=CREMA, outline=OL, width=8); d.rectangle((x - 35 * s, y + 60 * s, x + 35 * s, y + 170 * s), fill=MAD4, outline=OL, width=6)
    d.rectangle((x + 50 * s, y + 20 * s, x + 100 * s, y + 70 * s), fill=(150, 210, 250), outline=OL, width=6)
def escuela_ic(c, x, y, s):
    d = ImageDraw.Draw(c); d.rectangle((x - 190 * s, y - 40 * s, x + 190 * s, y + 170 * s), fill=(250, 210, 120), outline=OL, width=8)
    d.polygon([(x - 210 * s, y - 40 * s), (x, y - 150 * s), (x + 210 * s, y - 40 * s)], fill=AZULC, outline=OL, width=8); d.ellipse((x - 34 * s, y - 112 * s, x + 34 * s, y - 44 * s), fill=ORO, outline=OL, width=6)
    for xx in (-130, -60, 60, 130): d.rectangle((x + (xx - 25) * s, y + 10 * s, x + (xx + 25) * s, y + 60 * s), fill=(150, 210, 250), outline=OL, width=5)
    d.rectangle((x - 30 * s, y + 80 * s, x + 30 * s, y + 170 * s), fill=MAD4, outline=OL, width=6)
def bolso(c, x, y, s, T, k=1.0):
    d = ImageDraw.Draw(c)
    for i in range(3): o = (i - 1) * 40 * s; dy = -60 * s * k * (1 + .3 * i); d.rectangle((x - 150 * s + o, y - 170 * s + dy, x + 150 * s + o, y + 40 * s + dy), fill=(255, 255, 255), outline=(180, 180, 190), width=4)
    d.arc((x - 170 * s, y - 330 * s, x + 170 * s, y - 20 * s), 190, 350, fill=(120, 60, 90), width=int(26 * s))
    d.rounded_rectangle((x - 260 * s, y - 90 * s, x + 260 * s, y + 260 * s), 50 * s, fill=(180, 80, 120), outline=OL, width=8)
    d.rounded_rectangle((x - 200 * s, y - 20 * s, x + 200 * s, y + 40 * s), 20 * s, fill=(206, 106, 146))
def palabra_card(c, txt, x, y, size, roja_i, k=1.0):
    """Frase con la A en rojo, en una tarjeta crema."""
    if k <= 0: return
    f = font(F_BAL, size * k); d = ImageDraw.Draw(c); words = txt.split(" "); w = sum(d.textlength(w_ + " ", font=f) for w_ in words) - d.textlength(" ", font=f)
    d.rounded_rectangle((x - w / 2 - 40, y - size * .8 * k, x + w / 2 + 40, y + size * .8 * k), 30, fill=CREMA, outline=OL, width=8); xx = x - w / 2
    for i, w_ in enumerate(words):
        d.text((xx, y), w_, font=f, fill=ROJO_L if i == roja_i else OL, anchor="lm"); xx += d.textlength(w_ + " ", font=f)

# ================================================================ DÍA 10 (221) — «P» y el garaje (techo y suelo) · el autolavado
NOCHES = 11; DIAS_FALTAN = 10; LETRAS_ON = "NADAPARAMÍ.TRAEA"
AGUA, AGUA_D, CAUCHO, ASIENTO, ASIENTO_D = (90, 170, 230), (40, 100, 170), (40, 42, 52), (70, 76, 96), (48, 52, 70)
def _P(x, base, h, seed):
    return [_poli([(x, base - h), (x, base)], 9, seed, 1.2), _arco(x, base - h * .74, h * .5, h * .25, -90, 90, 18, seed + 1, 1.3)]
TECHO_Y, SUELO_Y = 1165, 1275; GH = SUELO_Y - TECHO_Y
A_MINI = LN("A", 742, B3, 44, 38, 6001); P_GIG = _P(800, B3 + 150, 290, 6002)
A1 = LN("A", 270, SUELO_Y, GH, 96, 6011); P1 = _P(380, SUELO_Y, GH + 80, 6012)           # 1er intento: la P rompe el techo
A2 = LN("A", 270, SUELO_Y, GH * .45, 44, 6021); P2 = _P(380, SUELO_Y, GH, 6022)        # 2º: la A ni a la mitad
A3 = LN("A", 270, SUELO_Y, GH, 96, 6031); P3 = _P(380, SUELO_Y, GH, 6032)              # 3º: las dos tocan techo y suelo
def _trazo(lay, strokes, u, wd, col):
    if u > 0: n = len(strokes); grafito(lay, [(st, clamp(u * n - i)) for i, st in enumerate(strokes)], wd, col)
def carta13(T, messy=1.0, borra_m=0.0, rayas=0.0, at=None, borra_at=0.0, a_u=1.0, p_u=1.0, brillo=0.0, glow=0.0, star=1.0, dedo_m=None, mano_=None, marca=0.0, resb=0.0):
    """Hoja nueva: NADA PARA MÍ. TRAE + (al principio) una A chiquitita y una P gigante; luego el garaje (techo y suelo) y los 3 intentos."""
    c = ancho(carta9(T, punto=1, brillo=brillo, glow=glow)); lay = Image.new("RGBA", (WX, H), (0, 0, 0, 0)); grafito(lay, [(st, 1) for st in TRAE3], 18, VERDE_PD)
    if messy > 0:
        g = Image.new("RGBA", (WX, H), (0, 0, 0, 0)); _trazo(g, A_MINI, messy, 12, ROJO_L); _trazo(g, P_GIG, messy, 20, ROJO_L)
        if resb > 0: grafito(g, [(_poli([(820, 1020), (880, 1120), (930, 1160)], 8, 6099, 2.0), resb)], 12, (60, 60, 70))
        if borra_m > 0: g.putalpha(g.getchannel("A").point(lambda v: int(v * (1 - borra_m))))
        lay.alpha_composite(g)
    if rayas > 0:
        d = ImageDraw.Draw(lay)
        for i, y in enumerate((TECHO_Y, SUELO_Y)):
            e = clamp(rayas * 2 - i); d.line((160, y, 160 + 560 * e, y), fill=(60, 120, 220), width=8)
    if at is not None:
        A_, P_ = {1: (A1, P1), 2: (A2, P2), 3: (A3, P3)}[at]
        g = Image.new("RGBA", (WX, H), (0, 0, 0, 0)); _trazo(g, A_, a_u, 18, ROJO_L); _trazo(g, P_, p_u, 18, ROJO_L)
        if borra_at > 0: g.putalpha(g.getchannel("A").point(lambda v: int(v * (1 - borra_at))))
        lay.alpha_composite(g)
    c.alpha_composite(lay)
    if marca > 0:
        d = ImageDraw.Draw(c)
        for x in ((270, 380) if p_u > 0 else (270,)):
            for y in (TECHO_Y, SUELO_Y): r = 22 * back(clamp(marca)); d.ellipse((x - r, y - r, x + r, y + r), outline=(40, 170, 90), width=8)
    if star > 0:
        x, y = STAR_C; g = Image.new("RGBA", (WX, H), (0, 0, 0, 0)); estrella(g, x, y, STAR_R, ORO, 8 * math.sin(T * 2)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(14))); c.alpha_composite(g)
    if dedo_m is not None: dedo_mama(c, dedo_m, T)
    if mano_ is not None: mano_crayon(c, mano_, T, .72, gira=-40, col=(70, 70, 80), cold=(30, 30, 40))
    return c
def tip_u(strokes, u): return tip_de(strokes, u)
def _baja(c, dy):
    c2 = c.copy(); c2.paste(c.crop((0, 0, W, H - dy)), (0, dy)); return c2

# ---- el coche dentro del autolavado
def _espuma(d, cx, cy, r, rnd, n=14, col=(255, 255, 255)):
    for i in range(n): a = rnd.uniform(0, 6.28); rr = r * rnd.uniform(.3, .55); x = cx + r * .7 * math.cos(a) * rnd.uniform(.2, 1); y = cy + r * .5 * math.sin(a) * rnd.uniform(.2, 1); d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col)
def parabrisas(T, monstruo=0.0, sonrie=0.0, blur=0):
    """Vista desde el asiento de atrás: el vidrio delantero lleno de agua, cepillos que giran y la espuma (que puede ser un monstruo)."""
    im = Image.new("RGBA", (W, H), (26, 26, 34, 255)); d = ImageDraw.Draw(im)
    for y in range(240, 1080):
        k = (y - 240) / 840; d.line((0, y, W, y), fill=(int(60 + 40 * k), int(140 + 30 * k), int(210 + 20 * k)))
    for i in range(18):                                                       # chorros de agua
        x = (i * 67 + T * 260) % (W + 100) - 50; d.line((x, 240, x - 40, 1080), fill=(170, 220, 255), width=5)
    for sg, x0 in ((-1, 120), (1, 960)):                                      # cepillos gigantes que giran
        for j in range(14):
            y = 240 + ((j * 64 + T * 420 * sg) % 900); col = ((60, 120, 255), (255, 80, 90), (255, 210, 60))[j % 3]
            d.rounded_rectangle((x0 - 140, y, x0 + 140, y + 40), 18, fill=col)
    r = random.Random(3); foam = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(foam)
    k = .5 + .5 * monstruo; _espuma(fd, 540, 640, 330 * k + 90, r, 26); _espuma(fd, 250, 900, 150, r, 10); _espuma(fd, 840, 880, 170, r, 10)
    im.alpha_composite(foam)
    if monstruo > 0:
        for sg in (-1, 1):
            ex, ey = 540 + sg * 110, 600; R_ = 58 * monstruo; d.ellipse((ex - R_, ey - R_, ex + R_, ey + R_), fill=(255, 255, 255), outline=OL, width=8)
            p = 26 * monstruo; d.ellipse((ex - p + 10 * math.sin(T * 2), ey - p, ex + p + 10 * math.sin(T * 2), ey + p), fill=OL)
        if sonrie > 0: d.arc((440, 660, 640, 800), 20, 160, fill=OL, width=12)
        else: d.ellipse((500, 700, 580, 780), fill=OL)
    # marco interior: techo, pilares, tablero y respaldos delanteros
    d.polygon([(0, 0), (W, 0), (W, 240), (0, 240)], fill=(34, 34, 44)); d.polygon([(0, 240), (90, 240), (0, 1080)], fill=(30, 30, 40)); d.polygon([(W, 240), (W - 90, 240), (W, 1080)], fill=(30, 30, 40))
    d.rectangle((0, 1040, W, 1220), fill=(40, 42, 54)); d.rectangle((0, 1040, W, 1060), fill=(60, 62, 76))
    for x in (250, 830): d.rounded_rectangle((x - 210, 1100, x + 210, H + 40), 90, fill=ASIENTO, outline=(20, 20, 28), width=8); d.rounded_rectangle((x - 120, 980, x + 120, 1120), 50, fill=ASIENTO_D, outline=(20, 20, 28), width=8)
    d.ellipse((420, 120, 660, 200), fill=(60, 60, 74))
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return im
@lru_cache(3)
def _asiento(blur=0):
    """Mateo en su sillita atrás: la ventana lateral con agua y espuma, el respaldo gris."""
    im = Image.new("RGBA", (W, H), (30, 30, 40, 255)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 200, 1020, 1000), 120, fill=AGUA_D); 
    for y in range(220, 980): k = (y - 220) / 760; d.line((80, y, 1000, y), fill=(int(70 + 60 * k), int(140 + 40 * k), int(200 + 30 * k)))
    r = random.Random(8)
    for i in range(30): x = r.randint(100, 980); d.line((x, 220, x - 20, 980), fill=(170, 220, 255), width=4)
    _espuma(d, 260, 380, 200, r, 16); _espuma(d, 880, 520, 170, r, 12)
    d.rounded_rectangle((60, 200, 1020, 1000), 120, outline=(20, 20, 28), width=30)
    d.rounded_rectangle((40, 760, 1040, H + 60), 160, fill=ASIENTO, outline=(20, 20, 28), width=10)
    for x in (260, 540, 820): d.line((x, 800, x, H), fill=ASIENTO_D, width=10)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return im
def asiento(T, blur=0):
    c = _asiento(blur).copy(); d = ImageDraw.Draw(c)
    for i in range(7): y = 220 + ((i * 113 + T * 500) % 760); x = 140 + i * 120; d.line((x, y, x - 6, y + 60), fill=(220, 240, 255), width=6)
    return c
def mateo_dorm(c, kind, hx, hy, s, T, k=1.0, rot=0.0, lid=None):
    """Mateo con los párpados bajando (k=1 dormido) y la cabeza ladeada."""
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); nav(g, kind, hx, hy, s, T, lid)
    if k > 0:
        lid_ = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lid_)
        for ex in (hx - 77 * s, hx + 75 * s):
            R_ = 44 * s; top = hy - R_; cut = top + 2 * R_ * clamp(k)
            m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse((ex - R_, hy - R_, ex + R_, hy + R_), fill=255); ImageDraw.Draw(m).rectangle((0, cut, W, H), fill=0)
            lid_.paste(Image.new("RGBA", (W, H), (243, 194, 155, 255)), (0, 0), m)
            if k >= .98: dl.arc((ex - 34 * s, hy - 26 * s, ex + 34 * s, hy + 22 * s), 20, 160, fill=OL, width=int(9 * s))
            else: dl.line((ex - R_ * .9, cut, ex + R_ * .9, cut), fill=OL, width=int(8 * s))
        g.alpha_composite(lid_)
    c.alpha_composite(g.rotate(rot, center=(hx, hy + 300 * s), resample=Image.BICUBIC) if rot else g)
def zzz(c, x, y, T, k=1.0):
    d = ImageDraw.Draw(c)
    for i in range(3):
        u = (T * .6 + i / 3) % 1; sz = int((40 + 30 * i) * k)
        d.text((x + 60 * i + 20 * u, y - 140 * i - 80 * u), "Z", font=font(F_BAL, sz), fill=CREMA, stroke_width=6, stroke_fill=OL, anchor="mm")


# ================================================================ DÍA 17 (230) — «POR FAVOR» con la F sin brazos · la puerta del jefe de papá, el perro enorme, el panqué
NOCHES = 4; DIAS_FALTAN = 17; LETRAS_ON = "NADAPARAMÍ.TRAEAPAPÁ."
MORADO, MORADO_D = (118, 58, 168), (80, 36, 120)       # la crayola de la nota
GRAF_G = (92, 92, 104)                                 # el lápiz gordo
ROSA_M = (226, 120, 160)                               # tu manga
SUETER = (200, 40, 50)
def rot_(c, txt, T, t, bg, fg, y=430, sz=96, r=-3):
    k = pop(T, t, .22)
    if k > 0: rotulo(c, txt, 556, y, sz, bg, fg, r, k=k)
    return c
def _bz(p0, p1, p2, n=12): return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]

# ---- fondos: la puerta de la casa del jefe (atardecer) y el recibidor con el árbol enorme (solo fondo)
@lru_cache(3)
def _puerta(blur=6):
    im = Image.new("RGBA", (W, H), (150, 70, 56, 255)); d = ImageDraw.Draw(im)
    for y in range(0, H, 60):
        for x in range(-60 * ((y // 60) % 2), W, 120): d.rectangle((x + 3, y + 3, x + 117, y + 57), fill=(170, 84, 66))              # ladrillo
    d.rectangle((150, 200, 930, 1800), fill=(236, 226, 206)); d.rectangle((190, 240, 890, 1800), fill=(34, 96, 74))                    # marco y puerta verde
    for x0, y0, x1, y1 in ((250, 320, 520, 900), (560, 320, 830, 900), (250, 980, 520, 1700), (560, 980, 830, 1700)): d.rectangle((x0, y0, x1, y1), outline=(24, 70, 54), width=16)
    d.ellipse((780, 1080, 840, 1140), fill=(230, 190, 90)); d.ellipse((340, 380, 740, 780), outline=(40, 120, 60), width=60)          # pomo y corona
    for a in range(0, 360, 30): x = 540 + 200 * math.cos(math.radians(a)); y = 580 + 200 * math.sin(math.radians(a)); d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(220, 50, 50))
    d.polygon([(500, 780), (540, 740), (580, 780), (560, 860), (520, 860)], fill=(220, 50, 50))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((880, 60, 1180, 360), fill=(255, 220, 140, 160)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(60)))
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
def puerta(T, blur=6): return _puerta(blur).copy()
@lru_cache(3)
def _recibidor(blur=14):
    im = Image.new("RGBA", (W, H), (236, 214, 176, 255)); d = ImageDraw.Draw(im)
    for x in range(0, W, 90): d.line((x, 0, x, 1150), fill=(226, 200, 160), width=30)                                                    # papel tapiz
    d.rectangle((0, 1150, W, 1200), fill=(150, 100, 64)); d.rectangle((0, 1200, W, H), fill=(170, 116, 76))
    for y in range(1240, H, 70): d.line((0, y, W, y), fill=(150, 100, 64), width=4)
    for i, (w_, y_) in enumerate(((420, 260), (520, 540), (620, 820), (720, 1100))):                                                      # el árbol enorme
        d.polygon([(760, y_ - 300), (760 - w_ / 2, y_ + 60), (760 + w_ / 2, y_ + 60)], fill=(30 + 8 * i, 110 + 6 * i, 70))
    r = random.Random(17)
    for i in range(60): x, y = r.randint(500, 1080), r.randint(100, 1150); d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=r.choice(((255, 220, 120), (240, 70, 70), (90, 160, 240), (255, 255, 255))))
    d.rectangle((730, 1160, 790, 1280), fill=(110, 70, 40))
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
def recibidor(T, blur=14): return _recibidor(blur).copy()

# ---- la nota: hoja cuadriculada, crayola morada. «POR» arriba, «FAVOR» abajo; la F empieza siendo un palito.
NOTA_BOX = (80, 700, 1000, 1400); POR_B, POR_H = 990, 210; FB2, FH2 = 1300, 220
def _Pl(x, base, h, seed, R=False):
    s = [_poli([(x - 62, base - h), (x - 60, base)], 8, seed, 1.4), _bz((x - 62, base - h), (x + 120, base - h + 10), (x + 50, base - h * .5), 10) + _bz((x + 50, base - h * .5), (x + 20, base - h * .45), (x - 58, base - h * .47), 6)[1:]]
    if R: s.append(_poli([(x - 30, base - h * .47), (x + 66, base)], 7, seed + 2, 1.4))
    return s
POR = _Pl(330, POR_B, POR_H, 3001) + [_oval(540, POR_B - POR_H / 2, 74, POR_H / 2, 40, 3003)] + _Pl(750, POR_B, POR_H, 3004, True)
F_PALO = [_poli([(170, FB2 - FH2), (172, FB2)], 8, 3010, 1.4)]
F_ARRIBA = _poli([(170, FB2 - FH2 + 2), (290, FB2 - FH2 - 6)], 7, 3011, 1.2)
F_MEDIO = _poli([(172, FB2 - FH2 / 2), (262, FB2 - FH2 / 2 - 4)], 6, 3012, 1.2)
AVOR = LN("A", 380, FB2, FH2, 140, 3013) + [_poli([(470, FB2 - FH2), (540, FB2)], 8, 3015, 1.4), _poli([(540, FB2), (612, FB2 - FH2 + 6)], 8, 3016, 1.4)] + [_oval(715, FB2 - FH2 / 2, 66, FH2 / 2, 40, 3017)] + _Pl(880, FB2, FH2, 3018, True)
TXT = POR + F_PALO + AVOR
@lru_cache(4)
def _nota_papel(arruga=0):
    """arruga: 0..4 (niveles cacheados)."""
    x0, y0, x1, y1 = NOTA_BOX; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((x0 + 16, y0 + 24, x1 + 16, y1 + 28), fill=(20, 20, 40, 110)); lay = lay.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(lay)
    d.rectangle((x0, y0, x1, y1), fill=(252, 252, 248))
    for x in range(x0 + 40, x1, 46): d.line((x, y0, x, y1), fill=(200, 218, 236), width=2)
    for y in range(y0 + 40, y1, 46): d.line((x0, y, x1, y), fill=(200, 218, 236), width=2)
    if arruga:
        r = random.Random(170 + arruga); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
        pts = [(r.randint(x0, x1), r.randint(y0, y1)) for _ in range(10 * arruga)]
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]; do.line((a, b), fill=(150, 150, 170, 40 + 22 * arruga), width=4)
            do.polygon([a, b, (b[0] + 40, b[1] + 60)], fill=(120, 120, 150, 10 + 8 * arruga))
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle((x0, y0, x1, y1), fill=255); ov.putalpha(ImageChops.multiply(ov.getchannel("A"), m)); lay.alpha_composite(ov)
    return lay
def nota_vista(T, arruga=0, f_arr=0.0, f_med=0.0, hl=None, glow=0.0, rot=-2.0, temblor=0.0, interroga=0.0, guia=0.0, mano=None):
    """La nota sola (capa transparente con sombra). f_arr/f_med: los brazos de la F (0..1). mano='arr'|'med' → mano con el lápiz gordo."""
    lay = _nota_papel(int(round(arruga * 4))).copy(); d = ImageDraw.Draw(lay)
    if hl:
        for (x0, y0, x1, y1, k) in hl: d.rounded_rectangle((x0, y0, x1, y1), 30, fill=(255, 236, 120, int(150 * k)))
    if guia > 0:
        k = (.5 + .5 * math.sin(T * 9)) * clamp(guia)
        for s_ in (F_ARRIBA, F_MEDIO):
            for i in range(0, len(s_) - 1, 2): d.line((s_[i], s_[i + 1]), fill=(60, 130, 230, int(255 * k)), width=14)
    items = [(s_, 1) for s_ in TXT]
    if glow > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); plumon(g, items + [(F_ARRIBA, 1), (F_MEDIO, 1)], 50, ORO); lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)))
    plumon(lay, items, 32, MORADO)
    tip = grafito(lay, [(F_ARRIBA, f_arr), (F_MEDIO, f_med)], 30, GRAF_G)
    if interroga > 0:
        for i, x in enumerate((300, 560, 820)):
            k = clamp(interroga * 3 - i)
            if k > 0: d.text((x, FB2 + 20 - 90 * k), "?", font=font(F_HAND, int(140 * k)), fill=(214, 60, 70, int(255 * k)), anchor="mm")
    ang = rot + temblor * math.sin(T * 38)
    lay = lay.rotate(ang, center=(540, 1050), resample=Image.BICUBIC)
    if mano:
        if tip is None: tip = (F_ARRIBA if mano == "arr" else F_MEDIO)[-1]
        lapiz_gordo(lay, tip, T)
    return lay
def mesa_nota(T, bg=None, **kw):
    c = bg if bg is not None else _mantel_b(); c = c.copy(); c.alpha_composite(nota_vista(T, **kw)); return c
@lru_cache(1)
def _mantel_b():
    im = Image.new("RGBA", (W, H), (60, 40, 36, 255)); d = ImageDraw.Draw(im)                                       # la alfombra del recibidor, de cerca
    for y in range(0, H, 80):
        for x in range(0, W, 80): d.rectangle((x, y, x + 76, y + 76), fill=(150, 50, 46) if (x // 80 + y // 80) % 2 else (130, 42, 40))
    for y in range(40, H, 160): d.line((0, y, W, y), fill=(220, 180, 100), width=6)
    return im.filter(ImageFilter.GaussianBlur(9))
def lapiz_gordo(c, tip, T, s=.66):
    """La mano de Mateo con el lápiz gordo amarillo (sin contorno negro)."""
    x, y = tip[0] + 1.5 * math.sin(T * 31), tip[1] + 1.5 * math.cos(T * 27); d = ImageDraw.Draw(c)
    d.line((x + 330 * s, y + 330 * s, x + 900 * s, y + 900 * s), fill=(150, 30, 40), width=int(300 * s)); d.line((x + 330 * s, y + 330 * s, x + 900 * s, y + 900 * s), fill=SUETER, width=int(276 * s))
    for k_ in range(3): d.line((x + (420 + 140 * k_) * s, y + (400 + 140 * k_) * s, x + (480 + 140 * k_) * s, y + (460 + 140 * k_) * s), fill=(250, 250, 250), width=int(40 * s))
    d.polygon([(x, y), (x + 70 * s, y + 20 * s), (x + 20 * s, y + 70 * s)], fill=(230, 196, 150)); d.polygon([(x, y), (x + 24 * s, y + 6 * s), (x + 6 * s, y + 24 * s)], fill=GRAF_G)
    d.line((x + 45 * s, y + 45 * s, x + 330 * s, y + 330 * s), fill=(214, 164, 30), width=int(96 * s)); d.line((x + 45 * s, y + 45 * s, x + 330 * s, y + 330 * s), fill=(250, 206, 60), width=int(78 * s))
    for col, g in ((PIEL_S, 8), (PIEL, 0)):
        d.ellipse((x + (170 - g) * s, y + (180 - g) * s, x + (430 + g) * s, y + (440 + g) * s), fill=col)
        d.line((x + 120 * s, y + 150 * s, x + 230 * s, y + 240 * s), fill=col, width=int((80 + g) * s)); d.ellipse((x + (80 - g / 2) * s, y + (110 - g / 2) * s, x + (160 + g / 2) * s, y + (190 + g / 2) * s), fill=col)
    d.ellipse((x + 96 * s, y + 124 * s, x + 132 * s, y + 156 * s), fill=(252, 222, 204))
def manitas(c, T, k=1.0, manga=SUETER, raya=True, s=1.0, box=NOTA_BOX, aprieta=0.0, lados=(-1, 1)):
    """Dos manos sujetando la nota por los lados (pulgar encima). manga ROSA_M = tus manos alisando."""
    x0, y0, x1, y1 = box; d = ImageDraw.Draw(c); e = ease(clamp(k)); ym = (y0 + y1) / 2 + 60
    for sx_, xe in [(a, b) for a, b in ((-1, x0), (1, x1)) if a in lados]:
        off = (1 - e) * 500; bx = xe + sx_ * (40 + off) - sx_ * 30 * aprieta * abs(math.sin(T * 20)); by = ym
        d.line((bx + sx_ * 30, by + 60, bx + sx_ * 300, by + 560), fill=tuple(int(v * .78) for v in manga), width=int(220 * s)); d.line((bx + sx_ * 30, by + 60, bx + sx_ * 300, by + 560), fill=manga, width=int(198 * s))
        if raya and manga == SUETER:
            for j in range(3): t_ = .3 + .2 * j; px, py = bx + sx_ * (30 + 270 * t_), by + 60 + 500 * t_; d.line((px - 70, py + sx_ * 40, px + 70, py - sx_ * 40), fill=(250, 250, 250), width=22)
        for col, g in ((PIEL_S, 8), (PIEL, 0)):
            d.ellipse((bx - (115 + g) * s, by - (100 + g) * s, bx + (115 + g) * s, by + (120 + g) * s), fill=col)
            tx = xe - sx_ * 70 * s; d.line((bx, by - 50 * s, tx, by - 90 * s), fill=col, width=int((58 + g) * s)); d.ellipse((tx - (30 + g / 2) * s, by - (120 + g / 2) * s, tx + (30 + g / 2) * s, by - (60 - g / 2) * s), fill=col)
        d.ellipse((xe - sx_ * 70 * s - 16, by - 112 * s, xe - sx_ * 70 * s + 16, by - 92 * s), fill=(255, 226, 214))

@lru_cache(1)
def _mini(): return nota_vista(0, arruga=.5, rot=0).crop((NOTA_BOX[0] - 30, NOTA_BOX[1] - 30, NOTA_BOX[2] + 50, NOTA_BOX[3] + 50))
# ---- personajes nuevos: el perro enorme y el jefe de papá (con contorno, como el resto de personajes)
def perro(c, x, y, s, T, lengua=0.0, mira=0.0):
    d = ImageDraw.Draw(c); w = max(3, int(8 * s)); col, cold, colc = (226, 172, 96), (190, 132, 66), (246, 216, 160); a = 8 * math.sin(T * 6)
    d.ellipse((x - 340 * s, y + 120 * s, x + 340 * s, y + 820 * s), fill=col, outline=OL, width=w)                                                   # cuerpo
    for sx_ in (-1, 1): d.ellipse((x + sx_ * 230 * s - 120 * s, y - 120 * s + sx_ * a, x + sx_ * 230 * s + 120 * s, y + 300 * s + sx_ * a), fill=cold, outline=OL, width=w)   # orejas
    d.ellipse((x - 240 * s, y - 260 * s, x + 240 * s, y + 220 * s), fill=col, outline=OL, width=w)                                                   # cabeza
    d.ellipse((x - 150 * s, y + 10 * s, x + 150 * s, y + 230 * s), fill=colc, outline=OL, width=w)                                                    # hocico
    d.ellipse((x - 54 * s, y + 20 * s, x + 54 * s, y + 90 * s), fill=(40, 30, 30)); d.ellipse((x - 30 * s, y + 30 * s, x - 6 * s, y + 46 * s), fill=(200, 200, 210))
    for sx_ in (-1, 1):
        ex, ey = x + sx_ * 100 * s + 14 * s * mira, y - 70 * s; d.ellipse((ex - 34 * s, ey - 38 * s, ex + 34 * s, ey + 38 * s), fill=(40, 30, 30)); d.ellipse((ex - 12 * s, ey - 24 * s, ex + 4 * s, ey - 8 * s), fill=(255, 255, 255))
    d.rounded_rectangle((x - 200 * s, y + 230 * s, x + 200 * s, y + 280 * s), 20 * s, fill=(220, 50, 50), outline=OL, width=w); d.ellipse((x - 26 * s, y + 270 * s, x + 26 * s, y + 322 * s), fill=(240, 200, 80), outline=OL, width=max(2, w // 2))
    if lengua > 0:
        L_ = 120 + 260 * lengua; ly = y + 170 * s; dx = 40 * s * math.sin(T * 22)
        d.rounded_rectangle((x - 60 * s + dx, ly, x + 60 * s + dx, ly + L_ * s), 60 * s, fill=(240, 110, 130), outline=OL, width=w); d.line((x + dx, ly + 20 * s, x + dx, ly + (L_ - 40) * s), fill=(210, 80, 100), width=max(2, int(6 * s)))
    else: d.arc((x - 70 * s, y + 120 * s, x + 70 * s, y + 200 * s), 20, 160, fill=OL, width=w)
def panque(c, x, y, s, T, plato=True, servilleta=0.0):
    d = ImageDraw.Draw(c); w = max(3, int(6 * s))
    if plato: d.ellipse((x - 190 * s, y + 40 * s, x + 190 * s, y + 120 * s), fill=(250, 250, 250), outline=OL, width=w)
    d.polygon([(x - 130 * s, y + 70 * s), (x + 130 * s, y + 70 * s), (x + 110 * s, y - 70 * s), (x - 110 * s, y - 70 * s)], fill=(236, 186, 100), outline=OL)
    d.chord((x - 130 * s, y - 160 * s, x + 130 * s, y + 10 * s), 180, 360, fill=(170, 100, 40), outline=OL, width=w)
    for i in (-1, 0, 1): d.ellipse((x + i * 60 * s - 10 * s, y - 20 * s + 20 * i * s, x + i * 60 * s + 10 * s, y + 20 * i * s), fill=(120, 60, 30))
    for i in (-1, 1):
        pts = [(x + i * 50 * s + 14 * s * math.sin(T * 6 + k * .8), y - 180 * s - k * 30 * s) for k in range(6)]; d.line(pts, fill=(255, 255, 255, 150), width=max(2, int(8 * s)))
    if servilleta > 0:
        e = ease(clamp(servilleta)); d.polygon([(x - 170 * s, y + 80 * s), (x + 170 * s, y + 80 * s), (x + 150 * s - 60 * s * e, y + 80 * s - 120 * s * e), (x - 150 * s + 60 * s * e, y + 80 * s - 120 * s * e)], fill=(240, 240, 250), outline=OL)
def jefe(c, x, y, s, T, plato=True, mira=0.0, sonrisa=1.0):
    """El jefe de papá, de cuerpo entero: señor mayor, pelo canoso, bigote, lentes, suéter vino. (x, y) = los pies."""
    d = ImageDraw.Draw(c); w = max(3, int(8 * s)); top = y - 1500 * s; bob = 4 * s * math.sin(T * 2.4)
    for sx_ in (-1, 1): d.rounded_rectangle((x + sx_ * 90 * s - 70 * s, y - 620 * s, x + sx_ * 90 * s + 70 * s, y - 40 * s), 30 * s, fill=(70, 74, 90), outline=OL, width=w)
    for sx_ in (-1, 1): d.rounded_rectangle((x + sx_ * 100 * s - 100 * s, y - 70 * s, x + sx_ * 100 * s + 100 * s, y), 30 * s, fill=(90, 56, 36), outline=OL, width=w)
    d.rounded_rectangle((x - 250 * s, top + 330 * s + bob, x + 250 * s, y - 560 * s), 90 * s, fill=(130, 36, 50), outline=OL, width=w)
    d.polygon([(x - 80 * s, top + 330 * s + bob), (x + 80 * s, top + 330 * s + bob), (x, top + 500 * s + bob)], fill=(250, 250, 250), outline=OL)
    for k in range(4): d.ellipse((x - 12 * s, top + 540 * s + k * 110 * s + bob, x + 12 * s, top + 564 * s + k * 110 * s + bob), fill=(230, 200, 120))
    d.rounded_rectangle((x - 330 * s, top + 360 * s + bob, x - 210 * s, top + 900 * s + bob), 60 * s, fill=(130, 36, 50), outline=OL, width=w)                       # brazo izq. abajo
    d.ellipse((x - 340 * s, top + 860 * s + bob, x - 200 * s, top + 990 * s + bob), fill=(240, 196, 160), outline=OL, width=w)
    if plato:
        d.polygon([(x + 210 * s, top + 380 * s + bob), (x + 300 * s, top + 360 * s + bob), (x + 520 * s, top + 640 * s + bob), (x + 440 * s, top + 700 * s + bob)], fill=(130, 36, 50), outline=OL)
        d.ellipse((x + 430 * s, top + 600 * s + bob, x + 560 * s, top + 720 * s + bob), fill=(240, 196, 160), outline=OL, width=w)
        panque(c, x + 520 * s, top + 560 * s + bob, .8 * s, T)
    else:
        d.rounded_rectangle((x + 210 * s, top + 360 * s + bob, x + 330 * s, top + 900 * s + bob), 60 * s, fill=(130, 36, 50), outline=OL, width=w); d.ellipse((x + 200 * s, top + 860 * s + bob, x + 340 * s, top + 990 * s + bob), fill=(240, 196, 160), outline=OL, width=w)
    hx, hy = x, top + 170 * s + bob
    d.rectangle((hx - 50 * s, hy + 140 * s, hx + 50 * s, hy + 220 * s), fill=(240, 196, 160), outline=OL, width=w)
    d.ellipse((hx - 160 * s, hy - 180 * s, hx + 160 * s, hy + 190 * s), fill=(240, 196, 160), outline=OL, width=w)
    for sx_ in (-1, 1): d.ellipse((hx + sx_ * 150 * s - 50 * s, hy - 120 * s, hx + sx_ * 150 * s + 50 * s, hy + 20 * s), fill=(214, 214, 222), outline=OL, width=w)  # canas
    d.chord((hx - 150 * s, hy - 190 * s, hx + 150 * s, hy - 40 * s), 180, 360, fill=(214, 214, 222), outline=OL, width=w)
    bl = abs(math.sin(T * 1.3)) > .97
    for sx_ in (-1, 1):
        ex = hx + sx_ * 62 * s + 10 * s * mira; ey = hy - 10 * s
        d.ellipse((ex - 46 * s, ey - 42 * s, ex + 46 * s, ey + 42 * s), outline=(60, 60, 70), width=max(2, int(7 * s)))
        if bl: d.line((ex - 18 * s, ey, ex + 18 * s, ey), fill=OL, width=w)
        else: d.ellipse((ex - 12 * s, ey - 12 * s, ex + 12 * s, ey + 12 * s), fill=OL)
    d.line((hx - 16 * s, hy - 10 * s, hx + 16 * s, hy - 10 * s), fill=(60, 60, 70), width=max(2, int(6 * s)))
    d.ellipse((hx - 26 * s, hy + 20 * s, hx + 26 * s, hy + 70 * s), fill=(226, 170, 140))
    d.chord((hx - 90 * s, hy + 60 * s, hx + 90 * s, hy + 130 * s), 180, 360, fill=(200, 200, 210), outline=OL, width=max(2, w // 2))                                 # bigote
    d.arc((hx - 60 * s, hy + 80 * s, hx + 60 * s, hy + 150 * s), 20, 160, fill=OL, width=w)
    for sx_ in (-1, 1): d.ellipse((hx + sx_ * 100 * s - 30 * s, hy + 50 * s, hx + sx_ * 100 * s + 30 * s, hy + 90 * s), fill=(244, 160, 150))
def mateo_sentado(c, T, kind="susto", x=540, y=1150, s=1.2, golpe=0.0):
    nav(c, kind, x, y + 120 * golpe * abs(math.sin(min(golpe, 1) * 3.14)), s, T); d = ImageDraw.Draw(c)
    if golpe > .3:
        for i in range(4): a = T * 5 + i * 1.57; sx, sy = x + 180 * math.cos(a), y - 330 * s + 40 * math.sin(a); d.regular_polygon((sx, sy, 22), 5, rotation=a * 40, fill=(255, 220, 80), outline=OL)

# ================================================================ «MAESTRO MATEO» · DÍA 4 rehecho (247) — «La patineta»: calcado del 245; Mateo quiere su nombre en su patineta; truco «la E tiene tres brazos, como para dar un abrazo»; Mateo pregunta si mamá sabe el secreto
DIA_N = 4; DIAS_FALTAN = 9; LETRAS_ON = 0
_BARRAS.clear()
# ---------------------------------------------------------------- la barra de Reyes (morado real y oro): sello del día · la tarjeta de papá llenándose · corona y cuenta atrás
R_ORO, R_ORO_C, R_MOR, R_MOR2, R_CREMA = (246, 196, 72), (255, 226, 130), (74, 36, 128), (128, 52, 150), (255, 250, 236)
R_FRASE = ["PARA", "MATEO.", "TE", "QUIERO,", "HIJO.", "PAPÁ"]
SABE = "AÁ"; NUEVA = "E"                                                       # letras que papá ya sabe (se encienden en la barra) y la que aprendió hoy
def _corona(d, x, y, s):
    pts = [(x - 46 * s, y + 26 * s), (x - 52 * s, y - 20 * s), (x - 24 * s, y + 2 * s), (x, y - 34 * s), (x + 24 * s, y + 2 * s), (x + 52 * s, y - 20 * s), (x + 46 * s, y + 26 * s)]
    d.polygon(pts, fill=R_ORO); d.rounded_rectangle((x - 48 * s, y + 20 * s, x + 48 * s, y + 36 * s), int(6 * s), fill=R_ORO_C)
    for px, py, col in ((-52, -20, (232, 60, 90)), (0, -34, (90, 190, 240)), (52, -20, (110, 210, 140))): d.ellipse((x + px * s - 9 * s, y + py * s - 9 * s, x + px * s + 9 * s, y + py * s + 9 * s), fill=col)
def _estr(d, x, y, r, col=R_ORO_C): d.polygon([(x + r * (1 if j % 2 == 0 else .42) * math.sin(j * math.pi / 5), y - r * (1 if j % 2 == 0 else .42) * math.cos(j * math.pi / 5)) for j in range(10)], fill=col)
def _barra_img(n, on):
    """n = días que faltan para Reyes · on = letras de la tarjeta ya aprendidas."""
    K = 2; w, h = 1010, 196; im = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0)); k = lambda v: tuple(int(a * K) for a in v); F_ = lambda p, s: font(p, s * K)
    g = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for x in range(w * K): t = x / (w * K); gd.line((x, 0, x, h * K), fill=tuple(int(a + (b - a) * t) for a, b in zip(R_MOR, R_MOR2)) + (250,))
    m = Image.new("L", (w * K, h * K), 0); ImageDraw.Draw(m).rounded_rectangle(k((0, 0, w, h)), 60 * K, fill=255); im.paste(g, (0, 0), m); d = ImageDraw.Draw(im); r = random.Random(4)
    _n = sum(ch in SABE for w_ in R_FRASE for ch in w_); d.rounded_rectangle(k((690, 62, 786, 112)), 25 * K, fill=R_CREMA, outline=R_ORO, width=3 * K); d.text(k((738, 87)), f"{_n}/{sum(ch not in ".," for w_ in R_FRASE for ch in w_)}", font=F_(F_ANTON, 32), fill=R_MOR, anchor="mm")
    d.rounded_rectangle(k((0, 0, w, h)), 60 * K, outline=R_ORO, width=5 * K); d.rounded_rectangle(k((9, 9, w - 9, h - 9)), 52 * K, outline=R_ORO_C + (120,), width=2 * K)
    d.ellipse(k((16, 22, 168, 174)), fill=R_CREMA, outline=R_ORO, width=5 * K); d.ellipse(k((28, 34, 156, 162)), outline=R_MOR, width=2 * K)
    d.text(k((92, 70)), "DÍA", font=F_(PB, 26), fill=R_MOR, anchor="mm"); d.text(k((92, 116)), str(DIA_N), font=F_(F_ANTON, 72), fill=(214, 40, 60), anchor="mm")
    d.text(k((190, 36)), "MAESTRO MATEO", font=F_(F_ANTON, 34), fill=R_ORO_C, anchor="lm"); d.text(k((440, 38)), "· la tarjeta de papá", font=F_(F_HAND, 36), fill=R_CREMA, anchor="lm"); idx = 0
    for fila, pals in enumerate((R_FRASE[:2], R_FRASE[2:])):
        x = 192
        for pal in pals:
            for ch in pal:
                if ch in ".,":
                    if idx <= on and on: d.text(k((x - 2, 88 + fila * 54)), ch, font=F_(F_BAL, 44), fill=R_ORO_C, anchor="lm")
                    x += 16; continue
                if ch in SABE: d.rounded_rectangle(k((x - 4, 62 + fila * 54, x + 28, 110 + fila * 54)), 8 * K, fill=R_ORO_C if ch in NUEVA else R_CREMA); d.text(k((x + 12, 85 + fila * 54)), ch, font=F_(F_BAL, 42), fill=R_MOR, anchor="mm")
                else: d.rounded_rectangle(k((x, 100 + fila * 54, x + 24, 108 + fila * 54)), 4 * K, fill=R_ORO + (230,))
                x += 31; idx += 1
            x += 20
    d.line(k((796, 28, 796, 168)), fill=R_ORO + (140,), width=2 * K); _corona(d, 902 * K, 54 * K, K * .78); _estr(d, 960 * K, 26 * K, 13 * K)
    d.text(k((902, 112)), f"faltan {n}" if n else "¡es hoy!", font=F_(F_HAND, 46), fill=R_ORO_C, anchor="mm"); d.text(k((902, 152)), "para Reyes" if n else "Día de Reyes", font=F_(F_HAND, 40), fill=R_CREMA, anchor="mm")
    return im.resize((w, h), Image.LANCZOS)
def rot_(c, txt, T, t, bg, fg, y=1200, sz=96, r=-3, keep=False):
    if not keep: return c
    sz = min(sz, 88)
    k = pop(T, t, .22)
    if k > 0: rotulo(c, txt, 556, y, sz, bg, fg, r, k=k)
    return c
NAVY, NAVY_D = (44, 70, 132), (30, 50, 100); PJ_, PJ_S, PJ_L = (236, 184, 146), (210, 152, 114), (250, 222, 200); GRAF = (70, 70, 84)
def _cap(d, p0, p1, w, col): d.line((p0, p1), fill=col, width=int(w)); [d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=col) for p in (p0, p1)]
def _dedo(d, pts, w0, w1, col=PJ_, som=PJ_S, una=True):
    """Un dedo: cadena de falanges (sin contorno negro: sombra de piel debajo y piel encima)."""
    n = len(pts) - 1
    for i in range(n): w = w0 + (w1 - w0) * i / max(1, n - 1); _cap(d, (pts[i][0] + 5, pts[i][1] + 7), (pts[i + 1][0] + 5, pts[i + 1][1] + 7), w, som)
    for i in range(n): w = w0 + (w1 - w0) * i / max(1, n - 1); _cap(d, pts[i], pts[i + 1], w - 8, col)
    if una: x, y = pts[-1]; q = w1 * .26; d.ellipse((x - q, y - q, x + q, y + q), fill=PJ_L)
# ---------------------------------------------------------------- el lápiz
@lru_cache(8)
def _lapiz_img(L, w, col=(250, 196, 40)):
    L, w = int(L), int(w); im = Image.new("RGBA", (L, w + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y0, y1 = 4, w + 4; c2 = tuple(int(v * .82) for v in col)
    cn = int(w * 1.15); d.polygon([(0, (y0 + y1) / 2), (cn, y0), (cn, y1)], fill=(240, 208, 160)); d.polygon([(0, (y0 + y1) / 2), (cn * .34, y0 + w * .33), (cn * .34, y1 - w * .33)], fill=GRAF)
    d.rectangle((cn, y0, L - w * 1.5, y1), fill=col); d.rectangle((cn, y0 + w * .62, L - w * 1.5, y1), fill=c2); d.rectangle((cn, y0 + w * .12, L - w * 1.5, y0 + w * .24), fill=(255, 232, 130))
    d.rectangle((L - w * 1.5, y0, L - w * .8, y1), fill=(190, 194, 206)); d.rounded_rectangle((L - w * .9, y0, L, y1), int(w * .3), fill=(240, 130, 150)); return im
MARC = (30, 40, 90)
@lru_cache(4)
def _marc_img(L, w):
    """El marcador permanente: punta de fieltro, cuerpo azul marino con etiqueta y tapón gris atrás."""
    L, w = int(L), int(w * 1.25); im = Image.new("RGBA", (L, w + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y0, y1 = 4, w + 4; m = (y0 + y1) / 2
    d.polygon([(0, m - 5), (0, m + 5), (w * .5, m + w * .2), (w * .5, m - w * .2)], fill=MARC); d.polygon([(w * .5, m - w * .22), (w * .5, m + w * .22), (w * 1.1, y1 - 6), (w * 1.1, y0 + 6)], fill=(200, 204, 214))
    d.rounded_rectangle((w * 1.05, y0, L - w * .9, y1), int(w * .3), fill=(40, 60, 140)); d.rectangle((w * 1.3, y0 + w * .62, L - w * 1.1, y1 - 2), fill=(30, 46, 112)); d.rounded_rectangle((w * 2.2, y0 + w * .16, L - w * 2.6, y0 + w * .6), int(w * .12), fill=(250, 250, 250))
    d.rounded_rectangle((L - w * 1.2, y0 + 3, L, y1 - 3), int(w * .3), fill=(150, 156, 172)); return im
def lapiz(c, piv, ang, L=620, w=46, pv=0.0, col=(250, 196, 40)):
    """Pone el lápiz: `piv` es el punto del lápiz a `pv` px de la punta; `ang` = hacia dónde apunta la punta (grados, 0 = derecha, 90 = abajo)."""
    im = _marc_img(L, w) if col == MARC else _lapiz_img(L, w, col); S_ = int(L * 2 + 40); lay = Image.new("RGBA", (S_, S_), (0, 0, 0, 0)); lay.paste(im, (int(S_ / 2 - pv), int(S_ / 2 - im.height / 2)))
    lay = lay.rotate(180 - ang, resample=Image.BICUBIC); c.alpha_composite(lay, (int(piv[0] - S_ / 2), int(piv[1] - S_ / 2)))
# ---------------------------------------------------------------- el puño de papá (de lado, el lápiz atravesado como martillo)
def puno(c, cx, cy, s, T, golpe=0.0, piel=PJ_, som=PJ_S, manga=NAVY, col_l=(250, 196, 40), Ll=760):
    lay = Image.new("RGBA", (1400, 1400), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); o = 700
    d.line((o + 700, o + 110, o + 250, o + 40), fill=tuple(int(v * .8) for v in manga), width=300); d.line((o + 700, o + 100, o + 250, o + 30), fill=manga, width=276); d.line((o + 250, o + 30, o + 196, o + 22), fill=(250, 244, 230), width=300)
    lapiz(lay, (o - 30, o + 390), 90, Ll, 54, 0, col_l)
    d = ImageDraw.Draw(lay); d.rounded_rectangle((o - 50 + 8, o - 168 + 12, o + 232 + 8, o + 172 + 12), 110, fill=som); d.rounded_rectangle((o - 50, o - 168, o + 232, o + 172), 110, fill=piel)
    for k in range(4): y = o - 118 + k * 80; _dedo(d, [(o + 70, y), (o - 60, y + 4), (o - 124, y + 2)], 84, 78, piel, som, una=False); d.arc((o - 30, y - 34, o + 40, y + 36), 100, 260, fill=som, width=7)
    _dedo(d, [(o + 150, o - 150), (o + 40, o - 172), (o - 84, o - 96)], 92, 80, piel, som)
    lay = lay.rotate(-8 * golpe, center=(o + 500, o + 80), resample=Image.BICUBIC)
    if s != 1: lay = lay.resize((int(1400 * s), int(1400 * s)), Image.LANCZOS)
    c.alpha_composite(lay, (int(cx - 700 * s), int(cy - 700 * s)))
# ---------------------------------------------------------------- la mano de papá en pinza (desde abajo a la derecha): pulgar e índice se tocan en P
def pinza(c, P, s, T, ang=0.0, con_lapiz=True, tiembla=0.0, abre=0.0, hl=False, Ll=640, rot=0.0, camita=0.0, col_l=(250, 196, 40)):
    lay = Image.new("RGBA", (1600, 1600), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); o = 700; q = lambda x, y: (o + x, o + y); a = 70 * abre
    d.line((q(900, 560), q(470, 270)), fill=NAVY_D, width=280); d.line((q(900, 550), q(470, 260)), fill=NAVY, width=256); d.line((q(470, 262), q(428, 236)), fill=(250, 244, 230), width=282)
    for kx, ky, tx, ty in ((250, 6, 196, -84), (312, 14, 270, -72), (366, 40, 336, -40)): _dedo(d, [q(kx, ky), q(tx, ty), q(tx + 34, ty + 44)], 80, 70, PJ_, PJ_S, una=False)
    _cap(d, q(388, 232), q(236, 118), 268, PJ_S); _cap(d, q(380, 222), q(232, 110), 252, PJ_)
    _dedo(d, [q(270, 262), q(150, 214), q(52, 96 + a * .6), q(16, 30 + a)], 96, 78, PJ_, PJ_S)                                           # pulgar
    if camita > 0:
        g = Image.new("RGBA", lay.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((o + 70, o + 40, o + 250, o + 190), fill=(255, 232, 120, int(190 * camita))); lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(14)))
    if con_lapiz: lapiz(lay, q(0, 0), ang, Ll, 46, 74, col_l)
    d = ImageDraw.Draw(lay); _dedo(d, [q(196, 56), q(104, -52 - a * .4), q(30, -62 - a), q(-2, -22 - a)], 88, 70, PJ_, PJ_S)                # índice (encima del lápiz)
    if hl:
        for x, y in ((-2, -22 - a), (16, 30 + a)): d.ellipse((o + x - 62, o + y - 62, o + x + 62, o + y + 62), outline=ORO, width=12)
    dx = tiembla * 7 * math.sin(T * 41); dy = tiembla * 5 * math.sin(T * 33 + 1)
    if rot: lay = lay.rotate(rot, center=(o, o), resample=Image.BICUBIC)
    if s != 1: lay = lay.resize((int(1600 * s), int(1600 * s)), Image.LANCZOS)
    c.alpha_composite(lay, (int(P[0] - 700 * s + dx), int(P[1] - 700 * s + dy)))
# ---------------------------------------------------------------- el cuarto de Mateo (mañana de Navidad): pared azul con nubes, cama, repisa de juguetes, tapete y regalos abiertos
@lru_cache(4)
def _cuarto(blur):
    im = Image.new("RGBA", (W, H), (156, 206, 238, 255)); d = ImageDraw.Draw(im); r = random.Random(11)
    for cx, cy, q in ((170, 520, 1.0), (620, 420, .8), (930, 560, 1.1), (420, 700, .7)):
        for dx, dy, rr in ((-70, 10, 50), (0, -18, 70), (74, 12, 54)): d.ellipse((cx + dx * q - rr * q, cy + dy * q - rr * q, cx + dx * q + rr * q, cy + dy * q + rr * q), fill=(236, 246, 255))
    d.rounded_rectangle((700, 660, 1050, 1120), 14, fill=(250, 244, 230), outline=OL, width=8)                                             # repisa
    for y in (810, 960): d.line((700, y, 1050, y), fill=OL, width=8)
    for i, (x, y, col) in enumerate(((740, 740, (232, 60, 70)), (812, 740, (255, 206, 60)), (776, 672, (70, 170, 110)), (930, 890, (90, 150, 230)), (990, 890, (240, 130, 60)))): d.rounded_rectangle((x, y, x + 66, y + 66), 8, fill=col, outline=OL, width=6)
    d.ellipse((900, 716, 1000, 806), fill=(236, 110, 90), outline=OL, width=6); d.ellipse((750, 868, 850, 958), fill=(176, 122, 84), outline=OL, width=6); d.ellipse((760, 840, 800, 880), fill=(176, 122, 84), outline=OL, width=6); d.ellipse((800, 840, 840, 880), fill=(176, 122, 84), outline=OL, width=6)
    d.rectangle((0, 1400, W, H), fill=(222, 178, 126))
    for y in range(1400, H, 110): d.line((0, y, W, y), fill=(198, 152, 102), width=5)
    d.rectangle((0, 1380, W, 1410), fill=(250, 244, 230))
    d.rounded_rectangle((-40, 1010, 400, 1440), 40, fill=(250, 206, 90), outline=OL, width=9); d.rounded_rectangle((-40, 930, 60, 1440), 30, fill=(176, 122, 84), outline=OL, width=9); d.rounded_rectangle((60, 960, 330, 1080), 50, fill=(250, 250, 250), outline=OL, width=8)   # cama
    for i in range(7): x, y = r.randint(90, 370), r.randint(1120, 1400); _estr(d, x, y, 22, (250, 250, 240))
    d.ellipse((90, 1500, 990, 1900), fill=(232, 96, 86), outline=OL, width=9); d.ellipse((150, 1530, 930, 1870), outline=(250, 226, 200), width=12)        # tapete
    for i, (x, y, w, col, rib) in enumerate(((60, 1560, 170, (70, 150, 220), (255, 255, 255)), (900, 1500, 150, (60, 160, 110), (232, 60, 70)), (800, 1700, 190, (255, 206, 60), (214, 40, 60)))):
        d.rounded_rectangle((x, y, x + w, y + w * .8), 12, fill=col, outline=OL, width=8); d.rectangle((x + w / 2 - 14, y + 4, x + w / 2 + 14, y + w * .8 - 4), fill=rib); d.polygon([(x - 20, y - 10), (x + w * .55, y - 60), (x + w * .6, y - 6)], fill=col, outline=OL)
    for i in range(16): x, y = r.randint(40, 1040), r.randint(1460, 1880); q = r.randint(14, 30); d.polygon([(x, y - q), (x + q, y + q * .6), (x - q, y + q * .5)], fill=r.choice(((232, 60, 70), (255, 206, 60), (70, 170, 110), (90, 150, 230))))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).polygon([(420, 380), (760, 380), (1100, 1500), (300, 1500)], fill=(255, 244, 200, 70)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(60)))
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
def cuarto(blur=0): return _cuarto(blur).copy()
def mesita(c, y=1340):
    d = ImageDraw.Draw(c); d.polygon([(170, y), (910, y), (980, y + 120), (100, y + 120)], fill=(120, 200, 190), outline=OL); d.line([(100, y + 120), (170, y), (910, y), (980, y + 120)], fill=OL, width=8, joint="curve")
    d.rounded_rectangle((100, y + 116, 980, y + 170), 14, fill=(92, 172, 164), outline=OL, width=8)
    for x in (150, 890): d.rounded_rectangle((x, y + 166, x + 46, y + 420), 12, fill=(92, 172, 164), outline=OL, width=8)
@lru_cache(8)
def _mesa_top(ci):
    """La mesita vista desde arriba (fondo de la lección)."""
    a, b = (((122, 204, 194), (104, 186, 178)), ((250, 206, 100), (236, 188, 80)), ((150, 196, 240), (130, 178, 226)), ((246, 170, 150), (232, 150, 132)))[ci % 4]
    im = Image.new("RGBA", (W, H), a + (255,)); d = ImageDraw.Draw(im); r = random.Random(ci)
    for y in range(0, H, 150): d.line((0, y + r.randint(-8, 8), W, y + r.randint(-8, 8)), fill=b, width=10)
    for i in range(14): x, y = r.randint(0, W), r.randint(0, H); d.arc((x - 60, y - 16, x + 60, y + 16), 0, 360, fill=b, width=6)
    v = Image.new("L", (W // 8, H // 8), 0); ImageDraw.Draw(v).ellipse((-40, -20, W // 8 + 40, H // 8 + 20), fill=255); v = v.filter(ImageFilter.GaussianBlur(26)).resize((W, H)); sh = Image.new("RGBA", (W, H), (20, 30, 40, 255)); sh.putalpha(v.point(lambda q_: int((255 - q_) * .45))); im.alpha_composite(sh)
    return im
def mesa(ci=0): return _mesa_top(ci).copy()
# ---------------------------------------------------------------- el dibujo de Mateo: «MI FAMILIA», con una rayita para la firma de cada uno
def dibujo(c, cx, cy, s, T=0.0, rot=-3.0, firmas=2, equis=0.0, hl=-1):
    w, h = int(820 * s), int(1000 * s); lay = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); o = 30; q = lambda x, y: (o + x * s, o + y * s)
    d.rounded_rectangle((o + 12, o + 16, o + w + 12, o + h + 16), 14, fill=(40, 30, 50, 110)); d.rounded_rectangle((o, o, o + w, o + h), 14, fill=(255, 252, 244), outline=OL, width=max(4, int(8 * s)))
    d.text(q(410, 92), "MI FAMILIA", font=font(F_HAND, int(118 * s)), fill=(214, 40, 60), anchor="mm"); d.ellipse((*q(640, 150), *q(760, 270)), fill=(255, 206, 60))
    d.line((q(60, 640), q(760, 640)), fill=(70, 170, 110), width=int(18 * s))
    for i, (x, hh, col, pelo) in enumerate(((180, 300, (150, 90, 200), (90, 56, 40)), (410, 190, (214, 40, 60), (90, 56, 40)), (640, 350, (64, 98, 170), (60, 40, 30)))):
        y0 = 640 - hh; d.line((q(x, y0 + 70), q(x, 560)), fill=col, width=int(60 * s)) if i != 0 else d.polygon([q(x, y0 + 60), q(x + 80, 560), q(x - 80, 560)], fill=col)
        for sg in (-1, 1): d.line((q(x + sg * 14, 560), q(x + sg * 30, 640)), fill=OL, width=int(12 * s)); d.line((q(x, y0 + 110), q(x + sg * 76, y0 + 170)), fill=col, width=int(16 * s))
        d.ellipse((*q(x - 52, y0 - 30), *q(x + 52, y0 + 74)), fill=(250, 214, 180), outline=OL, width=max(3, int(6 * s))); d.arc((*q(x - 54, y0 - 44), *q(x + 54, y0 + 40)), 180, 360, fill=pelo, width=int(26 * s))
        for sg in (-1, 1): d.ellipse((*q(x + sg * 20 - 7, y0 + 14), *q(x + sg * 20 + 7, y0 + 28)), fill=OL)
        d.arc((*q(x - 22, y0 + 20), *q(x + 22, y0 + 56)), 20, 160, fill=OL, width=max(3, int(6 * s)))
        if hl == i: d.rounded_rectangle((*q(x - 116, 700), *q(x + 116, 900)), int(24 * s), fill=(255, 238, 150))
        d.line((q(x - 100, 860), q(x + 100, 860)), fill=OL, width=max(3, int(7 * s)))
    if firmas >= 1: d.text(q(180, 806), "mamá", font=font(F_HAND, int(92 * s)), fill=(120, 60, 170), anchor="mm")
    if firmas >= 2: d.text(q(410, 806), "MATEO", font=font(F_HAND, int(80 * s)), fill=(214, 40, 60), anchor="mm")
    if equis > 0:
        u = clamp(equis); a = min(1, u * 2); b = max(0, u * 2 - 1); wd = int(16 * s)
        d.line((q(580, 740), q(580 + 120 * a, 740 + 110 * a)), fill=GRAF, width=wd)
        if b > 0: d.line((q(700, 740), q(700 - 120 * b, 740 + 110 * b)), fill=GRAF, width=wd)
    paste_rot(c, lay, cx, cy, 1.0, rot + 1.0 * math.sin(T * 2.2))
def gotas(c, x, y, T, n=3):
    d = ImageDraw.Draw(c)
    for i in range(n):
        u = (T * .9 + i * .37) % 1; xx = x + (i - 1) * 86; yy = y + 150 * u; r_ = 20 * (1 - .4 * u); d.polygon([(xx, yy - r_ * 1.9), (xx - r_, yy), (xx + r_, yy)], fill=(150, 210, 250)); d.ellipse((xx - r_, yy - r_, xx + r_, yy + r_), fill=(150, 210, 250)); d.ellipse((xx - r_ * .5, yy - r_ * .5, xx - r_ * .1, yy - r_ * .1), fill=(240, 250, 255))
def paso(c, n, T, t, x=160, y=470):
    k = pop(T, t, .22)
    if k > 0:
        d = ImageDraw.Draw(c); r_ = 92 * k; d.ellipse((x - r_, y - r_, x + r_, y + r_), fill=ROJO_N, outline=CREMA, width=10); d.text((x, y - 34 * k), "PASO", font=font(PB, int(34 * k)), fill=CREMA, anchor="mm"); d.text((x, y + 22 * k), str(n), font=font(F_ANTON, int(96 * k)), fill=CREMA, anchor="mm")
def dedo_papa(c, tip, T, s=1.0):
    """El índice de papá deslizándose (entra desde abajo a la derecha), sin contornos negros."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x, y = tip
    d.line((x + 760 * s, y + 620 * s, x + 420 * s, y + 330 * s), fill=NAVY_D, width=int(270 * s)); d.line((x + 760 * s, y + 610 * s, x + 420 * s, y + 320 * s), fill=NAVY, width=int(246 * s))
    _cap(d, (x + 400 * s, y + 300 * s), (x + 280 * s, y + 200 * s), 250 * s, PJ_S); _cap(d, (x + 392 * s, y + 290 * s), (x + 276 * s, y + 192 * s), 236 * s, PJ_)
    for kx, ky in ((330, 150), (390, 196)): _dedo(d, [(x + kx * s, y + ky * s), (x + (kx - 50) * s, y + (ky - 60) * s), (x + (kx - 10) * s, y + (ky - 10) * s)], 78 * s, 70 * s, PJ_, PJ_S, una=False)
    _dedo(d, [(x + 250 * s, y + 150 * s), (x + 130 * s, y + 74 * s), (x + 44 * s, y + 22 * s), (x, y)], 88 * s, 68 * s, PJ_, PJ_S); c.alpha_composite(lay)
def nav_duerme(c, hx_, hy, s):
    """Mateo dormido: ojos cerrados y la boquita cerrada."""
    put(c, "nav_feliz_hab", hx_, hy + 498 * s, s); ImageDraw.Draw(c).arc((hx_ - 30 * s, hy + 120 * s, hx_ + 30 * s, hy + 164 * s), 20, 160, fill=OL, width=max(3, int(9 * s)))
def palomita(c, cx, cy, k, col=None):
    if k <= 0: return
    d = ImageDraw.Draw(c); col = col or VERDE_N; R_ = 150 * k; d.ellipse((cx - R_, cy - R_, cx + R_, cy + R_), fill=col, outline=CREMA, width=int(14 * k)); d.line([(cx - 70 * k, cy + 4 * k), (cx - 18 * k, cy + 56 * k), (cx + 76 * k, cy - 54 * k)], fill=CREMA, width=int(34 * k), joint="curve")
def tache(c, cx, cy, k, R_=120):
    if k <= 0: return
    d = ImageDraw.Draw(c)
    for a, b in (((cx - R_ * k, cy - R_ * k), (cx + R_ * k, cy + R_ * k)), ((cx + R_ * k, cy - R_ * k), (cx - R_ * k, cy + R_ * k))): d.line((a, b), fill=CREMA, width=int(46 * k)); d.line((a, b), fill=ROJO_N, width=int(30 * k))
TIPV = (-69.5, -25.3)                                                          # de la pinza (P) a la punta del lápiz, con ang = ANG_FIN
ANG_FIN = 200.0
def escribe(c, tip, T, s=.9, tiembla=0.0): pinza(c, (tip[0] - TIPV[0] * s, tip[1] - TIPV[1] * s), s, T, ang=ANG_FIN, tiembla=tiembla, Ll=640)
# ---------------------------------------------------------------- la puerta de la casa (de día): fachada amarilla, puerta abierta a la calle con la camioneta, tapete y maceta
@lru_cache(4)
def _puerta(blur):
    im = Image.new("RGBA", (W, H), (252, 214, 120, 255)); d = ImageDraw.Draw(im); r = random.Random(41)
    for y in range(330, 1560, 96):
        for x in range(-60 if (y // 96) % 2 else 0, W, 240): d.rectangle((x, y, x + 232, y + 88), outline=(240, 196, 100), width=4)
    d.rectangle((210, 400, 870, 1560), fill=(150, 210, 244))                                                              # el hueco: la calle
    for cx, cy in ((360, 520), (700, 600)):
        for dx, dy, rr in ((-56, 8, 40), (0, -14, 56), (58, 10, 44)): d.ellipse((cx + dx - rr, cy + dy - rr, cx + dx + rr, cy + dy + rr), fill=(250, 252, 255))
    for x, h, col in ((230, 300, (240, 150, 130)), (430, 380, (150, 200, 170)), (640, 260, (240, 200, 140))): d.rectangle((x, 1200 - h, x + 200, 1200), fill=col); [d.rectangle((x + 30 + i * 80, 1200 - h + 50 + j * 100, x + 80 + i * 80, 1200 - h + 110 + j * 100), fill=(250, 250, 240)) for i in range(2) for j in range(max(1, h // 130))]
    d.rectangle((210, 1200, 870, 1330), fill=(120, 124, 136)); d.rectangle((210, 1330, 870, 1560), fill=(196, 196, 204))
    d.rounded_rectangle((520, 1040, 860, 1260), 26, fill=(250, 250, 250), outline=OL, width=7); d.rectangle((520, 1150, 860, 1190), fill=(240, 130, 50)); d.rounded_rectangle((740, 1070, 840, 1140), 10, fill=(150, 210, 244), outline=OL, width=5)
    for wx in (590, 790): d.ellipse((wx - 40, 1220, wx + 40, 1300), fill=(50, 50, 60)); d.ellipse((wx - 16, 1244, wx + 16, 1276), fill=(190, 190, 200))
    d.rectangle((190, 380, 890, 410), fill=(120, 80, 50)); d.rectangle((190, 380, 220, 1560), fill=(120, 80, 50)); d.rectangle((860, 380, 890, 1560), fill=(120, 80, 50))
    d.polygon([(40, 440), (210, 400), (210, 1560), (40, 1620)], fill=(150, 96, 60), outline=OL); d.ellipse((150, 980, 186, 1016), fill=(255, 214, 110), outline=OL, width=4)
    d.rounded_rectangle((930, 520, 1040, 620), 14, fill=(250, 244, 230), outline=OL, width=6); d.text((985, 570), "12", font=font(F_ANTON, 64), fill=(120, 80, 50), anchor="mm")
    d.rectangle((0, 1560, W, H), fill=(214, 150, 110))
    for y in range(1560, H, 120): d.line((0, y, W, y), fill=(190, 128, 92), width=5)
    d.rounded_rectangle((300, 1590, 780, 1700), 18, fill=(70, 150, 130), outline=OL, width=7)
    d.polygon([(900, 1470), (1040, 1470), (1020, 1600), (920, 1600)], fill=(190, 100, 70), outline=OL); [d.ellipse((970 + dx - 44, 1380 + dy - 44, 970 + dx + 44, 1380 + dy + 44), fill=(70, 160, 90)) for dx, dy in ((-40, 40), (0, 0), (42, 44), (0, 70))]
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
def puerta(blur=0): return _puerta(blur).copy()
# ---------------------------------------------------------------- el repartidor (gorra, bigote, uniforme naranja), la caja y el reloj
RP, RP_S = (224, 172, 130), (196, 140, 100)
def repartidor(c, cx, cy, s, T, expr="serio"):
    d = ImageDraw.Draw(c); e = max(4, int(9 * s)); q = lambda x, y: (cx + x * s, cy + y * s)
    d.rounded_rectangle((*q(-330, 250), *q(330, 900)), int(150 * s), fill=(240, 130, 50), outline=OL, width=e); d.polygon([q(-80, 250), q(80, 250), q(0, 360)], fill=(250, 244, 230), outline=OL); d.rounded_rectangle((*q(120, 420), *q(250, 500)), int(14 * s), fill=(250, 244, 230), outline=OL, width=max(3, int(5 * s)))
    d.rectangle((*q(-70, 150), *q(70, 290)), fill=RP_S, outline=OL, width=e)
    for sg in (-1, 1): d.ellipse((*q(sg * 190 - 40, -30), *q(sg * 190 + 40, 70)), fill=RP, outline=OL, width=e)
    d.ellipse((*q(-190, -200), *q(190, 220)), fill=RP, outline=OL, width=e)
    d.pieslice((*q(-200, -290), *q(200, 10)), 180, 360, fill=(40, 120, 140), outline=OL, width=e); d.rounded_rectangle((*q(-230, -150), *q(120, -100)), int(24 * s), fill=(30, 96, 114), outline=OL, width=e); d.ellipse((*q(-30, -250), *q(30, -190)), fill=(255, 214, 110), outline=OL, width=max(3, int(5 * s)))
    ey = 30 if expr == "reloj" else 0
    for sg in (-1, 1):
        d.ellipse((*q(sg * 80 - 38, -50), *q(sg * 80 + 38, 26)), fill=(255, 255, 255), outline=OL, width=max(3, int(6 * s))); d.ellipse((*q(sg * 80 - 16, -26 + ey * .5), *q(sg * 80 + 16, 10 + ey * .5)), fill=OL)
    if expr == "ceja": d.line((q(-130, -80), q(-40, -64)), fill=OL, width=int(16 * s)); d.line((q(40, -110), q(130, -84)), fill=OL, width=int(16 * s))
    else: d.line((q(-130, -74), q(-40, -74)), fill=OL, width=int(16 * s)); d.line((q(40, -74), q(130, -74)), fill=OL, width=int(16 * s))
    d.polygon([q(-10, 0), q(24, 70), q(-18, 70)], fill=RP_S, outline=OL); d.pieslice((*q(-90, 60), *q(90, 150)), 180, 360, fill=(90, 56, 40), outline=OL, width=max(3, int(5 * s)))
    if expr == "ceja": d.line((q(-34, 160), q(40, 150)), fill=OL, width=int(10 * s))
    else: d.arc((*q(-36, 130), *q(36, 172)), 20, 160, fill=OL, width=int(9 * s))
def caja(c, cx, cy, s=1.0, rot=0.0):
    w, h = int(520 * s), int(380 * s); lay = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); o = 20
    d.rounded_rectangle((o, o, o + w, o + h), int(18 * s), fill=(206, 160, 106), outline=OL, width=max(4, int(8 * s))); d.rectangle((o + w * .44, o, o + w * .56, o + h), fill=(236, 214, 170)); d.rounded_rectangle((o + w * .1, o + h * .5, o + w * .9, o + h * .86), int(10 * s), fill=(255, 252, 244), outline=OL, width=max(3, int(5 * s)))
    d.text((o + w / 2, o + h * .68), "PARA: MATEO", font=font(F_ANTON, int(58 * s)), fill=(214, 40, 60), anchor="mm"); paste_rot(c, lay, cx, cy, 1.0, rot)
def reloj(c, cx, cy, s, T):
    d = ImageDraw.Draw(c); R_ = 150 * s; d.rounded_rectangle((cx - 70 * s, cy - 250 * s, cx + 70 * s, cy + 250 * s), int(30 * s), fill=(60, 60, 72), outline=OL, width=max(4, int(8 * s)))
    d.ellipse((cx - R_, cy - R_, cx + R_, cy + R_), fill=(255, 252, 244), outline=OL, width=max(5, int(12 * s)))
    for i in range(12): a = i * math.pi / 6; d.line((cx + .8 * R_ * math.sin(a), cy - .8 * R_ * math.cos(a), cx + .92 * R_ * math.sin(a), cy - .92 * R_ * math.cos(a)), fill=OL, width=max(3, int(7 * s)))
    a = T * 2.2; d.line((cx, cy, cx + .74 * R_ * math.sin(a), cy - .74 * R_ * math.cos(a)), fill=ROJO_N, width=max(4, int(10 * s))); d.line((cx, cy, cx + .46 * R_, cy - .2 * R_), fill=OL, width=max(5, int(13 * s))); d.ellipse((cx - 14 * s, cy - 14 * s, cx + 14 * s, cy + 14 * s), fill=OL)
def prisa(c, T): reloj(c, 880, 470, .42, T)
# ---------------------------------------------------------------- la tabla del repartidor vista de cerca: el recuadro de la FIRMA y la erre (palo, panza y patada)
LX, LY, LK = 430, 900, 230                                                    # origen de la letra (mitad del palo) y su media altura
@lru_cache(2)
def _tabla():
    im = Image.new("RGBA", (W, H), (150, 104, 66, 255)); d = ImageDraw.Draw(im); r = random.Random(8)
    for y in range(0, H, 60): d.line((0, y + r.randint(-6, 6), W, y + r.randint(-6, 6)), fill=(136, 92, 58), width=5)
    d.rounded_rectangle((60, 330, 1020, 1640), 26, fill=(255, 253, 246), outline=(120, 110, 100), width=6); d.rounded_rectangle((380, 280, 700, 400), 26, fill=(170, 176, 190), outline=OL, width=7)
    d.text((110, 470), "ENTREGA Nº 0412", font=font(F_ANTON, 56), fill=(90, 90, 104), anchor="lm"); d.text((110, 540), "PARA: MATEO", font=font(PB, 40), fill=(130, 130, 144), anchor="lm")
    d.rounded_rectangle((110, 600, 970, 1210), 20, outline=(240, 130, 50), width=10); d.text((140, 640), "FIRMA:", font=font(PB, 44), fill=(240, 130, 50), anchor="lm"); d.line((180, LY + LK, 900, LY + LK), fill=(170, 176, 190), width=6)
    for i in range(3): d.line((110, 1290 + i * 90, 970 - i * 140, 1290 + i * 90), fill=(214, 218, 228), width=10)
    return im
def tabla(): return _tabla().copy()
TINTA = (40, 60, 150)
def p_palo(u): return (LX, LY - LK + 2 * LK * clamp(u))
def p_panza(u): a = -math.pi / 2 + math.pi * clamp(u); return (LX + .9 * LK * math.cos(a), LY - LK / 2 + LK / 2 * math.sin(a))
def p_pata(u): return (LX + .9 * LK * clamp(u), LY + LK * clamp(u))
def p_malo(u, x0=LX): u = clamp(u); return (x0 + 30 * math.sin(u * 13) + 40 * u, LY + LK - 1.7 * LK * u)
def erre(c, palo=0.0, panza=0.0, pata=0.0, malo=0.0, x0=LX, wd=22):
    d = ImageDraw.Draw(c)
    if malo > 0: d.line([p_malo(malo * i / 30, x0) for i in range(31)], fill=(150, 150, 164), width=wd - 6, joint="curve")
    if palo > 0: d.line((p_palo(0), p_palo(palo)), fill=TINTA, width=wd)
    if panza > 0: d.line([p_panza(panza * i / 24) for i in range(25)], fill=TINTA, width=wd, joint="curve")
    if pata > 0: d.line((p_pata(0), p_pata(pata)), fill=TINTA, width=wd)
def flecha(c, x, y, L, abajo=True, col=None, T=0.0):
    d = ImageDraw.Draw(c); col = col or VERDE_N; sg = 1 if abajo else -1; y0 = y + sg * 12 * math.sin(T * 8); y1 = y0 + sg * L
    d.line((x, y0, x, y1), fill=OL, width=40); d.line((x, y0, x, y1), fill=col, width=24); d.polygon([(x - 54, y1 - sg * 10), (x + 54, y1 - sg * 10), (x, y1 + sg * 62)], fill=col, outline=OL)
def lluvia(c, T, n=14, seed=3, x0=80, x1=1000, y0=420, y1=1300, col=(110, 180, 240)):
    d = ImageDraw.Draw(c); r = random.Random(seed)
    for i in range(n):
        x = r.randint(x0, x1); ph = r.random(); u = (T * (.5 + .3 * r.random()) + ph) % 1; y = y0 + (y1 - y0) * u; q = r.choice((16, 20, 26)); d.polygon([(x, y - q * 2), (x - q, y), (x + q, y)], fill=col); d.ellipse((x - q, y - q, x + q, y + q), fill=col); d.ellipse((x - q * .5, y - q * .5, x - q * .1, y - q * .1), fill=(236, 248, 255))

from PIL import ImageChops
def _estrella(d, x, y, r, col, rot=0.0): d.polygon([(x + r * (1 if j % 2 == 0 else .44) * math.sin(rot + j * math.pi / 5), y - r * (1 if j % 2 == 0 else .44) * math.cos(rot + j * math.pi / 5)) for j in range(10)], fill=col)
def marca(c, tip, T, s=.9, tiembla=0.0): pinza(c, (tip[0] - TIPV[0] * s, tip[1] - TIPV[1] * s), s, T, ang=ANG_FIN, tiembla=tiembla, Ll=560, col_l=MARC)
def corazon(c, x, y, r, col=(236, 60, 90)):
    if r <= 2: return
    d = ImageDraw.Draw(c); d.ellipse((x - r, y - r * .9, x, y + r * .1), fill=col); d.ellipse((x, y - r * .9, x + r, y + r * .1), fill=col); d.polygon([(x - r * .96, y - r * .2), (x + r * .96, y - r * .2), (x, y + r * .95)], fill=col)
    d.ellipse((x - r * .62, y - r * .6, x - r * .3, y - r * .3), fill=(255, 190, 200))
def dedo_nino(c, tip, T, s=1.0):
    """El dedito de Mateo (entra desde abajo a la izquierda, manga roja del suéter), sin contornos negros."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x, y = tip; P, PS = (250, 214, 180), (226, 178, 146)
    d.line((x - 620 * s, y + 560 * s, x - 330 * s, y + 290 * s), fill=(176, 30, 44), width=int(200 * s)); d.line((x - 620 * s, y + 550 * s, x - 330 * s, y + 280 * s), fill=(214, 40, 60), width=int(180 * s)); d.line((x - 330 * s, y + 282 * s, x - 300 * s, y + 256 * s), fill=(250, 244, 230), width=int(204 * s))
    _cap(d, (x - 300 * s, y + 250 * s), (x - 210 * s, y + 170 * s), 190 * s, PS); _cap(d, (x - 296 * s, y + 242 * s), (x - 208 * s, y + 164 * s), 178 * s, P)
    for kx, ky in ((-250, 110), (-290, 150)): _dedo(d, [(x + kx * s, y + ky * s), (x + (kx + 40) * s, y + (ky - 44) * s), (x + (kx + 14) * s, y + (ky - 6) * s)], 60 * s, 54 * s, P, PS, una=False)
    _dedo(d, [(x - 190 * s, y + 126 * s), (x - 100 * s, y + 64 * s), (x - 34 * s, y + 20 * s), (x, y)], 66 * s, 52 * s, P, PS); c.alpha_composite(lay)
# ================================================================ «MAESTRO MATEO» · DÍA 4 (249) — «El sobre»: la plaza al anochecer, el buzón real de los Reyes y el paje que viene a cerrarlo.
# Mateo quiere su nombre en su carta; papá hace una eme con una sola joroba (una ene); truco: «la eme es el camello de los Reyes: tiene dos jorobas».
SABE = "AÁ"; NUEVA = "M"; _BARRAS.clear()
TINTA9 = (34, 58, 150); PLUMA = (212, 44, 60); VERDE_B, VERDE_BD = (38, 142, 98), (26, 108, 74); ARENA, ARENA_D = (238, 198, 130), (208, 162, 98)
# ---------------------------------------------------------------- la pluma (bolígrafo rojo con capuchón dorado): se cuela en lapiz() por el color
_lapiz_prev = lapiz
@lru_cache(4)
def _pluma_img(L, w):
    L, w = int(L), int(w * 1.05); im = Image.new("RGBA", (L, w + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y0, y1 = 4, w + 4; m = (y0 + y1) / 2
    d.polygon([(0, m), (w * .9, m - w * .2), (w * .9, m + w * .2)], fill=(60, 60, 76)); d.polygon([(w * .8, m - w * .24), (w * .8, m + w * .24), (w * 1.7, y1 - 2), (w * 1.7, y0 + 2)], fill=(250, 206, 96))
    d.rounded_rectangle((w * 1.6, y0, L - w * .5, y1), int(w * .34), fill=PLUMA); d.rectangle((w * 1.8, y0 + w * .64, L - w * .9, y1 - 2), fill=(170, 30, 46)); d.rectangle((w * 1.8, y0 + w * .14, L - w * 1.2, y0 + w * .26), fill=(255, 150, 150))
    for i in range(3): x = L - w * (2.4 + i * .5); d.rectangle((x, y0, x + w * .2, y1), fill=(250, 250, 250))
    d.rounded_rectangle((L - w * 1.5, y0 - 1, L, y1 + 1), int(w * .4), fill=(250, 206, 96)); d.ellipse((L - w * .9, m - w * .2, L - w * .5, m + w * .2), fill=(255, 240, 180)); return im
def lapiz(c, piv, ang, L=620, w=46, pv=0.0, col=(250, 196, 40)):
    if col != PLUMA: return _lapiz_prev(c, piv, ang, L, w, pv, col)
    im = _pluma_img(L, w); S_ = int(L * 2 + 40); lay = Image.new("RGBA", (S_, S_), (0, 0, 0, 0)); lay.paste(im, (int(S_ / 2 - pv), int(S_ / 2 - im.height / 2)))
    lay = lay.rotate(180 - ang, resample=Image.BICUBIC); c.alpha_composite(lay, (int(piv[0] - S_ / 2), int(piv[1] - S_ / 2)))
def firma(c, tip, T, s=.9, tiembla=0.0): pinza(c, (tip[0] - TIPV[0] * s, tip[1] - TIPV[1] * s), s, T, ang=ANG_FIN, tiembla=tiembla, Ll=560, col_l=PLUMA)
# ---------------------------------------------------------------- la plaza al anochecer: cielo de azul a durazno, estrella de Reyes, casas con ventanas encendidas, foquitos y adoquines
@lru_cache(6)
def _plaza(blur):
    im = Image.new("RGBA", (W, H), (60, 70, 150, 255)); d = ImageDraw.Draw(im); r = random.Random(249)
    for y in range(0, 1000, 4): t = y / 1000; d.rectangle((0, y, W, y + 4), fill=(int(58 + 190 * t ** 1.6), int(66 + 110 * t ** 1.5), int(150 - 10 * t)))
    for i in range(26): x, y = r.randint(20, 1060), r.randint(330, 760); q_ = r.choice((3, 4, 5)); d.ellipse((x - q_, y - q_, x + q_, y + q_), fill=(255, 246, 210))
    _estrella(d, 250, 520, 74, (255, 236, 150)); _estrella(d, 250, 520, 40, (255, 252, 226)); d.polygon([(250, 520), (20, 640), (60, 600)], fill=(255, 236, 150))
    for x, h, w, col in ((-20, 520, 250, (112, 86, 150)), (220, 400, 210, (140, 96, 150)), (424, 470, 200, (98, 84, 156)), (616, 380, 220, (150, 104, 146)), (830, 540, 270, (106, 84, 152))):
        d.rectangle((x, 1150 - h, x + w, 1160), fill=col); d.polygon([(x - 10, 1150 - h), (x + w / 2, 1150 - h - 70), (x + w + 10, 1150 - h)], fill=tuple(int(v * .82) for v in col))
        for i in range(int(w // 74)):
            for j in range(int(h // 130)):
                on = r.random() < .72; wx, wy = x + 26 + i * 74, 1150 - h + 50 + j * 124; d.rounded_rectangle((wx, wy, wx + 44, wy + 70), 8, fill=(255, 222, 130) if on else tuple(int(v * .7) for v in col))
    for y0_, sag in ((930, 60), (1010, 44)):
        pts = [(x, y0_ + sag * math.sin(math.pi * x / W)) for x in range(0, W + 1, 30)]; d.line(pts, fill=(60, 50, 90), width=5)
        for i, (x, y) in enumerate(pts[1:-1:2]): d.ellipse((x - 15, y + 2, x + 15, y + 36), fill=((255, 214, 96), (240, 96, 110), (110, 210, 170), (140, 170, 255))[i % 4])
    d.rectangle((0, 1150, W, H), fill=(196, 172, 170)); d.rectangle((0, 1150, W, 1172), fill=(150, 126, 140))
    for j, y in enumerate(range(1180, H, 86)):
        d.line((0, y, W, y), fill=(170, 146, 152), width=5)
        for x in range(-90 if j % 2 else 0, W, 180): d.line((x, y, x, y + 86), fill=(170, 146, 152), width=5)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((140, 1040, 940, 1400), fill=(255, 226, 150, 60)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(70)))
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
def plaza(blur=0): return _plaza(blur).copy()
# ---------------------------------------------------------------- el buzón real (rojo y oro, con corona) y el candado
def candado(c, cx, cy, s, rot=0.0):
    S_ = int(360 * s) + 20; lay = Image.new("RGBA", (S_, S_), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); o = S_ / 2; e = max(3, int(8 * s))
    d.arc((o - 78 * s, o - 150 * s, o + 78 * s, o + 30 * s), 180, 360, fill=OL, width=int(46 * s)); d.arc((o - 70 * s, o - 142 * s, o + 70 * s, o + 22 * s), 180, 360, fill=(190, 196, 210), width=int(30 * s))
    d.line((o - 62 * s, o - 60 * s, o - 62 * s, o - 20 * s), fill=(190, 196, 210), width=int(30 * s)); d.line((o + 62 * s, o - 60 * s, o + 62 * s, o - 20 * s), fill=(190, 196, 210), width=int(30 * s))
    d.rounded_rectangle((o - 120 * s, o - 30 * s, o + 120 * s, o + 150 * s), int(30 * s), fill=(250, 200, 70), outline=OL, width=e); d.rounded_rectangle((o - 120 * s, o + 90 * s, o + 120 * s, o + 150 * s), int(30 * s), fill=(226, 166, 44)); d.rounded_rectangle((o - 120 * s, o - 30 * s, o + 120 * s, o + 150 * s), int(30 * s), outline=OL, width=e)
    d.ellipse((o - 24 * s, o + 26 * s, o + 24 * s, o + 74 * s), fill=OL); d.polygon([(o - 12 * s, o + 60 * s), (o + 12 * s, o + 60 * s), (o + 18 * s, o + 116 * s), (o - 18 * s, o + 116 * s)], fill=OL)
    if rot: lay = lay.rotate(rot, resample=Image.BICUBIC)
    c.alpha_composite(lay, (int(cx - S_ / 2), int(cy - S_ / 2)))
def buzon(c, cx, cy, s, T=0.0, cerrado=0.0):
    """cx, cy = centro de la ranura."""
    d = ImageDraw.Draw(c); e = max(4, int(9 * s)); q = lambda x, y: (cx + x * s, cy + y * s)
    d.rounded_rectangle((*q(-210, 560), *q(210, 640)), int(20 * s), fill=(150, 28, 40), outline=OL, width=e)
    d.rounded_rectangle((*q(-180, -150), *q(180, 590)), int(40 * s), fill=ROJO_N, outline=OL, width=e); d.rectangle((*q(-180, 420), *q(180, 470)), fill=(250, 200, 70), outline=OL, width=max(3, int(5 * s)))
    d.pieslice((*q(-200, -330), *q(200, -10)), 180, 360, fill=(224, 60, 66), outline=OL, width=e); d.rounded_rectangle((*q(-214, -190), *q(214, -130)), int(24 * s), fill=(250, 200, 70), outline=OL, width=e)
    pts = [q(-90, -330), q(-104, -420), q(-50, -370), q(0, -450), q(50, -370), q(104, -420), q(90, -330)]; d.polygon(pts, fill=(250, 200, 70), outline=OL); d.line(pts + [pts[0]], fill=OL, width=max(3, int(6 * s)), joint="curve")
    for px, py, col in ((-104, -420, (240, 90, 110)), (0, -450, (110, 200, 240)), (104, -420, (120, 214, 150))): d.ellipse((*q(px - 16, py - 16), *q(px + 16, py + 16)), fill=col, outline=OL, width=max(2, int(4 * s)))
    d.rounded_rectangle((*q(-140, -46), *q(140, 46)), int(18 * s), fill=(250, 200, 70), outline=OL, width=e); d.rounded_rectangle((*q(-112, -18), *q(112, 18)), int(10 * s), fill=(30, 20, 40))
    d.rounded_rectangle((*q(-140, 110), *q(140, 330)), int(16 * s), fill=(255, 250, 236), outline=OL, width=max(3, int(6 * s)))
    d.text(q(0, 170), "BUZÓN", font=font(F_ANTON, int(70 * s)), fill=ROJO_N, anchor="mm"); d.text(q(0, 244), "REAL", font=font(F_ANTON, int(70 * s)), fill=R_MOR, anchor="mm"); _estrella(d, cx, cy + 300 * s, 20 * s, (250, 200, 70))
    if cerrado > 0: candado(c, cx, cy + 30 * s, .7 * s * cerrado)
# ---------------------------------------------------------------- el paje real (turbante morado con pluma, túnica turquesa y capa): viene con el candado
PJE, PJE_S = (206, 150, 108), (176, 120, 84)
def paje(c, cx, cy, s, T, con_candado=True, senala=False):
    """cx, cy = centro de la cabeza. Camina (rebote y piernas alternas)."""
    d = ImageDraw.Draw(c); e = max(3, int(8 * s)); q = lambda x, y: (cx + x * s, cy + y * s); ph = math.sin(T * 8)
    d.polygon([q(-170, 210), q(-250, 640), q(250, 640), q(170, 210)], fill=(110, 50, 150), outline=OL); d.line([q(-170, 210), q(-250, 640), q(250, 640), q(170, 210)], fill=OL, width=e, joint="curve")
    for sg in (-1, 1):
        fx = sg * 70 + sg * ph * 22; d.line((q(sg * 70, 560), q(fx, 720)), fill=OL, width=int(84 * s)); d.line((q(sg * 70, 560), q(fx, 714)), fill=(250, 244, 230), width=int(68 * s)); d.polygon([q(fx - 60, 760), q(fx + 60, 760), q(fx + 96, 716), q(fx - 60, 706)], fill=(250, 200, 70), outline=OL)
    d.rounded_rectangle((*q(-180, 190), *q(180, 590)), int(70 * s), fill=(34, 150, 156), outline=OL, width=e); d.rectangle((*q(-30, 196), *q(30, 584)), fill=(250, 200, 70)); d.rounded_rectangle((*q(-180, 440), *q(180, 500)), int(14 * s), fill=(250, 200, 70), outline=OL, width=max(2, int(5 * s)))
    if senala: d.line((q(-160, 270), q(-330, 170)), fill=OL, width=int(80 * s)); d.line((q(-160, 270), q(-326, 172)), fill=(34, 150, 156), width=int(64 * s)); d.ellipse((*q(-386, 124), *q(-300, 210)), fill=PJE, outline=OL, width=e)
    d.rectangle((*q(-40, 150), *q(40, 214)), fill=PJE_S, outline=OL, width=e); d.ellipse((*q(-170, -180), *q(170, 180)), fill=PJE, outline=OL, width=e)
    d.ellipse((*q(-200, -300), *q(200, -40)), fill=(124, 60, 176), outline=OL, width=e); d.arc((*q(-200, -300), *q(200, -40)), 200, 340, fill=(150, 90, 200), width=int(16 * s)); d.ellipse((*q(-150, -360), *q(110, -180)), fill=(140, 76, 192), outline=OL, width=e)
    d.polygon([q(60, -330), q(150, -520), q(190, -420), q(110, -300)], fill=(60, 200, 190), outline=OL); d.ellipse((*q(-34, -196), *q(34, -128)), fill=(250, 200, 70), outline=OL, width=max(2, int(5 * s))); d.ellipse((*q(-14, -176), *q(14, -148)), fill=(240, 90, 110))
    for sg in (-1, 1):
        d.ellipse((*q(sg * 66 - 22, 4), *q(sg * 66 + 22, 52)), fill=OL); d.ellipse((*q(sg * 66 - 10, 10), *q(sg * 66 + 2, 24)), fill=(255, 255, 255)); d.line((q(sg * 104, -24), q(sg * 36, -34)), fill=OL, width=int(12 * s)); d.ellipse((*q(sg * 108 - 26, 60), *q(sg * 108 + 26, 96)), fill=(226, 130, 110))
    d.arc((*q(-34, 76), *q(34, 122)), 20, 160, fill=OL, width=int(10 * s))
    if con_candado:
        candado(c, cx + 20 * s, cy + 390 * s + 8 * s * ph, .78 * s, rot=6 * ph); d = ImageDraw.Draw(c)
        for sg in (-1, 1): d.ellipse((cx + 20 * s + sg * 112 * s - 40 * s, cy + 400 * s - 40 * s, cx + 20 * s + sg * 112 * s + 40 * s, cy + 400 * s + 40 * s), fill=PJE, outline=OL, width=e)
T_VIENE0 = 0.0; T_VIENE1 = 1.0
def viene(c, T):
    """El aviso que no se va: el paje cada vez más cerca del buzón (arriba a la derecha, bajo la barra)."""
    if T < T_VIENE0: return
    u = clamp((T - T_VIENE0) / (T_VIENE1 - T_VIENE0)); k = pop(T, T_VIENE0, .25); R_ = 104 * min(1, k)
    if R_ < 4: return
    S_ = 260; lay = Image.new("RGBA", (S_, S_), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); d.rectangle((0, 0, S_, S_), fill=(120, 110, 190)); d.rectangle((0, 0, S_, 90), fill=(84, 84, 168)); d.rectangle((0, 168, S_, S_), fill=(196, 172, 170))
    buzon(lay, 190, 118, .15); s = .1 + .1 * u; paje(lay, 40 + 96 * u, 176 - 640 * s, s, T, con_candado=True)
    m = Image.new("L", (S_, S_), 0); ImageDraw.Draw(m).ellipse((26, 26, 234, 234), fill=255); lay.putalpha(m); d = ImageDraw.Draw(lay); urg = u > .7
    d.ellipse((22, 22, 238, 238), outline=ROJO_N if (urg and int(T * 6) % 2 == 0) else CREMA, width=12); d.ellipse((16, 16, 244, 244), outline=OL, width=6)
    lay = lay.resize((int(S_ * R_ / 104 * .8), int(S_ * R_ / 104 * .8)), Image.LANCZOS); c.alpha_composite(lay, (int(900 - lay.width / 2), int(470 - lay.height / 2)))
# ---------------------------------------------------------------- el sobre: de cerca (donde se escribe) y en pequeño
SOB, SOB_D = (255, 250, 236), (236, 224, 200)
def _sello(d, x0, y0, x1, y1):
    d.rectangle((x0, y0, x1, y1), fill=(255, 255, 255), outline=(170, 160, 150), width=4); d.rectangle((x0 + 10, y0 + 10, x1 - 10, y1 - 10), fill=R_MOR); cx_, cy_ = (x0 + x1) / 2, (y0 + y1) / 2; rr = (x1 - x0) * .2
    pts = [(cx_ - rr * 1.5, cy_ + rr), (cx_ - rr * 1.7, cy_ - rr * .7), (cx_ - rr * .8, cy_), (cx_, cy_ - rr * 1.3), (cx_ + rr * .8, cy_), (cx_ + rr * 1.7, cy_ - rr * .7), (cx_ + rr * 1.5, cy_ + rr)]; d.polygon(pts, fill=(250, 200, 70))
@lru_cache(2)
def _sobre2():
    im = _plaza(18).copy(); o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(o).rectangle((0, 0, W, H), fill=(40, 36, 90, 120)); im.alpha_composite(o)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((70, 500, 1050, 1380), 30, fill=(20, 16, 50, 150)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26))); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 40, 450, 1040, 1330; d.rounded_rectangle((x0, y0, x1, y1), 22, fill=SOB, outline=OL, width=12)
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle((x0 + 12, y0 + 12, x1 - 12, y1 - 12), 12, fill=255); m2 = Image.new("L", (W, H), 0); ImageDraw.Draw(m2).rectangle((x0 + 44, y0 + 44, x1 - 44, y1 - 44), fill=255)
    z = Image.new("RGBA", (W, H), (0, 0, 0, 0)); zd = ImageDraw.Draw(z)
    for i, x in enumerate(range(-1400, W + 200, 60)): zd.polygon([(x, y0), (x + 30, y0), (x + 30 + (y1 - y0), y1), (x + (y1 - y0), y1)], fill=((214, 44, 60, 255), (36, 132, 92, 255))[i % 2])
    z.putalpha(ImageChops.multiply(z.getchannel("A"), ImageChops.subtract(m, m2))); im.alpha_composite(z); d = ImageDraw.Draw(im)
    d.text((110, 560), "PARA: LOS REYES MAGOS", font=font(F_ANTON, 50), fill=(120, 110, 130), anchor="lm"); d.line((110, 606, 700, 606), fill=SOB_D, width=6)
    _sello(d, 800, 600, 950, 770); d.text((112, 1010), "DE:", font=font(PB, 60), fill=R_MOR, anchor="lm"); d.line((250, YB + 34, 960, YB + 34), fill=(190, 180, 170), width=7)
    return im
def sobre2(): return _sobre2().copy()
def sobre_mini(c, cx, cy, s, rot=0.0, letra=0):
    """El sobre en pequeño (cx, cy = centro). letra: 0 sin nombre · 1 con la M."""
    Wd, Hd = int(640 * s), int(420 * s); lay = Image.new("RGBA", (Wd + 20, Hd + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); e = max(3, int(8 * s)); q = lambda x, y: (10 + Wd / 2 + x * s, 10 + Hd / 2 + y * s)
    d.rounded_rectangle((*q(-310, -200), *q(310, 200)), int(16 * s), fill=SOB, outline=OL, width=e)
    for i in range(-300, 300, 50):
        col = ((214, 44, 60), (36, 132, 92))[(i // 50) % 2]
        for yy in (-196, 176): d.polygon([q(i, yy), q(i + 26, yy), q(i + 40, yy + 20), q(i + 14, yy + 20)], fill=col)
    d.rounded_rectangle((*q(-310, -200), *q(310, 200)), int(16 * s), outline=OL, width=e); _sello(d, *q(170, -150), *q(270, -40))
    d.line((q(-250, -110), q(60, -110)), fill=(170, 160, 170), width=max(2, int(9 * s))); d.line((q(-250, -70), q(-20, -70)), fill=(200, 190, 196), width=max(2, int(7 * s)))
    d.text(q(-250, 70), "DE:", font=font(PB, int(48 * s)), fill=R_MOR, anchor="lm"); d.line((q(-140, 110), q(240, 110)), fill=(190, 180, 170), width=max(2, int(6 * s)))
    if letra: eme_txt(d, q(-70, 58)[0], q(0, 58)[1], 150 * s)
    if rot: lay = lay.rotate(rot, resample=Image.BICUBIC, expand=True)
    c.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))
def eme_txt(d, cx, cy, h, col=TINTA9):
    """Una eme pequeñita de dos jorobas, dibujada (no tipografía), centrada en (cx, cy) y de alto h."""
    r_ = h * .28; w_ = max(3, int(h * .12)); x0 = cx - 2 * r_; yb = cy + h / 2; yt = cy - h / 2
    d.line((x0, yb, x0, yt + r_), fill=col, width=w_)
    for k in (0, 1):
        d.arc((x0 + 2 * r_ * k, yt, x0 + 2 * r_ * (k + 1), yt + 2 * r_), 180, 360, fill=col, width=w_); d.line((x0 + 2 * r_ * (k + 1), yt + r_, x0 + 2 * r_ * (k + 1), yb), fill=col, width=w_)
# ---------------------------------------------------------------- la eme sobre el sobre: un palo que sube y jorobas (arco + bajada). 1 joroba = ene · 2 = eme · 3 = la recaída
X0, YB, YT, RR = 300, 1100, 770, 95
YA = YT + RR                                                                   # donde nacen los arcos
def p_seg(i, u):
    """Punto del tramo i (0 = palo que sube; 1, 3, 5 = arcos; 2, 4, 6 = bajadas) en u∈[0,1]."""
    u = clamp(u)
    if i == 0: return (X0, YB - (YB - YA) * u)
    k = (i - 1) // 2
    if i % 2 == 1: a = math.pi * (1 - u); cx_ = X0 + RR * (2 * k + 1); return (cx_ + RR * math.cos(a), YA - RR * math.sin(a))
    return (X0 + 2 * RR * (k + 1), YA + (YB - YA) * u)
def eme(c, us, col=None, wd=30, alpha=255):
    """us = avance de cada tramo. Trazo de pluma, con puntas redondas. Devuelve la punta."""
    col = (col or TINTA9) + (alpha,); o = Image.new("RGBA", c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); tip = p_seg(0, 0)
    for i, u in enumerate(us):
        if u <= 0: continue
        n = 2 if i % 2 == 0 else 26; pts = [p_seg(i, u * j / n) for j in range(n + 1)]; d.line(pts, fill=col, width=wd, joint="curve")
        for p in (pts[0], pts[-1]): d.ellipse((p[0] - wd / 2, p[1] - wd / 2, p[0] + wd / 2, p[1] + wd / 2), fill=col)
        tip = pts[-1]
    c.alpha_composite(o); return tip
def avance(v, n):
    """v∈[0,n] repartido en n tramos seguidos."""
    return [clamp(v - i) for i in range(n)]
def fantasma(c, k, T=0.0):
    """La joroba que falta: punteada, con su signo de pregunta."""
    if k <= 0: return
    o = Image.new("RGBA", c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); a = int(255 * clamp(k)); col = ROJO_N + (a,)
    for i in (3, 4):
        n = 12
        for j in range(n):
            if j % 2 == 0: d.line((p_seg(i, j / n), p_seg(i, (j + 1) / n)), fill=col, width=14)
    c.alpha_composite(o); d = ImageDraw.Draw(c); kk = min(1, k); R_ = 78 * kk * (1 + .06 * math.sin(T * 10)); x, y = X0 + 3 * RR, YA + 120
    d.ellipse((x - R_, y - R_, x + R_, y + R_), fill=ROJO_N, outline=CREMA, width=int(10 * kk)); d.text((x, y - 4), "?", font=font(F_ANTON, int(110 * kk)), fill=CREMA, anchor="mm")
def camello(c, k=1.0, T=0.0, nums=(0, 0), guia=True, pulso=0.0):
    """La guía de Mateo: el camello de los Reyes. Sus dos jorobas son los dos arcos de la eme y sus patas, los palos."""
    if k <= 0: return
    o = Image.new("RGBA", c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); x1 = X0 + 4 * RR
    for x in (X0, X0 + 2 * RR, x1): d.rounded_rectangle((x - 30, YB - 250, x + 30, YB), 24, fill=ARENA_D); d.rounded_rectangle((x - 34, YB - 26, x + 34, YB + 4), 12, fill=(150, 110, 70))
    d.line((x1 - 10, YA + 60, x1 + 150, YT - 50), fill=ARENA, width=84); d.ellipse((x1 + 80, YT - 130, x1 + 270, YT + 10), fill=ARENA); d.ellipse((x1 + 200, YT - 84, x1 + 290, YT + 6), fill=ARENA_D)
    d.ellipse((x1 + 96, YT - 160, x1 + 136, YT - 100), fill=ARENA_D); d.ellipse((x1 + 150, YT - 100, x1 + 178, YT - 70), fill=OL); d.ellipse((x1 + 156, YT - 96, x1 + 166, YT - 86), fill=(255, 255, 255)); d.arc((x1 + 190, YT - 60, x1 + 262, YT - 10), 20, 150, fill=OL, width=7)
    pts = [(x1 + 110, YT - 150), (x1 + 100, YT - 214), (x1 + 136, YT - 180), (x1 + 166, YT - 226), (x1 + 196, YT - 180), (x1 + 232, YT - 214), (x1 + 222, YT - 150)]; d.polygon(pts, fill=(250, 200, 70), outline=OL)
    d.rounded_rectangle((X0 - 36, YA - 6, x1 + 36, YB - 190), 90, fill=ARENA); d.line((X0 - 30, YA + 60, X0 - 84, YA + 150), fill=ARENA_D, width=22)
    for kk in (0, 1):
        g = 1 + .1 * pulso * math.sin(T * 10 + kk * 2); cx_ = X0 + RR * (2 * kk + 1); R_ = (RR + 6) * g; d.pieslice((cx_ - R_, YA - R_, cx_ + R_, YA + R_), 180, 360, fill=ARENA); d.arc((cx_ - R_ * .6, YA - R_ * .72, cx_ + R_ * .2, YA + R_ * .1), 190, 280, fill=(255, 226, 170), width=12)
    d.rounded_rectangle((X0 + RR * .9, YA + 2, X0 + RR * 3.1, YA + 104), 20, fill=R_MOR); d.rectangle((X0 + RR * .9, YA + 84, X0 + RR * 3.1, YA + 104), fill=(250, 200, 70))
    for i in range(5): _estrella(d, X0 + RR * (1.2 + i * .4), YA + 44, 15, (250, 200, 70))
    if k < 1: o.putalpha(o.getchannel("A").point(lambda v: int(v * clamp(k))))
    c.alpha_composite(o)
    if guia:
        o = Image.new("RGBA", c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); col = (255, 255, 255, int(235 * clamp(k)))
        for i in range(5):
            n = 8 if i % 2 == 0 else 12
            for j in range(n):
                if j % 2 == 0: d.line((p_seg(i, j / n), p_seg(i, (j + 1) / n)), fill=col, width=12)
        c.alpha_composite(o)
    d = ImageDraw.Draw(c)
    for j in (0, 1):
        if nums[j] > 0: R_ = 50 * nums[j]; x, y = X0 + RR * (2 * j + 1), YT - 70; d.ellipse((x - R_, y - R_, x + R_, y + R_), fill=VERDE_N, outline=OL, width=6); d.text((x, y - 2), str(j + 1), font=font(F_ANTON, int(70 * nums[j])), fill=(255, 255, 255), anchor="mm")
def casillas(c, cx, cy, T, t0, letras="     ", qm=False, s=1.0, hl=()):
    """Las cinco casillas del nombre (M-A-T-E-O) con las letras que papá ya sabe."""
    d = ImageDraw.Draw(c)
    for i in range(5):
        k = pop(T, t0 + i * .13, .2)
        if k <= 0: continue
        x = cx + (i - 2) * 150 * s; w = 64 * s * k; d.rounded_rectangle((x - w, cy - w * 1.2, x + w, cy + w * 1.2), int(16 * s), fill=(255, 252, 244), outline=ORO if i in hl else OL, width=max(4, int((12 if i in hl else 8) * s))); d.line((x - w * .6, cy + w * .86, x + w * .6, cy + w * .86), fill=(170, 176, 190), width=max(3, int(7 * s)))
        if letras[i] == "M": eme_txt(d, x, cy - 8 * s, 100 * s)
        elif letras[i] != " ": d.text((x, cy - 6 * s), letras[i], font=font(F_HAND, int(130 * s)), fill=TINTA9, anchor="mm")
        elif qm: d.text((x, cy - 4 * s + 6 * math.sin(T * 7 + i)), "?", font=font(F_ANTON, int(96 * s * k)), fill=ROJO_N, anchor="mm")
# ---------------------------------------------------------------- la bufanda verde de Mateo con su nombre bordado (puesta, y vista de cerca)
def bufanda(c, hx, hy, s):
    d = ImageDraw.Draw(c); e = max(3, int(8 * s))
    d.rounded_rectangle((hx - 250 * s, hy + 330 * s, hx - 120 * s, hy + 640 * s), int(20 * s), fill=VERDE_B, outline=OL, width=e)
    for i in range(4): x = hx - 240 * s + i * 30 * s; d.line((x, hy + 640 * s, x, hy + 690 * s), fill=OL, width=max(3, int(14 * s))); d.line((x, hy + 640 * s, x, hy + 686 * s), fill=(255, 250, 236), width=max(2, int(8 * s)))
    for y in (400, 560): d.rectangle((hx - 246 * s, hy + y * s, hx - 124 * s, hy + (y + 34) * s), fill=(255, 250, 236))
    d.rounded_rectangle((hx - 230 * s, hy + 226 * s, hx + 230 * s, hy + 346 * s), int(56 * s), fill=VERDE_B, outline=OL, width=e); d.rounded_rectangle((hx - 190 * s, hy + 300 * s, hx + 190 * s, hy + 322 * s), int(10 * s), fill=VERDE_BD)
    d.text((hx + 20 * s, hy + 270 * s), "MATEO", font=font(F_ANTON, int(58 * s)), fill=(255, 250, 236), anchor="mm")
def mateo(c, kind, hx, hy, s, T, lid=None): nav(c, kind, hx, hy, s, T, lid); bufanda(c, hx, hy, s)
def _mx(i, sz=220, cx=540): f = font(F_ANTON, sz); tot = f.getlength("MATEO") + 4 * 22; x = cx - tot / 2; return x + sum(f.getlength("MATEO"[j]) + 22 for j in range(i)) + f.getlength("MATEO"[i]) / 2
@lru_cache(2)
def _bufanda_cerca():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = random.Random(5)
    for i in range(16): x = 40 + i * 66; d.line((x, 1150, x + r.randint(-10, 10), 1290), fill=OL, width=30); d.line((x, 1150, x + r.randint(-6, 6), 1284), fill=(255, 250, 236), width=18)
    d.rounded_rectangle((-80, 620, 1160, 1170), 40, fill=VERDE_B, outline=OL, width=14)
    for x in range(-60, 1160, 34): d.line((x, 640, x, 1150), fill=VERDE_BD, width=5)
    for y in (668, 1066): d.rectangle((-80, y, 1160, y + 50), fill=(255, 250, 236)); d.line((-80, y, 1160, y), fill=OL, width=6); d.line((-80, y + 50, 1160, y + 50), fill=OL, width=6)
    f = font(F_ANTON, 220)
    for i, ch in enumerate("MATEO"): d.text((_mx(i) + 6, 898), ch, font=f, fill=VERDE_BD, anchor="mm"); d.text((_mx(i), 890), ch, font=f, fill=(255, 250, 236), anchor="mm")
    return im
def bufanda_cerca(c, T, hl=0.0):
    c.alpha_composite(_bufanda_cerca())
    if hl > 0: d = ImageDraw.Draw(c); x = _mx(0); R_ = 150 * hl * (1 + .05 * math.sin(T * 10)); d.ellipse((x - R_, 890 - R_ * 1.1, x + R_, 890 + R_ * 1.1), outline=ORO, width=18)
def burbuja(c, cx, cy, k):
    if k <= 0: return
    d = ImageDraw.Draw(c); w, h = 250 * k, 190 * k; d.ellipse((cx - w, cy - h, cx + w, cy + h), fill=(255, 252, 244), outline=OL, width=9)
    for i, (dx, dy, r_) in enumerate(((-40, 226, 34), (-70, 284, 20))): d.ellipse((cx + dx * k - r_ * k, cy + dy * k - r_ * k, cx + dx * k + r_ * k, cy + dy * k + r_ * k), fill=(255, 252, 244), outline=OL, width=7)
    escuela_ic(c, cx, cy + 10 * k, .62 * k)
# ================================================================ ESCENAS
SC[:] = []
# ---------------------------------------------------------------- L01 · gancho: la pluma ya está haciendo una eme con una sola joroba (segundo 0) → como una ene → no se la borres → mira lo que le pasó hoy a su papá
T_COMO1 = WW("L01", "como"); T_NO1 = WW("L01", "no"); T_MIRA1 = WW("L01", "mira")
@esc(0)
def ene1(T, t0):
    c = sobre2(); v = .9 + 2.1 * clamp(T / max(1.0, T_COMO1 - .35)); p = eme(c, avance(v, 3)); firma(c, p, T, .9, tiembla=.6); c = view(c, 540, 900, 1.12 - .07 * clamp(T / 2))
    return rot_(c, "¿ES UNA M… O UNA N?", T, -1, ROJO_N, CREMA, y=420, sz=74, keep=True)
@esc(T_COMO1 - .12)
def como1(T, t0):
    c = sobre2(); eme(c, avance(3, 3)); fantasma(c, pop(T, t0 + .08, .22), T); c = view(c, 560, 900, 1.06 + .1 * u_(T, t0, 1.2)); return rot_(c, "¿ES UNA M… O UNA N?", T, 0, ROJO_N, CREMA, y=420, sz=74, keep=True)
@esc(T_NO1 - .12)
def borres1(T, t0):
    c = sobre2(); eme(c, avance(3, 3)); u = ease(u_(T, t0, .45)); x = 1300 - 560 * u; y = 930 + 12 * math.sin((T - t0) * 16); d = ImageDraw.Draw(c)
    d.rounded_rectangle((x - 150, y - 100, x + 190, y + 100), 34, fill=(250, 150, 170), outline=OL, width=9); d.rounded_rectangle((x + 10, y - 100, x + 190, y + 100), 20, fill=(90, 150, 230), outline=OL, width=9); d.text((x + 100, y), "GOMA", font=font(F_ANTON, 52), fill=CREMA, anchor="mm")
    k = pop(T, t0 + .28, .22)
    if k > 0: R_ = 210 * k; d.ellipse((x - R_ + 20, y - R_, x + R_ + 20, y + R_), outline=ROJO_N, width=int(34 * k)); d.line((x + 20 - R_ * .7, y - R_ * .7, x + 20 + R_ * .7, y + R_ * .7), fill=ROJO_N, width=int(34 * k))
    c = view(c, 560, 900, 1.04 + .05 * u_(T, t0, 1.2)); return c
@esc(T_MIRA1 - .12)
def mira1(T, t0):
    c = plaza(8); papa_cara(c, 540, 840, 1.4, T, None, "sorpresa"); gotas(c, 540, 420, T, 3); u = ease(u_(T, t0 + .2, .5)); lapiz(c, (80 + 440 * u, 1290), 20, 520, 50, 0, col=PLUMA); c = view(c, 540, 860, 1.03 + .07 * u_(T, t0, 1.6)); return c
# ---------------------------------------------------------------- L02 · «¡Papá, ponle mi nombre a mi carta! ¡Ya van a cerrar el buzón!»
T_YA2 = WW("L02", "ya"); T_VIENE0 = T_YA2 + 1.0
@esc(S("L02") - .12)
def ponle2(T, t0):
    c = plaza(10); b = abs(math.sin((T - t0) * 9)); mateo(c, "feliz", 540, 640 - 22 * b, 1.0, T, "L02"); sobre_mini(c, 540, 1050 - 30 * b, .8, rot=5 * math.sin(T * 5)); chispas(c, 540, 1040, T, t0 + .1, 8, 400, 5); c = view(c, 540, 900, 1.04 + .06 * u_(T, t0, 1.2)); return c
@esc(T_YA2 - .12)
def buzon2(T, t0):
    c = plaza(3); u = u_(T, t0, 1.6); buzon(c, 800, 760, .62, T); paje(c, 330 + 90 * u, 640 + 10 * abs(math.sin(T * 8)), .56, T); k = pop(T, t0 + .3, .25)
    if k > 0: d = ImageDraw.Draw(c); x, y = 340 + 90 * u, 860; d.ellipse((x - 150 * k, y - 150 * k, x + 150 * k, y + 150 * k), outline=ORO, width=14)
    mateo(c, "susto", 170, 1250, .5, T); c = view(c, 560, 920, 1.04 + .1 * u); return c
# ---------------------------------------------------------------- L03 · tu hijo le da la pluma. Ya sabe su secreto… y papá solo se sabe la A
T_YA3 = WW("L03", "ya"); T_Y3 = WW("L03", "y", 1)
@esc(S("L03") - .12)
def pluma3(T, t0):
    c = plaza(10); mateo(c, "feliz", 320, 830, 1.0, T); u = ease(u_(T, t0 + .1, .5)); lapiz(c, (520 + 250 * u, 1230 - 70 * u), 200, 560, 56, 0, col=PLUMA); chispas(c, 800, 1150, T, t0 + .5, 6, 240, 3); viene(c, T); c = view(c, 560, 900, 1.05 + .06 * u_(T, t0, 1.4)); return c
@esc(T_YA3 - .12)
def secreto3(T, t0):
    c = plaza(12); oscuro(c, .12); papa_cara(c, 300, 800, 1.05, T, None, "cansado"); mateo(c, "neutral", 770, 960, .9, T); viene(c, T); c = view(c, 540, 960, 1.05 + .06 * u_(T, t0, 1.6)); return c
@esc(T_Y3 - .12)
def unaletra3(T, t0):
    c = plaza(12); papa_cara(c, 540, 820, 1.4, T, None, "sorpresa"); gotas(c, 540, 400, T, 3); casillas(c, 540, 1165, T, t0 - 2, letras=" A   ", qm=True, s=.72); viene(c, T); c = view(c, 540, 940, 1.03 + .06 * u_(T, t0, 1.4)); return c
# ---------------------------------------------------------------- L04 · papá: «Mejor la echamos así, sin nombre, hijo.»
T_SIN4 = WW("L04", "sin")
@esc(S("L04") - .12)
def asi4(T, t0):
    c = plaza(12); buzon(c, 830, 880, .5, T); papa_cara(c, 330, 820, 1.15, T, "L04", "feliz"); u = ease(u_(T, t0 + .25, .7)); sobre_mini(c, 470 + 300 * u, 1170 - 290 * u, .42 - .1 * u, rot=-10 - 14 * u)
    k = pop(T, T_SIN4 - .05, .22)
    if k > 0: rotulo(c, "¿SIN NOMBRE?", 420, 520, int(70 * k), ROJO_N, CREMA, -3, k=k)
    viene(c, T); c = view(c, 560, 900, 1.04 + .05 * u_(T, t0, 1.2)); return c
# ---------------------------------------------------------------- L05 · «¡No! ¡Mi nombre! Cópialo de mi bufanda.»
T_COPIA5 = WW("L05", "cópialo")
@esc(S("L05") - .12)
def no5(T, t0):
    c = plaza(12); mateo(c, "enojado", 540, 700, 1.15, T, "L05"); viene(c, T); c = view(c, 540, 860, 1.05 + .07 * u_(T, t0, 1)); return c
@esc(T_COPIA5 - .12)
def bufanda5(T, t0):
    c = plaza(14); bufanda_cerca(c, T); dedo_nino(c, (_mx(0) + 20 + 26 * math.sin((T - t0) * 7), 1090), T, 1.1); c = view(c, 540, 900, 1.0 + .07 * u_(T, t0, 1.2)); return c
# ---------------------------------------------------------------- L06 · papá copia la primera: un palo, una curva… y se detiene
T_UN6 = WW("L06", "un"); T_UNA6 = WW("L06", "una"); T_Y6 = WW("L06", "y")
@esc(S("L06") - .12)
def primera6(T, t0):
    c = plaza(14); bufanda_cerca(c, T, hl=pop(T, t0 + .2, .25)); c = view(c, _mx(0) + 60, 900, 1.0 + .22 * ease(u_(T, t0 + .2, 1.0))); return c
def _ene6(T): return [clamp(u_(T, T_UN6 + .05, max(.3, T_UNA6 - T_UN6 - .15))), clamp(u_(T, T_UNA6, max(.3, (T_Y6 - T_UNA6) * .55))), clamp(u_(T, T_UNA6 + (T_Y6 - T_UNA6) * .55, max(.25, (T_Y6 - T_UNA6) * .4)))]
@esc(T_UN6 - .12)
def curva6(T, t0):
    c = sobre2(); p = eme(c, _ene6(T)); firma(c, p, T, .9, tiembla=.8 + 1.4 * clamp((T - T_Y6) * 3)); viene(c, T); c = view(c, 520, 900, 1.06 + .06 * u_(T, t0, 2)); return c
@esc(T_Y6 - .1)
def detiene6(T, t0):
    c = sobre2(); p = eme(c, avance(3, 3)); firma(c, (p[0] + 60 + 5 * math.sin(T * 38), p[1] - 70 + 4 * math.sin(T * 31)), T, .9, tiembla=2.2); viene(c, T); c = view(c, 560, 940, 1.14 + .06 * u_(T, t0, 1.2)); return c
# ---------------------------------------------------------------- L07 · «¡Esa es una ene, papá! ¡Mi nombre empieza con eme!»
T_ENE7 = WW("L07", "ene"); T_MI7 = WW("L07", "mi")
@esc(S("L07") - .12)
def ene7(T, t0):
    c = sobre2(); eme(c, avance(3, 3)); tache(c, X0 + RR, 940, .95 * pop(T, T_ENE7 - .1, .22), 190); viene(c, T); c = view(c, 520, 900, 1.1 - .05 * u_(T, t0, 1)); return c
@esc(T_MI7 - .12)
def eme7(T, t0):
    c = plaza(12); mateo(c, "enojado", 540, 700, 1.15, T, "L07"); viene(c, T); c = view(c, 540, 860, 1.04 + .07 * u_(T, t0, 1.2)); return c
# ---------------------------------------------------------------- L08 · «¡Yo te enseño! La eme es el camello de los Reyes: tiene dos jorobas.»
T_LA8 = WW("L08", "la"); T_TIENE8 = WW("L08", "tiene"); T_DOS8 = WW("L08", "dos")
@esc(S("L08") - .12)
def enseno8(T, t0):
    c = plaza(12); mateo(c, "feliz", 540, 700, 1.15, T, "L08"); chispas(c, 540, 560, T, t0 + .1, 9, 440, 4); k = pop(T, t0 + .1, .28)
    if k > 0: rotulo(c, "CLASE Nº 4", 300, 392, int(76 * k), R_MOR, R_ORO_C, -3, k=k)
    c = view(c, 540, 860, 1.03 + .06 * u_(T, t0, 1.2)); return c
@esc(T_LA8 - .12)
def camello8(T, t0):
    c = sobre2(); eme(c, avance(3, 3), alpha=46); camello(c, clamp(u_(T, t0 + .25, .45)), T); u = clamp(u_(T, t0 + .55, max(.8, T_TIENE8 - t0 - .6))) * 4; i = min(4, 1 + int(u)); dedo_nino(c, p_seg(i, u - (i - 1)), T, 1.0); viene(c, T); c = view(c, 600, 880, 1.02 + .05 * u_(T, t0, 2)); return c
@esc(T_TIENE8 - .12)
def jorobas8(T, t0):
    c = sobre2(); camello(c, 1, T, nums=(pop(T, T_DOS8 - .25, .2), pop(T, T_DOS8 + .05, .2)), pulso=1.0); chispas(c, X0 + 2 * RR, YT - 40, T, T_DOS8 - .05, 7, 300, 6); viene(c, T); c = view(c, 560, 860, 1.06 + .1 * ease(u_(T, t0, 1.4))); return c
# ---------------------------------------------------------------- L09 · el paje ya trae el candado. Papá hace una joroba, hace otra… y se le escapa una más
T_PAPA9 = WW("L09", "papá"); T_UNA9 = WW("L09", "una"); T_OTRA9 = WW("L09", "otra"); T_ESC9 = WW("L09", "escapa"); T_MAS9 = WW("L09", "más")
@esc(S("L09") - .12)
def candado9(T, t0):
    c = plaza(4); u = u_(T, t0, 1.6); buzon(c, 860, 820, .6, T); paje(c, 330 + 110 * u, 600 + 40 * u + 10 * abs(math.sin(T * 8)), .74 + .1 * u, T); c = view(c, 540, 940, 1.03 + .09 * u); return c
def _tres(T):
    """Lo que papá lleva trazado en la recaída: palo, una joroba, otra… y la que sobra."""
    a = clamp(u_(T, T_PAPA9 + .05, max(.25, T_UNA9 - T_PAPA9 - .1))); us = [a]
    for t in (T_UNA9, T_OTRA9, T_ESC9): us += [clamp(u_(T, t - .05, .3)), clamp(u_(T, t + .25, .22))]
    return us
@esc(T_PAPA9 - .12)
def joroba9(T, t0):
    c = sobre2(); camello(c, .42, T); p = eme(c, _tres(T)); firma(c, p, T, .9, tiembla=1.4); viene(c, T); c = view(c, 540, 900, 1.05 + .05 * u_(T, t0, 2.4)); return c
@esc(T_OTRA9 - .1)
def otra9(T, t0):
    c = sobre2(); camello(c, .42, T); p = eme(c, _tres(T)); firma(c, p, T, .9, tiembla=1.6); viene(c, T); c = view(c, 600, 940, 1.13 + .04 * u_(T, t0, 2)); return c
@esc(T_ESC9 - .12)
def escapa9(T, t0):
    c = sobre2(); camello(c, .42, T); eme(c, _tres(T)); k = pop(T, T_MAS9 - .25, .22)
    if k > 0: flecha(c, X0 + 5 * RR, YT - 250 + 40 * (1 - k), 130, True, ROJO_N, T)
    viene(c, T); c = view(c, 620, 920, 1.08 + .1 * ease(u_(T, t0, 1.2))); k = pop(T, T_MAS9 - .2, .22)
    if k > 0: rotulo(c, "¿CUÁNTAS JOROBAS?", 440, 420, 70, ROJO_N, CREMA, -3, k=k)
    return c
# ---------------------------------------------------------------- L10 · «¡Solo dos, papá! ¡Cuenta: una y dos!»
T_UNA10 = WW("L10", "una"); T_DOS10 = WW("L10", "dos", 1)
@esc(S("L10") - .12)
def solo10(T, t0):
    c = plaza(12); mateo(c, "enojado", 540, 710 - 18 * abs(math.sin((T - t0) * 10)), 1.15, T, "L10"); viene(c, T); c = view(c, 540, 860, 1.05 + .06 * u_(T, t0, 1.2)); return c
@esc(T_UNA10 - .3)
def cuenta10(T, t0):
    c = sobre2(); eme(c, avance(7, 7)); camello(c, .0001, T, nums=(pop(T, T_UNA10 - .05, .2), pop(T, T_DOS10 - .05, .2)), guia=False); j = 1 if T >= T_DOS10 - .1 else 0; dedo_nino(c, (X0 + RR * (2 * j + 1) - 40, YA + 150), T, .95)
    tache(c, X0 + 5 * RR, YA + 90, .62 * pop(T, T_DOS10 + .28, .2), 110); viene(c, T); c = view(c, 600, 900, 1.08 + .05 * u_(T, t0, 1.4)); return c
# ---------------------------------------------------------------- L11 · papá le quita la que sobra… y ahí está: una eme de verdad, en la carta de su hijo
T_Y11 = WW("L11", "y"); T_UNA11 = WW("L11", "una"); T_EN11 = WW("L11", "en"); T_VIENE1 = T_Y11
@esc(S("L11") - .12)
def quita11(T, t0):
    c = sobre2(); u = ease(u_(T, t0 + .2, max(.5, T_Y11 - t0 - .45))); eme(c, avance(5, 5)); eme(c, [0, 0, 0, 0, 0, 1, 1], alpha=int(255 * (1 - u)))
    o = Image.new("RGBA", c.size, (0, 0, 0, 0)); ImageDraw.Draw(o).ellipse((X0 + 4 * RR + 10, YT - 20, X0 + 6 * RR + 40, YB + 20), fill=(60, 50, 110, int(46 * math.sin(u * math.pi)))); c.alpha_composite(o.filter(ImageFilter.GaussianBlur(16)))
    dedo_papa(c, (X0 + 5 * RR + 30 * math.sin((T - t0) * 11), YA + 60 + 150 * (.5 + .5 * math.sin((T - t0) * 7))), T, 1.0); viene(c, T); c = view(c, 620, 940, 1.14 - .04 * u); return c
@esc(T_Y11 - .12)
def ahiesta11(T, t0):
    c = sobre2(); eme(c, avance(5, 5), wd=36); chispas(c, X0 + 2 * RR, 920, T, t0 + .1, 12, 460, 6); c = view(c, 520, 910, 1.2 - .12 * u_(T, t0, 1.2)); return c
@esc(T_UNA11 - .12)
def deverdad11(T, t0):
    c = plaza(12); papa_cara(c, 540, 840, 1.4, T, None, "emocion"); corazones(c, 540, 640, T, t0 + .1, 6, 2); c = view(c, 540, 870, 1.04 + .06 * u_(T, t0, 1.2)); return c
@esc(T_EN11 - .12)
def suhijo11(T, t0):
    c = plaza(10); mateo(c, "feliz", 540, 590, 1.0, T); sobre_mini(c, 540, 1000, .86, rot=-4 + 4 * math.sin(T * 5), letra=1); chispas(c, 540, 1030, T, t0 + .1, 8, 440, 7); c = view(c, 540, 900, 1.05 + .05 * u_(T, t0, 1.2)); return c
# ---------------------------------------------------------------- L12 · «¡Ahora las demás! La te, la e… Papá, ¿por qué te quedaste callado?»
T_TE12 = WW("L12", "te"); T_E12 = WW("L12", "e"); T_PAPA12 = WW("L12", "papá")
@esc(S("L12") - .12)
def demas12(T, t0):
    c = plaza(12); mateo(c, "feliz", 540, 710 - 22 * abs(math.sin((T - t0) * 10)), 1.15, T, "L12"); c = view(c, 540, 860, 1.04 + .06 * u_(T, t0, 1)); return c
@esc(T_TE12 - .42)
def late12(T, t0):
    c = sobre2()
    hl = ((2,) if T >= T_TE12 - .1 else ()) + ((3,) if T >= T_E12 - .1 else ()); casillas(c, 540, 900, T, t0 - 2, letras="MA   ", hl=hl); firma(c, (560 + 4 * math.sin(T * 38), 1080 + 3 * math.sin(T * 31)), T, .9, tiembla=2.2); c = view(c, 540, 920, 1.0 + .06 * u_(T, t0, 1.6)); return c
@esc(T_PAPA12 - .12)
def callado12(T, t0):
    c = plaza(10); papa_cara(c, 300, 790, 1.05, T, None, "cansado"); mateo(c, "neutral", 770, 960, .9, T, "L12"); c = view(c, 540, 960, 1.05 + .06 * u_(T, t0, 1.4)); return c
# ---------------------------------------------------------------- L13 · tu hijo lo mira fijo. Y pregunta lo que nadie le había preguntado nunca
T_Y13 = WW("L13", "y")
@esc(S("L13") - .12)
def fijo13(T, t0):
    c = plaza(14); mateo(c, "neutral", 540, 700, 1.15, T); c = view(c, 540, 780, 1.0 + .14 * ease(u_(T, t0, 1.8))); return c
@esc(T_Y13 - .12)
def nunca13(T, t0):
    c = plaza(14); oscuro(c, .25 * u_(T, t0, 1.2)); papa_cara(c, 540 + 4 * math.sin(T * 32), 840, 1.5, T, None, "sorpresa"); gotas(c, 540, 400, T, 3); c = view(c, 540, 840, 1.0 + .16 * ease(u_(T, t0, 2))); return c
# ---------------------------------------------------------------- L14 · «Papá… ¿por qué no fuiste a la escuela?»
T_POR14 = WW("L14", "por")
@esc(S("L14") - .12)
def papa14(T, t0):
    c = plaza(14); mateo(c, "timido", 540, 700, 1.15, T, "L14"); c = view(c, 540, 860, 1.04 + .05 * u_(T, t0, 1)); return c
@esc(T_POR14 - .12)
def escuela14(T, t0):
    c = plaza(12); oscuro(c, .22); papa_cara(c, 300, 980, .95, T, None, "cansado"); mateo(c, "timido", 790, 990, .85, T, "L14"); burbuja(c, 380, 530, .85 * pop(T, WW("L14", "escuela") - .35, .25)); c = view(c, 540, 960, 1.04 + .08 * u_(T, t0, 1.6)); return c
# ---------------------------------------------------------------- L15 · el dilema (corte en seco): ¿le cuenta la verdad ahí mismo… o le dice que otro día?
T_O15 = WW("L15", "o")
@esc(S("L15") - .12)
def dilema15(T, t0):
    c = plaza(10); oscuro(c, .55); B = T >= T_O15 - .1; d = ImageDraw.Draw(c)
    for i, (y, col, let, l1, l2) in enumerate(((600, (124, 60, 176), "A", "LE CUENTA", "LA VERDAD"), (940, (30, 130, 140), "B", "«OTRO DÍA", "TE CUENTO»"))):
        k = pop(T, (t0 + .06) if i == 0 else (T_O15 - .1), .25)
        if k <= 0: continue
        w, h = 430 * k, 136 * k; hl = (i == 1) == B; d.rounded_rectangle((540 - w, y - h, 540 + w, y + h), int(44 * k), fill=col, outline=ORO if hl else CREMA, width=12 if hl else 6)
        d.ellipse((540 - w + 30 * k, y - 84 * k, 540 - w + 198 * k, y + 84 * k), fill=CREMA); d.text((540 - w + 114 * k, y), let, font=font(F_ANTON, int(124 * k)), fill=col, anchor="mm")
        d.text((540 + 100 * k, y - 46 * k), l1, font=font(PB, int(62 * k)), fill=CREMA, anchor="mm"); d.text((540 + 100 * k, y + 40 * k), l2, font=font(PB, int(62 * k)), fill=R_ORO_C, anchor="mm")
    k = pop(T, WW("L15", "otro") - .1, .25)
    if k > 0: rotulo(c, "¿TÚ QUÉ HARÍAS? VOTA", 540, 1220, int(72 * k), ORO, OL, -2, k=k)
    return c

DIA_T[:] = []
_BARRAS.clear()
SC.sort(key=lambda x: x[0])
SCENES = [(t, f) for t, f, s_ in SC]; SUAVES = {t for t, f, s_ in SC if s_}
# ---------------------------------------------------------------- la barra: la M de la tarjeta vuela del sobre a su rayita y se enciende a la vista (contador de letras)
_hud_prev = draw_hud
T_VUELA = T_Y11 - .12; T_CAE = T_Y11 + .58
_SLOTS = ((358, 206, "M"),); _ORIG = (X0 + 2 * RR, 920)
def _glifo(c, ch, x, y, sz, a=255, halo=0):
    o = Image.new("RGBA", c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    if halo > 0:
        g = Image.new("RGBA", (int(halo * 4), int(halo * 4)), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((halo, halo, halo * 3, halo * 3), fill=(255, 226, 120, int(150 * a / 255)))
        g = g.resize((max(2, g.width // 4), max(2, g.height // 4))).filter(ImageFilter.GaussianBlur(max(2, halo / 9))).resize(g.size); o.alpha_composite(g, (int(x - halo * 2), int(y - halo * 2)))
    f = font(F_BAL, max(8, int(sz))); d.text((x, y), ch, font=f, fill=(255, 236, 150, a), anchor="mm", stroke_width=max(2, int(sz / 16)), stroke_fill=(74, 36, 110, a)); c.alpha_composite(o)
def draw_hud(c, T):
    global SABE
    s = "AÁM" if T >= T_CAE else "AÁ"
    if s != SABE: SABE = s; _BARRAS.clear()
    _hud_prev(c, T)
    if T_VUELA <= T < T_CAE:
        for i, (sx_, sy_, ch) in enumerate(_SLOTS):
            u = ease(clamp((T - T_VUELA) / (T_CAE - T_VUELA))); ox, oy = _ORIG; lado = 170
            x = ox + (sx_ - ox) * u + lado * math.sin(u * math.pi); y = oy + (sy_ - oy) * u
            for j in (2, 1):
                uu = max(0, u - j * .06); xx = ox + (sx_ - ox) * uu + lado * math.sin(uu * math.pi); yy = oy + (sy_ - oy) * uu; _glifo(c, ch, xx, yy, 300 - 240 * uu, a=60 - j * 18)
            _glifo(c, ch, x, y, 300 - 240 * u, halo=120 - 66 * u)
    v = T - T_CAE
    if 0 <= v < 2.4:
        for i, (sx_, sy_, ch) in enumerate(_SLOTS):
            k = 1 + 1.7 * max(0, 1 - v / .35) + .5 * max(0, math.sin((v - .35) * math.pi / .45)) * (1 if .35 <= v < 1.25 else 0)
            if k > 1.02: _glifo(c, ch, sx_, sy_ - 2 * (k - 1) * 6, 46 * k, halo=28 * k)
            if v < .5:
                o = Image.new("RGBA", c.size, (0, 0, 0, 0)); r_ = 20 + 130 * ease(v / .5); ImageDraw.Draw(o).ellipse((sx_ - r_, sy_ - r_, sx_ + r_, sy_ + r_), outline=(255, 236, 150, int(230 * (1 - v / .5))), width=7); c.alpha_composite(o)
            if v < .8: chispas(c, sx_, sy_, T, T_CAE, 5, 70, 3 + i)
        k = pop(T, T_CAE + .12, .22) * (1 - clamp((v - 1.2) / .25))
        if k > 0: rotulo(c, "¡6 LETRAS DE 25!", 480, 392, 58, R_ORO_C, R_MOR, -2, k=k)
IMPACTS = [T_ENE7, T_Y11, T_POR14]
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
        with Pool(int(os.environ.get("JOBS", "2"))) as pool: pool.starmap(render_scene, [(i, os.path.join(TMP, f"s{i:02d}.mp4")) for i in ids])
