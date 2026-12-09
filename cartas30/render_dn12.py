"""Video suelto «Donita» (madre narradora, no sale). Uso: python3 render_dn12.py still 3 12.5 | scenes | info"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_dn12"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dn12")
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
TMP = os.path.join(HERE, "tmp_dn12"); os.makedirs(TMP, exist_ok=True); FPS = 30
ease, clamp, back = R.ease, R.clamp, R.back

# ---------------------------------------------------------------- tiempos
R.GAP.clear()
IDL = ["M1_hook","N2_nota","M3_lucas","N4_risa","N5_pare","N6_cama","M7_cama","N8_corrige","M9_mira","N10_nevera","N11_share"]
BASE = {k: .14 for k in IDL}; BASE["M1_hook"] = .1; BASE["N6_cama"] = .25; BASE["N10_nevera"] = .25
R.LINEAS[:] = [l for l in R.LINEAS if l[0] in IDL]
FLEXW = {k: 1.0 for k in IDL[1:]}
COLA = 1.5; LAST = "N11_share"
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
    return bg.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + bw, y0 + bh)).convert("RGBA")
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
def tag(c, text, x, y, col=(232, 72, 59), rot=-6, size=60):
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
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "voz_dn12", lid + ".wav"), "-f", "f32le", "-ac", "1", "-ar", "8000", "-"], capture_output=True).stdout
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
# ---- «Donita»: dibujos propios (sin contornos negros en las manos)
def lapiz(c, x, y, s=1.0, rot=0):
    im = Image.new("RGBA", (90, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((14, 80, 76, 460), fill=(226, 60, 70, 255)); d.rectangle((14, 80, 34, 460), fill=(246, 100, 106, 255)); d.rectangle((14, 60, 76, 100), fill=(190, 196, 206, 255))
    d.rounded_rectangle((14, 6, 76, 66), 16, fill=(244, 150, 170, 255)); d.polygon([(14, 460), (76, 460), (45, 548)], fill=(240, 205, 150, 255)); d.polygon([(33, 512), (57, 512), (45, 548)], fill=(60, 50, 60, 255))
    spr(c, im, x, y, s, rot)
def puno_im(lado):
    w, h = 320, 440; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 160, 280, 420), 76, fill=SKINS + (255,)); d.rounded_rectangle((40, 150, 280, 400), 76, fill=SKINC + (255,))
    for i in range(4): d.line((78, 200 + i * 52, 242, 200 + i * 52), fill=SKINS + (210,), width=7)
    tx = 36 if lado < 0 else 220
    d.rounded_rectangle((tx, 10, tx + 66, 230), 33, fill=SKINC + (255,)); d.ellipse((tx + 12, 24, tx + 54, 78), fill=(252, 228, 210, 255)); d.line((tx + (6 if lado < 0 else 60), 90, tx + (6 if lado < 0 else 60), 210), fill=SKINS + (150,), width=6)
    return im
def cama_manos(c, x, y, s=1.0, u=1.0, rot=0):
    sep = (112 + 300 * (1 - ease(u))) * s
    spr(c, puno_im(-1), x - sep, y, s, rot); spr(c, puno_im(1), x + sep, y, s, -rot)
def card_cama(T, pb, pd, u_hands=1.0):
    w, h = 860, 900; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 36, fill=(255, 250, 235, 255), outline=(29, 22, 48, 255), width=8)
    d.rounded_rectangle((0, 0, w - 1, 120), 36, fill=(63, 130, 150, 255)); d.rectangle((0, 70, w - 1, 120), fill=(63, 130, 150, 255)); d.line((0, 120, w, 120), fill=(29, 22, 48, 255), width=6)
    d.text((w / 2, 62), "TRUCO: LA CAMA", font=font(F_ANTON, 72), fill=(255, 255, 255, 255), anchor="mm")
    cama_manos(im, w / 2, 470, .9, u_hands)
    d.rounded_rectangle((150, 650, 710, 700), 14, fill=(150, 108, 70, 255)); d.rounded_rectangle((150, 640, 710, 660), 10, fill=(190, 140, 92, 255))
    for ch, p, xx, col in (("b", pb, 215, (63, 127, 208)), ("d", pd, 645, (242, 140, 40))):
        u = back(clamp(p))
        if u > 0.02:
            d.text((xx, 210), ch, font=AN.hand(int(190 * u + 5)), fill=col + (255,), anchor="mm")
            d.rounded_rectangle((xx - 175, 740, xx + 175, 840), 30, fill=col + (255,), outline=(29, 22, 48, 255), width=6)
            d.text((xx, 790), "b · BONITA" if ch == "b" else "d · DORMIR", font=font(F_ANTON, 56), fill=(255, 255, 255, 255), anchor="mm")
    return im
def nota_im(circ=0.0, tacha=0.0, bprog=0.0, final=False, sz=140):
    im = hoja(); d = ImageDraw.Draw(im); BL = (60, 80, 150); RD = (214, 50, 56)
    hand_txt(im, 450, 160, "Mami,", 130, BL)
    f = AN.hand(sz); word = "eres "; rest = "onita." if not final else "onita."; first = "d" if not final else "b"
    tot = d.textlength("eres " + first + rest, font=f); x0 = 450 - tot / 2; y = 470
    d.text((x0, y), word, font=f, fill=BL + (255,), anchor="lm"); xd = x0 + d.textlength(word, font=f); wd = d.textlength(first, font=f)
    d.text((xd, y), first, font=f, fill=(BL if not final else (63, 127, 208)) + (255,), anchor="lm"); d.text((xd + wd, y), rest, font=f, fill=BL + (255,), anchor="lm")
    if tacha > 0 and not final:
        p = clamp(tacha); d.line((xd - 6, y - 78, xd - 6 + (wd + 12) * p, y + 78 - 156 * (1 - p) * 0 - 0), fill=RD + (255,), width=14)
        if p > .5: d.line((xd + wd + 6, y - 78, xd + wd + 6 - (wd + 12) * clamp((p - .5) * 2), y + 78), fill=RD + (255,), width=14)
    if bprog > 0 and not final:
        im.alpha_composite(b_min(130, 170, bprog), (int(xd + wd / 2 - 65), 215))
    if circ > 0:
        bb = (xd - 24, y - 100, x0 + tot + 24, y + 100); d.arc(bb, -90, -90 + 360 * clamp(circ), fill=RD + (255,), width=12)
    return im
def b_min(w, h, p, col=(63, 127, 208), th=15):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); sx = .3 * w; p1 = clamp(p * 2); p2 = clamp(p * 2 - 1)
    if p1 > 0: d.line((sx, .06 * h, sx, .06 * h + .88 * h * p1), fill=col + (255,), width=th); d.ellipse((sx - th / 2, .06 * h - th / 2, sx + th / 2, .06 * h + th / 2), fill=col + (255,))
    if p2 > 0: d.arc((sx - .02 * w, .42 * h, sx + .56 * w, .94 * h), 180, 180 + 360 * p2, fill=col + (255,), width=th)
    return im
def envelope(c, x, y, s, alpha=1.0, col=(255, 250, 235)):
    im = Image.new("RGBA", (520, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((10, 10, 510, 350), 22, fill=col + (255,), outline=OLN, width=8)
    d.line((14, 18, 260, 210, 506, 18), fill=OLN, width=8, joint="curve"); d.polygon(heart_pts(260, 270, 38), fill=(236, 90, 120, 255)); spr(c, im, x, y, s, -4, alpha)
def heart_pts(x, y, s): return [(x + s * math.sin(t) ** 3, y - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in [j / 30 * 2 * math.pi for j in range(31)]]
def nevera(c, T, t0):
    d = ImageDraw.Draw(c, "RGBA"); d.rounded_rectangle((170, 230, 910, 1270), 56, fill=(226, 234, 240, 255), outline=OLN, width=10); d.line((170, 560, 910, 560), fill=OLN, width=8)
    d.rounded_rectangle((830, 330, 858, 500), 12, fill=(160, 170, 186, 255), outline=OLN, width=4); d.rounded_rectangle((830, 620, 858, 900), 12, fill=(160, 170, 186, 255), outline=OLN, width=4)
    for (px, py, col, rt) in ((330, 400, (255, 214, 84), 6), (720, 760, (150, 205, 240), -7), (300, 1010, (176, 224, 170), 4)):
        im = Image.new("RGBA", (200, 150), (0, 0, 0, 0)); ImageDraw.Draw(im).rectangle((4, 4, 196, 146), fill=col + (255,), outline=OLN, width=4); ImageDraw.Draw(im).line((30, 100, 70, 50, 110, 100, 150, 50), fill=(90, 90, 110, 255), width=8); spr(c, im, px, py, 1.0, rt)
    u = back(pr(T, t0, t0 + .35)); im = nota_im(tacha=1.0, bprog=1.0, sz=130); spr(c, im, 540, 840, .56 * u + .01, -4)
    d.ellipse((520, 600, 560, 640), fill=(226, 72, 74, 255), outline=OLN, width=5)
def check_ok():
    im = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((6, 6, 214, 214), fill=(80, 190, 120, 255), outline=(29, 22, 48, 255), width=8)
    d.line((55, 115, 95, 155, 168, 70), fill=(255, 255, 255, 255), width=24, joint="curve"); return im
# ---- M1 (hook)
def sh_m1(T, t0, t1, k, lid):
    c = room(False); sol_rayos(c, T, 900, 120, 8); spr(c, hoja(), 770, 1080 - 12 * math.sin(T * 5), .3, 20)
    mat(c, T, lid, "timido", 540, 860, .9); tag(c, "ESCONDE UN PAPEL", 540, 232, (226, 72, 74), -3, 64); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.07))
# ---- N2
def sh_espalda(T, t0, t1, k, lid):
    c = room(False); u = ease(pr(T, t0, t1)); spr(c, hoja(), 780 - 40 * u, 1040, .3, 18); mat(c, T, "N2_nota", "timido", 540 - 20 * u, 860, .9)
    tag(c, "ESCONDÍA UN PAPEL", 540, 232, (240, 130, 60), -3, 64); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
def sh_quito(T, t0, t1, k, lid):
    c = room(False); u = back(pr(T, t0, t0 + .4)); w = ease(pr(T, t0 + .1, t1)); spr(c, nota_im(), 540 + 120 * (1 - w), 660, .5 + .4 * u, -4 + 5 * (1 - w))
    tag(c, "SE LO QUITÉ SIN QUERER", 540, 232, (63, 130, 150), -3, 62); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.05))
def sh_donita(T, t0, t1, k, lid):
    c = room(False); oscuro(c, .18); cc = clamp((T - (WI("N2_nota", 15) - .1)) / .5); spr(c, nota_im(circ=cc), 540, 650, .98, -2 + math.sin(T * 2))
    tag(c, "LEÍ LA NOTA", 540, 232, (226, 72, 74), -3, 70); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.05))
# ---- M3
def sh_m3(T, t0, t1, k, lid):
    c = room(False); sol_rayos(c, T, 540, 120, 8); spr(c, nota_im(sz=120), 540, 430, .42, -4 + math.sin(T * 2))
    mat(c, T, lid, "timido", 540, 880, .9); tx = "QUERÍA PONER «BONITA»" if T < WI("M3_lucas", 3) - .05 else "LUCAS: «NO SABES»"
    tag(c, tx, 540, 232, (226, 72, 74) if T >= WI("M3_lucas", 3) - .05 else (80, 190, 120), -3, 62); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.07))
# ---- N4
def sh_risa(T, t0, t1, k, lid):
    c = room(False); mat(c, T, "N4_risa", "neutral", 540, 860, .92); tag(c, "SE ME ESCAPÓ UNA RISA", 540, 232, (240, 130, 60), -3, 62)
    d = ImageDraw.Draw(c); d.text((870 - 30 * (1 - back(pr(T, t0 + .1, t0 + .4))), 560), "JA", font=font(F_ANTON, 110), fill=YEL, anchor="mm", stroke_width=10, stroke_fill=OLN); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.07))
def sh_apaga_cara(T, t0, t1, k, lid):
    c = room(False); kind = "neutral" if T < WI("N4_risa", 8) else "timido"; mat(c, T, "N4_risa", kind, 540, 860, .92); oscuro(c, .4 * ease(pr(T, t0, t1)))
    tag(c, "SE LE APAGÓ LA CARA", 540, 232, (63, 130, 150), -3, 62); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_lapiz(T, t0, t1, k, lid):
    c = room(False); oscuro(c, .12); spr(c, nota_im(sz=120), 540, 520, .6, -4); u = ease(pr(T, t0, t1 - .2)); lapiz(c, 900 - 230 * u, 1160 - 250 * u, 1.15, 38)
    tag(c, "EL LÁPIZ ROJO", 540, 232, (226, 72, 74), -3, 72); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
# ---- N5
def alto_im():
    import math as _m
    im = Image.new("RGBA", (640, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = cy = 320; r = 300
    pts = [(cx + r * _m.cos(_m.pi / 8 + i * _m.pi / 4), cy + r * _m.sin(_m.pi / 8 + i * _m.pi / 4)) for i in range(8)]
    d.polygon(pts, fill=(226, 72, 74, 255), outline=OLN); d.line(pts + [pts[0]], fill=OLN, width=10); pts2 = [(cx + (r - 34) * _m.cos(_m.pi / 8 + i * _m.pi / 4), cy + (r - 34) * _m.sin(_m.pi / 8 + i * _m.pi / 4)) for i in range(8)]
    d.line(pts2 + [pts2[0]], fill=(255, 255, 255, 255), width=8); d.text((cx, cy + 6), "ALTO", font=font(F_ANTON, 170), fill=(255, 255, 255, 255), anchor="mm"); return im
def sh_pare(T, t0, t1, k, lid):
    c = room(False); u = back(pr(T, t0, t0 + .35)); spr(c, alto_im(), 540, 780, 1.0 * u + .01, -5 * (1 - u)); lapiz(c, 540, 1160, .8, 90); tag(c, "PARÉ", 540, 232, (226, 72, 74), -3, 100); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
def sh_mama_corrige(T, t0, t1, k, lid):
    c = room(False); im = hoja(); hand_txt(im, 450, 200, "mi cartita", 120, (60, 80, 150), -3); hand_txt(im, 450, 420, "para ti, mamá", 100, (60, 80, 150), 2); d = ImageDraw.Draw(im)
    u = pr(T, t0 + .1, t0 + .8)
    for i, (a, b, cc, dd) in enumerate(((120, 120, 800, 250), (140, 360, 780, 500), (250, 520, 640, 640))):
        if u > i * .3: p = clamp((u - i * .3) / .3); d.line((a, b, a + (cc - a) * p, b + (dd - b) * p), fill=(214, 50, 56, 255), width=14)
    spr(c, im, 540, 640, .95, -2); lapiz(c, 930, 1090, 1.0, 40); tag(c, "MI MAMÁ ME CORREGÍA ASÍ", 540, 232, (226, 72, 74), -3, 58); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.05))
def sh_sin_cartas(T, t0, t1, k, lid):
    c = room(False); oscuro(c, .3); envelope(c, 540, 700, 1.15, 1.0, (196, 196, 206)); spr(c, AN.equis(220), 540, 700, .9 * back(pr(T, t0 + .2, t0 + .5)) + .01)
    tag(c, "DEJÉ DE ESCRIBIRLE CARTAS", 540, 232, (63, 130, 150), -3, 56); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
# ---- N6 (truco de la cama)
def sh_juntar(T, t0, t1, k, lid):
    c = room(False); mat(c, T, "N6_cama", "timido", 540, 700, .6); u = pr(T, t0 + .15, t1 - .3); cama_manos(c, 540, 1010, .95, u)
    tag(c, "JUNTA TUS PUÑOS", 540, 232, (63, 130, 150), -3, 66); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.05))
def sh_cama_b(T, t0, t1, k, lid):
    pb = clamp((T - (WI("N6_cama", 15) - .1)) / .35); c = room(False); oscuro(c, .3); spr(c, card_cama(T, pb, 0.0), 540, 800, .55 + .45 * back(pr(T, t0, t0 + .3)), 1.0 * math.sin(T * 2))
    tag(c, "GUÁRDALO", 540, 230, (226, 72, 74), -3, 80); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.03))
def sh_cama_d(T, t0, t1, k, lid):
    pb = clamp((T - (WI("N6_cama", 15) - .1)) / .35); pd = clamp((T - (WI("N6_cama", 22) - .1)) / .35); c = room(False); oscuro(c, .3); spr(c, card_cama(T, pb, pd), 540, 800, 1.0, 1.0 * math.sin(T * 2))
    tag(c, "GUÁRDALO", 540, 230, (226, 72, 74), -3, 80); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.03))
# ---- M7
def sh_m7(T, t0, t1, k, lid):
    c = room(False); mat(c, T, lid, "timido", 540, 840, .9); cama_manos(c, 540, 1130, .55); qmark(c, 860, 560, 200, T); tag(c, "¿UNA CAMA?", 540, 232, (232, 160, 40), -3, 72); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
# ---- N8
def sh_manos(T, t0, t1, k, lid):
    c = room(False); mat(c, T, "N8_corrige", "concentra", 540, 760, .75); cama_manos(c, 540, 1130, .6); tag(c, "MIRÓ SUS MANOS", 540, 232, (63, 130, 150), -3, 66); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
def sh_tacha(T, t0, t1, k, lid):
    c = room(False); oscuro(c, .12); u = pr(T, WI("N8_corrige", 3) - .05, WI("N8_corrige", 5) + .1); spr(c, nota_im(tacha=u), 540, 620, .95, -2); tag(c, "TACHÓ LA D", 540, 232, (226, 72, 74), -3, 72); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.05))
def sh_escribe_b(T, t0, t1, k, lid):
    c = room(False); oscuro(c, .1); u = clamp((T - (WI("N8_corrige", 7) - .05)) / max(.6, WE("N8_corrige", 9) - WI("N8_corrige", 7))); spr(c, nota_im(tacha=1.0, bprog=u), 540, 600, .95, -2)
    mat(c, T, "N8_corrige", "concentra", 540, 1120, .5); tag(c, "DESPACITO", 540, 232, (80, 190, 120), -3, 72); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.05))
# ---- M9
def sh_m9(T, t0, t1, k, lid):
    c = room(False); sol_rayos(c, T, 540, 300, 10); spr(c, nota_im(final=True), 540, 380, .5, -3 + 2 * math.sin(T * 3)); spr(c, check_ok(), 820, 310, .8 * back(pr(T, t0 + .2, t0 + .5)) + .01, 0)
    mat(c, T, lid, "feliz", 540, 930, 1.0); chispas(c, T, 540, 380, t0 + .1, 10, 260, 430, 1.0); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.07))
# ---- N10
def sh_hoja_nueva(T, t0, t1, k, lid):
    c = room(False); mat(c, T, "N10_nevera", "timido", 700, 840, .85); u = ease(pr(T, t0, t0 + .5)); spr(c, hoja(), 280 + 160 * (1 - u), 1000, .4, -12 + 8 * (1 - u))
    tag(c, "UNA HOJA NUEVA", 540, 232, (63, 130, 150), -3, 66); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
def sh_primera(T, t0, t1, k, lid):
    c = room(False); spr(c, nota_im(tacha=1.0, bprog=1.0, sz=130), 540, 440, .52, -3 + 2 * math.sin(T * 2)); mat(c, T, "N10_nevera", "timido", 540, 1010, .78); tag(c, "«LA PRIMERA»", 540, 232, (232, 160, 40), -3, 80); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
def sh_solito(T, t0, t1, k, lid):
    c = room(False); sol_rayos(c, T, 540, 260, 10); mat(c, T, "N10_nevera", "feliz", 540, 880, .98); chispas(c, T, 540, 620, t0 + .1, 8, 300, 440, 1.0)
    tag(c, "«ESA LA ESCRIBÍ SOLITO»", 540, 232, (80, 190, 120), -3, 58); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.07))
def sh_nevera(T, t0, t1, k, lid):
    c = room(False); oscuro(c, .12); nevera(c, T, t0); hearts(c, T, t0 + .6, t1, 540, 760, 7, 240, 150); tag(c, "HOY, EN LA NEVERA", 540, 150, (226, 72, 74), -3, 66); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.04))
# ---- N11
def sh_cor_dej(T, t0, t1, k, lid):
    c = room(False); u = back(pr(T, t0, t0 + .3)); tag(c, "CORREGIR", 290, 640, (226, 72, 74), -4, int(84 * u) + 1); tag(c, "DEJARLA", 790, 640, (80, 190, 120), 4, int(84 * u) + 1)
    qmark(c, 540, 880, 190, T); mat(c, T, "N11_share", "neutral", 540, 1180, .5); tag(c, "LETRA AL REVÉS", 540, 232, (63, 130, 150), -3, 66); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
def sh_coment(T, t0, t1, k, lid):
    c = room(False); sol_rayos(c, T, 540, 400, 10); im = Image.new("RGBA", (860, 500), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((5, 5, 855, 440), 80, fill=(255, 255, 255, 255), outline=OLN, width=10); d.polygon([(150, 430), (260, 430), (130, 495)], fill=(255, 255, 255, 255), outline=OLN); d.rectangle((156, 424, 254, 436), fill=(255, 255, 255, 255))
    d.text((430, 170), "¿CORREGIR", font=font(F_ANTON, 130), fill=(226, 72, 74, 255), anchor="mm"); d.text((430, 320), "O DEJAR?", font=font(F_ANTON, 130), fill=(80, 150, 100, 255), anchor="mm")
    spr(c, im, 540, 560, .95 * back(pr(T, t0, t0 + .3)) + .01, -3 + 1.5 * math.sin(T * 2.4)); mat(c, T, "N11_share", "feliz", 540, 1170, .62); tag(c, "CUÉNTAMELO", 540, 232, (63, 130, 150), -3, 66); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.05))
SPEC = {"M1_hook": [sh_m1], "N2_nota": [sh_espalda, sh_quito, sh_donita], "M3_lucas": [sh_m3], "N4_risa": [sh_risa, sh_apaga_cara, sh_lapiz], "N5_pare": [sh_pare, sh_mama_corrige, sh_sin_cartas],
        "N6_cama": [sh_juntar, sh_cama_b, sh_cama_d], "M7_cama": [sh_m7], "N8_corrige": [sh_manos, sh_tacha, sh_escribe_b], "M9_mira": [sh_m9],
        "N10_nevera": [sh_hoja_nueva, sh_primera, sh_solito, sh_nevera], "N11_share": [sh_cor_dej, sh_coment]}
CUTS = {"N2_nota": lambda: [WI("N2_nota", 6) - .05, WI("N2_nota", 12) - .05], "N4_risa": lambda: [WI("N4_risa", 5) - .05, WI("N4_risa", 12) - .05], "N5_pare": lambda: [WI("N5_pare", 2) - .05, WI("N5_pare", 7) - .05],
        "N6_cama": lambda: [WI("N6_cama", 9) - .05, WI("N6_cama", 19) - .05], "N8_corrige": lambda: [WI("N8_corrige", 3) - .05, WI("N8_corrige", 6) - .05],
        "N10_nevera": lambda: [WI("N10_nevera", 6) - .05, WI("N10_nevera", 11) - .05, WI("N10_nevera", 15) - .05], "N11_share": lambda: [WI("N11_share", 11) - .05]}

def build_shots():
    out = []
    for lid in IDS:
        a, b = span(lid); fs = SPEC[lid]
        ts = [a] + (CUTS[lid]() if lid in CUTS else [a + (b - a) * i / len(fs) for i in range(1, len(fs))]) + [b]
        for i, fn in enumerate(fs): out.append((ts[i], ts[i + 1], fn, i, lid))
    res = []
    for t0, t1, fn, k, lid in out:
        m = max(1, math.ceil((t1 - t0) / 2.6))
        for j in range(m): res.append((t0 + (t1 - t0) * j / m, t0 + (t1 - t0) * (j + 1) / m, fn, k + j, lid))
    return res
SHOTS = build_shots(); SHOTS[-1] = (SHOTS[-1][0], TOTAL, *SHOTS[-1][2:])
SHAKES += [(S("M1_hook") + .02, 6, .25)]
PUNCH += [(S("M1_hook"), .05), (S("M9_mira"), .05)]
def frame(T):
    for t0, t1, fn, k, lid in SHOTS:
        if t0 <= T < t1 or (t1 == TOTAL and T >= t0): break
    c = fn(T, t0, t1, k, lid).convert("RGBA"); c = apply_cam_fx(c, T)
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
