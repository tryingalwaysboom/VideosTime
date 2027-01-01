"""CTA «Maestro Mateo · día 8» (corto): una pregunta sobre mamá… y papi se derrite. Uso: python3 render_dhviral27.py still t… | info | video"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_d101 as V                      # mundo visual de la serie de Navidad (sala, ventana, luces, motas)
import importlib.util
from PIL import Image, ImageDraw

os.environ["GUION"] = "guion_dhviral27"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dhviral27")
_spec = importlib.util.spec_from_file_location("R2", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
R.LAY = V.R.LAY
R.GAP.clear(); R.GAP.update({f"S{i:02d}": .12 for i in range(2, 7)}); R.GAP["S02"] = .3
R.TL, R.TOTAL = R.timeline()
R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}
R.TOTAL = float(math.ceil(R.TL["S06"][1] + .1))                      # corte en seco, segundos enteros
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
TMP = os.path.join(HERE, "tmp_dhviral27"); os.makedirs(TMP, exist_ok=True)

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
TDUD = EX("S01", "duda"); TPQ = EX("S01", "por"); TMAM = EX("S01", "mamá"); TSU = EX("S02", "su"); TDER = EX("S02", "derritió"); TVAY = EX("S03", "vayas"); TCOL = EX("S03", "coladera")
TMM = EX("S05", "maestro"); TARRO = WW("S05", "@mateo") - .1; TSOB = EX("S05", "y"); TAHO = EX("S06", "ahora"); TCON = EX("S06", "contéstame")
P_PIEL, P_PIEL_S, P_OL, P_PELO, P_PELO_D, P_CHAQ, P_CHAQ_D = (243, 194, 155), (216, 153, 111), (29, 22, 48), (74, 46, 30), (47, 28, 18), (46, 66, 112), (32, 46, 82)
def papa_cara(c, cx, cy, s, T, lid=None, expr="feliz", panza=0.0, mira=0.0):
    K = 2; n = int(900 * s); lay = Image.new("RGBA", (n * K, int(n * 1.25) * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = n * K / 2, n * K * .42; q = lambda *v: tuple((ox if i % 2 == 0 else oy) + a * s * K for i, a in enumerate(v)); w = lambda v: max(1, int(v * s * K))
    # cuerpo: chaqueta azul de trabajo con la camiseta blanca de panadero
    bulge = 0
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
    sube = 18 if expr == "helado" else 0
    for sg in (-1, 1): d.line(q(sg * 96, -82 - sube, sg * 28, -96 - sube), fill=P_PELO_D, width=w(20))
    if expr == "risa":
        for sg in (-1, 1): d.arc(q(sg * 62 - 34, -54, sg * 62 + 34, 4), 200, 340, fill=P_OL, width=w(9))
    else:
        for sg in (-1, 1):
            ex = sg * 62; d.ellipse(q(ex - 32, -62, ex + 32, 6), fill=(255, 253, 244), outline=P_OL, width=w(6))
            mx = 12 * mira; d.ellipse(q(ex - 17 + mx, -44, ex + 17 + mx, -6), fill=(96, 58, 34)); d.ellipse(q(ex - 9 + mx, -34, ex + 9 + mx, -14), fill=P_OL); d.ellipse(q(ex - 4 + mx, -38, ex + 3 + mx, -31), fill=(255, 255, 255))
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
    elif expr == "helado": d.ellipse(q(-24, 92, 24, 142), fill=(122, 30, 44), outline=P_OL, width=w(6))
    elif expr == "risa": d.chord(q(-62, 70, 62, 160), 0, 180, fill=(122, 30, 44), outline=P_OL, width=w(6)); d.chord(q(-50, 74, 50, 100), 0, 180, fill=(255, 253, 244))
    else: d.arc(q(-56, 62, 56, 130), 25, 155, fill=P_OL, width=w(8))
    lay = lay.resize((n, int(n * 1.25)), Image.LANCZOS)
    c.alpha_composite(lay, (int(cx - n / 2), int(cy - n * .42)))
def empuje(c, k, fx=540, fy=800):
    if k <= 1.001: return c
    M = np.float32([[k, 0, fx * (1 - k)], [0, k, fy * (1 - k)]])
    return Image.fromarray(cv2.warpAffine(np.asarray(c.convert("RGB")), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)).convert("RGBA")
def _pega(c, im, x, y):
    x, y = int(x), int(y); x0, y0 = max(0, -x), max(0, -y); x1, y1 = min(im.width, W - x), min(im.height, H - y)
    if x1 > x0 and y1 > y0: c.alpha_composite(im.crop((x0, y0, x1, y1)), (max(0, x), max(0, y)))

def nino(c, kind, hx, hy, s, T, lid):
    hab = talk(lid, T) if lid else False
    V.put(c, f"nav_{kind}_hab" if hab else f"nav_{kind}", hx, hy + 498 * s, s)
    if hab: V.mouth(c, hx, hy + 150 * s, T, True, int(26 * s))

def aro(c, box, T, col=(255, 205, 60), r=26):
    (x0, y0), (x1, y1) = box; d = ImageDraw.Draw(c); p = 6 + 6 * abs(math.sin(T * 6))
    for i, a in ((0, 255), (1, 120)):
        e = p + i * 12; d.rounded_rectangle((x0 - e, y0 - e, x1 + e, y1 + e), r + e, outline=col + (a,), width=12 - i * 5)
@lru_cache(12)
def PAPA(s, expr, mira):
    n = int(900 * s) + 4; lay = Image.new("RGBA", (n, int(n * 1.25))); papa_cara(lay, n / 2, n * .42, s, 0, None, expr, 0.0, mira); return lay
def papa(c, x, y, s, expr="feliz", mira=0.0):
    p = PAPA(s, expr, round(mira * 4) / 4); _pega(c, p, x - p.width / 2, y - p.width * .42)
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
def estrella5(d, x, y, r, col): d.polygon([(x + (r if k % 2 == 0 else r * .45) * math.sin(k * math.pi / 5), y - (r if k % 2 == 0 else r * .45) * math.cos(k * math.pi / 5)) for k in range(10)], fill=col)
def destellos(c, x, y, r, u, n=16):
    if not 0 < u < 1: return
    d = ImageDraw.Draw(c); q = random.Random(5)
    for k in range(n): a = k / n * 6.28 + q.uniform(-.2, .2); rr = r * (.3 + .9 * ease(u)) * q.uniform(.7, 1.1); estrella5(d, x + rr * math.cos(a), y + rr * math.sin(a), 24 * (1 - u) * q.uniform(.6, 1.2) + 2, (255, 236, 150))
def corazones_(c, T, t0, x, y, n=9):
    r = random.Random(8); lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    for i in range(n):
        u = (T - t0 - i * .09) / 1.3
        if 0 < u < 1: corazon(d, x + r.uniform(-330, 330) + 20 * math.sin(T * 4 + i), y - 420 * u, r.uniform(18, 38) * min(1, u * 5), (255, 96, 120, int(255 * min(1, (1 - u) * 2))))
    c.alpha_composite(lay)


def nino(c, kind, hx, hy, s, T, lid):
    hab = talk(lid, T) if lid else False
    V.put(c, f"nav_{kind}_hab" if hab else f"nav_{kind}", hx, hy + 498 * s, s)
    if hab: V.mouth(c, hx, hy + 150 * s, T, True, int(26 * s))
def gotas(c, x, y, s, T, n=7, seed=1):
    d = ImageDraw.Draw(c); r = random.Random(seed)
    for i in range(n): u = (T * r.uniform(.7, 1.1) + r.random()) % 1; X, Y = x + r.uniform(-170, 170) * s, y + (r.uniform(-150, 60) + 420 * u * u) * s; z = 10 * s; d.polygon([(X, Y - 2.2 * z), (X + z, Y), (X - z, Y)], fill=(110, 200, 240)); d.ellipse((X - z, Y - z * .7, X + z, Y + z * 1.2), fill=(110, 200, 240), outline=(40, 120, 180), width=max(2, int(3 * s)))
# ---------------------------------------------------------------- la peluquería y papi derretido (nuevo)
import cv2
@lru_cache(1)
def PARED():
    im = Image.new("RGBA", (W, H), (112, 200, 206, 255)); d = ImageDraw.Draw(im)
    for y in range(0, 1330, 96):
        for x in range(-96 if (y // 96) % 2 else 0, W, 192): d.rounded_rectangle((x + 4, y + 4, x + 188, y + 92), 10, fill=(124, 210, 216))
    _luz(im, 540, 560, 620, (240, 255, 250), 120); d = ImageDraw.Draw(im)
    d.rounded_rectangle((470, 300, 1010, 1010), 260, fill=(250, 206, 92), outline=OL, width=10); d.rounded_rectangle((504, 334, 976, 976), 230, fill=(206, 238, 244), outline=OL, width=8); d.polygon([(600, 900), (820, 380), (880, 410), (670, 940)], fill=(232, 250, 252)); d.polygon([(720, 940), (900, 500), (924, 540), (770, 940)], fill=(232, 250, 252))
    for k in range(7): x, y = 500 + 80 * k, 262; d.ellipse((x - 24, y - 24, x + 24, y + 24), fill=(255, 246, 190), outline=OL, width=6)
    d.rounded_rectangle((60, 330, 160, 780), 30, fill=(250, 250, 250), outline=OL, width=9); [d.polygon([(66, y), (154, y - 70), (154, y - 30), (66, y + 40)], fill=c) for y, c in ((430, (226, 70, 76)), (510, (70, 120, 210)), (590, (226, 70, 76)), (670, (70, 120, 210)), (735, (226, 70, 76)))]; d.ellipse((50, 270, 170, 370), fill=(190, 196, 210), outline=OL, width=9); d.rounded_rectangle((44, 750, 176, 810), 18, fill=(190, 196, 210), outline=OL, width=9)
    d.rectangle((210, 610, 430, 634), fill=(176, 116, 70), outline=OL, width=7); [(d.rounded_rectangle((x, y, x + 46, 610), 10, fill=c, outline=OL, width=7), d.rectangle((x + 13, y - 24, x + 33, y), fill=(250, 250, 250), outline=OL, width=6)) for x, y, c in ((226, 520, (240, 130, 160)), (292, 490, (250, 200, 80)), (358, 530, (120, 180, 110)))]
    d.rectangle((0, 1330, W, H), fill=(252, 246, 236)); d.rectangle((0, 1310, W, 1338), fill=(250, 250, 250), outline=OL, width=7); rows = [1338, 1400, 1484, 1596, 1740, 1930]
    for r in range(5):
        y0, y1 = rows[r], rows[r + 1]; a, b = .55 + .11 * r, .55 + .11 * (r + 1)
        for k in range(-8, 8):
            if (k + r) % 2: continue
            f = lambda q, z: 540 + q * 190 * z; d.polygon([(f(k, a), y0), (f(k + 1, a), y0), (f(k + 1, b), y1), (f(k, b), y1)], fill=(240, 168, 150))
    return im
@lru_cache(1)
def FONDO(): return PARED().resize((W * 13 // 10, H * 13 // 10), Image.BILINEAR).crop((200, 260, 200 + W, 260 + H)).filter(ImageFilter.GaussianBlur(8))
def silla(c, x, yb, s):
    d = ImageDraw.Draw(c); q = lambda *v: tuple((x if i % 2 == 0 else yb) + a * s for i, a in enumerate(v)); w = max(4, int(11 * s))
    d.rectangle(q(-36, -140, 36, 60), fill=(190, 196, 210), outline=OL, width=w); d.ellipse(q(-190, 30, 190, 100), fill=(190, 196, 210), outline=OL, width=w); d.rounded_rectangle(q(-250, -820, 250, -160), 80 * s, fill=(206, 54, 66), outline=OL, width=w); d.rounded_rectangle(q(-200, -770, 200, -240), 60 * s, outline=(166, 34, 52), width=w); d.rounded_rectangle(q(-130, -960, 130, -810), 50 * s, fill=(206, 54, 66), outline=OL, width=w); d.rounded_rectangle(q(-320, -250, 320, -120), 54 * s, fill=(206, 54, 66), outline=OL, width=w)
HP = 1052
@lru_cache(8)
def _papa_arr(mira, expr="helado"):
    lay = Image.new("RGBA", (W, H)); papa(lay, 540, 700, 1.0, expr, mira); a = np.asarray(lay.crop((60, 394, 1020, 394 + HP))).copy(); return a
def derretido(c, cx, yb, s, T, m, mira=-1.0, expr="helado", estira=0.0):
    """papi hecho plastilina caliente: m 0 entero → 1 charco. yb: línea del suelo; estira: lo chupa la coladera (derecha)"""
    a = _papa_arr(mira, expr); m = clamp(m); Ho = max(40, int(HP * s * (1 - .80 * m))); Wo = int(960 * s * (1 + 1.1 * m)); X, Y = np.meshgrid(np.arange(Wo, dtype=np.float32), np.arange(Ho, dtype=np.float32)); v = Y / Ho; u = (X - Wo / 2) / s
    ancho = 1 + m * (.30 + .62 * v ** 2.2); u = u - m * (26 * np.sin(v * 7 + T * 4.5)) - estira * 90 * v
    sv = v ** (1 - .30 * m); sy = sv * HP + m * v * (1 - v) * 4 * (34 * np.sin(u / 34 + 1.3) + 18 * np.sin(u / 15 + T * 2)); mp = cv2.remap(a, (480 + u / ancho).astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)); im = Image.fromarray(mp, "RGBA"); d = ImageDraw.Draw(c)
    if m > .12:                                                                # charco debajo
        k = clamp((m - .12) / .6); r = (300 + 190 * k) * s; w = 11 * s; B = [(0, 0, r, .17 * r), (-.62 * r, .03 * r, .42 * r, .12 * r), (.66 * r, .02 * r, .40 * r, .12 * r), (.2 * r, .09 * r, .5 * r, .13 * r)]; t = lambda i: 1 + .05 * math.sin(T * 5 + i * 2)
        for e, col in ((w, OL), (0, P_CHAQ)): [d.ellipse((cx + x - rx * t(i) - e, yb + y - ry - e, cx + x + rx * t(i) + e, yb + y + ry + e), fill=col) for i, (x, y, rx, ry) in enumerate(B)]
        d.arc((cx - .7 * r, yb - .10 * r, cx - .1 * r, yb + .12 * r), 190, 260, fill=(110, 140, 196), width=int(12 * s))
    _pega(c, im, cx - Wo / 2, yb - Ho + 6 * s); d = ImageDraw.Draw(c)
    for i in range(5):                                                         # goterones de piel y chaqueta
        p = (T * (.8 + .13 * i) + i * .23) % 1; x = cx + (-210 + 105 * i) * s * (1 + .5 * m); y0 = yb - Ho * (.58 if i in (1, 2, 3) else .42); y = y0 + (yb - y0) * p * p; z = (9 + 9 * min(1, m * 3)) * s; col = P_PIEL if i in (1, 2, 3) else P_CHAQ
        if m > .02 and p < .96: d.polygon([(x - z - 3, y), (x + z + 3, y), (x, y - 3.4 * z)], fill=OL); d.ellipse((x - z - 4, y - z - 4, x + z + 4, y + z + 6), fill=OL); d.polygon([(x - z * .8, y), (x + z * .8, y), (x, y - 2.6 * z)], fill=col); d.ellipse((x - z, y - z, x + z, y + z + 2), fill=col)
def zapatos(c, hx, hy, s):
    """los pies de Mateo cuando se le ve entero"""
    lay = Image.new("RGBA", (W, H + 400)); V.put(lay, "nav_susto", hx, hy + 498 * s, s); y = lay.getbbox()[3] - 4; d = ImageDraw.Draw(c)
    for g in (-1, 1): x = hx + g * 92 * s; d.rectangle((x - 46 * s, y, x + 46 * s, y + 46 * s), fill=(62, 74, 128), outline=OL, width=int(9 * s)); d.rounded_rectangle((x - 62 * s + g * 14 * s, y + 34 * s, x + 62 * s + g * 14 * s, y + 92 * s), int(26 * s), fill=(90, 58, 44), outline=OL, width=int(9 * s))
@lru_cache(1)
def PISO():
    """la misma peluquería vista más abajo: más suelo"""
    p = PARED(); im = Image.new("RGBA", (W, H)); im.paste(p.crop((0, 400, W, 1338)), (0, 0)); im.paste(p.crop((0, 1338, W, 1920)).resize((W, H - 938), Image.BILINEAR), (0, 938)); return im
def charco(c, x, y, s, T, mira=-1.0, k=1.0):
    """papi ya es un charco: solo asoma la cara, con los ojos bien abiertos"""
    d = ImageDraw.Draw(c); r = 400 * s * k; w = 11 * s; L = [(x + (1 + .10 * math.sin(3 * a + .6) + .09 * math.sin(5 * a + T * 2.2) + .05 * math.sin(8 * a - T * 3)) * r * math.cos(a) * 1.06, y + 8 * s + (1 + .16 * math.sin(4 * a + 1) + .10 * math.sin(7 * a + T * 2)) * .27 * r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 90)]
    d.polygon(L, fill=P_CHAQ); d.line(L + L[:2], fill=OL, width=int(w * 1.3), joint="curve")
    for a, b, z in ((-1.22, .10, 30), (1.20, .17, 24), (-.95, .30, 17), (.80, .33, 19), (1.34, -.05, 14)): X, Y = x + a * r, y + b * r; d.ellipse((X - z * 1.7 * s, Y - z * .7 * s, X + z * 1.7 * s, Y + z * .7 * s), fill=P_CHAQ, outline=OL, width=int(9 * s))
    d.arc((x - .9 * r, y - .17 * r, x - .35 * r, y + .15 * r), 180, 265, fill=(110, 140, 196), width=int(13 * s))
    for g in (-1, 1):                                                          # las manitas pidiendo ayuda
        b = .18 * math.sin(T * 9 + g); X0, Y0 = x + g * 262 * s, y + 6 * s; X1, Y1 = X0 + g * 44 * s + 60 * b * s, Y0 - 120 * s
        for e, col in ((16 * s, OL), (0, P_CHAQ)): d.line((X0, Y0, X1, Y1), fill=col, width=int(74 * s + e)); d.ellipse((X0 - 60 * s - e / 2, Y0 - 16 * s - e / 2, X0 + 60 * s + e / 2, Y0 + 20 * s + e / 2), fill=col)
        H_ = [(X1 + q * 21 * s + 10 * b * s, Y1 - (84 - 7 * abs(q)) * s) for q in (-1.4, -.45, .5, 1.4)]
        for e, col in ((15 * s, OL), (0, P_PIEL)):
            for hx_, hy_ in H_: d.line((X1, Y1 - 24 * s, hx_, hy_), fill=col, width=int(21 * s + e)); d.ellipse((hx_ - 10.5 * s - e / 2, hy_ - 10.5 * s - e / 2, hx_ + 10.5 * s + e / 2, hy_ + 10.5 * s + e / 2), fill=col)
            d.ellipse((X1 - 44 * s - e / 2, Y1 - 54 * s - e / 2, X1 + 44 * s + e / 2, Y1 + 24 * s + e / 2), fill=col)
            tx, ty = X1 - g * 58 * s, Y1 - 34 * s; d.line((X1, Y1, tx, ty), fill=col, width=int(21 * s + e)); d.ellipse((tx - 10 * s - e / 2, ty - 10 * s - e / 2, tx + 10 * s + e / 2, ty + 10 * s + e / 2), fill=col)
    lay = Image.new("RGBA", (W, H)); m = .36; h = HP * s * (1 - .80 * m); derretido(lay, x, y + h - 318 * s + 6 * s * math.sin(T * 4), s, T, m, mira); a = np.asarray(lay).copy(); yy, xx = np.ogrid[:H, :W]; f = y + 34 * s * np.sqrt(np.clip(1 - ((xx - x) / (236 * s)) ** 2, 0, 1)); a[(yy > f) | ((np.abs(xx - x) > 236 * s) & (yy > y - 60 * s))] = 0; c.alpha_composite(Image.fromarray(a, "RGBA"))
def coladera(c, x, y, s, T, traga=0.0):
    d = ImageDraw.Draw(c); d.ellipse((x - 130 * s, y - 50 * s, x + 130 * s, y + 50 * s), fill=(150, 158, 176), outline=OL, width=int(10 * s)); d.ellipse((x - 100 * s, y - 36 * s, x + 100 * s, y + 36 * s), fill=(40, 40, 64)); [d.line((x + k * 30 * s, y - 34 * s * math.cos(k * .42), x + k * 30 * s, y + 34 * s * math.cos(k * .42)), fill=(150, 158, 176), width=int(10 * s)) for k in range(-3, 4)]
    if traga: [d.arc((x - (150 + 26 * i) * s, y - (62 + 12 * i) * s, x + (150 + 26 * i) * s, y + (62 + 12 * i) * s), (T * 400 + 120 * i) % 360, (T * 400 + 120 * i) % 360 + 80, fill=(255, 255, 255), width=int(9 * s)) for i in range(3)]
def balde(c, x, y, s, T, sube=0.0, mira=-1.0, expr="helado"):
    """cubeta amarilla con papi dentro; y = borde"""
    d = ImageDraw.Draw(c); rx, ry = 250 * s, 62 * s; w = int(12 * s); d.arc((x - rx, y - 90 * s, x + rx, y + 330 * s), 0, 180, fill=OL, width=int(16 * s)); d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=(206, 150, 40), outline=OL, width=w); d.ellipse((x - rx * .9, y - ry * .62 + 8 * s, x + rx * .9, y + ry * .95), fill=P_CHAQ, outline=OL, width=int(8 * s))
    lay = Image.new("RGBA", (W, H)); m = .30 - .22 * sube; h = HP * .92 * s * (1 - .80 * m); derretido(lay, x + 5 * math.sin(T * 5), y + h - (400 - 150 * m + 46 * sube) * s, .92 * s, T, m, mira, expr); a = np.asarray(lay).copy(); yy, xx = np.ogrid[:H, :W]; f = y + ry * .55 * np.sqrt(np.clip(1 - ((xx - x) / (rx * .9)) ** 2, 0, 1)); a[(yy > f) | ((np.abs(xx - x) > rx * .88) & (yy > y - 60 * s))] = 0; c.alpha_composite(Image.fromarray(a, "RGBA")); d = ImageDraw.Draw(c)
    fr = [(x + rx * math.cos(t), y + ry * math.sin(t)) for t in np.linspace(math.pi, 0, 30)]; b = [(x + 190 * s * math.cos(t), y + 420 * s + 40 * s * math.sin(t)) for t in np.linspace(0, math.pi, 24)]; d.polygon(fr + b, fill=(250, 200, 64)); d.line(fr + b + [fr[0]], fill=OL, width=w, joint="curve"); d.polygon([(x - 196 * s, y + 90 * s), (x - 156 * s, y + 104 * s), (x - 130 * s, y + 400 * s), (x - 160 * s, y + 392 * s)], fill=(255, 232, 150))
    for i, g in enumerate((-.5, .1, .55)): X = x + g * rx; Y = y + ry * math.sqrt(1 - g * g); L = (60 + 30 * (i % 2) + 14 * math.sin(T * 3 + i)) * s; [d.rounded_rectangle((X - (20 * s + e), Y - 10 * s - e, X + 20 * s + e, Y + L + e), int(20 * s), fill=col) for e, col in ((8 * s, OL), (0, (P_PIEL if i == 1 else P_CHAQ)))]
def globo_duda(c, x, y, k, T):
    """la pregunta, pixelada"""
    if k <= .02: return
    lay = Image.new("RGBA", (700, 420)); d = ImageDraw.Draw(lay)
    for e, col in ((11, OL), (0, (255, 255, 255))): d.polygon([(150 - e, 270), (270 + e, 270), (120 - e, 394 + e)], fill=col); d.rounded_rectangle((30 - e, 30 - e, 670 + e, 290 + e), 90, fill=col)
    mosaico(lay, (90, 84, 570, 150), T, 15, 2); mosaico(lay, (90, 176, 480, 242), T, 12, 2, 5); d.text((610, 166), "?", font=V.font(V.F_ANTON, 150), fill=ROJO, anchor="mm", stroke_width=6, stroke_fill=OL); paste_rot(c, lay, x, y, k, 1.5 * math.sin(T * 4))

def sc_01(T):
    k = clamp((T - TMAM) / .5); m = .03 + .05 * clamp(T / 1.5) + .12 * ease(k); c = PARED().copy(); silla(c, 765, 1640, .82); derretido(c, 765 + 5 * k * math.sin(T * 55), 1560, .84, T, m, -1)
    nino(c, "feliz" if T < TPQ - .05 else "timido", 275, 1010, .84, T, "S01"); globo_duda(c, 470, 480, pop(T, TMAM + .05, .28), T); return empuje(c, 1.03 + .03 * T, 540, 960)
def sc_02(T):
    if T < TSU - .1: v = T - TS["S02"]; c = FONDO().copy(); derretido(c, 540 + 5 * math.sin(T * 50), 1900, 1.24, T, .16 + .10 * v, -1); return empuje(c, 1.0 + .07 * v, 540, 960)          # primer plano: le gotea la cara
    u = clamp((T - TDER + .12) / .42); m = .26 + .12 * clamp((T - TSU) / .5) + .55 * u ** 1.6; c = PISO().copy(); silla(c, 765, 1180, .80); x = 740 - 90 * ease(clamp((T - TDER - .2) / .3)); z = clamp((T - TDER - .26) / .3)
    if u < 1: derretido(c, 755, 1130 + 90 * u, .82, T, m, -1)
    zapatos(c, 265, 560, .72); nino(c, "susto" if u > .2 else "timido", 265, 560, .72, T, None)
    if u >= 1: charco(c, x, 1215, .82 * (1 + .10 * math.exp(-z * 5) * math.sin(z * 14)), T, -1)
    return empuje(c, 1.02 + .08 * ease(u), 560, 900)
def sc_03(T):
    v = clamp((T - TS["S03"]) / max(.5, E("S03") - TS["S03"])); q = ease(clamp((T - TVAY + .2) / max(.5, E("S03") - TVAY + .2))); c = PISO().copy(); zapatos(c, 330 + 60 * q + 10 * math.sin(T * 16), 520, .74); nino(c, "susto", 330 + 60 * q + 10 * math.sin(T * 16), 520, .74, T, "S03"); gotas(c, 330 + 60 * q, 470, .74, T, 6, 4); x = 400 + 130 * q; y = 1200; coladera(c, 915, y - 10, 1.05, T, q)
    if q > .05:                                                                # el chorrito que ya se va
        d = ImageDraw.Draw(c); pts = [(x + 250 + (915 - x - 250) * t, y - 8 * t + 10 * math.sin(t * 7 + T * 9)) for t in np.linspace(0, 1, 16)]
        for e, col in ((20, OL), (0, P_CHAQ)): [d.ellipse((a - (62 - 30 * i / 15) - e / 2, b - (30 - 10 * i / 15) - e / 2, a + (62 - 30 * i / 15) + e / 2, b + (30 - 10 * i / 15) + e / 2), fill=col) for i, (a, b) in enumerate(pts)]
    charco(c, x, y, .92 - .10 * q, T, 1); return empuje(c, 1.02 + .08 * v, 560, 900)

PROF = Image.open(os.path.join(HERE, "story", "perfil_mateo_dia8_full.jpg")).convert("RGBA")
PS, PX, PY = .70, 162, 262
PROF_S = PROF.resize((int(PROF.width * PS), int(PROF.height * PS)), Image.LANCZOS)
def P(x, y): return PX + PS * x, PY + PS * y
TILE_BOX = (P(4, 897), P(354, 1368)); SEG_BOX = (P(36, 356), P(456, 476))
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

def sc_05(T):
    if T >= TSOB - .12:                                                       # ya lo tiene en la cubeta
        v = T - TSOB + .12; c = PARED().copy(); nino(c, "feliz", 270, 940, .82, T, None); balde(c, 730, 1230 - 40 * math.sin(math.pi * clamp(v / .25)), .92, T, 0, 0); return empuje(c, 1.04 + .07 * v, 620, 1050)
    c = FONDO().filter(ImageFilter.GaussianBlur(8)); lay = Image.new("RGBA", (W, H)); lay.alpha_composite(MOVIL()); (x0, y0), (x1, y1) = TILE_BOX; k = pop(T, TS["S05"], .28)
    aro(lay, TILE_BOX, T, (255, 205, 60), 14); dedo(lay, (x0 + x1) / 2, y1 - 170, T, TS["S05"] + .25)
    if T >= TMM: rotulo(lay, "¿QUÉ PREGUNTÓ?", 690, 1025, 66, ROJO, CREMA, 3, k=pop(T, TMM, .3))
    if T >= TARRO: aro(lay, SEG_BOX, T + .3, (255, 205, 60), 44)
    if k < .999: paste_rot(c, lay, 540, 960, max(.05, k), 0)
    else: c.alpha_composite(lay)
    return empuje(c, 1 + .07 * ease(clamp((T - TMM) / .35)), 540, 1000)
def boton(c, x, y, num, txt, col, k, T):
    if k <= .02: return
    lay = Image.new("RGBA", (470, 220)); d = ImageDraw.Draw(lay); d.rounded_rectangle((44, 44, 462, 212), 84, fill=(0, 0, 0, 80)); d.rounded_rectangle((36, 34, 454, 202), 84, fill=col, outline=OL, width=10); d.text((294, 118), txt, font=V.font(V.F_ANTON, 90 if len(txt) < 5 else 72), fill=CREMA, anchor="mm", stroke_width=6, stroke_fill=OL); d.ellipse((4, 50, 140, 186), fill=ORO, outline=OL, width=9); d.text((72, 118), num, font=V.font(V.F_ANTON, 86), fill=OL, anchor="mm"); paste_rot(c, lay, x, y, k, 2 * math.sin(T * 3 + x))
def sc_06(T):
    a = clamp((T - TS["S06"]) / (TOTAL - TS["S06"]))
    if T < TAHO - .1: c = PARED().copy(); nino(c, "feliz", 300, 920, .84, T, "S06"); balde(c, 760, 1220, .9, T, .2, -1); return empuje(c, 1.05 + .06 * (T - TS["S06"]), 420, 950)
    if T < TCON - .08: c = FONDO().copy(); nino(c, "timido", 540, 900, 1.16, T, "S06"); return empuje(c, 1.02 + .08 * (T - TAHO), 540, 940)
    k = ease(clamp((T - TCON) / max(.4, TOTAL - TCON))); c = FONDO().copy(); balde(c, 540 + 5 * k * math.sin(T * 55), 1230, 1.28, T, k, 0); gotas(c, 540, 900, 1.2, T, 7, 4); return empuje(c, 1.02 + .22 * k, 540, 1000)          # sale de la cubeta, abre la boca… y corta

SCENES = [(0, sc_01), (TS["S02"], sc_02), (TS["S03"], sc_03), (TS["S05"], sc_05), (TS["S06"], sc_06)]
IMPACTS = [TMAM, TDER]
def perfil_top(c, T): pass
def sintetiza():
    """piiip, latido, cristal que se rompe, pedacitos que encajan y grillos: sintetizados y clavados a la imagen"""
    import wave
    sr = 48000; out = np.zeros(int((TOTAL + 1) * sr)); rg = np.random.default_rng(3)
    def pon(t, s): i = int(t * sr); s = s[:max(0, len(out) - i)]; out[i:i + len(s)] += s
    def pip(a, b): t = np.arange(int((b - a) * sr)) / sr; pon(a, .30 * np.sin(2 * np.pi * 1000 * t) * np.clip(np.minimum(t, t[-1] - t) / .008, 0, 1))
    def bop(a, f0, f1, g, dur=.16): t = np.arange(int(dur * sr)) / sr; pon(a, g * np.sin(2 * np.pi * (f0 * t + (f1 - f0) * t * t / dur / 2)) * np.sin(np.pi * t / dur))
    def roca(a, g, dur=.34): t = np.arange(int(dur * sr)) / sr; z = np.convolve(rg.normal(0, 1, len(t)), np.ones(26) / 26, "same") * 4; pon(a, g * z * (rg.random(len(t) // 400 + 1).repeat(400)[:len(t)]) * np.sin(np.pi * t / dur))
    def toc(a, g, f=520): t = np.arange(int(.12 * sr)) / sr; pon(a, g * (np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 2.7 * t)) * np.exp(-t * 48))
    def gota(a, g, f=900): bop(a, f, f * 1.9, g, .09)
    def chapoteo(a, g, dur=.5): t = np.arange(int(dur * sr)) / sr; pon(a, g * np.convolve(rg.normal(0, 1, len(t)), np.ones(34) / 34, "same") * 5 * np.exp(-t * 9) + g * .6 * np.sin(2 * np.pi * (240 * t - 150 * t * t)) * np.exp(-t * 10))
    def sorbe(a, g, dur): t = np.arange(int(dur * sr)) / sr; f = 190 + 260 * (t / dur) ** 2; ph = 2 * np.pi * np.cumsum(f) / sr; pon(a, g * np.sin(ph) * (.5 + .5 * np.sin(2 * np.pi * 15 * t)) * np.minimum(1, t / .1) * np.minimum(1, (dur - t) / .05))
    [gota(a, .16, f) for a, f in ((.3, 820), (1.1, 980), (1.8, 760), (TS["S02"] + .25, 900), (TS["S02"] + .7, 700), (TS["S02"] + 1.1, 1000))]; bop(TMAM + .05, 420, 900, .35, .14); bop(TDER - .12, 760, 140, .45, .5); chapoteo(TDER + .3, .32); sorbe(TVAY - .1, .22, max(.6, E("S03") - TVAY + .1))
    chapoteo(TSOB, .25); bop(TSOB - .05, 300, 700, .3, .14); gota(TAHO - .05, .18); gota(TCON + .2, .18, 700)
    d_ = max(.3, TOTAL - TCON + .05); t = np.arange(int(d_ * sr)) / sr; pon(TCON - .05, .18 * np.sin(2 * np.pi * (190 * t + 430 * t * t / d_ / 2)) * (t / d_) ** 2)          # sube la tensión y corta
    w = wave.open(os.path.join(TMP, "sint.wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(out, -1, 1) * 32000).astype("<i2").tobytes()); w.close()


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
GAN = {k: -23 - _db(k) + (0 if k == "S01" else 0) for k in TL}      # voces al mismo nivel; el susurro del gancho, un poco más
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
    efx = [(sx("whoosh"), TS["S05"], -23), (sx("resultado"), TMM, -21)]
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
    else: video(os.path.join(HERE, "video_maestro_mateo_dia8_derrite_cta.mp4"))
