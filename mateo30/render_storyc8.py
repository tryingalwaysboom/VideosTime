"""Story: el Día 3 se publica al llegar a 8000 seguidores. Directo: calendario de Adviento con la puerta del 3 con candado
desde el fotograma 0 (fondo nuevo: cuarto de Mateo de noche). Uso: python3 render_storyc8.py still 1 5 | info | video"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_d101 as V                      # mundo visual de la serie de Navidad (sala, ventana, luces, motas)
import importlib.util
from PIL import Image, ImageDraw

os.environ["GUION"] = "guion_dstoryc8"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dstoryc8")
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
TMP = os.path.join(HERE, "tmp_storyc8"); os.makedirs(TMP, exist_ok=True)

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
def _cuarto(blur=0):
    """Fondo nuevo: cuarto de Mateo de noche — pared azul con estrellitas pintadas, guirnalda de luces, cama con edredón,
    y en la pared un calendario de Adviento de madera con 24 puertecitas."""
    im = Image.new("RGBA", (W, H), (58, 72, 130, 255)); d = ImageDraw.Draw(im); r = random.Random(5)
    for _ in range(40):
        x, y = r.uniform(0, W), r.uniform(0, 1150); s_ = r.uniform(8, 16); V.estrella(im, x, y, s_, (120, 140, 200), r.uniform(0, 60))
    d.rectangle((0, 1250, W, H), fill=(120, 84, 70)); d.rectangle((0, 1230, W, 1260), fill=(90, 60, 50))
    d.rounded_rectangle((-60, 1180, 520, 1500), 40, fill=(240, 236, 250), outline=OL, width=7)
    d.rounded_rectangle((-60, 1260, 520, 1520), 40, fill=(214, 90, 96), outline=OL, width=7)
    for k in range(4): d.line([(40 + k * 120, 1270), (40 + k * 120, 1510)], fill=(190, 70, 80), width=6)
    pts = [(i * W / 24, 110 + 50 * math.sin(math.pi * i / 12)) for i in range(25)]
    d.line(pts, fill=OL, width=4)
    for i, (x, y) in enumerate(pts[1:-1]):
        d.ellipse((x - 12, y, x + 12, y + 26), fill=(ROJO_N, ORO, VERDE_N, (120, 190, 255))[i % 4], outline=OL, width=2)
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im

CAL = (150, 330, 930, 1130)                     # calendario: 6 columnas × 4 filas; la puerta 3 = fila 0, col 2
def calendario(c, T, abierto=0.0, zoom3=0.0):
    x0, y0, x1, y1 = CAL; d = ImageDraw.Draw(c)
    d.rounded_rectangle((x0 - 30, y0 - 90, x1 + 30, y1 + 30), 30, fill=(150, 98, 64), outline=OL, width=8)
    d.text(((x0 + x1) / 2, y0 - 45), "ADVIENTO", font=V.font(V.F_BAL, 54), fill=CREMA, anchor="mm", stroke_width=5, stroke_fill=OL)
    cw, ch = (x1 - x0) / 6, (y1 - y0) / 4; nums = [3, 17, 8, 21, 12, 5, 14, 1, 19, 10, 23, 6, 9, 24, 2, 15, 11, 20, 7, 13, 18, 4, 22, 16]
    for i, n in enumerate(nums):
        cx, cy = x0 + (i % 6) * cw, y0 + (i // 6) * ch
        if n in (1, 2):                                            # días 1 y 2 ya abiertos
            d.rectangle((cx + 8, cy + 8, cx + cw - 8, cy + ch - 8), fill=(60, 40, 30), outline=OL, width=4)
            V.estrella(c, cx + cw / 2, cy + ch / 2, 34, ORO, 0); continue
        col = (ROJO_N, VERDE_N, (230, 200, 150))[i % 3] if n != 3 else (ROJO_N)
        d.rectangle((cx + 8, cy + 8, cx + cw - 8, cy + ch - 8), fill=col, outline=OL, width=5)
        d.text((cx + cw / 2, cy + ch / 2), str(n), font=V.font(V.F_BAL, 58), fill=CREMA, anchor="mm", stroke_width=4, stroke_fill=OL)
    return (x0 + 0 * cw + cw / 2 + cw * 0, y0 + ch / 2)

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

T2 = S("S02") - .1; T7 = WW("S02", "8000") - .12; T3 = S("S03") - .1; TJUN = WW("S03", "juntos") - .1
def sc_puerta(T):
    """«¡La puerta del día 3 tiene candado!»: desde el fotograma 0, el calendario con la puerta 3 bloqueada; candado que tiembla; zoom."""
    c = _cuarto().copy(); calendario(c, T)
    x0, y0, x1, y1 = CAL; cw, ch = (x1 - x0) / 6, (y1 - y0) / 4; px, py = x0 + cw / 2, y0 + ch / 2
    candado(c, px, py + 40, .62, T, 0, 1.0 if T < 1.2 else .3)
    hab = talk("S01", T); V.put(c, "nav_susto_hab" if hab else "nav_susto", 820, 1130 + 498 * .62, .62)
    if hab: V.mouth(c, 820, 1130 + 150 * .62, T, True, int(26 * .62))
    z = ease(u_(T, 0, 2.2)); c = V.view(c, 540 + (px - 540) * z * .8, 900 + (py - 900) * z * .8, 1.0 + .6 * z)
    rotulo(c, "PRÓXIMO VÍDEO: DÍA 3", 540, 300, 80, ROJO_N, CREMA, -4, k=1 + .05 * math.sin(T * 9))
    return c

def sc_7500(T):
    """«Se abre cuando lleguemos a 8000 seguidores.»: candado gigante con etiqueta 7500 y la llave flotando."""
    c = _cuarto(10).copy(); V.oscurecer(c, NOCHE, 60)
    kv = pop(T, T2, .3)
    if kv > 0:
        vc = Image.new("RGBA", (600, 800), (0, 0, 0, 0)); dv = ImageDraw.Draw(vc)
        dv.rounded_rectangle((8, 8, 592, 792), 46, fill=(28, 30, 52), outline=OL, width=12)
        dv.text((300, 120), "VÍDEO", font=V.font(V.F_BAL, 70), fill=CREMA, anchor="mm")
        dv.text((300, 230), "DÍA 3", font=V.font(V.F_BAL, 120), fill=ORO, anchor="mm", stroke_width=6, stroke_fill=OL)
        paste_rot(c, vc, 540, 840, 1.25 * kv * (1 + .015 * math.sin(T * 4)), -3)
    candado(c, 540, 960, 1.0 * pop(T, T2 + .35, .3) + .001, T, 0, .15, etiqueta=pop(T, T7, .3))
    kr = pop(T, T2 + .05, .25)
    if kr > 0: rotulo(c, "DÍA 3 SE PUBLICA CON…", 540, 300, 70, ORO, OL, -3, k=kr)
    return c

def sc_juntos(T):
    """«¿Me ayudas a abrirla? Sígueme, trae a un amigo… ¡y la abrimos juntos!»: Mateo feliz, botón Seguir que late; en «juntos» el candado se abre con estrellas."""
    c = _cuarto(6).copy(); V.oscurecer(c, NOCHE, 30)
    hab = talk("S03", T); V.put(c, "nav_feliz_hab" if hab else "nav_feliz", 760, 1000 + 498 * .8, .8)
    if hab: V.mouth(c, 760, 1000 + 150 * .8, T, True, int(26 * .8))
    ab = ease(u_(T, TJUN, .4)); candado(c, 310, 800, 1.0, T, ab, 0 if ab else .2)
    if ab: chispas_oro(c, T, TJUN, 310, 800, 16, 420, 4)
    kb = pop(T, WW("S03", "sígueme") - .1, .3)
    if kb > 0:
        b = Image.new("RGBA", (560, 150), (0, 0, 0, 0)); db = ImageDraw.Draw(b)
        db.rounded_rectangle((0, 0, 559, 149), 75, fill=(254, 44, 85), outline=OL, width=7)
        db.text((280, 76), "+ Seguir", font=V.font(V.F_BAL, 76), fill=(255, 255, 255), anchor="mm")
        paste_rot(c, b, 540, 560, kb * (1 + .05 * max(0, math.sin(T * 7))), 0)
    kr = pop(T, T3 + .05, .25)
    if kr > 0: rotulo(c, "¿ME AYUDAS A ABRIRLA?", 540, 300, 70, ORO, OL, -3, k=kr)
    kj = pop(T, TJUN, .25)
    if kj > 0: rotulo(c, "¡JUNTOS!", 310, 1080, 96, ROJO_N, CREMA, 4, k=kj)
    return c

SCENES = [(0, sc_puerta), (T2, sc_7500), (T3, sc_juntos)]
IMPACTS = [.05, T7, TJUN]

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
    efx = [(sx("brillo"), .05, -12), (sx("brillo"), T7, -11), (sx("brillo"), WW("S03", "sígueme") - .1, -12), (sx("resultado"), TJUN, -11)]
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
    else: video(os.path.join(HERE, "story_mateo_dia3_8000.mp4"))
