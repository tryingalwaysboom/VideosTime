"""Story meta 5000 para las OTRAS cuentas: jardín nevado al atardecer con muñeco de nieve, termómetro de amigos,
buscador que escribe @mateo.escribe y regalo que se abre. Distinta de la de @mateo.escribe. Uso: python3 render_storyc7.py still 1 5 | info | video"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_d101 as V                      # mundo visual de la serie de Navidad (sala, ventana, luces, motas)
import importlib.util
from PIL import Image, ImageDraw

os.environ["GUION"] = "guion_dstoryc7"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dstoryc7")
_spec = importlib.util.spec_from_file_location("R2", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
R.LAY = V.R.LAY
R.GAP.clear(); R.GAP.update({"S02": .3, "S03": .3})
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
TMP = os.path.join(HERE, "tmp_storyc7"); os.makedirs(TMP, exist_ok=True)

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
def _jardin(blur=0):
    """Fondo nuevo, solo de esta story: jardín nevado al ATARDECER (cielo naranja-rosa, sol bajo), valla de madera, pinos,
    casa con chimenea humeando a lo lejos y suelo de nieve con huellas."""
    import numpy as np
    y = np.linspace(0, 1, H)[:, None]
    a, b, c_ = np.array((255, 170, 110)), np.array((246, 120, 140)), np.array((130, 90, 170))
    g = np.where(y < .35, c_ + (b - c_) * (y / .35), b + (a - b) * np.clip((y - .35) / .3, 0, 1))
    im = Image.fromarray(np.repeat(g[:, None, :], W, 1).reshape(H, W, 3).astype("uint8")).convert("RGBA"); d = ImageDraw.Draw(im)
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(halo).ellipse((80, 720, 480, 1120), fill=(255, 230, 160, 140))
    im.alpha_composite(halo.filter(ImageFilter.GaussianBlur(60)))
    d.ellipse((190, 830, 370, 1010), fill=(255, 236, 170))
    d.polygon([(0, 1060), (300, 960), (640, 1030), (1080, 940), (1080, 1300), (0, 1300)], fill=(240, 214, 226))
    d.rectangle((700, 860, 940, 1060), fill=(170, 90, 80), outline=OL, width=5)
    d.polygon([(680, 870), (820, 760), (960, 870)], fill=(250, 248, 255), outline=OL)
    d.rectangle((880, 740, 912, 820), fill=(120, 70, 60), outline=OL, width=4)
    for k in range(4): d.ellipse((880 + k * 14, 690 - k * 40, 930 + k * 18, 730 - k * 40), fill=(250, 240, 245, 200))
    d.rectangle((740, 920, 790, 970), fill=(255, 214, 120), outline=OL, width=4); d.rectangle((850, 920, 900, 970), fill=(255, 214, 120), outline=OL, width=4)
    for x in (40, 1020, 600):
        d.polygon([(x - 80, 1200), (x, 940), (x + 80, 1200)], fill=(46, 120, 90), outline=OL)
        d.polygon([(x - 56, 1050), (x, 940), (x + 56, 1050)], fill=(252, 250, 255))
    d.rectangle((0, 1150, W, H), fill=(250, 246, 252))
    for x in range(0, W, 70):
        d.rectangle((x + 8, 1080, x + 36, 1200), fill=(190, 130, 90), outline=OL, width=3)
        d.polygon([(x + 8, 1080), (x + 22, 1058), (x + 36, 1080)], fill=(250, 248, 255), outline=OL)
    d.rectangle((0, 1110, W, 1124), fill=(170, 110, 76)); d.rectangle((0, 1160, W, 1174), fill=(170, 110, 76))
    r = random.Random(8)
    for i in range(14):
        x, yy = r.uniform(80, 1000), 1300 + i * 45
        d.ellipse((x - 18, yy, x + 6, yy + 14), fill=(222, 218, 236)); d.ellipse((x + 18, yy + 22, x + 42, yy + 36), fill=(222, 218, 236))
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im

def muneco(c, x, y, s, T, cartel=None, k_cartel=0):
    """Muñeco de nieve con bufanda roja, gorro y brazos de rama."""
    d = ImageDraw.Draw(c)
    for (dy, r) in ((300, 170), (90, 125), (-90, 90)):
        d.ellipse((x - r * s, y + (dy - r) * s, x + r * s, y + (dy + r) * s), fill=(252, 252, 255), outline=OL, width=max(4, int(7 * s)))
    hy = y - 90 * s
    for ex in (-32, 32): d.ellipse((x + ex * s - 9 * s, hy - 25 * s, x + ex * s + 9 * s, hy - 7 * s), fill=OL)
    d.polygon([(x, hy), (x + 70 * s, hy + 12 * s), (x, hy + 22 * s)], fill=(245, 140, 50), outline=OL)
    for i in range(5): d.ellipse((x - 40 * s + i * 20 * s, hy + 40 * s - abs(i - 2) * 6 * s, x - 32 * s + i * 20 * s, hy + 48 * s - abs(i - 2) * 6 * s), fill=OL)
    d.rectangle((x - 105 * s, hy - 120 * s, x + 105 * s, hy - 100 * s), fill=VERDE_N, outline=OL, width=5)
    d.rectangle((x - 70 * s, hy - 230 * s, x + 70 * s, hy - 110 * s), fill=VERDE_N, outline=OL, width=5)
    d.rectangle((x - 120 * s, hy + 75 * s, x + 120 * s, hy + 115 * s), fill=ROJO_N, outline=OL, width=5)
    d.rectangle((x + 40 * s, hy + 100 * s, x + 85 * s, hy + 220 * s), fill=ROJO_N, outline=OL, width=5)
    ang = .25 * math.sin(T * 3)
    for lado in (-1, 1):
        x0, y0 = x + lado * 110 * s, y + 70 * s; x1, y1 = x0 + lado * 150 * s, y0 - 100 * s - lado * 30 * s * ang
        d.line([(x0, y0), (x1, y1)], fill=(110, 74, 54), width=max(6, int(12 * s)))
        d.line([(x1 - lado * 40 * s, y1 + 20 * s), (x1 + lado * 10 * s, y1 - 40 * s)], fill=(110, 74, 54), width=max(4, int(8 * s)))

def jardin(kind, hx, hy, s, T, lid=None, blur=0):
    c = _jardin(blur).copy(); nieve(c, T, 30, 17)
    if kind is None: return c
    hab = lid is not None and talk(lid, T)
    V.put(c, f"nav_{kind}_hab" if hab else f"nav_{kind}", hx, hy + 498 * s, s)
    if hab: V.mouth(c, hx, hy + 150 * s, T, True, int(26 * s))
    return c

TCUE = WW("S01", "cuenta") - .15
def sc_muneco(T):
    """«Mira, muñeco… ¡ya tengo mi propia cuenta!»: Mateo le enseña algo al muñeco de nieve; en «cuenta» aparece su avatar en una tarjetita."""
    c = jardin(None, 0, 0, 1, T)
    muneco(c, 760, 900, .95, T)
    hab = talk("S01", T); salto = 22 * abs(math.sin((T - TCUE) * 8)) if T >= TCUE else 0
    V.put(c, "nav_feliz_hab" if hab else "nav_feliz", 320, 1000 - salto + 498 * .95, .95)
    if hab: V.mouth(c, 320, 1000 - salto + 150 * .95, T, True, int(26 * .95))
    k = pop(T, TCUE, .3)
    if k > 0:
        av = PERF.crop((740, 30, 1060, 350)).resize((220, 220), Image.LANCZOS)
        tj = Image.new("RGBA", (280, 330), (0, 0, 0, 0)); dt = ImageDraw.Draw(tj)
        dt.rounded_rectangle((0, 0, 279, 329), 36, fill=(253, 246, 228), outline=OL, width=7); tj.alpha_composite(av, (30, 24))
        dt.text((140, 290), "¡MÍA!", font=V.font(V.F_BAL, 46), fill=ROJO_N, anchor="mm")
        paste_rot(c, tj, 560, 650 + 10 * math.sin(T * 4), k, -8)
    kr = pop(T, .1, .25)
    if kr > 0: rotulo(c, "«MIRA, MUÑECO…»", 540, 300, 84, CREMA, OL, -3, k=kr)
    kc = pop(T, TCUE, .25)
    if kc > 0: rotulo(c, "¡YA TENGO MI CUENTA!", 540, 420, 70, ROJO_N, CREMA, 3, k=kc)
    return c

T2 = S("S02") - .12; T5K = WW("S02", "5000") - .12
def sc_termo(T):
    """«Y ya son más de 2400 amigos. Ahora quiere llegar a 5000.»: termómetro vertical de amigos que se llena hasta 2461 de 5000."""
    c = jardin(None, 0, 0, 1, T, blur=8); V.oscurecer(c, NOCHE, 50)
    x0, x1, yb, yt = 440, 640, 1240, 560; d = ImageDraw.Draw(c)
    d.rounded_rectangle((x0 - 10, yt - 10, x1 + 10, yb + 10), 110, fill=OL); d.rounded_rectangle((x0, yt, x1, yb), 100, fill=(253, 246, 228))
    frac = (2461 / 5000) * ease(u_(T, T2 + .2, 1.4)); yf = yb - (yb - yt - 40) * frac
    d.rounded_rectangle((x0 + 18, min(yf, yb - 60), x1 - 18, yb - 18), 82, fill=ROJO_N)
    for i, v in enumerate((1000, 2000, 3000, 4000, 5000)):
        yy = yb - (yb - yt - 40) * v / 5000; d.line([(x1 + 14, yy), (x1 + 50, yy)], fill=OL, width=6)
        d.text((x1 + 64, yy), str(v), font=V.font(V.F_BAL, 40), fill=CREMA, anchor="lm", stroke_width=5, stroke_fill=OL)
    V.tiza(c, str(int(5000 * frac)), x0 - 140, yf, 62, ORO, 0, f=V.F_BAL, stroke=3, borde=True)
    kr = pop(T, WW("S02", "amigos") - .15, .25)
    if kr > 0: rotulo(c, "+2400 AMIGOS", 540, 330, 92, ORO, OL, -3, k=kr)
    kk = pop(T, T5K, .25)
    if kk > 0: V.estrella(c, 540, yt - 30, 70 * kk * (1 + .1 * math.sin(T * 8)), ORO, 10 * math.sin(T * 2))
    return c

T3 = S("S03") - .12; TEN = WW("S03", "@mateo") - .15; TCOM = WW("S03", "compárteme") - .15
def sc_busca(T):
    """«¿Me ayudas…? Sígueme en @mateo.escribe…»: buscador que escribe @mateo.escribe letra a letra y luego el perfil con aro en «Seguir»."""
    c = jardin(None, 0, 0, 1, T, blur=10); V.oscurecer(c, NOCHE, 60)
    txt = "@mateo.escribe"; n = int(clamp((T - TEN) / 1.2) * len(txt)) if T >= TEN else 0
    bar = Image.new("RGBA", (900, 130), (0, 0, 0, 0)); db = ImageDraw.Draw(bar)
    db.rounded_rectangle((0, 0, 899, 129), 64, fill=(255, 255, 255), outline=OL, width=7)
    db.ellipse((40, 34, 92, 86), outline=(120, 120, 130), width=8); db.line([(84, 80), (106, 102)], fill=(120, 120, 130), width=9)
    db.text((140, 65), txt[:n] if n else "Buscar", font=V.font(V.F_BAL, 56), fill=OL if n else (160, 160, 170), anchor="lm")
    if n and int(T * 3) % 2 == 0: bb = db.textbbox((140, 65), txt[:n], font=V.font(V.F_BAL, 56), anchor="lm"); db.line([(bb[2] + 6, 36), (bb[2] + 6, 94)], fill=OL, width=5)
    paste_rot(c, bar, 540, 520, pop(T, T3, .3), 0)
    if T >= TEN + 1.3:
        kp = pop(T, TEN + 1.3, .3); paste_phone(c, 540, 1000, .82 * kp, 0)
        sx = 760 / PERF.width; k_ = .82; ox = 540 - _PH.width * k_ / 2; oy = 1000 - _PH.height * k_ / 2
        x0, y0, x1, y1 = [ox + (30 + v * sx) * k_ if i % 2 == 0 else oy + (110 + v * sx) * k_ for i, v in enumerate((36, 392, 456, 512))]
        dd = ImageDraw.Draw(c); u = ((T - TEN) % .9) / .9; g = 8 + 30 * u
        dd.rounded_rectangle((x0 - g, y0 - g, x1 + g, y1 + g), int(36 + g), outline=ORO + (int(255 * (1 - u)),), width=9)
    kr = pop(T, T3 + .05, .25)
    if kr > 0: rotulo(c, "¿ME AYUDAS?", 540, 300, 96, ROJO_N, CREMA, -3, k=kr)
    return c

def sc_regalo(T):
    """«…y compárteme con alguien que quieras.»: un regalo que se abre y salen corazones y estrellas; rótulo «¡COMPÁRTEME!»."""
    c = jardin("feliz", 760, 1040, .62, T, "S03")
    u = ease(u_(T, TCOM + .3, .6)); d = ImageDraw.Draw(c); x, y = 380, 1050
    d.rectangle((x - 150, y - 60, x + 150, y + 170), fill=ROJO_N, outline=OL, width=7); d.rectangle((x - 22, y - 60, x + 22, y + 170), fill=ORO)
    tapa = Image.new("RGBA", (360, 90), (0, 0, 0, 0)); dt = ImageDraw.Draw(tapa)
    dt.rectangle((0, 20, 359, 89), fill=ROJO_N, outline=OL, width=7); dt.rectangle((158, 20, 202, 89), fill=ORO)
    dt.ellipse((120, 0, 180, 40), fill=ORO, outline=OL, width=4); dt.ellipse((180, 0, 240, 40), fill=ORO, outline=OL, width=4)
    paste_rot(c, tapa, x - 60 * u, y - 100 - 220 * u, 1.0, 35 * u)
    if u > 0:
        r = random.Random(3); uu = T - TCOM - .3
        for i in range(14):
            a = r.uniform(-2.7, -.4); v = min(1, uu * 1.1) * r.uniform(.6, 1); px = x + math.cos(a) * 400 * v; py = y - 80 + math.sin(a) * 520 * v
            corazon(d, px, py, 26, (ROJO_N, (255, 150, 180), ORO)[i % 3]) if i % 2 else V.estrella(c, px, py, 26, ORO, 20 * uu)
    kr = pop(T, TCOM, .25)
    if kr > 0: rotulo(c, "¡COMPÁRTEME!", 540, 300, 100, ROJO_N, CREMA, -4, k=kr)
    kq = pop(T, WW("S03", "quieras") - .15, .25)
    if kq > 0: rotulo(c, "@mateo.escribe", 540, 430, 70, ORO, OL, 3, k=kq)
    return c

SCENES = [(0, sc_muneco), (T2, sc_termo), (T3, sc_busca), (TCOM, sc_regalo)]
IMPACTS = [TCUE, T5K, TCOM + .3]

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
    efx = [(sx("brillo"), TCUE, -11), (sx("brillo"), T5K, -11), (sx("teclea"), TEN, -13), (sx("brillo"), TEN + 1.3, -12), (sx("brillo"), TCOM + .3, -10)]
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
    else: video(os.path.join(HERE, "story_mateo_meta_5000_otras_cuentas.mp4"))
