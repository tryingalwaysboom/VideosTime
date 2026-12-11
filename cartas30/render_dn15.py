"""Video suelto «El sobre de la abuela» P1 (madre narradora, no sale). Uso: python3 render_dn15.py still 3 12.5 | scenes | info"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_dn15"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dn15")
sys.path.insert(0, HERE)
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py")); R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter
import art as A
import art_c as C
import art_n8 as AN
import art_n9 as AM
import art_m2 as M
from art import font, F_ANTON, F_AND, F_BAL, W, H
TMP = os.path.join(HERE, "tmp_dn15"); os.makedirs(TMP, exist_ok=True); FPS = 30
ease, clamp, back = R.ease, R.clamp, R.back

# ---------------------------------------------------------------- tiempos
R.GAP.clear()
IDL = ["N1_hook","M2_robar","N3_tira","N4_anoche","A5_noches","M6_regadera","N7_saca","M8_comoyo","N9_estrella","M10_bien","N11_firme","M12_regadera2","N13_pasos","A14_noabras"]
BASE = {k: .14 for k in IDL}; BASE["N1_hook"] = .1; BASE["N3_tira"] = .25
R.LINEAS[:] = [l for l in R.LINEAS if l[0] in IDL]
FLEXW = {k: 1.0 for k in IDL[1:]}
COLA = .12; LAST = "A14_noabras"
R.GAP.update(BASE); _tl, _ = R.timeline(); _fin = _tl[LAST][1] - .1 + COLA
OBJ = max(64.0, float(math.ceil(_fin + .05))); _extra = (OBJ - COLA) - (_tl[LAST][1] - .1)
for _k, _w in FLEXW.items(): R.GAP[_k] = BASE[_k] + _extra * _w / sum(FLEXW.values())
R.TL, R.TOTAL = R.timeline(); R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}; R.TOTAL = OBJ
TL, TOTAL = R.TL, R.TOTAL; S, E = R.S, R.E; LINEAS = R.LINEAS
LINEAS = [l for l in LINEAS if l[0] in IDL]; IDS = [l[0] for l in LINEAS]; WHO = {l[0]: l[1] for l in LINEAS}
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
def tag(c, text, x, y, col=(232, 72, 59), rot=-6, size=60):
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
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "voz_dn15", lid + ".wav"), "-f", "f32le", "-ac", "1", "-ar", "8000", "-"], capture_output=True).stdout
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
# ================================================================ P1 «El sobre de la abuela»
BROWN = (150, 98, 60); BROWNS = (112, 70, 42); PAPEL = (255, 252, 240)
_SALA = {}
def sala(noche=False):
    if noche not in _SALA:
        b = Image.open(os.path.join(HERE, "..", "mateo30", "layers", "bg_sala.png")).convert("RGBA").resize((W, H), Image.LANCZOS)
        if noche:
            b.alpha_composite(Image.new("RGBA", (W, H), (16, 12, 46, 150)))
            g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
            for r, al in ((620, 26), (440, 34), (280, 46), (150, 60)): gd.ellipse((930 - r, 640 - r, 930 + r, 640 + r), fill=(255, 206, 120, al))
            b.alpha_composite(g.filter(ImageFilter.GaussianBlur(40)))
        _SALA[noche] = b
    return _SALA[noche].copy()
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
def hoja_t(T, w=620, h=760, p=1.0, seed=3, tremor=1.0, lineas=8):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, w - 6, h - 6), 14, fill=PAPEL + (255,), outline=OLN, width=7)
    rr = random.Random(seed)
    for i in range(lineas):
        y = 90 + i * 76; d.line((40, y + 22, w - 40, y + 22), fill=(190, 205, 235, 255), width=3)
        if (i + 1) / lineas > p + .125: continue
        frac = clamp((p * lineas - i)); n = int((w - 140) / 14 * frac); pts = []
        for j in range(n + 1):
            x = 56 + j * 14; pts.append((x, y + 6 * math.sin(j * 1.3 + i) * tremor + rr.uniform(-4, 4) * tremor - 10 * (j % 5 == 0) * min(1, tremor)))
        if len(pts) > 1: d.line(pts, fill=(60, 80, 150, 255), width=6, joint="curve")
    return im
def sobre(c, x, y, s=1.0, rot=0.0, gordo=1.0, T=0):
    w, h = 430, 290; im = Image.new("RGBA", (w + 80, h + 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ox, oy = 40, 70
    for k in range(int(5 * gordo), 0, -1):
        d.rounded_rectangle((ox + k * 7, oy - k * 6, ox + w + k * 7, oy + h - k * 6), 14, fill=(244, 240, 226, 255), outline=OLN, width=5)
    d.rounded_rectangle((ox, oy, ox + w, oy + h), 14, fill=(255, 253, 246, 255), outline=OLN, width=7)
    d.line((ox + 8, oy + h - 8, ox + w // 2, oy + h // 2 + 14), fill=(200, 190, 170, 255), width=5); d.line((ox + w - 8, oy + h - 8, ox + w // 2, oy + h // 2 + 14), fill=(200, 190, 170, 255), width=5)
    d.polygon([(ox + 4, oy + 4), (ox + w - 4, oy + 4), (ox + w // 2, oy + h // 2 + 20)], fill=(246, 241, 226, 255), outline=OLN)
    d.line((ox + 4, oy + 4, ox + w // 2, oy + h // 2 + 20), fill=OLN, width=6); d.line((ox + w - 4, oy + 4, ox + w // 2, oy + h // 2 + 20), fill=OLN, width=6)
    d.ellipse((ox + w // 2 - 24, oy + h // 2 - 4, ox + w // 2 + 24, oy + h // 2 + 44), fill=(214, 70, 74, 255), outline=OLN, width=5)
    spr(c, im, x, y, s, rot)
def aparador(c, x, y, s=1.0, cajon=0.0, con_sobre=True, atasca=0.0):
    """Aparador visto de frente; cajón de abajo con apertura 0..1."""
    w, h = 820, 520; im = Image.new("RGBA", (w + 60, h + 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ox, oy = 30, 40
    for lx in (ox + 40, ox + w - 80): d.rectangle((lx, oy + h - 20, lx + 40, oy + h + 150), fill=BROWNS + (255,), outline=OLN, width=6)
    d.rounded_rectangle((ox, oy, ox + w, oy + h), 20, fill=BROWN + (255,), outline=OLN, width=8)
    d.rounded_rectangle((ox - 14, oy - 22, ox + w + 14, oy + 30), 12, fill=(176, 122, 76, 255), outline=OLN, width=7)
    d.rounded_rectangle((ox + 34, oy + 64, ox + w - 34, oy + 232), 12, fill=(168, 112, 70, 255), outline=OLN, width=6)
    d.ellipse((ox + w // 2 - 22, oy + 134, ox + w // 2 + 22, oy + 178), fill=(238, 196, 90, 255), outline=OLN, width=5)
    ya = oy + 262; ex = int(150 * cajon)
    if cajon > 0:
        d.rounded_rectangle((ox + 34, ya, ox + w - 34, ya + 186 + ex // 2), 12, fill=(60, 36, 24, 255), outline=OLN, width=6)
        if con_sobre: d.rounded_rectangle((ox + 170, ya + 36, ox + w - 170, ya + 150 + ex // 3), 8, fill=(255, 253, 246, 255), outline=OLN, width=5)
    d.rounded_rectangle((ox + 34, ya + ex, ox + w - 34, ya + 168 + ex), 12, fill=(168, 112, 70, 255), outline=OLN, width=6)
    d.ellipse((ox + w // 2 - 22, ya + ex + 62, ox + w // 2 + 22, ya + ex + 106), fill=(238, 196, 90, 255), outline=OLN, width=5)
    spr(c, im, x + atasca * 6 * math.sin(atasca * 90), y, s, 0)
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
def luna(c, x, y, s=1.0):
    d = ImageDraw.Draw(c); r = 70 * s; d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 238, 170), outline=OLN, width=6); d.ellipse((x - r * .3, y - r * 1.1, x + r * 1.3, y + r * .9), fill=(24, 20, 60, 255))
def estrellas(c, T, n=9, seed=5):
    rr = random.Random(seed); d = ImageDraw.Draw(c)
    for i in range(n):
        x, y = rr.randint(60, 1020), rr.randint(300, 760); r = 7 + 5 * math.sin(T * 3 + i)
        d.polygon([(x, y - r * 2), (x + r * .6, y - r * .6), (x + r * 2, y), (x + r * .6, y + r * .6), (x, y + r * 2), (x - r * .6, y + r * .6), (x - r * 2, y), (x - r * .6, y - r * .6)], fill=(255, 236, 140))
# ---- planos
def cm(c, T, t0, t1, k, z=(1.0, 1.07), fx=.5, fy=.5): return cam(c, T, t0, t1, k, fx, fy, z)
def sh_a1(T, t0, t1, k, lid):
    c = sala(True); estrellas(c, T, 6); u = ease(pr(T, t0 + .3, t0 + 1.2)); abuela(c, T, lid, 540, 640, .95)
    hj = hoja_t(T, 420, 520, 1.0, 3, 1.0); spr(c, hj, 540, 1020 - 20 * u, .9, -5 + 3 * math.sin(T * 8) * (1 - u))
    tag(c, "LA ABUELA ESCRIBE", 540, 232, (63, 130, 150), -3, 66); return cm(c, T, t0, t1, k)
def sh_a2(T, t0, t1, k, lid):
    c = sala(True); estrellas(c, T, 6, 9); ts = WI("N4_anoche", 8) - .05; tc = WI("N4_anoche", 10) - .05
    p = clamp((T - ts) / max(.5, tc - ts - .3)); spr(c, hoja_t(T, 640, 780, p, 3, 1.0 + .5 * math.sin(T * 9)), 540, 900, 1.0, -3 + math.sin(T * 7))
    cov = ease(pr(T, tc, tc + .35)); im = Image.new("RGBA", (760, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, 750, 550), 160, fill=(122, 76, 150, 255), outline=OLN, width=8); d.ellipse((600, 180, 740, 330), fill=(244, 190, 150, 255), outline=OLN, width=6)
    spr(c, im, 540 + 700 * (1 - cov), 960, 1.0, 0); tag(c, "…Y LA TAPA" if T >= tc else "ESCRIBE A ESCONDIDAS", 540, 232, (226, 72, 74), -3, 70); return cm(c, T, t0, t1, k)
def sh_m2(T, t0, t1, k, lid):
    c = sala(True); estrellas(c, T, 6, 2); abuela(c, T, lid, 760, 640, .55); mat(c, T, lid, "timido", 330, 820, .92)
    qmark(c, 600, 430, 180, T); tag(c, "¿QUÉ ESCRIBES?", 540, 232, (63, 130, 150), -3, 70); return cm(c, T, t0, t1, k)
def sh_m2b(T, t0, t1, k, lid):
    c = sala(True); mat(c, T, lid, "feliz", 540, 860, .95); burbuja(c, 790, 520, .52, T); tag(c, "¿UNA CARTA PARA EL RATÓN PÉREZ?", 540, 232, (240, 130, 60), -3, 50); return cm(c, T, t0, t1, k)
def sh_a3(T, t0, t1, k, lid):
    c = sala(True); estrellas(c, T, 6, 4); luna(c, 860, 470, 1.0); abuela(c, T, lid, 540, 760, 1.0); tag(c, "A LA CAMA", 540, 232, (232, 100, 70), -3, 76); return cm(c, T, t0, t1, k, (1.0, 1.06))
def sh_a3b(T, t0, t1, k, lid):
    c = sala(True); estrellas(c, T, 6, 4); abuela(c, T, lid, 540, 760, 1.0); tag(c, "QUIEN MUCHO CURIOSEA…", 540, 232, (63, 130, 150), -3, 56); return cm(c, T, t0, t1, k, (1.0, 1.06))
def sh_n4a(T, t0, t1, k, lid):
    c = sala(True); u = ease(pr(T, t0, t0 + 2.0)); h = hoja_t(T, 520, 640, 1.0, 3, 1.0); spr(c, h, 540, 800 - 40 * u, .8 * (1 - .25 * u), -4)
    sobre(c, 540, 1120, 1.0, 0, 1.0); tag(c, "LA META EN UN SOBRE", 540, 232, (63, 130, 150), -3, 64); return cm(c, T, t0, t1, k)
def sh_n4b(T, t0, t1, k, lid):
    c = sala(True); u = back(pr(T, t0, t0 + .4)); sobre(c, 540, 820, 1.35 * u + .01, -4 + 2 * math.sin(T * 3), 1.4); tag(c, "YA ABULTADO", 540, 232, (232, 100, 70), -3, 72); return cm(c, T, t0, t1, k)
def sh_m5(T, t0, t1, k, lid):
    c = sala(True); mat(c, T, lid, "timido", 400, 880, .9); sobre(c, 800, 1010, .8, 6, 1.4); qmark(c, 820, 650, 170, T); tag(c, "TAN GORDITO", 540, 232, (240, 130, 60), -3, 76); return cm(c, T, t0, t1, k)
def sh_a6(T, t0, t1, k, lid):
    c = sala(True); estrellas(c, T, 7, 7); abuela(c, T, lid, 540, 760, 1.0); tag(c, "MUCHAS NOCHES", 540, 232, (63, 130, 150), -3, 72); return cm(c, T, t0, t1, k, (1.0, 1.06))
def sh_a6b(T, t0, t1, k, lid):
    c = sala(True); luna(c, 300, 520, 1.1); estrellas(c, T, 12, 8); sobre(c, 640, 960, 1.15, -5, 1.5, T); tag(c, "UNA POR NOCHE", 540, 232, (232, 100, 70), -3, 72); return cm(c, T, t0, t1, k)
def sh_n7a(T, t0, t1, k, lid):
    c = sala(True); abuela(c, T, lid, 760, 640, .6); mat(c, T, lid, "feliz", 330, 880, .9); tag(c, "UNA MANO AL PELO", 540, 232, (63, 130, 150), -3, 66); return cm(c, T, t0, t1, k)
def sh_n7b(T, t0, t1, k, lid):
    c = sala(True); aparador(c, 540, 960, 1.0, ease(pr(T, t0, t0 + .6)) * (1 - ease(pr(T, t1 - 1.0, t1 - .4))), True); tag(c, "LA OTRA, AL CAJÓN", 540, 232, (232, 100, 70), -3, 66); return cm(c, T, t0, t1, k)
def sh_n8a(T, t0, t1, k, lid):
    c = sala(False); sol_rayos(c, T, 800, 100, 8); maceta(c, 220, 880, 1.0, T); abuela(c, T, lid, 760, 620, .5); tag(c, "AL DÍA SIGUIENTE", 540, 232, (63, 130, 150), -3, 70); return cm(c, T, t0, t1, k)
def sh_n8b(T, t0, t1, k, lid):
    c = sala(False); aparador(c, 540, 1000, .95, 0); mat(c, T, lid, "concentra", 540, 660, .5, rot=0); tag(c, "DE PUNTILLAS", 540, 232, (240, 130, 60), -3, 72); return cm(c, T, t0, t1, k)
def sh_n8c(T, t0, t1, k, lid):
    c = sala(False); aparador(c, 540, 1000, .95, .0 + .1 * math.sin(T * 5) ** 2, True); tag(c, "TIRANDO DEL CAJÓN", 540, 232, (226, 72, 74), -3, 64); return cm(c, T, t0, t1, k, (1.0, 1.08), .5, .62)
def sh_m9a(T, t0, t1, k, lid):
    c = sala(False); mat(c, T, lid, "feliz", 540, 860, .95); tag(c, "NO ES ROBAR", 540, 232, (232, 100, 70), -3, 76); return cm(c, T, t0, t1, k)
def sh_m9b(T, t0, t1, k, lid):
    c = sala(False); sol_rayos(c, T, 540, 300, 10); mat(c, T, lid, "concentra", 400, 880, .9); lupa(c, 760, 900, 1.0 + .04 * math.sin(T * 4), -20 + 8 * math.sin(T * 3)); tag(c, "ES INVESTIGAR", 540, 232, (63, 130, 150), -3, 76); return cm(c, T, t0, t1, k)
def sh_n10a(T, t0, t1, k, lid):
    c = sala(False); aparador(c, 540, 1000, .95, .06 * abs(math.sin(T * 9)), True, atasca=1.0); mat(c, T, lid, "concentra", 540, 640, .5); tag(c, "SE ATASCA", 540, 232, (226, 72, 74), -3, 76); return cm(c, T, t0, t1, k)
def sh_n10b(T, t0, t1, k, lid):
    c = sala(False); aparador(c, 540, 1000, .95, ease(pr(T, t0 + .2, t0 + 1.0)), True); chispas(c, T, 540, 1200, t0 + .2, 8, 60, 220, .8); tag(c, "¡Y CEDE!", 540, 232, (80, 190, 120), -3, 80); return cm(c, T, t0, t1, k, (1.0, 1.08), .5, .62)
def sh_n11a(T, t0, t1, k, lid):
    c = sala(False); u = ease(pr(T, t0, t0 + .9)); sobre(c, 540, 1100 - 260 * u, 1.2, 0, 1.4); tag(c, "SACA EL SOBRE", 540, 232, (63, 130, 150), -3, 70); return cm(c, T, t0, t1, k)
def sh_n11b(T, t0, t1, k, lid):
    c = sala(False); u = ease(pr(T, t0, t0 + .9)); h = hoja_t(T, 620, 760, .55, 3, 1.4); spr(c, h, 540, 1500 - 620 * u, 1.0, -3 + 1.5 * math.sin(T * 8)); sobre(c, 540, 1180, 1.25, 0, 1.4); tag(c, "UNA LETRA QUE TIEMBLA", 540, 232, (226, 72, 74), -3, 60); return cm(c, T, t0, t1, k)
def sh_m12a(T, t0, t1, k, lid):
    c = sala(False); sol_rayos(c, T, 540, 200, 10); mat(c, T, lid, "feliz", 540, 860, .95); tag(c, "¡MIRA, MAMI!", 540, 232, (240, 130, 60), -3, 80); return cm(c, T, t0, t1, k)
def sh_m12b(T, t0, t1, k, lid):
    c = sala(False); h1 = hoja_t(T, 420, 520, 1.0, 3, 1.4, 6); h2 = hoja_t(T, 420, 520, 1.0, 11, 1.6, 6); spr(c, h1, 300, 880, .8, -4); spr(c, h2, 780, 880, .8, 4)
    tag(c, "ABUELA", 300, 560, (130, 80, 160), -3, 54); tag(c, "MATEO", 780, 560, (63, 127, 208), 3, 54); tag(c, "ESCRIBEN IGUAL", 540, 232, (80, 190, 120), -3, 68); return cm(c, T, t0, t1, k)
def sh_n13a(T, t0, t1, k, lid):
    c = sala(False); u = ease(pr(T, t0, t1)); sobre(c, 540, 960, 1.1, -2, 1.4); h = hoja_t(T, 560, 680, .6, 3, 1.4); spr(c, h, 540, 760 - 20 * u, .85, -3); tag(c, "TE ACERCAS A LEER…", 540, 232, (63, 130, 150), -3, 62); return cm(c, T, t0, t1, k, (1.0, 1.1))
def sh_n13b(T, t0, t1, k, lid):
    c = sala(False); oscuro(c, .28); u = pr(T, t0, t1); d = ImageDraw.Draw(c, "RGBA")
    for i, (x, y) in enumerate([(300, 1560), (470, 1480), (330, 1400), (520, 1330)]):
        a = clamp(u * 4.5 - i); 
        if a > 0: d.ellipse((x - 70, y - 28, x + 70, y + 28), fill=(40, 26, 24, int(235 * a)), outline=(20, 14, 34, int(255 * a)), width=5)
    abuela(c, T, lid, 880, 800, .55 * (.7 + .3 * u), mood="guino"); tag(c, "SUS PASOS…", 540, 232, (226, 72, 74), -3, 76); return cm(c, T, t0, t1, k)
def sh_a14a(T, t0, t1, k, lid):
    c = sala(False); oscuro(c, .12); abuela(c, T, lid, 560, 780, .95, mood="sorpresa"); sobre(c, 250, 1130, .6, -10, 1.4); tag(c, "¡NO ABRAS ESE…!", 540, 232, (226, 72, 74), -3, 74); return cm(c, T, t0, t1, k, (1.0, 1.1))
def sh_a14b(T, t0, t1, k, lid):
    c = sala(False); oscuro(c, .3); mat(c, T, lid, "timido", 300, 900, .8); sobre(c, 330, 1160, .7, 0, 1.4); abuela(c, T, lid, 780, 760, .7, mood="sorpresa"); tag(c, "¡MATEO!", 540, 232, (226, 72, 74), -3, 90); return cm(c, T, t0, t1, k, (1.0, 1.12))
def WR(fn, txt):
    def g(T, t0, t1, k, lid):
        TAGOVR[0] = txt
        try: return fn(T, t0, t1, k, lid)
        finally: TAGOVR[0] = None
    g.__name__ = fn.__name__ + "_" + str(abs(hash(txt)) % 999); return g
def sh_star(T, t0, t1, k, lid):
    c = sala(False); sol_rayos(c, T, 800, 100, 8); u = ease(pr(T, WI("N9_estrella", 3), WI("N9_estrella", 8)))
    spr(c, hoja_t(T, 640, 780, 1.0, 5, 1.0), 540, 900, 1.0, -3 + math.sin(T * 3))
    d = ImageDraw.Draw(c, "RGBA"); cx, cy, r = 740, 640, 96 * (.2 + .8 * back(clamp(u)))
    pts = [(cx + (r if i % 2 == 0 else r * .45) * math.sin(i * math.pi / 5), cy - (r if i % 2 == 0 else r * .45) * math.cos(i * math.pi / 5)) for i in range(10)]
    if u > 0: d.polygon(pts, fill=(255, 214, 84, 255), outline=OLN)
    chispas(c, T, cx, cy, WI("N9_estrella", 8), 10, 60, 240, 1.0)
    tag(c, "UNA ESTRELLITA", 540, 232, (240, 130, 60), -3, 76); return cm(c, T, t0, t1, k, (1.0, 1.12))
def sh_firme(T, t0, t1, k, lid):
    c = sala(False); u = ease(pr(T, t0 + .1, t0 + .6))
    spr(c, hoja_t(T, 460, 620, 1.0, 11, 0.0), 300, 900, .8, -3 + 2 * math.sin(T * 2)); spr(c, hoja_t(T, 460, 620, 1.0, 5, 1.0 + .5 * math.sin(T * 9)), 790, 900, .8, 3 * u)
    d = ImageDraw.Draw(c, "RGBA"); tag(c, "LETRA FIRME", 300, 560, (80, 190, 120), -4, 50); tag(c, "¿Y AQUÍ?", 790, 560, (226, 72, 74), 4, 56)
    tag(c, "LAS RECETAS DEL REFRI", 540, 232, (63, 130, 150), -3, 56); return cm(c, T, t0, t1, k, (1.0, 1.08))
SPEC = {"N1_hook": [WR(sh_n8c, "EL CAJÓN SECRETO"), WR(sh_n7b, "UN SOBRE CADA NOCHE")], "M2_robar": [sh_m9a, WR(sh_n8a, "¡LA ABUELA RIEGA!")],
        "N3_tira": [sh_n8b, sh_n10a, sh_n10b], "N4_anoche": [WR(sh_a1, "ANOCHE, A LAS TRES"), sh_a2, WR(sh_n4b, "UN SOBRE YA GORDITO")],
        "A5_noches": [sh_a6, sh_a3b, WR(sh_a3, "ESE SOBRE NO SE TOCA")], "M6_regadera": [WR(sh_m9b, "NO DIJO QUE NO SE MIRA"), WR(sh_n8a, "LA REGADERA SUENA")],
        "N7_saca": [sh_n11a, WR(sh_n11b, "LETRA TEMBLOROSA")], "M8_comoyo": [WR(sh_m12a, "¡COMO YO!")], "N9_estrella": [sh_star], "M10_bien": [WR(sh_m9a, "¡LE SALIÓ BIEN!")],
        "N11_firme": [sh_firme, WR(sh_n11b, "¿POR QUÉ TIEMBLA?")], "M12_regadera2": [WR(sh_m2b, "LA REGADERA PARÓ")],
        "N13_pasos": [WR(sh_n13b, "PASOS EN EL PASILLO"), WR(sh_m5, "BAJO EL ABRIGO")], "A14_noabras": [sh_a14a, sh_a14b]}
CUTS = {"N1_hook": lambda: [WI("N1_hook", 8) - .05], "M2_robar": lambda: [WI("M2_robar", 6) - .05],
        "N3_tira": lambda: [WI("N3_tira", 5) - .05, WI("N3_tira", 10) - .05], "N4_anoche": lambda: [WI("N4_anoche", 9) - .05, WI("N4_anoche", 13) - .05],
        "A5_noches": lambda: [WI("A5_noches", 5) - .05, WI("A5_noches", 10) - .05], "M6_regadera": lambda: [WI("M6_regadera", 6) - .05],
        "N7_saca": lambda: [WI("N7_saca", 4) - .05], "N11_firme": lambda: [WI("N11_firme", 7) - .05], "N13_pasos": lambda: [WI("N13_pasos", 6) - .05],
        "A14_noabras": lambda: [WI("A14_noabras", 2) - .05]}
def build_shots():
    out = []
    for lid in IDS:
        a, b = span(lid); fs = SPEC[lid]
        ts = [a] + (CUTS[lid]() if lid in CUTS else [a + (b - a) * i / len(fs) for i in range(1, len(fs))]) + [b]
        for i, fn in enumerate(fs): out.append((ts[i], ts[i + 1], fn, i, lid))
    res = []; PAR.clear()
    for t0, t1, fn, k, lid in out:
        m = max(1, math.ceil((t1 - t0) / 2.6))
        for j in range(m): res.append((t0 + (t1 - t0) * j / m, t0 + (t1 - t0) * (j + 1) / m, fn, k + j, lid)); PAR.append((t0, t1))
    return res
PAR = []
SHOTS = build_shots(); SHOTS[-1] = (SHOTS[-1][0], TOTAL, *SHOTS[-1][2:]); PAR[-1] = (PAR[-1][0], TOTAL)
SHAKES += [(S("N1_hook") + .02, 4, .25), (S("A14_noabras") + .02, 7, .3)]
PUNCH += [(S("N1_hook"), .05), (S("A14_noabras"), .06)]
_VIG = None
def vig():
    global _VIG
    if _VIG is None:
        import numpy as np
        yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype("float32"); r = np.sqrt(((xx - W / 8) / (W / 8)) ** 2 + ((yy - H / 8) / (H / 8)) ** 2) / 1.25
        a = (np.clip(r - .55, 0, 1) ** 1.6 * 170).astype("uint8"); im = Image.new("RGBA", (W // 4, H // 4), (10, 6, 22, 0)); im.putalpha(Image.fromarray(a)); _VIG = im.resize((W, H), Image.BILINEAR)
    return _VIG
def _render(i, T):
    t0, t1, fn, k, lid = SHOTS[i]; p0, p1 = PAR[i]
    return fn(T, p0, p1, k, lid).convert("RGBA")
def frame(T):
    for i, (t0, t1, fn, k, lid) in enumerate(SHOTS):
        if t0 <= T < t1 or (t1 == TOTAL and T >= t0): break
    c = _render(i, T); TR = .16
    if i > 0 and T - t0 < TR and SHOTS[i - 1][2] is not fn:
        pv = _render(i - 1, T); u = ease((T - t0) / TR); dx = int(W * u * (1 if i % 2 else -1))
        out = Image.new("RGBA", (W, H)); out.alpha_composite(pv, (-dx, 0)); out.alpha_composite(c, (W * (1 if i % 2 else -1) - dx, 0)); c = out
    c = apply_cam_fx(c, T); c.alpha_composite(vig())
    draw_caption(c, T); return c.convert("RGB")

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
