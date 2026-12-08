"""Mini episodio «La B y la D». Uso: python3 render_dn8.py still 3 12.5 | scenes | info"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_dn8"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dn8")
sys.path.insert(0, HERE)
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py")); R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter
import art as A
import art_c as C
import art_n8 as AN
import art_m2 as M
from art import font, F_ANTON, F_AND, F_BAL, W, H
TMP = os.path.join(HERE, "tmp_dn8"); os.makedirs(TMP, exist_ok=True); FPS = 30
ease, clamp, back = R.ease, R.clamp, R.back

# ---------------------------------------------------------------- tiempos
R.GAP.clear()
IDL = ["L1_hook","N2_problema","L3_cual","N4_moneda","L5_volado","N6_truco","L7_palito","N8_dado","L9_bote","N10_bote","N11_share"]
BASE = {k: .12 for k in IDL}; BASE["L1_hook"] = .1
FLEXW = {k: 1.0 for k in IDL[1:]}
COLA = 1.1; LAST = "N11_share"
R.GAP.update(BASE); _tl, _ = R.timeline(); _fin = _tl[LAST][1] - .1 + COLA
OBJ = max(62.2, round(_fin + .05, 1)); _extra = (OBJ - COLA) - (_tl[LAST][1] - .1)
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
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "voz_dn8", lid + ".wav"), "-f", "f32le", "-ac", "1", "-ar", "8000", "-"], capture_output=True).stdout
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

# ---------------------------------------------------------------- planos
def sh_hook(T, t0, t1, k, lid):
    c = FOND("amarillo", 0); pb, bb = AN.papel_bado(); im = pb.copy(); d = ImageDraw.Draw(im); u = ease(pr(T, WI("L1_hook", 4), WI("L1_hook", 6)))
    if u > 0: x0, y0, x1, y1 = bb[0] - 14, bb[1] - 6, bb[0] + (bb[2] - bb[0]) * .26, bb[3] + 10; d.ellipse((x0, y0, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u), outline=(226, 72, 74, 255), width=12)
    spr(c, im, 540, 410, .85, -3 + 1.5 * math.sin(T * 2.4)); MAT(c, T, lid, "timido", 540, 1280, .78); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_bado(T, t0, t1, k, lid):
    c = FOND("rosa", 1); pb, bb = AN.papel_bado(); im = pb.copy(); d = ImageDraw.Draw(im); d.ellipse((bb[0] - 14, bb[1] - 6, bb[0] + (bb[2] - bb[0]) * .26, bb[3] + 10), outline=(226, 72, 74, 255), width=12)
    spr(c, im, 540, 700, 1.1, 2 * math.sin(T * 5)); qmark(c, 540, 1130, 230, T, (255, 255, 255)); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_problema(T, t0, t1, k, lid):
    c = FOND("rosa", 2); MAT(c, T, lid, "triste", 540, 1230, .82)
    for i, (x, y) in enumerate(((200, 640), (880, 700), (260, 440), (830, 470))): qmark(c, x, y + 20 * math.sin(T * 3 + i), 150, T + i, (255, 255, 255))
    tag(c, "MATEO TIENE UN PROBLEMA", 540, 300, (226, 72, 74), -3, 64); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_pareja(T, t0, t1, k, lid):
    c = FOND("cielo", 0); u = back(pr(T, t0, t0 + .35)); LET(c, "b", "ok", 300, 840, .78 * u + .01, T, 0); LET(c, "d", "ok", 780, 840, .78 * u + .01, T, 1.5)
    if T >= WI("N2_problema", 5): tag(c, "b", 300, 360, (63, 127, 208), -4, 110)
    if T >= WI("N2_problema", 8): tag(c, "d", 780, 360, (242, 140, 40), 4, 110)
    if T >= WI("N2_problema", 11):
        ImageDraw.Draw(c).text((540, 860), "=", font=font(F_ANTON, 190), fill=(255, 255, 255), anchor="mm", stroke_width=12, stroke_fill=OLN)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_partes(T, t0, t1, k, lid):
    c = FOND("menta", 0); LET(c, "b", "feliz", 540, 780, 1.0, T, 0); d = ImageDraw.Draw(c)
    if T >= WI("N2_problema", 15):
        u = ease(pr(T, WI("N2_problema", 15), WI("N2_problema", 15) + .3)); d.line((330, 330, 400 - 40 * (1 - u), 420), fill=OLN, width=10); tag(c, "PALITO", 220, 300, (63, 127, 208), -4, 80)
    if T >= WI("N2_problema", 18):
        u = ease(pr(T, WI("N2_problema", 18), WI("N2_problema", 18) + .3)); d.line((860, 1100, 740, 960 + 20 * (1 - u)), fill=OLN, width=10); tag(c, "PANZA", 850, 1180, (242, 140, 40), 4, 80)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_duda(T, t0, t1, k, lid):
    c = FOND("lila", 0); MAT(c, T, lid, "timido", 540, 1160, .82); LET(c, "b", "duda", 190, 640, .5, T, 0); LET(c, "d", "duda", 890, 640, .5, T, 1.2); qmark(c, 190, 340, 130, T); qmark(c, 890, 340, 130, T + 1); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_moneda(T, t0, t1, k, lid):
    c = FOND("teal", 0); ev = [(WI("N4_moneda", 7), "b"), (WI("N4_moneda", 9), "d"), (WI("N4_moneda", 11), "b")]; tl = WI("N4_moneda", 4); cara = "b"; y = 760; ang = 0.0; toss_t = None
    for te, ca in ev:
        if T >= te - .35: toss_t = te - .35; cara = ca
    if T < ev[0][0] - .35: u = pr(T, tl, ev[0][0] - .35); ang = u * 6.0; y = 780 - 140 * math.sin(math.pi * u) if T >= tl else 780
    else:
        u = pr(T, toss_t, toss_t + .7); y = 780 - 300 * math.sin(math.pi * min(1, u)); ang = u * 12.0 if u < 1 else 0.0
    mo = AN.moneda(ang if (T < WI("N4_moneda", 12) + .7 or True) else 0, cara); spr(c, mo, 540, y, 1.4, 0)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((300, 1120, 780, 1180), fill=(0, 0, 0, 70)); c.alpha_composite(sh)
    for te, ca in ev:
        if T >= te + .4: pass
    for i, (te, ca) in enumerate(ev):
        if T >= te + .45: spr(c, AN.moneda(0, ca, 380), 230 + i * 310, 330, .5 * back(pr(T, te + .45, te + .7)) + .01, 0)
    if T >= WI("N4_moneda", 13): spr(c, AN.equis(300), 540, 1130, 1.0 * back(pr(T, WI("N4_moneda", 13), WI("N4_moneda", 13) + .25)))
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_volado(T, t0, t1, k, lid):
    c = FOND("naranja", 0); MAT(c, T, lid, "enojado", 540, 1170, .85); tag(c, "¡VOLADO!", 540, 360, (226, 72, 74), -4, 130); spr(c, AN.moneda(T * 9, "b"), 190, 660, .5, 0); spr(c, AN.moneda(T * 9 + 2, "d"), 890, 640, .5, 0); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_truco(T, t0, t1, k, lid):
    c = FOND("crema", 0); rayos(c, T, 540, 620, 250, 430); u = back(pr(T, t0, t0 + .4)); spr(c, AN.bombilla(520), 540, 620, .01 + u, 0)
    tag(c, "EL TRUCO", 540, 1100, (63, 127, 208), -3, 120); chispas(c, T, 540, 620, t0 + .2, 10, 220, 420, 1.0); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def _trazo_shot(kind, bg, a_i, b_i, lid_n, titulo, col):
    def f(T, t0, t1, k, lid):
        c = FOND(bg, 3); spr(c, AN.cuaderno(900, 840), 540, 820, 1.0, 0)
        u = 2 * pr(T, WI(lid_n, a_i), WE(lid_n, b_i)); im, tip = AN.trazo_letra(kind, u); spr(c, im, 540, 820, 1.0, 0)
        px, py = 540 - 280 + tip[0], 820 - 320 + tip[1]; spr(c, AN.lapiz(260), px + 117, py - 117, 1.0, 0)
        tag(c, titulo, 540, 330, col, -3, 70)
        if u >= 2: spr(c, AN.palomita(240), 880, 520, back(pr(T, WE(lid_n, b_i), WE(lid_n, b_i) + .3)))
        return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
    return f
sh_trazo_b = _trazo_shot("b", "cielo", 10, 15, "N6_truco", "LA b: PALITO PRIMERO", (63, 127, 208))
sh_trazo_d = _trazo_shot("d", "naranja", 16, 21, "N6_truco", "LA d: PANZA PRIMERO", (242, 140, 40))
def sh_ok_b(T, t0, t1, k, lid):
    c = FOND("menta", 1); MAT(c, T, lid, "feliz", 400, 1180, .8); LET(c, "b", "feliz", 830, 640, .6, T, 0, "arriba")
    if T >= WI("L7_palito", 6): spr(c, AN.palomita(260), 830, 330, back(pr(T, WI("L7_palito", 6), WI("L7_palito", 6) + .25))); chispas(c, T, 830, 640, WI("L7_palito", 6), 8, 140, 300, .9)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_dado(T, t0, t1, k, lid):
    c = FOND("crema", 2); im = AN.cuaderno(900, 560).copy(); d = ImageDraw.Draw(im); f = AN.hand(250); n = "dado"; cnt = int(4 * pr(T, WI("N8_dado", 0), WI("N8_dado", 3)) + .999) if T >= WI("N8_dado", 0) else 0
    d.text((140, 320), n[:cnt], font=f, fill=AN.ORG, anchor="ls")
    if cnt >= 1: bb = d.textbbox((140, 320), n[:1], font=f, anchor="ls"); d.ellipse((bb[0] - 14, bb[1] - 6, bb[2] + 14, bb[3] + 10), outline=(226, 72, 74, 255), width=10)
    spr(c, im, 540, 680, 1.15, -2); tag(c, "dado", 540, 1130, (242, 140, 40), -3, 110); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_trazo_d2(T, t0, t1, k, lid):
    c = FOND("naranja", 3); spr(c, AN.cuaderno(900, 840), 540, 820, 1.0, 0); u = 2 * pr(T, WI("N8_dado", 4), WE("N8_dado", 7)); im, tip = AN.trazo_letra("d", u); spr(c, im, 540, 820, 1.0, 0)
    px, py = 540 - 280 + tip[0], 820 - 320 + tip[1]; spr(c, AN.lapiz(260), px + 117, py - 117, 1.0, 0); tag(c, "PANZA, LUEGO PALITO", 540, 330, (242, 140, 40), -3, 64)
    if T >= WI("N8_dado", 8): spr(c, AN.palomita(240), 880, 520, back(pr(T, WI("N8_dado", 8), WI("N8_dado", 8) + .25))); chispas(c, T, 880, 520, WI("N8_dado", 8), 8, 100, 260, .9)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
def sh_festejo(T, t0, t1, k, lid):
    c = FOND("amarillo", 3); MAT(c, T, lid, "feliz", 540, 1170, .85); LET(c, "d", "feliz", 190, 640, .5, T, 0, "arriba"); LET(c, "b", "feliz", 890, 640, .5, T, 1, "arriba"); confetti(c, T, t0 + .05, 2.2); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_bote(T, t0, t1, k, lid):
    c = FOND("cielo", 2); spr(c, AN.cuaderno(900, 840), 540, 820, 1.0, 0); u = 2 * pr(T, WI("N10_bote", 5), WE("N10_bote", 8)); im, tip = AN.trazo_letra("b", u); spr(c, im, 540, 820, 1.0, 0)
    px, py = 540 - 280 + tip[0], 820 - 320 + tip[1]; spr(c, AN.lapiz(260), px + 117, py - 117, 1.0, 0); tag(c, "b DE BOTE", 540, 330, (63, 127, 208), -3, 80)
    if T >= WI("N10_bote", 10): spr(c, AN.palomita(240), 880, 520, back(pr(T, WI("N10_bote", 10), WI("N10_bote", 10) + .25))); chispas(c, T, 880, 520, WI("N10_bote", 10), 8, 100, 260, .9)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
def sh_resumen(T, t0, t1, k, lid):
    c = FOND("cielo", 3); d = ImageDraw.Draw(c, "RGBA"); d.rectangle((540, 0, W, 1640), fill=(255, 158, 84, 255)); d.rectangle((536, 0, 544, 1640), fill=OLN)
    LET(c, "b", "feliz", 290, 760, .62, T, 0, "arriba"); LET(c, "d", "feliz", 790, 760, .62, T, 1.4, "arriba")
    if T >= WI("N11_share", 1): tag(c, "PALITO", 290, 330, (63, 127, 208), -3, 70)
    if T >= WI("N11_share", 5): tag(c, "PANZA", 790, 330, (242, 140, 40), 3, 70)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_pregunta(T, t0, t1, k, lid):
    c = FOND("lila", 2); LET(c, "b", "duda", 290, 760, .6, T, 0); LET(c, "d", "duda", 790, 760, .6, T, 1.3); qmark(c, 540, 330, 260, T); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
SPEC = {"L1_hook": [sh_hook, sh_bado], "N2_problema": [sh_problema, sh_pareja, sh_partes], "L3_cual": [sh_duda], "N4_moneda": [sh_moneda], "L5_volado": [sh_volado],
        "N6_truco": [sh_truco, sh_trazo_b, sh_trazo_d], "L7_palito": [sh_ok_b], "N8_dado": [sh_dado, sh_trazo_d2], "L9_bote": [sh_festejo], "N10_bote": [sh_bote], "N11_share": [sh_resumen, sh_pregunta]}
CUTS = {"L1_hook": lambda: [WI("L1_hook", 4) - .05], "N2_problema": lambda: [WI("N2_problema", 4) - .05, WI("N2_problema", 12) - .05],
        "N6_truco": lambda: [WI("N6_truco", 10) - .05, WI("N6_truco", 16) - .05], "N8_dado": lambda: [WI("N8_dado", 4) - .05], "N11_share": lambda: [WI("N11_share", 9) - .05]}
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
SHAKES += [(S("L1_hook") + .02, 7, .3), (S("L5_volado") + .02, 8, .3), (WI("N4_moneda", 13), 6, .25)]
PUNCH += [(S("L1_hook"), .05), (WI("N6_truco", 6), .05), (S("L9_bote"), .06), (WI("L7_palito", 6), .05)]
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
