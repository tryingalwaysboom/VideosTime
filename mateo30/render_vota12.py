"""Story: la votación del Día 12 está muy pareja → ir a votar y dejar comentario.
Uso: python3 render_vota12.py still 1 5 | info | video"""
import os, sys, math, json, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render_d1 as D                       # utilidades de dibujo de la temporada
import importlib.util
from PIL import Image, ImageDraw, ImageFilter

os.environ["GUION"] = "guion_dvota12"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dvota12")
_spec = importlib.util.spec_from_file_location("R2", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
R.LAY = D.R.LAY
R.GAP.clear(); R.GAP.update({"V02": .3, "V03": .3, "V04": .3})
R.TL, R.TOTAL = R.timeline()
R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}; R.TOTAL = R.TL["V04"][1] + .1     # corte en seco
TL, TOTAL, S, E, WT = R.TL, R.TOTAL, R.S, R.E, R.WT
# subtítulos con el estilo de la temporada pero con los tiempos de esta story
D.LINEAS = R.LINEAS; _R = D.R; D.R = R; D.CH = D.chunks(); D.R = _R
CH = D.CH
W, H, FPS = D.W, D.H, D.FPS
ease, clamp, back, font = D.ease, D.clamp, D.back, D.font
pop, u_, pizarra, tiza, rotulo, lapiz_rojo, paste_rot, sombra = D.pop, D.u_, D.pizarra, D.tiza, D.rotulo, D.lapiz_rojo, D.paste_rot, D.sombra
OL, AMA, ROJO, CREMA, AZUL, TIZA, PIZ2 = D.OL, D.AMA, D.ROJO, D.CREMA, D.AZUL, D.TIZA, D.PIZ2
ROSA = (232, 85, 109)
TMP = os.path.join(HERE, "tmp_vota12"); os.makedirs(TMP, exist_ok=True)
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

ENC = Image.open(os.path.join(HERE, "story", "encuesta_dia12.jpg")).convert("RGBA")       # captura real de la encuesta
PORTADA = Image.open(os.path.join(HERE, "portada_mateo_dia12_9x16.jpg")).convert("RGBA")
OPC = [(192, 232, 1043, 375), (192, 400, 1043, 543)]      # cajas de las dos opciones en la captura

def encuesta(c, T, cx, cy, w, k=1.0, rot=0.0, aro=-1, aro_k=0.0):
    """Pega la captura real de la encuesta; opcional: aro amarillo latiendo sobre una opción (0, 1) o ambas (2)."""
    if k <= 0: return
    s = w / ENC.width; im = ENC.resize((w, int(ENC.height * s)), Image.BILINEAR)
    fr = Image.new("RGBA", (im.width + 24, im.height + 24), (0, 0, 0, 0))
    ImageDraw.Draw(fr).rounded_rectangle((0, 0, fr.width - 1, fr.height - 1), 30, fill=(255, 255, 255, 255), outline=OL + (255,), width=6)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 26, fill=255); fr.paste(im, (12, 12), m)
    if aro >= 0 and aro_k > 0:
        d = ImageDraw.Draw(fr); g = 6 + 6 * (.5 + .5 * math.sin(T * 10))
        for j in ((0, 1) if aro == 2 else (aro,)):
            x0, y0, x1, y1 = [v * s + 12 for v in OPC[j]]
            d.rounded_rectangle((x0 - g, y0 - g, x1 + g, y1 + g), 40, outline=AMA + (int(255 * aro_k),), width=10)
    sombra(c, (cx - fr.width / 2 * k, cy - fr.height / 2 * k, cx + fr.width / 2 * k, cy + fr.height / 2 * k), 30, 110, 18)
    paste_rot(c, fr, cx, cy, k, rot)

def balanza(c, x, y, T, k=1.0):
    """Balanza que oscila de un lado a otro: está casi empatado."""
    if k <= 0: return
    a = math.radians(9 * math.sin(T * 3.2)); d = ImageDraw.Draw(c); L = 230 * k
    d.polygon([(x - 50 * k, y + 170 * k), (x + 50 * k, y + 170 * k), (x, y)], fill=(150, 110, 60), outline=OL)
    x1, y1 = x - L * math.cos(a), y - L * math.sin(a); x2, y2 = x + L * math.cos(a), y + L * math.sin(a)
    d.line((x1, y1, x2, y2), fill=OL, width=int(14 * k))
    for (px, py, txt, col) in ((x1, y1, "EL PLAZO", AZUL), (x2, y2, "NO IMPORTA", ROJO)):
        d.line((px, py, px, py + 80 * k), fill=OL, width=6)
        d.pieslice((px - 110 * k, py + 20 * k, px + 110 * k, py + 160 * k), 0, 180, fill=col, outline=OL, width=6)
        d.text((px, py + 220 * k), txt, font=font(D.F_ANTON, int(52 * k)), fill=CREMA, anchor="mm", stroke_width=5, stroke_fill=OL)
    d.ellipse((x - 18 * k, y - 18 * k, x + 18 * k, y + 18 * k), fill=AMA, outline=OL, width=5)

def sc_empate(T):
    """'¡Mami! ¡Está casi empatado!': la encuesta real en grande, Mateo emocionado debajo."""
    c = pizarra()
    mateo(c, "susto" if T < .6 else "feliz", W / 2, 1080, 1.0, T, "V01")
    encuesta(c, T, W / 2, 430 + 6 * math.sin(T * 3), 940, pop(T, 0, .3), -2, 2, 1.0)
    te = WT("V01", "empatado!") - .2
    if T >= te: tiza(c, "¡CASI EMPATE!", W / 2, 150, int(100 * pop(T, te, .3)), AMA, -3, f=D.F_ANTON, borde=True)
    return zoomcam(c, T, 0, 1.0, 1.06, 2.5, W / 2, 800)

def sc_dia12(T):
    """'En el día 12, Mateo te pregunta cuántos días le quedan…': la portada del Día 12; luego la balanza."""
    t0 = S("V02") - .15; c = pizarra(); tv = WT("V02", "votación") - .2
    if T < tv:
        k = pop(T, t0 + .05, .35); fr = tarjeta(PORTADA, 560, AMA)
        sombra(c, (W / 2 - 290, 860 - 510, W / 2 + 290, 860 + 510), 20, 110, 18); paste_rot(c, fr, W / 2, 860, k, 3 * k)
        rotulo(c, "DÍA 12", W / 2, 250, 84, ROJO, CREMA, -3, k=pop(T, t0 + .1, .3))
        return zoomcam(c, T, t0, 1.0, 1.08, 3.5, W / 2, 860)
    balanza(c, W / 2, 620, T, pop(T, tv, .35))
    rotulo(c, "¡MUY PAREJA!", W / 2, 1150, 80, AMA, OL, 3, k=pop(T, WT("V02", "pareja.") - .25, .3))
    rotulo(c, "LA VOTACIÓN", W / 2, 260, 70, CREMA, OL, -3, k=pop(T, tv, .3))
    return zoomcam(c, T, tv, 1.0, 1.06, 2.5)

def sc_tu(T):
    """'¿Tú qué me dirías? ¡Vota… y cuéntame por qué en los comentarios!'"""
    t0 = S("V03") - .15; c = pizarra(); tc = WT("V03", "comentarios!") - .3
    mateo(c, "timido" if T < WT("V03", "Vota…") - .1 else "feliz", W / 2, 1060, 1.0, T, "V03")
    if T < tc:
        encuesta(c, T, W / 2, 420 + 5 * math.sin(T * 3), 880, pop(T, t0 + .05, .3), 2, 2, pop(T, WT("V03", "Vota…") - .2, .3))
        if T >= WT("V03", "Vota…") - .2: rotulo(c, "¡VOTA!", W / 2, 150, 80, AMA, OL, -3, k=pop(T, WT("V03", "Vota…") - .2, .3))
    else:
        rotulo(c, "¡CUÉNTAME POR QUÉ!", W / 2, 200, 66, ROJO, CREMA, -2, k=pop(T, tc, .3))
        for i, (x, y) in enumerate(((250, 480), (830, 560))):
            burbuja(c, x, y - 8 * math.sin(T * 4 + i), .9, pop(T, tc + i * .1, .3))
    return zoomcam(c, T, t0, 1.0, 1.06, 3.5, W / 2, 800)

def sc_decide(T):
    """'Tu voto decide lo que pasa en el próximo video.': la encuesta con flecha y corazones."""
    t0 = S("V04") - .15; c = pizarra()
    encuesta(c, T, W / 2, 760, 980, pop(T, t0, .3), 0, 2, 1.0)
    flecha(c, W / 2, 470, T, pop(T, t0 + .1, .3))
    rotulo(c, "TU VOTO DECIDE", W / 2, 250, 76, AMA, OL, -3, k=pop(T, WT("V04", "decide") - .25, .3))
    dd = ImageDraw.Draw(c)
    for i, (x, y) in enumerate(((180, 1150), (900, 1130), (540, 1210))):
        kk = pop(T, WT("V04", "próximo") - .2 + i * .08, .3)
        if kk > 0: corazon(dd, x, y - 10 * math.sin(T * 5 + i), int(42 * kk), ROSA)
    return zoomcam(c, T, t0, 1.0, 1.06, 3.0, W / 2, 760)

SCENES = [(0, sc_empate), (S("V02") - .15, sc_dia12), (WT("V02", "votación") - .2, sc_dia12), (S("V03") - .15, sc_tu),
          (WT("V03", "comentarios!") - .3, sc_tu), (S("V04") - .15, sc_decide)]
IMPACTS = [WT("V01", "empatado!") - .2, WT("V04", "decide") - .25]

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
    efx = [(sx("teclea"), .05, -12), (sx("brillo"), WT("V01", "empatado!") - .2, -8), (sx("resultado"), S("V02"), -12),
           (sx("reloj"), WT("V02", "votación") - .2, -16), (sx("brillo"), WT("V03", "Vota…") - .2, -8),
           (sx("teclea"), WT("V03", "comentarios!") - .2, -12), (sx("brillo"), WT("V04", "decide") - .25, -8), (sx("musica"), 0, -17)]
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
    else: video(os.path.join(HERE, "story_mateo_dia12_vota.mp4"))
