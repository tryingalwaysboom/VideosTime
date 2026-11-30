"""Story: el Día 13 ya está subido; no te olvides de comentar.
Uso: python3 render_d13aviso.py still 1 5 | info | video"""
import os, sys, math, json, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_d1 as D                       # utilidades de dibujo de la temporada
import importlib.util
from PIL import Image, ImageDraw, ImageFilter

os.environ["GUION"] = "guion_dd13aviso"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dd13aviso")
_spec = importlib.util.spec_from_file_location("R2", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
R.LAY = D.R.LAY
R.GAP.clear(); R.GAP.update({"W02": .3, "W03": .3, "W04": .3})
R.TL, R.TOTAL = R.timeline()
R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}; R.TOTAL = R.TL["W04"][1] + .1     # corte en seco
TL, TOTAL, S, E, WT = R.TL, R.TOTAL, R.S, R.E, R.WT
# subtítulos con el estilo de la temporada pero con los tiempos de esta story
D.LINEAS = R.LINEAS; _R = D.R; D.R = R; D.CH = D.chunks(); D.R = _R
CH = D.CH
W, H, FPS = D.W, D.H, D.FPS
ease, clamp, back, font = D.ease, D.clamp, D.back, D.font
pop, u_, pizarra, tiza, rotulo, lapiz_rojo, paste_rot, sombra = D.pop, D.u_, D.pizarra, D.tiza, D.rotulo, D.lapiz_rojo, D.paste_rot, D.sombra
OL, AMA, ROJO, CREMA, AZUL, TIZA, PIZ2 = D.OL, D.AMA, D.ROJO, D.CREMA, D.AZUL, D.TIZA, D.PIZ2
ROSA = (232, 85, 109)
TMP = os.path.join(HERE, "tmp_d13aviso"); os.makedirs(TMP, exist_ok=True)
def talk(l, T): return S(l) <= T < E(l)

def mateo(c, kind, hx, hy, s, T, lid=None):
    hab = lid is not None and talk(lid, T)
    D.put(c, f"mateo_{kind}_hab" if hab else f"mateo_{kind}", hx, hy + 498 * s, s)
    if hab: D.mouth(c, hx, hy + 150 * s, T, True, int(26 * s))
    elif kind in ("neutral", "timido", "triste", "susto") and (T % 3.7) < .11: D.parpadeo(c, hx, hy, s)

def zoomcam(c, T, t0, z0, z1, d, cx=W / 2, cy=H / 2):
    z = z0 + (z1 - z0) * ease(u_(T, t0, d)); return D.view(c, cx, cy, z) if z > 1.001 else c

# ---------------------------------------------------------------- captura del perfil (real)
PERFIL = os.path.join(HERE, "story", "perfil_escribirconpinti.jpg")
TILE1 = (0, 1060, 357, 1537)          # portada del Día 1 en la captura
TILE_CUAD = (361, 1060, 718, 1537)    # portada del cuaderno de la abuela: se tapa
SEGUIR = (36, 521, 456, 640)          # botón Seguir
_P = {}
def perfil():
    if "p" not in _P:
        im = Image.open(PERFIL).convert("RGBA")
        x0, y0, x1, y1 = TILE_CUAD                     # tapar la portada del cuaderno
        reg = im.crop(TILE_CUAD).filter(ImageFilter.GaussianBlur(28))
        reg.alpha_composite(Image.new("RGBA", reg.size, PIZ2 + (215,)))
        im.paste(reg, (x0, y0))
        _P["p"] = im
    return _P["p"]

def telefono(c, T, sc, cx, cy, foco=None, z=1.0, brillo=0.0):
    """Pantalla de móvil con la captura; foco = punto de la captura que queda en el centro."""
    p = perfil(); pw, ph = p.size
    fx, fy = foco or (pw / 2, ph / 2)
    vw, vh = 820, 1300                                    # ventana visible del móvil
    cw, chh = vw / (sc * z), vh / (sc * z)
    x0 = max(0, min(pw - cw, fx - cw / 2)); y0 = max(0, min(ph - chh, fy - chh / 2))
    win = p.resize((vw, vh), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + chh))
    frame = Image.new("RGBA", (vw + 44, vh + 44), (0, 0, 0, 0)); d = ImageDraw.Draw(frame)
    d.rounded_rectangle((0, 0, vw + 43, vh + 43), 60, fill=(22, 22, 30, 255))
    m = Image.new("L", (vw, vh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, vw - 1, vh - 1), 42, fill=255)
    frame.paste(win, (22, 22), m)
    sombra(c, (cx - frame.width / 2, cy - frame.height / 2, cx + frame.width / 2, cy + frame.height / 2), 60, 120, 20)
    c.alpha_composite(frame, (int(cx - frame.width / 2), int(cy - frame.height / 2)))
    k = vw / cw                                          # captura -> pantalla
    def to_scr(x, y): return cx - vw / 2 + (x - x0) * k, cy - vh / 2 + (y - y0) * k
    if brillo > 0:                                       # marco que late en la portada del Día 1
        a, b = to_scr(TILE1[0], TILE1[1]); a2, b2 = to_scr(TILE1[2], TILE1[3])
        g = 10 + 6 * math.sin(T * 9); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        for i in range(4):
            dl.rounded_rectangle((a - g - i * 7, b - g - i * 7, a2 + g + i * 7, b2 + g + i * 7), 20, outline=AMA + (int(255 * brillo * (1 - i * .23)),), width=9)
        c.alpha_composite(lay)
    return to_scr

def corazon(d, cx, cy, r, col):
    d.ellipse((cx - r, cy - r * .8, cx, cy + r * .2), fill=col); d.ellipse((cx, cy - r * .8, cx + r, cy + r * .2), fill=col)
    d.polygon([(cx - r * .97, cy - r * .15), (cx + r * .97, cy - r * .15), (cx, cy + r)], fill=col)

def chispas(c, T, t0, cx, cy, rad=300, n=14, seed=2):
    if T < t0: return
    r = random.Random(seed); d = ImageDraw.Draw(c); u = T - t0
    for k in range(n):
        a = r.uniform(0, 2 * math.pi); sp = r.uniform(.6, 1.2); v = min(1, u * 2.2 * sp)
        x, y = cx + math.cos(a) * rad * v, cy + math.sin(a) * rad * v; s = 14 * (1 - min(1, u / 1.4))
        if s > 1: d.polygon([(x, y - s * 2), (x + s * .6, y), (x, y + s * 2), (x - s * .6, y)], fill=AMA); d.polygon([(x - s * 2, y), (x, y - s * .6), (x + s * 2, y), (x, y + s * .6)], fill=AMA)

# ================================================================ ESCENAS
GRID = (0, 1060, 1079, 2013)        # cuadrícula de vídeos en la captura (fila 1: Día 1 | cuaderno tapado | Parte 29)
def grid_view(T, t0, dim_old=0.0, glow=0.0):
    """Cuadrícula real del perfil: las portadas de la serie anterior se apagan y la del Día 1 se ilumina."""
    p = perfil().crop(GRID).copy(); pw, ph = p.size
    if dim_old > 0:
        lay = Image.new("RGBA", p.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        for (x0, y0, x1, y1) in ((361, 0, 718, 477), (722, 0, 1079, 477), (0, 481, 357, 953), (361, 481, 718, 953), (722, 481, 1079, 953)):
            dl.rectangle((x0, y0, x1, y1), fill=(10, 14, 30, int(170 * dim_old)))
        p.alpha_composite(lay)
    sc = 1000 / pw; im = p.resize((1000, int(ph * sc)), Image.BILINEAR)
    c = pizarra(); cy = 900
    sombra(c, (40, cy - im.height / 2, 1040, cy + im.height / 2), 30, 110, 18)
    c.alpha_composite(im, (40, int(cy - im.height / 2)))
    to = lambda x, y: (40 + x * sc, cy - im.height / 2 + y * sc)
    if glow > 0:
        a, b = to(0, 0); a2, b2 = to(357, 477)
        g = 10 + 6 * math.sin(T * 9); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        for i in range(4): dl.rounded_rectangle((a - g - i * 7, b - g - i * 7, a2 + g + i * 7, b2 + g + i * 7), 20, outline=AMA + (int(255 * glow * (1 - i * .23)),), width=9)
        c.alpha_composite(lay)
    return c, to

def flecha(c, x, y, T, k=1.0, rot=0):
    """Flecha amarilla que señala hacia abajo y bota."""
    if k <= 0: return
    b = 18 * math.sin(T * 8); s = k
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pts = [(x - 45 * s, y - 170 * s + b), (x + 45 * s, y - 170 * s + b), (x + 45 * s, y - 70 * s + b), (x + 95 * s, y - 70 * s + b), (x, y + b), (x - 95 * s, y - 70 * s + b), (x - 45 * s, y - 70 * s + b)]
    d.polygon(pts, fill=AMA, outline=OL); d.line(pts + [pts[0]], fill=OL, width=8)
    if rot: lay = lay.rotate(rot, center=(x, y), resample=Image.BICUBIC)
    c.alpha_composite(lay)

def burbuja(c, x, y, s, k):
    if k <= 0: return
    w, h = 300 * s * k, 120 * s * k; d = ImageDraw.Draw(c)
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 28 * s, fill=CREMA, outline=OL, width=6)
    d.polygon([(x - w * .25, y + h / 2 - 3), (x - w * .05, y + h / 2 - 3), (x - w * .3, y + h / 2 + 34 * s * k)], fill=CREMA, outline=OL)
    corazon(d, x - w / 2 + 50 * s * k, y, 22 * s * k, ROSA)
    for i in range(2):
        yy = y - h * .18 + i * h * .36; d.rounded_rectangle((x - w / 2 + 92 * s * k, yy - 8 * s, x + w / 2 - (40 + 60 * i) * s * k, yy + 8 * s), 8, fill=(200, 200, 215))

def tarjeta(img, w, borde=CREMA):
    im = img.resize((w, int(img.height * w / img.width)), Image.BILINEAR)
    fr = Image.new("RGBA", (im.width + 20, im.height + 20), borde + (255,)); fr.paste(im, (10, 10)); return fr

PORTADA = Image.open(os.path.join(HERE, "portada_mateo_dia13_9x16.jpg")).convert("RGBA")

def termometro(c, cx, cy, k=1.0, rot=-12):
    """Termómetro con 38,5° (el mismo de la portada del Día 13)."""
    if k <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); OLc = OL + (255,); s = k
    d.rounded_rectangle((cx - 300 * s, cy - 110 * s, cx + 230 * s, cy + 110 * s), int(100 * s), fill=(246, 248, 252, 255), outline=OLc, width=10)
    d.rounded_rectangle((cx + 210 * s, cy - 30 * s, cx + 330 * s, cy + 30 * s), int(28 * s), fill=(190, 196, 214, 255), outline=OLc, width=8)
    d.rounded_rectangle((cx - 250 * s, cy - 72 * s, cx + 70 * s, cy + 72 * s), int(22 * s), fill=(236, 80, 66, 255), outline=OLc, width=8)
    d.text((cx - 90 * s, cy), "38,5°", font=font(D.F_BAL, int(104 * s)), fill=(255, 253, 244, 255), anchor="mm")
    d.ellipse((cx + 100 * s, cy - 40 * s, cx + 180 * s, cy + 40 * s), fill=(63, 127, 208, 255), outline=OLc, width=7)
    c.alpha_composite(lay.rotate(rot, center=(cx, cy), resample=Image.BICUBIC))

def opcion(c, txt, x, y, col, k, rot):
    if k <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); f = font(D.F_ANTON, int(56 * k))
    w = d.textlength(txt, font=f) / 2 + 40 * k
    d.rounded_rectangle((x - w, y - 60 * k, x + w, y + 60 * k), 30, fill=col, outline=OL, width=7)
    d.text((x, y), txt, font=f, fill=CREMA, anchor="mm", stroke_width=4, stroke_fill=OL)
    c.alpha_composite(lay.rotate(rot, center=(x, y), resample=Image.BICUBIC))

def sc_salio(T):
    """'¡Mami! ¡Ya salió el día 13!': la portada del Día 13 entra con fuerza."""
    c = pizarra(); k = pop(T, 0, .35); fr = tarjeta(PORTADA, 600, AMA)
    sombra(c, (W / 2 - 310, 840 - 545, W / 2 + 310, 840 + 545), 20, 110, 18); paste_rot(c, fr, W / 2, 840 + 6 * math.sin(T * 3), k, 3 * k)
    rotulo(c, "¡YA ESTÁ SUBIDO!", W / 2, 180, 76, AMA, OL, -3, k=pop(T, .1, .3))
    chispas(c, T, WT("W01", "13!") - .2, W / 2, 840, 420, 20, 5)
    return zoomcam(c, T, 0, 1.12, 1.0, .6, W / 2, 840)

def sc_fiebre(T):
    """'Mateo tiene fiebre… y aun así quiere practicar.': termómetro 38,5° y luego la crayola."""
    t0 = S("W02") - .15; c = pizarra(); tp = WT("W02", "practicar.") - .3
    mateo(c, "timido", W / 2, 920, 1.2, T)
    termometro(c, 700, 300, .7 * pop(T, WT("W02", "fiebre…") - .25, .3))
    if T >= tp:
        D.put(c, "crayola", 820, 1180, .5, rot=30 + 3 * math.sin(T * 30))
        rotulo(c, "¡QUIERE PRACTICAR!", W / 2, 640, 60, AMA, OL, 3, k=pop(T, tp, .3))
    if T < tp: return zoomcam(c, T, t0, 1.0, 1.06, 2.5, W / 2, 800)
    return zoomcam(c, T, tp, 1.15, 1.2, 2.0, W / 2, 800)

def sc_harias(T):
    """'Solo una letra… ¿tú qué harías?': Mateo débil pidiéndolo y las dos opciones del Día 13."""
    t0 = S("W03") - .15; c = pizarra(); th = WT("W03", "harías?") - .3
    mateo(c, "timido", W / 2, 900, 1.15, T, "W03")
    if T < th:
        tiza(c, "«solo UNA letra»", W / 2, 330, int(90 * pop(T, t0 + .1, .3)), AMA, -3, f=D.F_BAL, borde=True)
    else:
        rotulo(c, "¿TÚ QUÉ HARÍAS?", W / 2, 200, 70, ROJO, CREMA, -2, k=pop(T, th, .3))
        opcion(c, "PRACTICA UN POCO", W / 2, 380, AZUL, pop(T, th + .05, .3), -3)
        opcion(c, "HOY SOLO DESCANSA", W / 2, 540, (120, 90, 170), pop(T, th + .15, .3), 3)
    return zoomcam(c, T, t0, 1.0, 1.06, 3.0, W / 2, 800)

def sc_comenta(T):
    """'Ya está en el perfil. Míralo, y no te olvides de comentar.'"""
    t0 = S("W04") - .15; c = pizarra(); tc = WT("W04", "comentar.") - .35
    fr = tarjeta(PORTADA, 420, AMA); k = pop(T, t0, .3)
    if k > 0:
        sombra(c, (W / 2 - 220, 760 - 385, W / 2 + 220, 760 + 385), 20, 110, 18); paste_rot(c, fr, W / 2, 760, k, -3)
    flecha(c, W / 2, 360, T, pop(T, t0 + .1, .3))
    if T < tc: rotulo(c, "DÍA 13 · YA EN EL PERFIL", W / 2, 150, 56, AMA, OL, -2, k=pop(T, t0, .3))
    if T >= tc:
        rotulo(c, "¡NO TE OLVIDES DE COMENTAR!", W / 2, 150, 50, ROJO, CREMA, -2, k=pop(T, tc, .3))
        for i, (x, y) in enumerate(((200, 560), (880, 700), (210, 1000))):
            burbuja(c, x, y - 8 * math.sin(T * 4 + i), .7, pop(T, tc + i * .1, .3))
    return zoomcam(c, T, t0, 1.0, 1.06, 3.0, W / 2, 760)

SCENES = [(0, sc_salio), (S("W02") - .15, sc_fiebre), (WT("W02", "practicar.") - .3, sc_fiebre), (S("W03") - .15, sc_harias), (S("W04") - .15, sc_comenta)]
IMPACTS = [WT("W01", "13!") - .2, WT("W04", "comentar.") - .35]

TW = .18
def frame(T):
    idx = max(i for i, (t, f) in enumerate(SCENES) if T >= t)
    t0, fn = SCENES[idx]; c = fn(T); u = (T - t0) / TW
    if idx > 0 and u < 1:                   # barrido rápido (nunca fundido a negro)
        e = ease(u); prev = SCENES[idx - 1][1](T); k = int(2 + 20 * math.sin(D.PI_ * u))
        cv = Image.new("RGBA", (W, H), PIZ2 + (255,))
        cv.alpha_composite(D.hblur(prev, k), (int(-W * e), 0)); cv.alpha_composite(D.hblur(c, k), (int(W * (1 - e)), 0)); c = cv
    amp = sum(14 * math.exp(-(T - ti) * 7) for ti in IMPACTS if 0 <= T - ti < .6)
    if amp > .6:
        zz = 1.035; cc = c.resize((int(W * zz), int(H * zz)), Image.BILINEAR)
        ox = (cc.width - W) / 2 + amp * math.sin(T * 95); oy = (cc.height - H) / 2 + amp * math.cos(T * 71)
        c = cc.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
    D.draw_caption(c, T)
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
    efx = [(sx("resultado"), 0, -11), (sx("brillo"), WT("W01", "13!") - .2, -8), (sx("piano"), WT("W02", "fiebre…") - .25, -15),
           (sx("brillo"), WT("W02", "practicar.") - .3, -9), (sx("brillo"), WT("W03", "harías?") - .3, -9),
           (sx("teclea"), WT("W04", "comentar.") - .25, -12), (sx("musica"), 0, -17)]
    efx += [(sx("whoosh"), t - .05, -11) for t, f in SCENES[1:]]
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
    else: video(os.path.join(HERE, "story_mateo_dia13_subido.mp4"))
