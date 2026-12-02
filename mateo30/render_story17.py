"""Story Día 17 («La regla»): arranca con la burla de Bruno (sin «Mami»), Mateo responde escribiendo MATE con la regla,
la mamá pide opinión (hablar con la mamá de Bruno / que no le haga caso) y Mateo pide el comentario.
Reutiliza las escenas reales del Día 17 (render_d17) remapeando su tiempo al de esta story.
Uso: python3 render_story17.py still 1 5 | info | video"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_d17 as V                       # escenas del Día 17 (su propio timeline)
import importlib.util
from PIL import Image, ImageDraw

os.environ["GUION"] = "guion_dstory17"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dstory17")
_spec = importlib.util.spec_from_file_location("R2", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
R.LAY = V.R.LAY
R.GAP.clear(); R.GAP.update({"S02": .15, "S03": .2, "S04": .3, "S05": .25})
R.TL, R.TOTAL = R.timeline()
R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}
R.TOTAL = float(math.ceil(R.TL["S05"][1] + .1))                      # corte en seco, segundos enteros
TL, TOTAL, S, E = R.TL, R.TOTAL, R.S, R.E
# subtítulos con el estilo de la temporada y los tiempos de la story
_LIN, _R = V.LINEAS, V.R
V.LINEAS = R.LINEAS; V.R = R; CH = V.chunks(); V.R = _R; V.LINEAS = _LIN
W, H, FPS = V.W, V.H, V.FPS
ease, clamp, pop, u_, rotulo, paste_rot, sombra = V.ease, V.clamp, V.pop, V.u_, V.rotulo, V.paste_rot, V.sombra
OL, AMA, ROJO, CREMA, PIZ2 = V.OL, V.AMA, V.ROJO, V.CREMA, V.PIZ2
ROSA = (232, 85, 109)
TMP = os.path.join(HERE, "tmp_story17"); os.makedirs(TMP, exist_ok=True)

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

def bruno(c, kind, hx, hy, s, T, lid=None):
    if lid is not None and talk(lid, T): kind = "rie" if int(T * 9) % 2 == 0 else "rie2"
    V.put(c, f"bruno_{kind}", hx, hy + 498 * s * V.BK, s * V.BK)

def sc_bruno(T):
    """«¡Ja! ¡Mateo no sabe ni su nombre!»: Bruno se ríe en la puerta del cole; Mateo, pequeño, encogido."""
    c = V.escuela17(1.5); s = .92 + .05 * u_(T, 0, 2.5)
    bruno(c, "burlon", 600 + 5 * math.sin(T * 9), 660, s, T, "S01"); mateo(c, "timido", 190, 1230, .7, T)
    p = 1 + .05 * math.exp(-T * 6) * math.cos(T * 22); rotulo(c, "«¡JA!", 330, 372, 120, ROJO, CREMA, -4, k=p)
    k = pop(T, WW("S01", "mateo") - .1, .22)
    if k > 0: rotulo(c, "¡NO SABE NI SU NOMBRE!»", 590, 505, 62, CREMA, OL, 3, k=k)
    return c

def sc_ahno(T):
    """«¿Ah, no?»: Mateo, picado, se da la vuelta."""
    c = V.cocina(10); s = 1.3 + .06 * u_(T, T1, 1.5); mateo(c, "enojado", 540, 930, s, T, "S02")
    k = pop(T, T1 + .06, .22)
    if k > 0: rotulo(c, "«¿AH, NO?»", 540, 380, 110, AMA, OL, -3, k=k)
    return c

def sc_mira(T):
    """«¡Mira esto!»: Mateo travieso saca la regla."""
    c = V.cocina(); mateo(c, "feliz", 300, 960, 1.15, T, "S02")
    k = pop(T, TM, .3)
    if k > 0: V.regla17(c, 780, 1050 + 10 * math.sin(T * 5), .95 * k, -60 + 8 * math.sin(T * 3), 820)
    V.chispas(c, 760, 1050, T, TM + .1, 7, 330, 77)
    kr = pop(T, TM + .05, .22)
    if kr > 0: rotulo(c, "«¡MIRA ESTO!»", 540, 380, 104, VERDE, CREMA, 3, k=kr)
    return c
VERDE = V.VERDE_C

T1 = S("S02") - .12
A1 = [(0, 4.80), (E("S01"), V.E("L02") - .05), (T1, V.E("L02"))]                             # Bruno se burla
TM = WW("S02", "mira") - .12
A2 = [(T1, V.S("R07") - .1), (TM, V.E("R07") - .2)]                                             # «¿Ah, no?»: Mateo picado
A3 = [(TM, V.T_REG - .05), (S("S03") - .12, V.E("R08"))]                                        # «¡Mira esto!»: llega la regla
T3 = S("S03") - .12; TLET = WW("S03", "m") - .1; TTOD = WW("S03", "todas") - .1
A4 = [(T3, 37.85), (TLET, 39.7)]                                                                 # «Con una regla…»: escribe tocando el techo
A5 = [(TLET, V.WI("R10", 0) - .1)] + [(WW("S03", ch) - .02, V.WI("R10", i) - .02) for i, ch in enumerate("mate")] + [(TTOD, V.T_TOD10)]
A6 = [(TTOD, V.T_TOD10), (E("S03") + .1, V.T_GRA - .05)]                                        # «¡Todas del mismo tamaño!»
T4 = S("S04") - .15; TY = WW("S04", "y") - .15
A7 = [(TY, V.T_Q), (WW("S04", "hablo") - .05, V.T_A), (WW("S04", "o", 0) - .05, V.T_B), (E("S04"), V.T_C - .15)]
T5 = S("S05") - .12

PORT = Image.open(os.path.join(HERE, "portada_mateo_dia17_9x16.jpg")).convert("RGBA")
def tarjeta_port(w):
    im = PORT.resize((w, int(PORT.height * w / PORT.width)), Image.BILINEAR)
    fr = Image.new("RGBA", (im.width + 20, im.height + 20), AMA + (255,)); fr.paste(im, (10, 10)); return fr
_PT = tarjeta_port(500)

def sc_parte(T):
    """«Eso pasó en la parte 17.»: la portada real del Día 17 entra girando y late."""
    c = V.pizarra(); k = pop(T, T4, .35)
    sombra(c, (W / 2 - 260, 860 - 460, W / 2 + 260, 860 + 460), 20, 110, 18)
    paste_rot(c, _PT, W / 2, 870, k * (1 + .015 * math.sin(T * 7)), 4 * k - 2 * math.sin(T * 2))
    rotulo(c, "¡PARTE 17 YA ESTÁ!", W / 2, 250, 72, ROJO, CREMA, -3, k=pop(T, WW("S04", "parte") - .15, .3))
    V.chispas(c, W / 2, 870, T, WW("S04", "17") - .1, 9, 420, 31)
    return V.view(c, W / 2, 860, 1.0 + .06 * u_(T, T4, 2.5))

def sc_comenta(T):
    """«Dímelo en los comentarios… porfa.»: Mateo tímido pide el comentario; burbujas y corazones."""
    c = V.cocina(); s = 1.25 + .05 * u_(T, T5, 2.5)
    mateo(c, "timido", 540, 980, s, T, "S05")
    d = ImageDraw.Draw(c)
    for i, (x, y, r) in enumerate(((210, 1180, 46), (870, 1120, 52), (260, 1430, 38), (830, 1400, 42))):
        kk = pop(T, WW("S05", "comentarios") - .2 + i * .1, .3)
        if kk > 0: corazon(d, x, y - 14 * math.sin(T * 5 + i), int(r * kk), ROSA)
    k = pop(T, WW("S05", "comentarios") - .2, .3)
    if k > 0:                                           # burbuja de comentario
        w, h = 860 * k, 150 * k; x, y = 540, 290
        d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), int(36 * k), fill=CREMA, outline=OL, width=7)
        d.polygon([(x - w * .2, y + h / 2 - 3), (x, y + h / 2 - 3), (x - w * .28, y + h / 2 + 44 * k)], fill=CREMA, outline=OL)
        d.text((x, y), "¿HABLAR o NO HACER CASO?", font=V.font(V.F_BAL, int(52 * k)), fill=OL, anchor="mm")
    kp = pop(T, WW("S05", "porfa") - .12, .25)
    if kp > 0: rotulo(c, "¡PORFA!", 820, 640, 76, AMA, OL, 6, k=kp)
    return c

SCENES = [(0, sc_bruno),
          (T1, sc_ahno),
          (TM, sc_mira),
          (T3, lambda T: d17(remap(T, A4))),
          (TLET, lambda T: d17(remap(T, A5))),
          (TTOD, lambda T: d17(remap(T, A6))),
          (T4, sc_parte),
          (TY, lambda T: d17(remap(T, A7))),
          (T5, sc_comenta)]
IMPACTS = [.05, TM, TTOD, WW("S04", "17") - .1]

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
    efx = [(sx("risa"), .15, -16), (sx("brillo"), TM, -10), (sx("lapiz"), T3 + .1, -12)]
    efx += [(sx("brillo"), WW("S03", ch) - .02, -12) for ch in "mate"]
    efx += [(sx("resultado"), TTOD, -11), (sx("brillo"), WW("S04", "17") - .1, -10), (sx("brillo"), WW("S04", "hablo") - .05, -12),
            (sx("brillo"), WW("S04", "o", 0) - .05, -12), (sx("brillo"), WW("S05", "comentarios") - .2, -11), (sx("musica"), 0, -18)]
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
    else: video(os.path.join(HERE, "story_mateo_dia17_regla.mp4"))
