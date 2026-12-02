"""Story teaser Parte 17: que vayan a verla SIN enseñar nada del episodio; me gusta + comentarios. Antes: story Día 17 («La regla»): arranca con la burla de Bruno (sin «Mami»), Mateo responde escribiendo MATE con la regla,
la mamá pide opinión (hablar con la mamá de Bruno / que no le haga caso) y Mateo pide el comentario.
Reutiliza las escenas reales del Día 17 (render_d17) remapeando su tiempo al de esta story.
Uso: python3 render_story17.py still 1 5 | info | video"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_d17 as V                       # escenas del Día 17 (su propio timeline)
import importlib.util
from PIL import Image, ImageDraw

os.environ["GUION"] = "guion_dstory17c"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dstory17c")
_spec = importlib.util.spec_from_file_location("R2", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
R.LAY = V.R.LAY
R.GAP.clear(); R.GAP.update({"S02": .2, "S03": .25, "S04": .25})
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
TMP = os.path.join(HERE, "tmp_story17c"); os.makedirs(TMP, exist_ok=True)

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


PORT = Image.open(os.path.join(HERE, "portada_mateo_dia17_9x16.jpg")).convert("RGBA")
def tarjeta_port(w):
    im = PORT.resize((w, int(PORT.height * w / PORT.width)), Image.BILINEAR)
    fr = Image.new("RGBA", (im.width + 20, im.height + 20), AMA + (255,)); fr.paste(im, (10, 10)); return fr
_PT = tarjeta_port(380)
from PIL import ImageFilter
def _misterio(w):
    im = PORT.resize((w, int(PORT.height * w / PORT.width)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(26))
    im.alpha_composite(Image.new("RGBA", im.size, (20, 30, 60, 90)))
    d = ImageDraw.Draw(im); d.text((w / 2, im.height / 2), "?", font=V.font(V.F_BAL, int(w * .9)), fill=AMA, anchor="mm", stroke_width=10, stroke_fill=OL)
    fr = Image.new("RGBA", (im.width + 20, im.height + 20), AMA + (255,)); fr.paste(im, (10, 10)); return fr
_PT = _misterio(380); _PB = _misterio(560)

def sc_psst(T):
    """«¡Psst! ¿Ya viste la parte 17?»: Mateo se asoma de lado, en secreto, con la portada real del Día 17."""
    c = V.cocina(30); s = 1.35 + .05 * u_(T, 0, 2.5); dx = 80 * (1 - ease(u_(T, 0, .45)))
    mateo(c, "feliz", 300 - dx, 1000, s, T, "S01")
    k = pop(T, WW("S01", "parte") - .15, .3)
    if k > 0:
        sombra(c, (740 - 200, 1000 - 360, 740 + 200, 1000 + 360), 20, 110, 18)
        paste_rot(c, _PT, 740, 1000 + 8 * math.sin(T * 4), k, 6 * k - 2 * math.sin(T * 2))
    p = 1 + .06 * math.exp(-T * 6) * math.cos(T * 22); rotulo(c, "¡PSST!", 300, 380, 120, AMA, OL, -5, k=p)
    k = pop(T, WW("S01", "parte") - .15, .25)
    if k > 0: rotulo(c, "¿YA VISTE LA PARTE 17?", 600, 520, 60, CREMA, OL, 3, k=k)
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
    if col[0] > 240 and col[1] < 100: d.ellipse((c0 - r * .62 * Q, c0 - r * .55 * Q, c0 - r * .3 * Q, c0 - r * .25 * Q), fill=(255, 255, 255, 170))
    return im.resize((S_ // Q, S_ // Q), Image.LANCZOS)
_HG = heart_img(150, (254, 44, 85)); _HW = heart_img(150, (235, 235, 240))

def mano_tap(c, x, y, T, t0):
    u = (T - t0) % 1.1; dy = -40 * math.sin(min(1, u / .25) * math.pi) if u < .25 else 0
    V.dedo(c, (x, y + dy), T, .55)

T3 = S("S03") - .12; TMG = WW("S03", "me") - .1; TAB = WW("S03", "abrazo") - .1
def sc_like(T):
    """«No te olvides de darle me gusta»: un corazón gigante gris que, al tocarlo, se vuelve rojo y explota en corazones."""
    c = V.pizarra(); on = T >= TMG + .15
    k = pop(T, T3, .35) * (1 + (.08 * math.exp(-(T - TMG - .15) * 6) * math.cos((T - TMG) * 25) if on else .02 * math.sin(T * 6)))
    paste_rot(c, _HG if on else _HW, W / 2, 900, k * 1.8, 0)
    if T < TMG + .15 and T >= T3 + .2:              # aros que invitan a tocar
        dd = ImageDraw.Draw(c); u = ((T - T3) % .9) / .9; rr = 300 + 160 * u
        dd.ellipse((W / 2 - rr, 900 - rr, W / 2 + rr, 900 + rr), outline=AMA + (int(255 * (1 - u)),), width=10)
    if on:
        r = random.Random(5); d = ImageDraw.Draw(c); u = T - TMG - .15
        for i in range(16):
            a = r.uniform(0, 2 * math.pi); sp = r.uniform(.6, 1.2); v = min(1.0, u * 1.6 * sp)
            x, y = W / 2 + math.cos(a) * 480 * v, 900 + math.sin(a) * 520 * v - 120 * u; s = 34 * (1 - min(1, u / 2.2))
            if s > 2: corazon(d, x, y, s, ((254, 44, 85), ROSA, (255, 150, 180))[i % 3])
    kk = pop(T, WW("S03", "olvides") - .1, .25)
    if kk > 0: rotulo(c, "¡NO TE OLVIDES!", W / 2, 300, 86, AMA, OL, -3, k=kk)
    kk = pop(T, TMG, .25)
    if kk > 0: rotulo(c, "DALE ❤ ME GUSTA" if False else "DALE ME GUSTA", W / 2, 430, 70, ROJO, CREMA, 3, k=kk)
    return V.view(c, W / 2, 880, 1.0 + .06 * u_(T, T3, 3))

def sc_abrazo(T):
    """«Es un abrazo para Mateo»: Mateo feliz se abraza solo y le llueven corazones."""
    c = V.cocina(); s = 1.3 + .05 * u_(T, TAB, 2); mateo(c, "feliz", 540, 980 - 12 * abs(math.sin(T * 7)), s, T)
    d = ImageDraw.Draw(c); r = random.Random(9)
    for i in range(12):
        x = r.uniform(120, 960); sp = r.uniform(250, 420); y = 300 + ((T - TAB) * sp + r.uniform(0, 900)) % 1000
        corazon(d, x + 20 * math.sin(T * 3 + i), y, r.uniform(22, 40), ((254, 44, 85), ROSA, (255, 150, 180))[i % 3])
    kk = pop(T, TAB, .25)
    if kk > 0: rotulo(c, "¡UN ABRAZO PARA MATEO!", W / 2, 380, 66, AMA, OL, -3, k=kk)
    return c

T4 = S("S04") - .12; TPRE = WW("S04", "pregunta") - .12; TCOM = WW("S04", "respóndeme") - .12
def sc_pregunta(T):
    """«Y al final te hago una pregunta… ¡respóndeme en los comentarios!»: interrogación gigante y burbuja de comentario escribiéndose."""
    c = V.cocina(); s = 1.2 + .05 * u_(T, T4, 2.5); mateo(c, "feliz", 540, 1040, s, T, "S04")
    k = pop(T, TPRE, .3)
    if k > 0: V.tiza(c, "?", 860, 640, 300 * k * (1 + .05 * math.sin(T * 8)), AMA, 10, f=V.F_BAL, stroke=4, borde=True)
    kc = pop(T, TCOM, .3)
    if kc > 0:
        d = ImageDraw.Draw(c); w, h = 700 * kc, 150 * kc; x, y = 500, 330
        d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), int(40 * kc), fill=CREMA, outline=OL, width=7)
        d.polygon([(x - w * .2, y + h / 2 - 3), (x, y + h / 2 - 3), (x - w * .28, y + h / 2 + 44 * kc)], fill=CREMA, outline=OL)
        corazon(d, x - w / 2 + 70 * kc, y, 30 * kc, ROSA)
        d.text((x - w / 2 + 125 * kc, y), "Tu respuesta", font=V.font(V.F_BAL, int(50 * kc)), fill=OL, anchor="lm")
        for i in range(3):
            on = int((T - TCOM) * 5) % 3 >= i
            d.ellipse((x + 210 * kc + i * 38 * kc, y - 12 * kc, x + 234 * kc + i * 38 * kc, y + 12 * kc), fill=OL if on else (200, 200, 215))
    kr = pop(T, WW("S04", "comentarios") - .1, .25)
    if kr > 0: rotulo(c, "¡RESPÓNDEME!", 300, 560, 78, ROJO, CREMA, -4, k=kr)
    return c

T2 = S("S02") - .12; TPERO = WW("S02", "pero") - .12
def sc_nadie(T):
    """«Pasó algo que nadie se esperaba…»: Mateo con cara de sorpresa y signos de exclamación."""
    c = V.cocina(30); s = 1.3 + .07 * u_(T, T2, 2); mateo(c, "susto", 540, 1000, s, T, "S02")
    for i, (x, y, rot) in enumerate(((210, 760, -14), (870, 720, 12))):
        k = pop(T, WW("S02", "nadie") - .1 + i * .12, .25)
        if k > 0: V.tiza(c, "!", x, y + 10 * math.sin(T * 7 + i), 230 * k, AMA, rot, f=V.F_BAL, stroke=4, borde=True)
    kr = pop(T, WW("S02", "nadie") - .1, .25)
    if kr > 0: rotulo(c, "¡NADIE SE LO ESPERABA!", 540, 380, 70, AMA, OL, -3, k=kr)
    return c

def sc_secreto(T):
    """«¡Pero no te lo puedo contar!»: la portada tapada y un sello rojo de SECRETO."""
    c = V.pizarra(); k = pop(T, TPERO, .3)
    sombra(c, (W / 2 - 290, 880 - 500, W / 2 + 290, 880 + 500), 20, 110, 18)
    paste_rot(c, _PB, W / 2, 880, k * (1 + .012 * math.sin(T * 7)), -3)
    ts = WW("S02", "contar") - .15; ks = clamp((T - ts) / .18)
    if ks > 0:
        z = 1.8 - .8 * ks; st = Image.new("RGBA", (760, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
        d.rounded_rectangle((8, 8, 752, 212), 30, outline=ROJO + (235,), width=16)
        d.text((380, 112), "¡SECRETO!", font=V.font(V.F_BAL, 130), fill=ROJO + (235,), anchor="mm")
        paste_rot(c, st, W / 2, 900, z * .95, -12)
    kr = pop(T, TPERO, .25)
    if kr > 0: rotulo(c, "¡NO TE LO PUEDO CONTAR!", W / 2, 260, 64, CREMA, OL, 3, k=kr)
    return c

SCENES = [(0, sc_psst), (T2, sc_nadie), (TPERO, sc_secreto), (T3, sc_like), (TAB, sc_abrazo), (T4, sc_pregunta)]
IMPACTS = [.05, WW("S02", "contar") - .0, TMG + .15]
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
    efx = [(sx("brillo"), WW("S01", "parte") - .15, -12), (sx("brillo"), WW("S02", "nadie") - .1, -12), (sx("timbre"), WW("S02", "contar"), -12),
           (sx("brillo"), TMG + .15, -8), (sx("brillo"), TAB, -12), (sx("brillo"), TPRE, -12), (sx("teclea"), TCOM + .1, -13), (sx("musica"), 0, -18)]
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
    else: video(os.path.join(HERE, "story_mateo_parte17_teaser.mp4"))
