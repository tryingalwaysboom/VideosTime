"""Story: anuncio de la serie nueva de Navidad «La carta de Mateo». Teaser sin enseñar nada del episodio;
arranca con la mamá («plan secreto»), me gusta + comentarios con historias propias. Uso: python3 render_storyc1.py still 1 5 | info | video"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_d101 as V                      # mundo visual de la serie de Navidad (sala, ventana, luces, motas)
import importlib.util
from PIL import Image, ImageDraw

os.environ["GUION"] = "guion_dstoryc1"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dstoryc1")
_spec = importlib.util.spec_from_file_location("R2", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
R.LAY = V.R.LAY
R.GAP.clear(); R.GAP.update({"S02": .2, "S03": .3, "S04": .3})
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
TMP = os.path.join(HERE, "tmp_storyc1"); os.makedirs(TMP, exist_ok=True)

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

TSEC = WW("S01", "plan") - .12
def sc_plan(T):
    """«Esta Navidad, Mateo tiene un plan secreto.»: ventana de noche con nieve; en «plan secreto» sube un sobre cerrado que brilla."""
    c = V.ventana(T); nieve(c, T); V.motas(c, T)
    k = pop(T, TSEC, .4)
    if k > 0: sobre_santa(c, 540, 960 + 20 * math.sin(T * 2.5) + 300 * (1 - ease(u_(T, TSEC, .5))), 1.0 * k, -5 + 3 * math.sin(T * 1.7), T, k)
    p = 1 + .05 * math.exp(-T * 6) * math.cos(T * 22); rotulo(c, "ESTA NAVIDAD…", 540, 300, 74, ORO, OL, -3, k=p)
    kr = pop(T, TSEC, .25)
    if kr > 0: rotulo(c, "UN PLAN SECRETO", 540, 420, 66, ROJO_N, CREMA, 3, k=kr)
    return V.view(c, 540, 900, 1.0 + .07 * u_(T, 0, 3))

T2 = S("S02") - .12; TSOL = WW("S02", "solito") - .12
def sc_solito(T):
    """«¡Le voy a escribir una carta a Santa… yo solito!»: Mateo en pijama junto al árbol, cuchicheando; en «solito», salta."""
    salto = 26 * abs(math.sin((T - TSOL) * 9)) if T >= TSOL else 0
    c = sala("neutral" if T < TSOL else "feliz", 520, 900 - salto, 1.15 + .05 * u_(T, T2, 2), T, "S02"); V.motas(c, T)
    k = pop(T, WW("S02", "carta") - .1, .3)
    if k > 0: sobre_santa(c, 860, 760 + 10 * math.sin(T * 3), .55 * k, 10, T, .7)
    kr = pop(T, TSOL, .25)
    if kr > 0: rotulo(c, "«¡YO SOLITO!»", 540, 360, 96, ORO, OL, -4, k=kr)
    return c

T3 = S("S03") - .15; TDOCE = WW("S03", "doce") - .12
def sc_titulo(T):
    """«Nueva serie: La carta de Mateo. Doce noches hasta Navidad.»: etiqueta de regalo con el título y doce estrellas que se encienden."""
    c = sala(None, 540, 1200, .9, T, blur=12); V.oscurecer(c, NOCHE, 120); nieve(c, T, 30, 11); V.motas(c, T)
    k = pop(T, T3, .3)
    if k > 0: rotulo(c, "NUEVA SERIE", 540, 330, 70, ROJO_N, CREMA, -3, k=k)
    kt = pop(T, WW("S03", "la") - .1, .4)
    if kt > 0:
        tag = Image.new("RGBA", (860, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(tag)
        d.polygon([(110, 10), (850, 10), (850, 390), (110, 390), (10, 200)], fill=(253, 246, 228), outline=OL)
        d.line([(110, 10), (850, 10), (850, 390), (110, 390), (10, 200), (110, 10)], fill=OL, width=10)
        d.ellipse((60, 175, 110, 225), fill=NOCHE, outline=V.ORO_D, width=6)
        d.text((480, 140), "La carta", font=V.font(V.F_BAL, 120), fill=ROJO_N, anchor="mm")
        d.text((480, 290), "de Mateo", font=V.font(V.F_BAL, 120), fill=VERDE_N, anchor="mm")
        paste_rot(c, tag, 540, 640, kt * (1 + .015 * math.sin(T * 5)), -4 + 2 * math.sin(T * 1.5))
    if T >= TDOCE:
        d = ImageDraw.Draw(c)
        for i in range(12):
            on = T >= TDOCE + i * .07; x = 150 + (i % 6) * 156; y = 1020 + (i // 6) * 140
            V.estrella(c, x, y, 50 if on else 34, ORO if on else (120, 120, 150), 8 * math.sin(T * 2 + i))
        kn = pop(T, WW("S03", "noches") - .1, .25)
        if kn > 0: rotulo(c, "12 NOCHES HASTA NAVIDAD", 540, 880, 54, ORO, OL, 2, k=kn)
    return c

def corazon(d, cx, cy, r, col, ol=None):
    d.ellipse((cx - r, cy - r * .8, cx, cy + r * .2), fill=col); d.ellipse((cx, cy - r * .8, cx + r, cy + r * .2), fill=col)
    d.polygon([(cx - r * .97, cy - r * .15), (cx + r * .97, cy - r * .15), (cx, cy + r)], fill=col)

def heart_pts(cx, cy, r, n=120):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n; x = 16 * math.sin(t) ** 3; y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * r / 16, cy - y * r / 16))
    return pts

def heart_img(r, col):
    Q = 2; S_ = int(r * 2.6 * Q); im = Image.new("RGBA", (S_, S_), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c0 = S_ / 2
    d.polygon(heart_pts(c0, c0 + 6 * Q, (r + 12) * Q), fill=OL); d.polygon(heart_pts(c0, c0, r * Q), fill=col)
    if False: d.ellipse((c0 - r * .62 * Q, c0 - r * .55 * Q, c0 - r * .3 * Q, c0 - r * .25 * Q), fill=(255, 255, 255, 170))
    return im.resize((S_ // Q, S_ // Q), Image.LANCZOS)
_HG = heart_img(150, (254, 44, 85)); _HW = heart_img(150, (235, 235, 240))


T4 = S("S04") - .12; TMG = WW("S04", "me") - .1; TCOM = WW("S04", "comentarios") - .12
def sc_like(T):
    """«Dale me gusta…»: corazón gris que se vuelve rojo y explota en corazones, sobre la noche con nieve."""
    c = V._ventana().copy(); V.oscurecer(c, NOCHE, 150); nieve(c, T); on = T >= TMG + .15
    k = pop(T, T4, .35) * (1 + (.08 * math.exp(-(T - TMG - .15) * 6) * math.cos((T - TMG) * 25) if on else .02 * math.sin(T * 6)))
    if not on:
        dd = ImageDraw.Draw(c); u = ((T - T4) % .9) / .9; rr = 300 + 160 * u
        dd.ellipse((W / 2 - rr, 860 - rr, W / 2 + rr, 860 + rr), outline=ORO + (int(255 * (1 - u)),), width=10)
    paste_rot(c, _HG if on else _HW, W / 2, 860, k * 1.8, 0)
    if on:
        r = random.Random(5); d = ImageDraw.Draw(c); u = T - TMG - .15
        for i in range(16):
            a = r.uniform(0, 2 * math.pi); sp = r.uniform(.6, 1.2); v = min(1.0, u * 1.6 * sp)
            x, y = W / 2 + math.cos(a) * 480 * v, 860 + math.sin(a) * 520 * v - 120 * u; s = 34 * (1 - min(1, u / 2.2))
            if s > 2: corazon(d, x, y, s, ((254, 44, 85), ROSA, (255, 150, 180))[i % 3])
    kk = pop(T, TMG, .25)
    if kk > 0: rotulo(c, "DALE ME GUSTA", W / 2, 330, 80, ROJO_N, CREMA, -3, k=kk)
    return c

def sc_cuenta(T):
    """«…y cuéntame en los comentarios qué le pedías tú a Santa.»: Mateo tímido junto al árbol; burbuja de comentario escribiéndose."""
    c = sala("timido", 540, 980, 1.15 + .05 * u_(T, TCOM, 2), T, "S04"); V.motas(c, T)
    kc = pop(T, TCOM, .3)
    if kc > 0:
        d = ImageDraw.Draw(c); w, h = 900 * kc, 170 * kc; x, y = 540, 340
        d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), int(44 * kc), fill=CREMA, outline=OL, width=7)
        d.polygon([(x - w * .2, y + h / 2 - 3), (x, y + h / 2 - 3), (x - w * .28, y + h / 2 + 50 * kc)], fill=CREMA, outline=OL)
        corazon(d, x - w / 2 + 70 * kc, y, 30 * kc, ROJO_N)
        d.text((x - w / 2 + 125 * kc, y), "Yo le pedía…", font=V.font(V.F_BAL, int(56 * kc)), fill=OL, anchor="lm")
        for i in range(3):
            on = int((T - TCOM) * 5) % 3 >= i
            d.ellipse((x + 230 * kc + i * 40 * kc, y - 13 * kc, x + 256 * kc + i * 40 * kc, y + 13 * kc), fill=OL if on else (200, 200, 215))
    kr = pop(T, WW("S04", "santa") - .12, .25)
    if kr > 0: rotulo(c, "¿Y TÚ QUÉ LE PEDÍAS?", 540, 560, 64, ORO, OL, 3, k=kr)
    return c

SCENES = [(0, sc_plan), (T2, sc_solito), (T3, sc_titulo), (T4, sc_like), (TCOM, sc_cuenta)]
IMPACTS = [TSEC, TSOL, WW("S03", "la") - .1, TMG + .15]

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
    efx = [(sx("brillo"), TSEC, -12), (sx("brillo"), TSOL, -12), (sx("brillo"), WW("S03", "la") - .1, -10)]
    efx += [(sx("brillo"), TDOCE + i * .28, -18) for i in range(3)]
    efx += [(sx("brillo"), TMG + .15, -8), (sx("teclea"), TCOM + .1, -13)]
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
    else: video(os.path.join(HERE, "story_carta_de_mateo_nueva_serie.mp4"))
