"""Día 1 «La tarea a las 9 de la noche». Uso: python3 render_dn9.py still 3 12.5 | scenes | info"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_dn9"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dn9")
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
TMP = os.path.join(HERE, "tmp_dn9b"); os.makedirs(TMP, exist_ok=True); FPS = 30
ease, clamp, back = R.ease, R.clamp, R.back

# ---------------------------------------------------------------- tiempos
R.GAP.clear()
IDL = ["L1_hook","N2_hora","L3_chueca","L6_puedo","N7_grito","N8_silencio","L9_perdon","N11_respira","N12_perdona","L13_tonto","N14_valiente","N15_abrazados","L17_mira","N18_nota","N19_cocina","N20_share"]
BASE = {k: .14 for k in IDL}; BASE["L1_hook"] = .1; BASE["L9_perdon"] = .7; BASE["N11_respira"] = .45; BASE["N15_abrazados"] = .3; BASE["L17_mira"] = .45; BASE["L13_tonto"] = .3
R.LINEAS[:] = [l for l in R.LINEAS if l[0] in IDL]
FLEXW = {k: 1.0 for k in IDL[1:]}
COLA = 1.6; LAST = "N20_share"
R.GAP.update(BASE); _tl, _ = R.timeline(); _fin = _tl[LAST][1] - .1 + COLA
OBJ = max(66.0, round(_fin + .05, 1)); _extra = (OBJ - COLA) - (_tl[LAST][1] - .1)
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
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "voz_dn9", lid + ".wav"), "-f", "f32le", "-ac", "1", "-ar", "8000", "-"], capture_output=True).stdout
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
def sh_hook(T, t0, t1, k, lid):
    c = room(True); card(c, T)
    mat(c, T, lid, "enojado", 540, 1030, 1.15); tag(c, "DÍA 1", 540, 232, (226, 72, 74), -4, 96); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
def card(c, T):
    spr(c, cuad(4, .9, True), 540, 560, .4, -3 + 1.5 * math.sin(T * 2.4))
def sh_tonto(T, t0, t1, k, lid):
    c = room(True, .15); mat(c, T, lid, "llora", 540, 1060, 1.3); lagrimas(c, T, 540, 1060, 1.3, t0)
    tag(c, "¡SOY TONTO!", 540, 330, (226, 72, 74), -4, 110); spr(c, AN.equis(220), 860, 700, .9 * back(pr(T, t0 + .1, t0 + .4)) + .01, 0); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
# ---- 2. son las nueve
def sh_reloj9(T, t0, t1, k, lid):
    c = room(True); u = back(pr(T, t0, t0 + .4)); AM.reloj(c, 540, 600, 230 * u + 4, 9, 0); tag(c, "9:00 DE LA NOCHE", 540, 300, (63, 80, 160), -3, 70)
    mat(c, T, "N2_hora", "concentra", 540, 1060, .78, bob=True); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_llega(T, t0, t1, k, lid):
    c = room(True); u = ease(pr(T, t0, t0 + .45)); mat(c, T, "N2_hora", "triste", 760, 1060, .78); mom(c, T, "cansada", -200 + 500 * u, 1060, .8)
    prg = ease(pr(T, WI("N2_hora", 9), WE("N2_hora", 12))); mm = 60 - 60 * prg; hh = 9 if prg < .02 else 8
    AM.reloj(c, 800, 520, 170, 9 if prg == 0 else 8, mm if prg > 0 else 0); tag(c, "HACE UNA HORA", 330, 330, (63, 80, 160), -3, 64); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_misma(T, t0, t1, k, lid):
    c = room(True); n = 1 + int(3.99 * pr(T, WI("N2_hora", 13), WE("N2_hora", 22))); spr(c, cuad(n, .2 * n, False), 540, 612, .52, -2 + 1.2 * math.sin(T * 2))
    mat(c, T, "N2_hora", "concentra", 540, 1100, .78); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_M(T, t0, t1, k, lid):
    c = room(True); u = back(pr(T, t0, t0 + .4)); spr(c, card_M(1.0, -9 + 3 * math.sin(T * 3), 540), 540, 585, .7 * u + .01, 0)
    tag(c, "LA M DE SU NOMBRE", 540, 300, (63, 80, 160), -3, 66); mat(c, T, "N2_hora", "neutral", 540, 1070, .75); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
# ---- 3. chueca
def sh_chueca(T, t0, t1, k, lid):
    c = room(True); spr(c, card_M(1.0, -12 + 4 * math.sin(T * 5), 520, (60, 80, 150), sombra=.6), 540, 540, .62, 0)
    mat(c, T, lid, "triste", 540, 1060, 1.0); tag(c, "¡CHUECA!", 540, 270, (226, 72, 74), -4, 100); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
# ---- 4. borra
def sh_borrando(T, t0, t1, k, lid):
    c = room(True); i0 = WI("N4_borra", 0); i1 = WI("N4_borra", 1); i2 = WI("N4_borra", 2); i3 = WI("N4_borra", 5)
    if T < i1: al = 1 - ease(pr(T, i0, i1)); gx = 280 + 340 * pr(T, i0, i1); lab = "BORRA"
    elif T < i2: al = ease(pr(T, i1, i2)); gx = 700; lab = "ESCRIBE"
    else: al = 1 - ease(pr(T, i2, i3 - .1)); gx = 280 + 340 * pr(T, i2, i3 - .1); lab = "BORRA"
    spr(c, card_M(max(0.0, al), -9, 520, (60, 80, 150), sombra=.4 + .4 * (1 - al)), 540, 620, .8, 0)
    if lab == "BORRA": spr(c, AM.goma(200), 330 + (gx - 280) * .9, 600 + 20 * math.sin(T * 26), 1.0, -20)
    else: spr(c, AN.lapiz(260), 760 + 10 * math.sin(T * 20), 520, 1.0, 0)
    tag(c, lab, 540, 250, (242, 140, 40) if lab == "ESCRIBE" else (226, 72, 74), -3, 90); mat(c, T, "N4_borra", "concentra", 540, 1150, .65); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
def sh_gris(T, t0, t1, k, lid):
    c = room(True); g = ease(pr(T, t0, t0 + 2.0)); spr(c, cuad(4, .3 + .9 * g, False), 540, 628, .52, -2); tag(c, "EL PAPEL, GRIS", 540, 250, (110, 110, 130), -3, 80)
    d = ImageDraw.Draw(c, "RGBA")
    for i in range(14):
        ph = (T * .5 + i * .31) % 1.0; x = 240 + (i * 83) % 600; y = 800 + 240 * ph; d.ellipse((x - 8, y - 5, x + 8, y + 5), fill=(250, 150, 170, int(220 * (1 - ph))))
    mat(c, T, "N4_borra", "triste", 540, 1130, .55); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
# ---- 5. cansada
def sh_mama_cansada(T, t0, t1, k, lid):
    c = room(True); AM.reloj(c, 560, 470, 150, 9, 40); tag(c, "CANSADA", 540, 250, (110, 90, 150), -3, 90); mom(c, T, "cansada", 540, 1020, 1.0); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_mateo_cansado(T, t0, t1, k, lid):
    c = room(True, .1); tag(c, "TAMPOCO AGUANTA", 540, 300, (63, 80, 160), 3, 76); mat(c, T, lid, "triste", 540, 1030, .95, rot=-3); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
# ---- 6. no puedo
def sh_nopuedo(T, t0, t1, k, lid):
    c = room(True, .1); spr(c, cuad(4, 1.0, False), 540, 440, .34, -4); mat(c, T, lid, "llora", 540, 1070, 1.3); lagrimas(c, T, 540, 1070, 1.3, t0 + .05); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
# ---- 7. grito
def sh_sube(T, t0, t1, k, lid):
    c = room(True); u = pr(T, t0, t1); mood = "cansada" if T < WI("N7_grito", 4) else "grita"; mat(c, T, "N7_grito", "triste", 790, 1090, .6)
    mom(c, T, mood, 380, 1010, .95, mo=1 + int(T * 9) % 2); oscuro(c, .05 + .25 * u, (60, 0, 10)); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_ES(T, t0, t1, k, lid):
    c = room(True); u = back(pr(T, t0, t0 + .25)); spr(c, AM.estallido(), 540, 600, 1.55 * u + .01, 3 * math.sin(T * 40)); mom(c, T, "grita", 540, 1040, 1.0, mo=1 + int(T * 11) % 2)
    ImageDraw.Draw(c).text((540, 470), "¡MATEO!", font=font(F_ANTON, 150), fill=(255, 255, 255), anchor="mm", stroke_width=12, stroke_fill=OLN)
    if T >= WI("N7_grito", 9): ImageDraw.Draw(c).text((540, 650), "¡ES SOLO UNA LETRA!", font=font(F_ANTON, 76), fill=YEL, anchor="mm", stroke_width=10, stroke_fill=OLN)
    mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.06, 1.0))
# ---- 8. silencio
def sh_silencio(T, t0, t1, k, lid):
    c = room(True, .35); mat(c, T, "N8_silencio", "timido", 790, 1090, .62, bob=False); mom(c, T, "pena", 330, 1030, .78, bob=False); mesa(c); oscuro(c, .2); tag(c, "SILENCIO", 540, 400, (60, 60, 90), 0, 120); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.04))
def sh_lapiz_cae(T, t0, t1, k, lid):
    c = room(True, .35); u = ease(pr(T, WI("N8_silencio", 4), WE("N8_silencio", 6))); spr(c, base_card(900, 700), 540, 920, .9, 0)
    spr(c, AN.lapiz(300), 600 + 70 * u, 440 + 400 * u * u, 1.0, 30 * u); mesa(c); oscuro(c, .2); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_mirando(T, t0, t1, k, lid):
    c = room(True, .4); mat(c, T, "N8_silencio", "timido", 540, 1080, .95, rot=-5, bob=False); mesa(c); oscuro(c, .25); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_perdon(T, t0, t1, k, lid):
    c = room(True, .45); mat(c, T, lid, "triste", 540, 1050, 1.15, rot=-3, bob=False); lagrimas(c, T, 540, 1050, 1.15, WI("L9_perdon", 2)); oscuro(c, .2); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
# ---- 10. pecho
def sh_pecho(T, t0, t1, k, lid):
    c = room(True, .3); mom_pecho(c, T, "pena", 540, 1000, .95); beat = 1 + .1 * max(0, math.sin(T * 6)) ** 4; corazon(c, 800, 640, 70 * beat); oscuro(c, .12); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_peor(T, t0, t1, k, lid):
    c = room(True, .35); mat(c, T, "N10_pecho", "timido", 280, 1090, .66, rot=-4, bob=False); mom(c, T, "pena", 770, 1040, .8); tag(c, "PEOR QUE UN LLANTO", 540, 330, (60, 60, 120), -3, 66); oscuro(c, .15); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
# ---- 11. respira
def sh_respira(T, t0, t1, k, lid):
    c = room(True, .2); br = .5 + .5 * math.sin(T * 3.2); mom(c, T, "calma", 540, 1010, .95 + .03 * br, bob=False)
    for i in range(3):
        ph = (T * .6 + i / 3) % 1.0; r = 120 + 420 * ph; o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(o).ellipse((540 - r, 640 - r, 540 + r, 640 + r), outline=(255, 235, 190, int(150 * (1 - ph))), width=8); c.alpha_composite(o)
    tag(c, "RESPIRA", 540, 270, (63, 130, 150), -3, 90); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
def sh_sienta(T, t0, t1, k, lid):
    c = room(True, .1); u = ease(pr(T, WI("N11_respira", 1), WE("N11_respira", 4))); mat(c, T, "N11_respira", "timido", 330, 1020, .85); mom(c, T, "calma", 1250 - 480 * u, 1020, .8, flip=True); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_noche(T, t0, t1, k, lid):
    c = room(True, .05); AM.reloj(c, 540, 470, 150, 10, 0); tag(c, "POR PRIMERA VEZ", 540, 250, (63, 130, 150), -3, 76); u = ease(pr(T, WI("N11_respira", 14), WE("N11_respira", 18))); spr(c, base_card(900, 700), 540, 860 + 460 * u, .5, 4 * u)
    mat(c, T, "N11_respira", "triste", 330, 1040, .85); mom(c, T, "calma", 750, 1040, .8); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def truco_card(T, t0):
    w, h = 860, 560; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 36, fill=(255, 250, 235, 255), outline=(29, 22, 48, 255), width=8)
    d.rounded_rectangle((0, 0, w - 1, 120), 36, fill=(63, 130, 150, 255)); d.rectangle((0, 70, w - 1, 120), fill=(63, 130, 150, 255)); d.line((0, 120, w, 120), fill=(29, 22, 48, 255), width=6)
    d.text((w / 2, 62), "TRUCO PARA MAMÁS", font=font(F_ANTON, 70), fill=(255, 255, 255, 255), anchor="mm")
    for i, txt in enumerate(("RESPIRA", "SIÉNTATE A SU LADO", "MÍRALO A ÉL, NO AL CUADERNO")):
        u = back(pr(T, t0 + .15 + .4 * i, t0 + .5 + .4 * i)); y = 200 + 130 * i
        if u <= 0: continue
        d.ellipse((50, y - 38, 126, y + 38), fill=(232, 72, 59, 255), outline=(29, 22, 48, 255), width=5); d.text((88, y + 2), str(i + 1), font=font(F_ANTON, 56), fill=(255, 255, 255, 255), anchor="mm")
        d.text((160, y + 2), txt, font=font(F_ANTON, 56 if i < 2 else 46), fill=(29, 22, 48, 255), anchor="lm")
    return im
def sh_truco(T, t0, t1, k, lid):
    c = room(True, .1); mat(c, T, "N11_respira", "neutral", 330, 1060, .7, rot=4); mom(c, T, "calma", 750, 1060, .66, rot=-4); hearts(c, T, t0 + .6, t1, 540, 900, 6, 280, 90)
    spr(c, truco_card(T, t0), 540, 600, .5 + .5 * back(pr(T, t0, t0 + .3)), 1.5 * math.sin(T * 2)); tag(c, "GUÁRDALO 📌".replace(" 📌", ""), 540, 250, (226, 72, 74), -3, 80); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.05))
def sh_se_miran(T, t0, t1, k, lid):
    c = room(True); mat(c, T, "N11_respira", "neutral", 330, 1010, .98, rot=4); mom(c, T, "calma", 750, 1010, .92, rot=-4); hearts(c, T, t0 + .3, t1, 540, 760, 6, 280, 90); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
# ---- 12. perdóname
def sh_perdoname(T, t0, t1, k, lid):
    c = room(True); mood = "pena" if T < WI("N12_perdona", 3) else "calma"; mom(c, T, mood, 540, 1010, 1.0); lagrimas(c, T, 540, 1010, 1.0, t0 + .2, 88, 40)
    if T >= WI("N12_perdona", 2): hearts(c, T, WI("N12_perdona", 2), WE("N12_perdona", 3) + 1.6, 540, 700, 7, 360, 130)
    mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_balanza(T, t0, t1, k, lid):
    c = room(True, .1); u = ease(pr(T, WI("N12_perdona", 9), WE("N12_perdona", 14))); a = math.radians(-2 + 16 * u); px, py = 540, 640; Lr = 300
    lx, ly = px - Lr * math.cos(a), py - Lr * math.sin(a); rx, ry = px + Lr * math.cos(a), py + Lr * math.sin(a); d = ImageDraw.Draw(c, "RGBA")
    d.polygon([(px - 40, 1000), (px + 40, 1000), (px + 14, py), (px - 14, py)], fill=(60, 50, 80, 255), outline=OLN); d.line((lx, ly, rx, ry), fill=(236, 200, 120, 255), width=22); d.ellipse((px - 26, py - 26, px + 26, py + 26), fill=OLN)
    for (x, y) in ((lx, ly), (rx, ry)): d.line((x, y, x - 100, y + 170), fill=OLN, width=6); d.line((x, y, x + 100, y + 170), fill=OLN, width=6); d.pieslice((x - 120, y + 120, x + 120, y + 260), 0, 180, fill=(250, 240, 220, 255), outline=OLN)
    tag(c, "TAREA", lx, ly + 90, (63, 127, 208), -4, 64); corazon(c, rx, ry + 110, 70 + 14 * math.sin(T * 5)); tag(c, "TÚ", rx, ry - 70, (236, 90, 120), 4, 74); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
# ---- 13. ¿no soy tonto?
def sh_notonto(T, t0, t1, k, lid):
    c = room(True, .08); mat(c, T, lid, "triste", 540, 1040, 1.15); lagrimas(c, T, 540, 1040, 1.15, t0 + .3); qmark(c, 860, 520, 200, T); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
# ---- 14. valiente
def sh_rompe(T, t0, t1, k, lid):
    c = room(True, .15); mom(c, T, "llora", 340, 1020, .85); lagrimas(c, T, 340, 1020, .85, t0 + .1, 88, 40); cora_rota(c, 790, 640, 120, T, WI("N14_valiente", 4)); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_valiente(T, t0, t1, k, lid):
    c = room(True); u = back(pr(T, t0, t0 + .45)); rayos(c, T, 540, 500, 130, 380, 14, (255, 230, 150, 150)); spr(c, AM.estrella_med(340), 540, 500, u + .01, 12 * math.sin(T * 3))
    d = ImageDraw.Draw(c); tag(c, "VALIENTE", 540, 790, (226, 72, 74), -3, 90); mat(c, T, "N14_valiente", "feliz", 540, 1110, .72); chispas(c, T, 540, 500, t0 + .2, 10, 200, 380, 1.0); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_M_ok(T, t0, t1, k, lid):
    c = room(True); u = back(pr(T, t0, t0 + .35)); spr(c, card_M(1.0, -9, 540, (60, 80, 150)), 540, 560, .85 * u + .01, 0); spr(c, AN.palomita(240), 900, 300, back(pr(T, t0 + .3, t0 + .6)) + .01)
    corazon(c, 190, 300, 56 + 8 * math.sin(T * 5)); mom(c, T, "sonrie", 540, 1100, .7); lagrimas(c, T, 540, 1100, .7, t0, 88, 40); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
# ---- 15. abrazados
def sh_sin_terminar(T, t0, t1, k, lid):
    c = room(True, .1); AM.reloj(c, 540, 470, 150, 10, 30); fl = .92 + .08 * math.sin(T * 17)
    spr(c, cuad(4, .9, True), 540, 880, .5, -4); spr(c, AN.lapiz(240), 800, 1000, 1.0, 20); tag(c, "SIN TERMINAR", 540, 250, (110, 100, 150), -3, 80); oscuro(c, .08 * (1 - fl)); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_abrazo(T, t0, t1, k, lid):
    c = room(True, .05); d = ImageDraw.Draw(c, "RGBA"); u = ease(pr(T, t0, t0 + .5))
    mom(c, T, "sonrie", 450, 1000, 1.05, rot=6, bob=True); mat(c, T, "N15_abrazados", "feliz", 660, 1070, .9, rot=-7 + 0 * u)
    hearts(c, T, t0, t1 + 1, 560, 760, 8, 420, 150); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
SKIN = AM.SKIN; SKIN_S = AM.SKIN_S; MOST = AM.MOST
# ---- 16. mañana
def sh_manana(T, t0, t1, k, lid):
    c = room(False); sol_rayos(c, T, 230, 520, 12); AM.reloj(c, 700, 470, 150, 6, 45); tag(c, "A LA MAÑANA SIGUIENTE", 540, 250, (240, 130, 60), -3, 62); mesa(c, False); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_encuentra(T, t0, t1, k, lid):
    c = room(False); sol_rayos(c, T, 230, 520, 12); u = ease(pr(T, t0, t0 + .4)); mom(c, T, "calma", 340, 1020, .9)
    spr(c, cuad(4, .9, True), 780, 600, .5 * u + .01, 4); chispas(c, T, 780, 600, WI("N16_manana", 7), 8, 180, 340, 1.0); mesa(c, False); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def _cuarto():
    if "cuarto" not in _MC:
        im = Image.open(os.path.join(HERE, "..", "mateo30", "layers", "bg_cuarto.png")).convert("RGB").resize((W, H), Image.BILINEAR); im.putalpha(255); _MC["cuarto"] = im
    return _MC["cuarto"]
def sh_cama(T, t0, t1, k, lid):
    c = _cuarto().copy(); sol_rayos(c, T, 900, 100, 10); tag(c, "CAMA VACÍA", 540, 290, (240, 130, 60), -3, 80)
    u = ease(pr(T, WI("N16_manana", 12), WE("N16_manana", 14))); mat(c, T, "N16_manana", "travieso", 1250 - 560 * u, 1050, .62); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
# ---- 17. mira
def sh_mira(T, t0, t1, k, lid):
    c = room(False); sol_rayos(c, T, 230, 520, 12); spr(c, card_M(1.0, -9, 520, (60, 80, 150)), 540, 520, .5 * back(pr(T, t0, t0 + .3)) + .01, 3 * math.sin(T * 3))
    mat(c, T, lid, "feliz", 540, 1060, 1.05); chispas(c, T, 540, 520, t0 + .4, 8, 260, 420, 1.0); mesa(c, False)
    if T < t0 + 1.4: tag(c, "A LA MAÑANA SIGUIENTE", 540, 232, (240, 130, 60), -3, 56)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
# ---- 18. la nota
def sh_borde(T, t0, t1, k, lid):
    c = room(False); sol_rayos(c, T, 230, 520, 12); spr(c, cuad(4, .9, True), 540, 640, .62, -2); d = ImageDraw.Draw(c, "RGBA")
    ax = 760 + 18 * math.sin(T * 6); d.polygon([(ax, 1030), (ax + 70, 960), (ax + 30, 960), (ax + 30, 880), (ax - 30, 880), (ax - 30, 960), (ax - 70, 960)], fill=(226, 72, 74, 255), outline=OLN)
    tag(c, "EN EL BORDE", 540, 260, (240, 130, 60), -3, 80); mesa(c, False); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
_NOTE = {}
def sh_nota(T, t0, t1, k, lid):
    c = room(False, 0); u = back(pr(T, t0, t0 + .3)); im = base_card(900, 700).copy(); d = ImageDraw.Draw(im)
    lines = [(240, 118, [("PERDÓN", 13), ("MAMI.", 14)]), (500, 150, [("TE", 15), ("QUIERO.", 16)])]
    for yy, sz, ws in lines:
        f = AN.hand(sz); sp = d.textlength(" ", font=f) + 10; tot = sum(d.textlength(w, font=f) + 3 * len(w) for w, _ in ws) + sp * (len(ws) - 1); x = max(70, (900 - tot) / 2)
        for w, wi in ws:
            p = pr(T, WI("N18_nota", wi) - .05, WE("N18_nota", wi)); n = int(len(w) * p + .999) if T >= WI("N18_nota", wi) - .05 else 0
            for i in range(len(w)):
                ch = w[i]; wd = d.textlength(ch, font=f)
                if i < n: jy = random.Random(wi * 31 + i).uniform(-8, 8); d.text((x + 3 * math.sin(T * 30 + i), yy + jy + 3 * math.cos(T * 27 + i)), ch, font=f, fill=(210, 56, 70, 255), anchor="ls")
                x += wd + 3
            x += sp
    spr(c, im, 540, 620, 1.0 * u + .01, -2)
    if T >= WE("N18_nota", 16) - .2: hearts(c, T, WE("N18_nota", 16) - .2, t1 + 1.5, 540, 900, 8, 460, 220)
    mesa(c, False); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
# ---- 19. cocina
def sh_lloran(T, t0, t1, k, lid):
    c = room(False); sol_rayos(c, T, 230, 520, 12); mom(c, T, "sonrie", 540, 1010, 1.0); lagrimas(c, T, 540, 1010, 1.0, t0, 88, 40); mesa(c, False); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_pegado(T, t0, t1, k, lid):
    c = room(False); sol_rayos(c, T, 230, 520, 12); mom(c, T, "sonrie", 540, 860, .85); lagrimas(c, T, 540, 860, .85, t0, 88, 40); spr(c, cuad(4, .9, True), 540, 1180, .3, 0); hearts(c, T, t0, t1 + 2, 540, 640, 8, 420, 160); mesa(c, False); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
# ---- 20. final
def sh_pasa(T, t0, t1, k, lid):
    c = room(True); mom(c, T, "cansada", 290, 1030, .75); mat(c, T, "N20_share", "timido", 790, 1060, .72); tag(c, "¿TE PASÓ?", 540, 330, (226, 72, 74), -3, 130); AM.reloj(c, 540, 640, 130, 9, 0); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
def sh_coment(T, t0, t1, k, lid):
    c = room(True); mom(c, T, "calma", 290, 1030, .75); mat(c, T, "N20_share", "neutral", 790, 1060, .72); burbuja(c, 540, 560, 1.0 + .03 * math.sin(T * 5), T); tag(c, "COMENTA", 540, 250, (63, 127, 208), -3, 100); mesa(c); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
SPEC = {"L1_hook": [sh_hook, sh_tonto], "N2_hora": [sh_reloj9, sh_llega, sh_misma, sh_M], "L3_chueca": [sh_chueca], "N4_borra": [sh_borrando, sh_gris], "N5_cansada": [sh_mama_cansada, sh_mateo_cansado],
        "L6_puedo": [sh_nopuedo], "N7_grito": [sh_sube, sh_ES], "N8_silencio": [sh_silencio, sh_lapiz_cae, sh_mirando], "L9_perdon": [sh_perdon], "N10_pecho": [sh_pecho, sh_peor],
        "N11_respira": [sh_respira, sh_sienta, sh_noche, sh_truco], "N12_perdona": [sh_perdoname, sh_balanza], "L13_tonto": [sh_notonto], "N14_valiente": [sh_rompe, sh_valiente, sh_M_ok],
        "N15_abrazados": [sh_sin_terminar, sh_abrazo], "N16_manana": [sh_manana, sh_encuentra, sh_cama], "L17_mira": [sh_mira], "N18_nota": [sh_borde, sh_nota], "N19_cocina": [sh_lloran, sh_pegado], "N20_share": [sh_pasa, sh_coment]}
def _w(l, i): return lambda: WI(l, i) - .05
CUTS = {"L1_hook": lambda: [WI("L1_hook", 4) - .05], "N2_hora": lambda: [WI("N2_hora", 6) - .05, WI("N2_hora", 13) - .05, WI("N2_hora", 23) - .05],
        "N4_borra": lambda: [WI("N4_borra", 5) - .05], "N5_cansada": lambda: [WI("N5_cansada", 5) - .05], "N7_grito": lambda: [WI("N7_grito", 7) - .05],
        "N8_silencio": lambda: [WI("N8_silencio", 4) - .05, WI("N8_silencio", 7) - .05], "N10_pecho": lambda: [WI("N10_pecho", 7) - .05],
        "N11_respira": lambda: [WI("N11_respira", 1) - .05, WI("N11_respira", 7) - .05, WI("N11_respira", 14) - .05], "N12_perdona": lambda: [WI("N12_perdona", 7) - .05],
        "N14_valiente": lambda: [WI("N14_valiente", 8) - .05, WI("N14_valiente", 15) - .05], "N15_abrazados": lambda: [WI("N15_abrazados", 6) - .05],
        "N16_manana": lambda: [WI("N16_manana", 4) - .05, WI("N16_manana", 12) - .05], "N18_nota": lambda: [WI("N18_nota", 13) - .05], "N19_cocina": lambda: [WI("N19_cocina", 7) - .05], "N20_share": lambda: [WI("N20_share", 15) - .05]}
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
SHAKES += [(S("L1_hook") + .02, 7, .3), (WI("N7_grito", 7), 14, .5), (S("L6_puedo") + .02, 6, .3)]
PUNCH += [(S("L1_hook"), .05), (WI("N7_grito", 7), .09), (WI("N14_valiente", 8), .06)]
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
