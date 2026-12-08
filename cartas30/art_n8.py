"""Arte de «La B y la D»: fondos de color plano, letras b/d con cara, cuaderno con trazo, moneda."""
import os, math, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from art import W, H, font, F_ANTON
HERE = os.path.dirname(os.path.abspath(__file__))
INK = (29, 22, 48, 255); BLUE = (63, 127, 208, 255); BLUE_D = (40, 92, 168, 255); ORG = (242, 140, 40, 255); ORG_D = (196, 100, 20, 255)
RED = (226, 72, 74, 255); WHITE = (255, 255, 255, 255)
def hand(sz): return ImageFont.truetype(os.path.join(HERE, "..", "mateo-pov", "fonts", "Caveat.ttf"), sz)
COLS = {"amarillo": (255, 214, 84), "rosa": (255, 150, 172), "menta": (112, 205, 166), "cielo": (104, 178, 240), "naranja": (255, 158, 84), "lila": (170, 140, 230), "crema": (255, 240, 205), "teal": (52, 120, 130)}
@lru_cache(None)
def fondo(nombre="amarillo", var=0):
    c = COLS[nombre]; im = Image.new("RGBA", (W, H), c + (255,)); d = ImageDraw.Draw(im, "RGBA")
    lt = tuple(min(255, v + 28) for v in c); dk = tuple(int(v * .86) for v in c); rnd = random.Random(7 + var * 13 + sum(c))
    for _ in range(7): x, y, r = rnd.randint(-100, W + 100), rnd.randint(-100, H), rnd.randint(140, 340); d.ellipse((x - r, y - r, x + r, y + r), fill=lt + (120,))
    for gx in range(60, W, 120):
        for gy in range(60, H, 120):
            if (gx // 120 + gy // 120 + var) % 2 == 0: d.ellipse((gx - 7, gy - 7, gx + 7, gy + 7), fill=dk + (70,))
    d.rectangle((0, 1640, W, H), fill=dk + (255,)); d.rectangle((0, 1640, W, 1652), fill=INK)
    return im
def _ss(w, h, fn, k=2):
    im = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); fn(d, k); return im.resize((w, h), Image.LANCZOS)
def _eye(d, x, y, r, k, look=0, closed=False):
    if closed: d.arc((x - r, y - r // 2, x + r, y + r), 200, 340, fill=INK, width=int(7 * k)); return
    d.ellipse((x - r, y - r, x + r, y + r), fill=WHITE, outline=INK, width=int(6 * k)); p = r * .5; d.ellipse((x - p + look * k * 7, y - p + 3 * k, x + p + look * k * 7, y + p + 3 * k), fill=INK)
def _boca(d, x, y, w, k, mood):
    if mood == "feliz": d.pieslice((x - w, y - w * .6, x + w, y + w * .9), 0, 180, fill=(120, 30, 46, 255), outline=INK, width=int(6 * k))
    elif mood == "duda": d.line((x - w * .7, y + 8 * k, x + w * .5, y - 6 * k), fill=INK, width=int(8 * k))
    elif mood == "susto": d.ellipse((x - w * .45, y - w * .35, x + w * .45, y + w * .6), fill=(120, 30, 46, 255), outline=INK, width=int(6 * k))
    else: d.arc((x - w, y - w * .5, x + w, y + w * .5), 20, 160, fill=INK, width=int(7 * k))
@lru_cache(None)
def letra(kind="b", mood="ok", look=0, blink=False, brazos="abajo"):
    """Letra con cara. 'b': palito a la izquierda + panza a la derecha; 'd': al revés. Lienzo 600x800, centro=(300,400)."""
    cw, ch = 600, 800; col, dk = (BLUE, BLUE_D) if kind == "b" else (ORG, ORG_D)
    def f(d, k):
        sx0, sx1 = (110, 250) if kind == "b" else (350, 490); cx = 380 if kind == "b" else 220; cy, r = 560, 190
        # piernas
        for lx in (cx - 70, cx + 70): d.rounded_rectangle(((lx - 20) * k, 720 * k, (lx + 20) * k, 770 * k), 10 * k, fill=INK); d.ellipse(((lx - 42) * k, 748 * k, (lx + 38) * k, 790 * k), fill=INK)
        # brazos
        ay = 520
        if brazos == "arriba": ar = [((sx0 - 4, ay), (sx0 - 80, ay - 140)), ((cx + r - 8, 540), (cx + r + 80, 420))] if kind == "b" else [((cx - r + 8, 540), (cx - r - 80, 420)), ((sx1 + 4, ay), (sx1 + 80, ay - 140))]
        else: ar = [((sx0 - 4, ay), (sx0 - 70, ay + 120)), ((cx + r - 8, 560), (cx + r + 70, 680))] if kind == "b" else [((cx - r + 8, 560), (cx - r - 70, 680)), ((sx1 + 4, ay), (sx1 + 70, ay + 120))]
        for (a, b) in ar:
            d.line((a[0] * k, a[1] * k, b[0] * k, b[1] * k), fill=INK, width=int(22 * k)); d.ellipse(((b[0] - 22) * k, (b[1] - 22) * k, (b[0] + 22) * k, (b[1] + 22) * k), fill=(255, 224, 190, 255), outline=INK, width=int(6 * k))
        o = 14
        d.rounded_rectangle(((sx0 - o) * k, (30 - o) * k, (sx1 + o) * k, (660 + o) * k), (70 + o) * k, fill=INK); d.ellipse(((cx - r - o) * k, (cy - r - o) * k, (cx + r + o) * k, (cy + r + o) * k), fill=INK)
        d.rounded_rectangle((sx0 * k, 30 * k, sx1 * k, 660 * k), 70 * k, fill=col); d.ellipse(((cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k), fill=col)
        d.rounded_rectangle(((sx0 + 22) * k, 60 * k, (sx0 + 52) * k, 300 * k), 15 * k, fill=tuple(min(255, v + 60) for v in col[:3]) + (255,))
        d.arc(((cx - r + 18) * k, (cy - r + 18) * k, (cx + r - 18) * k, (cy + r - 18) * k), 20, 80, fill=dk, width=int(12 * k))
        ex = 62; ey = cy - 30
        _eye(d, (cx - ex) * k, ey * k, 38 * k, 1, look, blink); _eye(d, (cx + ex) * k, ey * k, 38 * k, 1, look, blink)
        if mood == "duda": d.line(((cx - ex - 40) * k, (ey - 66) * k, (cx - ex + 40) * k, (ey - 50) * k), fill=INK, width=int(9 * k)); d.line(((cx + ex - 40) * k, (ey - 44) * k, (cx + ex + 40) * k, (ey - 70) * k), fill=INK, width=int(9 * k))
        _boca(d, cx * k, (cy + 80) * k, 56 * k, 1, mood)
    return _ss(cw, ch, f)
def cuaderno(w=900, h=700):
    def f(d, k):
        d.rounded_rectangle((8 * k, 8 * k, (w - 8) * k, (h - 8) * k), 26 * k, fill=(255, 252, 240, 255), outline=INK, width=int(8 * k))
        for y in range(120, h - 60, 110): d.line((50 * k, y * k, (w - 50) * k, y * k), fill=(160, 190, 226, 255), width=int(4 * k))
        d.line((110 * k, 30 * k, 110 * k, (h - 30) * k), fill=(240, 130, 130, 255), width=int(4 * k))
    return _ss(w, h, f)
@lru_cache(None)
def papel_bado(w=900, h=560):
    im = cuaderno(w, h).copy(); d = ImageDraw.Draw(im); f = hand(250); d.text((w / 2 + 20, h / 2 + 10), "bado", font=f, fill=BLUE, anchor="mm")
    bb = d.textbbox((w / 2 + 20, h / 2 + 10), "bado", font=f, anchor="mm"); return im, bb
# --- trazo: puntos de cada trazo en el lienzo (w,h); el palito y la panza
def _pts_arco(cx, cy, r, a0, a1, n=40): return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def trazos(kind, w=560, h=640):
    top, bot = 40, h - 60; r = 150; cy = bot - r
    if kind == "b": stick = [(150, top), (150, bot)]; belly = _pts_arco(150 + r, cy, r, 180, 540)
    else: sx = w - 150; stick = [(sx, top), (sx, bot)]; belly = _pts_arco(sx - r, cy, r, 360, 0)
    return {"stick": stick, "belly": belly}
def _parcial(pts, u):
    if u <= 0: return []
    if len(pts) == 2: (x0, y0), (x1, y1) = pts; return [(x0, y0), (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u)]
    n = max(1, int((len(pts) - 1) * u)); return pts[:n + 1]
def trazo_letra(kind, u, w=560, h=640, color=None):
    """u 0..2: primer trazo (0..1) y segundo (1..2). b: palito→panza. d: panza→palito. Devuelve (imagen, punta del lápiz)."""
    tz = trazos(kind, w, h); orden = ["stick", "belly"] if kind == "b" else ["belly", "stick"]; col = color or (BLUE if kind == "b" else ORG)
    def f(d, k):
        for nm in orden:
            p = [(x * k, y * k) for x, y in tz[nm]]; d.line(p, fill=(200, 205, 220, 255), width=int(26 * k), joint="curve")
        for i, nm in enumerate(orden):
            uu = max(0.0, min(1.0, u - i)); p = [(x * k, y * k) for x, y in _parcial(tz[nm], uu)]
            if len(p) >= 2: d.line(p, fill=col, width=int(26 * k), joint="curve"); [d.ellipse((x - 13 * k, y - 13 * k, x + 13 * k, y + 13 * k), fill=col) for x, y in (p[0], p[-1])]
        for i, nm in enumerate(orden):
            x0, y0 = tz[nm][0]; d.ellipse(((x0 - 30) * k, (y0 - 30) * k, (x0 + 30) * k, (y0 + 30) * k), fill=INK, outline=WHITE, width=int(4 * k)); d.text((x0 * k, y0 * k + 2 * k), str(i + 1), font=font(F_ANTON, int(36 * k)), fill=WHITE, anchor="mm")
    im = _ss(w, h, f); i = int(min(1, max(0, u))) if u < 1 else 1; nm = orden[min(1, int(u)) if u < 2 else 1]; uu = max(0.0, min(1.0, u - (0 if u < 1 else 1)))
    pp = _parcial(tz[nm], uu); tip = pp[-1] if pp else tz[orden[0]][0]
    return im, tip
@lru_cache(None)
def lapiz(sz=260):
    def f(d, k):
        L = sz * k; d.polygon([(L * .05, L * .95), (L * .17, L * .74), (L * .26, L * .83)], fill=(244, 206, 160, 255), outline=INK); d.polygon([(L * .05, L * .95), (L * .1, L * .86), (L * .14, L * .9)], fill=INK)
        d.polygon([(L * .17, L * .74), (L * .72, L * .19), (L * .81, L * .28), (L * .26, L * .83)], fill=(250, 200, 50, 255), outline=INK, width=int(5 * k))
        d.polygon([(L * .72, L * .19), (L * .8, L * .11), (L * .9, L * .21), (L * .81, L * .28)], fill=(240, 120, 130, 255), outline=INK, width=int(5 * k))
    return _ss(sz, sz, f)
def moneda(ang, cara="b", sz=380):
    c = abs(math.cos(ang)); wv = max(24, int(sz * c)); im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse(((sz - wv) / 2, 6, (sz + wv) / 2, sz - 6), fill=(250, 200, 60, 255), outline=INK, width=10)
    if wv > 120:
        d.ellipse(((sz - wv * .78) / 2, sz * .11, (sz + wv * .78) / 2, sz * .89), outline=(214, 150, 20, 255), width=8)
        t = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); ImageDraw.Draw(t).text((sz / 2, sz / 2 + 14), cara, font=font(F_ANTON, 250), fill=INK, anchor="mm")
        t = t.resize((wv, sz), Image.BILINEAR); im.alpha_composite(t, ((sz - wv) // 2, 0))
    return im
def bombilla(sz=300, on=1.0):
    def f(d, k):
        s = sz * k; d.ellipse((s * .18, s * .05, s * .82, s * .64), fill=(255, 226, 90, 255) if on else (230, 230, 230, 255), outline=INK, width=int(8 * k))
        d.rounded_rectangle((s * .36, s * .6, s * .64, s * .86), 10 * k, fill=(190, 196, 210, 255), outline=INK, width=int(8 * k)); d.line((s * .4, s * .74, s * .6, s * .74), fill=INK, width=int(6 * k))
        d.arc((s * .36, s * .22, s * .64, s * .5), 200, 340, fill=INK, width=int(7 * k))
    return _ss(sz, sz, f)
def palomita(sz=260):
    def f(d, k): s = sz * k; d.ellipse((s * .04, s * .04, s * .96, s * .96), fill=(80, 190, 120, 255), outline=INK, width=int(9 * k)); d.line((s * .26, s * .52, s * .44, s * .7, s * .76, s * .32), fill=WHITE, width=int(24 * k), joint="curve")
    return _ss(sz, sz, f)
def equis(sz=260):
    def f(d, k): s = sz * k; d.ellipse((s * .04, s * .04, s * .96, s * .96), fill=RED, outline=INK, width=int(9 * k)); d.line((s * .3, s * .3, s * .7, s * .7), fill=WHITE, width=int(24 * k)); d.line((s * .7, s * .3, s * .3, s * .7), fill=WHITE, width=int(24 * k))
    return _ss(sz, sz, f)
if __name__ == "__main__":
    sh = Image.new("RGB", (2160, 1700), (255, 214, 84)); 
    for i, (k, m) in enumerate((("b", "ok"), ("d", "duda"), ("b", "feliz"), ("d", "susto"))): sh.paste(letra(k, m), (i * 540 - 30, 0), letra(k, m))
    im, tip = trazo_letra("b", 1.5); sh.paste(im, (0, 820), im); im, tip = trazo_letra("d", 1.4); sh.paste(im, (560, 820), im)
    pb, bb = papel_bado(); sh.paste(pb, (1130, 820), pb); sh.paste(moneda(.5, "b"), (0, 1380), moneda(.5, "b")); sh.paste(bombilla(), (500, 1360), bombilla()); sh.paste(palomita(), (850, 1380), palomita()); sh.paste(equis(), (1150, 1380), equis()); sh.paste(lapiz(), (1450, 1380), lapiz())
    sh.convert("RGB").resize((1440, 1133)).save("tmp_dn8/sheet_art.jpg", quality=88); print("ok")
