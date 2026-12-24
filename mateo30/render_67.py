"""Mateo · «2026… 7!!!» — vídeo de 7 s para la campaña «Six Seven» de TikTok.
Música: s67/song.mp3, tramo 16,0–23,0 s. Golpes medidos en el audio.
Uso: python3 render_67.py still t1 t2 … | video"""
import os, sys, math, random, subprocess
import importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_d236"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_d236")
sys.path.insert(0, HERE)
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py"))
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
R.LAY = os.path.join(HERE, "layers"); R.layer.cache_clear(); R.scaled.cache_clear()
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np, cairocffi as cairo
W, H, FPS = 1080, 1920, 30
put, ease, clamp, back = R.put, R.ease, R.clamp, R.back
MF = os.path.join(HERE, "..", "mateo-pov", "fonts")
F_BAL = os.path.join(MF, "Baloo2-ExtraBold.ttf"); F_ANTON = os.path.join(MF, "Anton-Regular.ttf")
OL = (29, 22, 48); PIEL = (243, 194, 155); PIEL_S = (218, 162, 124); ROJO = (214, 40, 44)
TOTAL = 7.0; A0 = 16.0
HIT = [1.53, 2.29, 3.03, 3.78, 4.54, 5.28, 6.04]; FAST = [6.04, 6.22, 6.41, 6.59, 6.78]
def F(p, s): return ImageFont.truetype(p, int(s))

# ------------------------------------------------------------ trazos de los números (unidad: ancho 1, alto 1.4)
def bez(p0, p1, p2, p3, n=24):
    return [tuple((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t*t*c_ + t**3*d for a, b, c_, d in zip(p0, p1, p2, p3)) for t in [i/n for i in range(n+1)]]
DIG = {
    "2": bez((.1, .38), (.1, -.05), (.95, -.05), (.85, .45)) + bez((.85, .45), (.75, .75), (.3, 1.05), (.08, 1.3))[1:] + [(.5, 1.29), (.95, 1.3)],
    "0": [(.5 + .4*math.sin(a), .7 - .62*math.cos(a)) for a in [i/40*2*math.pi*1.04 for i in range(41)]],
    "6": bez((.82, .12), (.55, -.02), (.12, .25), (.12, .9)) + [(.5 + .36*math.cos(a), .98 + .32*math.sin(a)) for a in [math.pi + i/30*2*math.pi for i in range(31)]][1:],
    "7": [(.06, .12), (.94, .12)] + bez((.94, .12), (.7, .5), (.5, .9), (.42, 1.32))[1:],
}
def _jit(pts, seed, j=.018):
    rnd = random.Random(seed); return [(x + rnd.uniform(-j, j), y + rnd.uniform(-j, j)) for x, y in pts]
def cairo_rgba(w, h, fn):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); cx = cairo.Context(surf); fn(cx)
    a = np.ndarray((h, w, 4), np.uint8, surf.get_data()).copy()
    al = a[..., 3:4].astype(np.float32); rgb = np.where(al > 0, a[..., :3] * 255. / np.maximum(al, 1), 0)
    return Image.fromarray(np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0], a[..., 3]]).clip(0, 255).astype(np.uint8), "RGBA")
def trazo(cx, pts, u, x0, y0, sz, w, col):
    if u <= 0: return None
    n = max(2, int(1 + (len(pts) - 1) * clamp(u))); P = [(x0 + x*sz, y0 + y*sz) for x, y in pts[:n]]
    cx.set_line_cap(cairo.LINE_CAP_ROUND); cx.set_line_join(cairo.LINE_JOIN_ROUND); cx.set_line_width(w)
    cx.set_source_rgb(*[v/255 for v in col]); cx.move_to(*P[0])
    for p in P[1:]: cx.line_to(*p)
    cx.stroke(); return P[-1]

# ------------------------------------------------------------ cuaderno con «2026» / «2027»
NB_W, NB_H = 1500, 1100
def cuaderno(u2=1, u0=1, u2b=1, u6=1, circ=0., tache=0., u7=0., glow6=0.):
    """Hoja rayada con el año escrito a mano. Devuelve (imagen, punta del marcador)."""
    hoja = R.layer("hoja").resize((NB_W, NB_H), Image.LANCZOS)
    tip = [None]
    def fn(cx):
        sz, y0 = 300, 330; xs = [130, 450, 770, 1090]
        for i, (ch, u) in enumerate(zip("2026", (u2, u0, u2b, u6))):
            if ch == "6" and glow6 > 0:
                cx.set_source_rgba(1, .85, .2, .35 * glow6); cx.arc(xs[3] + .5*sz, y0 + .72*sz, 215, 0, 2*math.pi); cx.fill()
            col = OL if not (ch == "6" and tache > 0) else (90, 84, 110)
            p = trazo(cx, _jit(DIG[ch], 7 + i), u, xs[i], y0, sz, 46, col)
            if p and 0 < u < 1: tip[0] = p
        if circ > 0:
            pts = [(xs[3] + .5*sz + 235*math.cos(a), y0 + .72*sz + 300*math.sin(a)) for a in [-1.9 + i/50*2*math.pi*1.1 for i in range(51)]]
            n = max(2, int(51 * clamp(circ))); cx.set_line_width(26); cx.set_line_cap(cairo.LINE_CAP_ROUND); cx.set_source_rgb(*[v/255 for v in ROJO])
            cx.move_to(*pts[0]); [cx.line_to(*p) for p in pts[1:n]]; cx.stroke()
            if circ < 1: tip[0] = pts[n-1]
        if tache > 0:
            for k, (a, b) in enumerate((((xs[3]-30, y0-20), (xs[3]+sz+30, y0+1.4*sz+20)), ((xs[3]+sz+30, y0-20), (xs[3]-30, y0+1.4*sz+20)))):
                v = clamp(tache*2 - k)
                if v > 0:
                    e = (a[0] + (b[0]-a[0])*v, a[1] + (b[1]-a[1])*v); cx.set_line_width(34); cx.set_source_rgb(*[q/255 for q in ROJO])
                    cx.move_to(*a); cx.line_to(*e); cx.stroke()
                    if v < 1: tip[0] = e
        if u7 > 0:
            p = trazo(cx, _jit(DIG["7"], 41, .01), u7, xs[3] + 20, y0 - 200, sz*.95, 52, ROJO)
            if p and u7 < 1: tip[0] = p
    tinta = cairo_rgba(NB_W, NB_H, fn); hoja.alpha_composite(tinta)
    return hoja, tip[0]

def mano_marcador(c, tip, T, s=.62, manga=(200, 40, 50), col=ROJO, cold=(150, 24, 30)):
    """La mano de Mateo con el marcador (entra desde abajo a la derecha). Sin contornos negros."""
    K = 2; n = int(1150 * s); lay = Image.new("RGBA", (n*K, n*K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); q = lambda *v: tuple(a*s*K for a in v)
    man2 = tuple(int(v*.78) for v in manga)
    d.line(q(560, 600, 1200, 1240), fill=man2, width=int(292*s*K)); d.line(q(560, 600, 1200, 1240), fill=manga, width=int(268*s*K))
    for k_ in range(3): d.line(q(600 + 160*k_, 640 + 160*k_, 660 + 160*k_, 700 + 160*k_), fill=(250, 250, 250), width=int(40*s*K))
    d.line(q(505, 545, 560, 600), fill=(250, 244, 230), width=int(300*s*K))
    d.polygon([q(54, 54), q(150, 104), q(104, 150)], fill=cold)
    d.line(q(118, 118, 540, 540), fill=cold, width=int(96*s*K)); d.line(q(122, 114, 536, 528), fill=col, width=int(74*s*K)); d.line(q(380, 380, 540, 540), fill=(250, 250, 250), width=int(74*s*K))
    d.ellipse(q(250, 262, 632, 644), fill=PIEL_S); d.ellipse(q(260, 270, 620, 630), fill=PIEL)
    for a, b in ((250, 470), (300, 548), (368, 606)): d.ellipse(q(a-62, b-62, a+62, b+62), fill=PIEL_S); d.ellipse(q(a-55, b-58, a+55, b+50), fill=PIEL)
    d.line(q(262, 240, 372, 330), fill=PIEL_S, width=int(104*s*K)); d.ellipse(q(210, 188, 314, 292), fill=PIEL_S)
    d.line(q(262, 240, 372, 330), fill=PIEL, width=int(90*s*K)); d.ellipse(q(217, 195, 307, 285), fill=PIEL); d.ellipse(q(228, 204, 270, 246), fill=(252, 220, 196))
    lay = lay.resize((n, n), Image.LANCZOS)
    c.alpha_composite(lay, (int(tip[0] - 64*s + 1.5*math.sin(T*31)), int(tip[1] - 64*s + 1.5*math.cos(T*27))))

_MESA = None
def mesa():
    global _MESA
    if _MESA is None: _MESA = R.layer("bg_mesa").resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(6))
    return _MESA.copy()

def escena_cuaderno(T, t0, z0, z1, foco, rot=-3, mano=True, **kw):
    """Cuaderno sobre la mesa, cámara empujando (z0→z1) hacia el punto 'foco' de la hoja."""
    c = mesa(); hoja, tip = cuaderno(**kw)
    z = z0 + (z1 - z0) * ease((T - t0) / .7)
    hs = hoja.resize((int(NB_W*z*.72), int(NB_H*z*.72)), Image.BILINEAR)
    fx, fy = foco; k = z*.72
    ox, oy = 540 - fx*k, 1010 - fy*k
    sh = Image.new("RGBA", hs.size, (0, 0, 0, 110)); sh.putalpha(hs.getchannel("A").point(lambda v: v*110//255))
    c.alpha_composite(sh.rotate(rot, expand=True, resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(14)), (int(ox) + 14, int(oy) + 22))
    hr = hs.rotate(rot, expand=True, resample=Image.BICUBIC)
    dx, dy = (hr.width - hs.width)/2, (hr.height - hs.height)/2
    c.alpha_composite(hr, (int(ox - dx), int(oy - dy)))
    if mano and tip:
        a = math.radians(-rot); px, py = tip[0]*k - hs.width/2, tip[1]*k - hs.height/2
        rx, ry = px*math.cos(a) - py*math.sin(a) + hs.width/2, px*math.sin(a) + py*math.cos(a) + hs.height/2
        mano_marcador(c, (ox + rx, oy + ry), T, s=.62*z)
    return c

# ------------------------------------------------------------ escenas con Mateo
def burst(col1, col2, T, cx=540, cy=760):
    def fn(c_):
        c_.set_source_rgb(*[v/255 for v in col1]); c_.paint()
        c_.set_source_rgb(*[v/255 for v in col2]); r = 2600; ph = T*.6
        for i in range(16):
            a0 = ph + i*2*math.pi/16; c_.move_to(cx, cy); c_.line_to(cx + r*math.cos(a0), cy + r*math.sin(a0)); c_.line_to(cx + r*math.cos(a0 + math.pi/16), cy + r*math.sin(a0 + math.pi/16)); c_.close_path(); c_.fill()
    return cairo_rgba(W, H, fn)

_NUM = {}
def numero_img(txt, size, col):
    k = (txt, size, col)
    if k not in _NUM:
        f = F(F_BAL, size); d0 = ImageDraw.Draw(Image.new("L", (1, 1))); b = d0.textbbox((0, 0), txt, font=f, stroke_width=int(size*.05))
        im = Image.new("RGBA", (b[2] - b[0] + 80, b[3] - b[1] + 110), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.text((40 - b[0], 70 - b[1]), txt, font=f, fill=OL, stroke_width=int(size*.05), stroke_fill=OL)      # sombra
        d.text((40 - b[0], 40 - b[1]), txt, font=f, fill=col, stroke_width=int(size*.05), stroke_fill=OL)
        _NUM[k] = im
    return _NUM[k]
def slam(c, txt, T, t0, cx, cy, size, col, rot=0):
    u = (T - t0) / .16; s = 1 + 1.3*(1 - ease(u)) if u < 1 else 1 + .03*math.sin((T - t0)*18)*math.exp(-(T - t0)*4)
    im = numero_img(txt, size, col); im = im.resize((int(im.width*s), int(im.height*s)), Image.BILINEAR)
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    if u < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v*clamp(u*1.6))))
    c.alpha_composite(im, (int(cx - im.width/2), int(cy - im.height/2)))

def escena_mateo(T, t0, kind, col1, col2, txt, side, size=540, numcol=(255, 255, 255), sm=.95):
    c = burst(col1, col2, T)
    lean = side * 9 * ease((T - t0)/.14)                                  # la cabeza se inclina hacia el número, como balanza
    bob = 26 * math.exp(-(T - t0)*9)
    hx, hy = 540 - side*150, 1190 + bob
    put(c, kind, hx - math.sin(math.radians(lean))*498*sm, hy + 498*sm, sm, rot=-lean)
    slam(c, txt, T, t0, 540 + side*225, 790, size, numcol, rot=-side*10)
    return c

def chispas(c, T, t0, cx, cy, n=14, R_=430, seed=3):
    u = clamp((T - t0)/.5); d = ImageDraw.Draw(c); rnd = random.Random(seed)
    if u <= 0 or u >= 1: return
    for i in range(n):
        a = rnd.uniform(0, 2*math.pi); r = R_*ease(u)*rnd.uniform(.6, 1.1); x, y = cx + r*math.cos(a), cy + r*math.sin(a); k = 22*(1 - u) + 4
        col = rnd.choice([(255, 212, 84), (255, 255, 255), (226, 72, 59), (90, 200, 250)])
        d.polygon([(x, y - k*1.8), (x + k*.5, y - k*.5), (x + k*1.8, y), (x + k*.5, y + k*.5), (x, y + k*1.8), (x - k*.5, y + k*.5), (x - k*1.8, y), (x - k*.5, y - k*.5)], fill=col)

def caja_texto(c, T):
    """Gancho fijo arriba, dentro de la zona segura."""
    l1, l2 = "LE PREGUNTÉ A MI HIJO", "QUÉ AÑO VIENE…"
    f = F(F_ANTON, 92); d = ImageDraw.Draw(c)
    for i, l in enumerate((l1, l2)):
        b = d.textbbox((540, 0), l, font=f, anchor="mt"); y = 236 + i*116
        d.rounded_rectangle((b[0] - 26, y - 10, b[2] + 26, y + 110), 22, fill=(255, 255, 255))
        d.text((540, y + 2), l, font=f, fill=OL, anchor="mt")

def shake(c, T):
    t = min([T - h for h in HIT + FAST if T >= h] or [9])
    a = 16*math.exp(-t*14)
    if a < .5: return c
    dx, dy = int(a*math.sin(T*97)), int(a*math.cos(T*83))
    out = Image.new("RGBA", (W, H)); out.paste(c.resize((W + 40, H + 70), Image.BILINEAR), (-20 + dx, -35 + dy)); return out

# ------------------------------------------------------------ guion visual
def frame(T):
    if T < .80:   c = escena_cuaderno(T, 0, 1.0, 1.08, (750, 560), u2=clamp(.1 + T/.36), u0=clamp((T - .38)/.38), u2b=0, u6=0)
    elif T < 1.53: c = escena_cuaderno(T, .8, 1.12, 1.32, (1000, 560), rot=-2, u2b=clamp((T - .82)/.28), u6=clamp((T - 1.1)/.38))
    elif T < 2.29: c = escena_mateo(T, 1.53, "nav_travieso", (255, 214, 64), (255, 190, 40), "6", -1)
    elif T < 3.03: c = escena_mateo(T, 2.29, "nav_feliz", (255, 120, 170), (250, 92, 150), "7", 1)
    elif T < 3.78: c = escena_cuaderno(T, 3.03, 1.35, 1.6, (1240, 600), rot=-4, mano=True, circ=clamp((T - 3.06)/.42), glow6=clamp((T - 3.03)/.1))
    elif T < 4.54: c = escena_mateo(T, 3.78, "nav_susto", (80, 200, 235), (50, 170, 220), "7", 1, size=600)
    elif T < 5.28: c = escena_mateo(T, 4.54, "nav_concentra", (120, 210, 110), (90, 186, 84), "6", -1, size=600)
    elif T < 6.04: c = escena_cuaderno(T, 5.28, 1.9, 1.5, (1240, 560), rot=-3, circ=1, tache=clamp((T - 5.3)/.5))
    elif T < 6.41: c = escena_cuaderno(T, 6.04, 1.45, 1.25, (1180, 520), rot=-3, circ=1, tache=1, u7=clamp((T - 6.05)/.3))
    else:
        c = burst((255, 214, 64), (255, 168, 40), T)
        sm = .95; put(c, "nav_feliz", 540, 1180 + 498*sm + 18*math.exp(-(T - 6.41)*8), sm)
        lean = 8*math.sin((T - 6.41)*math.pi/.37)                         # 6 · 7 · 6 · 7 al ritmo
        slam(c, "2027", T, 6.41, 540, 690, 300, (255, 255, 255), rot=lean)
        for k, h in enumerate((6.59, 6.78)):
            if T >= h: slam(c, "6" if k == 0 else "7", T, h, 190 if k == 0 else 880, 1130, 260, (226, 72, 59) if k == 0 else (63, 127, 208), rot=12 if k == 0 else -12)
        chispas(c, T, 6.41, 540, 690, R_=520)
    c = shake(c, T); caja_texto(c, T)
    return c.convert("RGB")

if __name__ == "__main__":
    out = os.path.join(HERE, "tmp_67"); os.makedirs(out, exist_ok=True)
    if sys.argv[1] == "still":
        for t in sys.argv[2:]: frame(float(t)).save(f"{out}/s_{t}.jpg", quality=88)
    else:
        song = os.path.join(HERE, "..", "..", "..", "..", "tmp", "s67", "song.mp3")
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", f"{out}/mudo.mp4"], stdin=subprocess.PIPE)
        for i in range(int(TOTAL*FPS)): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); p.wait()
