"""Mateo · «2026… 6 7!!!» — 7 s para la campaña «Six Seven» de TikTok (v2: Mateo animado haciendo el gesto 6-7).
Música: /tmp/s67/song.mp3, tramo 16,04–23,04 s. Rejilla medida: negra = 0,3747 s, golpes fuertes cada 2 negras.
Uso: python3 render_67.py still t1 t2 … | video"""
import os, sys, math, subprocess
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__))
from PIL import Image, ImageDraw, ImageFont
import numpy as np, cairocffi as cairo
W, H, FPS = 1080, 1920, 30
def clamp(u): return max(0., min(1., u))
def ease(u): u = clamp(u); return 1 - (1 - u) ** 3
MF = os.path.join(HERE, "..", "mateo-pov", "fonts")
F_BAL = os.path.join(MF, "Baloo2-ExtraBold.ttf"); F_ANTON = os.path.join(MF, "Anton-Regular.ttf")
OL = (29, 22, 48)
TOTAL = 7.0; A0 = 16.04; BT = .3747
def beat(T): return T / BT
def F(p, s): return ImageFont.truetype(p, int(s))
def rgb(c, a=1): return (c[0] / 255, c[1] / 255, c[2] / 255, a)

# ------------------------------------------------------------ cabeza (recorte de la capa de Navidad)
@lru_cache(None)
def cabeza(kind, s):
    im = Image.open(os.path.join(HERE, "layers", kind + ".png")).convert("RGBA").crop((300, 250, 1300, 1435))
    return im.resize((int(im.width * s / 2), int(im.height * s / 2)), Image.LANCZOS)   # base del cuello = borde inferior

# ------------------------------------------------------------ cuerpo con cairo (sin contornos negros)
ROJO_J, ROJO_S = (204, 42, 52), (160, 28, 40)
PIEL, PIEL_S, PIEL_L = (243, 194, 155), (214, 158, 120), (252, 218, 190)
VERDE = (40, 140, 80)

def mano_palma(cx, x, y, k, lado):
    """Mano con la palma hacia arriba vista de frente (gesto 6-7). Palma = pentágono irregular achatado (escorzo)
    con eminencia tenar del lado del pulgar; 4 dedos hacia la cámara (el medio el más largo, meñique el más corto);
    pulgar que nace bajo, junto a la muñeca, hacia fuera a ~40º, en dos falanges."""
    P = [(-70, -8), (-40, -34), (40, -36), (78, -4), (56, 30), (-56, 30)]
    P = [(x + lado * px * k, y + py * k) for px, py in P]
    for col, d in ((PIEL_S, 7), (PIEL, 0)):
        cx.set_source_rgba(*rgb(col)); cx.move_to(P[0][0], P[0][1] + d * k)
        for px, py in P[1:]: cx.line_to(px, py + d * k)
        cx.close_path(); cx.fill()
    cx.set_line_cap(cairo.LINE_CAP_ROUND); cx.set_line_join(cairo.LINE_JOIN_ROUND)
    for dx, L in zip((44, 14, -16, -44), (40, 48, 42, 30)):       # índice (lado del pulgar) → meñique
        fx = x + lado * dx * k; fy = y + 20 * k; ex = fx + lado * dx * .1 * k; ey = fy + L * k
        cx.set_source_rgba(*rgb(PIEL_S)); cx.set_line_width(28 * k); cx.move_to(fx, fy); cx.line_to(ex, ey + 3 * k); cx.stroke()
        cx.set_source_rgba(*rgb(PIEL)); cx.set_line_width(24 * k); cx.move_to(fx, fy); cx.line_to(ex, ey); cx.stroke()
        cx.set_source_rgba(*rgb(PIEL_L, .9)); cx.arc(ex, ey - 3 * k, 6 * k, 0, 2 * math.pi); cx.fill()
    bx, by = x + lado * 64 * k, y + 2 * k
    j1 = (bx + lado * 30 * k, by - 22 * k); j2 = (j1[0] + lado * 16 * k, j1[1] - 28 * k)
    for col, w in ((PIEL_S, 31), (PIEL, 26)):
        cx.set_source_rgba(*rgb(col)); cx.set_line_width(w * k); cx.move_to(bx, by); cx.line_to(*j1); cx.line_to(*j2); cx.stroke()
    cx.set_source_rgba(*rgb(PIEL_S, .45)); cx.save(); cx.translate(x, y - 6 * k); cx.scale(1, .42); cx.arc(0, 0, 34 * k, 0, 2 * math.pi); cx.restore(); cx.fill()

def brazo(cx, sh, el, wr, s):
    cx.set_line_cap(cairo.LINE_CAP_ROUND); cx.set_line_join(cairo.LINE_JOIN_ROUND)
    for col, w in ((ROJO_S, 112), (ROJO_J, 100)):
        cx.set_source_rgba(*rgb(col)); cx.set_line_width(w * s); cx.move_to(*sh); cx.line_to(*el); cx.line_to(*wr); cx.stroke()
    ux, uy = wr[0] - el[0], wr[1] - el[1]; L = math.hypot(ux, uy) or 1; ux, uy = ux / L, uy / L
    mx, my = (el[0] + wr[0]) / 2, (el[1] + wr[1]) / 2
    cx.set_source_rgba(.98, .97, .93, 1); cx.set_line_width(104 * s); cx.set_line_cap(cairo.LINE_CAP_BUTT)
    cx.move_to(wr[0] - ux * 30 * s, wr[1] - uy * 30 * s); cx.line_to(wr[0], wr[1]); cx.stroke()

def torso(cx, nx, ny, s, sq):
    hw, hh = 250 * s * (1 + .05 * sq), 820 * s
    for col, e in ((ROJO_S, 8), (ROJO_J, 0)):
        cx.set_source_rgba(*rgb(col)); cx.move_to(nx - 172 * s, ny + 16 * s + e)
        cx.curve_to(nx - hw - e, ny + 40 * s, nx - hw - e, ny + 200 * s, nx - hw - e + 4 * s, ny + hh)
        cx.line_to(nx + hw + e - 4 * s, ny + hh); cx.curve_to(nx + hw + e, ny + 200 * s, nx + hw + e, ny + 40 * s, nx + 172 * s, ny + 16 * s + e); cx.close_path(); cx.fill()
    by = ny + 300 * s
    cx.set_source_rgba(.98, .97, .93, 1); cx.rectangle(nx - hw + 2 * s, by, 2 * hw - 4 * s, 92 * s); cx.fill()
    cx.set_source_rgba(*rgb(VERDE)); cx.rectangle(nx - hw + 2 * s, by + 6 * s, 2 * hw - 4 * s, 9 * s); cx.fill(); cx.rectangle(nx - hw + 2 * s, by + 77 * s, 2 * hw - 4 * s, 9 * s); cx.fill()
    cx.set_source_rgba(*rgb(ROJO_J)); n = 9
    for i in range(n):
        x = nx - hw + 30 * s + i * (2 * hw - 60 * s) / (n - 1); y = by + 46 * s
        cx.move_to(x, y - 22 * s); cx.line_to(x + 18 * s, y); cx.line_to(x, y + 22 * s); cx.line_to(x - 18 * s, y); cx.close_path(); cx.fill()

def cuello(nx, ny, s):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cx = cairo.Context(surf)
    for lado in (-1, 1):
        for col, dy, r in (((222, 216, 206), 40, 80), ((252, 250, 244), 34, 74)):
            cx.set_source_rgba(*rgb(col)); cx.save(); cx.translate(nx + lado * 62 * s, ny + dy * s); cx.scale(1, .6); cx.arc(0, 0, r * s, 0, 2 * math.pi); cx.restore(); cx.fill()
    a = np.ndarray((H, W, 4), np.uint8, surf.get_data()).astype(np.float32); al = a[..., 3:4]
    rgbv = np.where(al > 0, a[..., :3] * 255. / np.maximum(al, 1), 0)
    return Image.fromarray(np.dstack([rgbv[..., 2], rgbv[..., 1], rgbv[..., 0], a[..., 3]]).clip(0, 255).astype(np.uint8), "RGBA")

def fondo(cx, col1, col2, T, cx0=540, cy0=900):
    cx.set_source_rgba(*rgb(col1)); cx.paint(); cx.set_source_rgba(*rgb(col2)); r = 2600; ph = T * .5
    for i in range(18):
        a0 = ph + i * 2 * math.pi / 18; cx.move_to(cx0, cy0); cx.line_to(cx0 + r * math.cos(a0), cy0 + r * math.sin(a0)); cx.line_to(cx0 + r * math.cos(a0 + math.pi / 18), cy0 + r * math.sin(a0 + math.pi / 18)); cx.close_path(); cx.fill()

def surf_to_pil(surf):
    a = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    return Image.fromarray(a[..., [2, 1, 0, 3]].copy(), "RGBA")      # el fondo es opaco: no hace falta des-premultiplicar

# ------------------------------------------------------------ números
@lru_cache(None)
def numero_img(txt, size, col):
    f = F(F_BAL, size); sw = int(size * .06); d0 = ImageDraw.Draw(Image.new("L", (1, 1))); b = d0.textbbox((0, 0), txt, font=f, stroke_width=sw)
    im = Image.new("RGBA", (b[2] - b[0] + 60, b[3] - b[1] + 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((30 - b[0], 30 - b[1] + int(size * .07)), txt, font=f, fill=OL, stroke_width=sw, stroke_fill=OL)
    d.text((30 - b[0], 30 - b[1]), txt, font=f, fill=col, stroke_width=sw, stroke_fill=OL)
    return im
def num(c, txt, x, y, size, col, k=1.0, rot=0, alpha=1.0):
    if k <= .02 or alpha <= 0: return
    im = numero_img(txt, int(size), col)
    if abs(k - 1) > .01: im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.BILINEAR)
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    c.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))

# ------------------------------------------------------------ coreografía
PAL = [((255, 205, 50), (255, 180, 30)), ((255, 92, 150), (240, 60, 125)), ((70, 190, 240), (40, 160, 225)), ((120, 210, 100), (88, 186, 76)), ((170, 110, 240), (145, 85, 225))]
BLANCO, AMARILLO, ROJO = (255, 255, 255), (255, 236, 90), (255, 92, 92)

def pulso(T):
    """Salta en cada golpe fuerte (negras 4, 6, … 14 y cada negra del final) y cae rápido."""
    b = beat(T)
    if b < 4: k = math.floor(b)
    elif b < 16: k = 4 + math.floor((b - 4) / 2) * 2
    else: k = math.floor(b * 2) / 2
    return math.exp(-(b - k) * BT * 10)

def gesto(b):
    """+1 = mano del 6 arriba, −1 = mano del 7 arriba. Cambia en cada negra; al final en corcheas."""
    if 4 <= b < 14: return math.cos(math.pi * (b - 4))
    if b >= 16: return math.cos(2 * math.pi * (b - 16))
    return 0.

def frame(T):
    b = beat(T); pb = pulso(T)
    sec = 0 if b < 4 else (1 if b < 14 else (2 if b < 16 else 3))
    if sec == 1:
        i = int((b - 4) // 2); s, ny = [(.80, 1250), (.92, 1190), (.84, 1230), (.96, 1170), (.82, 1240)][i % 5]; col1, col2 = PAL[i % 5]
    elif sec == 0: s, ny, (col1, col2) = .76 + .015 * b, 1300, PAL[4]
    elif sec == 2: s, ny, (col1, col2) = .86, 1250, PAL[2]
    else: s, ny, (col1, col2) = .86, 1230, PAL[0]
    s = round(s * (1 + .05 * pb), 2)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cx = cairo.Context(surf)
    fondo(cx, col1, col2, T)
    bounce = abs(math.sin(math.pi * b)); sq = math.exp(-(b % 1) * 6)
    nx = 540 + (12 * math.sin(math.pi * b) if sec != 2 else 0); nyb = ny + 30 * (1 - bounce) * s
    g = gesto(b)
    manos = {}
    for lado in (-1, 1):                                        # lado −1 = mano del 6 (izquierda de pantalla)
        sh = (nx + lado * 196 * s, nyb + 100 * s); el = (nx + lado * 262 * s, nyb + 400 * s)
        if sec == 0: dy = 30 * math.sin(math.pi * b + lado)
        elif sec == 2: dy = -40
        else: dy = (-g if lado < 0 else g) * 150
        wr = (nx + lado * 335 * s, nyb + (340 + dy) * s)
        manos[lado] = (sh, el, wr)
    torso(cx, nx, nyb, s, sq)
    for lado in (-1, 1):
        sh, el, wr = manos[lado]; brazo(cx, sh, el, wr, s); mano_palma(cx, wr[0] + lado * 50 * s, wr[1] + 2 * s, s * 1.2, lado)
    c = surf_to_pil(surf)
    kind = "nav_travieso" if sec == 0 else ("nav_susto" if sec == 2 else "nav_feliz")
    hd = cabeza(kind, s); tilt = -g * 9 if sec in (1, 3) else 4 * math.sin(math.pi * b)
    hw_, hh_ = hd.size; hd = hd.rotate(tilt, resample=Image.BICUBIC, expand=True)
    c.alpha_composite(hd, (int(nx - hd.width / 2), int(nyb + 22 * s - hh_ / 2 - hd.height / 2)))
    c.alpha_composite(cuello(nx, nyb, s))
    L, Rr = manos[-1][2], manos[1][2]
    if sec == 0:                                                # «2026» cifra a cifra, una por negra
        for i, ch in enumerate("2026"):
            if b >= i:
                u = (b - i) * BT / .14; k = 1 + .6 * (1 - ease(u))
                num(c, ch, 240 + i * 200, 640, 270, AMARILLO if ch == "6" else BLANCO, k=k, rot=-6 + 4 * i, alpha=clamp(u * 2))
    elif sec in (1, 3):                                         # el 6 va en la palma izquierda y el 7 en la derecha: balanza
        up6 = (g + 1) / 2
        for ch, (x, y), up, col, lado in (("6", L, up6, BLANCO, -1), ("7", Rr, 1 - up6, AMARILLO, 1)):
            k = .78 + .5 * up + .15 * pb
            base = 330 * min(s, .86); sz = base * k; hw = sz * .3
            xx = nx + lado * max(abs(x + lado * 80 * s - nx), 175 * s + hw)            # nunca encima de la cara
            xx = min(max(xx, 40 + hw), 925 - hw)                                      # zona segura (botones a la derecha)
            yy = min(y - 120 * s - 120 * k, nyb - 40 * s - sz * .3)                  # siempre por encima de los hombros
            num(c, ch, xx, yy, base, col, k=k, rot=-lado * 10 * (2 * up - 1))
        if sec == 3:
            u = (b - 16) * BT / .18
            num(c, "2027", 540, 600, 230, BLANCO, k=1 + .6 * (1 - ease(u)) + .08 * pb, alpha=clamp(u * 2))
    else:                                                       # 2026 → 2027: el 6 sale volando y cae el 7
        num(c, "202", 420, 640, 270, BLANCO)
        u = (b - 14) * BT / .25
        num(c, "6", 790 + 420 * ease(u), 640 + 120 * ease(u), 270, AMARILLO, alpha=clamp(1 - u), rot=-60 * ease(u))
        v = (b - 15) * BT / .14
        if v > 0: num(c, "7", 790, 640 - 420 * (1 - ease(v)), 270, ROJO, k=1 + .25 * (1 - ease(v)), alpha=clamp(v * 3))
    if pb > .35: c.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(45 * (pb - .35)))))
    gancho(c)
    return c.convert("RGB")

def gancho(c):
    f = F(F_ANTON, 92); d = ImageDraw.Draw(c)
    for i, l in enumerate(("LE PREGUNTÉ A MI HIJO", "QUÉ AÑO VIENE…")):
        bb = d.textbbox((540, 0), l, font=f, anchor="mt"); y = 236 + i * 116
        d.rounded_rectangle((bb[0] - 26, y - 10, bb[2] + 26, y + 110), 22, fill=(255, 255, 255))
        d.text((540, y + 2), l, font=f, fill=OL, anchor="mt")

if __name__ == "__main__":
    out = os.path.join(HERE, "tmp_67"); os.makedirs(out, exist_ok=True)
    if sys.argv[1] == "still":
        for t in sys.argv[2:]: frame(float(t)).save(f"{out}/s_{t}.jpg", quality=88)
    else:
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", f"{out}/mudo.mp4"], stdin=subprocess.PIPE)
        for i in range(int(TOTAL * FPS)): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait()
