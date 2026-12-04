"""Story: que no se olviden de votar la encuesta («¿Qué haces y por qué?»). Mateo nervioso ante la decisión,
la encuesta real con cada opción iluminándose, y pide votar y decir por qué. Uso: python3 render_storyc4.py still 1 5 | info | video"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_d101 as V                      # mundo visual de la serie de Navidad (sala, ventana, luces, motas)
import importlib.util
from PIL import Image, ImageDraw

os.environ["GUION"] = "guion_dstoryc4"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dstoryc4")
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
TMP = os.path.join(HERE, "tmp_storyc4"); os.makedirs(TMP, exist_ok=True)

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


PERF = Image.open(os.path.join(HERE, "story", "perfil_mateo_608.jpg")).convert("RGBA")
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



ENC = Image.open(os.path.join(HERE, "story", "encuesta_carta1.jpg")).convert("RGBA")
OPA, OPB = (193, 187, 1043, 329), (193, 355, 1043, 497)        # cajas de las opciones en la captura
def tarjeta_encuesta(w, activa=None, toque=0.0):
    """La encuesta real en una tarjeta blanca; la opción no activa se apaga y la activa lleva borde dorado."""
    k = w / ENC.width; im = ENC.resize((w, int(ENC.height * k)), Image.LANCZOS)
    if activa is not None:
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        apaga = OPB if activa == "A" else OPA; on = OPA if activa == "A" else OPB
        d.rounded_rectangle([v * k for v in apaga], int(40 * k), fill=(20, 20, 40, 120))
        g = 6 + 10 * toque
        d.rounded_rectangle((on[0] * k - g, on[1] * k - g, on[2] * k + g, on[3] * k + g), int(48 * k), outline=ORO + (255,), width=10)
        im.alpha_composite(ov)
    fr = Image.new("RGBA", (im.width + 40, im.height + 40), (0, 0, 0, 0)); ImageDraw.Draw(fr).rounded_rectangle((0, 0, fr.width - 1, fr.height - 1), 40, fill=(255, 255, 255), outline=OL, width=8)
    fr.alpha_composite(im, (20, 20)); return fr

TDEC = WW("S01", "decidir") - .12; TSOLO = WW("S01", "solo") - .12
def sc_decidir(T):
    """«Tengo que decidir algo… ¡y no puedo solo!»: Mateo nervioso entre dos sobres cerrados con ? que flotan."""
    c = sala("susto", 540, 1000, 1.05 + .05 * u_(T, 0, 3), T, "S01"); V.motas(c, T)
    for i, (x, lado) in enumerate(((200, -1), (880, 1))):
        k = pop(T, TDEC + i * .15, .3)
        if k > 0:
            sobre_santa(c, x, 700 + 18 * math.sin(T * 3 + i * 2), .5 * k, 10 * lado, T, .6)
            V.tiza(c, "?", x, 560 + 10 * math.sin(T * 4 + i), 120 * k, ORO, 8 * lado, f=V.F_BAL, stroke=4, borde=True)
    kr = pop(T, TSOLO, .25)
    if kr > 0: rotulo(c, "«¡NO PUEDO SOLO!»", 540, 330, 92, ORO, OL, -4, k=kr)
    return c

T2 = S("S02") - .12; TVOTO = WW("S02", "voto") - .12; TA = WW("S02", "ayudas") - .12; TB = WW("S02", "o") - .08
def sc_voto(T):
    """«Mateo necesita tu voto. ¿Le ayudas con las letras… o que la haga solo?»: la encuesta real; cada opción se ilumina al decirla."""
    c = V._ventana().copy(); V.oscurecer(c, NOCHE, 140); nieve(c, T)
    act = None if T < TA else ("A" if T < TB else "B")
    t0 = TA if act == "A" else TB
    card = tarjeta_encuesta(900, act, abs(math.sin((T - t0) * 6)) if act else 0)
    paste_rot(c, card, 540, 860 + 10 * math.sin(T * 2), pop(T, T2, .35), -1.5)
    kr = pop(T, TVOTO, .25)
    if kr > 0: rotulo(c, "¡NECESITA TU VOTO!", 540, 330, 82, ROJO_N, CREMA, -3, k=kr * (1 + .03 * math.sin(T * 8)))
    return c

T3 = S("S03") - .12; TPQ = WW("S03", "qué") - .15
def sc_vota(T):
    """«Vota en los comentarios… y dime por qué. ¡Te leo!»: la encuesta con aro dorado que invita a tocar; burbuja «Porque…» escribiéndose; Mateo feliz."""
    c = sala(None, 0, 0, 1, T, blur=10); V.oscurecer(c, NOCHE, 70); nieve(c, T, 25, 6)
    paste_rot(c, tarjeta_encuesta(780), 500, 700, pop(T, T3, .3), -2)
    u = ((T - T3) % .9) / .9; dd = ImageDraw.Draw(c); g = 10 + 40 * u
    dd.rounded_rectangle((150 - g, 560 - g, 860 + g, 860 + g), int(50 + g), outline=ORO + (int(255 * (1 - u)),), width=9)
    hab = talk("S03", T); V.put(c, "nav_feliz_hab" if hab else "nav_feliz", 850, 1120 + 498 * .55, .55)
    if hab: V.mouth(c, 850, 1120 + 150 * .55, T, True, int(26 * .55))
    kc = pop(T, TPQ, .3)
    if kc > 0:
        d = ImageDraw.Draw(c); w, h = 560 * kc, 130 * kc; x, y = 400, 1100
        d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), int(36 * kc), fill=CREMA, outline=OL, width=7)
        d.text((x - w / 2 + 40 * kc, y), "Porque…", font=V.font(V.F_BAL, int(52 * kc)), fill=OL, anchor="lm")
        for i in range(3):
            on = int((T - TPQ) * 5) % 3 >= i
            d.ellipse((x + 90 * kc + i * 38 * kc, y - 12 * kc, x + 114 * kc + i * 38 * kc, y + 12 * kc), fill=OL if on else (200, 200, 215))
    kr = pop(T, T3 + .05, .25)
    if kr > 0: rotulo(c, "¡VOTA AQUÍ!", 540, 300, 104, ROJO_N, CREMA, -4, k=kr)
    kl = pop(T, WW("S03", "leo") - .12, .25)
    if kl > 0: rotulo(c, "¡TE LEO!", 300, 1240, 70, ORO, OL, 3, k=kl)
    return c

SCENES = [(0, sc_decidir), (T2, sc_voto), (T3, sc_vota)]
IMPACTS = [TSOLO, TA, TB]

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
    efx = [(sx("brillo"), TDEC, -13), (sx("brillo"), TSOLO, -11), (sx("brillo"), TA, -11), (sx("brillo"), TB, -11),
           (sx("teclea"), TPQ + .1, -14), (sx("brillo"), WW("S03", "leo") - .12, -11)]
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
    else: video(os.path.join(HERE, "story_mateo_vota_encuesta.mp4"))
