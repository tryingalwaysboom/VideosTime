"""CTA «La lista del hospital · Parte 8» (@mateo.escribe): lo que dijo sale censurado y las lágrimas inundan la ciudad. Uso: python3 render_dhviral12.py still t… | info | video"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_d101 as V                      # mundo visual de la serie de Navidad (sala, ventana, luces, motas)
import importlib.util
from PIL import Image, ImageDraw

os.environ["GUION"] = "guion_dhviral12"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dhviral12")
_spec = importlib.util.spec_from_file_location("R2", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
R.LAY = V.R.LAY
R.GAP.clear(); R.GAP.update({f"S{i:02d}": .22 for i in range(2, 7)}); R.GAP["S02"] = 1.1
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
TMP = os.path.join(HERE, "tmp_dhviral12"); os.makedirs(TMP, exist_ok=True)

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
TTE = EX("S01", "te"); TPIP = E("S01") + .02; FPIP = S("S02") - .1
TESO = EX("S02", "eso"); TLOS = EX("S02", "los"); TPAR = EX("S02", "paraban"); TLLO = EX("S02", "llorar")
TDIJE = EX("S03", "dije"); TRETO = EX("S04", "reto"); TESC = EX("S04", "escúchalo"); TSIN = EX("S04", "sin")
TLIS = EX("S05", "lista"); TPAR8 = EX("S05", "parte"); TARRO = WW("S05", "@mateo") - .1
TAGU = EX("S06", "aguantaste"); TLLR = EX("S06", "lloraste"); TFIN = E("S06") + .1
def empuje(c, k, fx=540, fy=800):
    if k <= 1.001: return c
    M = np.float32([[k, 0, fx * (1 - k)], [0, k, fy * (1 - k)]])
    return Image.fromarray(cv2.warpAffine(np.asarray(c.convert("RGB")), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)).convert("RGBA")
def _pega(c, im, x, y):
    x, y = int(x), int(y); x0, y0 = max(0, -x), max(0, -y); x1, y1 = min(im.width, W - x), min(im.height, H - y)
    if x1 > x0 and y1 > y0: c.alpha_composite(im.crop((x0, y0, x1, y1)), (max(0, x), max(0, y)))

def aro(c, box, T, col=(255, 205, 60), r=26):
    (x0, y0), (x1, y1) = box; d = ImageDraw.Draw(c); p = 6 + 6 * abs(math.sin(T * 6))
    for i, a in ((0, 255), (1, 120)):
        e = p + i * 12; d.rounded_rectangle((x0 - e, y0 - e, x1 + e, y1 + e), r + e, outline=col + (a,), width=12 - i * 5)
def mosaico(c, box, T, cols, rows, seed=0):
    x0, y0, x1, y1 = box; d = ImageDraw.Draw(c); r = random.Random(int(T * 10) + seed); w, h = (x1 - x0) / cols, (y1 - y0) / rows
    for i in range(cols):
        for j in range(rows): v = r.randint(20, 215); d.rectangle((x0 + i * w, y0 + j * h, x0 + (i + 1) * w, y0 + (j + 1) * h), fill=(v, v, min(255, v + 14)))
VLAY = os.path.join(HERE, "..", "mateo-pov", "layers")
@lru_cache(maxsize=64)
def _verde(name, s):
    im = Image.open(os.path.join(VLAY, name + ".png")).convert("RGBA")
    return im.resize((max(1, int(im.width * s / 2)), max(1, int(im.height * s / 2))), Image.LANCZOS)
def nino(c, kind, hx, hy, s, T, lid):
    """Mateo con su camiseta verde (la de la serie del hospital)."""
    kind = {"susto": "travieso"}.get(kind, kind); s = round(s * 1.08, 3)
    hab = talk(lid, T) if lid else False
    im = _verde(f"mateo_{kind}_hab" if hab else f"mateo_{kind}", s)
    cx, cy = hx, hy - 60 * s
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy + 400 * s - im.height / 2)))
    if hab: R.mouth(c, cx, cy + 56 * s, T, True, int(26 * s))

AG1, AG2, MAD, MADO = (70, 170, 226), (36, 112, 186), (178, 116, 70), (128, 78, 48)
# ---------------------------------------------------------------- mundo: ciudad de noche con casita del árbol (nuevo)
@lru_cache(1)
def CIELO():
    y = np.linspace(0, 1, H)[:, None]; a, b, c_ = np.array((24, 22, 74.)), np.array((70, 58, 150.)), np.array((244, 150, 170.))
    col = np.where(y < .45, a + (b - a) * (y / .45), b + (c_ - b) * np.clip((y - .45) / .3, 0, 1)); im = Image.fromarray(np.repeat(col[:, None, :], W, 1).astype("uint8")).convert("RGBA"); d = ImageDraw.Draw(im); r = random.Random(8)
    for _ in range(90):
        x, yy, s = r.randint(0, W), r.randint(0, 950), r.choice((2, 3, 4, 6)); d.polygon([(x, yy - s * 2), (x + s * .6, yy - s * .6), (x + s * 2, yy), (x + s * .6, yy + s * .6), (x, yy + s * 2), (x - s * .6, yy + s * .6), (x - s * 2, yy), (x - s * .6, yy - s * .6)], fill=(255, 244, 200))
    for x in range(-40, W, 130):                                       # ciudad al fondo
        h = r.randint(260, 620); d.rectangle((x, 1300 - h, x + 128, 1400), fill=(66, 52, 122))
        for yy in range(1300 - h + 30, 1290, 56):
            for xx in (x + 22, x + 76):
                if r.random() < .55: d.rectangle((xx, yy, xx + 28, yy + 30), fill=(248, 200, 130) if r.random() < .5 else (92, 78, 156))
    d.rectangle((0, 1290, W, H), fill=(44, 92, 84)); return im
VX, VY = 790, 700                                                      # ventana donde llega el hilo
@lru_cache(1)
def CIUDAD():
    im = CIELO().copy(); d = ImageDraw.Draw(im)
    d.rounded_rectangle((610, 330, 1030, 1420), 24, fill=(240, 128, 112), outline=OL, width=9); d.rectangle((590, 316, 1050, 372), fill=(250, 246, 236), outline=OL, width=8)
    for f in range(5):
        for k in range(3): x, y = 662 + k * 124, 420 + f * 180; d.rounded_rectangle((x, y, x + 84, y + 112), 12, fill=(58, 44, 104), outline=OL, width=7); d.rectangle((x - 10, y + 108, x + 94, y + 124), fill=(250, 246, 236), outline=OL, width=5)
    d.polygon([(150, 1430), (190, 900), (330, 900), (380, 1430)], fill=MADO, outline=OL, width=8)                       # árbol
    for x, y, r in ((60, 560, 170), (250, 430, 190), (440, 560, 160), (90, 760, 150), (430, 760, 140)): d.ellipse((x - r, y - r, x + r, y + r), fill=(52, 140, 96), outline=OL, width=8)
    for x, y, r in ((70, 570, 150), (250, 450, 175), (430, 570, 142), (110, 740, 130), (400, 730, 130)): d.ellipse((x - r, y - r, x + r, y + r), fill=(64, 160, 108))
    d.rectangle((90, 610, 420, 930), fill=MAD, outline=OL, width=8)
    for y in range(660, 930, 54): d.line((94, y, 416, y), fill=MADO, width=5)
    d.polygon([(50, 624), (255, 470), (460, 624)], fill=(226, 72, 80), outline=OL, width=8); d.rounded_rectangle((140, 670, 370, 880), 16, fill=(255, 224, 150), outline=OL, width=8)
    d.rectangle((60, 922, 450, 962), fill=MAD, outline=OL, width=7); return im
def persona(d, x, y, r, i, T, llora=1.0):
    piel = ((250, 206, 160), (214, 150, 106), (150, 98, 66), (244, 190, 150))[i % 4]; pelo = ((60, 38, 26), (230, 180, 90), (30, 26, 34), (160, 70, 40), (200, 200, 206))[i % 5]; b = 3 * math.sin(T * 11 + i)
    d.ellipse((x - r * 1.12, y - r * 1.18 + b, x + r * 1.12, y + r * .7 + b), fill=pelo, outline=OL, width=max(3, int(r * .1))); d.ellipse((x - r, y - r * .86 + b, x + r, y + r + b), fill=piel, outline=OL, width=max(3, int(r * .1)))
    for sg in (-1, 1):
        ex = x + sg * r * .42; d.arc((ex - r * .24, y - r * .2 + b, ex + r * .24, y + r * .16 + b), 200, 340, fill=OL, width=max(3, int(r * .11)))
        if llora > 0: d.rounded_rectangle((ex - r * .13, y + r * .02 + b, ex + r * .13, y + r * (.1 + .95 * llora) + b), int(r * .13), fill=(120, 205, 250), outline=(50, 130, 200), width=max(2, int(r * .04)))
    a = .3 + .2 * abs(math.sin(T * 9 + i)); d.ellipse((x - r * .28, y + r * .36 + b, x + r * .28, y + r * (.42 + a) + b), fill=(122, 30, 44), outline=OL, width=max(2, int(r * .07)))
def ventana_cara(c, x, y, w, h, i, T, t0):
    """ventana (x,y,w,h) que se enciende en t0 con alguien llorando y suelta un chorro"""
    if T < t0: return
    k = pop(T, t0, .2); lay = Image.new("RGBA", (w, h), (255, 226, 140, 255)); persona(ImageDraw.Draw(lay), w / 2, h * .58, w * .36 * k, i, T, clamp((T - t0) / .25)); c.alpha_composite(lay, (int(x), int(y))); ImageDraw.Draw(c).rounded_rectangle((x - 3, y - 3, x + w + 3, y + h + 3), 12, outline=OL, width=7)
def chorro(c, x, y, w, y1, T, u, i=0):
    if u <= 0: return
    d = ImageDraw.Draw(c); yb = y + (y1 - y) * min(1, u * u * 1.2); q = 5 * math.sin(T * 14 + i)
    d.polygon([(x - w / 2, y), (x + w / 2, y), (x + w * .62 + q, yb), (x - w * .62 + q, yb)], fill=(110, 200, 248), outline=(44, 120, 196), width=5)
    for j in range(3):
        o = ((T * 2.2 + j / 3 + i * .3) % 1); yy = y + (yb - y) * o; d.line((x - w * .2 + j * w * .2, yy, x - w * .2 + j * w * .2, min(yb, yy + 60)), fill=(226, 246, 255), width=6)
def agua(c, T, y, alfa=225, seed=0.0):
    pts = [(x, y + 15 * math.sin(x / 95 + T * 3 + seed) + 8 * math.sin(x / 41 - T * 4)) for x in range(0, W + 20, 20)]; lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    d.polygon(pts + [(W, H), (0, H)], fill=AG1 + (alfa,)); d.polygon([(x, yy + 150) for x, yy in pts] + [(W, H), (0, H)], fill=AG2 + (min(255, alfa),)); d.line(pts, fill=OL, width=9); d.line([(x, yy + 14) for x, yy in pts], fill=(214, 242, 255), width=9)
    for j in range(7): x = (j * 190 + T * 60) % (W + 200) - 100; yy = y + 70 + (j * 83) % 330; d.arc((x, yy, x + 120, yy + 34), 200, 340, fill=(190, 230, 252), width=7)
    c.alpha_composite(lay)

HX0, HY0 = 372, 790
def hilo_pt(u, T, vib=0.0): return HX0 + (VX - 86 - HX0) * u, HY0 + (VY + 20 - HY0) * u + 34 * math.sin(math.pi * u) + vib * 12 * math.sin(u * 26 - T * 40) * math.sin(math.pi * u)
def hilo(c, T, vib=0.0): ImageDraw.Draw(c).line([hilo_pt(j / 40, T, vib) for j in range(41)], fill=(255, 248, 226), width=7)
def lata(c, x, y, s, ang=0, dentro=False):
    k = 2; lay = Image.new("RGBA", (400 * k, 400 * k)); d = ImageDraw.Draw(lay); q = lambda *v: [a * k for a in v]
    d.rounded_rectangle(q(110, 120, 300, 280), 14 * k, fill=(206, 212, 222), outline=OL, width=9 * k); d.rectangle(q(140, 124, 262, 276), fill=(226, 72, 80)); d.line(q(140, 124, 140, 276), fill=OL, width=6 * k); d.line(q(262, 124, 262, 276), fill=OL, width=6 * k)
    d.ellipse(q(78, 118, 142, 282), fill=(120, 126, 142), outline=OL, width=9 * k); d.ellipse(q(92, 142, 130, 258), fill=(58, 60, 76)); corazon(d, 202 * k, 200 * k, 38 * k, CREMA)
    lay = lay.rotate(ang, resample=Image.BICUBIC).resize((int(400 * s), int(400 * s)), Image.LANCZOS); _pega(c, lay, x - 200 * s, y - 200 * s)
def paquete(c, x, y, s, T):
    """la frase, pixelada, viajando"""
    lay = Image.new("RGBA", (360, 170)); d = ImageDraw.Draw(lay); d.rounded_rectangle((8, 8, 352, 162), 40, fill=(255, 255, 255), outline=ORO, width=12); mosaico(lay, (46, 40, 314, 130), T, 12, 4); lay = lay.resize((int(360 * s), int(170 * s)), Image.BILINEAR)
    g = Image.new("RGBA", (W, H)); ImageDraw.Draw(g).ellipse((x - 200 * s, y - 130 * s, x + 200 * s, y + 130 * s), fill=(255, 230, 140, 150)); c.alpha_composite(g.resize((W // 6, H // 6)).filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)); _pega(c, lay, x - 180 * s, y - 85 * s)
def barra(c, x, y, T, k):
    if k <= .02: return
    lay = Image.new("RGBA", (560, 190)); d = ImageDraw.Draw(lay); d.rectangle((8, 8, 552, 182), fill=(14, 14, 18)); d.rectangle((20, 20, 540, 170), outline=(255, 255, 255), width=5); d.text((280, 95), "¡PIIIIP!", font=V.font(V.F_ANTON, 118), fill=AMA, anchor="mm"); paste_rot(c, lay, x + 5 * math.sin(T * 60), y, k, 3)

@lru_cache(1)
def CASITA():
    im = Image.new("RGBA", (W, H), MAD + (255,)); d = ImageDraw.Draw(im)
    for i, x in enumerate(range(0, W, 135)): d.rectangle((x, 0, x + 135, H), fill=(184, 122, 76) if i % 2 else (170, 108, 66)); d.line((x, 0, x, H), fill=MADO, width=7)
    for x, y in ((60, 420), (330, 980), (640, 300), (900, 900), (480, 640)): d.ellipse((x, y, x + 26, y + 44), outline=MADO, width=6)
    v = CIELO().crop((380, 300, 1080, 1100)); im.paste(v, (640, 420)); d.rectangle((622, 402, W + 10, 1220), outline=OL, width=12); d.rectangle((634, 414, W + 10, 1208), outline=CREMA, width=16)
    d.rounded_rectangle((70, 470, 300, 700), 10, fill=(250, 246, 236), outline=OL, width=7); d.ellipse((130, 520, 240, 630), fill=ORO, outline=OL, width=6)
    for a in range(0, 360, 45): d.line((185 + 66 * math.cos(math.radians(a)), 575 + 66 * math.sin(math.radians(a)), 185 + 92 * math.cos(math.radians(a)), 575 + 92 * math.sin(math.radians(a))), fill=ORO, width=9)
    return im
def luces(c, T, y=250):
    d = ImageDraw.Draw(c); P_ = [(x, y + 70 * math.sin(math.pi * ((x + 50) % 360) / 360)) for x in range(-20, W + 40, 20)]; d.line(P_, fill=OL, width=6)
    for i, (x, yy) in enumerate(P_[1::4]): b = .55 + .45 * math.sin(T * 4 + i * 1.9); col = ((255, 214, 90), (255, 120, 130), (120, 220, 200))[i % 3]; d.ellipse((x - 17, yy + 2, x + 17, yy + 40), fill=tuple(int(v * b + 70 * (1 - b)) for v in col), outline=OL, width=4)
def primer(T, kind, lid=None, vib=0.0):
    c = CASITA().copy(); luces(c, T); nino(c, kind, 400, 830 + 4 * math.sin(T * 3), .98, T, lid); d = ImageDraw.Draw(c)
    d.line([(800 + j * 15, 870 - j * 3 + vib * 10 * math.sin(j * 1.3 - T * 45)) for j in range(22)], fill=(255, 248, 226), width=8)
    d.rectangle((0, 1240, W, H), fill=MAD, outline=OL, width=9); d.rectangle((0, 1240, W, 1290), fill=(206, 146, 92), outline=OL, width=7); d.line((740, 940, 740, 1262), fill=OL, width=36); d.line((740, 940, 740, 1262), fill=(206, 146, 92), width=22)
    lata(c, 740 + vib * 4 * math.sin(T * 50), 866, 1.0, -4); return c
def ancho(T, kind="timido", lid=None, vib=0.0, viaje=None, enc=()):
    c = CIUDAD().copy(); lay = Image.new("RGBA", (W, H)); nino(lay, kind, 246, 800, .24, T, lid); c.alpha_composite(lay.crop((144, 674, 366, 876)), (144, 674)); d = ImageDraw.Draw(c); d.rectangle((130, 870, 380, 892), fill=(206, 146, 92), outline=OL, width=6)
    lata(c, 352, 800, .3); hilo(c, T, vib); lata(c, VX - 86, VY + 20, .3, 180)
    if viaje is not None: paquete(c, *hilo_pt(viaje, T, vib), .52, T)
    return c

def sc_01(T):
    if T < TTE - .06: return empuje(primer(T, "timido", "S01"), 1 + .05 * T, 480, 800)
    if T < TPIP: return empuje(ancho(T, "timido", "S01", .5), 1.04 + .06 * (T - TTE), 420, 760)
    v = 1.0 if T < FPIP else 0; c = primer(T, "timido", None, v); barra(c, 500, 836, T, pop(T, TPIP, .12) if T < FPIP else 0)
    u = (T - TPIP - .15) / .8
    if 0 < u < 1: paquete(c, 860 + 330 * u, 850, .8, T)
    return empuje(c, 1.06 + .08 * (T - TPIP), 520, 830)
def sc_02(T):
    if T < TLOS - .12: u = clamp((T - TS["S02"]) / (TLOS - .3 - TS["S02"])); return empuje(ancho(T, "timido", None, 1 - u, u if u < 1 else None), 1.02 + .16 * ease(u), 380 + 420 * u, 740)
    # la fachada: se van encendiendo ventanas llenas de gente llorando
    c = Image.new("RGBA", (W, H), (240, 128, 112, 255)); d = ImageDraw.Draw(c)
    for y in range(0, H, 60):
        for x in range(-60 + (y // 60 % 2) * 60, W, 120): d.rectangle((x, y, x + 120, y + 60), outline=(222, 108, 94), width=4)
    CELL = [(40 + k * 350, 215 + f * 400) for f in range(3) for k in range(3)]; orden = [4, 1, 3, 5, 7, 0, 2, 6, 8]; sub = clamp((T - TPAR) / (TS["S03"] - TPAR)); yA = 1500 - 480 * sub
    for n, i in enumerate(orden):
        x, y = CELL[i]; t0 = TLOS + n * .15; d.rounded_rectangle((x - 14, y - 14, x + 314, y + 284), 20, fill=CREMA, outline=OL, width=8); d.rounded_rectangle((x, y, x + 300, y + 270), 12, fill=(58, 44, 104), outline=OL, width=7); ventana_cara(c, x, y, 300, 270, i, T, t0); d.rectangle((x - 26, y + 266, x + 326, y + 298), fill=CREMA, outline=OL, width=7)
    for n, i in enumerate(orden): x, y = CELL[i]; chorro(c, x + 150, y + 282, 150, H, T, (T - TPAR + .1 - n * .05) / .45, i)
    if T > TPAR: agua(c, T, yA)
    return empuje(c, 1 + .03 * (T - TLOS), 540, 700)
def barca(c, T, kind, lid=None, x=540, y=0.0, s=.74, vib=0.0):
    b = 12 * math.sin(T * 2.3) + y; g = 2.2 * math.sin(T * 1.7); lay = Image.new("RGBA", (W, H)); nino(lay, kind, x - 70, 850, s, T, lid); lay.paste((0, 0, 0, 0), (0, 1290, W, H)); d = ImageDraw.Draw(lay)
    d.line((x + 215, 850, x + 215, 1120), fill=OL, width=32); d.line((x + 215, 850, x + 215, 1120), fill=(206, 146, 92), width=19); lata(lay, x + 215 + vib * 5 * math.sin(T * 50), 806, .8, -4)
    d.polygon([(x - 370, 1060), (x + 370, 1060), (x + 320, 1340), (x - 320, 1340)], fill=(214, 164, 108), outline=OL, width=9); d.polygon([(x - 370, 1060), (x - 450, 1120), (x - 420, 1160), (x - 360, 1100)], fill=(232, 186, 130), outline=OL, width=8); d.polygon([(x + 370, 1060), (x + 450, 1120), (x + 420, 1160), (x + 360, 1100)], fill=(232, 186, 130), outline=OL, width=8)
    d.rectangle((x - 40, 1062, x + 40, 1230), fill=(236, 206, 160)); corazon(d, x + 200, 1160, 46, ROJO); lay = lay.rotate(g, resample=Image.BICUBIC, center=(x, 1200)); _pega(c, lay, 0, int(b))
@lru_cache(1)
def FONDO_AGUA():
    im = CIELO().copy(); d = ImageDraw.Draw(im); r = random.Random(4)
    for x, y, w, col in ((-40, 640, 290, (120, 96, 190)), (820, 540, 320, (240, 128, 112)), (300, 900, 200, (90, 160, 170))): d.rounded_rectangle((x, y, x + w, 1500), 16, fill=col, outline=OL, width=8)
    return im
def mar(T, frente=1236):
    c = FONDO_AGUA().copy()
    for i, (x, y) in enumerate(((20, 700), (130, 700), (20, 880), (130, 880), (860, 610), (980, 610), (860, 800), (980, 800))): ventana_cara(c, x, y, 88, 100, i, T, -1); chorro(c, x + 44, y + 104, 40, 1160, T, 1, i)
    agua(c, T, 1090, 255, 2.0); return c
def gotas_(c, T, n=16):
    d = ImageDraw.Draw(c); r = random.Random(3)
    for i in range(n): x, y0, v = r.randint(0, W), r.randint(0, H), r.uniform(500, 800); y = (y0 + v * T) % 1200; d.polygon([(x, y - 26), (x + 11, y), (x - 11, y)], fill=(150, 215, 250)); d.ellipse((x - 12, y - 8, x + 12, y + 16), fill=(150, 215, 250))
def sc_03(T):
    c = mar(T); gotas_(c, T); f = T < TDIJE - .06; barca(c, T, "timido" if f else "triste", "S03"); agua(c, T, 1262)
    return empuje(c, 1 + .04 * (T - TS["S03"]) if f else 1.22 + .05 * (T - TDIJE), 470, 760)
def carita(d, x, y, r, tipo, T):
    d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 212, 70), outline=OL, width=int(r * .08))
    if tipo == "llora":
        for sg in (-1, 1): ex = x + sg * r * .42; d.arc((ex - r * .22, y - r * .34, ex + r * .22, y + .02 * r), 200, 340, fill=OL, width=int(r * .1)); d.rounded_rectangle((ex - r * .13, y - r * .06, ex + r * .13, y + r * (.8 + .1 * math.sin(T * 12))), int(r * .12), fill=(90, 190, 250), outline=(40, 120, 200), width=int(r * .04))
        d.chord((x - r * .3, y + r * .2, x + r * .3, y + r * .8), 180, 360, fill=(122, 30, 44), outline=OL, width=int(r * .06))
    else:
        for sg in (-1, 1): ex = x + sg * r * .4; d.ellipse((ex - r * .13, y - r * .26, ex + r * .13, y + r * .06), fill=OL); d.line((ex - r * .26, y - r * .5 + sg * r * .1, ex + r * .26, y - r * .5 - sg * r * .1), fill=OL, width=int(r * .11))
        d.line((x - r * .34, y + r * .46, x + r * .34, y + r * .46), fill=OL, width=int(r * .11))
def sc_04(T):
    """el reto"""
    c = mar(T); gotas_(c, T, 10); b = 14 * math.sin(T * 2.4)
    k = pop(T, TS["S04"] + .02, .3)
    if T < TSIN:
        lay = Image.new("RGBA", (900, 460)); d = ImageDraw.Draw(lay); d.rounded_rectangle((10, 10, 890, 400), 80, fill=(255, 255, 255), outline=OL, width=11); d.text((105, 205), "«", font=V.font(V.F_ANTON, 210), fill=ROJO, anchor="mm"); d.text((795, 205), "»", font=V.font(V.F_ANTON, 210), fill=ROJO, anchor="mm"); mosaico(lay, (190, 90, 710, 190), T, 16, 3); mosaico(lay, (190, 225, 610, 325), T, 13, 3, 5)
        paste_rot(c, lay, 540, 830 + b, k * (1 + (.05 * math.sin(T * 9) if T > TESC else 0)), 2 * math.sin(T * 2))
        if T >= TRETO: rotulo(c, "RETO", 540, 480, 150, ROJO, CREMA, -4, k=pop(T, TRETO, .25))
    else:
        q = pop(T, TSIN, .22); r = 250 * q
        if r > 20:
            d = ImageDraw.Draw(c); d.ellipse((540 - r * 1.3 + 10, 790 - r * 1.3 + 18, 540 + r * 1.3 + 10, 790 + r * 1.3 + 18), fill=(20, 20, 60)); d.ellipse((540 - r * 1.3, 790 - r * 1.3, 540 + r * 1.3, 790 + r * 1.3), fill=CREMA, outline=OL, width=10); carita(d, 540, 790, r * .92, "llora", T)
            d.ellipse((540 - r * 1.24, 790 - r * 1.24, 540 + r * 1.24, 790 + r * 1.24), outline=(226, 40, 56), width=int(r * .2)); o = r * .82; d.line((540 - o, 790 - o, 540 + o, 790 + o), fill=(226, 40, 56), width=int(r * .2))
    agua(c, T, 1240); return empuje(c, 1 + .03 * (T - TS["S04"]), 540, 800)

PROF = Image.open(os.path.join(HERE, "story", "perfil_mateo_p8_full.jpg")).convert("RGBA")
for x0 in (361, 722):
    _b = PROF.crop((x0, 895, min(1080, x0 + 358), 1372)).filter(ImageFilter.GaussianBlur(22)); PROF.paste(_b, (x0, 895))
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
    c = mar(T); gotas_(c, T, 8); m = MOVIL(); k = pop(T, TS["S05"], .3); lay = Image.new("RGBA", (W, H)); lay.alpha_composite(m); (x0, y0), (x1, y1) = TILE_BOX
    if T >= TLIS: aro(lay, TILE_BOX, T, (255, 205, 60), 14); dedo(lay, (x0 + x1) / 2, y1 - 130, T, TLIS + .1)
    if T >= TPAR8: rotulo(lay, "¿QUÉ LE DIJO?", 660, 1020, 70, ROJO, CREMA, 3, k=pop(T, TPAR8, .3))
    if T >= TARRO: aro(lay, SEG_BOX, T + .3, (255, 205, 60), 44)
    if k < .999: paste_rot(c, lay, 540, 960, max(.05, k), 0)
    else: c.alpha_composite(lay)
    agua(c, T, 1290); return c
def chapa(c, x, y, num, k, tipo, col, txt, T):
    if k <= .02: return
    lay = Image.new("RGBA", (420, 480)); d = ImageDraw.Draw(lay); d.rounded_rectangle((20, 66, 412, 472), 50, fill=(0, 0, 0, 80)); d.rounded_rectangle((12, 54, 404, 460), 50, fill=col, outline=OL, width=10); carita(d, 208, 218, 106, tipo, T); d.text((208, 396), txt, font=V.font(V.F_ANTON, 82), fill=CREMA, anchor="mm", stroke_width=6, stroke_fill=OL)
    d.ellipse((8, 4, 118, 114), fill=ORO, outline=OL, width=8); d.text((63, 59), num, font=V.font(V.F_ANTON, 72), fill=OL, anchor="mm"); paste_rot(c, lay, x, y, k, 2.5 * math.sin(T * 3 + x))
def sc_06(T):
    if T >= TFIN:                                                     # va a repetirlo… ¡pi…! y corta
        c = primer(T, "timido", None, 1.0); barra(c, 500, 836, T, pop(T, TFIN + .12, .1)); return empuje(c, 1.1 + .1 * (T - TFIN), 520, 830)
    c = mar(T); gotas_(c, T, 10); barca(c, T, "timido", None, 540, -190, .66); agua(c, T, 1140)
    chapa(c, 285, 1045, "1", pop(T, TAGU, .25), "fuerte", (60, 150, 100), "AGUANTÉ", T); chapa(c, 795, 1045, "2", pop(T, TLLR, .25), "llora", (90, 80, 190), "LLORÉ", T)
    if T >= TLLR + .2: rotulo(c, "COMENTA", 540, 300, 100, ROJO, CREMA, -3, k=pop(T, TLLR + .2, .25))
    return empuje(c, 1 + .02 * (T - TS["S06"]), 540, 800)

SCENES = [(0, sc_01), (TS["S02"], sc_02), (TS["S03"], sc_03), (TS["S04"], sc_04), (TS["S05"], sc_05), (TS["S06"], sc_06)]
IMPACTS = [TPAR + .1, TSIN]
def perfil_top(c, T): pass
def sintetiza():
    """piiip, hilo que vibra, agua y gotas: sintetizados y clavados a la imagen"""
    import wave
    sr = 48000; out = np.zeros(int((TOTAL + 1) * sr)); rg = np.random.default_rng(3)
    def pon(t, s): i = int(t * sr); s = s[:max(0, len(out) - i)]; out[i:i + len(s)] += s
    def pip(a, b): t = np.arange(int((b - a) * sr)) / sr; pon(a, .30 * np.sin(2 * np.pi * 1000 * t) * np.clip(np.minimum(t, t[-1] - t) / .008, 0, 1))
    pip(TPIP, FPIP); pip(TFIN + .12, TOTAL)
    def rio(a, b, g):
        n = int((b - a) * sr); x = rg.normal(0, 1, n); k = np.exp(-np.arange(220) / 26); k /= k.sum(); x = np.convolve(x, k, "same"); x -= np.convolve(x, np.ones(900) / 900, "same"); t = np.arange(n) / sr; pon(a, g * x / x.std() * .12 * np.clip(np.minimum(t / .25, (t[-1] - t) / .3), 0, 1) * (.8 + .2 * np.sin(2 * np.pi * 3 * t)))
    rio(TPAR, S("S03") + .1, 1.5); rio(S("S03") + .1, TFIN, .45)
    for n in range(9): tt = np.arange(int(.09 * sr)) / sr; pon(TLOS + n * .15, .35 * np.sin(2 * np.pi * (520 + 60 * n) * tt) * np.exp(-tt * 45))
    for x in np.arange(S("S03"), TFIN, .47): tt = np.arange(int(.08 * sr)) / sr; f = rg.uniform(700, 1100); pon(x + rg.uniform(0, .2), .16 * np.sin(2 * np.pi * (f * tt + 2600 * tt ** 2)) * np.exp(-tt * 50))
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
GAN = {k: -23 - _db(k) + (3.5 if k == "S01" else 0) for k in TL}      # voces al mismo nivel; el susurro del gancho, un poco más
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
    efx = [(sx("whoosh"), TS["S02"] + .1, -23), (sx("whoosh"), TS["S05"], -23), (sx("resultado"), TLIS + .1, -21), (sx("brillo"), TRETO, -22)]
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
    else: video(os.path.join(HERE, "video_hospital_parte8_que_le_dijo_cta.mp4"))
