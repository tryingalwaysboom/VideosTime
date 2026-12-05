"""Story para la destacada «Día 3»: el Día 3 se publica al llegar a 8000 seguidores. Fondo nuevo: calle nevada de noche
con el buzón de Santa. Uso: python3 render_storyc9.py still 1 5 | info | video"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_d101 as V                      # mundo visual de la serie de Navidad (sala, ventana, luces, motas)
import importlib.util
from PIL import Image, ImageDraw

os.environ["GUION"] = "guion_dstoryc9"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dstoryc9")
_spec = importlib.util.spec_from_file_location("R2", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
R.LAY = V.R.LAY
R.GAP.clear(); R.GAP.update({"S02": .15, "S03": .15})
R.TL, R.TOTAL = R.timeline()
R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}
R.TOTAL = float(math.ceil(R.TL["S03"][1] + .1))                      # corte en seco, segundos enteros
TL, TOTAL, S, E = R.TL, R.TOTAL, R.S, R.E
# subtítulos con el estilo de la temporada y los tiempos de la story
_LIN, _R = V.LINEAS, V.R
V.LINEAS = R.LINEAS; V.R = R; CH = V.chunks(); V.R = _R; V.LINEAS = _LIN
W, H, FPS = V.W, V.H, V.FPS
ease, clamp, pop, u_, rotulo, paste_rot, sombra = V.ease, V.clamp, V.pop, V.u_, V.rotulo, V.paste_rot, V.sombra
OL, AMA, ROJO, CREMA, PIZ2 = V.OL, V.AMA, V.ROJO, V.CREMA, V.PIZ2
ROSA = (232, 85, 109)
TMP = os.path.join(HERE, "tmp_storyc9"); os.makedirs(TMP, exist_ok=True)

def WW(lid, sub, n=0):
    cap = next(l[3] for l in R.LINEAS if l[0] == lid).split()
    hits = [i for i, w in enumerate(cap) if w.strip("¿¡«*,.…!?:").lower().startswith(sub.lower())]
    return R.word_times(lid, cap)[hits[n]][0]

def caption(c, T):
    _ch = V.CH; V.CH = CH; V.draw_caption(c, T); V.CH = _ch

# ---------------------------------------------------------------- escenas del Día 17 con tiempo remapeado
_ST = [t for t, f in V.SCENES]
def d17(Tp):
    i = max(j for j, t in enumerate(_ST) if Tp >= t); t0, fn = V.SCENES[i]; return fn(Tp, t0)

def remap(T, anchors):
    for (a, x), (b, y) in zip(anchors[:-1], anchors[1:]):
        if T < b: return x + (y - x) * clamp((T - a) / max(.01, b - a))
    return anchors[-1][1]

def talk(l, T): return S(l) <= T < E(l)
def mateo(c, kind, hx, hy, s, T, lid=None):
    hab = lid is not None and talk(lid, T)
    V.put(c, f"mateo_{kind}_hab" if hab else f"mateo_{kind}", hx, hy + 498 * s, s)
    if hab: V.mouth(c, hx, hy + 150 * s, T, True, int(26 * s))

def corazon(d, cx, cy, r, col):
    d.ellipse((cx - r, cy - r * .8, cx, cy + r * .2), fill=col); d.ellipse((cx, cy - r * .8, cx + r, cy + r * .2), fill=col)
    d.polygon([(cx - r * .97, cy - r * .15), (cx + r * .97, cy - r * .15), (cx, cy + r)], fill=col)


from PIL import ImageFilter
ORO, ROJO_N, VERDE_N, NOCHE = V.ORO, V.ROJO_N, V.VERDE_N, V.NOCHE

def sobre_santa(c, x, y, s, rot, T, brillo=1.0):
    if s < .08: return
    """Sobre cerrado con «SANTA», sello de corazón y resplandor dorado (no se ve nada de lo que lleva dentro)."""
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((x - 300 * s, y - 260 * s, x + 300 * s, y + 260 * s), fill=ORO + (int(90 * brillo * (.8 + .2 * math.sin(T * 4))),))
    c.alpha_composite(g.filter(ImageFilter.GaussianBlur(60)))
    lay = Image.new("RGBA", (int(420 * s), int(300 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); w, h = lay.width, lay.height
    d.rounded_rectangle((6, 6, w - 6, h - 6), int(16 * s), fill=(253, 246, 228), outline=OL, width=max(4, int(7 * s)))
    d.line([(8, 10), (w / 2, h * .56), (w - 8, 10)], fill=OL, width=max(3, int(6 * s)), joint="curve")
    corazon(d, w / 2, h * .56, 30 * s, ROJO_N)
    d.text((w / 2, h * .84), "SANTA", font=V.font(V.F_BAL, int(52 * s)), fill=ROJO_N, anchor="mm")
    paste_rot(c, lay, x, y, 1.0, rot)

def nieve(c, T, n=40, seed=7):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = random.Random(seed)
    for i in range(n):
        x0, y0, sp, rr = r.uniform(0, W), r.uniform(0, H), r.uniform(60, 140), r.uniform(4, 10)
        x = x0 + 30 * math.sin(T * 1.3 + i); y = (y0 + T * sp) % H
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 255, 255, 210))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1)))

def sala(kind, hx, hy, s, T, lid=None, blur=7):
    c = V._sala(blur).copy(); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); V.luces(ImageDraw.Draw(lay), V.ARBOL, T, 13)
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3 + blur * .4)))
    if kind is None: return c
    hab = lid is not None and talk(lid, T)
    V.put(c, f"nav_{kind}_hab" if hab else f"nav_{kind}", hx, hy + 498 * s, s)
    if hab: V.mouth(c, hx, hy + 150 * s, T, True, int(26 * s))
    return c


PERF = Image.open(os.path.join(HERE, "story", "perfil_mateo_2461.jpg")).convert("RGBA")
def telefono(w):
    """Móvil con la captura real del perfil nuevo dentro (pantalla blanca, marco oscuro)."""
    sc = PERF.resize((w, int(PERF.height * w / PERF.width)), Image.LANCZOS)
    ph = Image.new("RGBA", (w + 60, int(sc.height * 1.9) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(ph)
    d.rounded_rectangle((0, 0, ph.width - 1, ph.height - 1), 60, fill=(28, 28, 36))
    d.rounded_rectangle((30, 30, ph.width - 31, ph.height - 31), 36, fill=(255, 255, 255))
    d.rounded_rectangle((ph.width / 2 - 70, 42, ph.width / 2 + 70, 62), 10, fill=(28, 28, 36))
    ph.alpha_composite(sc, (30, 110))
    for i in range(6):                                    # cuadrícula vacía de vídeos (la cuenta aún no tiene)
        x = 30 + (i % 3) * (w // 3); y = 110 + sc.height + 40 + (i // 3) * 230
        d.rectangle((x + 4, y, x + w // 3 - 4, y + 222), fill=(238, 238, 244))
    return ph, sc.height
_PH, _SCH = telefono(760)
def paste_phone(c, x, y, k, rot=0):
    if k > .05: sombra(c, (x - 410 * k, y - 0, x + 410 * k, y + 20), 20, 0, 1); paste_rot(c, _PH, x, y, k, rot)

def chispas_oro(c, T, t0, x, y, n=10, R_=330, seed=3):
    if T < t0: return
    d = ImageDraw.Draw(c); r = random.Random(seed); u = T - t0
    for i in range(n):
        a = r.uniform(0, 2 * math.pi); v = min(1, u * 2.2); rr = R_ * v * r.uniform(.7, 1.1); s = 26 * max(0, 1 - u / 1.6)
        if s > 2: V.estrella(c, x + math.cos(a) * rr, y + math.sin(a) * rr, s, ORO, 20 * u + i * 30)


META, AHORA = 5000, 2461
def barra(c, cx, cy, w, frac, T, etiqueta=True):
    """Barra de progreso hacia 1000 con regalo en la meta."""
    h = 70; d = ImageDraw.Draw(c); x0 = cx - w / 2
    d.rounded_rectangle((x0 - 8, cy - h / 2 - 8, x0 + w + 8, cy + h / 2 + 8), 44, fill=OL)
    d.rounded_rectangle((x0, cy - h / 2, x0 + w, cy + h / 2), 36, fill=(70, 70, 110))
    fw = max(h, w * frac)
    d.rounded_rectangle((x0, cy - h / 2, x0 + fw, cy + h / 2), 36, fill=ORO)
    d.rounded_rectangle((x0 + 10, cy - h / 2 + 8, x0 + fw - 10, cy - h / 2 + 22), 8, fill=(255, 236, 170))
    for i in range(8):                       # rayas que se mueven dentro del relleno
        xx = x0 + ((T * 120 + i * 90) % (fw + 60)) - 30
        if x0 + 20 < xx < x0 + fw - 30: d.line([(xx, cy + h / 2 - 6), (xx + 30, cy - h / 2 + 6)], fill=(255, 210, 90), width=10)
    if etiqueta:
        d.text((x0 + w + 80, cy), "5000", font=V.font(V.F_BAL, 56), fill=CREMA, anchor="mm", stroke_width=6, stroke_fill=OL)
    return x0 + fw

def flecha_compartir(c, cx, cy, s, T):
    """Icono de compartir (flecha curva) dentro de un círculo blanco."""
    lay = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse((10, 10, 290, 290), fill=CREMA, outline=OL, width=10)
    d.polygon([(165, 70), (245, 145), (165, 220), (165, 180), (110, 178), (78, 200), (70, 230), (62, 190), (85, 128), (130, 112), (165, 112)], fill=ROJO_N, outline=OL)
    paste_rot(c, lay, cx, cy, s, 0)


from functools import lru_cache
@lru_cache(maxsize=4)
def _calle(blur=0):
    """Fondo nuevo: calle de noche nevando — cielo degradado, luna, casitas con ventanas encendidas, nieve en el suelo."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    for y in range(0, 1300, 4):
        k = y / 1300; d.rectangle((0, y, W, y + 4), fill=(int(22 + 40 * k), int(26 + 50 * k), int(70 + 70 * k)))
    r = random.Random(11)
    for _ in range(60):
        x, y = r.uniform(0, W), r.uniform(0, 700); rr = r.uniform(2, 5); d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 250, 220))
    d.ellipse((760, 150, 920, 310), fill=(255, 246, 200)); d.ellipse((800, 140, 960, 300), fill=(30, 36, 86))
    casas = [(-40, 760, 300, (150, 70, 70)), (240, 820, 270, (70, 100, 150)), (490, 740, 300, (120, 90, 140)), (770, 800, 340, (80, 120, 100))]
    for x, y, w, col in casas:
        d.polygon([(x - 20, y), (x + w / 2, y - 170), (x + w + 20, y)], fill=(235, 240, 250), outline=OL)
        d.rectangle((x, y, x + w, 1320), fill=col, outline=OL, width=6)
        for i in range(2):
            for j in range(3):
                wx, wy = x + 40 + i * (w - 140), y + 60 + j * 150
                if wy + 90 < 1300: d.rounded_rectangle((wx, wy, wx + 60, wy + 90), 8, fill=(255, 210, 110), outline=OL, width=4)
    d.rectangle((0, 1290, W, H), fill=(236, 242, 252)); d.rectangle((0, 1290, W, 1310), fill=(200, 214, 236))
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im

def buzon(c, x, y, s, T, sobre=1.0):
    """Buzón rojo «CORREO DE SANTA» (centro de la boca en x, y); el sobre del Día 3 asoma por la ranura."""
    lay = Image.new("RGBA", (520, 900), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((225, 560, 295, 890), fill=(60, 60, 70), outline=OL, width=6)
    d.rounded_rectangle((40, 120, 480, 600), 70, fill=ROJO_N, outline=OL, width=10)
    d.pieslice((40, 20, 480, 260), 180, 360, fill=ROJO_N, outline=OL, width=10); d.rectangle((50, 135, 470, 160), fill=ROJO_N)
    d.rounded_rectangle((100, 190, 420, 236), 20, fill=OL)
    d.rounded_rectangle((90, 300, 430, 520), 24, fill=CREMA, outline=OL, width=6)
    d.text((260, 360), "CORREO", font=V.font(V.F_BAL, 58), fill=ROJO_N, anchor="mm"); d.text((260, 450), "DE SANTA", font=V.font(V.F_BAL, 58), fill=ROJO_N, anchor="mm")
    d.ellipse((110, 30, 410, 80), fill=(245, 248, 255), outline=OL, width=5)
    if sobre > 0:
        e = Image.new("RGBA", (300, 200), (0, 0, 0, 0)); de = ImageDraw.Draw(e)
        de.rounded_rectangle((4, 4, 296, 196), 14, fill=(253, 246, 228), outline=OL, width=6)
        de.text((150, 62), "DÍA 3", font=V.font(V.F_BAL, 64), fill=ROJO_N, anchor="mm")
        up = int(130 * sobre + 8 * math.sin(T * 6))
        if up > 4: lay.alpha_composite(e.crop((0, 0, 300, min(200, up + 26))), (110, 210 - up))
        d.rounded_rectangle((100, 208, 420, 236), 14, fill=OL)
    paste_rot(c, lay, x, y + 330 * s, s, 2 * math.sin(T * 2))

def sobre_grande(c, x, y, s, T, sello=0.0):
    """Sobre del Día 3 cerrado; el sello de lacre con «8000» cae al decir el número."""
    lay = Image.new("RGBA", (820, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((8, 8, 812, 552), 34, fill=(253, 246, 228), outline=OL, width=12)
    d.line([(14, 18), (410, 300), (806, 18)], fill=OL, width=10, joint="curve")
    d.text((410, 475), "DÍA 3", font=V.font(V.F_BAL, 120), fill=ROJO_N, anchor="mm", stroke_width=5, stroke_fill=OL)
    paste_rot(c, lay, x, y, s, -2 + 1.5 * math.sin(T * 2.5))
    if sello > .02:
        g = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); dg = ImageDraw.Draw(g)
        pts = [(150 + (128 + 12 * math.sin(i * 1.7)) * math.cos(i * math.pi / 9), 150 + (128 + 12 * math.sin(i * 1.7)) * math.sin(i * math.pi / 9)) for i in range(18)]
        dg.polygon(pts, fill=(196, 30, 52), outline=OL); dg.ellipse((45, 45, 255, 255), outline=(150, 20, 40), width=8)
        dg.text((150, 128), "8000", font=V.font(V.F_BAL, 72), fill=CREMA, anchor="mm"); dg.text((150, 192), "SEGUIDORES", font=V.font(V.F_BAL, 26), fill=CREMA, anchor="mm")
        caida = (1 - sello) * -260
        paste_rot(c, g, x, y - 30 * s + caida, s * (1.3 - .5 * sello), 8 * (1 - sello))

def nav(c, kind, hx, hy, s, T, lid):
    hab = talk(lid, T); V.put(c, f"nav_{kind}_hab" if hab else f"nav_{kind}", hx, hy + 498 * s, s)
    if hab: V.mouth(c, hx, hy + 150 * s, T, True, int(26 * s))

def candado(c, x, y, s, T, abierto=0.0, temblor=0.0, etiqueta=False):
    """Candado dorado con ojo de cerradura; «abierto» levanta el arco."""
    sh = temblor * 10 * math.sin(T * 40)
    lay = Image.new("RGBA", (300, 380), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    up = 70 * abierto
    d.arc((70, 20 - up, 230, 200 - up), 180, 360, fill=OL, width=46); d.arc((78, 28 - up, 222, 192 - up), 180, 360, fill=(200, 200, 215), width=30)
    if abierto < .5:
        d.line([(84, 110 - up), (84, 150)], fill=(200, 200, 215), width=30)
    d.line([(216, 110 - up), (216, 150)], fill=(200, 200, 215), width=30)
    d.rounded_rectangle((30, 140, 270, 360), 40, fill=ORO, outline=OL, width=9)
    d.rounded_rectangle((50, 158, 250, 190), 14, fill=(255, 236, 170))
    d.ellipse((128, 210, 172, 254), fill=OL); d.polygon([(138, 240), (162, 240), (170, 310), (130, 310)], fill=OL)
    paste_rot(c, lay, x + sh, y, s, 4 * temblor * math.sin(T * 33))
    if etiqueta:
        tg = Image.new("RGBA", (420, 150), (0, 0, 0, 0)); dt = ImageDraw.Draw(tg)
        dt.polygon([(60, 10), (410, 10), (410, 140), (60, 140), (10, 75)], fill=(253, 246, 228), outline=OL)
        dt.line([(60, 10), (410, 10), (410, 140), (60, 140), (10, 75), (60, 10)], fill=OL, width=7)
        dt.text((235, 52), "8000", font=V.font(V.F_BAL, 64), fill=ROJO_N, anchor="mm"); dt.text((235, 108), "SEGUIDORES", font=V.font(V.F_BAL, 36), fill=OL, anchor="mm")
        paste_rot(c, tg, x, y + 300 * s, etiqueta * 1.2, -6 + 3 * math.sin(T * 3))


T2 = S("S02") - .1; T3 = S("S03") - .1
TSHH = WW("S01", "Shh") - .1; T8 = WW("S02", "8000") - .1; TSIG = WW("S03", "Sígueme") - .1; TCOM = WW("S03", "comparte") - .1

def sc_buzon(T):
    """«¿Has venido a por el día 3? ¡Shh… todavía está guardado!»: buzón de Santa con el sobre del Día 3 asomando; Mateo
    se asoma por detrás; en «Shh» el sobre se esconde dentro y Mateo pone cara de susto."""
    c = _calle().copy(); nieve(c, T, 46, 3)
    esc = ease(u_(T, TSHH, .35))
    buzon(c, 400, 640, 1.05, T, sobre=1 - esc)
    nav(c, "feliz" if T < TSHH else "susto", 820, 820 - 60 * ease(u_(T, 0, .5)), .62, T, "S01")
    kr = pop(T, .05, .3)
    if kr > 0: rotulo(c, "¿BUSCAS EL DÍA 3?", 540, 300, 96, ROJO_N, CREMA, -4, k=kr)
    if T >= TSHH: rotulo(c, "¡SHH!", 800, 500, 90, ORO, OL, 6, k=pop(T, TSHH, .25))
    return V.view(c, 540, 900, 1.0 + .06 * ease(u_(T, 0, TSHH)))

def sc_publica(T):
    """«El día 3 se publica en cuanto lleguemos a 8000 seguidores.»: el sobre del Día 3 en grande; en «8000» le cae el sello."""
    c = _calle(12).copy(); V.oscurecer(c, NOCHE, 50); nieve(c, T, 30, 8)
    k = pop(T, T2, .35); sobre_grande(c, 540, 860, .01 + .99 * k, T, sello=ease(u_(T, T8, .3)))
    if T >= T8: chispas_oro(c, T, T8 + .25, 540, 900, 12, 380, 6)
    kr = pop(T, T2 + .1, .25)
    if kr > 0: rotulo(c, "SE PUBLICA CON…", 540, 330, 92, ORO, OL, -3, k=kr)
    return c

def sc_sigue(T):
    """«Sígueme para no perdértelo… ¡y comparte el día 2 con un amigo!»: Mateo feliz delante del buzón; botón Seguir
    en «sígueme»; en «comparte» aparece el icono de compartir con la etiqueta «DÍA 2»."""
    c = _calle(6).copy(); V.oscurecer(c, NOCHE, 25); nieve(c, T, 40, 5)
    nav(c, "feliz", 640, 760, .78, T, "S03")
    kb = pop(T, TSIG, .3)
    if kb > 0:
        b = Image.new("RGBA", (560, 150), (0, 0, 0, 0)); db = ImageDraw.Draw(b)
        db.rounded_rectangle((0, 0, 559, 149), 75, fill=(254, 44, 85), outline=OL, width=7)
        db.text((280, 76), "+ Seguir", font=V.font(V.F_BAL, 76), fill=(255, 255, 255), anchor="mm")
        paste_rot(c, b, 540, 400, kb * (1 + .05 * max(0, math.sin(T * 7))), 0)
    kc = pop(T, TCOM, .3)
    if kc > 0:
        flecha_compartir(c, 220, 620, .75 * kc, T)
        rotulo(c, "DÍA 2", 220, 790, 70, ROJO_N, CREMA, -5, k=kc)
        rotulo(c, "A UN AMIGO", 220, 900, 52, ORO, OL, 4, k=kc)
    return c

SCENES = [(0, sc_buzon), (T2, sc_publica), (T3, sc_sigue)]
IMPACTS = [TSHH, T8, TCOM]

TW = .16
def frame(T):
    idx = max(i for i, (t, f) in enumerate(SCENES) if T >= t)
    t0, fn = SCENES[idx]; c = fn(T); u = (T - t0) / TW
    if idx > 0 and u < 1:                   # barrido rápido (nunca fundido a negro)
        e = ease(u); prev = SCENES[idx - 1][1](T); k = int(2 + 20 * math.sin(V.PI_ * u))
        cv = Image.new("RGBA", (W, H), PIZ2 + (255,))
        cv.alpha_composite(V.hblur(prev, k), (int(-W * e), 0)); cv.alpha_composite(V.hblur(c, k), (int(W * (1 - e)), 0)); c = cv
    amp = sum(14 * math.exp(-(T - ti) * 7) for ti in IMPACTS if 0 <= T - ti < .6)
    if amp > .6:
        zz = 1.035; cc = c.resize((int(W * zz), int(H * zz)), Image.BILINEAR)
        ox = (cc.width - W) / 2 + amp * math.sin(T * 95); oy = (cc.height - H) / 2 + amp * math.cos(T * 71)
        c = cc.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
    caption(c, T)
    return c.convert("RGB")

SFX = os.path.join(HERE, "..", "descargas", "mateo_sfx")
def sx(n): return os.path.join(SFX, n + ".mp3")
def video(out):
    mudo = os.path.join(TMP, "mudo.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", mudo], stdin=subprocess.PIPE)
    for f in range(int(round(TOTAL * FPS))): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); p.wait()
    ins, flt = [], []
    for i, lid in enumerate(TL):
        ins += ["-i", os.path.join(R.VOZ, lid + ".wav")]; ms = max(0, int(TL[lid][0] * 1000))
        flt.append(f"[{i}:a]aresample=48000,afade=t=in:d=0.012,adelay={ms}|{ms},apad[a{i}]")
    n = len(TL)
    efx = [(sx("brillo"), .05, -13), (sx("brillo"), T8, -11), (sx("brillo"), TSIG, -12), (sx("resultado"), TCOM, -12)]
    for j, (pth, t, db) in enumerate(efx):
        ins += ["-i", pth]; ms = max(0, int(t * 1000))
        flt.append(f"[{n + j}:a]aresample=48000,loudnorm=I=-25:TP=-6,aresample=48000,volume={db}dB,adelay={ms}|{ms},apad[s{j}]")
    flt.append("".join(f"[a{i}]" for i in range(n)) + "".join(f"[s{j}]" for j in range(len(efx))) +
               f"amix=inputs={n + len(efx)}:normalize=0:duration=longest,atrim=0:{TOTAL:.2f},loudnorm=I=-15:TP=-1.5,aresample=48000[mx]")
    wav = os.path.join(TMP, "mezcla.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(flt), "-map", "[mx]", "-ac", "2", wav], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "22",
                    "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-t", f"{TOTAL:.2f}", "-movflags", "+faststart", out], check=True)

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "still":
        for t in sys.argv[2:]: frame(float(t)).save(os.path.join(TMP, f"f_{float(t):05.2f}.jpg"), quality=86)
    elif cmd == "info":
        print({k: [round(a, 2), round(b, 2)] for k, (a, b) in TL.items()}, round(TOTAL, 2), [round(t, 2) for t, f in SCENES])
    else: video(os.path.join(HERE, "story_mateo_destacada_dia3.mp4"))
