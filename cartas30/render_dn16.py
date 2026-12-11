"""Video suelto «El sobre de la abuela» P1 (madre narradora, no sale). Uso: python3 render_dn16.py still 3 12.5 | scenes | info"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_dn15"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dn15")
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
TMP = os.path.join(HERE, "tmp_dn16"); os.makedirs(TMP, exist_ok=True); FPS = 30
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
def sc_dresser(T, t0, t1, k, lid, mode="ajar", z=(1.0, 1.12), fx=.5, fy=.5):
    c = bg_day(); kind = {"ajar": "travieso", "tip": "concentra", "stuck": "enojado_tira", "open": "feliz_tira"}[mode]
    mat(c, T, lid, kind, 540 + (30 if mode == "ajar" else 0), 560, .5)
    sh = 0.0
    if mode == "ajar": o = .5 + .04 * math.sin(T * 3)
    elif mode == "tip": o = 0.0
    elif mode == "stuck": o = .1 * abs(math.sin(T * 9)); sh = 7 * math.sin(T * 55)
    else: o = ease(pr(T, t0 + .2, t0 + 1.0))
    draw_dresser(c, 540, 1010, o, sh)
    if mode == "open": chispas2(c, T, 540, 900, t0 + .2, 8, 70, 260, .8)
    dust(c, T); return cm(c, T, t0, t1, k, z, fx, fy)
def sc_close_m(T, t0, t1, k, lid, kind="travieso", prop=None, cx=420, z=(1.0, 1.1)):
    c = blurred("dayb", bg_day, 8); glow(c, cx, 620, 520, (255, 226, 170), 90)
    mat(c, T, lid, kind, cx, 640, .95)
    if prop == "lupa": lupa(c, 800, 930, 1.35 + .04 * math.sin(T * 4), -20 + 8 * math.sin(T * 3))
    if prop == "paper": put(c, paper_img(520, 680, 1.0, 1.4, 3, True), 790, 1000, .68, 7 + 2 * math.sin(T * 7), key=("pm8",), off=16, blur=16)
    dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_window(T, t0, t1, k, lid, state="water", kind="timido", z=(1.0, 1.12)):
    c = blurred("dayb", bg_day, 8); put(c, window_img(T, state), 640, 700, 1.25, 0, key=None); mat(c, T, lid, kind, 290, 1000, .8)
    dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_night(T, t0, t1, k, lid, phase="wide", z=(1.0, 1.12), fx=.5, fy=.5):
    a0, ac, ae = WI("N4_anoche", 3), WI("N4_anoche", 10), WI("N4_anoche", 15)
    p = clamp((T - a0) / max(.5, (ac - .1) - a0))
    if phase == "wide":
        c = bg_night(); lamp(c, 150, 940); glow(c, 150, 900, 520, (255, 190, 100), 110); abuela(c, T, lid, 600, 790, .85, mood="sonrie"); night_table(c)
        put(c, paper_img(420, 540, p, 1.0, 3), 590, 1290, .62, -4, key=("pw", int(p * 20))); hand(c, 660 + 3 * math.sin(T * 14), 1310, .8, 160, "a", "fist"); pill(c, 540, 230, "ANOCHE · 3:00", (84, 90, 170), 50, -2)
    elif phase == "macro":
        c = table_bg(); tint(c, (20, 14, 40), 70); pw = paper_img(640, 820, p, 1.0, 3, True)
        put(c, pw, 540, 900, 1.0, -3 + .6 * math.sin(T * 9), key=("pm", int(p * 30)), off=22, blur=22)
        hx = 300 + (p * 7 % 1) * 320; hy = 640 + int(p * 7) * 62
        if p < 1: hand(c, hx + 90, hy + 150, .9, 175 + 5 * math.sin(T * 30), "a", "fist")
        cov = ease(pr(T, ac - .05, ac + .35))
        if cov > 0:
            sl = Pn(1000, 700); sl.rr((0, 0, 1000, 700), 160, LIL); sl.rr((0, 520, 1000, 700), 90, LILD); sl.ell((720, 380, 960, 640), ASK)
            put(c, sl.done(), 540 + 900 * (1 - cov), 930, 1.0, -6, key="sleeve", off=20, blur=20)
    else:
        c = table_bg(); tint(c, (20, 14, 40), 70); e = back(clamp(pr(T, ac + .3, ae)))
        put(c, envelope_img(700, 1.0), 540, 960 + 60 * (1 - e), .55 + .5 * e, -3, key=("envn",), off=24, blur=22); hand(c, 820, 1180, .9, -20, "a", "open"); chispas2(c, T, 540, 880, WI("N4_anoche", 18))
    dust(c, T, (255, 220, 160), 80); return cm(c, T, t0, t1, k, z, fx, fy)
def sc_abu_k(T, t0, t1, k, lid, cx=600, hy=760, s=1.05, mood="sonrie", env=False, z=(1.0, 1.1)):
    c = bg_cocina(); put(c, window_img(T, "stop"), 160, 560, .5, 0, alpha=.0001) if False else None
    d = ImageDraw.Draw(c, "RGBA"); d.rounded_rectangle((60, 300, 360, 330), 8, fill=(150, 100, 64, 255))
    for i, col in enumerate([(220, 90, 80), (240, 190, 80), (90, 140, 190)]): d.rounded_rectangle((90 + i * 90, 210, 160 + i * 90, 300), 12, fill=col + (255,))
    maceta(c, 920, 1180, .9, T)
    abuela(c, T, lid, cx, hy, s, mood=mood)
    if env: put(c, envelope_img(560, 1.0), 220 + 10 * math.sin(T * 12), 1090, .5, -8, key=("enc",), off=16, blur=16)
    dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_env_up(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = table_bg(); glow(c, 540, 900, 560, (255, 226, 170), 80); u = ease(pr(T, t0 + .1, t0 + 1.0))
    put(c, envelope_img(700, 1.4), 540, 1350 - 330 * u, .85, -3 + 2 * math.sin(T * 3), key=("envf",), off=24, blur=22); hand(c, 540, 1480 - 330 * u, 1.0, 0, "k", "open"); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_hoja(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = table_bg(); glow(c, 540, 800, 560, (255, 226, 170), 80); u = ease(pr(T, t0, t0 + 1.0))
    put(c, paper_img(640, 820, 1.0, 1.5, 3, True), 540, 1500 - 600 * u, 1.0, -3 + 1.5 * math.sin(T * 8), key=("ph", int(u * 8)), off=22, blur=22)
    put(c, envelope_img(760, 1.4), 540, 1280, .95, 0, key=("envf2",), off=24, blur=22); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_star(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = table_bg(); glow(c, 540, 800, 560, (255, 226, 170), 90); put(c, paper_img(680, 880, 1.0, 1.0, 5, True), 540, 840, 1.0, -2, key=("pt",), off=22, blur=22)
    a0, a1 = WI(lid, 3), WI(lid, 8); u = clamp((T - a0) / max(.3, a1 - a0)); cx, cy, r = 760, 560, 96; pts = star_pts(cx, cy, r); d = ImageDraw.Draw(c, "RGBA")
    n = u * 5; done_ = int(n); path = pts[:done_ + 1]
    if done_ < 5: f = n - done_; p0, p1 = pts[done_], pts[done_ + 1]; tip = (p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f); path = path + [tip]
    else: tip = pts[-1]
    if u >= 1: d.polygon(pts[:5], fill=(255, 214, 84, 255))
    if len(path) > 1: d.line(path, fill=(232, 150, 30, 255), width=14, joint="curve")
    if u < 1: hand(c, tip[0] + 90, tip[1] + 150, .8, 160, "a", "fist")
    chispas2(c, T, cx, cy, a1, 9, 60, 220, 1.0); dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_fridge(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = bg_cocina(); d = ImageDraw.Draw(c, "RGBA")
    f = Pn(860, 1180); f.rr((0, 0, 860, 1180), 50, (214, 232, 240, 255)); f.rr((20, 20, 840, 420), 36, (226, 240, 246, 255)); f.rect((20, 410, 840, 432), (176, 200, 214, 255)); f.rr((780, 160, 806, 340), 12, (150, 170, 184, 255)); f.rr((780, 500, 806, 760), 12, (150, 170, 184, 255))
    put(c, f.done(), 540, 820, 1.0, 0, key="fridge", off=22, blur=22)
    for i, (x, y, rot, col) in enumerate([(360, 700, -4, (226, 72, 74)), (640, 800, 3, (63, 127, 208)), (400, 1060, 2, (80, 190, 120))]):
        put(c, paper_firm(250, 330, i), x, y, 1.0, rot, key=("pfn", i), off=10, blur=10, al=80); d = ImageDraw.Draw(c, "RGBA"); d.ellipse((x - 20, y - 150, x + 20, y - 110), fill=col + (255,))
    dust(c, T); return cm(c, T, t0, t1, k, z, .5, .55)
def sc_compare(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = table_bg(); u = ease(pr(T, t0 + .1, t0 + .6))
    put(c, paper_firm(460, 620, 1), 300, 900, .85, -3 + 2 * math.sin(T * 2), key=("pfc",), off=18, blur=18)
    put(c, paper_img(460, 620, 1.0, 1.0 + .6 * math.sin(T * 9), 5), 790, 900, .85, 3 * u, key=None); pill(c, 300, 560, "RECETA DEL REFRI", (80, 160, 110), 38, -3); pill(c, 790, 560, "¿Y AQUÍ?", (214, 72, 74), 44, 3)
    dust(c, T); return cm(c, T, t0, t1, k, z)
def sc_pasillo(T, t0, t1, k, lid, z=(1.0, 1.15)):
    u = pr(T, t0, t1); c = bg_pasillo(T, ease(u) * .9); mat(c, T, lid, "susto", 280, 1280, .55); return cm(c, T, t0, t1, k, z)
def sc_hide(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = blurred("dayb", bg_day, 8); tint(c, (14, 10, 30), 90); mat(c, T, lid, "timido", 540, 700, .9)
    u = ease(pr(T, t0 + .3, t0 + 1.6)); put(c, envelope_img(560, 1.4), 540, 1340 - 160 * u, .75 * (1 - .5 * u), 0, alpha=max(.0, 1 - u * 1.2), key=None); return cm(c, T, t0, t1, k, z)
def sc_abu_p(T, t0, t1, k, lid, z=(1.0, 1.1)):
    c = bg_pasillo(T, 0.0); abuela(c, T, lid, 540, 800, 1.05, mood="sorpresa"); return cm(c, T, t0, t1, k, z)
def sc_final(T, t0, t1, k, lid, z=(1.0, 1.12)):
    c = blurred("dayb", bg_day, 8); tint(c, (14, 10, 30), 70); mat(c, T, lid, "susto", 330, 880, .8)
    put(c, envelope_img(560, 1.4), 330, 1180, .6, 0, key=("envh",), off=16, blur=16); abuela(c, T, lid, 800, 720, .65, mood="sorpresa"); return cm(c, T, t0, t1, k, z)
SPEC = {"N1_hook": [lambda *a: sc_dresser(*a, mode="ajar", z=(1.0, 1.25), fy=.5), lambda *a: sc_dresser(*a, mode="ajar", z=(1.15, 1.0), fy=.68)],
        "M2_robar": [lambda *a: sc_close_m(*a, kind="travieso", prop="lupa"), lambda *a: sc_window(*a, "water", "timido")],
        "N3_tira": [lambda *a: sc_dresser(*a, mode="tip", z=(1.0, 1.1)), lambda *a: sc_dresser(*a, mode="stuck", z=(1.1, 1.0), fy=.62), lambda *a: sc_dresser(*a, mode="open", z=(1.0, 1.15), fy=.6)],
        "N4_anoche": [lambda *a: sc_night(*a, phase="wide"), lambda *a: sc_night(*a, phase="macro"), lambda *a: sc_night(*a, phase="env")],
        "A5_noches": [lambda *a: sc_abu_k(*a, 600, 760, 1.05), lambda *a: sc_abu_k(*a, 520, 900, 1.35, z=(1.0, 1.06)), lambda *a: sc_abu_k(*a, 640, 780, .95, env=True)],
        "M6_regadera": [lambda *a: sc_close_m(*a, kind="travieso", prop="lupa", cx=380), lambda *a: sc_window(*a, "water", "timido")],
        "N7_saca": [sc_env_up, sc_hoja], "M8_comoyo": [lambda *a: sc_close_m(*a, kind="feliz", prop="paper", cx=380)],
        "N9_estrella": [sc_star], "M10_bien": [lambda *a: sc_close_m(*a, kind="feliz", cx=540)],
        "N11_firme": [sc_fridge, sc_compare], "M12_regadera2": [lambda *a: sc_window(*a, "stop", "susto")],
        "N13_pasos": [sc_pasillo, sc_hide], "A14_noabras": [sc_abu_p, sc_final]}
for _k, _fs in list(SPEC.items()):
    for _i, _f in enumerate(_fs):
        if not hasattr(_f, "__name__") or _f.__name__ == "<lambda>":
            try: _f.__name__ = f"{_k}_{_i}"
            except Exception: pass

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
