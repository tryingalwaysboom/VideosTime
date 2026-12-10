"""Video suelto «Hugo y el calcetín» (madre narradora, no sale). Uso: python3 render_dn13.py still 3 12.5 | scenes | info"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_dn13"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dn13")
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
TMP = os.path.join(HERE, "tmp_dn13"); os.makedirs(TMP, exist_ok=True); FPS = 30
ease, clamp, back = R.ease, R.clamp, R.back

# ---------------------------------------------------------------- tiempos
R.GAP.clear()
IDL = ["N1_hook","N2_zapato","M3_hugo","N4_nota","N5_escondio","N6_quitaron","N7_truco","N8_suyo","M9_amigo","N10_protege","M11_devuelvo","N12_share"]
BASE = {k: .14 for k in IDL}; BASE["N1_hook"] = .1; BASE["N7_truco"] = .25
R.LINEAS[:] = [l for l in R.LINEAS if l[0] in IDL]
FLEXW = {k: 1.0 for k in IDL[1:]}
COLA = 1.5; LAST = "N12_share"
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
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "voz_dn13", lid + ".wav"), "-f", "f32le", "-ac", "1", "-ar", "8000", "-"], capture_output=True).stdout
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
# ---- «Hugo y el calcetín»: dibujos propios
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
# ---- N1
def sh_h1(T, t0, t1, k, lid):
    c = room(False); mat(c, T, "N1_hook", "neutral", 540, 860, .9); u = back(pr(T, t0 + .15, t0 + .5)); d = ImageDraw.Draw(c)
    d.ellipse((730, 430, 730 + int(240 * u) + 1, 430 + int(240 * u) + 1), fill=(63, 127, 208), outline=OLN, width=8); d.text((850, 520), "4", font=font(F_ANTON, int(170 * u) + 4), fill=(255, 255, 255), anchor="mm")
    tag(c, "TU HIJO DE 4 AÑOS", 540, 232, (63, 130, 150), -3, 66); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.07))
def sh_h2(T, t0, t1, k, lid):
    c = room(False); mat(c, T, "N1_hook", "timido", 540, 860, .9); burbuja(c, 830, 560, .5, T); tag(c, "TE MIENTE…", 540, 232, (226, 72, 74), -3, 76); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.07))
def sh_h3(T, t0, t1, k, lid):
    c = room(False); oscuro(c, .2); cora_rota(c, 540, 740, 330, T, t0 + .5); tag(c, "A QUIEN LE HACE DAÑO", 540, 232, (226, 72, 74), -3, 66); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.05))
# ---- N2
def sh_z1(T, t0, t1, k, lid):
    c = room(False); u = ease(pr(T, t0, t1)); mat(c, T, "N2_zapato", "timido", 380 + 160 * u, 860, .9, rot=-2 * math.sin(T * 6)); tag(c, "VUELVE DEL COLE", 540, 232, (240, 130, 60), -3, 66); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
def sh_z2(T, t0, t1, k, lid):
    c = room(False); u = back(pr(T, t0, t0 + .35)); shoe(c, 540, 800, 1.35 * u + .01, -6 + 3 * math.sin(T * 3)); tag(c, "UN SOLO ZAPATO", 540, 232, (226, 72, 74), -3, 76); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.05))
def sh_z3(T, t0, t1, k, lid):
    c = room(False); u = back(pr(T, t0, t0 + .35)); sock(c, 540, 780, 1.5 * u + .01, 8 + 3 * math.sin(T * 3)); qmark(c, 830, 520, 200, T); tag(c, "UN CALCETÍN AJENO", 540, 232, (63, 130, 150), -3, 70); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.05))
# ---- M3
def sh_m3(T, t0, t1, k, lid):
    c = room(False); sol_rayos(c, T, 540, 200, 8); mat(c, T, lid, "feliz", 400, 880, .95); sock(c, 850, 1020, .8, 18, ); r = T >= WI("M3_hugo", 7) - .05
    tag(c, "«SE LO REGALÉ»" if r else "ES DE HUGO", 540, 232, (80, 190, 120) if r else (63, 130, 150), -3, 72); hearts(c, T, WI("M3_hugo", 7), t1, 560, 640, 6, 200, 120) if r else None; return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
# ---- N4
def sh_n4a(T, t0, t1, k, lid):
    c = room(False); sol_rayos(c, T, 540, 200, 8); mat(c, T, "N4_nota", "feliz", 540, 880, .95); hearts(c, T, t0, t1, 540, 700, 7, 260, 160); tag(c, "QUÉ TERNURA", 540, 232, (80, 190, 120), -3, 76); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
def sh_n4b(T, t0, t1, k, lid):
    c = room(False); oscuro(c, .12); n = Image.new("RGBA", (300, 230), (0, 0, 0, 0)); ImageDraw.Draw(n).rounded_rectangle((5, 5, 295, 225), 16, fill=(255, 250, 225, 255), outline=OLN, width=6); u = ease(pr(T, t0 + .1, t0 + .9)); spr(c, n, 540, 600 - 190 * u, 1.1, -6)
    mochila_roja(c, 540, 860, 1.25); tag(c, "LA NOTA DE LA MAESTRA", 540, 232, (226, 72, 74), -3, 62); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
# ---- N5
def sh_n5a(T, t0, t1, k, lid):
    c = room(False); oscuro(c, .2); spr(c, nota_maestra(T, "N5_escondio"), 540, 640, .98, -2 + math.sin(T * 2)); tag(c, "LEES LA NOTA", 540, 232, (226, 72, 74), -3, 70); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.05))
def sh_n5b(T, t0, t1, k, lid):
    c = room(False); oscuro(c, .12); u = back(pr(T, t0 + .1, t0 + .5)); shoe(c, 610, 560 - 60 * (1 - u), .62 * u + .01, -24, ); sock(c, 440, 590 - 60 * (1 - u), .62 * u + .01, -14); mochila_azul(c, 540, 860, 1.25); tag(c, "LA MOCHILA DE HUGO", 540, 232, (63, 130, 150), -3, 68); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
# ---- N6
def sh_n6a(T, t0, t1, k, lid):
    c = room(False); regalo(c, 540, 720, 1.5, 0); u = back(pr(T, t0 + .3, t0 + .6)); spr(c, AN.equis(220), 540, 720, 1.9 * u + .01); tag(c, "NO REGALÓ NADA", 540, 232, (226, 72, 74), -3, 76); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.05))
def sh_n6b(T, t0, t1, k, lid):
    c = room(False); oscuro(c, .15); u = ease(pr(T, t0, t1)); mat(c, T, "N6_quitaron", "timido", 400, 880, .9); sock(c, 740 + 330 * u, 900, .8, 18 + 20 * u); tag(c, "SE LO QUITARON", 540, 232, (226, 72, 74), -3, 76); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
def sh_n6c(T, t0, t1, k, lid):
    c = room(False); mat(c, T, "N6_quitaron", "feliz", 400, 880, .9); regalo(c, 830, 1010, .85, 8); tag(c, "LO CUENTA COMO REGALO", 540, 232, (232, 160, 40), -3, 62); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
# ---- N7 truco
def sh_n7a(T, t0, t1, k, lid):
    c = room(False); oscuro(c, .3); spr(c, card_truco2(T, t0, 0, 0), 540, 800, .55 + .45 * back(pr(T, t0, t0 + .3)), math.sin(T * 2)); tag(c, "GUÁRDALO", 540, 230, (226, 72, 74), -3, 80); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.03))
def sh_n7b(T, t0, t1, k, lid):
    s1 = clamp((T - (WI("N7_truco", 12) - .1)) / .35); s2 = clamp((T - (WI("N7_truco", 14) - .1)) / .35); c = room(False); oscuro(c, .3); spr(c, card_truco2(T, t0, s1, s2), 540, 800, 1.0, math.sin(T * 2)); tag(c, "GUÁRDALO", 540, 230, (226, 72, 74), -3, 80); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.03))
# ---- N8
def sh_n8(T, t0, t1, k, lid):
    c = room(False); sol_rayos(c, T, 540, 300, 10); im = Image.new("RGBA", (860, 460), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((5, 5, 855, 400), 80, fill=(255, 255, 255, 255), outline=OLN, width=10); d.polygon([(150, 390), (260, 390), (130, 455)], fill=(255, 255, 255, 255), outline=OLN); d.rectangle((156, 384, 254, 396), fill=(255, 255, 255, 255))
    d.text((430, 150), "«ME QUEDÉ", font=font(F_ANTON, 120), fill=(63, 127, 208, 255), anchor="mm"); d.text((430, 290), "CON EL SUYO»", font=font(F_ANTON, 120), fill=(63, 127, 208, 255), anchor="mm")
    spr(c, im, 540, 560, .95 * back(pr(T, t0, t0 + .3)) + .01, -3 + 1.5 * math.sin(T * 2.4)); mat(c, T, "N8_suyo", "timido", 540, 1170, .62); tag(c, "REPITE SU FRASE", 540, 232, (63, 130, 150), -3, 68); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.05))
# ---- M9
def sh_m9a(T, t0, t1, k, lid):
    c = room(False); oscuro(c, .12); mat(c, T, lid, "timido", 540, 860, .92); tag(c, "SI DIGO LA VERDAD…", 540, 232, (232, 160, 40), -3, 70); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.07))
def sh_m9b(T, t0, t1, k, lid):
    c = room(False); oscuro(c, .3); banco(c, 540, 820, 1.2); tag(c, "HUGO, SIN AMIGO", 540, 232, (226, 72, 74), -3, 72); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
# ---- N10
def sh_n10a(T, t0, t1, k, lid):
    c = room(False); mat(c, T, "N10_protege", "timido", 440, 880, .92); u = back(pr(T, t0 + .1, t0 + .45)); escudo(c, 830, 940, .8 * u + .01, 6); tag(c, "YA PROTEGE", 540, 232, (63, 127, 208), -3, 80); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
def sh_n10b(T, t0, t1, k, lid):
    c = room(False); oscuro(c, .2); banco(c, 640, 860, 1.0); mat(c, T, "N10_protege", "timido", 260, 940, .5); tag(c, "PARA NO DEJARLO SOLO", 540, 232, (232, 160, 40), -3, 66); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
# ---- M11
def sh_m11a(T, t0, t1, k, lid):
    c = room(False); mat(c, T, lid, "feliz", 540, 880, .95); shoe(c, 250, 1060, .5, -8); sock(c, 850, 1030, .62, 14); tag(c, "MAÑANA SE LO DEVUELVO", 540, 232, (80, 190, 120), -3, 62); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
def sh_m11b(T, t0, t1, k, lid):
    c = room(False); oscuro(c, .12); mat(c, T, lid, "timido", 540, 880, .92); d = ImageDraw.Draw(c); d.text((850, 560 + 8 * math.sin(T * 5)), "SHH…", font=font(F_ANTON, 120), fill=YEL, anchor="mm", stroke_width=10, stroke_fill=OLN)
    tag(c, "SIN DECIR NADA A LA MAESTRA", 540, 232, (226, 72, 74), -3, 54); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.07))
# ---- N12
def sh_q1(T, t0, t1, k, lid):
    c = room(False); u = back(pr(T, t0, t0 + .3)); tag(c, "HABLAR CON LA MAESTRA", 540, 560, (226, 72, 74), -3, int(62 * u) + 1); qmark(c, 540, 780, 190, T); tag(c, "DEJAR QUE LO RESUELVA", 540, 1010, (80, 190, 120), 3, int(62 * u) + 1)
    tag(c, "ESTA NOCHE", 540, 300, (63, 130, 150), -3, 66); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.05))
def sh_q2(T, t0, t1, k, lid):
    c = room(False); sol_rayos(c, T, 540, 400, 10); im = Image.new("RGBA", (860, 500), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((5, 5, 855, 440), 80, fill=(255, 255, 255, 255), outline=OLN, width=10); d.polygon([(150, 430), (260, 430), (130, 495)], fill=(255, 255, 255, 255), outline=OLN); d.rectangle((156, 424, 254, 436), fill=(255, 255, 255, 255))
    d.text((430, 170), "¿TÚ QUÉ", font=font(F_ANTON, 140), fill=(226, 72, 74, 255), anchor="mm"); d.text((430, 320), "HARÍAS?", font=font(F_ANTON, 140), fill=(80, 150, 100, 255), anchor="mm")
    spr(c, im, 540, 560, .95 * back(pr(T, t0, t0 + .3)) + .01, -3 + 1.5 * math.sin(T * 2.4)); mat(c, T, "N12_share", "feliz", 540, 1170, .62); tag(c, "CUÉNTAMELO", 540, 232, (63, 130, 150), -3, 66); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.05))
SPEC = {"N1_hook": [sh_h1, sh_h2, sh_h3], "N2_zapato": [sh_z1, sh_z2, sh_z3], "M3_hugo": [sh_m3], "N4_nota": [sh_n4a, sh_n4b], "N5_escondio": [sh_n5a, sh_n5b], "N6_quitaron": [sh_n6a, sh_n6b, sh_n6c],
        "N7_truco": [sh_n7a, sh_n7b], "N8_suyo": [sh_n8], "M9_amigo": [sh_m9a, sh_m9b], "N10_protege": [sh_n10a, sh_n10b], "M11_devuelvo": [sh_m11a, sh_m11b], "N12_share": [sh_q1, sh_q2]}
CUTS = {"N1_hook": lambda: [WI("N1_hook", 6) - .05, WI("N1_hook", 12) - .05], "N2_zapato": lambda: [WI("N2_zapato", 3) - .05, WI("N2_zapato", 6) - .05], "N4_nota": lambda: [WI("N4_nota", 3) - .05],
        "N5_escondio": lambda: [WI("N5_escondio", 9) - .05], "N6_quitaron": lambda: [WI("N6_quitaron", 3) - .05, WI("N6_quitaron", 6) - .05], "N7_truco": lambda: [WI("N7_truco", 12) - .05],
        "M9_amigo": lambda: [WI("M9_amigo", 6) - .05], "N10_protege": lambda: [WI("N10_protege", 10) - .05], "M11_devuelvo": lambda: [WI("M11_devuelvo", 5) - .05], "N12_share": lambda: [WI("N12_share", 15) - .05]}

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
SHAKES += [(S("N1_hook") + .02, 5, .25)]
PUNCH += [(S("N1_hook"), .05), (S("N7_truco"), .04)]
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
