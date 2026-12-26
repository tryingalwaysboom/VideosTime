"""CTA de venta «El libro de Mateo» (PDF para imprimir) en @aprendeconpinti. Uso: python3 render_dhviral9.py still t… | info | video"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_d101 as V                      # mundo visual de la serie de Navidad (sala, ventana, luces, motas)
import importlib.util
from PIL import Image, ImageDraw

os.environ["GUION"] = "guion_dhviral9"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dhviral9")
_spec = importlib.util.spec_from_file_location("R2", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
R.LAY = V.R.LAY
R.GAP.clear(); R.GAP.update({f"S{i:02d}": .22 for i in range(2, 8)})
R.TL, R.TOTAL = R.timeline()
R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}
R.TOTAL = float(math.ceil(R.TL["S07"][1] + .6))                      # corte en seco, segundos enteros
TL, TOTAL, S, E = R.TL, R.TOTAL, R.S, R.E
# subtítulos con el estilo de la temporada y los tiempos de la story
_LIN, _R = V.LINEAS, V.R
V.LINEAS = R.LINEAS; V.R = R; CH = V.chunks(); V.R = _R; V.LINEAS = _LIN
W, H, FPS = V.W, V.H, V.FPS
from functools import lru_cache
from PIL import ImageFilter
ease, clamp, pop, u_, rotulo, paste_rot, sombra = V.ease, V.clamp, V.pop, V.u_, V.rotulo, V.paste_rot, V.sombra
OL, AMA, ROJO, CREMA, PIZ2 = V.OL, V.AMA, V.ROJO, V.CREMA, V.PIZ2
ROSA = (232, 85, 109)
TMP = os.path.join(HERE, "tmp_dhviral9"); os.makedirs(TMP, exist_ok=True)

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


PERF = Image.open(os.path.join(HERE, "story", "perfil_mateo_28mil.jpg")).convert("RGBA")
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

PERF2 = Image.open(os.path.join(HERE, "story", "perfil_mateo_28mil.jpg")).convert("RGBA").crop((0, 0, 1080, 505))
def perfil(c, T, t0, x, y, k, fuerte=0.0):
    """Tarjeta con la captura real del perfil @mateo.escribe; el botón Seguir late con un aro."""
    if k <= .02: return
    p = PERF2.copy(); m = Image.new("L", p.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, p.width - 1, p.height - 1), 50, fill=255)
    card = Image.new("RGBA", (p.width + 24, p.height + 24), (0, 0, 0, 0)); dc = ImageDraw.Draw(card)
    dc.rounded_rectangle((0, 0, card.width - 1, card.height - 1), 60, fill=OL); card.paste(p, (12, 12), m)
    pul = (.5 + .5 * math.sin(T * 8)) * (.3 + .7 * fuerte)
    if fuerte > 0: dc.rounded_rectangle((12 + 30 - 14 * pul, 12 + 364 - 14 * pul, 12 + 462 + 14 * pul, 12 + 494 + 14 * pul), 75, outline=ORO, width=int(6 + 8 * fuerte))
    paste_rot(c, card, x, y, k * .86, 0)

def nav(c, kind, hx, hy, s, T, lid):
    hab = talk(lid, T); V.put(c, f"nav_{kind}_hab" if hab else f"nav_{kind}", hx, hy + 498 * s, s)
    if hab: V.mouth(c, hx, hy + 150 * s, T, True, int(26 * s))

T = None
TS = {k: S(k) - .1 for k in TL}
def EX(lid, word, n=0):
    cap = next(l[3] for l in R.LINEAS if l[0] == lid).split()
    hits = [i for i, w in enumerate(cap) if w.strip("¿¡«*,.…!?:").lower() == word.lower()]
    return R.word_times(lid, cap)[hits[n]][0] - .1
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





GRID = Image.open(os.path.join(HERE, "story", "grid_dias_123.jpg")).convert("RGBA")

@lru_cache(maxsize=4)
def _cuarto_nuevo(blur=0):
    """Fondo: cuarto nuevo de Mateo de noche — pared amarilla suave con papel de rayas, estrella de papel colgada, cama con manta."""
    im = Image.new("RGBA", (W, H), (250, 226, 160, 255)); d = ImageDraw.Draw(im)
    for x in range(0, W, 90): d.rectangle((x, 0, x + 40, 1350), fill=(246, 214, 140))
    d.line([(820, 0), (820, 330)], fill=(120, 90, 60), width=4); 
    d.rectangle((0, 1350, W, H), fill=(140, 96, 70)); d.rectangle((0, 1340, W, 1362), fill=(110, 74, 52))
    d.rounded_rectangle((640, 1080, 1100, 1380), 40, fill=(90, 150, 210), outline=OL, width=8)
    d.rounded_rectangle((660, 1030, 860, 1120), 40, fill=(255, 255, 255), outline=OL, width=6)
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im

@lru_cache(maxsize=4)
def _casa_noche(blur=0):
    """Exterior: la casa nueva de Mateo de noche, ventana encendida, nieve y farola."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    for y in range(0, H, 4):
        k = y / H; d.rectangle((0, y, W, y + 4), fill=(int(20 + 40 * k), int(26 + 50 * k), int(70 + 60 * k)))
    r = random.Random(4)
    for _ in range(90):
        x, y = r.uniform(0, W), r.uniform(0, 900); rr = r.choice((1.5, 2, 3)); d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 250, 225))
    d.rectangle((0, 1450, W, H), fill=(236, 242, 252))
    d.rectangle((230, 860, 850, 1460), fill=(190, 110, 90), outline=OL, width=10)
    d.polygon([(170, 880), (540, 560), (910, 880)], fill=(110, 60, 70), outline=OL); d.line([(170, 880), (540, 560), (910, 880)], fill=(245, 248, 255), width=22)
    d.rectangle((330, 960, 560, 1180), fill=(255, 214, 120), outline=OL, width=8); d.line([(445, 960), (445, 1180)], fill=OL, width=6); d.line([(330, 1070), (560, 1070)], fill=OL, width=6)
    d.rounded_rectangle((640, 1130, 790, 1460), 60, fill=(110, 60, 40), outline=OL, width=8); d.ellipse((750, 1290, 770, 1310), fill=ORO)
    d.rectangle((960, 1000, 980, 1460), fill=(60, 60, 70)); d.ellipse((935, 950, 1005, 1020), fill=(255, 230, 150), outline=OL, width=5)
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im

def barra_busqueda(c, T, txt, n, x, y, k, rojo=False):
    if k <= .02: return
    lay = Image.new("RGBA", (900, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((4, 4, 896, 136), 68, fill=(255, 255, 255), outline=(226, 72, 59) if rojo else OL, width=10)
    d.ellipse((40, 40, 96, 96), outline=(120, 120, 130), width=8); d.line([(88, 88), (110, 110)], fill=(120, 120, 130), width=9)
    d.text((140, 72), txt[:n] + ("|" if int(T * 3) % 2 else ""), font=V.font(V.F_BAL, 64), fill=OL, anchor="lm")
    paste_rot(c, lay, x, y, k, 0)

def vacio(c, T, x, y, k):
    if k <= .02: return
    lay = Image.new("RGBA", (760, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((6, 6, 754, 514), 40, fill=(245, 245, 250), outline=OL, width=8)
    d.ellipse((300, 70, 460, 230), outline=(170, 170, 185), width=18); d.line([(440, 210), (500, 270)], fill=(170, 170, 185), width=20)
    d.arc((340, 150, 420, 200), 200, 340, fill=(170, 170, 185), width=8)
    d.text((380, 340), "Sin resultados", font=V.font(V.F_BAL, 66), fill=(120, 120, 135), anchor="mm")
    d.text((380, 430), "0 cuentas", font=V.font(V.F_BAL, 44), fill=(170, 170, 185), anchor="mm")
    paste_rot(c, lay, x, y, k, 0)

def lapiz(c, x, y, s, rot=-35):
    lay = Image.new("RGBA", (80, 460), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((14, 60, 66, 360), fill=(255, 200, 60), outline=OL, width=5); d.rectangle((14, 20, 66, 70), fill=(240, 130, 150), outline=OL, width=5)
    d.polygon([(14, 360), (66, 360), (40, 440)], fill=(240, 210, 170), outline=OL); d.polygon([(32, 415), (48, 415), (40, 440)], fill=OL)
    im = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    # punta en (x, y)
    a = math.radians(-rot); px, py = 40 - 40, 440 - 230
    dx = -math.sin(a) * 210 * s; dy = math.cos(a) * 210 * s
    paste_rot(c, lay, x - dx * 1.0, y - dy * 1.0, s, rot)

def hoja_lin(c, x, y, w, h):
    d = ImageDraw.Draw(c); d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 24, fill=(255, 253, 244), outline=OL, width=8)
    for yy in range(int(y - h / 2 + 90), int(y + h / 2), 90): d.line([(x - w / 2 + 20, yy), (x + w / 2 - 20, yy)], fill=(190, 210, 240), width=3)

def punto(c, x, y, r, col=OL):
    ImageDraw.Draw(c).ellipse((x - r, y - r, x + r, y + r), fill=col)

def onda(c, T, t0, x, y):
    if T < t0 or T > t0 + .8: return
    u = (T - t0) / .8; d = ImageDraw.Draw(c); rr = 30 + 160 * u
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 200, 60, int(255 * (1 - u))), width=int(10 * (1 - u)) + 2)

def nav2(c, kind, hx, hy, s, T, lid):
    hab = talk(lid, T); V.put(c, f"nav_{kind}_hab" if hab else f"nav_{kind}", hx, hy + 498 * s, s)
    if hab: V.mouth(c, hx, hy + 150 * s, T, True, int(26 * s))

def interrog(c, T, x, y, n=3):
    for i in range(n):
        yy = y - 30 * abs(math.sin(T * 3 + i)); rotulo(c, "?", x + (i - 1) * 110, yy - (i % 2) * 40, 90, AZUL_ if False else (90, 140, 220), CREMA, (i - 1) * 12, k=1)

# ---------------------------------------------------------------- escenas
TINTA = (60, 60, 90)
def trazo(d, pts, prog, col=TINTA, w=26):
    """Dibuja la polilínea pts hasta la fracción prog de su longitud."""
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; tot = sum(L); left = tot * clamp(prog)
    for i, l in enumerate(L):
        if left <= 0: break
        f = min(1, left / l); p0, p1 = pts[i], pts[i + 1]; pe = (p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f)
        d.line([p0, pe], fill=col, width=w, joint="curve"); d.ellipse((pe[0] - w / 2, pe[1] - w / 2, pe[0] + w / 2, pe[1] + w / 2), fill=col)
        d.ellipse((p0[0] - w / 2, p0[1] - w / 2, p0[0] + w / 2, p0[1] + w / 2), fill=col); left -= l

def _arcos(x, y, w, h, k):
    """Letra minúscula con k montañitas (n=1, m=2): palito que baja, sube y hace k arcos. Devuelve puntos y fracciones
    acumuladas al final del palito y de cada mitad de arco (sube / baja)."""
    p = [(x, y), (x, y + h), (x, y + .35 * h)]; cuts = [len(p) - 1]
    aw = w / k; r = aw / 2
    for i in range(k):
        cx = x + aw * i + r
        for j in range(1, 13):
            a = math.pi + math.pi * j / 12; p.append((cx + r * math.cos(a), y + .35 * h + r * .9 * math.sin(a)))
            if j == 6: cuts.append(len(p) - 1)
        p.append((x + aw * (i + 1), y + h)); cuts.append(len(p) - 1)
        if i < k - 1: p.append((x + aw * (i + 1), y + .35 * h))
    L = [math.dist(p[i], p[i + 1]) for i in range(len(p) - 1)]; tot = sum(L); acc = [0]
    for l in L: acc.append(acc[-1] + l)
    return p, [acc[c] / tot for c in cuts]


MENTA, MENTA2, AZUL_H = (196, 228, 220), (170, 210, 200), (120, 180, 220)
PIEL = (255, 222, 196)

def bebe(c, x, y, s, T, sonrisa=0.0):
    """Bebé recién nacido envuelto en manta azul con gorrito; ojos cerrados, mejillas, respira."""
    lay = Image.new("RGBA", (420, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    r = 1 + .02 * math.sin(T * 2.2)
    d.rounded_rectangle((120, 120, 400, 280), 80, fill=(200, 225, 250), outline=OL, width=6)
    for i in range(3): d.arc((150 + i * 70, 150, 230 + i * 70, 250), 200, 340, fill=(170, 200, 235), width=5)
    d.ellipse((20, 60, 200 * r, 230 * r), fill=PIEL, outline=OL, width=6)
    d.chord((14, 40, 204, 170), 180, 360, fill=(150, 200, 240), outline=OL, width=6); d.ellipse((96, 22, 126, 52), fill=(150, 200, 240), outline=OL, width=4)
    d.arc((60, 120, 92, 145), 200, 340, fill=OL, width=5); d.arc((118, 120, 150, 145), 200, 340, fill=OL, width=5)
    d.ellipse((46, 150, 76, 172), fill=(250, 170, 170)); d.ellipse((134, 150, 164, 172), fill=(250, 170, 170))
    if sonrisa > 0: d.arc((88, 158, 124, 190), 20, 160, fill=OL, width=int(3 + 2 * sonrisa))
    else: d.ellipse((100, 172, 112, 182), fill=(200, 110, 110))
    paste_rot(c, lay, x, y, s, -4)

def incubadora(c, x, y, s, T, sonrisa=0.0):
    """Incubadora con cúpula transparente, bebé dentro, cables a un monitor con el latido."""
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((x - 330 * s, y + 90 * s, x + 330 * s, y + 200 * s), 30, fill=(235, 240, 245), outline=OL, width=8)
    d.rectangle((x - 40 * s, y + 200 * s, x + 40 * s, y + 420 * s), fill=(200, 205, 215), outline=OL, width=6)
    bebe(c, x, y + 20 * s, s * .95, T, sonrisa)
    cup = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dc = ImageDraw.Draw(cup)
    dc.rounded_rectangle((x - 310 * s, y - 210 * s, x + 310 * s, y + 110 * s), int(140 * s), fill=(210, 235, 255, 70), outline=(150, 190, 220, 230), width=8)
    dc.line([(x - 230 * s, y - 170 * s), (x - 120 * s, y - 190 * s)], fill=(255, 255, 255, 170), width=10)
    c.alpha_composite(cup)
    mx, my = x + 360 * s, y - 300 * s
    d.rounded_rectangle((mx - 110 * s, my - 80 * s, mx + 110 * s, my + 80 * s), 16, fill=(30, 40, 50), outline=OL, width=6)
    pts = []
    for i in range(41):
        u = i / 40; ph = (u * 2 + T * .9) % 1; yy = -40 * math.exp(-((ph - .5) * 14) ** 2) + 20 * math.exp(-((ph - .56) * 18) ** 2)
        pts.append((mx - 95 * s + 190 * s * u, my + yy * s))
    d.line(pts, fill=(80, 230, 140), width=5)
    for k in (-1, 1): d.line([(x + 80 * s, y + 20 * s), (mx - 60 * s * k, my + 80 * s)], fill=(120, 130, 150), width=4)

@lru_cache(maxsize=4)
def _pasillo(blur=0):
    """Pasillo del hospital de noche: pared verde menta, zócalo, gran ventanal de neonatos con persiana subida."""
    im = Image.new("RGBA", (W, H), MENTA + (255,)); d = ImageDraw.Draw(im)
    d.rectangle((0, 1240, W, H), fill=(214, 220, 226)); d.rectangle((0, 1230, W, 1260), fill=(150, 170, 175))
    for x in range(0, W, 120): d.line([(x, 1260), (x - 60, H)], fill=(200, 206, 212), width=4)
    d.rectangle((60, 330, 1020, 1180), fill=(240, 246, 250), outline=(150, 160, 170), width=24)
    d.rounded_rectangle((300, 210, 780, 290), 18, fill=(70, 140, 200), outline=OL, width=6)
    d.text((540, 252), "NEONATOS", font=V.font(V.F_BAL, 54), fill=(255, 255, 255), anchor="mm")
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im

def cristal(c, x0, y0, x1, y1):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.rectangle((x0, y0, x1, y1), fill=(200, 230, 255, 45))
    for i in range(3): d.line([(x0 + 80 + i * 260, y1 - 40), (x0 + 300 + i * 260, y0 + 40)], fill=(255, 255, 255, 60), width=26)
    c.alpha_composite(g)

def papel_te(c, T, x, y, s, rot, txt="TE QUIERO", n=None, corazon_k=1.0):
    lay = Image.new("RGBA", (640, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((6, 6, 634, 414), fill=(255, 253, 244), outline=OL, width=8)
    for yy in range(110, 410, 80): d.line([(20, yy), (620, yy)], fill=(190, 210, 240), width=3)
    t = txt if n is None else txt[:n]
    d.text((320, 190), t, font=V.font(V.F_AND, 104), fill=(226, 72, 80), anchor="mm")
    if corazon_k > 0 and (n is None or n >= len(txt)): corazon(d, 320, 330, 46 * corazon_k, (240, 90, 120))
    paste_rot(c, lay, x, y, s, rot)

VLAY = os.path.join(HERE, "..", "mateo-pov", "layers")      # Mateo de la serie: camiseta verde con dino
@lru_cache(maxsize=64)
def _verde(name, s):
    im = Image.open(os.path.join(VLAY, name + ".png")).convert("RGBA")
    return im.resize((max(1, int(im.width * s / 2)), max(1, int(im.height * s / 2))), Image.LANCZOS)
def nino(c, kind, hx, hy, s, T, lid):
    """Mateo con su camiseta verde (capas de mateo-pov); mismos (hx, hy, s) que las poses navideñas."""
    kind = {"susto": "travieso"}.get(kind, kind); s = round(s * 1.08, 3)
    hab = talk(lid, T) if lid else False
    im = _verde(f"mateo_{kind}_hab" if hab else f"mateo_{kind}", s)
    cx, cy = hx, hy - 60 * s
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy + 400 * s - im.height / 2)))
    if hab: R.mouth(c, cx, cy + 56 * s, T, True, int(26 * s))
    if (T + hx * .001) % 3.7 < .12 and kind != "feliz":
        d = ImageDraw.Draw(c)
        for ex in (-75, 75):
            x, y = cx + ex * s, cy - 136 * s
            d.ellipse((x - 40 * s, y - 34 * s, x + 40 * s, y + 34 * s), fill=(243, 194, 155))
            d.line((x - 34 * s, y + 4 * s, x + 34 * s, y + 4 * s), fill=OL, width=max(3, int(6 * s)))

VERDE = (40, 150, 80); R_ = (226, 72, 80); AZUL_N = (40, 52, 98)
BLAY = os.path.join(HERE, "..", "mateo-pov", "layers")
@lru_cache(maxsize=8)
def _bg(name, blur=0):
    im = Image.open(os.path.join(BLAY, name + ".png")).convert("RGBA").resize((W, H), Image.LANCZOS)
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
TILE = Image.open(os.path.join(HERE, "story", "tile_hosp_parte2.jpg")).convert("RGBA")

def hoja_grande(c, tono=(214, 222, 236)):
    d = ImageDraw.Draw(c); d.rectangle((0, 0, W, H), fill=tono); hoja_lin(c, 540, 860, 980, 900)

def lagrimas(c, x, y, s, T, t0=0):
    d = ImageDraw.Draw(c)
    for k, ex in enumerate((-75, 75)):
        f = ((T - t0) * .9 + k * .45) % 1.0
        yy = y + 40 * s + f * 260 * s; r = 16 * s
        d.ellipse((x + ex * s - r, yy - r * 1.4, x + ex * s + r, yy + r), fill=(143, 208, 255, 230), outline=(58, 127, 191), width=max(2, int(4 * s)))

def lluvia(c, T, n=46, seed=5):
    d = ImageDraw.Draw(c); r = random.Random(seed)
    for _ in range(n):
        x = r.uniform(0, W); v = r.uniform(900, 1400); y = (r.uniform(0, H) + T * v) % (H + 100) - 50
        d.line((x, y, x - 10, y + 46), fill=(170, 200, 240, 120), width=4)

def pajaro(c, x, y, s, T, k):
    """Pajarito azul de perfil: el pico abierto es una V."""
    if k <= .02: return
    lay = Image.new("RGBA", (420, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse((60, 60, 300, 300), fill=(110, 170, 235), outline=OL, width=9)
    d.ellipse((90, 180, 230, 280), fill=(150, 200, 245), outline=OL, width=6)
    d.ellipse((205, 120, 240, 155), fill=OL); d.ellipse((215, 126, 226, 137), fill=(255, 255, 255))
    a = 10 * math.sin(T * 6)
    d.polygon([(285, 150), (400, 120 - a), (300, 175)], fill=(255, 170, 60), outline=OL)
    d.polygon([(285, 185), (400, 215 + a), (300, 175)], fill=(255, 170, 60), outline=OL)
    paste_rot(c, lay, x, y, s * k, 4 * math.sin(T * 2))

def monitor_rojo(c, x, y, s, T, alarma):
    lay = Image.new("RGBA", (460, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((6, 6, 454, 314), 26, fill=(20, 26, 40), outline=OL, width=10)
    col = (255, 70, 80) if alarma and (T * 4) % 1 < .6 else (90, 230, 140)
    pts = []
    for i in range(60):
        xx = 30 + i * 6.8; ph = (i / 60 + T * (1.6 if alarma else .7)) % 1
        yy = 170 - (90 if (alarma and ph % .25 < .04) or (not alarma and .48 < ph < .52) else 0) + (12 * math.sin(i * 1.3 + T * 9) if alarma else 0)
        pts.append((xx, yy))
    d.line(pts, fill=col, width=7)
    if alarma: d.ellipse((392, 30, 432, 70), fill=col)
    paste_rot(c, lay, x, y, s, 0)

PROF = Image.open(os.path.join(HERE, "story", "perfil_mateo_28mil_full.jpg")).convert("RGBA")
for x0 in (361, 722):
    _b = PROF.crop((x0, 893, x0 + 358, 1382)).filter(ImageFilter.GaussianBlur(22)); PROF.paste(_b, (x0, 893))

TMIRA = EX("S01", "libro"); TA36 = EX("S02", "3"); TLEE = EX("S02", "lee"); TPARA = EX("S02", "para")
T109 = EX("S03", "109"); TPDF = EX("S03", "pdf"); TIMP = EX("S03", "imprimir")
TTRA = EX("S04", "trazos"); TLET = EX("S04", "letras"); TSIL = EX("S04", "sílabas"); TCUE = EX("S04", "12")
TPAG = EX("S05", "una"); TMIN = EX("S05", "10"); TSIN = EX("S05", "sin")
TTOD = EX("S06", "todas"); TENL = EX("S07", "enlace"); TBIO = EX("S07", "bio"); TPRI = EX("S07", "primera")

# páginas reales del PDF
@lru_cache(16)
def PAG(n, w):
    im = Image.open(os.path.join(HERE, "libro", f"p{n:03d}.png")).convert("RGBA")
    return im.resize((w, int(w * im.height / im.width)), Image.LANCZOS)
def hoja(c, n, x, y, w, rot=0, k=1.0):
    if k <= .02: return
    p = PAG(n, w); card = Image.new("RGBA", (p.width + 40, p.height + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rectangle((26, 30, p.width + 34, p.height + 36), fill=(0, 0, 0, 60)); card = card.filter(ImageFilter.GaussianBlur(8))
    card.alpha_composite(p, (14, 14)); ImageDraw.Draw(card).rectangle((14, 14, 13 + p.width, 13 + p.height), outline=(200, 190, 180), width=3)
    paste_rot(c, card, x, y, k, rot)

def fondo(top, bot):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    for y in range(0, H, 8):
        t = y / H; d.rectangle((0, y, W, y + 8), fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bot)) + (255,))
    return im
@lru_cache(8)
def FONDO(name, blur=0): return _bg(name, blur)

def chip(c, txt, cx, cy, size, fill, fg=CREMA, k=1.0, rot=0):
    if k <= .02: return
    f = V.font(V.F_BAL, int(size * k)); d0 = ImageDraw.Draw(c); bb = d0.textbbox((0, 0), txt, font=f); w, h = bb[2] - bb[0], bb[3] - bb[1]
    lay = Image.new("RGBA", (w + 90, h + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((6, 10, w + 84, h + 64), (h + 54) // 2, fill=OL); d.rounded_rectangle((0, 0, w + 78, h + 54), (h + 54) // 2, fill=fill, outline=OL, width=6)
    d.text((39 - bb[0], 27 - bb[1]), txt, font=f, fill=fg)
    paste_rot(c, lay, cx, cy, 1.0, rot)

def impresora(c, x, y, s=1.0):
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((x - 300 * s, y - 40 * s, x + 300 * s, y + 220 * s), 40, fill=(236, 238, 244), outline=OL, width=8)
    d.rounded_rectangle((x - 230 * s, y - 120 * s, x + 230 * s, y - 30 * s), 20, fill=(214, 218, 228), outline=OL, width=8)
    d.rectangle((x - 240 * s, y + 20 * s, x + 240 * s, y + 46 * s), fill=OL)
    d.ellipse((x + 200 * s, y + 120 * s, x + 240 * s, y + 160 * s), fill=(80, 200, 120), outline=OL, width=4)

def reloj(c, x, y, r, T, k):
    if k <= .02: return
    r = r * k; d = ImageDraw.Draw(c)
    d.ellipse((x - r - 8, y - r + 8, x + r + 8, y + r + 24), fill=OL); d.ellipse((x - r, y - r, x + r, y + r), fill=CREMA, outline=OL, width=10)
    for i in range(12):
        a = i * math.pi / 6; d.line((x + math.cos(a) * r * .8, y + math.sin(a) * r * .8, x + math.cos(a) * r * .9, y + math.sin(a) * r * .9), fill=OL, width=6)
    a = -math.pi / 2 + (T * 2.5) % (2 * math.pi); d.line((x, y, x + math.cos(a) * r * .7, y + math.sin(a) * r * .7), fill=ROJO, width=10)
    d.line((x, y, x, y - r * .5), fill=OL, width=12); d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=OL)
    d.pieslice((x - r * .86, y - r * .86, x + r * .86, y + r * .86), -90, -90 + 60 * min(1, k), fill=(255, 205, 60, 120))

def movil_tachado(c, x, y, s, k):
    if k <= .02: return
    lay = Image.new("RGBA", (440, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((120, 40, 320, 520), 40, fill=(60, 64, 80), outline=OL, width=10); d.rounded_rectangle((140, 80, 300, 470), 16, fill=(120, 180, 240))
    d.ellipse((20, 80, 420, 480), outline=(226, 60, 70), width=40); d.line((80, 140, 360, 420), fill=(226, 60, 70), width=40)
    paste_rot(c, lay, x, y, s * k, 0)

def libritos(c, T, t0, x, y):
    cols = [(232, 85, 109), (60, 120, 220), (60, 160, 90), (240, 150, 40), (150, 80, 200), (40, 170, 190)]
    d = ImageDraw.Draw(c)
    for i in range(12):
        tt = T - t0 - i * .06
        if tt < 0: continue
        k = ease(clamp(tt / .25)); cx = x + (i % 6 - 2.5) * 118; cy = y + (i // 6) * 190 - 40 * (1 - k)
        d.rounded_rectangle((cx - 48, cy - 76, cx + 52, cy + 80), 10, fill=OL)
        d.rounded_rectangle((cx - 52, cy - 82, cx + 46, cy + 72), 10, fill=cols[i % 6], outline=OL, width=5)
        d.line((cx - 38, cy - 82, cx - 38, cy + 72), fill=OL, width=4); V.estrella(c, cx + 4, cy - 10, 20, ORO, 0)

PROF = Image.open(os.path.join(HERE, "story", "perfil_pinti_libro_full.jpg")).convert("RGBA").crop((0, 0, 1080, 770))
PS, PX, PY = .9, 54, 330
PROF_S = PROF.resize((int(PROF.width * PS), int(PROF.height * PS)), Image.LANCZOS)
def P(x, y): return PX + PS * x, PY + PS * y
BIO_BOX = (P(26, 684), P(756, 744)); SEG_BOX = (P(36, 356), P(456, 476))
def perfil_full(c, T, k=1.0):
    p = PROF_S.copy(); m = Image.new("L", p.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, p.width - 1, p.height - 1), 40, fill=255); p.putalpha(m)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((PX + 8, PY + 14, PX + p.width + 8, PY + p.height + 14), 40, fill=(0, 0, 0, 80))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    if k >= .999: c.alpha_composite(p, (PX, PY))
    else: paste_rot(c, p, PX + p.width / 2, PY + p.height / 2, k, 0)
def aro(c, box, T, col=(255, 205, 60), r=26):
    (x0, y0), (x1, y1) = box; d = ImageDraw.Draw(c); p = 6 + 6 * abs(math.sin(T * 6))
    for i, a in ((0, 255), (1, 120)):
        e = p + i * 12; d.rounded_rectangle((x0 - e, y0 - e, x1 + e, y1 + e), r + e, outline=col + (a,), width=12 - i * 5)
def flecha_arriba2(c, x, y, T, k=1.0, col=(255, 205, 60)):
    if k <= .02: return
    b = 22 * abs(math.sin(T * 5)); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); s = k; y = y + b
    d.polygon([(x, y), (x - 70 * s, y + 80 * s), (x - 28 * s, y + 80 * s), (x - 28 * s, y + 210 * s), (x + 28 * s, y + 210 * s), (x + 28 * s, y + 80 * s), (x + 70 * s, y + 80 * s)], fill=col, outline=OL, width=8)
    c.alpha_composite(lay)

# ---------------------------------------------------------------- escenas
def sc_01(T):
    """«¡Mami, mira! ¡Por fin salió mi libro!»: Mateo (camiseta verde) levanta una página real de su libro; chispas doradas."""
    c = FONDO("bg_cuarto").copy()
    k = ease(u_(T, 0, .5))
    nino(c, "feliz", 330, 820 + 6 * math.sin(T * 3), .6, T, "S01")
    hoja(c, 22, 740, 860 - 30 * k + 8 * math.sin(T * 4), 430, -8 + 3 * math.sin(T * 3), k=.4 + .6 * k)
    chispas_oro(c, T, TMIRA, 740, 860, n=12, R_=400)
    rotulo(c, "¡MI LIBRO!", 540, 330, 104, ROJO, CREMA, -3, k=pop(T, TMIRA, .3)) if T >= TMIRA else None
    return c

def sc_02(T):
    """«Si tu hijo tiene entre 3 y 6 años y todavía no lee ni escribe… esto es para ti.»: hoja en blanco y lápiz quieto; «3–6 AÑOS»."""
    c = FONDO("bg_mesa", 3).copy(); V.oscurecer(c, (40, 30, 50), 25)
    d = ImageDraw.Draw(c); d.rectangle((260, 620, 820, 1360), fill=(250, 250, 246), outline=(200, 196, 190), width=4)
    for yy in range(720, 1340, 70): d.line((300, yy, 780, yy), fill=(170, 200, 235), width=3)
    lapiz(c, 820, 1520 + 6 * math.sin(T * 2), 1.0, -35)
    if T >= TA36: chip(c, "3 – 6 AÑOS", 540, 430, 88, (60, 120, 220), k=pop(T, TA36, .3), rot=-3)
    if T >= TLEE: rotulo(c, "¿NO LEE NI ESCRIBE?", 540, 820, 74, CREMA, OL, 3, k=pop(T, TLEE, .3))
    if T >= TPARA: rotulo(c, "ESTO ES PARA TI", 540, 1060, 84, ROJO, CREMA, -3, k=pop(T, TPARA, .3))
    return c

def sc_03(T):
    """«Es el libro de Mateo: 109 páginas en PDF para imprimir en casa.»: la impresora saca páginas reales del libro."""
    c = fondo((255, 236, 190), (250, 200, 140))
    t0 = TS["S03"]; pages = [6, 16, 19]
    for i, n in enumerate(pages):
        u = ease(u_(T, t0 + .3 + i * 1.0, .9))
        if u > 0: hoja(c, n, 540 + (i - 1) * 40 * u, 1000 - 210 * u + i * 6, 360, (i - 1) * 6 * u, k=1.0)
    impresora(c, 540, 1060, 1.0)
    rotulo(c, "EL LIBRO DE MATEO", 540, 300, 86, (60, 160, 90), CREMA, -2, k=pop(T, t0, .3))
    if T >= T109: chip(c, "109 PÁGINAS", 300, 470, 66, ROJO, k=pop(T, T109, .3), rot=-5)
    if T >= TPDF: chip(c, "PDF", 820, 470, 66, (60, 120, 220), k=pop(T, TPDF, .3), rot=5)
    if T >= TIMP: chip(c, "IMPRIME EN CASA", 540, 1540, 64, OL, k=pop(T, TIMP, .3))
    return c

def sc_04(T):
    """Trazos → letras → sílabas → 12 cuentos: cada parte con su página real."""
    c = fondo((214, 236, 250), (170, 210, 240))
    if T < TLET: n, lab, col, tt = 8, "1  TRAZOS", (240, 150, 40), TTRA
    elif T < TSIL: n, lab, col, tt = 32, "2  LETRAS", (232, 85, 109), TLET
    elif T < TCUE: n, lab, col, tt = 79, "3  SÍLABAS", (60, 120, 220), TSIL
    else: n, lab, col, tt = None, "4  12 CUENTOS", (60, 160, 90), TCUE
    if n:
        k = pop(T, max(tt, TS["S04"]), .3); hoja(c, n, 540, 900, 600, 3 * math.sin(T * 2), k=k)
    else:
        libritos(c, T, TCUE, 540, 820)
        rotulo(c, "PARA LEER SOLITO", 540, 1150, 78, CREMA, OL, 3, k=pop(T, EX("S04", "solito"), .3)) if T >= EX("S04", "solito") else None
    chip(c, lab, 540, 330, 84, col, k=pop(T, max(tt, TS["S04"]), .3), rot=-2)
    return c

def sc_05(T):
    """«Solo una página al día. 10 minutos. Sin pantallas.»"""
    c = fondo((255, 246, 220), (250, 224, 170))
    if T < TMIN:
        hoja(c, 17, 540, 900, 520, -3, k=pop(T, TS["S05"], .3)); chip(c, "1 PÁGINA AL DÍA", 540, 330, 80, ROJO, k=pop(T, TPAG, .3)) if T >= TPAG else None
    elif T < TSIN:
        reloj(c, 540, 860, 300, T, pop(T, TMIN, .3)); chip(c, "10 MINUTOS", 540, 330, 88, (60, 120, 220), k=pop(T, TMIN, .3))
    else:
        movil_tachado(c, 540, 860, 1.25, pop(T, TSIN, .3)); chip(c, "SIN PANTALLAS", 540, 330, 88, (226, 60, 70), k=pop(T, TSIN, .3))
    return c

def sc_06(T):
    """«¡Y lo puedes imprimir todas las veces que quieras!»: copias que salen sin parar; Mateo feliz."""
    c = FONDO("bg_cuarto", 4).copy()
    t0 = TS["S06"]
    for i in range(7):
        u = ((T - t0) * 1.6 - i * .35)
        if u <= 0: continue
        u = min(u, 1.4); hoja(c, 19 if i % 2 else 16, 200 + i * 55, 960 - 330 * ease(min(1, u)) - i * 12, 260, -14 + i * 4, k=1.0)
    impresora(c, 360, 1050, .75)
    nino(c, "feliz", 820, 700 + 6 * math.sin(T * 3), .52, T, "S06")
    if T >= TTOD: rotulo(c, "¡TODAS LAS VECES", 540, 300, 80, ROJO, CREMA, -3, k=pop(T, TTOD, .3)); rotulo(c, "QUE QUIERAS!", 540, 420, 80, ROJO, CREMA, 2, k=pop(T, TTOD + .15, .3))
    return c

def sc_07(T):
    """«El enlace está en la bio. Hoy puede ser su primera página.»: perfil real; aro y flecha en el enlace de la bio."""
    c = fondo((250, 236, 200), (246, 214, 160))
    perfil_full(c, T, pop(T, TS["S07"], .35))
    (x0, y0), (x1, y1) = BIO_BOX
    if T >= TENL - .1:
        aro(c, BIO_BOX, T, (255, 60, 90), 20); flecha_arriba2(c, (x0 + x1) / 2, y1 + 34, T, pop(T, TENL, .3) * .85, (255, 205, 60))
    if T >= TBIO: rotulo(c, "¡TOCA AQUÍ!", 540, 1540, 92, ROJO, CREMA, -3, k=pop(T, TBIO, .3))
    chip(c, "50% DE DESCUENTO", 540, 200, 70, (60, 160, 90), k=pop(T, TS["S07"] + .2, .3), rot=-2)
    return c

def perfil_top(c, T): pass
SCENES = [(0, sc_01), (TS["S02"], sc_02), (TS["S03"], sc_03), (TS["S04"], sc_04), (TS["S05"], sc_05), (TS["S06"], sc_06), (TS["S07"], sc_07)]
IMPACTS = [TMIRA, T109, TSIN, TBIO]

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
    efx = [(sx("brillo"), TMIRA, -17), (sx("whoosh"), TS["S03"], -21), (sx("whoosh"), TS["S04"], -22), (sx("whoosh"), TS["S05"], -22), (sx("brillo"), TTOD, -19), (sx("resultado"), TBIO, -16)]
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
    else: video(os.path.join(HERE, "video_libro_de_mateo_cta.mp4"))
