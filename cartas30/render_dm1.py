"""Mini episodio «La carta al cielo» — la A: un techo con un puente en medio. Uso: python3 render_dm1.py still 3 12.5 | scenes | info"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_dm1"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dm1")
sys.path.insert(0, HERE)
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py")); R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter
import art as A
import art_c as C
import art_m1 as M
import carta_m1 as K
from art import font, F_ANTON, F_AND, F_BAL, W, H
TMP = os.path.join(HERE, "tmp_dm1"); os.makedirs(TMP, exist_ok=True); FPS = 30
ease, clamp, back = R.ease, R.clamp, R.back

# ---------------------------------------------------------------- tiempos (entero de segundos >= 63; la cola final es el globo subiendo)
R.GAP.clear()
BASE = {k: .25 for k in ("N2_lapiz", "E7_querida", "N8_torcidas", "E8_extrano", "E9_mal", "N9_dejas", "E3_despacito", "N10_concl", "E11_firma", "N5_caramelo", "E6_mando", "N7_globo")}
BASE["N1_hook"] = .2; BASE["E9_mal"] = .2
FLEXW = {"E7_querida": .7, "N8_torcidas": .5, "E8_extrano": .6, "N9_dejas": 1.4, "N10_concl": 1.3, "E11_firma": 1.0, "E6_mando": 1.2, "N7_globo": 1.4}
COLA = 3.0; LAST = "N7_globo"
R.GAP.update(BASE); _tl, _ = R.timeline(); _fin = _tl[LAST][1] - .1 + COLA
OBJ = float(max(63, math.ceil(_fin))); _extra = (OBJ - COLA) - (_tl[LAST][1] - .1)
for _k, _w in FLEXW.items(): R.GAP[_k] = BASE[_k] + _extra * _w / sum(FLEXW.values())
R.TL, R.TOTAL = R.timeline(); R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}; R.TOTAL = OBJ
TL, TOTAL = R.TL, R.TOTAL; S, E = R.S, R.E; LINEAS = R.LINEAS
IDS = [l[0] for l in LINEAS]; WHO = {l[0]: l[1] for l in LINEAS}
def WI(lid, i):
    cap = [x for x in LINEAS if x[0] == lid][0][3].split(); return R.word_times(lid, cap)[i][0]
def WE(lid, i):
    cap = [x for x in LINEAS if x[0] == lid][0][3].split(); return R.word_times(lid, cap)[i][1]
def talk(lid, T): return S(lid) <= T < E(lid)
def span(lid):
    i = IDS.index(lid); a = 0.0 if i == 0 else S(lid) - (S(lid) - E(IDS[i - 1])) / 2
    b = TOTAL if i == len(IDS) - 1 else E(lid) + (S(IDS[i + 1]) - E(lid)) / 2
    return a, b

# ---------------------------------------------------------------- subtítulos (zona segura: centrados, y=1372)
OLN = (70, 38, 22); YEL = (255, 214, 84)
def chunks():
    out = []
    for lid, who, tts, cap in LINEAS:
        words = cap.split(); times = R.word_times(lid, words); groups, cur = [], []
        for i, w in enumerate(words):
            cur.append(i)
            if sum(len(words[x].strip("*")) + 1 for x in cur) >= 11 or w.rstrip("*").endswith((".", ",", ":", "?", "!", "…")): groups.append(cur); cur = []
        if cur: groups.append(cur)
        for g in groups: out.append((times[g[0]][0], times[g[-1]][1], [(words[i].replace("*", "").rstrip(":").upper(), times[i], "*" in words[i]) for i in g], who, lid))
    return out
CH = chunks()
def draw_caption(c, T):
    cy, cx, maxw = 1372, 540, 800
    for idx, (t0, t1, g, who, lid) in enumerate(CH):
        nxt0 = CH[idx + 1][0] if idx + 1 < len(CH) else 1e9
        if not (t0 - .04 <= T < t1 + .3) or T >= nxt0 - .04: continue
        d = ImageDraw.Draw(c); size = 104; f = font(F_ANTON, size); sp = d.textlength(" ", font=f)
        widths = [d.textlength(p, font=f) for p, _, _ in g]; total = sum(widths) + sp * (len(g) - 1)
        if total > maxw:
            size = int(size * maxw / total); f = font(F_ANTON, size); sp = d.textlength(" ", font=f); widths = [d.textlength(p, font=f) for p, _, _ in g]; total = sum(widths) + sp * (len(g) - 1)
        x = cx - total / 2
        for (p, (ws, we), star), wd in zip(g, widths):
            if T >= ws - .04:
                k = .8 + .2 * back((T - ws + .04) / .13)
                d.text((x + wd / 2, cy), p, font=font(F_ANTON, size * k), fill=YEL if star else (255, 255, 255), anchor="mm", stroke_width=11, stroke_fill=OLN)
            x += wd + sp
        return

_rn = random.Random(11); MOTES = [(_rn.random() * W, _rn.random() * H, _rn.uniform(3, 6), _rn.uniform(14, 40), _rn.uniform(0, 6.28)) for _ in range(34)]
def draw_motes(c, T):
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    for x, y, r, v, ph in MOTES: px = (x + 30 * math.sin(T * .7 + ph)) % W; py = (y - v * T) % H; d.ellipse((px - r, py - r, px + r, py + r), fill=(255, 226, 160, 100))
    c.alpha_composite(o)

# ---------------------------------------------------------------- utilidades
def cam(bg, T, t0, t1, k, fx=.5, fy=.5, z=(1.2, 1.4)):
    u = (T - t0) / max(.1, t1 - t0); z0, z1 = z if k % 2 == 0 else z[::-1]; zz = z0 + (z1 - z0) * u; bw, bh = W / zz, H / zz
    px = (.06 if k % 2 == 0 else -.06) * (u - .5); x0 = max(0, min(W - bw, (fx + px) * W - bw / 2)); y0 = max(0, min(H - bh, fy * H - bh / 2))
    return bg.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + bw, y0 + bh)).convert("RGBA")
def spr(c, im, cx, cy, s=1.0, rot=0, alpha=1.0):
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
    if rot: im = im.rotate(rot, resample=Image.BILINEAR, expand=True)
    if alpha < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def pr(T, a, b): return clamp((T - a) / max(.05, b - a))
def cur_line(T):
    for l in IDS:
        a, b = span(l)
        if a <= T < b: return l
    return IDS[-1]
# ---------------------------------------------------------------- efectos
from PIL import ImageChops
def _rn(seed): return random.Random(seed)
SHAKES = []   # (t, amp, dur)
PUNCH = []    # (t, amp)
def shake_off(T):
    dx = dy = 0.0
    for t, amp, dur in SHAKES:
        if t <= T < t + dur:
            u = (T - t) / dur; a = amp * (1 - u) ** 2; dx += a * math.sin(T * 90); dy += a * math.cos(T * 77)
    return dx, dy
def punch_z(T):
    z = 1.0
    for t, amp in PUNCH:
        if T >= t: z += amp * math.exp(-5.5 * (T - t))
    return z
def apply_cam_fx(c, T):
    dx, dy = shake_off(T); z = punch_z(T) + .014
    dx += 2.4 * math.sin(T * 1.9) + 1.3 * math.sin(T * 4.1 + 1); dy += 1.9 * math.sin(T * 1.5 + 2) + 1.0 * math.sin(T * 3.7); r = .0032 * math.sin(T * 1.3) + .0012 * math.sin(T * 3.1)
    cs, sn = math.cos(r), math.sin(r); a_, b_, d_, e_ = cs / z, sn / z, -sn / z, cs / z
    return c.transform((W, H), Image.AFFINE, (a_, b_, W / 2 - dx - (a_ * W / 2 + b_ * H / 2), d_, e_, H / 2 - dy - (d_ * W / 2 + e_ * H / 2)), resample=Image.BILINEAR)
_vg = Image.new("L", (W, H), 0); ImageDraw.Draw(_vg).ellipse((-240, 60, W + 240, H - 60), fill=255); _vg = _vg.filter(ImageFilter.GaussianBlur(190))
VIGN = Image.new("RGBA", (W, H), (24, 10, 30, 0)); VIGN.putalpha(Image.eval(_vg, lambda v: 135 - v * 135 // 255))
def tears(c, T, cx, cy, s, t_on, strength=1.0):
    if T < t_on: return
    d = ImageDraw.Draw(c, "RGBA")
    for si, sx in enumerate((-96, 96)):
        for j in range(2):
            ph = ((T - t_on) * .9 + j * .5 + si * .22) % 1.0; x = cx + sx * s + (-4 if sx < 0 else 4) * s * ph; y0 = cy + (472 - 470 + 52) * s
            y = y0 + 190 * s * ph * ph * 1.2; r = (13 - 6 * ph) * s * strength; a = int(235 * (1 - ph ** 3))
            d.line((x, y0, x, y), fill=(150, 205, 250, int(a * .45)), width=max(2, int(7 * s)))
            d.ellipse((x - r, y - r, x + r, y + r * 1.35), fill=(160, 214, 252, a)); d.ellipse((x - r * .5, y - r * .7, x - r * .05, y - r * .2), fill=(255, 255, 255, a))
CONF = [(_rn(i).random(), _rn(i + 50).uniform(.5, 1.3), _rn(i + 90).random() * 6.28, (255, 214, 84, 255) if i % 4 == 0 else ((226, 70, 90, 255) if i % 4 == 1 else ((82, 160, 230, 255) if i % 4 == 2 else (96, 196, 150, 255)))) for i in range(48)]
def confetti(c, T, t0, dur=2.2):
    if not (t0 <= T < t0 + dur): return
    d = ImageDraw.Draw(c, "RGBA"); u = T - t0
    for xr, sp, ph, col in CONF:
        x = xr * W + 40 * math.sin(u * 3 + ph); y = -80 + u * 760 * sp + 380 * (1 - math.exp(-u * 3)) * 0 ; yy = 420 + (y + 80) * .8 - 300 * math.exp(-u * 2.4) * sp
        a = int(255 * (1 - u / dur)); w_, h_ = 22, 12; ang = ph + u * 6 * sp; cs, sn = math.cos(ang), math.sin(ang)
        pts = [(x + px * cs - py * sn, yy + px * sn + py * cs) for px, py in ((-w_, -h_), (w_, -h_), (w_, h_), (-w_, h_))]; d.polygon(pts, fill=col[:3] + (a,))
def chispas(c, T, cx, cy, t0, n=10, r0=60, r1=260, dur=1.0):
    if not (t0 <= T < t0 + dur): return
    u = (T - t0) / dur; d = ImageDraw.Draw(c)
    for i in range(n):
        a = i * 6.283 / n + .3; r = r0 + (r1 - r0) * ease(u); A.estrella(d, cx + math.cos(a) * r, cy + math.sin(a) * r * .8, 20 * (1 - u) + 5, (255, 228, 130, 255))
def vela(c, T, x, y, s=1.0):
    d = ImageDraw.Draw(c, "RGBA"); d.rounded_rectangle((x - 22 * s, y, x + 22 * s, y + 130 * s), 8, fill=(250, 240, 220, 255)); d.rectangle((x - 3, y - 14 * s, x + 3, y), fill=(60, 50, 50, 255))
    fl = 1 + .14 * math.sin(T * 17) + .08 * math.sin(T * 29); g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g); gd.ellipse((x - 150 * s, y - 190 * s, x + 150 * s, y + 110 * s), fill=(255, 190, 90, int(70 * fl))); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(26)))
    d = ImageDraw.Draw(c, "RGBA"); d.ellipse((x - 16 * s * fl, y - 66 * s * fl, x + 16 * s * fl, y - 8 * s), fill=(255, 150, 50, 255)); d.ellipse((x - 9 * s, y - 48 * s * fl, x + 9 * s, y - 10 * s), fill=(255, 236, 150, 255))

def banner(c, T):
    if T >= 4.7: return
    u = back(clamp(T / .22)) if T < .22 else 1.0; o = 1 - ease(clamp((T - 4.3) / .4))
    if o <= 0: return
    w_, h_ = 940, 230; im = Image.new("RGBA", (w_ + 40, h_ + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((22, 28, w_ + 20, h_ + 28), 30, fill=(0, 0, 0, 90)); d.rounded_rectangle((14, 14, w_ + 14, h_ + 14), 30, fill=(46, 22, 54, 238), outline=(255, 214, 120, 255), width=6)
    d.text((w_ // 2 + 14, 78), "SU ABUELA YA NO ESTÁ…", font=font(F_ANTON, 86), fill=(255, 255, 255, 255), anchor="mm")
    d.text((w_ // 2 + 14, 170), "y aun así, él le escribe una carta", font=font(F_AND, 48), fill=(255, 214, 120, 255), anchor="mm")
    im = im.resize((max(1, int(im.width * u)), max(1, int(im.height * u))), Image.BILINEAR)
    if o < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * o)))
    c.alpha_composite(im, (int(540 - im.width / 2), int(405 - im.height / 2 + 6 * math.sin(T * 3))))

# ---------------------------------------------------------------- personajes
EXPR = {"E1_cielo": "hope", "N1_hook": "sad", "N2_lapiz": "focus", "E7_querida": "hope", "N8_torcidas": "sad", "E8_extrano": "hope", "E9_mal": "sad", "N9_dejas": "hope",
        "E3_despacito": "hope", "N10_concl": "smile", "E11_firma": "smile", "N5_caramelo": "smile", "E6_mando": "hope", "N7_globo": "hope"}
_ES = {}
def emi_sombra(ex, mo):
    k = (ex, mo)
    if k not in _ES:
        b = M.emi(ex, mo); a = b.getchannel("A").filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * .42)); im = Image.new("RGBA", b.size, (14, 6, 6, 0)); im.putalpha(a); _ES[k] = im
    return _ES[k]
def emi(c, T, cx, cy, s, expr=None, rot=0.0, lid=None):
    lid = lid or cur_line(T); ex = expr or EXPR.get(lid, "neutral"); mo = 0
    if WHO[lid] == "L" and talk(lid, T):
        v = math.sin(T * 13) * (.6 + .4 * math.sin(T * 3.1)); mo = 2 if v > .45 else (1 if v > -.1 else 0)
    if ex not in ("smile", "laugh", "cry") and (T * 1.0) % 3.3 < .12: ex = "blink"
    s *= 1 + .012 * math.sin(T * 2.2); spr(c, emi_sombra(ex, mo), cx + 16 * s, cy + 44 * s + 6 * math.sin(T * 3.4), s, rot + 1.2 * math.sin(T * 1.3)); spr(c, M.emi(ex, mo), cx, cy + 6 * math.sin(T * 3.4), s, rot + 1.2 * math.sin(T * 1.3))
    return ex
def mano_m(c, tip_x, tip_y, s=1.0):
    h, T0 = C.mano_marta(); h2 = h.resize((max(1, int(h.width * s)), max(1, int(h.height * s))), Image.BILINEAR); c.alpha_composite(h2, (int(tip_x - T0[0] * s), int(tip_y - T0[1] * s)))

# ---------------------------------------------------------------- escenas
def sh_sobre_hook(T, t0, t1, k, lid):
    bg = M.madera().copy(); vela(bg, T, 170, 560, .9); bg.alpha_composite(M.abuela_foto().resize((400, 492)), (590, 640))
    u = pr(T, 0, 1.6); spr(bg, C.lapiz_suelto(380), 440, 1230, 1.0, -12)
    spr(bg, M.sobre_cielo(), 520 + 4 * math.sin(T * 2), 960 + 6 * math.sin(T * 1.7), 1.0 + .06 * u, -5 + 2 * math.sin(T * 1.2))
    d = ImageDraw.Draw(bg); chispas(bg, T, 840, 880, .3, 8, 30, 120, 1.2)
    return cam(bg, T, t0, t1, k, .5, .56, (1.0, 1.22))
def sh_emi(expr=None, z=(1.15, 1.35), pos=(540, 930), s=1.2, dark=0, lagrimas=False, par=True):
    def f(T, t0, t1, k, lid):
        u = (T - t0) / max(.1, t1 - t0); bgc = cam(M.cuarto_blur(), T, t0, t1, k + 1, .5, .5, (1.05, 1.15))
        if dark: bgc.alpha_composite(Image.new("RGBA", (W, H), (30, 14, 50, dark)))
        x = pos[0] + (60 * (u - .5) if k % 2 else -60 * (u - .5)); sc = s * (z[0] + (z[1] - z[0]) * u) / 1.2
        ex = emi(bgc, T, x, pos[1], sc, expr, rot=3 if k % 2 else -3, lid=lid)
        if lagrimas or ex == "cry": tears(bgc, T, x, pos[1] + 6 * math.sin(T * 3.4), sc, t0 + .05)
        return bgc
    return f
def sh_cuarto_wide(T, t0, t1, k, lid):
    bg = M.cuarto().copy(); bg.alpha_composite(M.abuela_foto().resize((220, 270)), (710, 960)); vela(bg, T, 640, 1060, .6)
    bg.alpha_composite(Image.new("RGBA", (W, H), (30, 14, 50, 30)))
    emi(bg, T, 350, 1330, .66, "sad", lid=lid); spr(bg, C.lapiz_suelto(260), 690, 1560, .9, -8)
    return cam(bg, T, t0, t1, k, .4, .62, (1.0, 1.35))
def sh_ventana(T, t0, t1, k, lid):
    bg = M.cuarto().copy(); d = ImageDraw.Draw(bg)
    pl = pr(T, t0, t1); px = 300 + 440 * pl; py = 760 - 160 * math.sin(pl * 3.0); sp = Image.new("RGBA", (120, 80), (0, 0, 0, 0)); sd = ImageDraw.Draw(sp); sd.polygon([(0, 40), (120, 6), (70, 40), (120, 74)], fill=(255, 255, 255, 235)); sd.polygon([(70, 40), (120, 6), (50, 34)], fill=(210, 220, 245, 255))
    spr(bg, sp, px, py, 1.1, -18 + 20 * pl)       # avioncito de papel hacia el cielo
    chispas(bg, T, px, py, t0 + .2, 6, 30, 100, 1.0)
    return cam(bg, T, t0, t1, k, .5, .38, (1.4, 1.75))
def sh_foto(T, t0, t1, k, lid, fin=False):
    bg = M.madera().copy(); spr(bg, M.abuela_foto(), 540, 900, 1.38, 0); vela(bg, T, 150, 960, 1.1)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((40, 320, 1040, 1480), fill=(255, 210, 140, int(60 + 30 * math.sin(T * 2.4)))); bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(70)))
    if fin:
        d = ImageDraw.Draw(bg); rn = _rn(5)
        for i in range(16):
            x = rn.uniform(120, 960); sp = rn.uniform(60, 160); y = (1500 - (T - t0) * sp - rn.uniform(0, 900)) % 1500 + 200; A.estrella(d, x, y, rn.uniform(6, 13) * (1 + .3 * math.sin(T * 4 + i)), (255, 232, 150, 255))
    return cam(bg, T, t0, t1, k, .5, .45, (1.0, 1.18))
def sh_foto_fin(T, t0, t1, k, lid): return sh_foto(T, t0, t1, k, lid, True)

# ---------------------------------------------------------------- la carta (hoja + letra torcida)
def _setup_carta():
    ids = K.line_idx
    K.sched_set([
        (ids(0), S("E7_querida") + .02, WE("E7_querida", 0) + .2),
        (ids(1), WI("E7_querida", 1) - .03, E("E7_querida") + .5),
        (ids(2), S("E8_extrano") + .0, WE("E8_extrano", 1) + .05),
        (ids(3), WI("E8_extrano", 2), WE("E8_extrano", 2) + .2),
        (ids(4), WI("E8_extrano", 3), WE("E8_extrano", 4) + .05),
        (ids(5), WI("E8_extrano", 5), WE("E8_extrano", 6)),
        (ids(6), WI("E8_extrano", 7) - .05, WE("E8_extrano", 7) + .25),
        (ids(7), WI("E11_firma", 1) - .12, WE("E11_firma", 1) + .4)])
    K.ANIM["fall"] = (WI("N8_torcidas", 8) - .08, WI("N8_torcidas", 8) + .5)
    K.ANIM["flip"] = (WI("N8_torcidas", 14) - .15, WI("N8_torcidas", 14) + .5)
    K.ANIM["jig"] = (WI("N8_torcidas", 4) - .1, WE("N8_torcidas", 4) + .3)
_setup_carta()
HANDW = [(S("N2_lapiz") + .3, E("E7_querida") + .95), (S("E8_extrano") - .15, E("E8_extrano") + .55), (WI("E11_firma", 0) - .1, E("E11_firma") + .75)]
SXC, SYC = 540, 900            # centro de la hoja en pantalla
import numpy as np
def _homog(T):
    ins = 26 + 9 * math.sin(T * 1.1); src = [(0, 0), (K.SW, 0), (K.SW, K.SH), (0, K.SH)]; dst = [(ins, 0), (K.SW - ins * .6, 0), (K.SW, K.SH), (0, K.SH)]
    A_ = []; b_ = []
    for (x, y), (u, v) in zip(src, dst): A_ += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; b_ += [u, v]
    h = np.linalg.solve(np.array(A_, float), np.array(b_, float)); return np.append(h, 1.0).reshape(3, 3)
def persp(im, T):
    Hm = _homog(T); Hi = np.linalg.inv(Hm); Hi /= Hi[2, 2]
    return im.transform(im.size, Image.PERSPECTIVE, (Hi[0, 0], Hi[0, 1], Hi[0, 2], Hi[1, 0], Hi[1, 1], Hi[1, 2], Hi[2, 0], Hi[2, 1]), resample=Image.BILINEAR)
_LIGHT = None
def luz_hoja(sheet):
    global _LIGHT
    if _LIGHT is None:
        yy, xx = np.mgrid[0:K.SH, 0:K.SW].astype(np.float32); f = 1 - .52 * (.55 * xx / K.SW + .45 * yy / K.SH) + .035 * np.sin(yy / K.SH * 9.4) + .02 * np.sin(xx / K.SW * 6.0 + 1)
        v = np.clip(228 + 40 * f, 0, 255).astype(np.uint8); _LIGHT = Image.merge("RGB", [Image.fromarray(v, "L")] * 3)
    rgb = ImageChops.multiply(sheet.convert("RGB"), _LIGHT); rgb = rgb.point(lambda v: min(255, int(v * 1.12))); out = rgb.convert("RGBA"); out.putalpha(sheet.getchannel("A")); return out
_HSH = {}
def mano_sombra(c, x, y, s, h_T0=None):
    h, T0 = h_T0 or C.mano_marta(); k = (round(s, 2), id(h))
    if k not in _HSH:
        h2 = h.resize((max(1, int(h.width * s)), max(1, int(h.height * s))), Image.BILINEAR); a = h2.getchannel("A").filter(ImageFilter.GaussianBlur(13)).point(lambda v: int(v * .42)); sh = Image.new("RGBA", h2.size, (22, 10, 8, 0)); sh.putalpha(a); _HSH[k] = sh
    c.alpha_composite(_HSH[k], (int(x - T0[0] * s + 30), int(y - T0[1] * s + 40)))
def S2B(px, py, T):
    Hm = _homog(T); q = Hm @ np.array([px, py, 1.0]); px, py = q[0] / q[2], q[1] / q[2]
    ang = math.radians(-1.8 + .5 * math.sin(T * 1.3)); dx, dy = px - K.SW / 2, py - K.SH / 2
    return SXC + dx * math.cos(ang) + dy * math.sin(ang), SYC - dx * math.sin(ang) + dy * math.cos(ang)
def tipbg(T):
    t = K.tip_at(T) or (K.X0 + 14, K.BASE0 - 40); return S2B(t[0], t[1], T)
def smooth_tip(T):
    p = [tipbg(T - d) for d in (0, .1, .2, .3, .4, .5)]; return sum(x for x, y in p) / 6, sum(y for x, y in p) / 6
def camf(bg, fx, fy, z, sx=540, sy=840):
    bw, bh = W / z, H / z; x0 = max(0, min(W - bw, fx - sx / z)); y0 = max(0, min(H - bh, fy - sy / z))
    return bg.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + bw, y0 + bh)).convert("RGBA")
_BG = None
def mesa(T):
    global _BG
    if _BG is None:
        b = M.madera().filter(ImageFilter.GaussianBlur(5)).copy(); sp = M.abuela_foto().resize((300, 370)).filter(ImageFilter.GaussianBlur(4)); b.alpha_composite(sp, (730, -150))
        bk = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(bk); rn = random.Random(3)
        for i in range(9): x, y, r = rn.uniform(0, W), rn.uniform(0, 300), rn.uniform(26, 60); bd.ellipse((x - r, y - r, x + r, y + r), fill=(255, 214, 140, rn.randint(16, 34)))
        b.alpha_composite(bk); _BG = b
    c = _BG.copy(); reg = c.crop((0, 0, 400, 520)); vv = Image.new("RGBA", reg.size, (0, 0, 0, 0)); vela(vv, T, 120, 150, .55) if False else None
    t_ = c.crop((0, 0, 400, 520)); vela(t_, T, 120, 150, .55); c.paste(t_.filter(ImageFilter.GaussianBlur(3)), (0, 0))
    return c
def corazon(d, x, y, s, col, prog=1.0, w=10):
    pts = []
    for i in range(41):
        t = i / 40 * 2 * math.pi; pts.append((x + s * 16 * math.sin(t) ** 3 / 16 * 1.0, y - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16 * 1.0))
    C.trazo(d, pts, prog, w, col)
def hearts(c, T, t0, t1, x, y, n=7, up=420, sp=90):
    if not (t0 <= T < t1): return
    d = ImageDraw.Draw(c, "RGBA"); u = (T - t0) / (t1 - t0)
    for i in range(n):
        ph = (u * 1.4 + i / n) % 1.0; xx = x + sp * math.sin(i * 2.1 + ph * 5) * (.5 + ph); yy = y - up * ph; a = int(255 * (1 - ph) ** .7 * min(1, ph * 8))
        s = 17 + 9 * ((i * 37) % 5) / 4; pts = [(xx + s * 1.0 * math.sin(t) ** 3, yy - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in [j / 30 * 2 * math.pi for j in range(31)]]
        d.polygon(pts, fill=(236, 90, 120, int(a * .85)))
def polvo(c, T, tip):
    if tip is None: return
    rn = random.Random(int(T * 30)); d = ImageDraw.Draw(c, "RGBA")
    for i in range(5):
        a = rn.uniform(0, 6.28); r = rn.uniform(8, 46); d.ellipse((tip[0] + math.cos(a) * r - 3, tip[1] + math.sin(a) * r - 3, tip[0] + math.cos(a) * r + 3, tip[1] + math.sin(a) * r + 3), fill=(110, 110, 124, int(rn.uniform(70, 170))))
def mano_roja(c, x, y, s=1.0):
    h, T0 = _MR; h2 = h.resize((max(1, int(h.width * s)), max(1, int(h.height * s))), Image.BILINEAR); c.alpha_composite(h2, (int(x - T0[0] * s), int(y - T0[1] * s)))
def _mkmr():
    src = C._marta_src().replace("(246, 196, 60, 255)", "(210, 56, 66, 255)").replace("(255, 226, 120, 255)", "(255, 150, 150, 255)").replace("def _m(", "def _m2("); ns = dict(vars(A)); exec(src, ns); return ns["_m2"]("tiza")
_MR = _mkmr()
def _mkgoma():
    h, T0 = C.mano_marta(); big = Image.new("RGBA", (h.width + 120, h.height + 160), (0, 0, 0, 0)); big.alpha_composite(h, (60, 120)); d = ImageDraw.Draw(big)
    tx, ty = T0[0] + 60, T0[1] + 120; ux, uy = -.38, -.925; nx, ny = .925, -.38      # hacia fuera de la punta / normal
    def P(a, b): return (tx + ux * a + nx * b, ty + uy * a + ny * b)
    d.polygon([P(-4, -19), P(-4, 19), P(30, 21), P(30, -21)], fill=(196, 202, 214, 255)); d.polygon([P(30, -21), P(30, 21), P(96, 23), P(96, -23)], fill=(244, 150, 164, 255))
    d.polygon([P(30, -21), P(30, 21), P(38, 21), P(38, -21)], fill=(150, 158, 176, 255)); d.polygon([P(40, -17), P(40, -9), P(92, -11), P(92, -19)], fill=(255, 196, 206, 255))
    return big, (tx, ty)
_GM = _mkgoma()
def mano_goma(c, x, y, s=1.0):
    h, T0 = _GM; h2 = h.resize((max(1, int(h.width * s)), max(1, int(h.height * s))), Image.BILINEAR); c.alpha_composite(h2, (int(x - T0[0] * s), int(y - T0[1] * s)))

def _hand_state(T):
    for a, b in HANDW:
        if a <= T <= b: return pr(T, a, a + .35), 1 - pr(T, b - .3, b)
    return 0, 0
def sheet_fx(im, T):
    d = ImageDraw.Draw(im, "RGBA")
    # rayas torcidas (subrayado ondulado) y círculos rojos de «la R» y «la B»
    t_u = (WI("N8_torcidas", 4) - .1, WE("N8_torcidas", 4) + .2); fade = 1 - pr(T, WE("N8_torcidas", 19) + .1, WE("N8_torcidas", 19) + .55)
    if fade > 0:
        for li in (0, 1):
            ids = K.line_idx(li); x0 = K.GL[ids[0]].x - 6; x1 = K.GL[ids[-1]].right + 6; yb = K.GL[ids[0]].y + 20
            pts = [(x0 + (x1 - x0) * i / 24, yb + 5 * math.sin(i * 1.3) + (K.GL[ids[0]].dy)) for i in range(25)]; p = pr(T, t_u[0] + li * .18, t_u[1] + li * .18)
            if p > 0: C.trazo(d, pts, p, 6, (214, 64, 70, int(235 * fade)))
        for gi, tw in ((K.I_R, WI("N8_torcidas", 6) - .1), (K.I_B, WI("N8_torcidas", 10) - .1)):
            cx, cy = K.glyph_center(gi); rx, ry = 64, 72; pts = [(cx + rx * math.cos(a) * (1 + .05 * math.sin(a * 3)), cy + ry * math.sin(a) * (1 + .05 * math.cos(a * 2))) for a in [-1.3 + i / 40 * 7.0 for i in range(41)]]
            p = pr(T, tw, tw + .5)
            if p > 0: C.trazo(d, pts, p, 9, (214, 64, 70, int(240 * fade)))
    # corazón junto a la firma
    ge = K.GL[K.line_idx(7)[-1]]; tw = WE("E11_firma", 1) + .1; p = pr(T, tw, tw + .5)
    if p > 0: corazon(d, ge.right + 88, ge.y - 46, 44, (232, 70, 104, 255), p, 11)
    # brillo dorado cuando «es su letra»
    gl = pr(T, WI("N9_dejas", 6), WI("N9_dejas", 8) + .4) * (1 - pr(T, E("E11_firma") - .4, E("E11_firma") + .6)) if T < E("N5_caramelo") else 0
    if gl > 0:
        g2 = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g2).rounded_rectangle((170, 170, 900, 1180), 60, fill=(255, 226, 140, int(70 * gl))); im.alpha_composite(g2.filter(ImageFilter.GaussianBlur(40)))
def sh_carta(mode="tip", z=(1.5, 1.7), fpt=None, fidx=None, emi_bot=None, sy=840, extra=None, lag=False, k_alt=True, tint=0):
    def f(T, t0, t1, k, lid):
        u = (T - t0) / max(.1, t1 - t0); z0, z1 = (z if (k % 2 == 0 or not k_alt) else z[::-1]); zz = z0 + (z1 - z0) * u
        c = mesa(T); sheet, tip, last = K.render_hoja(T); sheet_fx(sheet, T)
        sheet = luz_hoja(persp(sheet, T)); ang = -1.8 + .5 * math.sin(T * 1.3); rs = sheet.rotate(ang, resample=Image.BILINEAR, expand=True); c.alpha_composite(rs, (int(SXC - rs.width / 2), int(SYC - rs.height / 2)))
        ha, hb = _hand_state(T)
        if ha > 0 and hb > 0:
            tp = tipbg(T); off = (1 - ease(min(ha, hb))) * 420; wob = (7 * math.sin(T * 9), 5 * math.cos(T * 7)) if last is not None else (3 * math.sin(T * 3), 3 * math.cos(T * 2.6))
            mano_sombra(c, tp[0] + 4 + wob[0] + off, tp[1] + 6 + wob[1] + off * .6, .8); mano_m(c, tp[0] + 4 + wob[0] + off, tp[1] + 6 + wob[1] + off * .6, .8)
            if last is not None: polvo(c, T, (tp[0] + 4, tp[1] + 8))
        if extra: extra(c, T, t0, t1)
        if mode == "tip": fx, fy = smooth_tip(T)
        elif mode == "idx": fx, fy = S2B(*K.glyph_center(fidx), T)
        else: fx, fy = S2B(*(fpt or (K.SW / 2, K.SH / 2)), T)
        out = camf(c, fx, fy, zz, 540, sy)
        if tint: out.alpha_composite(Image.new("RGBA", (W, H), (30, 14, 50, tint)))
        if emi_bot:
            ex = emi_bot; e_ = emi(out, T, 540 + 20 * math.sin(T * 1.1), 1735 + 14 * math.sin(T * 2.4), .78, ex, rot=2 * math.sin(T * 1.2), lid=lid)
            if lag or ex in ("sad", "cry"): tears(out, T, 540 + 20 * math.sin(T * 1.1), 1735 + 14 * math.sin(T * 2.4), .78, t0 + .1)
        return out
    return f
# ---- extras (se dibujan en coordenadas de pantalla antes de la cámara)
def ex_interrogante(c, T, t0, t1):
    u = pr(T, t0 + .15, t0 + .6); d = ImageDraw.Draw(c, "RGBA")
    if u > 0: d.text((790, 620 + 12 * math.sin(T * 3)), "?", font=font(F_ANTON, 330 * min(1.15, u)), fill=(120, 120, 176, 215), anchor="mm")
def ex_mano_roja(c, T, t0, t1):
    a, b = WI("N8_torcidas", 15) - .05, WE("N8_torcidas", 19) + .5; px, py = S2B(*K.glyph_center(K.I_R), T)
    if not (a <= T <= b + .6): return
    ap = ease(pr(T, a, WI("N8_torcidas", 17))); ret = ease(pr(T, WE("N8_torcidas", 19) - .05, b + .55)); q = ap * (1 - ret)
    mano_roja(c, px + 60 + 520 * (1 - q) + 8 * math.sin(T * 5) * q, py + 40 + 500 * (1 - q), .95)
def ex_goma(c, T, t0, t1):
    a, b = S("N9_dejas") - .1, WI("N9_dejas", 5) + .2; px, py = S2B(*K.glyph_center(K.I_R), T)
    u = ease(pr(T, a, a + .35)); out = ease(pr(T, WI("N9_dejas", 3), WI("N9_dejas", 5)))
    sc = math.sin(T * 17) * 22 * (1 - out) * (1 if T < WI("N9_dejas", 3) else 0)
    q = u * (1 - out); mano_goma(c, px + sc + 40 + 460 * (1 - q) + 380 * out * 0, py + 18 + 520 * (1 - q), .95)
def ex_corazones(c, T, t0, t1):
    hearts(c, T, WI("N10_concl", 8), E("N10_concl") + 1.0, 540, 1500, 10, 1000, 330)
def ex_corazon_e8(c, T, t0, t1): hearts(c, T, WI("E8_extrano", 1), WE("E8_extrano", 2) + 1.2, 900, 1150, 6, 640, 40)
def ex_caramelo(c, T, t0, t1):
    p0 = S("N5_caramelo") + 3.3; u = pr(T, p0, p0 + .6); x, y = S2B(800, 1170, T)
    if u > 0:
        yy = y - 900 * (1 - ease(u)) - 60 * abs(math.sin(u * 3.4)) * (1 - u); spr(c, M.caramelo(), x + 6, yy, .8, -14 + 12 * u); chispas(c, T, x, y - 30, p0 + .55, 7, 60, 190, 1.0)
def sh_foto_carta(T, t0, t1, k, lid): return sh_foto(T, t0, t1, k, lid)

def sh_lapiz(T, t0, t1, k, lid):
    c = M.madera().copy(); c.alpha_composite(Image.new("RGBA", (W, H), (30, 14, 20, 40))); u = ease(pr(T, t0, t0 + .55)); d = ImageDraw.Draw(c, "RGBA")
    x = 330 + 250 * u + 6 * math.sin(T * 9) * (1 - u); y = 1010 + 18 * math.sin(T * 2.3) - 40 * math.sin(u * 3.14)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((x - 470, y + 40, x + 470, y + 110), fill=(20, 8, 8, 90)); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    spr(c, C.lapiz_suelto(920), x, y, 1.0, -14 + 20 * u)
    rn = random.Random(8)
    for i in range(9):      # virutas
        px = 300 + rn.uniform(0, 560); py = 1180 + rn.uniform(-30, 170); a0 = rn.uniform(0, 6); d.arc((px - 26, py - 16, px + 26, py + 16), a0 * 57, a0 * 57 + 250, fill=(240, 205, 150, 255), width=6)
    chispas(c, T, x + 280, y - 120, t0 + .45, 8, 70, 230, 1.1); vela(c, T, 140, 420, .8)
    return cam(c, T, t0, t1, k, .5, .56, (1.0, 1.18))
def _dorso(w, h, shade=0):
    im = Image.new("RGBA", (w, h), (246, 242, 230, 255)); d = ImageDraw.Draw(im)
    for y in range(40, h, 62): d.line((0, y, w, y), fill=(226, 224, 214, 255), width=2)
    if shade: im.alpha_composite(Image.new("RGBA", (w, h), (60, 40, 30, shade)))
    return im
def sh_doblar(T, t0, t1, k, lid):
    c = M.madera().copy(); c.alpha_composite(Image.new("RGBA", (W, H), (30, 14, 20, 40))); sheet, _, _ = K.render_hoja(T); sheet_fx(sheet, T); sheet = luz_hoja(sheet)
    pg = sheet.crop((30, 30, K.SW - 30, K.SH - 30)); pw, ph = pg.size; half = ph // 2; top = pg.crop((0, 0, pw, half)); bot = pg.crop((0, half, pw, ph))
    u = clamp((T - t0 - .1) / max(.3, (t1 - t0) - .35)); th = ease(clamp(u * 1.25)) * math.pi; s_ = math.cos(th)
    comp = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); comp.alpha_composite(top, (0, 0))
    if s_ >= 0:
        bb = bot.resize((pw, max(1, int(half * s_)))); bb.alpha_composite(Image.new("RGBA", bb.size, (40, 30, 20, int(60 * (1 - s_))))); comp.alpha_composite(bb, (0, half))
    else:
        hh = max(1, int(half * -s_)); bb = _dorso(pw, hh, int(40 * (1 + s_))); comp.alpha_composite(bb, (0, half - hh))
    if th >= math.pi * .97: comp = comp.crop((0, 0, pw, half))
    d = ImageDraw.Draw(comp, "RGBA"); d.line((0, half - 1, pw, half - 1), fill=(120, 100, 80, 120), width=5)
    sc = .86 - .16 * ease(clamp(u * 1.25 - .15)); spr(c, comp, 540, 900 + 40 * u, sc, -3 + 5 * u)
    chispas(c, T, 540, 900, t0 + .8, 6, 100, 280, 1.0)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_sobre_dentro(T, t0, t1, k, lid):
    c = M.madera().copy(); fold = _dorso(620, 300, 0); ImageDraw.Draw(fold).rectangle((0, 0, 619, 299), outline=(150, 130, 110, 255), width=4)
    u = ease(pr(T, t0, t0 + .9)); u2 = ease(pr(T, t0 + .9, t0 + 1.8))
    spr(c, fold, 540, 520 + 360 * u, 1.0, -4 * (1 - u)); spr(c, M.sobre_cielo(), 540, 980, 1.08, -3)
    spr(c, M.caramelo(), 540 + 100 * (1 - u2), 380 + 540 * u2, 1.2 - .55 * u2, -12 * (1 - u2))
    if u2 > .85: chispas(c, T, 540, 980, t0 + 1.7, 10, 120, 340, 1.2)
    return cam(c, T, t0, t1, k, .5, .52, (1.0, 1.14))
def sh_emi_pag(expr, lag=False):
    return sh_emi(expr, (1.2, 1.45), lagrimas=lag, dark=30)

def sh_bolsillo(T, t0, t1, k, lid):
    c = M.madera().copy(); c.alpha_composite(Image.new("RGBA", (W, H), (30, 14, 20, 60)))
    spr(c, M.bolsillo(), 540, 1000, 1.28, -3 + 2 * math.sin(T * 3))
    u = ease(pr(T, S("N5_caramelo") + .9, S("N5_caramelo") + 2.2)); cy_ = 1010 - 330 * u
    spr(c, M.caramelo(), 540 + 8 * math.sin(T * 6), cy_, 1.25, -14 + 10 * u)
    chispas(c, T, 540, 690, S("N5_caramelo") + 1.8, 8, 100, 240, 1.0)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.15))
def sh_caramelo_mano(T, t0, t1, k, lid):
    c = M.madera().copy(); spr(c, M.caramelo(), 540, 900 + 6 * math.sin(T * 2.4), 2.1, -10 + 3 * math.sin(T * 1.6))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((140, 560, 940, 1240), fill=(180, 255, 214, 60)); c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
    spr(c, C.lapiz_suelto(300), 400, 1450, .9, 8); chispas(c, T, 540, 900, t0 + .1, 6, 160, 330, 1.2)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.15))
def sh_globo_atado(T, t0, t1, k, lid):
    c = M.cielo(T).copy(); g, (sx, sy) = M.globo(); gy = 640 + 10 * math.sin(T * 2.2); u = pr(T, S("N7_globo") + 1.0, S("N7_globo") + 2.6)
    spr(c, g, 540, gy, 1.0, 2 * math.sin(T * 1.6)); spr(c, M.sobre_cielo(), 540, 1180 + 10 * math.sin(T * 2.2), .38 + .04 * u, -4 + 3 * math.sin(T * 1.6))
    d = ImageDraw.Draw(c); d.line((540 + 4, gy + 252, 540, 1180 - 85), fill=(250, 244, 230, 255), width=4)
    emi(c, T, 540, 1680, .9, "hope", lid=lid)
    return cam(c, T, t0, t1, k, .5, .6, (1.0, 1.12))
def sh_cielo_emi(T, t0, t1, k, lid):
    c = M.cielo(T).copy(); emi(c, T, 540, 1650, .95, "hope", lid=lid); d = ImageDraw.Draw(c)
    for i, (x, y) in enumerate(((220, 420), (860, 330), (700, 640))): A.estrella(d, x, y, 18 + 7 * math.sin(T * 3 + i), (255, 236, 160, 255))
    return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.14))
def sh_globo_sube(T, t0, t1, k, lid):
    tr = WI("N7_globo", 16); r = max(0.0, T - tr); up = ease(clamp(r / 1.5)); rise = 1100 * ease(clamp(r / 4.2))
    c = M.cielo(T, dy=rise * .9).copy(); g, (sx, sy) = M.globo(); sc = 1.0 - .5 * clamp(r / 4.5)
    by = 700 - 120 * up + 10 * math.sin(T * 2.2) * (r > 0); bx = 540 + (70 * math.sin(r * 1.2) if r > 0 else 0)
    ey = by + (252 + 100) * sc
    if r > 0:
        for i in range(9):    # estela de chispas
            tt = r - i * .12
            if tt > 0: A.estrella(ImageDraw.Draw(c), bx + 40 * math.sin(tt * 1.2 + 1), by + 260 * sc + i * 46 * sc, max(3, 11 - i), (255, 232, 150, int(255 * (1 - i / 9))))
    spr(c, M.sobre_cielo(), bx + 3, ey, .38 * sc, -4 + 3 * math.sin(T * 1.6)); d = ImageDraw.Draw(c); d.line((bx + 4, by + 252 * sc, bx, ey - 85 * sc), fill=(250, 244, 230, 255), width=4)
    spr(c, g, bx, by, sc, 2 * math.sin(T * 1.6))
    hy = 1680 + 700 * ease(clamp(r / 1.6))        # Emi se queda abajo y sale de cuadro mientras la cámara sigue al globo
    if hy < 2300: emi(c, T, 540, hy, .9, "smile" if r > .2 else "hope", lid=lid)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.04))

def _hearts_n9(c, T, t0, t1): hearts(c, T, WI("N9_dejas", 6) + .05, E("N9_dejas") + 1.0, 540, 1450, 9, 900, 330)
SPEC = {"E1_cielo": [sh_sobre_hook, sh_emi("hope", (1.25, 1.5))],
        "N1_hook": [sh_cuarto_wide, sh_foto, sh_emi("sad", (1.2, 1.45), lagrimas=True)],
        "N2_lapiz": [sh_carta("pt", (1.0, 1.14), fpt=(520, 520), extra=ex_interrogante), sh_lapiz],
        "E7_querida": [sh_carta("tip", (1.55, 1.75))],
        "N8_torcidas": [sh_carta("pt", (1.15, 1.32), fpt=(520, 340)), sh_carta("idx", (1.9, 2.2), fidx=K.I_R), sh_carta("idx", (1.9, 2.1), fidx=K.I_B), sh_carta("pt", (1.5, 1.1), fpt=(520, 430), extra=ex_mano_roja)],
        "E8_extrano": [sh_carta("tip", (1.6, 1.75), extra=ex_corazon_e8), sh_carta("tip", (1.85, 1.6)), sh_carta("pt", (1.15, 1.05), fpt=(560, 860), emi_bot="smile")],
        "E9_mal": [sh_carta("pt", (1.05, 1.18), fpt=(540, 760), emi_bot="sad"), sh_emi("sad", (1.3, 1.6), lagrimas=True)],
        "N9_dejas": [sh_carta("idx", (1.8, 2.0), fidx=K.I_R, extra=ex_goma), sh_carta("pt", (1.6, 1.25), fpt=(520, 430), extra=ex_goma), sh_carta("pt", (1.3, 1.05), fpt=(540, 720), extra=_hearts_n9)],
        "E3_despacito": [sh_foto, sh_emi("hope", (1.3, 1.55), dark=40)],
        "N10_concl": [sh_carta("pt", (1.4, 1.18), fpt=(520, 640)), sh_foto, sh_carta("pt", (1.12, 1.0), fpt=(540, 760), extra=ex_corazones)],
        "E11_firma": [sh_carta("tip", (1.7, 1.9)), sh_carta("pt", (1.1, 1.0), fpt=(540, 820), emi_bot="smile")],
        "N5_caramelo": [sh_bolsillo, sh_caramelo_mano, sh_carta("pt", (1.1, 1.0), fpt=(540, 860), extra=ex_caramelo)],
        "E6_mando": [sh_doblar, sh_sobre_dentro],
        "N7_globo": [sh_globo_atado, sh_globo_sube, sh_foto_fin]}
CUTS = {"N8_torcidas": lambda: [WI("N8_torcidas", 5) - .05, WI("N8_torcidas", 9) - .05, WI("N8_torcidas", 15) - .05],
        "E8_extrano": lambda: [WI("E8_extrano", 2) - .05, WI("E8_extrano", 5) - .05],
        "N9_dejas": lambda: [WI("N9_dejas", 2) - .05, WI("N9_dejas", 5) - .05],
        "N10_concl": lambda: [WI("N10_concl", 3) - .05, WI("N10_concl", 8) - .05],
        "E11_firma": lambda: [WE("E11_firma", 1) + .5],
        }
def build_shots():
    out = []
    for lid in IDS:
        a, b = span(lid); fs = SPEC[lid]
        if lid == "N7_globo":
            cut = WI(lid, 8) - .05; fin = TOTAL - 1.6; mid = a + 2.0; out += [(a, mid, sh_cielo_emi, 0, lid), (mid, cut, fs[0], 1, lid), (cut, fin, fs[1], 0, lid), (fin, TOTAL, fs[2], 0, lid)]; continue
        ts = [a] + (CUTS[lid]() if lid in CUTS else [a + (b - a) * i / len(fs) for i in range(1, len(fs))]) + [b]
        for i, fn in enumerate(fs): out.append((ts[i], ts[i + 1], fn, i, lid))
    res = []
    for sh in out:
        t0, t1, fn, k, lid = sh; m = max(1, math.ceil((t1 - t0) / 2.6)) if lid != "N7_globo" else 1
        for j in range(m): res.append((t0 + (t1 - t0) * j / m, t0 + (t1 - t0) * (j + 1) / m, fn, k + j, lid))
    return res
SHOTS = build_shots(); SHOTS[-1] = (SHOTS[-1][0], TOTAL, *SHOTS[-1][2:])
SHAKES += [(WI("N8_torcidas", 8) + .3, 14, .4), (WI("N8_torcidas", 14) + .35, 7, .25), (WI("E9_mal", 3), 9, .35), (WI("N7_globo", 16), 5, .3)]
PUNCH += [(S("E1_cielo") + .0, .05), (WI("N8_torcidas", 8) + .3, .05), (WI("N9_dejas", 6), .05), (WI("N10_concl", 10), .045), (WI("E11_firma", 1) + .1, .05), (WI("N7_globo", 16), .05)]
def _lut():
    out = []
    for ch, g in enumerate((1.035, 1.0, .93)):
        for i in range(256):
            x = i / 255; y = x + .16 * (x - .5) * (1 - abs(2 * x - 1)); y = .018 + .975 * y; out.append(int(max(0, min(255, 255 * min(1, y * g)))))
    return out
GRADE = _lut()
_gr = np.random.RandomState(5); GRAIN = [Image.fromarray(np.clip(_gr.normal(6, 3.2, (H, W)), 0, 255).astype(np.uint8), "L").convert("RGB") for _ in range(6)]
def post(c, T, t0, t1):
    c = c.convert("RGB"); sm = c.resize((270, 480), Image.BILINEAR); br = sm.point(lambda v: max(0, v - 172) * 4).filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BILINEAR)
    c = ImageChops.screen(c, br.point(lambda v: int(v * .5))).point(GRADE)
    u = None
    if t0 > 0 and T - t0 < .11: u = 1 - (T - t0) / .11
    elif t1 < TOTAL and t1 - T < .06: u = (1 - (t1 - T) / .06) * .7
    if u:
        d = 1 if int(t0 * 10) % 2 == 0 else -1; amt = int(86 * u * u); acc = c
        for i in range(1, 6): acc = Image.blend(acc, ImageChops.offset(c, d * amt * i // 5, 0), 1 / (i + 1))
        c = acc
    return ImageChops.add(c, GRAIN[int(T * 30) % 6], 1, -6).convert("RGBA")
def frame(T):
    for t0, t1, fn, k, lid in SHOTS:
        if t0 <= T < t1 or (t1 == TOTAL and T >= t0): break
    c = fn(T, t0, t1, k, lid)
    if T - t0 < .12 and t0 > 0: c.alpha_composite(Image.new("RGBA", (W, H), (255, 244, 220, int(50 * (1 - (T - t0) / .12)))))
    c = apply_cam_fx(c, T); c.alpha_composite(VIGN)
    fl = int(14 + 10 * math.sin(T * 3.7) + 6 * math.sin(T * 9.1)); c.alpha_composite(Image.new("RGBA", (W, H), (255, 190, 110, max(0, fl))))
    draw_motes(c, T); c = post(c, T, t0, t1); banner(c, T); draw_caption(c, T); return c.convert("RGB")

def pipe(path):
    return subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p", "-r", str(FPS), path], stdin=subprocess.PIPE)
def render_scene(i):
    t0, t1 = SHOTS[i][0], SHOTS[i][1]; f0 = int(round(t0 * FPS)); f1 = int(round(t1 * FPS)) if i < len(SHOTS) - 1 else int(TOTAL * FPS)
    tmp = os.path.join(TMP, f"s{i:02d}.tmp.mp4"); p = pipe(tmp)
    for f in range(f0, f1): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.rename(tmp, os.path.join(TMP, f"s{i:02d}.mp4"))
if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "still":
        for t in sys.argv[2:]: frame(float(t)).save(os.path.join(TMP, f"f_{float(t):06.2f}.jpg"), quality=88)
    elif cmd == "info":
        print("TOTAL", TOTAL, "shots", len(SHOTS))
        for t0, t1, fn, k, lid in SHOTS: print(f"{t0:6.2f} {t1:6.2f} {lid} {getattr(fn,'__name__','?')}")
    elif cmd == "scenes":
        from multiprocessing import Pool
        ids = [int(x) for x in sys.argv[2:]] or list(range(len(SHOTS)))
        with Pool(min(4, os.cpu_count() or 2)) as pl: pl.map(render_scene, ids)
        with open(os.path.join(TMP, "list.txt"), "w") as fh:
            for i in range(len(SHOTS)): fh.write(f"file 's{i:02d}.mp4'\n")
