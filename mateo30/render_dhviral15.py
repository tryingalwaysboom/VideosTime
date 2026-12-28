"""CTA del vídeo del chicle de @mateopregunta: lo que se tragó sale censurado y a mamá se le para el mundo. Uso: python3 render_dhviral15.py still t… | info | video"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_d101 as V                      # mundo visual de la serie de Navidad (sala, ventana, luces, motas)
import importlib.util
from PIL import Image, ImageDraw

os.environ["GUION"] = "guion_dhviral15"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dhviral15")
_spec = importlib.util.spec_from_file_location("R2", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
R.LAY = V.R.LAY
R.GAP.clear(); R.GAP.update({f"S{i:02d}": .12 for i in range(2, 7)}); R.GAP["S02"] = 1.05
R.TL, R.TOTAL = R.timeline()
R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}
R.TOTAL = float(math.ceil(R.TL["S06"][1] + .75))                      # corte en seco, segundos enteros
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
TMP = os.path.join(HERE, "tmp_dhviral15"); os.makedirs(TMP, exist_ok=True)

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




import numpy as np, cv2
TMAL = EX("S01", "malo"); TSE = EX("S01", "se"); TADE = EX("S01", "adentro"); TPIP = E("S01") + .02; FPIP = S("S02") - .1
TYA = EX("S02", "a"); TPAR = EX("S02", "paró"); TMUN = EX("S02", "mundo"); TQUE = EX("S03", "se")
TNIN = EX("S04", "niña"); TTAM = EX("S04", "también"); TTRA = EX("S04", "tragué"); TENT = EX("S05", "entró"); TDEN = EX("S05", "dentro")
TCUE = EX("S05", "está"); TNUE = EX("S05", "nueva"); TMATP = EX("S05", "mateo"); TCON = EX("S06", "confiesa"); TTU = EX("S06", "tú"); TUNO = EX("S06", "uno"); TFIN = E("S06") + .08
T0C = TPIP + .12                                                          # la taza empieza a caer con el piiip
def empuje(c, k, fx=540, fy=800):
    if k <= 1.001: return c
    M = np.float32([[k, 0, fx * (1 - k)], [0, k, fy * (1 - k)]])
    return Image.fromarray(cv2.warpAffine(np.asarray(c.convert("RGB")), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)).convert("RGBA")
def _pega(c, im, x, y):
    x, y = int(x), int(y); x0, y0 = max(0, -x), max(0, -y); x1, y1 = min(im.width, W - x), min(im.height, H - y)
    if x1 > x0 and y1 > y0: c.alpha_composite(im.crop((x0, y0, x1, y1)), (max(0, x), max(0, y)))

def nino(c, kind, hx, hy, s, T, lid):
    hab = talk(lid, T) if lid else False
    V.put(c, f"preg_{kind}_hab" if hab else f"preg_{kind}", hx, hy + 498 * s, s)
    if hab: V.mouth(c, hx, hy + 150 * s, T, True, int(26 * s))

def aro(c, box, T, col=(255, 205, 60), r=26):
    (x0, y0), (x1, y1) = box; d = ImageDraw.Draw(c); p = 6 + 6 * abs(math.sin(T * 6))
    for i, a in ((0, 255), (1, 120)):
        e = p + i * 12; d.rounded_rectangle((x0 - e, y0 - e, x1 + e, y1 + e), r + e, outline=col + (a,), width=12 - i * 5)
def mosaico(c, box, T, cols, rows, seed=0):
    x0, y0, x1, y1 = box; d = ImageDraw.Draw(c); r = random.Random(int(T * 10) + seed); w, h = (x1 - x0) / cols, (y1 - y0) / rows
    for i in range(cols):
        for j in range(rows): v = r.randint(20, 215); d.rectangle((x0 + i * w, y0 + j * h, x0 + (i + 1) * w, y0 + (j + 1) * h), fill=(v, v, min(255, v + 14)))
def barra_boca(c, x, y, s, T, k):
    if k <= .02: return
    lay = Image.new("RGBA", (520, 190)); d = ImageDraw.Draw(lay); d.rectangle((8, 8, 512, 182), fill=(14, 14, 18)); d.rectangle((20, 20, 500, 170), outline=(255, 255, 255), width=5)
    d.text((260, 95), "¡PIIIIP!", font=V.font(V.F_ANTON, 118), fill=AMA, anchor="mm"); paste_rot(c, lay, x + 5 * math.sin(T * 60), y, k * s, -3)

def _luz(im, x, y, r, col, a, q=8):
    g = Image.new("RGBA", (im.width // q, im.height // q), col + (0,)); d = ImageDraw.Draw(g)
    for k in range(12, 0, -1): rr = r * k / 12 / q; d.ellipse((x / q - rr, y / q - rr, x / q + rr, y / q + rr), fill=col + (int(a * (1 - k / 13) ** 1.6),))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(r / q / 9)).resize(im.size, Image.BICUBIC))
def bocad(c, T, k, x, y, s, lado=-1):
    """la pregunta, pixelada"""
    if k <= .02: return
    lay = Image.new("RGBA", (900, 460)); d = ImageDraw.Draw(lay); bx = 210 if lado < 0 else 690; col = (255, 250, 236); tri = [(bx - 56, 330), (bx + 56, 330), (bx + lado * 70, 446)]; d.polygon(tri, fill=col, outline=OL, width=10); d.rounded_rectangle((10, 10, 890, 350), 90, fill=col, outline=OL, width=11); d.polygon([(bx - 46, 334), (bx + 46, 334), (bx + lado * 62, 430)], fill=col)
    d.text((98, 178), "¿", font=V.font(V.F_ANTON, 210), fill=(110, 80, 190), anchor="mm"); d.text((802, 178), "?", font=V.font(V.F_ANTON, 210), fill=(110, 80, 190), anchor="mm"); mosaico(lay, (170, 74, 730, 166), T, 18, 3); mosaico(lay, (170, 194, 650, 286), T, 16, 3, 7); paste_rot(c, lay, x, y, k * s, 1.3 * math.sin(T * 6))

# ---------------------------------------------------------------- salón de tarde con lluvia; todo se mueve hasta que «se para el mundo»
def reloj_mundo(T):
    """tiempo del mundo: corre, se frena en «paró» y arranca al final"""
    f = min(T, TPAR); return f if T < TFIN else TPAR + (T - TFIN) * 1.3
def FR(T): return 0.0 if T < TPAR else (1 - clamp((T - TFIN) / .12) if T >= TFIN else ease(clamp((T - TPAR) / .3)))
@lru_cache(2)
def SALON(q=1):
    im = Image.new("RGBA", (W, H), (240, 196, 150, 255)); d = ImageDraw.Draw(im)
    for x in range(0, W, 120): d.rectangle((x, 0, x + 60, 1210), fill=(246, 206, 162))
    d.rectangle((0, 1130, W, 1216), fill=(250, 240, 224), outline=OL, width=6); d.rectangle((-10, 1210, W + 10, H), fill=(190, 122, 82), outline=OL, width=8)
    for k in range(7): d.line((540 + (k - 3) * 170, 1214, 540 + (k - 3) * 420, H), fill=(166, 102, 66), width=6)
    d.ellipse((60, 1330, 1020, 1620), fill=(92, 150, 190), outline=OL, width=8); d.ellipse((110, 1356, 970, 1590), outline=(230, 236, 240), width=12)
    d.rounded_rectangle((52, 300, 470, 800), 16, fill=(250, 246, 236), outline=OL, width=9)                            # ventana
    d.rounded_rectangle((604, 760, 1130, 1230), 60, fill=(80, 150, 140), outline=OL, width=9); d.rounded_rectangle((560, 960, 1130, 1260), 50, fill=(98, 172, 160), outline=OL, width=9); d.rounded_rectangle((540, 900, 640, 1262), 44, fill=(80, 150, 140), outline=OL, width=9)   # sofá
    d.rounded_rectangle((800, 850, 980, 1000), 24, fill=(250, 200, 90), outline=OL, width=7)
    return im
def perro(c, x, y, s, a, T):
    """perrito saltando a por la pelota (dibujado de cero)"""
    k = 2; lay = Image.new("RGBA", (520 * k, 420 * k)); d = ImageDraw.Draw(lay); q = lambda *v: [n * k for n in v]; C1, C2, O = (226, 164, 96), (250, 236, 214), max(1, 7 * k)
    w = 14 * math.sin(T * 16); d.line(q(110, 220, 60, 170 + w, 52, 130 + w), fill=OL, width=34 * k, joint="curve"); d.line(q(110, 220, 60, 170 + w, 54, 136 + w), fill=C1, width=20 * k, joint="curve")
    for (x0, y0, x1, y1) in ((140, 270, 96, 340), (170, 280, 140, 356), (290, 260, 340, 330), (316, 250, 376, 306)): d.line(q(x0, y0, x1, y1), fill=OL, width=44 * k); d.line(q(x0, y0, x1, y1), fill=C1, width=30 * k); d.ellipse(q(x1 - 22, y1 - 18, x1 + 22, y1 + 18), fill=C2, outline=OL, width=O)
    d.rounded_rectangle(q(96, 176, 340, 296), 58 * k, fill=C1, outline=OL, width=O); d.ellipse(q(150, 236, 290, 290), fill=C2)
    d.ellipse(q(290, 70, 450, 224), fill=C1, outline=OL, width=O); d.ellipse(q(386, 136, 480, 214), fill=C2, outline=OL, width=O); d.ellipse(q(450, 142, 484, 170), fill=OL); d.chord(q(404, 170, 462, 226), 0, 180, fill=(200, 60, 80), outline=OL, width=5 * k)
    d.ellipse(q(366, 108, 394, 142), fill=OL); d.ellipse(q(374, 112, 384, 122), fill=(255, 255, 255)); d.polygon([tuple(q(*p)) for p in ((312, 90), (262, 120), (270, 196), (322, 160))], fill=(168, 108, 60), outline=OL, width=O)
    d.line(q(306, 214, 352, 232), fill=(226, 72, 80), width=18 * k); lay = lay.rotate(a, resample=Image.BICUBIC, expand=False).resize((int(520 * s), int(420 * s)), Image.LANCZOS); _pega(c, lay, x - 260 * s, y - 210 * s)
def mundo(T, taza=True, perro_=True):
    w = reloj_mundo(T); c = SALON().copy(); d = ImageDraw.Draw(c)
    v = Image.new("RGBA", (370, 452), (120, 150, 190, 255)); q = ImageDraw.Draw(v); q.ellipse((-60, 300, 200, 520), fill=(86, 130, 120)); q.ellipse((140, 330, 460, 560), fill=(74, 116, 110)); r = random.Random(4)
    for _ in range(40): x, y0, sp = r.randint(0, 370), r.randint(0, 460), r.uniform(520, 800); y = (y0 + sp * w) % 500 - 30; q.line((x, y, x - 4, y + 34), fill=(214, 232, 250), width=5)
    c.alpha_composite(v, (76, 324)); d.rectangle((76, 324, 446, 776), outline=OL, width=6); d.rectangle((252, 324, 270, 776), fill=(250, 246, 236)); d.rectangle((76, 540, 446, 558), fill=(250, 246, 236))
    cx, cy = 800, 520; d.rounded_rectangle((cx - 110, cy - 110, cx + 110, cy + 330), 40, fill=(150, 88, 60), outline=OL, width=9); d.rounded_rectangle((cx - 74, cy + 104, cx + 74, cy + 300), 20, fill=(94, 54, 40), outline=OL, width=6)      # reloj de péndulo
    a = .42 * math.sin(w * 5.2); px, py = cx + 150 * math.sin(a), cy + 96 + 150 * math.cos(a); d.line((cx, cy + 100, px, py), fill=ORO, width=9); d.ellipse((px - 26, py - 26, px + 26, py + 26), fill=ORO, outline=OL, width=6)
    d.ellipse((cx - 92, cy - 92, cx + 92, cy + 92), fill=CREMA, outline=OL, width=8)
    for h in range(12): t = h * math.pi / 6; d.line((cx + 74 * math.sin(t), cy - 74 * math.cos(t), cx + 84 * math.sin(t), cy - 84 * math.cos(t)), fill=OL, width=6)
    for t, l, g, col in ((1.1, 44, 11, OL), (2.6, 62, 8, OL), (math.floor(w * 2) * .52, 70, 5, ROJO)): d.line((cx, cy, cx + l * math.sin(t), cy - l * math.cos(t)), fill=col, width=g)
    d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=OL)
    if perro_:
        f = (w * 1.05 + .5 - TPAR * 1.05) % 1.0; h = 4 * f * (1 - f); perro(c, 730, 1330 - 250 * h, .74, 16 * (1 - 2 * f), w); b = ((w * 1.05 + .5 - TPAR * 1.05) % 1.0); by = 1000 - 170 * 4 * b * (1 - b); d.ellipse((975 - 42, by - 42, 975 + 42, by + 42), fill=(226, 72, 80), outline=OL, width=7); d.arc((975 - 30, by - 30, 975 + 30, by + 30), 200, 300, fill=(255, 255, 255), width=7)
    if taza and w > T0C: la_taza(c, w)
    return c
def la_taza(c, w):
    """la taza de mamá se cae; el café se queda en el aire"""
    u = (w - T0C) / (TPAR - T0C); y = 640 + 330 * u * u if u <= 1 else 970 + 900 * (u - 1); x = 556 + 14 * u; lay = Image.new("RGBA", (420, 460)); d = ImageDraw.Draw(lay); k = min(1.15, u); r = random.Random(11)
    if k > .25:
        CAF = (122, 72, 44); d.polygon([(180, 210)] + [(210 + (60 + 92 * k * (.7 + .3 * ((i * 7) % 5) / 4)) * math.cos(-2.75 + i * .24), 230 + (60 + 120 * k * (.6 + .4 * ((i * 3) % 4) / 3)) * math.sin(-2.75 + i * .24)) for i in range(10)] + [(250, 230)], fill=CAF, outline=OL, width=6)
        for _ in range(13): a = r.uniform(-2.9, -.3); q = 110 + 110 * k * r.random(); g = r.uniform(7, 17); X, Y = 210 + q * math.cos(a), 250 + q * math.sin(a); d.ellipse((X - g, Y - g, X + g, Y + g), fill=CAF, outline=OL, width=4)
    t = Image.new("RGBA", (260, 220)); q = ImageDraw.Draw(t); q.arc((150, 50, 236, 150), -90, 100, fill=OL, width=30); q.arc((156, 56, 230, 144), -90, 100, fill=(250, 246, 236), width=16); q.rounded_rectangle((40, 30, 180, 180), 24, fill=(250, 246, 236), outline=OL, width=8); corazon(q, 110, 106, 34, ROJO); t = t.rotate(26 + 44 * k, resample=Image.BICUBIC, expand=True); lay.alpha_composite(t, (int(210 - t.width / 2), int(290 - t.height / 2))); _pega(c, lay, x - 210, y - 290)
def parado(c, T):
    """el mundo pierde el color: todo azul menos Mateo"""
    f = FR(T)
    if f <= 0: return c
    a = np.asarray(c.convert("RGB")); g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY); t = np.dstack([cv2.convertScaleAbs(g, alpha=.56, beta=14), cv2.convertScaleAbs(g, alpha=.72, beta=26), cv2.convertScaleAbs(g, alpha=.9, beta=62)]); r = Image.fromarray(cv2.addWeighted(a, 1 - .92 * f, t, .92 * f, 0)).convert("RGBA")
    d = ImageDraw.Draw(r); q = random.Random(17)
    for _ in range(34): x, y, s = q.randint(20, W - 20), q.randint(230, 1330), q.uniform(3, 7) * f; y += 5 * math.sin(T * 1.4 + x); d.ellipse((x - s, y - s, x + s, y + s), fill=(226, 240, 255))
    return r
def onda(c, T):
    u = (T - TPAR) / .55
    if not 0 < u < 1: return
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); r = 1500 * ease(u)
    for k, a in ((0, 230), (40, 130), (90, 70)): d.ellipse((800 - r + k, 520 - r + k, 800 + r - k, 520 + r - k), outline=(236, 246, 255, int(a * (1 - u))), width=16)
    c.alpha_composite(lay)
def mateo(c, kind, x, y, s, T, lid=None, pies=True):
    """Mateo de cuerpo entero con la camiseta amarilla"""
    lay = Image.new("RGBA", (W, H)); b = 4 * math.sin(T * 3); nino(lay, kind, x, y + b, s, T, lid); yc = int(y + b + 800 * s); d = ImageDraw.Draw(c); k = s / .52; yf = yc + 100 * k
    for sg in (-1, 1): d.rectangle((x + sg * 42 * k - 31 * k, yc - 20, x + sg * 42 * k + 31 * k, yf - 12 * k), fill=(60, 110, 200), outline=OL, width=6); d.rounded_rectangle((x + sg * 48 * k - 42 * k, yf - 34 * k, x + sg * 48 * k + 40 * k, yf + 6 * k), int(18 * k), fill=CREMA, outline=OL, width=6)
    a = lay.crop((0, 0, W, min(H, yc))); c.alpha_composite(a, (0, 0)); row = np.asarray(a)[-4, :, 3]; xs = np.nonzero(row > 200)[0]
    if len(xs): d.line((int(xs[0]), yc, int(xs[-1]), yc), fill=OL, width=7)
def secreto(c, x, y, r, T, k=1.0):
    """lo que se tragó: una cosa pixelada que brilla en la barriga"""
    if k <= .02: return
    r *= k * (1 + .07 * math.sin(T * 7)); _luz(c, int(x), int(y), int(r * 2.6), (255, 240, 170), 190, 6); n = int(r * 2); lay = Image.new("RGBA", (n, n)); q = random.Random(int(T * 9)); d = ImageDraw.Draw(lay); m = 7; w = n / m
    for a in range(m):
        for b in range(m): v = q.randint(40, 225); d.rectangle((a * w, b * w, a * w + w, b * w + w), fill=(v, v, min(255, v + 14)))
    M = Image.new("L", (n, n), 0); ImageDraw.Draw(M).ellipse((2, 2, n - 2, n - 2), fill=255); lay.putalpha(M); _pega(c, lay, x - n / 2, y - n / 2); d = ImageDraw.Draw(c); d.ellipse((x - r, y - r, x + r, y + r), outline=OL, width=8); d.ellipse((x - r - 9, y - r - 9, x + r + 9, y + r + 9), outline=(255, 240, 170), width=7)
def cerca(T, kind, lid=None, s=1.24, y=790, x=540):
    c = mundo(T).resize((W * 13 // 10, H * 13 // 10), Image.BILINEAR).crop((60, 180, 60 + W, 180 + H)).filter(ImageFilter.GaussianBlur(7)); c = parado(c, T); nino(c, kind, x, y + 5 * math.sin(T * 3), s, T, lid); return c

MXX = 285
def sc_01(T):
    if T < TMAL + .3: return empuje(cerca(T, "timido", "S01"), 1 + .05 * T, 540, 760)
    if T < TADE - .1: c = mundo(T); mateo(c, "timido", MXX, 800, .6, T, "S01"); return empuje(c, 1 + .05 * (T - TMAL), 420, 850)
    if T < TPIP: return empuje(cerca(T, "susto", "S01", 1.3), 1 + .06 * (T - TADE), 540, 800)
    c = cerca(T, "susto", None, 1.3); barra_boca(c, 540, 1000, 1.05, T, pop(T, TPIP, .12) if T < FPIP else 0); return empuje(c, 1.05 + .09 * (T - TPIP), 540, 860)
def sc_02(T):
    if T < TPAR + .55:
        c = parado(mundo(T), T); mateo(c, "susto" if T > TPAR else "timido", MXX, 800, .6, T)
        if T < TYA + .1: bocad(c, T, pop(T, TS["S02"] + .06, .3), 470, 420, .82)
        onda(c, T); return empuje(c, 1 + .03 * (T - TS["S02"]), 640, 800)
    c = parado(mundo(T), T); return empuje(c, 1.75 + .12 * (T - TPAR - .55), 640, 960)                                # la taza, el perro y el reloj, quietos en el aire
def sc_03(T):
    f = T < TQUE - .06; c = parado(mundo(T, perro_=not f or True), T)
    if f: mateo(c, "timido", 330, 760, .74, T, "S03"); return empuje(c, 1 + .05 * (T - TS["S03"]), 420, 820)
    c = c.filter(ImageFilter.GaussianBlur(5)); mateo(c, "timido", 540, 700, .98, T, "S03"); secreto(c, 540, 700 + 525 * .98, 116, T, pop(T, TQUE + .1, .3)); return empuje(c, 1 + .05 * (T - TQUE), 540, 900)

def nina(c, x, y, s, T, abre=0.0, ojos_="abiertos"):
    """mamá de niña: coletas y vestido (dibujada de cero)"""
    k = 2; lay = Image.new("RGBA", (900 * k, 1500 * k)); d = ImageDraw.Draw(lay); q = lambda *v: [n * k for n in v]; PI, PE, VE, O = (246, 206, 166), (92, 52, 34), (222, 96, 128), 8 * k; w = 10 * math.sin(T * 3)
    for sg in (-1, 1): X = 450 + sg * 262; d.ellipse(q(X - 78, 190 + w * sg * .4, X + 78, 440 + w * sg * .4), fill=PE, outline=OL, width=O); d.ellipse(q(X - sg * 40 - 32, 170, X - sg * 40 + 32, 234), fill=(250, 200, 90), outline=OL, width=O)
    d.polygon([tuple(q(*p)) for p in ((330, 620), (570, 620), (760, 1500), (140, 1500))], fill=VE, outline=OL, width=O); d.rectangle(q(404, 560, 496, 650), fill=(226, 176, 136), outline=OL, width=O); d.pieslice(q(320, 560, 580, 740), 0, 180, fill=(255, 250, 240), outline=OL, width=O)
    for sg in (-1, 1): d.line(q(450 + sg * 120, 680, 450 + sg * 230, 900), fill=OL, width=84 * k); d.line(q(450 + sg * 120, 680, 450 + sg * 228, 896), fill=VE, width=66 * k); d.ellipse(q(450 + sg * 236 - 46, 870, 450 + sg * 236 + 46, 962), fill=PI, outline=OL, width=O)
    d.ellipse(q(208, 130, 692, 604), fill=PE, outline=OL, width=O); d.ellipse(q(232, 178, 668, 600), fill=PI, outline=OL, width=O); d.pieslice(q(222, 130, 678, 470), 180, 360, fill=PE); d.arc(q(208, 130, 692, 604), 180, 360, fill=OL, width=O); d.polygon([tuple(q(*p)) for p in ((230, 300), (450, 296), (670, 300), (620, 352), (540, 306), (450, 356), (360, 306), (280, 352))], fill=PE)
    for sg in (-1, 1):
        ex = 450 + sg * 96
        if ojos_ == "abiertos": d.ellipse(q(ex - 44, 360, ex + 44, 452), fill=(255, 255, 255), outline=OL, width=6 * k); d.ellipse(q(ex - 22, 382, ex + 22, 428), fill=PE); d.ellipse(q(ex - 6, 386, ex + 10, 402), fill=(255, 255, 255))
        else: d.arc(q(ex - 44, 390, ex + 44, 450), 200, 340, fill=OL, width=10 * k)
        d.ellipse(q(ex + sg * 40 - 38, 456, ex + sg * 40 + 38, 500), fill=(244, 140, 140))
    if abre > .05: d.ellipse(q(450 - 44, 498, 450 + 44, 504 + 66 * abre), fill=(122, 30, 44), outline=OL, width=6 * k)
    else: d.arc(q(410, 480, 490, 536), 20, 160, fill=OL, width=8 * k)
    lay = lay.resize((int(900 * s), int(1500 * s)), Image.LANCZOS); _pega(c, lay, x - 450 * s, y - 380 * s)
def sepia(c):
    a = cv2.transform(np.asarray(c.convert("RGB")), np.array([[.42, .62, .2], [.34, .54, .17], [.24, .4, .16]], "float32")); return Image.fromarray(np.clip(a, 0, 255).astype("uint8")).convert("RGBA")
@lru_cache(1)
def ANTES():
    im = Image.new("RGBA", (W, H), (196, 220, 210, 255)); d = ImageDraw.Draw(im)
    for x in range(0, W, 90):
        for y in range((x // 90 % 2) * 50, H, 100): d.ellipse((x + 30, y + 30, x + 52, y + 52), fill=(240, 180, 170)); d.ellipse((x + 37, y + 37, x + 45, y + 45), fill=(250, 230, 150))
    d.rectangle((0, 1180, W, H), fill=(170, 120, 90), outline=OL, width=8); d.rounded_rectangle((60, 760, 330, 1190), 20, fill=(150, 96, 66), outline=OL, width=8); d.rounded_rectangle((90, 690, 300, 770), 12, fill=(190, 110, 80), outline=OL, width=7); d.rounded_rectangle((100, 560, 290, 700), 24, fill=(230, 210, 180), outline=OL, width=8); d.ellipse((130, 590, 210, 670), fill=(120, 160, 170), outline=OL, width=6)
    return im
def sc_04(T):
    """la foto vieja: mamá, de niña, también se lo tragó"""
    if T < TNIN - .3:
        c = parado(mundo(T), T); mateo(c, "timido", MXX, 800, .6, T); secreto(c, MXX, 800 + 525 * .6, 71, T); rr = ease(clamp((T - TS["S04"]) / .4)); f = foto(T).resize((int(W * .5), int(H * .42)), Image.BILINEAR) if False else None
        lay = marco(T); paste_rot(c, lay, 700, 900 + 900 * (1 - rr), .62, -5 + 2 * math.sin(T * 2)); return empuje(c, 1 + .1 * (T - TS["S04"]), 700, 900)
    c = ANTES().copy(); u = ease(clamp((T - TTRA + .12) / .42)); ab = .9 if TTAM - .15 < T < TTRA else 0; nina(c, 540, 700, 1.12, T, ab, "abiertos" if T < TTRA + .05 else "cerrados"); c = sepia(c)
    v = pop(T, TNIN - .1, .25)
    if T < TTRA - .12: secreto(c, 804 - 250 * ease(clamp((T - TTAM + .2) / .6)), 1235 - 380 * ease(clamp((T - TTAM + .2) / .6)), 56, T, v)
    else: secreto(c, 540, 855 + 340 * u, 56 + 26 * (u >= 1), T)
    d = ImageDraw.Draw(c); r = random.Random(int(T * 12))
    for _ in range(7): x, y = r.randint(0, W), r.randint(0, H); d.line((x, y, x + r.randint(-8, 8), y + r.randint(10, 60)), fill=(250, 236, 200), width=3)
    for z in range(0, H, 150): d.rounded_rectangle((8, z + 40, 48, z + 104), 8, fill=(30, 20, 20)); d.rounded_rectangle((W - 48, z + 40, W - 8, z + 104), 8, fill=(30, 20, 20))
    return empuje(c, 1 + .05 * (T - TNIN + .3), 540, 800)
@lru_cache(1)
def _marco():
    c = ANTES().copy(); nina(c, 540, 700, 1.0, 0, 0); c = sepia(c).crop((60, 250, 1020, 1330)).resize((640, 720), Image.LANCZOS); lay = Image.new("RGBA", (760, 900)); d = ImageDraw.Draw(lay); d.rectangle((20, 24, 756, 896), fill=(0, 0, 0, 80)); d.rectangle((8, 8, 744, 884), fill=(252, 248, 238), outline=OL, width=8); lay.paste(c, (56, 56)); ImageDraw.Draw(lay).rectangle((56, 56, 696, 776), outline=OL, width=6); return lay
def marco(T): return _marco()
@lru_cache(1)
def PORTAL():
    im = Image.new("RGBA", (W, H), (22, 26, 66, 255)); d = ImageDraw.Draw(im); r = random.Random(6)
    for k in range(9, 0, -1): q = 130 + k * 120; d.ellipse((540 - q, 800 - q, 540 + q, 800 + q), fill=(22 + (9 - k) * 9, 26 + (9 - k) * 12, 66 + (9 - k) * 17))
    d.rectangle((0, 1240, W, H), fill=(36, 40, 92), outline=OL, width=8); return im
def sc_05(T):
    if T < TCUE - .12:                                                     # la puerta redonda «?»: Mateo, linterna en mano, va a entrar
        c = PORTAL().copy(); ab = ease(clamp((T - TENT - .25) / .9)); q = 330; d = ImageDraw.Draw(c); d.ellipse((620 - q - 34, 780 - q - 34, 620 + q + 34, 780 + q + 34), fill=(96, 110, 170), outline=OL, width=10)
        for h in range(12): t = h * math.pi / 6; X, Y = 620 + (q + 17) * math.cos(t), 780 + (q + 17) * math.sin(t); d.ellipse((X - 11, Y - 11, X + 11, Y + 11), fill=(190, 200, 236), outline=OL, width=4)
        d.ellipse((620 - q, 780 - q, 620 + q, 780 + q), fill=(255, 226, 150)); mosaico(c, (390, 640, 850, 920), T, 13, 8); d.ellipse((620 - q, 780 - q, 620 + q, 780 + q), outline=OL, width=10); lay = Image.new("RGBA", (W, H)); e = ImageDraw.Draw(lay)
        w = q * (1 - .86 * ab); e.ellipse((620 - q, 780 - q, 620 - q + 2 * w, 780 + q), fill=(120, 134, 196), outline=OL, width=10); e.text((620 - q + w, 780), "?", font=V.font(V.F_ANTON, 330), fill=AMA, anchor="mm", stroke_width=12, stroke_fill=OL) if ab < .3 else None; c.alpha_composite(lay)
        if ab > .1: _luz(c, 620, 780, 720, (255, 236, 170), int(150 * ab))
        x = 210 + 60 * ease(clamp((T - TENT) / .6)); mateo(c, "susto" if T > TENT + .4 else "neutral", x, 850, .56, T); return empuje(c, 1 + .07 * (T - TS["S05"]), 520, 820)
    c = parado(mundo(T), T).filter(ImageFilter.GaussianBlur(14)); lay = Image.new("RGBA", (W, H)); lay.alpha_composite(MOVIL()); (x0, y0), (x1, y1) = TILE_BOX; k = pop(T, TCUE - .12, .3)
    if T >= TCUE + .2: aro(lay, TILE_BOX, T, (255, 205, 60), 14); dedo(lay, (x0 + x1) / 2, y1 - 120, T, TCUE + .25)
    if T >= TNUE: rotulo(lay, "¿QUÉ SE TRAGÓ?", 668, 1000, 68, ROJO, CREMA, 3, k=pop(T, TNUE, .3))
    if T >= TMATP: aro(lay, SEG_BOX, T + .3, (255, 205, 60), 44); rotulo(lay, "¡SÉ DE LOS PRIMEROS!", 440, 452, 58, (60, 150, 100), CREMA, -2, k=pop(T, TMATP + .1, .3))
    if k < .999: paste_rot(c, lay, 540, 960, max(.05, k), 0)
    else: c.alpha_composite(lay)
    return c
def carta(c, x, y, num, l1, l2, col, k, T):
    if k <= .02: return
    lay = Image.new("RGBA", (460, 400)); d = ImageDraw.Draw(lay); d.rounded_rectangle((16, 66, 452, 392), 50, fill=(0, 0, 0, 80)); d.rounded_rectangle((8, 54, 444, 380), 50, fill=col, outline=OL, width=10)
    for i, t in enumerate((l1, l2) if l2 else (l1,)): d.text((226, (176 + i * 112) if l2 else 226), t, font=V.font(V.F_ANTON, 100 if l2 else 124), fill=CREMA, anchor="mm", stroke_width=6, stroke_fill=OL)
    d.ellipse((168, 0, 284, 116), fill=ORO, outline=OL, width=8); d.text((226, 58), num, font=V.font(V.F_ANTON, 76), fill=OL, anchor="mm"); paste_rot(c, lay, x, y, k, 2.5 * math.sin(T * 3 + x))
def sc_06(T):
    if T >= TFIN:                                                          # el mundo arranca de golpe: cae la taza, y él lo va a repetir… ¡pi…! y corta
        if T < TFIN + .34: c = parado(mundo(T), T); mateo(c, "susto", MXX, 800, .6, T); return empuje(c, 1.05, 600, 850)
        c = cerca(T, "susto", None, 1.3); barra_boca(c, 540, 1000, 1.05, T, pop(T, TFIN + .34, .08)); return empuje(c, 1.08 + .2 * (T - TFIN - .34), 540, 860)
    c = parado(mundo(T), T); mateo(c, "timido", 540, 640, .74, T); secreto(c, 540, 640 + 525 * .74, 88, T)
    carta(c, 262, 1110, "1", "YO", "TAMBIÉN", (60, 150, 100), pop(T, TCON, .25), T); carta(c, 818, 1110, "2", "¡NUNCA!", "", (226, 72, 80), pop(T, TTU, .25), T)
    if T >= TTU + .4: rotulo(c, "COMENTA", 540, 310, 100, ROJO, CREMA, -3, k=pop(T, TTU + .4, .25))
    return empuje(c, 1 + .02 * (T - TS["S06"]), 540, 800)

SCENES = [(0, sc_01), (TS["S02"], sc_02), (TS["S03"], sc_03), (TS["S04"], sc_04), (TS["S05"], sc_05), (TS["S06"], sc_06)]
IMPACTS = [TPAR + .03, TTRA + .3]
def perfil_top(c, T): pass
def sintetiza():
    """piiip, tictac que se para, ¡glup! y taza: sintetizados y clavados a la imagen"""
    import wave
    sr = 48000; out = np.zeros(int((TOTAL + 1) * sr)); rg = np.random.default_rng(3)
    def pon(t, s): i = int(t * sr); s = s[:max(0, len(out) - i)]; out[i:i + len(s)] += s
    def pip(a, b): t = np.arange(int((b - a) * sr)) / sr; pon(a, .30 * np.sin(2 * np.pi * 1000 * t) * np.clip(np.minimum(t, t[-1] - t) / .008, 0, 1))
    pip(TPIP, FPIP); pip(TFIN + .34, TOTAL)
    def tic(t0, f): t = np.arange(int(.05 * sr)) / sr; pon(t0, .4 * np.sin(2 * np.pi * f * t) * np.exp(-t * 130))
    for k, x in enumerate(np.arange(.1, TPAR - .05, .5)): tic(x, 1900 if k % 2 else 1500)
    t = np.arange(int(.7 * sr)) / sr; f = 320 * np.exp(-t * 3.2) + 36; pon(TPAR - .02, .75 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 4.5))
    n = int((TS["S04"] - TPAR - .3) * sr); t = np.arange(n) / sr; pon(TPAR + .3, .05 * (np.sin(2 * np.pi * 392 * t) + np.sin(2 * np.pi * 523.25 * t) + .6 * np.sin(2 * np.pi * 783.99 * t)) * np.clip(np.minimum(t / .5, (t[-1] - t) / .4), 0, 1) * (.8 + .2 * np.sin(2 * np.pi * 3 * t)))
    t = np.arange(int(.26 * sr)) / sr; pon(TTRA - .02, .7 * np.sin(2 * np.pi * (330 * t - 480 * t ** 2)) * np.sin(np.pi * t / .26)); t = np.arange(int(.1 * sr)) / sr; pon(TTRA + .26, .45 * np.sin(2 * np.pi * (180 * t + 1300 * t ** 2)) * np.exp(-t * 30))
    for k in range(9): t = np.arange(int(.18 * sr)) / sr; pon(TFIN + .2 + rg.uniform(0, .07), .16 * np.sin(2 * np.pi * rg.uniform(2200, 5200) * t) * np.exp(-t * 28))
    w = wave.open(os.path.join(TMP, "sint.wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(out, -1, 1) * 32000).astype("<i2").tobytes()); w.close()

PROF = Image.open(os.path.join(HERE, "story", "perfil_mateopregunta_cta.jpg")).convert("RGBA")
PS, PX, PY = .70, 162, 262
PROF_S = PROF.resize((int(PROF.width * PS), int(PROF.height * PS)), Image.LANCZOS)
def P(x, y): return PX + PS * x, PY + PS * y
TILE_BOX = (P(4, 839), P(354, 1310)); SEG_BOX = (P(36, 379), P(456, 499))
@lru_cache(1)
def MOVIL():
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); w, h = PROF_S.size; x1, y1 = PX + w, PY + h
    d.rounded_rectangle((PX - 26, PY - 62, x1 + 34, y1 + 44), 70, fill=(0, 0, 0, 90)); d.rounded_rectangle((PX - 28, PY - 70, x1 + 28, y1 + 36), 70, fill=(24, 24, 34), outline=(120, 190, 235), width=6); d.rounded_rectangle((470, PY - 48, 610, PY - 22), 13, fill=(60, 62, 78))
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=255); lay.paste(PROF_S, (PX, PY), m); return lay
def dedo(c, x, y, T, t0):
    """pulsación: ondas y un botón de play sobre la miniatura"""
    k = pop(T, t0, .25)
    if k <= .02: return
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    for i in range(2): u = ((T - t0) * 1.1 + i * .5) % 1; r = 56 + 70 * u; d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 205, 60, int(255 * (1 - u))), width=9)
    r = 58 * k * (1 + .06 * math.sin(T * 9)); d.ellipse((x - r, y - r, x + r, y + r), fill=ROJO, outline=(255, 255, 255), width=8); d.polygon([(x - r * .3, y - r * .46), (x - r * .3, y + r * .46), (x + r * .52, y)], fill=(255, 255, 255)); c.alpha_composite(lay)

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
def _db(lid):
    import wave
    w = wave.open(os.path.join(R.VOZ, lid + ".wav")); a = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768; f = a[:len(a) // 2205 * 2205].reshape(-1, 2205); e = np.sqrt((f ** 2).mean(1)); return 20 * math.log10(np.sqrt((e[e > e.max() * .12] ** 2).mean()))
GAN = {k: -23 - _db(k) + (3 if k == "S01" else 0) for k in TL}      # voces al mismo nivel; el susurro del gancho, un poco más
def video(out):
    mudo = os.path.join(TMP, "mudo.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", mudo], stdin=subprocess.PIPE)
    for f in range(int(round(TOTAL * FPS))): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); p.wait()
    ins, flt = [], []
    for i, lid in enumerate(TL):
        ins += ["-i", os.path.join(R.VOZ, lid + ".wav")]; ms = max(0, int(TL[lid][0] * 1000))
        flt.append(f"[{i}:a]aresample=48000,volume={GAN[lid]:.2f}dB,afade=t=in:d=0.012,adelay={ms}|{ms},apad[a{i}]")
    n = len(TL)
    sintetiza()
    efx = [(sx("whoosh"), TS["S04"] + .05, -23), (sx("whoosh"), TCUE - .12, -23), (sx("resultado"), TCUE + .25, -21)]
    for j, (pth, t, db) in enumerate(efx):
        ins += ["-i", pth]; ms = max(0, int(t * 1000))
        flt.append(f"[{n + j}:a]aresample=48000,loudnorm=I=-25:TP=-6,aresample=48000,volume={db}dB,adelay={ms}|{ms},apad[s{j}]")
    ins += ["-i", os.path.join(TMP, "sint.wav")]; flt.append(f"[{n + len(efx)}:a]aresample=48000,volume=-19dB,apad[zz]")
    flt.append("[zz]" + "".join(f"[a{i}]" for i in range(n)) + "".join(f"[s{j}]" for j in range(len(efx))) +
               f"amix=inputs={n + len(efx) + 1}:normalize=0:duration=longest,atrim=0:{TOTAL:.2f},loudnorm=I=-15:TP=-1.5,aresample=48000[mx]")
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
    else: video(os.path.join(HERE, "video_mateo_pregunta_chicle_cta.mp4"))
