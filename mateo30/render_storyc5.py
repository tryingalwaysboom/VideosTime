"""Story: meta 5000 seguidores (2461 ahora). Mateo pregunta cuántos ceros tiene 5000, la mamá responde con el número real,
Mateo celebra haber pasado los 1000 y pide seguir y compartir. Uso: python3 render_storyc5.py still 1 5 | info | video"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_d101 as V                      # mundo visual de la serie de Navidad (sala, ventana, luces, motas)
import importlib.util
from PIL import Image, ImageDraw

os.environ["GUION"] = "guion_dstoryc5"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dstoryc5")
_spec = importlib.util.spec_from_file_location("R2", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
R.LAY = V.R.LAY
R.GAP.clear(); R.GAP.update({"S02": .3, "S03": .3, "S04": .3})
R.TL, R.TOTAL = R.timeline()
R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}
R.TOTAL = float(math.ceil(R.TL["S04"][1] + .1))                      # corte en seco, segundos enteros
TL, TOTAL, S, E = R.TL, R.TOTAL, R.S, R.E
# subtítulos con el estilo de la temporada y los tiempos de la story
_LIN, _R = V.LINEAS, V.R
V.LINEAS = R.LINEAS; V.R = R; CH = V.chunks(); V.R = _R; V.LINEAS = _LIN
W, H, FPS = V.W, V.H, V.FPS
ease, clamp, pop, u_, rotulo, paste_rot, sombra = V.ease, V.clamp, V.pop, V.u_, V.rotulo, V.paste_rot, V.sombra
OL, AMA, ROJO, CREMA, PIZ2 = V.OL, V.AMA, V.ROJO, V.CREMA, V.PIZ2
ROSA = (232, 85, 109)
TMP = os.path.join(HERE, "tmp_storyc5"); os.makedirs(TMP, exist_ok=True)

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


T1C = WW("S01", "ceros") - .12; T1N = WW("S01", "5000") - .12
def sc_ceros(T):
    """«¿Cuántos ceros tiene 5000?»: Mateo pensativo; en la pizarra flotante sale un 5 y luego signos de interrogación donde irían los ceros."""
    c = sala("susto" if T < T1N else "neutral", 300, 1010, 1.0, T, "S01"); V.motas(c, T)
    k5 = pop(T, T1N, .3)
    if k5 > 0: V.tiza(c, "5", 520, 720, 220 * k5, ORO, -4, f=V.F_BAL, stroke=6, borde=True)
    for i in range(3):
        kk = pop(T, T1N + .25 + i * .18, .25)
        if kk > 0: V.tiza(c, "?", 680 + i * 130, 720 + 12 * math.sin(T * 5 + i), 170 * kk, CREMA, 6 * (i - 1), f=V.F_BAL, stroke=5, borde=True)
    kr = pop(T, T1C, .25)
    if kr > 0: rotulo(c, "¿CUÁNTOS CEROS?", 540, 330, 90, ORO, OL, -3, k=kr)
    return c

T2 = S("S02") - .12; TTRES = WW("S02", "tres") - .1; TSOMOS = WW("S02", "2461") - .15
def sc_tres(T):
    """«Tres, mi amor. Y ya somos 2461.»: los ? se vuelven 0 0 0 (5000); luego el perfil real con 2461."""
    if T < TSOMOS:
        c = sala(None, 0, 0, 1, T, blur=10); V.oscurecer(c, NOCHE, 60); V.motas(c, T)
        V.tiza(c, "5", 260, 800, 230, ORO, -4, f=V.F_BAL, stroke=6, borde=True)
        for i in range(3):
            kk = pop(T, TTRES + i * .12, .25)
            V.tiza(c, "0" if kk > 0 else "?", 450 + i * 170, 800, 230 * max(kk, .75) if kk > 0 else 170, ORO if kk > 0 else CREMA, 0, f=V.F_BAL, stroke=6, borde=True)
        chispas_oro(c, T, TTRES + .4, 600, 800, 12, 420, 3)
        kr = pop(T, TTRES, .25)
        if kr > 0: rotulo(c, "¡TRES CEROS!", 540, 330, 96, ROJO_N, CREMA, -3, k=kr)
        return c
    c = V._ventana().copy(); V.oscurecer(c, NOCHE, 120); nieve(c, T)
    paste_phone(c, 540, 860, .92 * (1 + .04 * ease(u_(T, TSOMOS, 1.5))), 0)
    kr = pop(T, TSOMOS, .25)
    if kr > 0: rotulo(c, "¡YA SOMOS 2461!", 540, 330, 90, ORO, OL, -3, k=kr * (1 + .03 * math.sin(T * 8)))
    return c

T3 = S("S03") - .12
def sc_mil(T):
    """«¡Pasamos los mil! ¡Gracias, gracias!»: Mateo salta y rompe una cinta de meta con «1000»; confeti de estrellas."""
    salto = 30 * abs(math.sin((T - T3) * 8))
    c = sala("feliz", 540, 980 - salto, 1.15, T, "S03"); V.motas(c, T)
    u = ease(u_(T, T3 + .7, 1.0)); d = ImageDraw.Draw(c)
    if u <= 0:                                            # cinta de meta entera con «1000», a la altura del pecho
        tira = Image.new("RGBA", (1040, 70), (0, 0, 0, 0)); dt = ImageDraw.Draw(tira)
        dt.rectangle((0, 8, 1040, 62), fill=ROJO_N, outline=OL, width=6)
        dt.text((520, 35), "1000", font=V.font(V.F_BAL, 50), fill=CREMA, anchor="mm")
        paste_rot(c, tira, 540, 1230, 1.0, 0)
    else:                                                 # se parte en dos y cae hacia los lados
        for lado in (-1, 1):
            tira = Image.new("RGBA", (520, 70), (0, 0, 0, 0)); ImageDraw.Draw(tira).rectangle((0, 8, 520, 62), fill=ROJO_N, outline=OL, width=6)
            paste_rot(c, tira, 540 + lado * (260 + 160 * u), 1230 + 160 * u, 1.0, lado * 35 * u)
    chispas_oro(c, T, T3 + .7, 540, 1230, 16, 480, 7)
    kr = pop(T, T3 + .05, .25)
    if kr > 0: rotulo(c, "«¡PASAMOS LOS MIL!»", 540, 320, 84, ORO, OL, -4, k=kr)
    return c

T4 = S("S04") - .12; TSIG = WW("S04", "sígueme") - .15; TCOM = WW("S04", "compárteme") - .15
def sc_meta(T):
    """«¿Me ayudas a llegar a 5000?»: barra dorada que avanza de 0 a 2461 de 5000; Mateo pequeño animando."""
    c = sala(None, 0, 0, 1, T, blur=10); V.oscurecer(c, NOCHE, 60); nieve(c, T, 25, 4)
    frac = (AHORA / META) * ease(u_(T, T4 + .2, 1.0))
    xe = barra(c, 470, 640, 620, frac, T)
    V.tiza(c, f"{int(META * frac)}", min(max(xe, 220), 720), 545, 64, CREMA, 0, f=V.F_BAL, stroke=3, borde=True)
    hab = talk("S04", T); V.put(c, "nav_feliz_hab" if hab else "nav_feliz", 540, 1000 + 498 * .7, .7)
    if hab: V.mouth(c, 540, 1000 + 150 * .7, T, True, int(26 * .7))
    kr = pop(T, T4 + .05, .25)
    if kr > 0: rotulo(c, "META: 5000", 540, 300, 104, ROJO_N, CREMA, -3, k=kr)
    return c

def sc_sigue(T):
    """«Sígueme… y compárteme con alguien que quieras.»: perfil real con aro en «Seguir»; luego botón de compartir que late."""
    c = sala(None, 0, 0, 1, T, blur=10); V.oscurecer(c, NOCHE, 60); nieve(c, T, 25, 6)
    if T < TCOM:
        paste_phone(c, 540, 900, .92, -1)
        sx = 760 / PERF.width; k_ = .92; ox = 540 - _PH.width * k_ / 2; oy = 900 - _PH.height * k_ / 2
        x0, y0, x1, y1 = [ox + (30 + v * sx) * k_ if i % 2 == 0 else oy + (110 + v * sx) * k_ for i, v in enumerate((36, 392, 456, 512))]
        dd = ImageDraw.Draw(c); u = ((T - TSIG) % .9) / .9; g = 8 + 34 * u
        dd.rounded_rectangle((x0 - g, y0 - g, x1 + g, y1 + g), int(40 + g), outline=ORO + (int(255 * (1 - u)),), width=9)
        kr = pop(T, TSIG, .25)
        if kr > 0: rotulo(c, "¡SÍGUEME!", 540, 300, 104, ROJO_N, CREMA, -4, k=kr)
        return c
    u = ((T - TCOM) % .9) / .9; dd = ImageDraw.Draw(c); rr = 170 + 120 * u
    dd.ellipse((540 - rr, 800 - rr, 540 + rr, 800 + rr), outline=ORO + (int(255 * (1 - u)),), width=10)
    flecha_compartir(c, 540, 800, 1.05 * pop(T, TCOM, .3) * (1 + .05 * math.sin(T * 9)), T)
    d = ImageDraw.Draw(c); r = random.Random(12); uu = T - TCOM
    for i in range(10):
        a = r.uniform(-2.8, -.35); v = min(1, uu * 1.2); x = 540 + math.cos(a) * 420 * v; y = 800 + math.sin(a) * 380 * v
        if uu > .1: corazon(d, x, y, 26, (ROJO_N, (255, 150, 180), ORO)[i % 3])
    kr = pop(T, TCOM, .25)
    if kr > 0: rotulo(c, "¡COMPÁRTEME!", 540, 300, 96, ROJO_N, CREMA, -4, k=kr)
    kq = pop(T, WW("S04", "quieras") - .15, .25)
    if kq > 0: rotulo(c, "CON ALGUIEN QUE QUIERAS", 540, 1110, 48, ORO, OL, 2, k=kq)
    return c

SCENES = [(0, sc_ceros), (T2, sc_tres), (T3, sc_mil), (T4, sc_meta), (TSIG, sc_sigue)]
IMPACTS = [TTRES, T3 + .7, TSIG, TCOM]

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
    efx = [(sx("brillo"), T1N, -13), (sx("brillo"), TTRES, -11), (sx("brillo"), TSOMOS, -11), (sx("resultado"), T3 + .7, -12),
           (sx("brillo"), TSIG, -10), (sx("brillo"), TCOM, -10)]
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
    else: video(os.path.join(HERE, "story_mateo_meta_5000.mp4"))
