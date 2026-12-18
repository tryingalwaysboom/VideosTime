"""Video suelto «Para ti, te kiero» (madre narradora, no sale). Uso: python3 render_dn19.py still 3 12.5 | scenes | info"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_dn19"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dn19")
sys.path.insert(0, HERE)
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py")); R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import art as A
import art_c as C
import art_n8 as AN
import art_n9 as AM
import art_m2 as M
from art import font, F_ANTON, F_AND, F_BAL, W, H
TMP = os.path.join(HERE, "tmp_dn19"); os.makedirs(TMP, exist_ok=True); FPS = 30
ease, clamp, back = R.ease, R.clamp, R.back

# ================================================================= «Mateo oyó a Papá Noel» — espacios y dibujos propios
R.GAP.clear()
IDL = [l[0] for l in R.LINEAS]
BASE = {k: .12 for k in IDL}; BASE[IDL[0]] = .08
FLEXW = {k: 1.0 for k in IDL[1:]}
COLA = .12; LAST = IDL[-1]
R.GAP.update(BASE); _tl, _ = R.timeline(); _fin = _tl[LAST][1] - .1 + COLA
OBJ = max(62.0, float(math.ceil(_fin + .05))); _extra = (OBJ - COLA) - (_tl[LAST][1] - .1)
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
OLN = (20, 14, 34); YEL = (255, 214, 84)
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
def draw_caption_v4(c, T):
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
    bw = min(bw, bg.width); bh = min(bh, bg.height); x0 = max(0, min(bg.width - bw, x0)); y0 = max(0, min(bg.height - bh, y0)); return bg.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + bw - 1e-3, y0 + bh - 1e-3)).convert("RGBA")
def spr(c, im, cx, cy, s=1.0, rot=0, alpha=1.0):
    s = s / im.info.get("q", 1)
    if abs(s - 1) > 1e-6: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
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
    dx, dy = shake_off(T); z = punch_z(T)
    if abs(z - 1) < 1e-3 and dx == 0 and dy == 0: return c
    return c.transform((W, H), Image.AFFINE, (1 / z, 0, W / 2 - dx - W / (2 * z), 0, 1 / z, H / 2 - dy - H / (2 * z)), resample=Image.BICUBIC)
_vg = Image.new("L", (W, H), 0); ImageDraw.Draw(_vg).ellipse((-240, 60, W + 240, H - 60), fill=255); _vg = _vg.filter(ImageFilter.GaussianBlur(190))
VIGN = Image.new("RGBA", (W, H), (24, 10, 30, 0)); VIGN.putalpha(Image.eval(_vg, lambda v: 135 - v * 135 // 255))
def tears(c, T, cx, cy, s, t_on, strength=1.0):
    if T < t_on: return
    d = ImageDraw.Draw(c, "RGBA")
    for si, sx in enumerate((-75, 75)):
        for j in range(2):
            ph = ((T - t_on) * .9 + j * .5 + si * .22) % 1.0; x = cx + sx * s + (-4 if sx < 0 else 4) * s * ph; y0 = cy + 2 * s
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
    d = ImageDraw.Draw(c, "RGBA"); d.rounded_rectangle((x - 24 * s, y - 4, x + 24 * s, y + 132 * s), 8, fill=(250, 240, 220, 255), outline=(29, 22, 48, 255), width=6)
    d.rectangle((x - 4, y - 22 * s, x + 4, y - 3), fill=(29, 22, 48, 255)); fl = 1 + .12 * math.sin(T * 17) + .06 * math.sin(T * 29)
    d.ellipse((x - 20 * s * fl, y - 84 * s * fl, x + 20 * s * fl, y - 14 * s), fill=(255, 150, 50, 255), outline=(29, 22, 48, 255), width=5); d.ellipse((x - 10 * s, y - 56 * s * fl, x + 10 * s, y - 16 * s), fill=(255, 226, 120, 255))

def camf(bg, fx, fy, z, sx=540, sy=840):
    bw, bh = W / z, H / z; x0 = max(0, min(W - bw, fx - sx / z)); y0 = max(0, min(H - bh, fy - sy / z))
    return bg.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + bw, y0 + bh)).convert("RGBA")
def hearts(c, T, t0, t1, x, y, n=7, up=420, sp=90):
    if not (t0 <= T < t1): return
    d = ImageDraw.Draw(c, "RGBA"); u = (T - t0) / (t1 - t0)
    for i in range(n):
        ph = (u * 1.4 + i / n) % 1.0; xx = x + sp * math.sin(i * 2.1 + ph * 5) * (.5 + ph); yy = y - up * ph; a = int(255 * (1 - ph) ** .7 * min(1, ph * 8))
        s = 17 + 9 * ((i * 37) % 5) / 4; pts = [(xx + s * 1.0 * math.sin(t) ** 3, yy - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in [j / 30 * 2 * math.pi for j in range(31)]]
        d.polygon(pts, fill=(236, 90, 120, int(a * .85)))

def bg_plain(a, b):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    for y in range(0, H, 8): t = y / H; d.rectangle((0, y, W, y + 8), fill=tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,))
    return im
TAGOVR = [None]
def tag_old(c, text, x, y, col=(232, 72, 59), rot=-6, size=60):
    if TAGOVR[0]: text = TAGOVR[0]; size = min(int(size), 66 if len(text) < 17 else 54)
    size = int(size)
    f = font(F_ANTON, size); w = ImageDraw.Draw(c).textlength(text, font=f) + 60; im = Image.new("RGBA", (int(w), size + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 20, fill=col + (255,), outline=(29, 22, 48, 255), width=6); d.text((im.width / 2, im.height / 2 + 2), text, font=f, fill=(255, 255, 255, 255), anchor="mm")
    spr(c, im, x, y, 1.0, rot)
_MC = {}
def mimg(name):
    if name not in _MC:
        im = Image.open(os.path.join(HERE, "..", "mateo30", "layers", name + ".png")).convert("RGBA"); im.info["q"] = 2; _MC[name] = im
    return _MC[name]
_ENV = {}
def _env(lid):
    if lid not in _ENV:
        import numpy as np
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "voz_dn19", lid + ".wav"), "-f", "f32le", "-ac", "1", "-ar", "8000", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, dtype=np.float32); n = int(8000 * .02); m = len(x) // n
        e = np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1)); p = np.percentile(e, 92) + 1e-9; lv = np.clip(e / p, 0, 1.2)
        k = np.array([.25, .5, .25]); lv = np.convolve(lv, k, mode="same"); _ENV[lid] = lv
    return _ENV[lid]
def mouth_lvl(lid, T):
    lv = _env(lid); u = (T - S(lid)) / .02
    if u < 0 or u >= len(lv) - 1: return 0.0
    i = int(u); f = u - i; return float(lv[i] * (1 - f) + lv[i + 1] * f)
def draw_mouth(c, ox, oy, s, lvl):
    d = ImageDraw.Draw(c); w = 26 * s
    if lvl < .14: d.line((ox - w * .8, oy + 4 * s, ox + w * .8, oy + 4 * s), fill=OLN, width=max(4, int(8 * s))); return
    m = (8 + 34 * min(1.0, lvl)) * s
    d.ellipse((ox - w, oy - 4 * s, ox + w, oy + m), fill=(110, 25, 40), outline=OLN, width=max(4, int(6 * s)))
    if m > 24 * s: d.ellipse((ox - w * .5, oy + m * .5, ox + w * .5, oy + m - 3 * s), fill=(225, 100, 110))
def ojos_cerrados(c, hx, hy, s):
    d = ImageDraw.Draw(c)
    for ex in (-75.5, 75.5):
        x, y = hx + ex * s, hy - 22 * s; d.ellipse((x - 46 * s, y - 44 * s, x + 46 * s, y + 44 * s), fill=(243, 194, 155)); d.line((x - 34 * s, y + 6 * s, x + 34 * s, y + 6 * s), fill=OLN, width=max(3, int(7 * s)))
def mateo(c, T, cx, cy, s, kind="feliz", lid=None, rot=0.0, bob=True, ojos=False):
    lid = lid or cur_line(T); tk = WHO[lid] == "K" and talk(lid, T); by = cy + (7 * math.sin(T * 3.4) if bob else 0); z = s * (1 + .012 * math.sin(T * 2.2))
    spr(c, mimg(f"mateo_{kind}_hab" if tk else f"mateo_{kind}"), cx, by, z, rot + 1.0 * math.sin(T * 1.3)); hx, hy = cx, by - 498 * z
    if tk: draw_mouth(c, hx, hy + 150 * z, z, mouth_lvl(lid, T))
    if ojos: ojos_cerrados(c, hx, hy, z)
    elif not tk and kind in ("neutral", "timido") and (T % 3.7) < .11: ojos_cerrados(c, hx, hy, z)

def qmark(c, x, y, size=220, T=0, col=YEL):
    ImageDraw.Draw(c).text((x, y + 8 * math.sin(T * 5)), "?", font=font(F_ANTON, size), fill=col, anchor="mm", stroke_width=12, stroke_fill=OLN)
def LET(c, kind, mood, x, y, s, T, ph=0.0, brazos="abajo", amp=3.0):
    bob = 10 * math.sin(T * 4 + ph); rot = amp * math.sin(T * 3 + ph); blink = ((T + ph) % 3.3) < .12
    spr(c, AN.letra(kind, mood, 0, blink, brazos), x, y + bob, s, rot)
def MAT(c, T, lid, kind, x=540, cy=1130, s=.8, **kw): mateo(c, T, x, cy, s, kind, lid, **kw)
FOND = lambda n, v=0: AN.fondo(n, v).copy()
def rayos(c, T, x, y, r0, r1, n=14, col=(255, 240, 170, 200)):
    d = ImageDraw.Draw(c, "RGBA")
    for i in range(n):
        a = i * 6.283 / n + T * .6; d.line((x + math.cos(a) * r0, y + math.sin(a) * r0, x + math.cos(a) * r1, y + math.sin(a) * r1), fill=col, width=14)
def papel_con(c, im, x, y, s=1.0, rot=0): spr(c, im, x, y, s, rot)

# ---------------------------------------------------------------- planos (cocina de noche / mañana; mamá + Mateo)
corazon = AM.corazon
RED = (226, 72, 74); BLU = (63, 127, 208); ORGC = (242, 140, 40); GRN = (80, 190, 120)
def room(noche=True, dark=0.0):
    c = AM.cocina(noche, True).copy()
    if dark > 0: c.alpha_composite(Image.new("RGBA", (W, H), (6, 6, 22, int(255 * dark))))
    return c
_MF = {}
def mesa(c, noche=True, dark=0.0):
    if noche not in _MF:
        full = AM.cocina(noche, True); o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); o.paste(full.crop((0, 1262, W, H)), (0, 1262)); _MF[noche] = o
    c.alpha_composite(_MF[noche])
    if dark > 0: c.alpha_composite(Image.new("RGBA", (W, H), (6, 6, 22, int(255 * dark))))   # (solo la mesa se oscurece con el resto en shots que lo piden)
def mom(c, T, mood, x, hy, s, mo=0, rot=0, flip=False, bob=True):
    im = AM.mama(mood, mo)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    spr(c, im, x, hy + 90 * s + (6 * math.sin(T * 2.6) if bob else 0), s, rot)
def mat(c, T, lid, kind, x, hy, s, **kw): mateo(c, T, x, hy + 498 * s, s, kind, lid, **kw)
def lagrimas(c, T, hx, hy, s, t_on, dx=75.5, dy=-22):
    if T < t_on: return
    d = ImageDraw.Draw(c, "RGBA")
    for si, sx in enumerate((-dx, dx)):
        for j in range(2):
            ph = ((T - t_on) * .9 + j * .5 + si * .22) % 1.0; x = hx + sx * s + (-4 if sx < 0 else 4) * s * ph; y0 = hy + dy * s + 44 * s
            y = y0 + 210 * s * ph * ph * 1.2; r = (14 - 6 * ph) * s; a = int(235 * (1 - ph ** 3))
            d.line((x, y0, x, y), fill=(150, 205, 250, int(a * .45)), width=max(2, int(7 * s)))
            d.ellipse((x - r, y - r, x + r, y + r * 1.35), fill=(160, 214, 252, a)); d.ellipse((x - r * .5, y - r * .7, x - r * .05, y - r * .2), fill=(255, 255, 255, a))
_CD = {}
def cuad(filas=4, gris=0.0, chueca=True):
    key = (filas, round(gris, 1), chueca)
    if key not in _CD: _CD[key] = AM.cuaderno_m(900, 1100, filas, gris, chueca)
    return _CD[key]
_BC = {}
def base_card(w, h):
    if (w, h) not in _BC: _BC[(w, h)] = AN.cuaderno(w, h)
    return _BC[(w, h)]
def card_M(alpha=1.0, tilt=-6, size=520, col=(60, 80, 150), w=900, h=700, sombra=0.0):
    im = base_card(w, h).copy()
    if sombra > 0:
        sm = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(sm).ellipse((140, 120, w - 140, h - 120), fill=(110, 110, 120, int(120 * sombra))); im.alpha_composite(sm.filter(ImageFilter.GaussianBlur(34)))
    t = Image.new("RGBA", (700, 700), (0, 0, 0, 0)); ImageDraw.Draw(t).text((350, 420), "M", font=AN.hand(size), fill=col + (int(255 * alpha),), anchor="mm")
    t = t.rotate(tilt, resample=Image.BICUBIC); im.alpha_composite(t, (w // 2 - 350, h // 2 - 350 + 10)); return im
def oscuro(c, a, col=(6, 6, 22)): c.alpha_composite(Image.new("RGBA", (W, H), col + (int(255 * a),)))
def burbuja(c, x, y, s, T, fillc=(255, 255, 255)):
    im = Image.new("RGBA", (620, 480), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, 610, 360), 80, fill=fillc + (255,), outline=OLN, width=10); d.polygon([(130, 350), (230, 350), (110, 460)], fill=fillc + (255,), outline=OLN); d.rectangle((136, 344, 226, 356), fill=fillc + (255,))
    for i in range(3): yy = 185 - 26 * max(0, math.sin(T * 7 - i * .9)); d.ellipse((190 + i * 120 - 30, yy - 30, 190 + i * 120 + 30, yy + 30), fill=(63, 127, 208, 255))
    spr(c, im, x, y, s, 0)
def sol_rayos(c, T, x, y, n=12):
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    for i in range(n):
        a = i * 6.283 / n + T * .15; d.polygon([(x, y), (x + math.cos(a - .07) * 1500, y + math.sin(a - .07) * 1500), (x + math.cos(a + .07) * 1500, y + math.sin(a + .07) * 1500)], fill=(255, 236, 160, 34))
    c.alpha_composite(o)
def cora_rota(c, x, y, s, T, t_rompe):
    sh = 0 if T < t_rompe else 9 * math.sin(T * 60) * max(0, 1 - (T - t_rompe) * 2.2); d = ImageDraw.Draw(c, "RGBA")
    pts = [(x + sh + s * math.sin(t) ** 3, y - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in [j / 40 * 2 * math.pi for j in range(41)]]
    d.polygon(pts, fill=(236, 90, 120, 255), outline=OLN)
    if T >= t_rompe:
        u = pr(T, t_rompe, t_rompe + .25); zz = [(x + sh, y - s * .95), (x + sh - s * .22, y - s * .5), (x + sh + s * .2, y - s * .15), (x + sh - s * .18, y + s * .3), (x + sh + s * .05, y + s * .75)]
        d.line(zz[:max(2, int(len(zz) * u + .5))], fill=OLN, width=14)
def mom_pecho(c, T, mood, x, hy, s, hand=True):
    mom(c, T, mood, x, hy, s)
    if hand: spr(c, AM.mama_manos_pecho(), x, hy + 90 * s + 280 * s, s, 0)

# ---- 1. gancho: Mateo enfadado enorme + "DÍA 1"
def _cuarto():
    if "cuarto" not in _MC:
        im = Image.open(os.path.join(HERE, "..", "mateo30", "layers", "bg_cuarto.png")).convert("RGB").resize((W, H), Image.BILINEAR); im.putalpha(255); _MC["cuarto"] = im
    return _MC["cuarto"]
# ======================================================= shots (POV madre: ella no sale; solo sus manos / el celular)
SKINC = (244, 192, 152); SKINS = (222, 160, 122)
def cuarto_n(dark=.3):
    c = _cuarto().copy(); oscuro(c, dark); return c
def hoja(w=900, h=700): return base_card(w, h).copy()
def hand_txt(im, x, y, txt, sz, col, rot=0, anchor="mm"):
    t = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(t).text((x, y), txt, font=AN.hand(sz), fill=col + (255,), anchor=anchor)
    if rot: t = t.rotate(rot, resample=Image.BICUBIC, center=(x, y))
    im.alpha_composite(t)
def letraB(w, h, p1=1.0, p2=1.0, p3=1.0, tilt=0.0, cols=((63, 127, 208), (242, 140, 40), (80, 190, 120)), th=30):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); sx = .30 * w
    if p1 > 0: d.line((sx, .12 * h, sx, .12 * h + .76 * h * p1), fill=cols[0] + (255,), width=th); d.ellipse((sx - th / 2, .12 * h - th / 2, sx + th / 2, .12 * h + th / 2), fill=cols[0] + (255,))
    if p2 > 0: d.arc((sx - .30 * w, .12 * h, sx + .30 * w, .50 * h), -90, -90 + 180 * p2, fill=cols[1] + (255,), width=th)
    if p3 > 0: d.arc((sx - .36 * w, .50 * h, sx + .36 * w, .88 * h), -90, -90 + 180 * p3, fill=cols[2] + (255,), width=th)
    return im.rotate(tilt, resample=Image.BICUBIC) if tilt else im
def pag_B(rows=1, tilt=-5, smudge=False, n=3, col=(60, 80, 150)):
    im = hoja(); d = ImageDraw.Draw(im)
    if smudge:
        sm = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sm).ellipse((140, 120, 760, 580), fill=(120, 120, 130, 90)); im.alpha_composite(sm.filter(ImageFilter.GaussianBlur(30)))
    for r in range(rows):
        for i in range(n):
            y = 350 if rows == 1 else 190 + r * 190
            hand_txt(im, 230 + i * 220 if rows > 1 else 300 + i * 300, y, "B", 150 if rows > 1 else 330, col, tilt + (i * 3 - 3) * (1 if r % 2 else -1))
    return im
def phone(c, T, x, y, s=1.0, on=1.0, bubbles=True, rot=-4):
    w, h = 330, 640; im = Image.new("RGBA", (w + 300, h + 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ox, oy = 150, 40
    d.rounded_rectangle((ox, oy, ox + w, oy + h), 46, fill=(30, 30, 44, 255)); sc = int(255 * on)
    d.rounded_rectangle((ox + 14, oy + 14, ox + w - 14, oy + h - 14), 36, fill=(40 + int(190 * on), 50 + int(190 * on), 70 + int(170 * on), 255))
    if bubbles and on > .2:
        for i, (tx, a) in enumerate((("AHORITA", 1), ("ahorita…", 0), ("ya voy", 1))):
            yy = oy + 80 + i * 130; xx = ox + (w - 190 if a else 30)
            d.rounded_rectangle((xx, yy, xx + 160, yy + 80), 28, fill=(90, 190, 120, 255) if a else (255, 255, 255, 255)); d.text((xx + 80, yy + 40), tx, font=font(F_AND, 26), fill=(20, 30, 40, 255), anchor="mm")
    for sg in (-1, 1):   # manos sin contorno sujetando el movil por los lados
        cx = ox + (10 if sg < 0 else w - 10)
        d.ellipse((cx - 70, oy + h - 340, cx + 70, oy + h - 60), fill=SKINC + (255,)); d.ellipse((cx - 50, oy + h - 150, cx + 50, oy + h + 40), fill=SKINS + (255,))
        d.ellipse((cx + (-5 if sg < 0 else -75), oy + h - 520, cx + (75 if sg < 0 else 5), oy + h - 330), fill=SKINC + (255,))
        for i in range(3): d.ellipse((cx + sg * 40 - 26, oy + h - 300 + i * 70, cx + sg * 40 + 26, oy + h - 230 + i * 70), fill=SKINS + (140,))
    spr(c, im, x, y, s, rot)
def mano(c, x, y, s=1.0, rot=0):
    im = Image.new("RGBA", (260, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((70, 140, 190, 520), 60, fill=SKINC + (255,)); d.ellipse((40, 40, 220, 220), fill=SKINC + (255,))
    for i in range(4): d.rounded_rectangle((52 + i * 42, 0, 88 + i * 42, 120 - (10 if i in (0, 3) else 0)), 18, fill=SKINC + (255,))
    d.ellipse((140, 150, 250, 250), fill=SKINC + (255,)); d.rounded_rectangle((100, 270, 150, 520), 24, fill=SKINS + (110,)); spr(c, im, x, y, s, rot)
def lapiz_rojo(w, h):
    im = hoja(w, h); hand_txt(im, w / 2, h / 2 - 20, "LETRA", 150, (214, 50, 56), -6); hand_txt(im, w / 2, h / 2 + 130, "FEA", 190, (214, 50, 56), -6); return im
CK = lambda: AN.equis(220)
# ---- «El sobre de la abuela» P1: dibujos propios
def heart_pts(x, y, s): return [(x + s * math.sin(t) ** 3, y - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in [j / 30 * 2 * math.pi for j in range(31)]]
def shoe(c, x, y, s=1.0, rot=0, col=(226, 84, 74)):
    im = Image.new("RGBA", (540, 340), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(40, 236), (52, 104), (176, 70), (258, 138), (410, 180), (506, 236)], fill=col + (255,), outline=OLN); d.line([(40, 236), (52, 104), (176, 70), (258, 138), (410, 180), (506, 236)], fill=OLN, width=7)
    d.ellipse((330, 150, 520, 262), fill=(244, 130, 120, 255), outline=OLN, width=6)
    for i in range(3): d.line((176 + i * 36, 112 + i * 20, 226 + i * 36, 92 + i * 20), fill=(255, 255, 255, 255), width=10)
    d.rounded_rectangle((24, 222, 512, 300), 34, fill=(246, 246, 246, 255), outline=OLN, width=7); d.line((60, 266, 480, 266), fill=(200, 200, 210, 255), width=6)
    spr(c, im, x, y, s, rot)
def sock(c, x, y, s=1.0, rot=0, c1=(120, 200, 140), c2=(255, 214, 84)):
    im = Image.new("RGBA", (330, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((80, 14, 214, 290), 30, fill=c1 + (255,), outline=OLN, width=7); d.rounded_rectangle((80, 200, 312, 356), 72, fill=c1 + (255,), outline=OLN, width=7); d.rectangle((87, 208, 207, 282), fill=c1 + (255,))
    for yy in (58, 112): d.rectangle((88, yy, 206, yy + 26), fill=c2 + (255,))
    d.rounded_rectangle((80, 14, 214, 56), 20, fill=c2 + (255,), outline=OLN, width=7)
    spr(c, im, x, y, s, rot)
def regalo(c, x, y, s=1.0, rot=0):
    im = Image.new("RGBA", (340, 340), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 130, 300, 320), 16, fill=(226, 72, 74, 255), outline=OLN, width=8); d.rounded_rectangle((20, 92, 320, 158), 16, fill=(246, 100, 100, 255), outline=OLN, width=8); d.rectangle((152, 92, 188, 320), fill=(255, 214, 84, 255), outline=OLN, width=5)
    d.ellipse((92, 20, 172, 96), fill=(255, 214, 84, 255), outline=OLN, width=6); d.ellipse((168, 20, 248, 96), fill=(255, 214, 84, 255), outline=OLN, width=6); spr(c, im, x, y, s, rot)
def escudo(c, x, y, s=1.0, rot=0):
    im = Image.new("RGBA", (340, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(im); pts = [(170, 10), (316, 64), (304, 236), (170, 386), (36, 236), (24, 64)]
    d.polygon(pts, fill=(63, 127, 208, 255)); d.line(pts + [pts[0]], fill=OLN, width=9); d.polygon(heart_pts(170, 215, 95), fill=(255, 255, 255, 255)); spr(c, im, x, y, s, rot)
def banco(c, x, y, s=1.0, who="HUGO"):
    im = Image.new("RGBA", (580, 480), (0, 0, 0, 0)); d = ImageDraw.Draw(im); G = (150, 150, 172, 255)
    d.rectangle((48, 150, 80, 440), fill=(110, 80, 56, 255), outline=OLN, width=5); d.rectangle((500, 150, 532, 440), fill=(110, 80, 56, 255), outline=OLN, width=5)
    for yy in (150, 214): d.rounded_rectangle((20, yy, 560, yy + 46), 12, fill=(190, 140, 92, 255), outline=OLN, width=6)
    d.rounded_rectangle((250, 76, 350, 176), 50, fill=G, outline=OLN, width=6); d.rounded_rectangle((226, 150, 374, 336), 46, fill=G, outline=OLN, width=6)
    d.rounded_rectangle((226, 300, 460, 346), 22, fill=G, outline=OLN, width=6); d.rounded_rectangle((420, 300, 468, 440), 20, fill=G, outline=OLN, width=6)
    d.rounded_rectangle((20, 322, 560, 372), 12, fill=(160, 110, 70, 255), outline=OLN, width=6); spr(c, im, x, y, s, 0)
def mochila_roja(c, x, y, s=1.0, rot=0):
    bp = Image.new("RGBA", (420, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(bp); d.rounded_rectangle((20, 80, 400, 510), 110, fill=(226, 72, 74, 255), outline=OLN, width=10); d.rounded_rectangle((70, 270, 350, 450), 50, fill=(190, 50, 58, 255), outline=OLN, width=6); spr(c, bp, x, y, s, rot)
def mochila_azul(c, x, y, s=1.0, rot=0):
    bp = Image.new("RGBA", (420, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(bp); d.rounded_rectangle((20, 80, 400, 510), 110, fill=(63, 127, 208, 255), outline=OLN, width=10); d.rounded_rectangle((70, 270, 350, 450), 50, fill=(44, 98, 168, 255), outline=OLN, width=6)
    d.text((210, 360), "HUGO", font=font(F_ANTON, 80), fill=(255, 255, 255, 255), anchor="mm"); spr(c, bp, x, y, s, rot)
def nota_maestra(T, lid):
    im = hoja(); d = ImageDraw.Draw(im); f = AN.hand(88); RD = (190, 40, 50); BL = (60, 80, 150)
    lines = [["Hugo", "escondió"], ["el", "calcetín", "y", "el"], ["zapato", "de", "Mateo"], ["en", "su", "mochila."]]; wi = 0
    d.text((450, 60), "Nota de la maestra", font=AN.hand(54), fill=(120, 120, 140, 255), anchor="mm")
    for li, ws in enumerate(lines):
        y = 190 + li * 125; sp = d.textlength(" ", font=f) + 10; tot = sum(d.textlength(w, font=f) for w in ws) + sp * (len(ws) - 1); x = 450 - tot / 2
        for w in ws:
            if T >= WI(lid, wi) - .05: d.text((x, y), w, font=f, fill=(RD if w in ("Hugo", "escondió") else (BL if w == "Mateo" else (60, 70, 110))) + (255,), anchor="lm")
            x += d.textlength(w, font=f) + sp; wi += 1
    return im
def card_truco2(T, t0, s1, s2):
    w, h = 860, 860; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 36, fill=(255, 250, 235, 255), outline=(29, 22, 48, 255), width=8)
    d.rounded_rectangle((0, 0, w - 1, 120), 36, fill=(63, 130, 150, 255)); d.rectangle((0, 70, w - 1, 120), fill=(63, 130, 150, 255)); d.line((0, 120, w, 120), fill=(29, 22, 48, 255), width=6)
    d.text((w / 2, 62), "TRUCO", font=font(F_ANTON, 78), fill=(255, 255, 255, 255), anchor="mm")
    d.text((w / 2, 190), "Si te cuenta algo que duele", font=AN.hand(54), fill=(60, 70, 110, 255), anchor="mm"); d.text((w / 2, 250), "como si fuera bonito:", font=AN.hand(54), fill=(60, 70, 110, 255), anchor="mm")
    for i, (u, txt, col) in enumerate(((back(clamp(s1)), "1  NO CORRIJAS", (226, 72, 74)), (back(clamp(s2)), "2  REPITE SU ÚLTIMA FRASE, DESPACIO", (63, 127, 208)))):
        if u > .02:
            y0 = 330 + i * 230; d.rounded_rectangle((60, y0, 800, y0 + 190), 34, fill=col + (255,), outline=(29, 22, 48, 255), width=6)
            if i == 0: d.text((430, y0 + 95), txt, font=font(F_ANTON, 78), fill=(255, 255, 255, 255), anchor="mm")
            else: d.text((430, y0 + 60), "2  REPITE SU", font=font(F_ANTON, 66), fill=(255, 255, 255, 255), anchor="mm"); d.text((430, y0 + 130), "ÚLTIMA FRASE, DESPACIO", font=font(F_ANTON, 66), fill=(255, 255, 255, 255), anchor="mm")
    return im
# ===== REBRAND: espacios y rotulación nuevos, personajes de la serie
Q = 2
def newc(w, h): return Image.new("RGBA", (int(w * Q), int(h * Q)), (0, 0, 0, 0))
def fin(im): return im.resize((im.width // Q, im.height // Q), Image.LANCZOS)
F_POP = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
SKN = (240, 190, 152); SKS = (214, 160, 124); ASK = (236, 196, 168); ASS = (208, 166, 138)
LIL = (176, 150, 205); LILD = (146, 120, 178)
_FC = {}
class Pn:
    def __init__(s, w, h): s.w, s.h = w, h; s.im = newc(w, h); s.d = ImageDraw.Draw(s.im)
    def ell(s, b, f): s.d.ellipse([v * Q for v in b], fill=f)
    def rr(s, b, r, f): s.d.rounded_rectangle([v * Q for v in b], r * Q, fill=f)
    def rect(s, b, f): s.d.rectangle([v * Q for v in b], fill=f)
    def poly(s, p, f): s.d.polygon([(x * Q, y * Q) for x, y in p], fill=f)
    def line(s, p, f, w): s.d.line([(x * Q, y * Q) for x, y in p], fill=f, width=max(1, int(w * Q)), joint="curve")
    def cap(s, p, f, w):
        s.line(p, f, w)
        for x, y in (p[0], p[-1]): s.ell((x - w / 2, y - w / 2, x + w / 2, y + w / 2), f)
    def arc(s, b, a0, a1, f, w): s.d.arc([v * Q for v in b], a0, a1, fill=f, width=max(1, int(w * Q)))
    def done(s): return fin(s.im)
_SHC = {}
def shd(im, key, off=14, blur=16, al=95):
    """sprite con sombra suave de recorte de papel (cacheado)."""
    if key in _SHC: return _SHC[key]
    pad = blur * 3 + off; w, h = im.width + 2 * pad, im.height + 2 * pad; out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    a = Image.new("L", (w, h), 0); a.paste(im.getchannel("A"), (pad, pad + off)); a = a.filter(ImageFilter.GaussianBlur(blur))
    sh = Image.new("RGBA", (w, h), (30, 18, 40, 0)); sh.putalpha(a.point(lambda v: int(v * al / 255))); out.alpha_composite(sh); out.alpha_composite(im, (pad, pad)); _SHC[key] = out; return out
def put(c, im, cx, cy, s=1.0, rot=0, key=None, alpha=1.0, **kw):
    if key: im = shd(im, key, **kw)
    if abs(s - 1) > 1e-6: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
    if rot: im = im.rotate(rot, resample=Image.BILINEAR, expand=True)
    if alpha < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def OV(c, fn):
    o = Image.new('RGBA', c.size, (0, 0, 0, 0)); fn(ImageDraw.Draw(o)); c.alpha_composite(o)
def lerp(a, b, u): return tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(len(a)))
def vgrad(w, h, c0, c1):
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    for y in range(h): d.line((0, y, w, y), fill=lerp(c0, c1, y / max(1, h - 1)) + (255,))
    return im
def glow(c, x, y, r, col=(255, 200, 110), a=120):
    g = Image.new("RGBA", (int(r * 2.2), int(r * 2.2)), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for i in range(8): rr_ = r * (1 - i / 8); d.ellipse((g.width / 2 - rr_, g.height / 2 - rr_, g.width / 2 + rr_, g.height / 2 + rr_), fill=col + (int(a / 8 + a * i / 40),))
    g = g.filter(ImageFilter.GaussianBlur(r / 6)); c.alpha_composite(g, (int(x - g.width / 2), int(y - g.height / 2)))
_BG = {}
def bg_day():
    if "day" in _BG: return _BG["day"].copy()
    c = vgrad(W, H, (250, 230, 204), (240, 210, 178)); d = ImageDraw.Draw(c, "RGBA")
    OV(c, lambda o: [o.rectangle((x, 0, x + 38, H), fill=(255, 255, 255, 40)) for x in range(0, W, 90)])
    d.rectangle((0, 1040, W, 1560), fill=(212, 158, 120, 255)); d.rectangle((0, 1030, W, 1046), fill=(236, 196, 160, 255))
    for x in range(40, W, 260): d.rounded_rectangle((x, 1090, x + 200, 1500), 16, outline=(236, 196, 160, 255), width=8)
    d.rectangle((0, 1560, W, 1600), fill=(246, 232, 214, 255))
    fl = vgrad(W, H - 1600, (170, 116, 80), (132, 86, 60)); c.alpha_composite(fl, (0, 1600)); d = ImageDraw.Draw(c, "RGBA")
    OV(c, lambda o: [o.line((x, 1600, x - 120 + (x - 540) * .25, H), fill=(100, 64, 44, 120), width=4) for x in range(-200, W + 200, 150)])
    d.ellipse((-60, 1740, W + 60, 1900), fill=(196, 84, 72, 255)); d.ellipse((20, 1760, W - 20, 1880), outline=(246, 226, 200, 255), width=12)
    # estante + planta + reloj
    d.rounded_rectangle((90, 360, 420, 384), 8, fill=(150, 100, 64, 255)); d.rounded_rectangle((120, 296, 190, 360), 10, fill=(206, 110, 80, 255))
    for a_, (px, py) in enumerate([(150, 250), (118, 270), (186, 268), (152, 218)]): d.ellipse((px - 36, py - 36, px + 36, py + 36), fill=(96, 150, 96, 255))
    for i, col in enumerate([(220, 90, 80), (90, 140, 190), (240, 190, 80), (110, 170, 120)]): d.rounded_rectangle((250 + i * 36, 300 + (i % 2) * 8, 278 + i * 36, 360), 4, fill=col + (255,))
    d.ellipse((760, 150, 940, 330), fill=(255, 250, 238, 255)); d.ellipse((772, 162, 928, 318), outline=(150, 100, 64, 255), width=10)
    d.line((850, 240, 850, 180), fill=(80, 56, 60, 255), width=7); d.line((850, 240, 895, 262), fill=(80, 56, 60, 255), width=7)
    _BG["day"] = c; return c.copy()
def bg_night():
    if "night" in _BG: return _BG["night"].copy()
    c = vgrad(W, H, (30, 36, 78), (52, 52, 100)); d = ImageDraw.Draw(c, "RGBA")
    OV(c, lambda o: [o.rectangle((x, 0, x + 40, H), fill=(255, 255, 255, 14)) for x in range(0, W, 110)])
    d.rectangle((0, 1180, W, H), fill=(92, 62, 52, 255)); d.rectangle((0, 1170, W, 1196), fill=(128, 88, 66, 255))
    OV(c, lambda o: [o.line((x, 1196, x - 40, H), fill=(60, 40, 36, 140), width=4) for x in range(0, W, 170)])
    # ventana con luna
    d.rounded_rectangle((690, 200, 990, 640), 16, fill=(18, 22, 52, 255)); d.ellipse((800, 270, 900, 370), fill=(250, 236, 180, 255)); d.ellipse((822, 262, 922, 362), fill=(18, 22, 52, 255))
    for sx, sy in ((730, 260), (950, 420), (760, 520), (900, 560), (840, 470)): d.ellipse((sx - 4, sy - 4, sx + 4, sy + 4), fill=(255, 250, 220, 255))
    d.line((840, 200, 840, 640), fill=(120, 90, 70, 255), width=12); d.line((690, 420, 990, 420), fill=(120, 90, 70, 255), width=12); d.rounded_rectangle((690, 200, 990, 640), 16, outline=(120, 90, 70, 255), width=16)
    # reloj de pared: las 3:00
    cx, cy = 230, 330; d.ellipse((cx - 110, cy - 110, cx + 110, cy + 110), fill=(250, 244, 230, 255)); d.ellipse((cx - 110, cy - 110, cx + 110, cy + 110), outline=(206, 90, 70, 255), width=14)
    for i in range(12): a_ = i * math.pi / 6; d.line((cx + 80 * math.sin(a_), cy - 80 * math.cos(a_), cx + 94 * math.sin(a_), cy - 94 * math.cos(a_)), fill=(60, 40, 60, 255), width=6)
    d.line((cx, cy, cx, cy - 78), fill=(50, 30, 50, 255), width=9); d.line((cx, cy, cx + 54, cy), fill=(50, 30, 50, 255), width=11); d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=(206, 90, 70, 255))
    _BG["night"] = c; return c.copy()
def bg_cocina():
    if "coc" in _BG: return _BG["coc"].copy()
    c = Image.new("RGBA", (W, H), (236, 226, 204, 255)); d = ImageDraw.Draw(c, "RGBA")
    for y in range(0, 1300, 120):
        for x in range(-60 * ((y // 120) % 2), W, 120): d.rounded_rectangle((x + 4, y + 4, x + 116, y + 116), 10, fill=(126, 188, 182, 255) if (x // 120 + y // 120) % 2 == 0 else (238, 232, 214, 255))
    d.rectangle((0, 1300, W, H), fill=(190, 140, 102, 255)); d.rectangle((0, 1290, W, 1314), fill=(238, 214, 176, 255))
    for x in range(0, W, 200): d.line((x, 1314, x - 60, H), fill=(150, 104, 74, 255), width=5)
    _BG["coc"] = c; return c.copy()
def bg_pasillo(T=0.0, grow=0.0):
    c = vgrad(W, H, (34, 30, 56), (72, 56, 70)); d = ImageDraw.Draw(c, "RGBA")
    d.polygon([(0, 0), (330, 560), (330, 1280), (0, H)], fill=(52, 44, 76, 255)); d.polygon([(W, 0), (750, 560), (750, 1280), (W, H)], fill=(46, 40, 70, 255))
    d.polygon([(0, H), (330, 1280), (750, 1280), (W, H)], fill=(120, 86, 66, 255)); d.polygon([(0, 0), (330, 560), (750, 560), (W, 0)], fill=(38, 32, 58, 255))
    d.rectangle((330, 560, 750, 1280), fill=(255, 224, 150, 255)); d.rectangle((372, 604, 708, 1280), fill=(255, 240, 190, 255))
    for i in range(1, 6): d.line((330 + i * 8, 1280, 330 - i * 70, H), fill=(100, 70, 56, 255), width=4)
    # luz en el suelo + sombra que crece
    OV(c, lambda o: o.polygon([(372, 1280), (708, 1280), (900, H), (180, H)], fill=(255, 220, 140, 70)))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh); g = grow
    sd.polygon([(540 - 70 * (1 + g), 1280), (540 + 70 * (1 + g), 1280), (540 + 330 * g + 60, 1280 + 640 * g + 20), (540 - 330 * g - 60, 1280 + 640 * g + 20)], fill=(12, 8, 24, 215))
    sd.ellipse((540 - 52 * (1 + g * .6), 1190 - 120 * g, 540 + 52 * (1 + g * .6), 1290 - 20 * g), fill=(12, 8, 24, 220))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); return c

def paper_img(w, h, p, tremor, seed, big=False):
    key = ("pp", w, h, round(p * 20), round(tremor * 4), seed, big)
    if key in _FC: return _FC[key]
    q = Pn(w, h); q.rr((0, 0, w, h), 18, (252, 247, 232, 255)); lines = 7 if big else 9; rr = random.Random(seed)
    for i in range(lines): q.line([(36, 110 + i * (h - 170) / lines), (w - 36, 110 + i * (h - 170) / lines)], (176, 196, 226, 255), 3)
    ink = (52, 66, 140, 255)
    for i in range(lines):
        fr = clamp(p * lines - i)
        if fr <= 0: continue
        y0 = 100 + i * (h - 170) / lines; n = int((w - 130) / 7 * fr); pts = []
        for j in range(n + 1):
            x = 60 + j * 7; a_ = j * .55
            pts.append((x + 9 * math.sin(a_) , y0 - 20 + 22 * math.cos(a_ * .8) * (1 if big else .7) + rr.uniform(-4, 4) * tremor + 6 * math.sin(j * .21 + i) * tremor))
        if len(pts) > 1: q.line(pts, ink, 7 if big else 5)
    im = q.done(); _FC[key] = im; return im
def paper_firm(w, h, seed):
    key = ("pf", w, h, seed)
    if key in _FC: return _FC[key]
    q = Pn(w, h); q.rr((0, 0, w, h), 14, (255, 250, 214, 255)); q.rr((0, 0, w, 50), 14, (232, 120, 96, 255)); q.rect((0, 30, w, 50), (232, 120, 96, 255))
    for i in range(6):
        y = 90 + i * (h - 120) / 6; q.line([(26, y), (26 + (w - 52) * (1 if i != 5 else .6), y)], (60, 70, 100, 255), 5)
    im = q.done(); _FC[key] = im; return im
def envelope_img(w=620, fat=1.0):
    key = ("env", w, fat)
    if key in _FC: return _FC[key]
    h = int(w * .66); q = Pn(w + 60, h + 60)
    for k in range(int(5 * fat), 0, -1): q.rr((12 + k * 6, 30 - k * 5, 12 + w + k * 6, 30 + h - k * 5), 16, (234, 226, 204, 255))
    q.rr((12, 30, 12 + w, 30 + h), 16, (252, 248, 236, 255)); q.poly([(12, 30), (12 + w / 2, 30 + h * .56), (12 + w, 30)], (238, 228, 206, 255))
    q.ell((12 + w / 2 - 28, 30 + h * .56 - 28, 12 + w / 2 + 28, 30 + h * .56 + 28), (212, 84, 80, 255)); q.line([(12, 30 + h), (12 + w / 2, 30 + h * .46)], (238, 228, 206, 255), 6); q.line([(12 + w, 30 + h), (12 + w / 2, 30 + h * .46)], (238, 228, 206, 255), 6)
    im = q.done(); _FC[key] = im; return im
def dresser_img():
    if "dr" in _FC: return _FC["dr"]
    q = Pn(940, 700); q.rr((10, 40, 930, 640), 24, (156, 102, 66, 255)); q.rr((0, 10, 940, 70), 22, (186, 128, 84, 255)); q.rr((40, 640, 120, 700), 10, (120, 78, 52, 255)); q.rr((820, 640, 900, 700), 10, (120, 78, 52, 255))
    q.rr((40, 90, 900, 330), 18, (138, 90, 58, 255)); q.rr((40, 360, 900, 610), 18, (138, 90, 58, 255)); q.rr((60, 110, 880, 310), 12, (170, 114, 74, 255)); q.rr((60, 380, 880, 590), 12, (170, 114, 74, 255))
    im = q.done(); _FC["dr"] = im; return im
def knob(c, x, y): 
    d = ImageDraw.Draw(c); d.ellipse((x - 30, y - 30, x + 30, y + 30), fill=(244, 202, 96, 255)); d.ellipse((x - 18, y - 22, x - 2, y - 8), fill=(255, 240, 180, 255))
def draw_dresser(c, cx, cy, o, shake=0.0, env_peek=True):
    dr = dresser_img(); left = cx - 470; top = cy - 350
    put(c, dr, cx, cy, 1.0, key="dr", off=22, blur=22, al=100)
    # cajón superior: se abre hacia abajo (perspectiva frontal)
    gap = int(o * 120); d = ImageDraw.Draw(c, "RGBA")
    if gap > 2:
        d.rounded_rectangle((left + 60, top + 110, left + 880, top + 310), 12, fill=(46, 28, 24, 255))
        if env_peek: put(c, envelope_img(560, 1.0), cx, top + 150 + gap * .15, .62, -4)
        fr = Image.new("RGBA", (820, 200), (0, 0, 0, 0)); fd = ImageDraw.Draw(fr); fd.rounded_rectangle((0, 0, 819, 199), 12, fill=(176, 120, 80, 255)); fd.rounded_rectangle((16, 14, 803, 185), 8, fill=(186, 130, 90, 255))
        c.alpha_composite(fr, (left + 60 + int(shake), top + 110 + gap)); knob(c, cx + int(shake), top + 210 + gap)
    else:
        fr = Image.new("RGBA", (820, 200), (0, 0, 0, 0)); fd = ImageDraw.Draw(fr); fd.rounded_rectangle((0, 0, 819, 199), 12, fill=(176, 120, 80, 255)); c.alpha_composite(fr, (left + 60 + int(shake), top + 110)); knob(c, cx + int(shake), top + 210)
    knob(c, cx, top + 485)

_DUST = [(random.Random(5 + i).random() * W, random.Random(55 + i).random() * H, random.Random(9 + i).uniform(3, 7), random.Random(19 + i).uniform(10, 34), random.Random(29 + i).random() * 6.28) for i in range(26)]
def dust(c, T, col=(255, 232, 180), a=110):
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    for x, y, r, v, ph in _DUST: px = (x + 26 * math.sin(T * .6 + ph)) % W; py = (y - v * T) % H; d.ellipse((px - r, py - r, px + r, py + r), fill=col + (a,))
    c.alpha_composite(o.filter(ImageFilter.GaussianBlur(1.2)))
def blurred(name, fn, r=7):
    if name not in _BG: _BG[name] = fn().filter(ImageFilter.GaussianBlur(r))
    return _BG[name].copy()
def tint(c, col, a): c.alpha_composite(Image.new("RGBA", (W, H), col + (a,)))
def pill(c, x, y, text, col, size=44, rot=0):
    f = font(F_POP, size); w = int(ImageDraw.Draw(c).textlength(text, font=f)) + 56; h = size + 40; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=col + (255,)); d.text((w / 2, h / 2 + 1), text, font=f, fill=(255, 255, 255), anchor="mm"); put(c, im, x, y, 1.0, rot, key=("pill", text, col), off=8, blur=8, al=80)
def table_bg():
    if "tab" not in _BG:
        c = vgrad(W, H, (176, 124, 88), (138, 92, 66)); d = ImageDraw.Draw(c, "RGBA")
        def _t(o):
            for y in range(0, H, 230): o.line((0, y, W, y), fill=(96, 62, 44, 150), width=5)
            for i in range(70): rr = random.Random(i); x = rr.random() * W; y = rr.random() * H; o.line((x, y, x + rr.uniform(60, 220), y + rr.uniform(-4, 4)), fill=(120, 80, 56, 60), width=3)
        OV(c, _t)
        _BG["tab"] = c
    return _BG["tab"].copy()
def window_img(T, state):
    w, h = 560, 760; p = Pn(w, h); p.rr((0, 0, w, h), 26, (186, 136, 96, 255)); sky = vgrad(w - 70, 500, (156, 206, 240), (226, 240, 232)); inn = Image.new("RGBA", (w, h), (0, 0, 0, 0)); inn.alpha_composite(sky, (35, 40))
    d = ImageDraw.Draw(inn); d.ellipse((90, 80, 200, 150), fill=(255, 255, 255, 200)); d.ellipse((140, 60, 260, 140), fill=(255, 255, 255, 200)); d.rectangle((35, 400, w - 35, 540), fill=(104, 170, 104, 255)); d.rectangle((35, 500, w - 35, 720), fill=(132, 190, 112, 255))
    for i in range(7): d.ellipse((50 + i * 70, 380, 130 + i * 70, 450), fill=(84, 148, 92, 255))
    if state == "water":
        ax, ay = 230, 520; d.rounded_rectangle((ax - 40, ay - 150, ax + 40, ay + 10), 34, fill=(176, 150, 205, 255)); d.ellipse((ax - 28, ay - 220, ax + 28, ay - 160), fill=(236, 192, 160, 255)); d.ellipse((ax - 38, ay - 238, ax + 38, ay - 190), fill=(228, 228, 238, 255)); d.ellipse((ax - 14, ay - 256, ax + 14, ay - 230), fill=(228, 228, 238, 255))
        d.rounded_rectangle((ax - 34, ay + 10, ax + 34, ay + 150), 20, fill=(150, 120, 190, 255)); tilt = .4 + .1 * math.sin(T * 3)
        d.polygon([(ax + 20, ay - 120), (ax + 110, ay - 90 + 20 * tilt), (ax + 100, ay - 60), (ax + 14, ay - 80)], fill=(176, 150, 205, 255)); cx_, cy_ = ax + 140, ay - 80
        d.rounded_rectangle((cx_ - 40, cy_ - 30, cx_ + 40, cy_ + 40), 14, fill=(90, 170, 170, 255)); d.line((cx_ + 40, cy_ - 8, cx_ + 90, cy_ - 34 + 8 * tilt), fill=(90, 170, 170, 255), width=14)
        for i in range(9):
            ph = (T * 1.6 + i / 9) % 1.0; dx = cx_ + 90 + 40 * ph; dy = cy_ - 26 + 130 * ph * ph; d.ellipse((dx - 5, dy - 7, dx + 5, dy + 7), fill=(190, 226, 250, int(255 * (1 - ph * .6))))
    else:
        d.rounded_rectangle((200, 590, 290, 650), 14, fill=(90, 170, 170, 255)); d.line((290, 610, 330, 590), fill=(90, 170, 170, 255), width=12); d.ellipse((330, 600, 360, 640), fill=(255, 214, 84, 255))
    inn.alpha_composite(Image.new("RGBA", (w, h), (0, 0, 0, 0)))
    im = p.done(); mask = Image.new("L", (w, h), 0); ImageDraw.Draw(mask).rounded_rectangle((35, 40, w - 35, h - 40), 8, fill=255); out = im.copy(); out.paste(inn, (0, 0), ImageChops.multiply(mask, inn.getchannel("A")))
    d2 = ImageDraw.Draw(out); d2.rectangle((w / 2 - 8, 40, w / 2 + 8, h - 40), fill=(186, 136, 96, 255)); d2.rectangle((35, 330, w - 35, 346), fill=(186, 136, 96, 255)); d2.rounded_rectangle((20, 20, w - 20, h - 20), 14, outline=(150, 104, 70, 255), width=16)
    return out
def lamp(c, x, y):
    d = ImageDraw.Draw(c, "RGBA"); d.rounded_rectangle((x - 16, y, x + 16, y + 220), 8, fill=(120, 84, 64, 255)); d.ellipse((x - 70, y + 200, x + 70, y + 240), fill=(120, 84, 64, 255))
    d.polygon([(x - 90, y + 10), (x + 90, y + 10), (x + 50, y - 110), (x - 50, y - 110)], fill=(250, 196, 100, 255)); d.polygon([(x - 90, y + 10), (x + 90, y + 10), (x + 80, y - 8), (x - 80, y - 8)], fill=(226, 160, 70, 255))
def night_table(c):
    d = ImageDraw.Draw(c); d.rectangle((0, 1180, W, H), fill=(136, 92, 64, 255)); d.rectangle((0, 1168, W, 1194), fill=(176, 124, 86, 255))
    OV(c, lambda o: [o.line((x, 1194, x + 30, H), fill=(104, 68, 48, 150), width=4) for x in range(40, W, 210)])
def chispas2(c, T, cx, cy, t0, n=10, r0=80, r1=300, dur=.9):
    if not (t0 <= T < t0 + dur): return
    u = (T - t0) / dur; o_ = Image.new('RGBA', c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o_)
    for i in range(n):
        a_ = i * 6.283 / n; r = r0 + (r1 - r0) * ease(u); x = cx + r * math.cos(a_); y = cy + r * math.sin(a_); rr_ = 16 * (1 - u)
        d.polygon([(x, y - rr_ * 1.8), (x + rr_ * .5, y - rr_ * .5), (x + rr_ * 1.8, y), (x + rr_ * .5, y + rr_ * .5), (x, y + rr_ * 1.8), (x - rr_ * .5, y + rr_ * .5), (x - rr_ * 1.8, y), (x - rr_ * .5, y - rr_ * .5)], fill=(255, 226, 120, int(255 * (1 - u))))
    c.alpha_composite(o_)
def star_pts(cx, cy, r): return [(cx + r * math.sin(i * 4 * math.pi / 5), cy - r * math.cos(i * 4 * math.pi / 5)) for i in range(6)]
_HC = {}
def hand_img(tone, kind):
    key = (tone, kind)
    if key in _HC: return _HC[key]
    sk = SKN if tone == "k" else (230, 180, 146); sd = SKS if tone == "k" else (200, 150, 118); p = Pn(300, 340)
    if kind == "fist":
        p.rr((60, 120, 240, 270), 60, sk); [p.cap([(78 + i * 42, 150), (78 + i * 42, 118)], sk, 40) for i in range(4)]; p.cap([(70, 230), (120, 160)], sk, 44); p.rr((70, 230, 230, 280), 40, sd)
    else:
        p.rr((70, 150, 230, 300), 50, sk); [p.cap([(86 + i * 42, 160), (86 + i * 42 + (i - 1.5) * 4, 40 + (abs(i - 1.5) * 24))], sk, 38) for i in range(4)]; p.cap([(80, 240), (30, 170)], sk, 42); p.rr((70, 280, 230, 318), 30, sd)
    im = p.done(); _HC[key] = im; return im
def hand_img(tone, kind):
    key = (tone, kind)
    if key in _HC: return _HC[key]
    sk = SKN if tone == "k" else (230, 180, 146); sd = SKS if tone == "k" else (200, 150, 118); p = Pn(300, 340)
    if kind == "fist":
        p.rr((60, 120, 240, 270), 60, sk); [p.cap([(78 + i * 42, 150), (78 + i * 42, 118)], sk, 40) for i in range(4)]; p.cap([(70, 230), (120, 160)], sk, 44); p.rr((70, 230, 230, 280), 40, sd)
    else:
        p.rr((70, 150, 230, 300), 50, sk); [p.cap([(86 + i * 42, 160), (86 + i * 42 + (i - 1.5) * 4, 40 + (abs(i - 1.5) * 24))], sk, 38) for i in range(4)]; p.cap([(80, 240), (30, 170)], sk, 42); p.rr((70, 280, 230, 318), 30, sd)
    im = p.done(); _HC[key] = im; return im
_GR = [Image.effect_noise((W, H), 38).convert("L") for _ in range(3)]
_GRA = [Image.new("RGBA", (W, H), (255, 255, 255, 0)) for _ in range(3)]
for _g, _a in zip(_GR, _GRA): _a.putalpha(_g.point(lambda v: 10 if v > 140 else 0))
_VIG2 = None
def vig2():
    global _VIG2
    if _VIG2 is None:
        import numpy as np
        yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype("float32"); r = np.sqrt(((xx - W / 8) / (W / 8)) ** 2 + ((yy - H / 8) / (H / 8)) ** 2) / 1.25
        a = (np.clip(r - .5, 0, 1) ** 1.5 * 150).astype("uint8"); im = Image.new("RGBA", (W // 4, H // 4), (30, 14, 36, 0)); im.putalpha(Image.fromarray(a)); _VIG2 = im.resize((W, H), Image.BILINEAR)
    return _VIG2
def draw_caption(c, T):
    cy, cx, maxw = 1372, 540, 880
    for idx, (t0, t1, g, who, lid) in enumerate(CH):
        nxt0 = CH[idx + 1][0] if idx + 1 < len(CH) else 1e9
        if not (t0 - .04 <= T < t1 + .3) or T >= nxt0 - .04: continue
        d = ImageDraw.Draw(c); size = 78; f = font(F_POP, size); sp = d.textlength(" ", font=f); widths = [d.textlength(p, font=f) for p, _, _ in g]; total = sum(widths) + sp * (len(g) - 1)
        if total > maxw: size = int(size * maxw / total); f = font(F_POP, size); sp = d.textlength(" ", font=f); widths = [d.textlength(p, font=f) for p, _, _ in g]; total = sum(widths) + sp * (len(g) - 1)
        pw, ph = int(total + 70), int(size * 1.75); pl = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); ImageDraw.Draw(pl).rounded_rectangle((0, 0, pw - 1, ph - 1), ph // 2, fill=(28, 22, 46, 205)); c.alpha_composite(pl, (int(cx - pw / 2), int(cy - ph / 2)))
        x = cx - total / 2; d = ImageDraw.Draw(c); cur = max([i for i, (_, (ws, we), _) in enumerate(g) if T >= ws - .04] or [-1])
        for i, ((p, (ws, we), star), wd) in enumerate(zip(g, widths)):
            if T < ws - .04: d.text((x + wd / 2, cy + 2), p, font=f, fill=(150, 142, 170), anchor="mm")
            if T >= ws - .04:
                pop = 1 + .1 * max(0.0, 1 - (T - ws) / .16)
                if i == cur: d.rounded_rectangle((x - 12, cy - size * .72, x + wd + 12, cy + size * .72), int(size * .4), fill=(255, 214, 84, 255)); col = (36, 24, 50)
                else: col = (255, 214, 84) if star else (255, 255, 255)
                d.text((x + wd / 2, cy + 2), p, font=font(F_POP, size * pop), fill=col, anchor="mm")
            x += wd + sp
        return

def maceta(c, x, y, s=1.0, T=0):
    d = ImageDraw.Draw(c)
    for k in range(5):
        a = -1.2 + k * .6 + .06 * math.sin(T * 1.5 + k); ex, ey = x + math.sin(a) * 120 * s, y - math.cos(a) * 150 * s
        d.line((x, y - 20 * s, ex, ey), fill=(60, 140, 80), width=int(12 * s)); d.ellipse((ex - 34 * s, ey - 24 * s, ex + 34 * s, ey + 24 * s), fill=(86, 180, 106), outline=OLN, width=4)
    d.polygon([(x - 56 * s, y - 10 * s), (x + 56 * s, y - 10 * s), (x + 42 * s, y + 70 * s), (x - 42 * s, y + 70 * s)], fill=(208, 112, 60), outline=OLN)
def lupa(c, x, y, s=1.0, rot=-20):
    im = Image.new("RGBA", (400, 460), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line((250, 250, 360, 400), fill=OLN, width=52); d.line((250, 250, 360, 400), fill=(150, 98, 60), width=34)
    d.ellipse((30, 30, 290, 290), fill=(214, 238, 255, 140), outline=OLN, width=18); d.ellipse((46, 46, 274, 274), outline=(240, 200, 90, 255), width=12)
    spr(c, im, x, y, s, rot)
BROWN = (150, 98, 60); BROWNS = (112, 70, 42)
_AB = {}
def abimg(kind):
    if kind not in _AB:
        im = Image.open(os.path.join(HERE, "..", "mateo30", "layers", f"abuela_{kind}.png")).convert("RGBA"); _AB[kind] = im.resize((800, 1900), Image.LANCZOS)
    return _AB[kind]
def abuela(c, T, lid, cx, hy, s, rot=0.0, flip=False, mood="sonrie"):
    """hy = centro de la cabeza. Habla con las bocas de la serie anterior (habla / habla2)."""
    tk = WHO.get(lid) == "A" and talk(lid, T); kind = mood
    if tk:
        lv = mouth_lvl(lid, T); kind = "sonrie" if lv < .14 else ("habla" if lv > .55 else "habla2")
        if mood == "sorpresa": kind = "sorpresa"
    im = abimg(kind)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    z = s * (1 + .008 * math.sin(T * 2.0)); by = hy + 498 * z + 4 * math.sin(T * 1.7)
    spr(c, im, cx, by, z, rot + .8 * math.sin(T * 1.1))
    yb = by + 950 * z - 6
    if yb < H:
        d0 = ImageDraw.Draw(c); xl, xr = cx - 215 * z, cx + 215 * z
        d0.rectangle((xl + 4, yb - 4, xr - 4, H + 5), fill=(98, 178, 170)); d0.line((xl + 1, yb - 4, xl + 1, H), fill=OLN, width=8); d0.line((xr - 1, yb - 4, xr - 1, H), fill=OLN, width=8)
def hand(c, x, y, s=1.0, rot=0, tone="k", kind="open"): put(c, hand_img(tone, kind), x, y, s, rot, key=("h", tone, kind), off=10, blur=10, al=70)
# ================================================================= ESCENAS (personajes de la serie, espacios nuevos)
def cm(c, T, t0, t1, k, z=(1.0, 1.12), fx=.5, fy=.5): return cam(c, T, t0, t1, k, fx, fy, z)
# ---------------------------------------------------------------- dibujos nuevos (sala de noche, nota, árbol, papá dormido, lección de la d)
def hf(sz): return font(R.F_HAND, sz)
GRAF = (66, 66, 84, 255); RED2 = (214, 64, 70, 255); GRN2 = (60, 160, 96, 255)
def bg_sala():
    if "sala" in _BG: return _BG["sala"].copy()
    c = bg_night(); d = ImageDraw.Draw(c, "RGBA")
    # sillón + cuadro + alfombra para que no sea el mismo cuarto genérico
    d.rounded_rectangle((520, 930, 1020, 1190), 40, fill=(142, 70, 84, 255)); d.rounded_rectangle((500, 860, 600, 1190), 36, fill=(158, 82, 96, 255)); d.rounded_rectangle((940, 860, 1040, 1190), 36, fill=(158, 82, 96, 255))
    d.ellipse((-120, 1500, 1200, 1900), fill=(196, 84, 72, 255)); d.ellipse((-60, 1540, 1140, 1860), outline=(246, 226, 200, 255), width=10)
    d.rounded_rectangle((90, 720, 250, 840), 10, fill=(236, 196, 120, 255), outline=(120, 80, 50, 255), width=8); d.polygon([(110, 820), (160, 760), (200, 800), (230, 770), (230, 825), (110, 825)], fill=(86, 150, 110, 255))
    _BG["sala"] = c; return c.copy()
def tree(c, T, cx, by, s=1.0):
    d = ImageDraw.Draw(c, "RGBA"); d.rectangle((cx - 28 * s, by - 60 * s, cx + 28 * s, by), fill=(96, 62, 44, 255))
    for i, (w_, top) in enumerate(((520, 250), (420, 520), (320, 770))):
        d.polygon([(cx, by - (top + 1000 - 420 * 0) * s * .0 - 0 - 0), (cx, by)], fill=None) if False else None
    levels = [(cx, by - 1020 * s, cx - 240 * s, by - 640 * s, cx + 240 * s, by - 640 * s), (cx, by - 860 * s, cx - 320 * s, by - 380 * s, cx + 320 * s, by - 380 * s), (cx, by - 640 * s, cx - 400 * s, by - 90 * s, cx + 400 * s, by - 90 * s)]
    for k, (x0, y0, x1, y1, x2, y2) in enumerate(levels): d.polygon([(x0, y0), (x1, y1), (x2, y2)], fill=(40 + 12 * k, 112 + 10 * k, 70 + 6 * k, 255), outline=(20, 60, 40, 255))
    sx, sy = cx, by - 1040 * s; A.estrella(d, sx, sy, 46 * s, (255, 220, 90, 255))
    rr = random.Random(7)
    for i in range(26):
        t = rr.random(); y = by - (140 + 840 * t) * s; wd = (410 - 330 * t) * s; x = cx + rr.uniform(-wd, wd) * .85
        col = [(255, 90, 90), (255, 214, 84), (110, 190, 255), (255, 150, 220)][i % 4]; on = .55 + .45 * math.sin(T * 3.1 + i * 1.7)
        d.ellipse((x - 13 * s, y - 13 * s, x + 13 * s, y + 13 * s), fill=col + (int(255 * on),))
        if on > .8: d.ellipse((x - 26 * s, y - 26 * s, x + 26 * s, y + 26 * s), fill=col + (60,))
def side_table(c, cx, top, s=1.0):
    d = ImageDraw.Draw(c, "RGBA"); d.rounded_rectangle((cx - 260 * s, top, cx + 260 * s, top + 36 * s), 14, fill=(150, 100, 64, 255), outline=OLN, width=5)
    d.rectangle((cx - 220 * s, top + 36 * s, cx - 190 * s, top + 330 * s), fill=(120, 80, 52, 255)); d.rectangle((cx + 190 * s, top + 36 * s, cx + 220 * s, top + 330 * s), fill=(120, 80, 52, 255))
def plate(c, cx, cy, s=1.0, cookies=0, milk=True, crumbs=True, T=0.0):
    d = ImageDraw.Draw(c, "RGBA"); d.ellipse((cx - 210 * s, cy - 56 * s, cx + 210 * s, cy + 60 * s), fill=(250, 248, 244, 255), outline=(150, 150, 170, 255), width=max(3, int(6 * s)))
    d.ellipse((cx - 150 * s, cy - 34 * s, cx + 150 * s, cy + 36 * s), outline=(200, 205, 225, 255), width=max(2, int(4 * s)))
    for i in range(cookies): x = cx - 60 * s + i * 70 * s; d.ellipse((x - 44 * s, cy - 30 * s, x + 44 * s, cy + 30 * s), fill=(196, 134, 70, 255), outline=(120, 76, 40, 255), width=max(2, int(4 * s)))
    if crumbs:
        rr = random.Random(3)
        for i in range(22): x = cx + rr.uniform(-170, 170) * s; y = cy + rr.uniform(-26, 28) * s; r = rr.uniform(3, 8) * s; d.ellipse((x - r, y - r, x + r, y + r), fill=(176, 118, 62, 255))
    if milk:
        gx = cx + 330 * s; d.polygon([(gx - 60 * s, cy - 170 * s), (gx + 60 * s, cy - 170 * s), (gx + 48 * s, cy + 50 * s), (gx - 48 * s, cy + 50 * s)], fill=(236, 244, 252, 210), outline=(150, 170, 200, 255))
        d.polygon([(gx - 56 * s, cy + 6 * s), (gx + 56 * s, cy + 6 * s), (gx + 48 * s, cy + 50 * s), (gx - 48 * s, cy + 50 * s)], fill=(252, 252, 255, 255)); d.line((gx - 52 * s, cy + 6 * s, gx + 52 * s, cy + 6 * s), fill=(220, 226, 240, 255), width=max(2, int(4 * s)))
_NI = {}
def note_img(w=760, h=980, hl=False, extra=None):
    key = (w, h, hl, extra)
    if key in _NI: return _NI[key]
    q = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(q); d.rounded_rectangle((0, 0, w - 1, h - 1), 22, fill=(255, 250, 236, 255), outline=(206, 64, 70, 255), width=12)
    d.rounded_rectangle((26, 26, w - 27, h - 27), 14, outline=(70, 150, 96, 255), width=5)
    for x in range(60, w - 40, 70): d.ellipse((x - 10, 40 - 10, x + 10, 40 + 10), fill=(206, 64, 70, 255) if (x // 70) % 2 else (70, 150, 96, 255))
    lines = [("Gracias por las", 150, -2), ("galletas, Mateo.", 250, 1), ("bejé tu regalo", 440, -1), ("bebajo bel árbol.", 540, 2), ("— Papá Noel", 760, -3)]
    pos = {}
    for txt, y, rot in lines:
        f = hf(104); wd = int(d.textlength(txt, font=f)) + 40; ln = Image.new("RGBA", (wd, 150), (0, 0, 0, 0)); ImageDraw.Draw(ln).text((20, 75), txt, font=f, fill=GRAF, anchor="lm")
        ln = ln.rotate(rot, resample=Image.BICUBIC, expand=True); q.alpha_composite(ln, (int(w / 2 - ln.width / 2), y - ln.height // 2)); pos[txt] = (int(w / 2 - ln.width / 2) + 20, y, ln)
    if hl:
        x0, y0, _ = pos["bejé tu regalo"]; bw_ = int(d.textlength("b", font=hf(104)))
        ImageDraw.Draw(q).rounded_rectangle((x0 - 14, y0 - 70, x0 + bw_ + 24, y0 + 62), 24, outline=RED2, width=9)
    _NI[key] = q; return q
_HDR = {}
def d_card(p1, p2, wrong=False, ghost=True, badges=True, w=900, h=1000):
    """Tarjeta grande con la d (bien: panza→palito) o la b (mal: palito→panza). p1,p2: avance de cada trazo 0..1"""
    key = ("dc", round(p1 * 40), round(p2 * 40), wrong, ghost, badges)
    if key in _HDR: return _HDR[key]
    card = base_card(w, h).copy(); q = Pn(w, h); cx, cy = w / 2, h / 2 + 20; col = RED2 if wrong else GRN2; ghc = (150, 150, 170, 150)
    if not wrong: bc, br, sx = (cx - 60, cy + 60), 130, cx + 70
    else: bc, br, sx = (cx + 60, cy + 60), 130, cx - 70
    def belly(p, colr, wd):
        n = max(2, int(80 * p)); a0 = math.radians(-30 if not wrong else 210); sgn = -1 if not wrong else 1
        pts = [(bc[0] + br * math.cos(a0 + sgn * math.radians(360) * (i / 80)), bc[1] + br * math.sin(a0 + sgn * math.radians(360) * (i / 80))) for i in range(n + 1)]
        if len(pts) > 1: q.cap(pts, colr, wd)
        return pts[-1]
    def stick(p, colr, wd):
        y0, y1 = cy - 250, cy + 190
        if p > 0: q.cap([(sx, y0), (sx, y0 + (y1 - y0) * p)], colr, wd)
        return (sx, y0 + (y1 - y0) * p)
    first_belly = not wrong
    if ghost:
        if first_belly:
            belly(1.0, ghc, 20) if p1 < 1 else None; stick(1.0, ghc, 20) if p2 < 1 else None
        else:
            stick(1.0, ghc, 20) if p1 < 1 else None; belly(1.0, ghc, 20) if p2 < 1 else None
    tip = None
    if first_belly:
        if p1 > 0: tip = belly(p1, col, 30)
        if p2 > 0: tip = stick(p2, col, 30)
    else:
        if p1 > 0: tip = stick(p1, col, 30)
        if p2 > 0: tip = belly(p2, col, 30)
    layer = q.done()
    if badges:
        dd = ImageDraw.Draw(layer)
        b1 = (bc[0] + br * math.cos(math.radians(-30)) + 60, bc[1] + br * math.sin(math.radians(-30)) - 80) if first_belly else (sx - 70, cy - 290)
        b2 = (sx + 70, cy - 290) if first_belly else (bc[0] - 80, bc[1] - br - 60)
        for (bx, by_), n_ in ((b1, 1), (b2, 2)):
            dd.ellipse((bx - 36, by_ - 36, bx + 36, by_ + 36), fill=(255, 214, 84, 255), outline=OLN, width=6); dd.text((bx, by_ + 2), str(n_), font=font(F_ANTON, 48), fill=OLN, anchor="mm")
    card.alpha_composite(layer)
    _HDR[key] = card; return card
def papa_cama(c, T):
    d = ImageDraw.Draw(c, "RGBA")
    d.rectangle((0, 0, W, H), fill=(44, 40, 84, 255)); d.rectangle((0, 1150, W, H), fill=(100, 66, 56, 255))
    d.rounded_rectangle((60, 650, 1020, 1400), 40, fill=(126, 82, 64, 255)); d.rounded_rectangle((90, 700, 990, 1380), 30, fill=(244, 238, 226, 255))
    d.rounded_rectangle((140, 760, 520, 960), 60, fill=(255, 255, 255, 255), outline=(190, 190, 210, 255), width=6)
    d.ellipse((220, 770, 470, 1000), fill=(238, 190, 150, 255), outline=(120, 70, 54, 255), width=6)
    d.arc((250, 830, 330, 870), 200, 340, fill=(120, 70, 54, 255), width=6); d.arc((360, 830, 440, 870), 200, 340, fill=(120, 70, 54, 255), width=6)
    d.ellipse((310, 905, 380, 955), fill=(120, 40, 50, 255)); rr = random.Random(9)
    for i in range(18): x = 250 + rr.random() * 190; y = 880 + rr.random() * 110; d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(176, 118, 62, 255))
    d.rounded_rectangle((200, 1010, 1010, 1380), 50, fill=(70, 100, 170, 255), outline=(40, 60, 120, 255), width=6)
    for x in range(260, 1010, 110): d.line((x, 1010, x, 1380), fill=(110, 140, 210, 255), width=10)
    for y in range(1090, 1380, 100): d.line((200, y, 1010, y), fill=(110, 140, 210, 255), width=10)
    d.ellipse((470, 1000, 620, 1080), fill=(238, 190, 150, 255), outline=(120, 70, 54, 255), width=6); d.ellipse((500, 990, 580, 1040), fill=(196, 134, 70, 255), outline=(120, 76, 40, 255), width=5)
    d.rounded_rectangle((830, 520, 1050, 760), 18, fill=(150, 100, 64, 255)); d.polygon([(850, 520), (1030, 520), (940, 380)], fill=(214, 64, 70, 255)); d.ellipse((920, 350, 970, 400), fill=(255, 255, 255, 255)); d.rectangle((850, 505, 1030, 530), fill=(255, 255, 255, 255))
    z = (T * 1.2) % 1.0
    for i in range(3):
        u = (z + i / 3) % 1.0; d.text((520 + 60 * u, 760 - 260 * u), "Z", font=font(F_ANTON, int(50 + 40 * u)), fill=(255, 255, 255, int(230 * (1 - u))), anchor="mm", stroke_width=5, stroke_fill=OLN)
def nube_idea(c, x, y, s=1.0, T=0):
    d = ImageDraw.Draw(c, "RGBA"); gl = 1 + .06 * math.sin(T * 8)
    glow(c, x, y, 150 * s * gl, (255, 232, 130), 150)
    d.ellipse((x - 62 * s, y - 70 * s, x + 62 * s, y + 52 * s), fill=(255, 238, 120, 255), outline=OLN, width=7); d.rectangle((x - 30 * s, y + 46 * s, x + 30 * s, y + 92 * s), fill=(180, 180, 196, 255), outline=OLN, width=6)
    for i in range(8): a = i * .785; d.line((x + math.cos(a) * 96 * s, y - 10 * s + math.sin(a) * 96 * s, x + math.cos(a) * 140 * s, y - 10 * s + math.sin(a) * 140 * s), fill=(255, 220, 90, 255), width=10)
def mitten(c, x, y, s=1.0, rot=0):
    im = Image.new("RGBA", (520, 620), (0, 0, 0, 0)); q = ImageDraw.Draw(im)
    q.rounded_rectangle((120, 260, 400, 600), 70, fill=(214, 64, 70, 255), outline=OLN, width=8); q.rounded_rectangle((100, 520, 420, 600), 24, fill=(250, 250, 250, 255), outline=OLN, width=8)
    q.ellipse((120, 60, 400, 340), fill=(214, 64, 70, 255), outline=OLN, width=8); q.ellipse((20, 250, 190, 420), fill=(214, 64, 70, 255), outline=OLN, width=8)
    q.line((260, 340, 260, 100), fill=(230, 110, 116, 255), width=10)
    q.line((250, 40, 250, 330), fill=(255, 200, 70, 255), width=34); q.polygon([(250, 360), (230, 330), (270, 330)], fill=(60, 50, 50, 255))
    spr(c, im, x, y, s, rot)
def pie_sock(c, x, y, s=1.0, rot=0, c1=(120, 170, 230), c2=(255, 214, 84)):
    im = Image.new("RGBA", (300, 420), (0, 0, 0, 0)); q = ImageDraw.Draw(im)
    q.rounded_rectangle((80, 20, 220, 300), 50, fill=c1 + (255,), outline=OLN, width=7); q.rounded_rectangle((60, 220, 280, 400), 80, fill=c1 + (255,), outline=OLN, width=7); q.rounded_rectangle((80, 20, 220, 80), 30, fill=c2 + (255,), outline=OLN, width=7)
    for i in range(3): q.line((110 + i * 40, 120, 110 + i * 40 + 20, 160), fill=c2 + (255,), width=8)
    spr(c, im, x, y, s, rot)

# ================================================================= ESCENAS
def sala_base(T, dark=.0, tr=True, plate_on=True, cookies=0):
    c = bg_sala()
    if tr: tree(c, T, 250, 1180, .95)
    side_table(c, 780, 1180, 1.0)
    if plate_on: plate(c, 760, 1150, .8, cookies=cookies, T=T)
    if dark > 0: tint(c, (4, 4, 24), int(255 * dark))
    return c
# ================================================================= escenas «Para ti, te kiero»
INK = (60, 80, 150, 255); _PW, _PH = 900, 700
def paper_blank(w=_PW, h=_PH): return base_card(w, h).copy()
def _pts_scribble(w, h, seed=5, n=420, loops=1.0):
    r = random.Random(seed); ph1, ph2 = r.random() * 6, r.random() * 6; out = []
    for i in range(n):
        t = i / n * 9.0 * loops
        x = w / 2 + (w * .30) * math.sin(t * 1.9 + ph1) * (.6 + .4 * math.sin(t * .31)) + 40 * math.sin(t * 7.3)
        y = h / 2 + (h * .27) * math.sin(t * 1.3 + ph2) + 38 * math.cos(t * 6.1) ; out.append((x, y))
    return out
def paper_garabato(p=1.0, ball=False, w=_PW, h=_PH):
    im = paper_blank(w, h); d = ImageDraw.Draw(im)
    pts = _pts_scribble(w, h, 5 if not ball else 9, 460, 1.0 if not ball else 1.5)
    if ball: pts = [(w / 2 + (x - w / 2) * .55, h / 2 + (y - h / 2) * .75) for x, y in pts]
    k = max(2, int(len(pts) * p))
    for i in range(1, k): d.line((pts[i - 1], pts[i]), fill=(214, 84, 70, 255) if not ball else (60, 120, 200, 255), width=13)
    return im
def paper_circulos(p=1.0):
    im = paper_blank(); d = ImageDraw.Draw(im)
    specs = [(250, 350, 120, (214, 84, 70)), (450, 360, 140, (60, 120, 200)), (660, 345, 125, (80, 170, 110))]
    for j, (cx, cy, r, col) in enumerate(specs):
        pj = clamp(p * 3 - j)
        if pj > 0: d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 372 * pj, fill=col + (255,), width=16)
    return im
def paper_sol(p=1.0, hl=False):
    im = paper_blank(); d = ImageDraw.Draw(im); f = AN.hand(300)
    t = Image.new("RGBA", (200, 300), (0, 0, 0, 0)); ImageDraw.Draw(t).text((100, 150), "s", font=f, fill=INK, anchor="mm"); t = ImageOps_mirror(t)
    im.alpha_composite(t, (110, 190))
    t2 = Image.new("RGBA", (380, 300), (0, 0, 0, 0)); ImageDraw.Draw(t2).text((10, 150), "ol", font=f, fill=INK, anchor="lm"); im.alpha_composite(t2, (330, 190))
    d.ellipse((720, 170, 820, 270), fill=(255, 214, 84, 255), outline=(214, 150, 40, 255), width=6)
    for a in range(0, 360, 45): d.line((770 + 62 * math.cos(math.radians(a)), 220 + 62 * math.sin(math.radians(a)), 770 + 92 * math.cos(math.radians(a)), 220 + 92 * math.sin(math.radians(a))), fill=(240, 170, 40, 255), width=7)
    if hl: d.ellipse((90, 170, 320, 500), outline=RED2, width=12)
    return im
def ImageOps_mirror(im): return im.transpose(Image.FLIP_LEFT_RIGHT)
def kbg(a=40):
    c = table_bg(); tint(c, (255, 226, 170), 14); return c
def bin_(c, x, y, s=1.0, lid_open=True):
    d = ImageDraw.Draw(c, "RGBA"); d.polygon([(x - 150 * s, y - 220 * s), (x + 150 * s, y - 220 * s), (x + 120 * s, y + 160 * s), (x - 120 * s, y + 160 * s)], fill=(120, 134, 150, 255), outline=OLN)
    for i in (-70, 0, 70): d.line((x + i * s, y - 190 * s, x + i * .8 * s, y + 130 * s), fill=(90, 104, 120, 255), width=max(3, int(8 * s)))
    d.rounded_rectangle((x - 175 * s, y - 270 * s, x + 175 * s, y - 220 * s), 14, fill=(96, 110, 126, 255), outline=OLN, width=5)
def sc_hook(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = kbg(); tint(c, (10, 10, 30), 70); u = ease(pr(T, t0 + .1, t1)); bin_(c, 540, 1050, 1.15)
    put(c, paper_garabato(1.0), 540, 620 + 330 * u, .82 - .12 * u, -8 + 16 * math.sin(T * 5) * (1 - u) + 20 * u, key=("pg",), off=18, blur=18)
    pill(c, 540, 240, "A PUNTO DE TIRARLO", (214, 64, 70), 54, -2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_hook_m(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = kbg(); tint(c, (10, 10, 30), 40); glow(c, 540, 820, 560, (255, 226, 170), 90); u = pr(T, t0, t1 - .2)
    put(c, paper_garabato(u), 540, 820, 1.05, -3, key=None); pill(c, 540, 240, "¿UN GARABATO?", (214, 64, 70), 56, 2); dust(c, T); return cm(c, T, t0, t1, k, z)
def _thumbs(c, x, y, s):
    d = ImageDraw.Draw(c, "RGBA")
    for sx in (-1, 1):
        cx = x + sx * 380 * s; cy = y + 250 * s
        d.ellipse((cx - 70 * s, cy - 60 * s, cx + 70 * s, cy + 60 * s), fill=SKN + (255,), outline=OLN, width=5)
        d.ellipse((cx - 28 * s * sx - 40 * s, cy - 120 * s, cx - 28 * s * sx + 40 * s, cy - 30 * s), fill=SKN + (255,), outline=OLN, width=5)
def sc_regalo(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = kbg(); glow(c, 540, 760, 560, (255, 226, 170), 90); u = back(pr(T, t0 + .05, t0 + .5)); mat(c, T, lid, "feliz", 540, 540, .66)
    put(c, paper_garabato(1.0, ball=True), 540, 1130 - 40 * u, .62, 3 * math.sin(T * 3), key=("pb",), off=16, blur=16); _thumbs(c, 540, 1130 - 40 * u, .62)
    pill(c, 540, 220, "2 AÑOS", (63, 127, 208), 62, -2); hearts(c, T, t0 + .5, t1, 540, 900, 6, 300, 120); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_regalo_m(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = kbg(); glow(c, 540, 820, 560, (255, 226, 170), 100); put(c, paper_garabato(1.0, ball=True), 540, 800, 1.05, 2, key=("pb",), off=20, blur=20)
    _thumbs(c, 540, 800, 1.05); pill(c, 540, 260, "COMO UN REGALO", (214, 64, 70), 54, 2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_bola(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = kbg(); glow(c, 540, 800, 560, (255, 226, 170), 90); u = pr(T, t0, t1 - .3); put(c, paper_garabato(u, ball=True), 540, 800, 1.05, -2, key=None)
    pill(c, 540, 240, "UNA BOLA DE RAYAS", (63, 127, 208), 54, 2); dust(c, T); return cm(c, T, t0, t1, k, z)
def fridge(c, cx=540, top=250, bot=1330, w=680):
    d = ImageDraw.Draw(c, "RGBA"); x0, x1 = cx - w // 2, cx + w // 2
    d.rounded_rectangle((x0 + 14, top + 16, x1 + 14, bot + 16), 40, fill=(0, 0, 0, 70)); d.rounded_rectangle((x0, top, x1, bot), 40, fill=(226, 236, 244, 255), outline=(150, 166, 182, 255), width=8)
    d.line((x0, top + 400, x1, top + 400), fill=(150, 166, 182, 255), width=8); d.rounded_rectangle((x1 - 70, top + 150, x1 - 46, top + 330), 12, fill=(150, 166, 182, 255)); d.rounded_rectangle((x1 - 70, top + 470, x1 - 46, top + 650), 12, fill=(150, 166, 182, 255))
def sc_nevera(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = bg_cocina().filter(ImageFilter.GaussianBlur(8)).convert("RGBA"); tint(c, (255, 226, 170), 20); fridge(c); u = back(pr(T, t0 + .05, t0 + .55))
    put(c, paper_garabato(1.0, ball=True), 540, 880 - 160 * (1 - u), .5 * (.7 + .3 * u), -4 * u, key=("pb",), off=12, blur=12)
    d = ImageDraw.Draw(c, "RGBA")
    for x, y, col in ((330, 700, (214, 64, 70)), (750, 700, (80, 170, 110))): d.ellipse((x - 28, y - 28, x + 28, y + 28), fill=col + (255,), outline=OLN, width=4)
    if u > .8: d.ellipse((512, 668, 568, 724), fill=(255, 214, 84, 255), outline=OLN, width=4)
    pill(c, 540, 220, "A LA NEVERA", (80, 170, 110), 56, -2); hearts(c, T, t0 + .5, t1, 540, 1000, 6, 280, 120); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_circulos(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = kbg(); glow(c, 540, 800, 560, (255, 226, 170), 90); u = pr(T, t0 + .1, t1 - .3); put(c, paper_circulos(u), 540, 800, 1.0, -2, key=None)
    pill(c, 540, 230, "3 AÑOS", (63, 127, 208), 62, -2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_circulo_m(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = kbg(); glow(c, 540, 800, 560, (255, 226, 170), 100); im = paper_blank(); d = ImageDraw.Draw(im); u = ease(pr(T, t0, t1 - .4))
    d.arc((260, 120, 640, 560), -90, -90 + 372 * u, fill=(60, 120, 200, 255), width=22); put(c, im, 540, 800, 1.18, 1, key=None)
    pill(c, 540, 250, "CERRADO. REDONDO.", (80, 170, 110), 52, 2); chispas2(c, T, 540, 800, t0 + .9, 10, 150, 420, 1.0); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_m_grande(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = kbg(); glow(c, 540, 800, 560, (255, 226, 170), 100); u = back(pr(T, t0 + .05, t0 + .5)); put(c, card_M(size=640, tilt=-8), 540, 820, .95 * (.6 + .4 * u), -3, key=None)
    pill(c, 540, 230, "4 AÑOS", (63, 127, 208), 62, -2); chispas2(c, T, 540, 800, t0 + .3, 10, 200, 460, 1.0); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_m_mateo(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = kbg(); glow(c, 540, 700, 520, (255, 226, 170), 100); mat(c, T, lid, "feliz", 540, 520, .7); put(c, card_M(size=520, tilt=-6, w=900, h=700), 540, 1090, .6, 4, key=("cm",), off=14, blur=14)
    pill(c, 540, 200, "SU M", (214, 64, 70), 60, 2); hearts(c, T, t0 + .3, t1, 540, 1000, 7, 300, 120); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_mundo(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = blurred("sala_b", bg_sala, 8); tint(c, (255, 226, 170), 30); mat(c, T, lid, "feliz", 330, 560, .68); u = back(pr(T, t0 + .05, t0 + .5))
    put(c, card_M(size=520, tilt=-6, w=900, h=700), 740, 960 + 80 * (1 - u), .55 * u, 6, key=("cm",), off=14, blur=14); pill(c, 540, 220, "TODO EL MUNDO", (63, 127, 208), 56, -2); dust(c, T); return cm(c, T, t0, t1, k, z)
def cartero(c, x, y, s=1.0):
    d = ImageDraw.Draw(c, "RGBA"); d.rounded_rectangle((x - 150 * s, y - 40 * s, x + 150 * s, y + 520 * s), 60 * s, fill=(46, 96, 160, 255), outline=OLN, width=6)
    d.rounded_rectangle((x - 40 * s, y + 130 * s, x + 220 * s, y + 340 * s), 20 * s, fill=(190, 140, 80, 255), outline=OLN, width=5)
    d.ellipse((x - 105 * s, y - 250 * s, x + 105 * s, y - 40 * s), fill=SKN + (255,), outline=OLN, width=5); d.pieslice((x - 115 * s, y - 300 * s, x + 115 * s, y - 120 * s), 180, 360, fill=(214, 64, 70, 255), outline=OLN, width=5)
    d.rectangle((x - 135 * s, y - 175 * s, x + 135 * s, y - 150 * s), fill=(214, 64, 70, 255)); d.ellipse((x - 45 * s, y - 130 * s, x - 25 * s, y - 108 * s), fill=OLN); d.ellipse((x + 25 * s, y - 130 * s, x + 45 * s, y - 108 * s), fill=OLN); d.arc((x - 40 * s, y - 100 * s, x + 40 * s, y - 50 * s), 20, 160, fill=OLN, width=5)
def sc_cartero(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = blurred("sala_b", bg_sala, 8); c = bg_day().filter(ImageFilter.GaussianBlur(7)).convert("RGBA"); u = back(pr(T, t0 + .05, t0 + .5)); cartero(c, 760 + 120 * (1 - u), 760, 1.05)
    mat(c, T, lid, "feliz", 300, 580, .68); put(c, card_M(size=520, tilt=-6, w=900, h=700), 400, 1130, .5, -6, key=("cm",), off=14, blur=14)
    pill(c, 540, 220, "¡AL CARTERO TAMBIÉN!", (214, 64, 70), 52, -2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_sol(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = kbg(); glow(c, 540, 800, 560, (255, 226, 170), 90); put(c, paper_sol(), 540, 800, 1.0, -2, key=("ps",), off=18, blur=18)
    pill(c, 540, 230, "5 AÑOS", (63, 127, 208), 62, -2); sol_rayos(c, T, 840, 560); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_sol_m(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = kbg(); glow(c, 540, 800, 560, (255, 226, 170), 100); put(c, paper_sol(hl=True), 540, 800, 1.2, 1, key=None)
    pill(c, 540, 250, "LA s AL REVÉS", (214, 64, 70), 56, 2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_lapiz(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = blurred("sala_b", bg_sala, 8); tint(c, (6, 6, 30), 90); glow(c, 540, 840, 560, (255, 214, 140), 110); put(c, paper_sol(), 540, 860, .98, -2, key=("ps",), off=18, blur=18)
    u = pr(T, t0, t1); a = math.sin(clamp(u * 1.0) * math.pi)  # el lápiz se acerca y se retira
    im = Image.new("RGBA", (120, 620), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((40, 60, 80, 560), 12, fill=(214, 50, 56, 255), outline=OLN, width=5); d.polygon([(40, 560), (80, 560), (60, 615)], fill=(244, 214, 170, 255), outline=OLN); d.polygon([(52, 596), (68, 596), (60, 615)], fill=OLN)
    spr(c, im, 380 + 200 * (1 - a * .6), 520 + 160 * a - 100 * (1 - a) * 0, 1.0, 35 - 15 * a)
    pill(c, 540, 230, "NO LA CORREGÍ", (214, 64, 70), 56, -2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_noche(T, t0, t1, k, lid, z=(1.0, 1.14)):
    c = bg_night().convert("RGBA"); tint(c, (4, 4, 28), 90); glow(c, 540, 700, 520, (255, 214, 140), 80); mat(c, T, lid, "neutral", 540, 620, .75, ojos=True)
    d = ImageDraw.Draw(c, "RGBA")
    for i, (x, y, sz) in enumerate(((760, 520, 90), (830, 440, 70), (890, 380, 54))): d.text((x, y - 12 * math.sin(T * 2 + i)), "z", font=font(F_ANTON, sz), fill=(200, 220, 255, 230), anchor="mm")
    pill(c, 540, 230, "ESA NOCHE NO", (63, 127, 208), 56, 2); dust(c, T); return cm(c, T, t0, t1, k, z)
def box_img(open_=True):
    im = Image.new("RGBA", (760, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(40, 140), (720, 140), (680, 500), (80, 500)], fill=(196, 148, 92, 255), outline=OLN); d.rectangle((40, 120, 720, 170), fill=(170, 124, 74, 255), outline=OLN, width=5)
    d.rounded_rectangle((300, 260, 460, 330), 12, fill=(244, 232, 200, 255), outline=OLN, width=4); return im
def sc_caja(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = kbg(); glow(c, 540, 960, 560, (255, 226, 170), 100); bx, by = 540, 1000
    evs = [WI(lid, 9), WI(lid, 11), WI(lid, 13), WI(lid, 16)]; pics = [paper_garabato(1.0, ball=True), paper_circulos(1.0), card_M(size=520, tilt=-6, w=900, h=700), paper_sol()]
    put(c, box_img(), bx, by, 1.2, 0, key=None); 
    for i, (te, im) in enumerate(zip(evs, pics)):
        u = pr(T, te - .1, te + .55)
        if u <= 0: continue
        e = ease(u); put(c, im, bx + (-90 + 60 * i) * (1 - e) + (i - 1.5) * 10, 330 + (by - 70 - 330) * e, .5 - .18 * e, -10 + 8 * i, key=("bp", i), off=10, blur=10)
    pill(c, 540, 220, "4 PAPELES", (214, 64, 70), 60, -2); hearts(c, T, evs[-1], t1, 540, 900, 6, 260, 120); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_muro(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = kbg(); tint(c, (10, 10, 30), 30); d = ImageDraw.Draw(c, "RGBA"); d.rounded_rectangle((300, 300, 780, 1280), 20, fill=(120, 110, 130, 255), outline=OLN, width=6)
    for i in range(1, 9): d.line((300, 300 + i * 110, 780, 300 + i * 110), fill=(96, 88, 108, 255), width=4)
    d.text((540, 340), "ESCRIBIR", font=font(F_ANTON, 80), fill=YEL, anchor="mm"); mat(c, T, lid, "neutral", 540, 1000, .42); qmark(c, 780, 1050, 150, T)
    pill(c, 540, 220, "¿DE GOLPE?", (214, 64, 70), 62, -2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_escalones(T, t0, t1, k, lid, z=(1.0, 1.08)):
    c = kbg(); d = ImageDraw.Draw(c, "RGBA"); evs = [WI(lid, 8), WI(lid, 9), WI(lid, 10), WI(lid, 11)]; cols = [(214, 84, 70), (242, 140, 40), (80, 170, 110), (63, 127, 208)]; labs = ["rayas", "círculo", "M", "sol"]
    for i, te in enumerate(evs):
        u = back(pr(T, te - .1, te + .4))
        if u <= 0: continue
        x0 = 150 + 200 * i; h_ = 200 + 170 * i; top = 1290 - h_ * u
        d.rounded_rectangle((x0, top, x0 + 230, 1290), 14, fill=cols[i] + (255,), outline=OLN, width=6); d.text((x0 + 115, top + 55), labs[i], font=font(F_POP, 38), fill=(255, 255, 255), anchor="mm")
    u = pr(T, t0, t1); mat(c, T, lid, "feliz", 150 + 790 * ease(u), 700 + (1290 - 700) * 0 - 280 * ease(u) + 0, .34)
    pill(c, 540, 220, "CADA TRAZO, UN ESCALÓN", (63, 127, 208), 48, -2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_reloj(c, x, y, r, ang):
    d = ImageDraw.Draw(c, "RGBA"); d.ellipse((x - r, y - r, x + r, y + r), fill=(250, 246, 236, 255), outline=OLN, width=8)
    d.line((x, y, x + r * .55 * math.cos(ang), y + r * .55 * math.sin(ang)), fill=OLN, width=10); d.line((x, y, x + r * .8 * math.cos(ang / 12), y + r * .8 * math.sin(ang / 12)), fill=RED2, width=7)
def sc_prisa(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = blurred("sala_b", bg_sala, 8); tint(c, (255, 226, 170), 30); glow(c, 540, 760, 520, (255, 226, 170), 100); sc_reloj(c, 800, 400, 120, -1.2 + T * .08); mat(c, T, lid, "feliz", 400, 580, .7)
    pill(c, 540, 220, "SIN PRISA", (80, 170, 110), 62, -2); hearts(c, T, t0 + .3, t1, 400, 980, 6, 260, 120); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_tampoco(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = kbg(); glow(c, 540, 900, 600, (255, 226, 170), 120); put(c, box_img(), 540, 1010, 1.2, 0, key=None)
    for i, im in enumerate((paper_garabato(1.0, ball=True), paper_circulos(1.0), card_M(size=520, tilt=-6, w=900, h=700), paper_sol())): put(c, im, 380 + 90 * i, 740 - 20 * math.sin(T * 2 + i), .3, -8 + 6 * i, key=("bp", i), off=8, blur=8)
    pill(c, 540, 220, "YO TAMPOCO", (214, 64, 70), 62, 2); hearts(c, T, t0, t1, 540, 900, 8, 300, 140); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_pregunta(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = kbg(); glow(c, 540, 900, 620, (255, 226, 170), 120); put(c, box_img(), 540, 1000, 1.2, 0, key=None)
    u = back(pr(T, t0 + .05, t0 + .7)); put(c, paper_garabato(1.0, ball=True), 540, 800 - 140 * u, .5 + .1 * u, -4, key=("pb",), off=14, blur=14)
    qmark(c, 820, 560, 260, T); pill(c, 540, 220, "TU PRIMER DIBUJO GUARDADO", (63, 127, 208), 44, -2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_pregunta_f(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = kbg(); glow(c, 540, 820, 640, (255, 226, 170), 130); put(c, paper_garabato(1.0, ball=True), 540, 800, .9, -3, key=("pb",), off=18, blur=18)
    hearts(c, T, t0, t1, 540, 1000, 9, 420, 160); pill(c, 540, 220, "CUÉNTAMELO ABAJO", (214, 64, 70), 54, 2); dust(c, T); return cm(c, T, t0, t1, k, z)
# ---------------- nuevas escenas «Para ti, te kiero»
def ball_img(sz=460, seed=4):
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = random.Random(seed); n = 18
    pts = [(sz / 2 + (sz * .40 + r.uniform(-34, 30)) * math.cos(i / n * 2 * math.pi), sz / 2 + (sz * .38 + r.uniform(-34, 30)) * math.sin(i / n * 2 * math.pi)) for i in range(n)]
    d.polygon(pts, fill=(246, 242, 228, 255), outline=OLN)
    for i in range(0, n, 2): d.polygon([(sz / 2 + r.uniform(-30, 30), sz / 2 + r.uniform(-30, 30)), pts[i], pts[(i + 1) % n]], fill=(222, 216, 198, 255) if i % 4 == 0 else (252, 250, 240, 255))
    for i in range(7): d.line((pts[r.randrange(n)], pts[r.randrange(n)]), fill=(170, 162, 146, 255), width=4)
    d.line((sz * .35, sz * .45, sz * .6, sz * .4), fill=(214, 84, 70, 255), width=7); return im
def paper_back(p=1.0, w=_PW, h=_PH):
    im = paper_blank(w, h); r = random.Random(3); f = AN.hand(150)
    lines = [("para ti", 230, 130), ("te kiero", 480, 110)]; tot = sum(len(t) for t, _, _ in lines); k = int(tot * p + .999) if p > 0 else 0; idx = 0
    for txt, y, x0 in lines:
        x = x0
        for ch in txt:
            if idx >= k: return im
            sz = 150 + (60 if ch == "e" and idx == 0 else 0) if False else 150
            big = (ch == "e" and txt == "te kiero" and False)
            t = Image.new("RGBA", (200, 260), (0, 0, 0, 0)); ImageDraw.Draw(t).text((100, 130), ch, font=AN.hand(190 if ch == "k" else 150), fill=(214, 64, 70, 255) if ch == "k" else INK, anchor="mm")
            t = t.rotate(r.uniform(-18, 18), resample=Image.BICUBIC); im.alpha_composite(t, (int(x - 50), int(y - 130 + r.uniform(-14, 14)))); x += 70 if ch != " " else 30; idx += 1
    return im
def sc_n1_bin(T, t0, t1, k, lid, z=(1.0, 1.14)):
    c = kbg(); tint(c, (10, 10, 30), 90); bin_(c, 540, 1100, 1.15); u = pr(T, t0, t1)
    put(c, paper_garabato(1.0, ball=True), 540, 640 + 70 * u, .8, -6 + 10 * math.sin(T * 7) * .5, key=("pb",), off=18, blur=18)
    pill(c, 540, 240, "IBA A TIRARLO", (214, 64, 70), 58, -2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_n1_flip(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = kbg(); tint(c, (10, 10, 30), 60); glow(c, 540, 800, 560, (255, 226, 170), 100); u = ease(pr(T, t0 + .1, t1 - .1)); sx = abs(math.cos(u * math.pi))
    im = paper_garabato(1.0, ball=True) if u < .5 else paper_back(0.0)
    im = im.resize((max(8, int(im.width * sx)), im.height), Image.BILINEAR); put(c, im, 540, 800, 1.0, -3)
    pill(c, 540, 240, "¿QUÉ HAY DETRÁS?", (63, 127, 208), 54, 2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_morning(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = bg_cocina().filter(ImageFilter.GaussianBlur(7)).convert("RGBA"); tint(c, (255, 226, 170), 24); u = back(pr(T, t0 + .05, t0 + .5)); mat(c, T, lid, "feliz", 540, 560, .68)
    put(c, paper_garabato(1.0, ball=True), 540, 1130 + 40 * (1 - u), .6, 3 * math.sin(T * 3), key=("pb",), off=16, blur=16); _thumbs(c, 540, 1130, .6)
    pill(c, 540, 220, "7:45 DE LA MAÑANA", (63, 127, 208), 50, -2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_phone(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = bg_cocina().filter(ImageFilter.GaussianBlur(8)).convert("RGBA"); tint(c, (255, 226, 170), 24); phone(c, T, 540, 820, 1.35, 1.0, True, -4)
    put(c, paper_garabato(1.0, ball=True), 220, 1180, .34, -12, key=("pb",), off=10, blur=10); pill(c, 540, 220, "CON PRISA", (214, 64, 70), 62, 2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_bonito_m(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = bg_cocina().filter(ImageFilter.GaussianBlur(7)).convert("RGBA"); tint(c, (255, 226, 170), 24); kind = "feliz" if T < (t0 + t1) / 2 else "timido"
    mat(c, T, lid, kind, 540, 560, .68); put(c, paper_garabato(1.0, ball=True), 540, 1130, .6, 2, key=("pb",), off=16, blur=16); _thumbs(c, 540, 1130, .6)
    pill(c, 540, 220, "«QUÉ BONITO, CARIÑO»", (214, 64, 70), 46, -2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_encimera(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = kbg(); tint(c, (255, 226, 170), 10); put(c, paper_garabato(1.0, ball=True), 440, 820, .8, -5, key=("pb",), off=16, blur=16); phone(c, T, 800, 1000, .9, 1.0, False, 8)
    pill(c, 540, 230, "SIN MIRARLO", (214, 64, 70), 60, -2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_noche_cocina(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = bg_cocina().filter(ImageFilter.GaussianBlur(7)).convert("RGBA"); tint(c, (6, 6, 34), 150); glow(c, 540, 820, 480, (255, 214, 140), 90)
    put(c, paper_garabato(1.0, ball=True), 540, 820, .78, -4, key=("pb",), off=16, blur=16); pill(c, 540, 230, "ESA NOCHE", (63, 127, 208), 62, -2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_otro_mas(T, t0, t1, k, lid, z=(1.0, 1.14)):
    c = kbg(); tint(c, (6, 6, 34), 110); glow(c, 540, 800, 520, (255, 214, 140), 90); put(c, paper_garabato(1.0, ball=True), 540, 800, 1.0, 5, key=("pb",), off=20, blur=20)
    pill(c, 540, 230, "OTRO GARABATO MÁS", (214, 64, 70), 54, 2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_arruga(T, t0, t1, k, lid, z=(1.0, 1.14)):
    c = kbg(); tint(c, (6, 6, 34), 120); glow(c, 540, 800, 500, (255, 214, 140), 90); u = ease(pr(T, t0 + .1, t1 - .2))
    if u < .75: put(c, paper_garabato(1.0, ball=True), 540, 800, .9 * (1 - .6 * u) + .1, -10 * u + 6 * math.sin(T * 18) * u, key=None)
    else: put(c, ball_img(), 540, 800, .8, 0, key=("ball",), off=14, blur=14)
    pill(c, 540, 230, "LO ARRUGUÉ", (214, 64, 70), 62, -2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_cubo(T, t0, t1, k, lid, z=(1.0, 1.16)):
    c = kbg(); tint(c, (6, 6, 34), 140); bin_(c, 540, 1150, 1.2); put(c, ball_img(), 540, 700 + 12 * math.sin(T * 3), .7, 8 * math.sin(T * 2), key=("ball",), off=14, blur=14)
    pill(c, 540, 230, "ENCIMA DEL CUBO", (214, 64, 70), 54, 2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_gira_bola(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = kbg(); tint(c, (6, 6, 34), 110); glow(c, 540, 800, 560, (255, 214, 140), 120); u = ease(pr(T, t0 + .1, t1 - .3))
    if u < .35: put(c, ball_img(), 540, 800, .8 + .4 * u, 40 * u, key=None)
    else: put(c, paper_back(0.0), 540, 800, .5 + .55 * ease((u - .35) / .65), -8 * (1 - u), key=None, alpha=min(1.0, (u - .35) * 4))
    pill(c, 540, 230, "ALGO POR DETRÁS…", (63, 127, 208), 52, -2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_back_letras(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = kbg(); glow(c, 540, 800, 560, (255, 226, 170), 110); put(c, paper_back(1.0), 540, 800, 1.0, -2, key=("pbk",), off=18, blur=18)
    pill(c, 540, 230, "LETRAS TORCIDAS", (214, 64, 70), 56, 2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_letras_macro(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = kbg(); glow(c, 540, 800, 560, (255, 226, 170), 110); put(c, paper_back(1.0), 380, 800, 1.45, -2, key=None); pill(c, 540, 230, "UNA e ENORME", (63, 127, 208), 56, -2); dust(c, T); return cm(c, T, t0, t1, k, z, .35, .5)
def sc_kiero(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = kbg(); glow(c, 540, 800, 600, (255, 226, 170), 130); u = pr(T, t0 + .05, t1 - .3); put(c, paper_back(u), 540, 800, 1.08, -2, key=None)
    pill(c, 540, 230, "PARA TI. TE KIERO.", (214, 64, 70), 54, 2); hearts(c, T, t0 + .8, t1, 540, 1000, 8, 380, 160); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_kiero_h(T, t0, t1, k, lid, z=(1.0, 1.14)):
    c = kbg(); glow(c, 540, 800, 640, (255, 226, 170), 150); im = paper_back(1.0); d = ImageDraw.Draw(im); d.ellipse((310, 400, 470, 590), outline=RED2, width=10)
    put(c, im, 540, 800, 1.12, 1, key=None); pill(c, 540, 230, "¡CON K!", (80, 170, 110), 66, -2); chispas2(c, T, 540, 800, t0 + .2, 12, 200, 480, 1.2); hearts(c, T, t0, t1, 540, 1000, 9, 420, 160); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_flash(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = kbg(); tint(c, (255, 200, 140), 40); glow(c, 540, 700, 540, (255, 226, 170), 120); mat(c, T, lid, "concentra", 540, 560, .7); put(c, paper_blank(), 540, 1130, .7, 3, key=("pbl",), off=16, blur=16)
    pill(c, 540, 220, "ESA MAÑANA", (242, 140, 40), 58, -2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_flash2(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = kbg(); tint(c, (255, 200, 140), 40); glow(c, 540, 800, 560, (255, 226, 170), 120); u = pr(T, t0, t1 - .2); put(c, paper_back(u), 540, 800, 1.0, -2, key=None)
    sc_reloj(c, 880, 330, 90, T * 3); pill(c, 540, 230, "INTENTANDO ESCRIBIRLO", (242, 140, 40), 46, 2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_triste2(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = blurred("sala_b", bg_sala, 8); tint(c, (6, 6, 30), 60); mat(c, T, lid, "triste", 540, 560, .7); put(c, paper_garabato(1.0, ball=True), 540, 1130, .55, 2, key=("pb",), off=14, blur=14)
    pill(c, 540, 220, "BONITO… SIN MIRAR", (63, 127, 208), 50, -2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_phone_dim(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = kbg(); tint(c, (6, 6, 30), 90); phone(c, T, 540, 800, 1.2, 1.0, True, 4); put(c, paper_garabato(1.0, ball=True), 800, 1150, .3, 10, key=("pb",), off=10, blur=10)
    pill(c, 540, 230, "NI LO MIRÉ", (214, 64, 70), 62, 2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_iman(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = bg_cocina().filter(ImageFilter.GaussianBlur(8)).convert("RGBA"); tint(c, (255, 226, 170), 20); fridge(c); u = back(pr(T, t0 + .05, t0 + .55))
    put(c, paper_back(1.0), 540, 880 - 160 * (1 - u), .5 * (.7 + .3 * u), -4 * u, key=("pbk",), off=12, blur=12); d = ImageDraw.Draw(c, "RGBA")
    for x, y, col in ((330, 700, (214, 64, 70)), (750, 700, (80, 170, 110))): d.ellipse((x - 28, y - 28, x + 28, y + 28), fill=col + (255,), outline=OLN, width=4)
    pill(c, 540, 220, "EN LA NEVERA", (80, 170, 110), 56, -2); hearts(c, T, t0 + .5, t1, 540, 1000, 6, 280, 120); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_mateo_nevera(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = bg_cocina().filter(ImageFilter.GaussianBlur(8)).convert("RGBA"); tint(c, (255, 226, 170), 20); mat(c, T, lid, "feliz", 330, 560, .7); put(c, paper_back(1.0), 780, 860, .52, 5, key=("pbk",), off=12, blur=12)
    pill(c, 540, 220, "CON UN IMÁN", (214, 64, 70), 58, 2); hearts(c, T, t0 + .3, t1, 400, 1000, 7, 300, 120); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_nuevo(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = bg_cocina().filter(ImageFilter.GaussianBlur(7)).convert("RGBA"); tint(c, (255, 226, 170), 24); mat(c, T, lid, "feliz", 540, 560, .68); u = back(pr(T, t0 + .05, t0 + .5))
    put(c, paper_garabato(1.0), 540, 1130 + 50 * (1 - u), .6, 3 * math.sin(T * 3), key=("pg",), off=16, blur=16); _thumbs(c, 540, 1130, .6); pill(c, 540, 220, "MAÑANA, OTRO", (63, 127, 208), 58, -2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_ojo(T, t0, t1, k, lid, z=(1.0, 1.16)):
    c = kbg(); glow(c, 540, 780, 600, (255, 226, 170), 140); d = ImageDraw.Draw(c, "RGBA"); u = ease(pr(T, t0, t1))
    d.ellipse((190, 560, 890, 1000), fill=(255, 255, 255, 255), outline=OLN, width=10); ix = 540 + 70 * math.sin(T * 2); d.ellipse((ix - 150, 650, ix + 150, 910), fill=(86, 54, 36, 255)); d.ellipse((ix - 70, 700, ix + 70, 860), fill=OLN); d.ellipse((ix - 90, 690, ix - 40, 740), fill=(255, 255, 255, 255))
    pill(c, 540, 230, "MIRAR DE VERDAD", (80, 170, 110), 56, 2); hearts(c, T, t0, t1, 540, 1000, 8, 380, 160); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_fin_q(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = bg_cocina().filter(ImageFilter.GaussianBlur(8)).convert("RGBA"); tint(c, (255, 226, 170), 20); fridge(c); put(c, paper_back(1.0), 540, 800, .5, -4, key=("pbk",), off=12, blur=12)
    qmark(c, 820, 520, 240, T); pill(c, 540, 220, "¿Y A TI?", (214, 64, 70), 66, -2); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_fin_h(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = kbg(); glow(c, 540, 820, 660, (255, 226, 170), 150); put(c, paper_back(1.0), 540, 800, .95, -3, key=("pbk",), off=18, blur=18)
    hearts(c, T, t0, t1, 540, 1000, 10, 460, 180); pill(c, 540, 230, "CUÉNTAMELO ABAJO", (214, 64, 70), 54, 2); dust(c, T); return cm(c, T, t0, t1, k, z)
SPEC = {
 "N1_giro": [sc_n1_bin, sc_n1_flip],
 "N2_hijo": [sc_morning, sc_phone],
 "N3_bonito": [sc_bonito_m, sc_encimera],
 "N4_noche": [sc_noche_cocina, sc_otro_mas],
 "N5_arrugue": [sc_arruga, sc_cubo],
 "N6_detras": [sc_gira_bola],
 "N7_letras": [sc_back_letras, sc_letras_macro],
 "N8_kiero": [sc_kiero, sc_kiero_h],
 "N9_manana": [sc_flash, sc_flash2],
 "N10_sinmirar": [sc_triste2, sc_phone_dim],
 "N11_nevera": [sc_iman, sc_mateo_nevera],
 "N12_mirar": [sc_nuevo, sc_ojo],
 "N13_pregunta": [sc_fin_q, sc_fin_h]}
CUTS = {}

def build_shots():
    out = []
    for lid in IDS:
        a, b = span(lid); fs = SPEC[lid]
        ts = [a] + (CUTS[lid]() if lid in CUTS else [a + (b - a) * i / len(fs) for i in range(1, len(fs))]) + [b]
        assert len(ts) - 1 == len(fs), lid
        for i, fn in enumerate(fs): out.append((ts[i], ts[i + 1], fn, i, lid))
    res = []; PAR.clear()
    for t0, t1, fn, k, lid in out:
        m = max(1, math.ceil((t1 - t0) / 2.6))
        for j in range(m): res.append((t0 + (t1 - t0) * j / m, t0 + (t1 - t0) * (j + 1) / m, fn, k + j, lid)); PAR.append((t0, t1))
    return res
PAR = []
SHOTS = build_shots(); SHOTS[-1] = (SHOTS[-1][0], TOTAL, *SHOTS[-1][2:]); PAR[-1] = (PAR[-1][0], TOTAL)
SHAKES += [(S("N6_detras") + .02, 3, .2)]
PUNCH += [(S("N1_giro"), .05), (S("N8_kiero"), .05)]

def _render(i, T):
    t0, t1, fn, k, lid = SHOTS[i]; p0, p1 = PAR[i]
    return fn(T, p0, p1, k, lid).convert("RGBA")
def frame(T):
    for i, (t0, t1, fn, k, lid) in enumerate(SHOTS):
        if t0 <= T < t1 or (t1 == TOTAL and T >= t0): break
    c = _render(i, T); TR = .14
    if i > 0 and T - t0 < TR and SHOTS[i - 1][2] is not fn: c = Image.blend(_render(i - 1, T), c, ease((T - t0) / TR))
    c = apply_cam_fx(c, T); c.alpha_composite(_GRA[int(T * 24) % 3]); c.alpha_composite(vig2()); draw_caption(c, T); return c.convert("RGB")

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
        with Pool(min(3, os.cpu_count() or 2), maxtasksperchild=1) as pl: pl.map(render_scene, ids)
        with open(os.path.join(TMP, "list.txt"), "w") as fh:
            for i in range(len(SHOTS)): fh.write(f"file 's{i:02d}.mp4'\n")
