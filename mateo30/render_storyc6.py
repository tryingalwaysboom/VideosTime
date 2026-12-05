"""Story para la CUENTA ANTIGUA: Mateo se «muda» a @mateo.escribe. Fondo nuevo (recibidor con cajas de mudanza y puerta abierta
con luz). Uso: python3 render_storyc6.py still 1 5 | info | video"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_d101 as V                      # mundo visual de la serie de Navidad (sala, ventana, luces, motas)
import importlib.util
from PIL import Image, ImageDraw

os.environ["GUION"] = "guion_dstoryc6"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dstoryc6")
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
TMP = os.path.join(HERE, "tmp_storyc6"); os.makedirs(TMP, exist_ok=True)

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
def _recibidor(blur=0, puerta=1.0):
    """Fondo nuevo, solo de esta story: recibidor de casa con papel pintado, perchero, cajas de mudanza «MATEO» y una puerta
    abierta con luz cálida y nieve fuera (nada de sala con árbol, ventana ni plaza)."""
    im = Image.new("RGBA", (W, H), (236, 214, 190, 255)); d = ImageDraw.Draw(im)
    for x in range(0, W, 90): d.rectangle((x, 0, x + 44, 1250), fill=(228, 204, 178))
    for x in range(22, W, 90):
        for y in range(60, 1250, 140): d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(214, 120, 110))
    d.rectangle((0, 1180, W, 1250), fill=(150, 98, 70), outline=OL, width=5)
    d.rectangle((0, 1250, W, H), fill=(176, 122, 86))
    for k in range(10): d.line([(0, 1250 + k * 70), (W, 1250 + k * 70)], fill=(150, 100, 70), width=4)
    # puerta abierta con luz y nieve fuera
    d.rectangle((640, 300, 1000, 1180), fill=(120, 80, 60), outline=OL, width=8)
    d.rectangle((660, 320, 980, 1180), fill=(255, 236, 190))
    sky = Image.new("RGBA", (300, 560), (60, 50, 120, 255)); ds = ImageDraw.Draw(sky)
    rr_ = random.Random(31)
    for i in range(40): x, y = rr_.uniform(0, 300), rr_.uniform(0, 470); ds.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(255, 255, 255, 200))
    ds.rectangle((0, 470, 300, 560), fill=(236, 238, 252))
    im.alpha_composite(sky, (670, 330))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).polygon([(660, 1180), (980, 1180), (1080, 1600), (520, 1600)], fill=(255, 230, 170, 120))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(30)))
    d.polygon([(980, 320), (1060, 280), (1060, 1230), (980, 1180)], fill=(150, 100, 76), outline=OL)
    d.ellipse((1030, 740, 1048, 758), fill=ORO, outline=OL, width=3)
    d.rounded_rectangle((690, 200, 950, 280), 18, fill=(253, 246, 228), outline=OL, width=6)
    d.text((820, 240), "@mateo.escribe", font=V.font(V.F_BAL, 34), fill=ROJO_N, anchor="mm")
    # perchero con bufanda
    d.rectangle((90, 420, 104, 1180), fill=(110, 74, 54)); d.ellipse((60, 400, 134, 440), fill=(110, 74, 54))
    d.polygon([(70, 470), (140, 470), (130, 760), (110, 740), (95, 770)], fill=ROJO_N, outline=OL)
    for yy in range(500, 740, 40): d.line([(78, yy), (134, yy)], fill=(253, 246, 228), width=8)
    # cajas de mudanza
    for (x, y, w_, h_, rot, txt) in ((130, 1010, 300, 220, 0, "MATEO"), (170, 820, 240, 190, 0, "JUGUETES"), (420, 1060, 230, 170, 0, "CRAYONES")):
        d.rectangle((x, y, x + w_, y + h_), fill=(208, 160, 104), outline=OL, width=6)
        d.rectangle((x + w_ / 2 - 22, y, x + w_ / 2 + 22, y + h_), fill=(226, 190, 140))
        d.line([(x, y + 30), (x + w_, y + 30)], fill=(170, 124, 80), width=4)
        d.text((x + w_ / 2, y + h_ * .62), txt, font=V.font(V.F_BAL, 34), fill=OL, anchor="mm")
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im

def recibidor(kind, hx, hy, s, T, lid=None, blur=0):
    c = _recibidor(blur).copy()
    if kind is None: return c
    hab = lid is not None and talk(lid, T)
    V.put(c, f"nav_{kind}_hab" if hab else f"nav_{kind}", hx, hy + 498 * s, s)
    if hab: V.mouth(c, hx, hy + 150 * s, T, True, int(26 * s))
    return c

TLEJ = WW("S01", "lejos") - .12
def sc_mude(T):
    """«Me mudé… pero no muy lejos.»: Mateo tímido junto a sus cajas de mudanza; en «lejos» sonríe y señala la puerta con luz."""
    c = recibidor("timido" if T < TLEJ else "feliz", 560, 1040, .9 + .04 * u_(T, 0, 3), T, "S01")
    kr = pop(T, .1, .25)
    if kr > 0: rotulo(c, "«ME MUDÉ…»", 400, 330, 100, ORO, OL, -4, k=kr)
    kl = pop(T, TLEJ, .25)
    if kl > 0: rotulo(c, "¡NO MUY LEJOS!", 640, 470, 70, ROJO_N, CREMA, 3, k=kl)
    return V.view(c, 600, 900, 1.0 + .05 * u_(T, 0, 3))

T2 = S("S02") - .12; TARR = WW("S02", "@mateo") - .12; TMAS = WW("S02", "más") - .15
def sc_cartel(T):
    """«Ahora Mateo vive en su propia cuenta: @mateo.escribe»: zoom a la puerta con el cartel; luego el perfil real."""
    if T < TARR + 1.0:
        c = recibidor(None, 0, 0, 1, T)
        z = 1.0 + .9 * ease(u_(T, T2, 1.6))
        c = V.view(c, 820, 420, z)
        kr = pop(T, T2 + .1, .25)
        if kr > 0: rotulo(c, "SU PROPIA CUENTA", 540, 330, 82, ORO, OL, -3, k=kr)
        ka = pop(T, TARR, .3)
        if ka > 0: rotulo(c, "@mateo.escribe", 540, 1180, 96, ROJO_N, CREMA, 3, k=ka)
        return c
    c = recibidor(None, 0, 0, 1, T, blur=12); V.oscurecer(c, NOCHE, 90)
    paste_phone(c, 540, 860, .92, 0)
    kr = pop(T, TARR + 1.0, .25)
    if kr > 0: rotulo(c, "@mateo.escribe", 540, 330, 92, ROJO_N, CREMA, -3, k=kr)
    km = pop(T, TMAS, .25)
    if km > 0: rotulo(c, "AQUÍ YA NO HAY MÁS VIDEOS", 540, 1200, 54, ORO, OL, 2, k=km)
    return c

T3 = S("S03") - .12; TSIT = WW("S03", "sitio") - .15
def sc_vienes(T):
    """«¿Vienes conmigo? Te guardé un sitio.»: Mateo en la puerta con luz, tendiendo la mano; un cojín con corazón «TU SITIO» y el aro en «Seguir»."""
    c = recibidor(None, 0, 0, 1, T, blur=6); V.oscurecer(c, NOCHE, 30)
    hab = talk("S03", T); V.put(c, "nav_feliz_hab" if hab else "nav_feliz", 820, 1010 + 498 * .75, .75)
    if hab: V.mouth(c, 820, 1010 + 150 * .75, T, True, int(26 * .75))
    paste_phone(c, 370, 700, .72, -2)
    sx = 760 / PERF.width; k_ = .72; ox = 370 - _PH.width * k_ / 2; oy = 700 - _PH.height * k_ / 2
    x0, y0, x1, y1 = [ox + (30 + v * sx) * k_ if i % 2 == 0 else oy + (110 + v * sx) * k_ for i, v in enumerate((36, 392, 456, 512))]
    dd = ImageDraw.Draw(c); u = ((T - T3) % .9) / .9; g = 8 + 30 * u
    dd.rounded_rectangle((x0 - g, y0 - g, x1 + g, y1 + g), int(36 + g), outline=ORO + (int(255 * (1 - u)),), width=9)
    kc = pop(T, TSIT, .3)
    if kc > 0:
        cj = Image.new("RGBA", (300, 220), (0, 0, 0, 0)); dc = ImageDraw.Draw(cj)
        dc.rounded_rectangle((10, 10, 290, 210), 70, fill=(253, 246, 228), outline=OL, width=7)
        corazon(dc, 150, 95, 44, ROJO_N); dc.text((150, 178), "TU SITIO", font=V.font(V.F_BAL, 36), fill=OL, anchor="mm")
        paste_rot(c, cj, 330, 1170, kc * (1 + .03 * math.sin(T * 6)), -6)
    kr = pop(T, T3 + .05, .25)
    if kr > 0: rotulo(c, "«¿VIENES CONMIGO?»", 540, 300, 84, ORO, OL, -4, k=kr)
    return c

SCENES = [(0, sc_mude), (T2, sc_cartel), (T3, sc_vienes)]
IMPACTS = [TLEJ, TARR, TSIT]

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
    efx = [(sx("brillo"), TLEJ, -12), (sx("brillo"), TARR, -11), (sx("brillo"), TMAS, -14), (sx("brillo"), T3 + .05, -12), (sx("brillo"), TSIT, -10)]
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
    else: video(os.path.join(HERE, "story_mateo_mudanza_cuenta_antigua.mp4"))
