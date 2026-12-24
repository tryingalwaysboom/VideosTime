"""Mateo · «2026… 6 7!!!» — 7 s para la campaña «Six Seven» de TikTok (v2: Mateo animado haciendo el gesto 6-7).
Música: /tmp/s67/song.mp3, tramo 16,04–23,04 s. Rejilla medida: negra = 0,3747 s, golpes fuertes cada 2 negras.
Uso: python3 render_67.py still t1 t2 … | video"""
import os, sys, math, subprocess
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__))
from PIL import Image, ImageDraw, ImageFont
import numpy as np, cairocffi as cairo
W, H, FPS = 1080, 1920, 30
def clamp(u): return max(0., min(1., u))
def ease(u): u = clamp(u); return 1 - (1 - u) ** 3
MF = os.path.join(HERE, "..", "mateo-pov", "fonts")
F_BAL = os.path.join(MF, "Baloo2-ExtraBold.ttf"); F_ANTON = os.path.join(MF, "Anton-Regular.ttf")
OL = (29, 22, 48)
TOTAL = 7.0; A0 = 16.04; BT = .3752; FASE = .020; ADEL = .015      # rejilla medida en el audio final; la imagen va 1 fotograma por delante
KICKS = [1, 2, 3, 5.5, 8, 9.5, 11, 13.5, 15.5, 16, 17.5]          # bombos fuertes medidos (en negras)
def beat(T): return (T - FASE + ADEL) / BT
def tb(k): return k * BT + FASE - ADEL
def F(p, s): return ImageFont.truetype(p, int(s))
def rgb(c, a=1): return (c[0] / 255, c[1] / 255, c[2] / 255, a)

# ------------------------------------------------------------ cabeza (recorte de la capa de Navidad)
@lru_cache(None)
def cabeza(kind, s):
    im = Image.open(os.path.join(HERE, "layers", kind + ".png")).convert("RGBA").crop((300, 250, 1300, 1435))
    return im.resize((int(im.width * s / 2), int(im.height * s / 2)), Image.LANCZOS)   # base del cuello = borde inferior

# ------------------------------------------------------------ cuerpo con cairo (sin contornos negros)
ROJO_J, ROJO_S = (204, 42, 52), (160, 28, 40)
PIEL, PIEL_S, PIEL_L = (243, 194, 155), (214, 158, 120), (252, 218, 190)
VERDE = (40, 140, 80)

def mano_palma(cx, x, y, k, lado):
    """Mano con la palma hacia arriba vista de frente (gesto 6-7). Palma = pentágono irregular achatado (escorzo)
    con eminencia tenar del lado del pulgar; 4 dedos hacia la cámara (el medio el más largo, meñique el más corto);
    pulgar que nace bajo, junto a la muñeca, hacia fuera a ~40º, en dos falanges."""
    P = [(-70, -8), (-40, -34), (40, -36), (78, -4), (56, 30), (-56, 30)]
    P = [(x + lado * px * k, y + py * k) for px, py in P]
    for col, d in ((PIEL_S, 7), (PIEL, 0)):
        cx.set_source_rgba(*rgb(col)); cx.move_to(P[0][0], P[0][1] + d * k)
        for px, py in P[1:]: cx.line_to(px, py + d * k)
        cx.close_path(); cx.fill()
    cx.set_line_cap(cairo.LINE_CAP_ROUND); cx.set_line_join(cairo.LINE_JOIN_ROUND)
    for dx, L in zip((44, 14, -16, -44), (40, 48, 42, 30)):       # índice (lado del pulgar) → meñique
        fx = x + lado * dx * k; fy = y + 20 * k; ex = fx + lado * dx * .1 * k; ey = fy + L * k
        cx.set_source_rgba(*rgb(PIEL_S)); cx.set_line_width(28 * k); cx.move_to(fx, fy); cx.line_to(ex, ey + 3 * k); cx.stroke()
        cx.set_source_rgba(*rgb(PIEL)); cx.set_line_width(24 * k); cx.move_to(fx, fy); cx.line_to(ex, ey); cx.stroke()
        cx.set_source_rgba(*rgb(PIEL_L, .9)); cx.arc(ex, ey - 3 * k, 6 * k, 0, 2 * math.pi); cx.fill()
    bx, by = x + lado * 64 * k, y + 2 * k
    j1 = (bx + lado * 30 * k, by - 22 * k); j2 = (j1[0] + lado * 16 * k, j1[1] - 28 * k)
    for col, w in ((PIEL_S, 31), (PIEL, 26)):
        cx.set_source_rgba(*rgb(col)); cx.set_line_width(w * k); cx.move_to(bx, by); cx.line_to(*j1); cx.line_to(*j2); cx.stroke()
    cx.set_source_rgba(*rgb(PIEL_S, .45)); cx.save(); cx.translate(x, y - 6 * k); cx.scale(1, .42); cx.arc(0, 0, 34 * k, 0, 2 * math.pi); cx.restore(); cx.fill()

def brazo(cx, sh, el, wr, s):
    cx.set_line_cap(cairo.LINE_CAP_ROUND); cx.set_line_join(cairo.LINE_JOIN_ROUND)
    for col, w in ((ROJO_S, 112), (ROJO_J, 100)):
        cx.set_source_rgba(*rgb(col)); cx.set_line_width(w * s); cx.move_to(*sh); cx.line_to(*el); cx.line_to(*wr); cx.stroke()
    ux, uy = wr[0] - el[0], wr[1] - el[1]; L = math.hypot(ux, uy) or 1; ux, uy = ux / L, uy / L
    mx, my = (el[0] + wr[0]) / 2, (el[1] + wr[1]) / 2
    cx.set_source_rgba(.98, .97, .93, 1); cx.set_line_width(104 * s); cx.set_line_cap(cairo.LINE_CAP_BUTT)
    cx.move_to(wr[0] - ux * 30 * s, wr[1] - uy * 30 * s); cx.line_to(wr[0], wr[1]); cx.stroke()

def torso(cx, nx, ny, s, sq):
    hw, hh = 250 * s * (1 + .05 * sq), 820 * s
    for col, e in ((ROJO_S, 8), (ROJO_J, 0)):
        cx.set_source_rgba(*rgb(col)); cx.move_to(nx - 172 * s, ny + 16 * s + e)
        cx.curve_to(nx - hw - e, ny + 40 * s, nx - hw - e, ny + 200 * s, nx - hw - e + 4 * s, ny + hh)
        cx.line_to(nx + hw + e - 4 * s, ny + hh); cx.curve_to(nx + hw + e, ny + 200 * s, nx + hw + e, ny + 40 * s, nx + 172 * s, ny + 16 * s + e); cx.close_path(); cx.fill()
    by = ny + 300 * s
    cx.set_source_rgba(.98, .97, .93, 1); cx.rectangle(nx - hw + 2 * s, by, 2 * hw - 4 * s, 92 * s); cx.fill()
    cx.set_source_rgba(*rgb(VERDE)); cx.rectangle(nx - hw + 2 * s, by + 6 * s, 2 * hw - 4 * s, 9 * s); cx.fill(); cx.rectangle(nx - hw + 2 * s, by + 77 * s, 2 * hw - 4 * s, 9 * s); cx.fill()
    cx.set_source_rgba(*rgb(ROJO_J)); n = 9
    for i in range(n):
        x = nx - hw + 30 * s + i * (2 * hw - 60 * s) / (n - 1); y = by + 46 * s
        cx.move_to(x, y - 22 * s); cx.line_to(x + 18 * s, y); cx.line_to(x, y + 22 * s); cx.line_to(x - 18 * s, y); cx.close_path(); cx.fill()

def cuello(nx, ny, s):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cx = cairo.Context(surf)
    for lado in (-1, 1):
        for col, dy, r in (((222, 216, 206), 40, 80), ((252, 250, 244), 34, 74)):
            cx.set_source_rgba(*rgb(col)); cx.save(); cx.translate(nx + lado * 62 * s, ny + dy * s); cx.scale(1, .6); cx.arc(0, 0, r * s, 0, 2 * math.pi); cx.restore(); cx.fill()
    a = np.ndarray((H, W, 4), np.uint8, surf.get_data()).astype(np.float32); al = a[..., 3:4]
    rgbv = np.where(al > 0, a[..., :3] * 255. / np.maximum(al, 1), 0)
    return Image.fromarray(np.dstack([rgbv[..., 2], rgbv[..., 1], rgbv[..., 0], a[..., 3]]).clip(0, 255).astype(np.uint8), "RGBA")

def fondo(cx, col1, col2, T, cx0=540, cy0=900):
    """Fondo tierno: degradado pastel, rayos muy suaves y lucecitas de Navidad desenfocadas que titilan."""
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgba(0, *rgb(col1)); g.add_color_stop_rgba(1, *rgb(col2)); cx.set_source(g); cx.paint()
    cx.set_source_rgba(1, 1, 1, .10); r = 2600; ph = T * .35
    for i in range(14):
        a0 = ph + i * 2 * math.pi / 14; cx.move_to(cx0, cy0); cx.line_to(cx0 + r * math.cos(a0), cy0 + r * math.sin(a0)); cx.line_to(cx0 + r * math.cos(a0 + math.pi / 14), cy0 + r * math.sin(a0 + math.pi / 14)); cx.close_path(); cx.fill()
    rnd = __import__("random").Random(5); luces = [(255, 214, 120), (255, 150, 160), (150, 210, 255), (170, 235, 170)]
    for i in range(26):
        x, y, rr = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(14, 40); col = rnd.choice(luces)
        a = .25 + .2 * math.sin(T * rnd.uniform(2, 5) + i)
        rg = cairo.RadialGradient(x, y, 0, x, y, rr); rg.add_color_stop_rgba(0, *rgb(col, a)); rg.add_color_stop_rgba(1, *rgb(col, 0))
        cx.set_source(rg); cx.arc(x, y, rr, 0, 2 * math.pi); cx.fill()

def surf_to_pil(surf):
    a = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    return Image.fromarray(a[..., [2, 1, 0, 3]].copy(), "RGBA")      # el fondo es opaco: no hace falta des-premultiplicar

# ------------------------------------------------------------ números
@lru_cache(None)
def numero_img(txt, size, col):
    f = F(F_BAL, size); sw = int(size * .06); d0 = ImageDraw.Draw(Image.new("L", (1, 1))); b = d0.textbbox((0, 0), txt, font=f, stroke_width=sw)
    im = Image.new("RGBA", (b[2] - b[0] + 60, b[3] - b[1] + 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((30 - b[0], 30 - b[1] + int(size * .07)), txt, font=f, fill=OL, stroke_width=sw, stroke_fill=OL)
    d.text((30 - b[0], 30 - b[1]), txt, font=f, fill=col, stroke_width=sw, stroke_fill=OL)
    return im
def num(c, txt, x, y, size, col, k=1.0, rot=0, alpha=1.0):
    if k <= .02 or alpha <= 0: return
    im = numero_img(txt, int(size), col)
    if abs(k - 1) > .01: im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.BILINEAR)
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    c.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))

# ------------------------------------------------------------ coreografía
PAL = [((255, 232, 160), (255, 205, 120)), ((255, 196, 214), (250, 160, 190)), ((190, 228, 255), (150, 205, 245)), ((200, 238, 196), (160, 220, 160)), ((222, 205, 255), (190, 170, 245))]
BLANCO, AMARILLO, ROJO = (255, 255, 255), (255, 236, 90), (255, 92, 92)

GOLD = (255, 196, 40)
def pulso(T):
    """Salta en cada bombo fuerte medido y cae rápido (empujón de cámara, destello)."""
    b = beat(T); ks = [k for k in KICKS if k <= b]
    return math.exp(-(b - ks[-1]) * BT * 10) if ks else 0.

def _ease_snap(u):
    u = clamp(u); return 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2
def _snap(f, dur=.065, antes=.045):
    """Golpe seco: empieza 45 ms antes de la negra y llega ~20 ms después, con un pequeño rebote."""
    return _ease_snap((f * BT + antes) / dur)
def gesto(b):
    """+1 = mano del 6 arriba, −1 = mano del 7 arriba. Cambia seco en cada negra; al final en corcheas."""
    if 4 <= b < 10: q, per = b - 4, BT
    elif b >= 16: q, per = (b - 16) * 2, BT / 2
    else: return 0.
    lead = .045 / per; k = math.floor(q + lead); cur = 1 if k % 2 == 0 else -1; prev = -cur if k > 0 else 0
    return prev + (cur - prev) * _ease_snap(((q + lead - k) * per) / .065)

@lru_cache(None)
def tira_digitos(size):
    """Tira vertical 6-7-8-9-0-1-2-3-4-5-6-7 para el rodillo tipo tragaperras."""
    seq = "678901234567"; ims = [numero_img(ch, size, AMARILLO) for ch in seq]
    cw = max(i.width for i in ims); ch_ = int(size * 1.05)
    tira = Image.new("RGBA", (cw, ch_ * len(seq)), (0, 0, 0, 0))
    for j, im in enumerate(ims): tira.alpha_composite(im, ((cw - im.width) // 2, j * ch_ + (ch_ - im.height) // 2))
    return tira, ch_
def rodillo(c, x, y, size, pos, vel, oro=0.):
    tira, ch_ = tira_digitos(size); off = int(pos * ch_)
    ven = tira.crop((0, off, tira.width, off + ch_))
    if vel > .5:                                                   # desenfoque de movimiento vertical según la velocidad
        n = int(min(28, vel * 2.5)); a = np.array(ven).astype(np.float32); acc = np.zeros_like(a)
        for j in range(n): acc += np.roll(a, j - n // 2, axis=0)
        ven = Image.fromarray((acc / n).astype(np.uint8), "RGBA")
    if oro > 0:
        ven2 = numero_img("7", size, GOLD); ven.alpha_composite(Image.new("RGBA", ven.size, (0, 0, 0, 0)))
        if oro >= 1: ven = Image.new("RGBA", (tira.width, ch_), (0, 0, 0, 0)); ven.alpha_composite(ven2, ((tira.width - ven2.width) // 2, (ch_ - ven2.height) // 2))
    d = ImageDraw.Draw(c); wv, hv = ven.width * .5 + 18, ch_ * .5 + 6              # ventana de tragaperras
    d.rounded_rectangle((x - wv - 10, y - hv - 10, x + wv + 10, y + hv + 10), 34, fill=GOLD)
    d.rounded_rectangle((x - wv, y - hv, x + wv, y + hv), 26, fill=(30, 24, 52))
    c.alpha_composite(ven, (int(x - ven.width / 2), int(y - ch_ / 2 + size * .1)))
    sh = Image.new("RGBA", (int(2 * wv), 70), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for j in range(70): ds.line((0, j, sh.width, j), fill=(30, 24, 52, int(230 * (1 - j / 70))))
    c.alpha_composite(sh, (int(x - wv), int(y - hv))); c.alpha_composite(sh.transpose(Image.FLIP_TOP_BOTTOM), (int(x - wv), int(y + hv - 70)))

def brillo(c, x, y, r, a, col=(255, 230, 120)):
    if a <= 0: return
    g = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.ellipse((x / 4 - r / 4, y / 4 - r / 4, x / 4 + r / 4, y / 4 + r / 4), fill=col + (int(200 * a),))
    from PIL import ImageFilter
    c.alpha_composite(g.filter(ImageFilter.GaussianBlur(r / 12)).resize((W, H), Image.BILINEAR))

def onda(c, x, y, t, col=(255, 255, 255)):
    """Anillo de choque que se expande desde el impacto."""
    if not 0 <= t < .5: return
    u = ease(t / .5); r = 80 + 900 * u; w = int(40 * (1 - u)) + 2; d = ImageDraw.Draw(c)
    d.ellipse((x - r, y - r * .9, x + r, y + r * .9), outline=col + (int(255 * (1 - u)),), width=w)

def confeti(c, x, y, t, n=70, seed=7, evita=None):
    if t < 0 or t > 2.2: return
    rnd = __import__("random").Random(seed); d = ImageDraw.Draw(c)
    cols = [(255, 214, 64), (226, 72, 59), (63, 127, 208), (90, 200, 120), (255, 255, 255), (255, 120, 190)]
    for i in range(n):
        a = rnd.uniform(-math.pi, 0) if i % 3 else rnd.uniform(-math.pi * 1.1, .1); v = rnd.uniform(900, 2200)
        px = x + math.cos(a) * v * t; py = y + math.sin(a) * v * t + 1600 * t * t
        if not (-40 < px < W + 40 and -40 < py < H + 40): continue
        if evita and math.hypot(px - evita[0], py - evita[1]) < evita[2]: continue
        if 560 < py < 840 and 150 < px < 940: continue                         # nunca encima de «2027»
        sz = rnd.uniform(14, 26); rot = t * rnd.uniform(6, 14) + i; cs, sn = math.cos(rot), math.sin(rot); hw, hh = sz, sz * .45 * abs(math.cos(rot * 1.7)) + 3
        pts = [(px + cs * dx - sn * dy, py + sn * dx + cs * dy) for dx, dy in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]
        d.polygon(pts, fill=rnd.choice(cols))

def corazones(c, x, y, t, n=7):
    if t < .15: return
    rnd = __import__("random").Random(3); d = ImageDraw.Draw(c)
    for i in range(n):
        t0 = .15 + i * .14; u = t - t0
        if u < 0 or u > 1.6: continue
        px = x + rnd.choice((-1, 1)) * rnd.uniform(220, 330) + 25 * math.sin(u * 5 + i); py = y - 20 - 150 * u; r = rnd.uniform(22, 34) * min(1, u * 5)
        a = int(235 * clamp(1.6 - u)); col = rnd.choice([(255, 110, 140), (255, 150, 170), (240, 80, 110)]) + (a,)
        lay = Image.new("RGBA", (int(4 * r), int(4 * r)), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); q = r
        dl.ellipse((q * .2, q * .4, q * 2.0, q * 2.2), fill=col); dl.ellipse((q * 1.8, q * .4, q * 3.6, q * 2.2), fill=col)
        dl.polygon([(q * .3, q * 1.6), (q * 3.5, q * 1.6), (q * 1.9, q * 3.6)], fill=col)
        c.alpha_composite(lay, (int(px - 1.9 * q), int(py - 1.9 * q)))

def temblor(c, T, golpes):
    t = min([T - g for g in golpes if T >= g] or [9]); a = 14 * math.exp(-t * 12)
    if a < .6: return c
    dx, dy = int(a * math.sin(T * 97)), int(a * math.cos(T * 83))
    out = Image.new("RGBA", (W, H)); out.paste(c.resize((W + 50, H + 90), Image.BILINEAR), (-25 + dx, -45 + dy)); return out

B_2026, B_SLIDE, B_LAND = 10.0, 12.7, 13.5                       # «2026» entra en la negra 10; el 7 empuja al 6 de la 13,2 a la 14 (golpe)

def cambio(c, x, y, size, v):
    """El 7 sube desde abajo y empuja al 6 fuera, dentro de la misma cifra (sin caja), con bordes difuminados."""
    i6 = numero_img("6", size, AMARILLO); i7 = numero_img("7", size, GOLD)
    w, h = max(i6.width, i7.width), max(i6.height, i7.height); ven = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ven.alpha_composite(i6, ((w - i6.width) // 2, int(-v * h * .9)))
    ven.alpha_composite(i7, ((w - i7.width) // 2, int((1 - v) * h * .9)))
    if 0 < v < 1:                                               # estela de movimiento vertical
        a = np.array(ven).astype(np.float32); n = int(4 + 18 * v); acc = np.zeros_like(a)
        for j in range(n): acc += np.roll(a, j, axis=0)
        ven = Image.fromarray((acc / n).astype(np.uint8), "RGBA")
    m = np.ones(h, np.float32); f = int(h * .16); m[:f] = np.linspace(0, 1, f); m[-f:] = np.linspace(1, 0, f)
    al = np.array(ven.getchannel("A")).astype(np.float32) * m[:, None]; ven.putalpha(Image.fromarray(al.astype(np.uint8)))
    c.alpha_composite(ven, (int(x - w / 2), int(y - h / 2)))

def flecha_7(c, x, y, b):
    """Un 7 pequeñito asoma por debajo del 6 con una flecha hacia arriba: anuncia el cambio."""
    u = ease((b - 12) * BT / .25); bob = 10 * math.sin(b * math.pi * 2)
    num(c, "7", x, y + 40 * (1 - u) + bob, 190, GOLD, alpha=u)
    d = ImageDraw.Draw(c); ya = y - 115 + bob
    d.polygon([(x, ya - 38), (x - 30, ya), (x + 30, ya)], fill=GOLD + (int(255 * u),))
# ------------------------------------------------------------ golpes reales medidos en el audio final (segundos)
DIGITOS = [.369, .772, .961, 1.146]                                     # «2», «0», «2», «6»
VAIVEN = [1.521, 2.081, 2.270, 2.647, 2.836, 3.021, 3.408, 3.564]      # cada golpe cambia la mano (6 ↔ 7)
T_2026 = 3.779; LATIDOS = [4.148, 4.264, 4.371, 4.479]; T_SLIDE = 4.821; T_LAND = 5.059
T_TIMIDO = 5.45; T_ONDA2 = 5.811; T_FIN = 6.026
FINAL = [6.026, 6.208, 6.391, 6.551, 6.769]
FUERTES = [.369, .772, 1.146, 2.081, 3.021, 4.148, 5.059, 5.811, 6.026]
TODOS = sorted(set(DIGITOS + VAIVEN + [T_2026] + LATIDOS + [T_SLIDE, T_LAND, 5.648, T_ONDA2, 5.927] + FINAL))
ANTES = .035                                                            # la imagen llega al golpe, no después

def desde(T, lista):
    """Segundos desde el último golpe de la lista (o None) y su índice."""
    ks = [i for i, t in enumerate(lista) if t - ANTES <= T]
    return (T - (lista[ks[-1]] - ANTES), ks[-1]) if ks else (None, -1)
def decae(T, lista, k=10.):
    d, _ = desde(T, lista); return math.exp(-d * k) if d is not None else 0.
def vaiven(T, lista):
    """+1 = mano del 6 arriba, −1 = mano del 7 arriba; cambia seco en cada golpe de la lista."""
    d, i = desde(T, lista)
    if d is None: return 0.
    cur = 1 if i % 2 == 0 else -1; prev = -cur if i > 0 else 0
    return prev + (cur - prev) * _ease_snap(d / .07)

def frame(T):
    pb = decae(T, FUERTES); rb = decae(T, TODOS, 8)                     # empujón (golpes fuertes) y rebote (todos)
    sec = 0 if T < VAIVEN[0] - ANTES else (1 if T < T_2026 - ANTES else (2 if T < T_LAND - ANTES else (3 if T < T_FIN - ANTES else 4)))
    if sec == 1:
        i = sum(1 for t in (2.081, 3.021) if t - ANTES <= T); s, ny = [(.80, 1250), (.92, 1190), (.84, 1230)][i]; col1, col2 = PAL[i]
    elif sec == 0: s, ny, (col1, col2) = .76 + .02 * T, 1300, PAL[4]
    elif sec == 2: s, ny = .74 + .03 * (T - T_2026), 1330; col1, col2 = ((52, 58, 110), (88, 70, 140))
    elif sec == 3: s, ny, (col1, col2) = .82, 1300, PAL[0]
    else: s, ny = .84, 1250; col1, col2 = PAL[3 if desde(T, FINAL)[1] % 2 else 1]
    s = round(s * (1 + .05 * pb), 2)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cx = cairo.Context(surf)
    fondo(cx, col1, col2, T * (3 if sec == 2 else 1))
    sq = rb
    nx = 540 + (4 * math.sin(T * 60) if sec == 2 else 0); nyb = ny + 34 * rb * s           # se agacha en cada golpe y vuelve
    g = vaiven(T, VAIVEN) if sec == 1 else (vaiven(T, FINAL) if sec == 4 else 0.)
    manos = {}
    for lado in (-1, 1):                                        # lado −1 = mano del 6 (izquierda de pantalla)
        sh = (nx + lado * 196 * s, nyb + 100 * s); el = (nx + lado * 262 * s, nyb + 400 * s)
        if sec == 0:                                            # cada cifra que aparece: las manitas dan un saltito
            dy = -60 * decae(T, DIGITOS, 9)
        elif sec == 2: dy = 10 + 8 * math.sin(T * 70 + lado) - 40 * decae(T, LATIDOS, 12)
        elif sec == 3:                                          # ¡brazos arriba en el golpe!
            u = _ease_snap((T - T_LAND + ANTES) / .07); dy = -600 * u + 30 * decae(T, [T_ONDA2, 5.927], 9); el = (nx + lado * (262 + 90 * u) * s, nyb + (400 - 260 * u) * s)
        else: dy = (-g if lado < 0 else g) * 150
        wr = (nx + lado * (335 + (40 if sec == 3 else 0)) * s, nyb + (340 + dy) * s)
        manos[lado] = (sh, el, wr)
    torso(cx, nx, nyb, s, sq)
    for lado in (-1, 1):
        sh, el, wr = manos[lado]; brazo(cx, sh, el, wr, s); mano_palma(cx, wr[0] + lado * 50 * s, wr[1] + 2 * s, s * 1.2, lado)
    c = surf_to_pil(surf)
    kind = {0: "nav_travieso", 2: "nav_susto"}.get(sec, "nav_feliz")
    if sec == 3 and T >= T_TIMIDO: kind = "nav_timido"                     # se pone tímido y orgulloso: ternura
    hd = cabeza(kind, s)
    tilt = -g * 9 if sec in (1, 4) else (0 if sec == 2 else 5 * (1 if desde(T, DIGITOS)[1] % 2 else -1) * (desde(T, DIGITOS)[1] >= 0))
    hw_, hh_ = hd.size; hd = hd.rotate(tilt, resample=Image.BICUBIC, expand=True)
    c.alpha_composite(hd, (int(nx - hd.width / 2), int(nyb + 22 * s - hh_ / 2 - hd.height / 2)))
    c.alpha_composite(cuello(nx, nyb, s))
    L, Rr = manos[-1][2], manos[1][2]
    if sec == 0:                                                # «2026» cifra a cifra, cada una en su golpe
        for i, ch in enumerate("2026"):
            d = T - (DIGITOS[i] - ANTES)
            if d >= 0:
                u = d / .12; k = 1 + .7 * (1 - ease(u))
                num(c, ch, 240 + i * 200, 640, 270, AMARILLO if ch == "6" else BLANCO, k=k, rot=-6 + 4 * i, alpha=clamp(u * 2))
    elif sec in (1, 4):                                         # balanza: el 6 a la izquierda, el 7 a la derecha
        up6 = (g + 1) / 2
        for ch, (x, y), up, col, lado in (("6", L, up6, BLANCO, -1), ("7", Rr, 1 - up6, AMARILLO, 1)):
            k = .74 + .58 * up + .12 * pb
            base = 330 * min(s, .86); sz = base * k; hw = sz * .3
            xx = nx + lado * max(abs(x + lado * 80 * s - nx), 175 * s + hw)
            xx = min(max(xx, 40 + hw), 925 - hw)
            yy = min(y - 120 * s - 120 * k, nyb - 40 * s - sz * .3)
            num(c, ch, xx, yy, base, col, k=k, rot=-lado * 10 * (2 * up - 1))
        if sec == 4:
            p4 = decae(T, FINAL)
            brillo(c, 540, 600, 420, .25 + .25 * p4, GOLD)
            num(c, "2027", 540, 600, 240, GOLD, k=1 + .12 * p4, rot=3 * g)
    elif sec == 2:                                              # «2026» gigante y entero: el 6 late en cada golpe… y el 7 lo empuja
        k_in = 1 + .45 * (1 - ease((T - T_2026 + ANTES) / .12))
        num(c, "202", 440, 700, 300, BLANCO, k=k_in)
        late = decae(T, LATIDOS + [T_SLIDE], 9)
        if T < T_SLIDE - ANTES:
            amp = 0 if T < LATIDOS[0] else 3 + 9 * (T - LATIDOS[0]) / (T_SLIDE - LATIDOS[0])
            brillo(c, 805, 700, 340, .25 + .35 * late)
            num(c, "6", 805 + amp * math.sin(T * 90), 700 + amp * .5 * math.cos(T * 77), 300, AMARILLO, k=k_in * (1 + .14 * late))
            if T >= LATIDOS[0] - ANTES: flecha_7(c, 805, 960, (T - LATIDOS[0]) / BT + 12)
        else:
            v = clamp((T - T_SLIDE + ANTES) / (T_LAND - T_SLIDE)); v = v ** 2.2      # acelera hasta el golpe
            brillo(c, 805, 700, 340, .45)
            cambio(c, 805, 700, 300, v)
    else:                                                       # sec 3: ¡IMPACTO! 2027 dorado
        t = T - T_LAND + ANTES
        brillo(c, 805, 700, 460, .8 * math.exp(-t * 2.5), GOLD)
        onda(c, 805, 700, t); onda(c, 540, 700, T - T_ONDA2 + ANTES, GOLD)
        k = 1 + .5 * math.exp(-t * 14) * math.cos(t * 40) + .1 * decae(T, [T_ONDA2, 5.927])
        num(c, "202", 440, 700, 300, (255, 248, 220), k=k)
        num(c, "7", 805, 700, 300, GOLD, k=k * 1.12, rot=-6 * math.exp(-t * 8))
        confeti(c, 540, 700, t, evita=(nx, nyb - 290 * s, 260 * s))
    if sec == 3: corazones(c, nx, nyb - 230 * s, T - T_LAND + ANTES)
    if sec == 4: confeti(c, 540, 700, T - T_LAND + ANTES, n=40, seed=11, evita=(nx, nyb - 290 * s, 260 * s))
    tl = T - T_LAND + ANTES
    if sec == 3 and tl < .09: c.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - tl / .09)))))
    elif pb > .35: c.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(45 * (pb - .35)))))
    c = temblor(c, T, [T_LAND - ANTES, T_ONDA2 - ANTES, T_FIN - ANTES])
    gancho(c)
    return c.convert("RGB")

def gancho(c):
    f = F(F_ANTON, 92); d = ImageDraw.Draw(c)
    for i, l in enumerate(("LE PREGUNTÉ A MI HIJO", "QUÉ AÑO VIENE…")):
        bb = d.textbbox((540, 0), l, font=f, anchor="mt"); y = 236 + i * 116
        d.rounded_rectangle((bb[0] - 26, y - 10, bb[2] + 26, y + 110), 22, fill=(255, 255, 255))
        d.text((540, y + 2), l, font=f, fill=OL, anchor="mt")

if __name__ == "__main__":
    out = os.path.join(HERE, "tmp_67"); os.makedirs(out, exist_ok=True)
    if sys.argv[1] == "still":
        for t in sys.argv[2:]: frame(float(t)).save(f"{out}/s_{t}.jpg", quality=88)
    else:
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", f"{out}/mudo.mp4"], stdin=subprocess.PIPE)
        for i in range(int(TOTAL * FPS)): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait()
