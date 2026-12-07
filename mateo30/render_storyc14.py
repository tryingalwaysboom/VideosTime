"""Story emotivo: solo faltan 1.200 para los 10.000; Mateo, super feliz, recuerda el Día 1 y prepara la fiesta. Fondo nuevo: andén de tren
nevado al atardecer con el tren de Navidad. Uso: python3 render_storyc10.py still 1 5 | info | video"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_d101 as V                      # mundo visual de la serie de Navidad (sala, ventana, luces, motas)
import importlib.util
from PIL import Image, ImageDraw

os.environ["GUION"] = "guion_dstoryc14"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dstoryc14")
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
TMP = os.path.join(HERE, "tmp_storyc14"); os.makedirs(TMP, exist_ok=True)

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
HANDLE = "@mateo.escribe"
@lru_cache(maxsize=4)
def _anden(blur=0):
    """Fondo nuevo: estación al atardecer — cielo malva/naranja, marquesina con reloj, farolas, andén nevado y vía."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    for y in range(0, 1200, 4):
        k = y / 1200; d.rectangle((0, y, W, y + 4), fill=(int(70 + 170 * k), int(60 + 90 * k), int(130 - 30 * k)))
    d.ellipse((620, 820, 900, 1100), fill=(255, 200, 120))
    for x in range(-40, W, 260):                                          # montañas lejanas
        d.polygon([(x, 1150), (x + 130, 900 + (x % 3) * 40), (x + 260, 1150)], fill=(110, 90, 150))
    d.rectangle((0, 1150, W, 1300), fill=(80, 70, 100))
    d.rectangle((0, 1290, W, 1330), fill=(70, 60, 60)); d.rectangle((0, 1330, W, H), fill=(236, 240, 250))
    d.rectangle((0, 1330, W, 1350), fill=(255, 214, 80))                   # línea amarilla del andén
    d.rectangle((0, 60, W, 140), fill=(120, 40, 50), outline=OL, width=8)  # marquesina
    for x in (90, 990):
        d.rectangle((x - 18, 140, x + 18, 1340), fill=(60, 50, 70), outline=OL, width=5)
    d.ellipse((440, 150, 640, 350), fill=CREMA, outline=OL, width=10); d.line([(540, 250), (540, 180)], fill=OL, width=10); d.line([(540, 250), (590, 270)], fill=OL, width=8)
    d.line([(540, 140), (540, 150)], fill=OL, width=8)
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im

def maleta(c, x, y, s, rot=0):
    lay = Image.new("RGBA", (300, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((100, 6, 200, 60), 20, outline=OL, width=14)
    d.rounded_rectangle((10, 40, 290, 250), 26, fill=(190, 120, 70), outline=OL, width=9)
    d.rectangle((70, 40, 92, 250), fill=(140, 80, 50)); d.rectangle((208, 40, 230, 250), fill=(140, 80, 50))
    d.rounded_rectangle((105, 120, 195, 170), 10, fill=CREMA, outline=OL, width=5); d.text((150, 146), "MATEO", font=V.font(V.F_BAL, 22), fill=ROJO_N, anchor="mm")
    paste_rot(c, lay, x, y, s, rot)

def panel(c, T, t_flip, x=540, y=820, k=1.0):
    """Panel de salidas negro con letras amarillas; la fila DESTINO voltea letra a letra hasta «@mateo.escribe»."""
    if k <= .02: return
    lay = Image.new("RGBA", (960, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((6, 6, 954, 554), 30, fill=(24, 24, 30), outline=OL, width=12)
    d.text((480, 70), "SALIDAS", font=V.font(V.F_BAL, 56), fill=(255, 255, 255), anchor="mm")
    d.text((70, 170), "TREN", font=V.font(V.F_BAL, 38), fill=(170, 170, 190), anchor="lm"); d.text((890, 170), "LA CARTA DE MATEO", font=V.font(V.F_BAL, 44), fill=(255, 214, 80), anchor="rm")
    d.text((70, 280), "DESTINO", font=V.font(V.F_BAL, 38), fill=(170, 170, 190), anchor="lm")
    n = len(HANDLE); cw = 56; x0 = 480 - n * cw / 2; r = random.Random(int(T * 20))
    for i, ch in enumerate(HANDLE):
        tf = t_flip + i * .06; cx = x0 + i * cw + cw / 2
        d.rounded_rectangle((cx - cw / 2 + 3, 330, cx + cw / 2 - 3, 430), 8, fill=(44, 44, 54)); d.line([(cx - cw / 2 + 3, 380), (cx + cw / 2 - 3, 380)], fill=(16, 16, 20), width=3)
        g = ch if T >= tf + .25 else (r.choice("ABCDEFGHIJKLMNOPRSTUVZ") if T >= tf else " ")
        d.text((cx, 382), g, font=V.font(V.F_BAL, 64), fill=(255, 214, 80), anchor="mm")
    d.text((70, 490), "VÍA", font=V.font(V.F_BAL, 38), fill=(170, 170, 190), anchor="lm"); d.text((890, 490), "ÚNICA", font=V.font(V.F_BAL, 44), fill=(120, 230, 140), anchor="rm")
    paste_rot(c, lay, x, y, k, 0)

def vagon(c, T, x_off=0, mateo_lid=None, kind="feliz", dy=0):
    """Vagón verde del tren de Navidad con ventana grande; Mateo saluda dentro (se dibuja detrás del vagón)."""
    wx0, wy0, wx1, wy1 = 300 + x_off, 560 + dy, 780 + x_off, 1000 + dy
    hab = mateo_lid is not None and talk(mateo_lid, T); s = .58; hx = (wx0 + wx1) / 2; hy = 680 + dy + 10 * math.sin(T * 5)
    m = Image.new("RGBA", (W, H), (255, 226, 160, 255))
    V.put(m, f"nav_{kind}_hab" if hab else f"nav_{kind}", hx, hy + 498 * s, s)
    if hab: V.mouth(m, hx, hy + 150 * s, T, True, int(26 * s))
    c.alpha_composite(m.crop((int(wx0), wy0, int(wx1), wy1)), (int(wx0), wy0))
    car = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(car)
    d.rounded_rectangle((-60 + x_off, 420 + dy, W + 60 + x_off, 1250 + dy), 50, fill=VERDE_N, outline=OL, width=12)
    d.rectangle((-60 + x_off, 1060 + dy, W + 60 + x_off, 1110 + dy), fill=ORO)
    d.rounded_rectangle((-60 + x_off, 400 + dy, W + 60 + x_off, 470 + dy), 30, fill=ROJO_N, outline=OL, width=10)
    for xx in (60 + x_off, 960 + x_off): d.rounded_rectangle((xx - 70, wy0, xx + 70, wy0 + 240), 20, fill=(255, 226, 160), outline=OL, width=8)
    d.rounded_rectangle((wx0, wy0, wx1, wy1), 30, fill=(0, 0, 0, 0), outline=OL, width=12)
    for xx in (150 + x_off, 930 + x_off): d.ellipse((xx - 70, 1180 + dy, xx + 70, 1320 + dy), fill=(50, 50, 60), outline=OL, width=8)
    c.alpha_composite(car)

def buscador(c, T, t0, x=540, y=330, k=1.0):
    """Barra de búsqueda que teclea «mateo.escribe»."""
    if k <= .02: return
    txt = "mateo.escribe"; n = int(clamp((T - t0) / .7) * len(txt))
    lay = Image.new("RGBA", (860, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((4, 4, 856, 126), 63, fill=(255, 255, 255), outline=OL, width=8)
    d.ellipse((40, 36, 92, 88), outline=(120, 120, 130), width=8); d.line([(84, 80), (104, 100)], fill=(120, 120, 130), width=9)
    d.text((130, 66), txt[:n] + ("|" if int(T * 3) % 2 else ""), font=V.font(V.F_BAL, 58), fill=OL, anchor="lm")
    paste_rot(c, lay, x, y, k, 0)

PERF2 = Image.open(os.path.join(HERE, "story", "perfil_mateo_8796.jpg")).convert("RGBA").crop((0, 0, 1080, 530))
def perfil(c, T, t0, x, y, k, fuerte=0.0):
    """Tarjeta con la captura real del perfil @mateo.escribe; el botón Seguir late con un aro."""
    if k <= .02: return
    p = PERF2.copy(); m = Image.new("L", p.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, p.width - 1, p.height - 1), 50, fill=255)
    card = Image.new("RGBA", (p.width + 24, p.height + 24), (0, 0, 0, 0)); dc = ImageDraw.Draw(card)
    dc.rounded_rectangle((0, 0, card.width - 1, card.height - 1), 60, fill=OL); card.paste(p, (12, 12), m)
    pul = (.5 + .5 * math.sin(T * 8)) * (.3 + .7 * fuerte)
    if fuerte > 0: dc.rounded_rectangle((12 + 30 - 14 * pul, 12 + 386 - 14 * pul, 12 + 462 + 14 * pul, 12 + 518 + 14 * pul), 75, outline=ORO, width=int(6 + 8 * fuerte))
    paste_rot(c, card, x, y, k * .86, 0)

def nav(c, kind, hx, hy, s, T, lid):
    hab = talk(lid, T); V.put(c, f"nav_{kind}_hab" if hab else f"nav_{kind}", hx, hy + 498 * s, s)
    if hab: V.mouth(c, hx, hy + 150 * s, T, True, int(26 * s))

T2 = S("S02") - .1; T3 = S("S03") - .1
TCRE = WW("S01", "creo") - .1; TFAL = WW("S01", "faltan") - .1
TEMP = WW("S02", "empecé") - .1; TAHO = WW("S02", "ahora") - .1; TCAS = WW("S02", "casi") - .1
TFIE = WW("S03", "fiesta") - .1; TTU = WW("S03", "tú") - .1; TSIG = WW("S03", "sígueme") - .1; TJUN = WW("S03", "juntos") - .1
SEG = 8796
COLS = [(240, 90, 120), (90, 170, 230), (255, 200, 60), (120, 200, 120), (180, 120, 220), (255, 140, 60)]

def corazones(c, T, t0, x, y, n=6, seed=1, spread=(200, 320)):
    if T < t0: return
    d = ImageDraw.Draw(c); r = random.Random(seed)
    for i in range(n):
        tt = (T - t0 - i * .35) % 2.4
        if T - t0 < i * .35: continue
        xx = x + r.choice((-1, 1)) * r.uniform(*spread) + 20 * math.sin(tt * 3 + i); yy = y - tt * 170; rr = 26 * min(1, tt * 3) * (1 - tt / 2.4) + 6
        corazon(d, xx, yy, rr, (240, 90, 120))

def flecha_arriba(c, x, y, T, k):
    if k <= .02: return
    b = 14 * math.sin(T * 7); d = ImageDraw.Draw(c); y = y + b
    d.polygon([(x - 26 * k, y), (x + 26 * k, y), (x + 26 * k, y - 70 * k), (x + 60 * k, y - 70 * k), (x, y - 130 * k), (x - 60 * k, y - 70 * k), (x - 26 * k, y - 70 * k)], fill=ORO, outline=OL)

def star(d, x, y, r, col=(255, 222, 90), rot=0):
    pts = []
    for i in range(10):
        a = rot - math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * .45
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=col, outline=OL)

def nav(c, kind, hx, hy, s, T, lid):
    hab = talk(lid, T); V.put(c, f"nav_{kind}_hab" if hab else f"nav_{kind}", hx, hy + 498 * s, s)
    if hab: V.mouth(c, hx, hy + 150 * s, T, True, int(26 * s))


@lru_cache(maxsize=4)
def _salon(blur=0):
    """Fondo nuevo: salón de fiesta de día — pared melocotón con lunares, banderines de colores, suelo de madera."""
    im = Image.new("RGBA", (W, H), (255, 214, 186, 255)); d = ImageDraw.Draw(im)
    for y in range(60, 1400, 120):
        for x in range(30 + (y // 120 % 2) * 60, W, 120): d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(255, 196, 168))
    d.rectangle((0, 1400, W, H), fill=(196, 132, 84))
    for x in range(0, W, 150): d.line([(x, 1400), (x - 80, H)], fill=(170, 110, 70), width=5)
    d.rectangle((0, 1390, W, 1412), fill=(150, 96, 60))
    for row, y0 in enumerate((780, 900)):
        pts = [(x, y0 + 50 * math.sin(x / W * math.pi)) for x in range(-20, W + 40, 90)]
        d.line(pts, fill=(120, 80, 60), width=5)
        for i in range(len(pts) - 1):
            (x0, ya), (x1, yb) = pts[i], pts[i + 1]
            d.polygon([(x0 + 8, ya), (x1 - 8, yb), ((x0 + x1) / 2, (ya + yb) / 2 + 80)], fill=COLS[(i + row * 2) % 6], outline=OL)
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im

def globos(c, T, pts):
    d = ImageDraw.Draw(c)
    for i, (x, y, col) in enumerate(pts):
        yy = y + 18 * math.sin(T * 1.8 + i); xx = x + 10 * math.sin(T * 1.2 + i * 2)
        d.line([(xx, yy + 95), (xx + 10 * math.sin(T * 2 + i), yy + 330)], fill=(90, 90, 100), width=4)
        d.ellipse((xx - 75, yy - 95, xx + 75, yy + 95), fill=col, outline=OL, width=6)
        d.ellipse((xx - 45, yy - 65, xx - 15, yy - 25), fill=(255, 255, 255, 170))
        d.polygon([(xx - 12, yy + 92), (xx + 12, yy + 92), (xx, yy + 110)], fill=col, outline=OL)

def confeti(c, T, t0, n=70, seed=2):
    if T < t0: return
    d = ImageDraw.Draw(c); r = random.Random(seed); tt = T - t0
    for i in range(n):
        x0 = r.uniform(0, W); vy = r.uniform(250, 520); vx = r.uniform(-90, 90); y = -40 + vy * tt + r.uniform(-300, 0)
        if y < -40 or y > H: continue
        x = x0 + vx * tt + 30 * math.sin(tt * 4 + i); a = tt * 6 + i
        w, h = 22 * abs(math.cos(a)) + 4, 12
        d.rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), fill=COLS[i % 6])

def lagrimas(c, hx, hy, s, T, t0):
    """Lagrimitas de felicidad brillando en las mejillas."""
    if T < t0: return
    d = ImageDraw.Draw(c)
    for side in (-1, 1):
        u = ((T - t0) * .9 + (side + 1) * .25) % 1
        x = hx + side * 72; y = hy + 25 + 70 * u
        d.ellipse((x - 15, y - 22, x + 15, y + 22), fill=(150, 210, 255), outline=(60, 120, 200), width=3)
        d.ellipse((x - 6, y - 14, x + 2, y - 6), fill=(255, 255, 255))

def contador(c, T, val, x, y, size, col=CREMA):
    txt = f"{val:,}".replace(",", ".")
    rotulo(c, txt, x, y, size, ROJO_N, col, -3, k=1.0)

def sc_nolocreo(T):
    """«¡No me lo creo! ¡Solo faltan 1.200!»: Mateo salta de alegría en el salón de fiesta; aparece «¡SOLO FALTAN 1.200!»."""
    c = _salon().copy()
    globos(c, T, [(120, 560, COLS[0]), (250, 470, COLS[2]), (880, 520, COLS[1]), (980, 640, COLS[4])])
    salto = abs(math.sin(T * 6)) * 60 * (1 if T >= TCRE else .3)
    nav(c, "susto" if T < TCRE else "feliz", 540, 900 - salto, .62, T, "S01")
    rotulo(c, "8.796", 540, 330, 120, ROJO_N, CREMA, -3, k=pop(T, .05, .3))
    kf = pop(T, TFAL, .3)
    if kf > 0: rotulo(c, "¡SOLO FALTAN 1.200!", 540, 520, 76, ORO, OL, 3, k=kf)
    confeti(c, T, TFAL, 60, 3)
    return c

def polaroid(c, T, x, y, k, rot):
    """Foto antigua del Día 1: Mateo solito, tono sepia, «0 seguidores»."""
    if k <= .02: return
    lay = Image.new("RGBA", (620, 720), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((6, 6, 614, 714), fill=(252, 248, 236), outline=OL, width=8)
    foto = Image.new("RGBA", (540, 520), (205, 190, 160, 255))
    V.put(foto, "nav_timido", 270, 120 + 498 * .5, .5)
    g = foto.convert("L"); sep = Image.merge("RGB", (g.point(lambda v: min(255, v + 30)), g.point(lambda v: min(255, v + 12)), g.point(lambda v: max(0, v - 18))))
    lay.paste(sep, (40, 40))
    d.text((310, 610), "DÍA 1", font=V.font(V.F_BAL, 58), fill=(90, 70, 60), anchor="mm")
    d.text((310, 670), "0 seguidores", font=V.font(V.F_BAL, 40), fill=(140, 110, 90), anchor="mm")
    paste_rot(c, lay, x, y, k, rot)

def sc_recuerdo(T):
    """«Cuando empecé, no me conocía nadie… y ahora sois casi 10.000.»: foto del Día 1 en sepia; en «ahora» se llena de
    corazoncitos y el contador sube hasta 8.796; Mateo con lagrimitas de felicidad."""
    c = _salon(12).copy(); V.oscurecer(c, (60, 40, 30), 60 if T < TAHO else int(60 * (1 - ease(u_(T, TAHO, .5)))))
    sale = ease(u_(T, TAHO, .5))
    polaroid(c, T, 540 - 290 * sale, 760 - 120 * sale, (1 - .5 * sale) * pop(T, T2, .35), -4 - 6 * sale)
    if T >= TAHO:
        d = ImageDraw.Draw(c); r = random.Random(7); n = int(90 * ease(u_(T, TAHO, 1.4)))
        for i in range(n):
            x, y = r.uniform(60, W - 60), r.uniform(600, 1300); rr = r.uniform(16, 30) * (1 + .1 * math.sin(T * 6 + i))
            if 440 < x < 840 and y < 1150: continue
            corazon(d, x, y, rr, COLS[i % 6])
        val = int(SEG * ease(u_(T, TAHO, 1.6)))
        contador(c, T, val, 540, 330, 120)
        nav(c, "feliz", 640, 760, .55, T, "S02"); lagrimas(c, 640, 760, .55, T, TCAS)
    return c

def gorro(c, x, y, s, T, k):
    if k <= .02: return
    lay = Image.new("RGBA", (300, 380), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon([(30, 340), (150, 20), (270, 340)], fill=(90, 170, 230), outline=OL)
    for i, yy in enumerate((120, 200, 280)): d.line([(150 - (yy - 20) * .37, yy), (150 + (yy - 20) * .37, yy)], fill=ORO, width=14)
    d.ellipse((120, 0, 180, 50), fill=ROJO_N, outline=OL, width=4)
    paste_rot(c, lay, x, y, s * k, 6 * math.sin(T * 3))

def tarta(c, T, x, y):
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((x - 200, y - 120, x + 200, y + 90), 30, fill=(255, 236, 240), outline=OL, width=8)
    d.rounded_rectangle((x - 160, y - 240, x + 160, y - 110), 26, fill=(255, 200, 214), outline=OL, width=8)
    for i in range(7): d.ellipse((x - 190 + i * 60, y - 140, x - 150 + i * 60, y - 100), fill=(255, 255, 255), outline=OL, width=3)
    for i in range(5):
        cx = x - 120 + i * 60; d.rectangle((cx - 9, y - 320, cx + 9, y - 240), fill=COLS[i], outline=OL, width=3)
        f = 1 + .15 * math.sin(T * 12 + i); d.ellipse((cx - 12 * f, y - 360 * 1 - 10 * f, cx + 12 * f, y - 322), fill=(255, 190, 60))
    d.text((x, y - 10), "10.000", font=V.font(V.F_BAL, 70), fill=ROJO_N, anchor="mm")

def sc_fiesta(T):
    """«¡Ya preparé la fiesta! Solo faltas tú… ¡sígueme y la celebramos juntos!»: la fiesta preparada, perfil real arriba;
    en «tú» aparece un gorrito «PARA TI»; Seguir late en «sígueme»; confeti en «juntos»."""
    c = _salon(3).copy()
    globos(c, T, [(90, 900, COLS[1])])
    tarta(c, T, 790, 1330)
    salto = abs(math.sin(T * 5)) * 40
    nav(c, "feliz", 330, 830 - salto, .55, T, "S03")
    kg = pop(T, TTU, .3)
    if kg > 0: gorro(c, 850, 820, .55, T, kg); rotulo(c, "PARA TI", 850, 935, 56, ROJO_N, CREMA, 5, k=kg)
    perfil(c, T, 0, 540, 470, pop(T, T3, .35), fuerte=ease(u_(T, TSIG, .3)) if T >= TSIG else 0)
    if T >= TSIG: flecha_arriba(c, 290, 870, T, pop(T, TSIG, .3))
    confeti(c, T, TJUN, 90, 5)
    return c

SCENES = [(0, sc_nolocreo), (T2, sc_recuerdo), (T3, sc_fiesta)]
IMPACTS = [TFAL, TJUN]
def perfil_top(c, T): pass

TW = .16
def frame(T):
    idx = max(i for i, (t, f) in enumerate(SCENES) if T >= t)
    t0, fn = SCENES[idx]; c = fn(T); u = (T - t0) / TW
    if idx > 0 and u < 1:                   # barrido rápido (nunca fundido a negro)
        e = ease(u); prev = SCENES[idx - 1][1](T); k = int(2 + 20 * math.sin(V.PI_ * u))
        cv = Image.new("RGBA", (W, H), PIZ2 + (255,))
        cv.alpha_composite(V.hblur(prev, k), (int(-W * e), 0)); cv.alpha_composite(V.hblur(c, k), (int(W * (1 - e)), 0)); c = cv
    perfil_top(c, T)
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
    efx = [(sx("resultado"), TFAL, -13), (sx("brillo"), TAHO, -14), (sx("brillo"), TTU, -14), (sx("resultado"), TSIG, -13), (sx("brillo"), TJUN, -12)]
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
    else: video(os.path.join(HERE, "story_mateo_faltan_1200.mp4"))
