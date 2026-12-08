"""Mini episodio «Mateo y el señor Ramón». Uso: python3 render_dn7.py still 3 12.5 | scenes | info"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_dn7"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dn7")
sys.path.insert(0, HERE)
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py")); R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter
import art as A
import art_c as C
import art_n7 as AN
import art_m2 as M
from art import font, F_ANTON, F_AND, F_BAL, W, H
TMP = os.path.join(HERE, "tmp_dn7"); os.makedirs(TMP, exist_ok=True); FPS = 30
ease, clamp, back = R.ease, R.clamp, R.back

# ---------------------------------------------------------------- tiempos
R.GAP.clear()
IDL = ["L1_hook","N2_carta","L3_ola","N4_enie","L5_mosquito","N6_gorrito","L7_ya","N8_nunoa","L9_firma","N10_esquina","N11_share"]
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
def top_bar(c, T):
    ov = Image.new("RGBA", (W, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); y0 = 150; rev = T >= WI("N8_nunoa", 14) - .05
    d.rounded_rectangle((70, y0, 1010, y0 + 108), 54, fill=(27, 29, 42, 242))
    d.rounded_rectangle((88, y0 - 14, 208, y0 + 124), 16, fill=(255, 252, 240, 255), outline=(29, 22, 48, 255), width=5); d.rounded_rectangle((88, y0 - 14, 208, y0 + 28), 16, fill=(63, 127, 208, 255)); d.rectangle((90, y0 + 14, 206, y0 + 28), fill=(63, 127, 208, 255))
    d.text((148, y0 + 12), "MATEO", font=font(F_ANTON, 28), fill=(255, 255, 255, 255), anchor="mm"); d.text((148, y0 + 74), "5", font=font(F_ANTON, 78), fill=(29, 22, 48, 255), anchor="mm"); d.text((148, y0 + 112), "AÑOS", font=font(F_ANTON, 24), fill=(29, 22, 48, 255), anchor="mm")
    d.line((250, y0 + 22, 250, y0 + 86), fill=(120, 126, 150, 255), width=3)
    d.text((282, y0 + 54), "LA CARTA", font=font(F_ANTON, 52), fill=(255, 255, 255, 255), anchor="lm")
    d.text((640, y0 + 54), "¿llegará?" if not rev else "su firma", font=AN.hand(50), fill=(255, 214, 84, 255), anchor="lm")
    c.alpha_composite(ov, (0, 0))

_MC = {}
def mimg(name):
    if name not in _MC:
        im = Image.open(os.path.join(HERE, "..", "mateo30", "layers", name + ".png")).convert("RGBA"); im.info["q"] = 2; _MC[name] = im
    return _MC[name]
_ENV = {}
def _env(lid):
    if lid not in _ENV:
        import numpy as np
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "voz_dn7", lid + ".wav"), "-f", "f32le", "-ac", "1", "-ar", "8000", "-"], capture_output=True).stdout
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
def abuela(c, T, cx, cy, s, kind="sonrie"):
    spr(c, mimg("abuela_" + kind), cx, cy + 6 * math.sin(T * 3.0), s * (1 + .012 * math.sin(T * 2.2)), 0.8 * math.sin(T * 1.3))
MESA, CALLE = AN.mesa(), AN.calle()
def papel_img(im, c, cx, cy, s, rot=0, alpha=1.0): spr(c, im, cx, cy, s, rot, alpha)
def qmark(c, x, y, size=220, T=0):
    ImageDraw.Draw(c).text((x, y + 8 * math.sin(T * 5)), "?", font=font(F_ANTON, size), fill=(255, 214, 84), anchor="mm", stroke_width=12, stroke_fill=OLN)

# ---------------------------------------------------------------- planos
def sh_hook(T, t0, t1, k, lid):
    c = MESA.copy(); mateo(c, T, 400, 1470, .85, "timido", lid); spr(c, AN.sobre("", False), 720, 1640, .62, -8); tag(c, "¿LLEGARÁ?", 700, 640, (232, 72, 59), -5, 100); return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.1))
def sh_hook2(T, t0, t1, k, lid):
    c = MESA.copy().filter(ImageFilter.GaussianBlur(5)); spr(c, AN.sobre("", False), 540, 900, 1.05, -3 + 2 * math.sin(T * 2)); qmark(c, 540, 1000, 260, T); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_lejos(T, t0, t1, k, lid):
    c = CALLE.copy(); d = ImageDraw.Draw(c); u = pr(T, S(lid) + .3, WI("N2_carta", 10))
    d.rectangle((860, 1090, 960, 1170), fill=(236, 200, 140), outline=OLN, width=5); d.polygon([(850, 1090), (910, 1030), (970, 1090)], fill=(206, 90, 70), outline=OLN)
    for i in range(int(14 * u)): x = 300 + i * 40; y = 1340 - 60 * math.sin(i / 14 * 3.14); d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(255, 255, 255))
    mateo(c, T, 300, 1490, .85, "timido", lid); tag(c, "MUY LEJOS", 700, 640, (63, 127, 208), -4, 100); return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.1))
def sh_falta(T, t0, t1, k, lid):
    c = MESA.copy(); spr(c, AN.sobre("", False), 540, 900, 1.15, -3); qmark(c, 540, 1030, 200, T); tag(c, "FALTA LA DIRECCIÓN", 540, 1580, (232, 72, 59), -3, 70); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_letra_mist(T, t0, t1, k, lid):
    c = bg_plain((40, 46, 90), (22, 24, 56)); spr(c, AN.enie("n"), 540, 900, 1.1, -2); qmark(c, 540, 560, 300, T); tag(c, "UNA LETRA NUEVA", 540, 1580, (242, 183, 62), -3, 80); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_postal(T, t0, t1, k, lid):
    c = MESA.copy(); spr(c, AN.tarjeta_abuela(), 540, 740, .95, -3); mateo(c, T, 540, 1640, .8, "susto", lid); tag(c, "¿UNA N CON UNA OLA?", 540, 500, (232, 72, 59), -3, 70); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_eñe_tarj(T, t0, t1, k, lid):
    c = MESA.copy(); spr(c, AN.tarjeta_abuela(), 540, 900, 1.3, -2); chispas(c, T, 340, 780, S("N4_enie") + .3, 8, 60, 220, .9); tag(c, "LA EÑE", 540, 560, (63, 127, 208), -3, 110); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_copia(T, t0, t1, k, lid):
    c = MESA.copy(); spr(c, AN.enie("n"), 540, 700, .85, -2); mateo(c, T, 540, 1600, .8, "concentra", lid); return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.1))
def _intento(kind, tg, lbl, col):
    def f(T, t0, t1, k, lid):
        c = MESA.copy(); u = ease(pr(T, t0, t0 + .3)); spr(c, AN.enie(kind, wave=3 * math.sin(T * 4)), 540, 850, .6 + .1 * u, -2 + 3 * (1 - u))
        tag(c, lbl, 540, 490, col, -3, 90); mateo(c, T, 540, 1640, .75, "concentra", lid); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
    return f
sh_olas = _intento("olas", 0, "¡3 OLAS!", (63, 127, 208)); sh_mosq = _intento("mosquito", 0, "¡UN MOSQUITO!", (232, 72, 59)); sh_chueco = _intento("chueco", 0, "¡CHUECO!", (242, 183, 62))
def sh_mosq_grande(T, t0, t1, k, lid):
    c = MESA.copy(); spr(c, AN.enie("mosquito"), 540, 700, .9, -2); d = ImageDraw.Draw(c); a = T * 6
    mx, my = 540 + 300 * math.cos(a), 620 + 120 * math.sin(a * 1.3); d.ellipse((mx - 20, my - 12, mx + 20, my + 12), fill=(60, 60, 70), outline=OLN, width=4)
    mateo(c, T, 540, 1600, .75, "susto", lid); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_ojos(T, t0, t1, k, lid):
    c = bg_plain((255, 233, 191), (248, 201, 134)); mateo(c, T, 540, 1470, .9, "timido", lid, ojos=True); tag(c, "CIERRA LOS OJOS", 540, 520, (63, 127, 208), -3, 90); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_saluda(T, t0, t1, k, lid):
    c = bg_plain((255, 233, 191), (248, 201, 134)); spr(c, AN.enie_saluda(T), 540, 1000, 2.2, 0); tag(c, "N + SOMBRERITO", 540, 520, (226, 72, 74), -3, 90); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_saluda2(T, t0, t1, k, lid):
    c = bg_plain((255, 233, 191), (248, 201, 134)); spr(c, AN.enie_saluda(T), 540, 1000, 2.2, 0); hearts(c, T, t0, t1 + .5, 540, 1500, 5, 700, 300)
    if T >= WI("N6_gorrito", 16): tag(c, "¡HOLA!", 800, 560, (96, 196, 150), 6, 100)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_ya(T, t0, t1, k, lid):
    c = MESA.copy(); spr(c, AN.enie("bien"), 540, 640, .7, -3 + 2 * math.sin(T * 3)); mateo(c, T, 540, 1480, .9, "feliz", lid); confetti(c, T, t0 + .1, 2.2); chispas(c, T, 540, 640, t0 + .05, 8, 100, 330, 1.0); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_escribe(T, t0, t1, k, lid):
    c = MESA.copy(); n = "ÑUÑOA"; a, b = WI("N8_nunoa", 1), WI("N8_nunoa", 4); cnt = int(5 * pr(T, a, b) + .999) if T >= a else 0; env = AN.sobre(n[:cnt], False)
    spr(c, env, 540, 1000, 1.1, -2); f = AN.hand(110); wd = [f.getlength(n[:i]) for i in range(6)]
    if T >= WI("N8_nunoa", 6):
        for i in (0, 2):
            hh = AN.hat(120); u = ease(pr(T, WI("N8_nunoa", 6) + (0 if i == 0 else .35), WI("N8_nunoa", 6) + .3 + (0 if i == 0 else .35))); sx = 540 - 473 + 90 + 20 + wd[i] * 1.1 + 20; spr(c, hh, sx + 4, 1000 - 280 * 1.1 + 120 * (1 - u) - 10, .9 * u + .01, 0)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_gorro_corner(T, t0, t1, k, lid):
    c = MESA.copy(); u = ease(pr(T, WI("N8_nunoa", 14), WI("N8_nunoa", 15) + .2)); spr(c, AN.sobre("ÑUÑOA", False), 540, 1000, 1.1, -2); spr(c, AN.hat(120), 540 - 473 + 110, 1000 - 280 * 1.1 + 100, 1.1 * u + .01, 0)
    chispas(c, T, 140, 780, WI("N8_nunoa", 15), 8, 60, 220, .9); tag(c, "UN GORRITO", 540, 1580, (226, 72, 74), -3, 80); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_porque(T, t0, t1, k, lid):
    c = MESA.copy().filter(ImageFilter.GaussianBlur(4)); spr(c, AN.sobre("ÑUÑOA", True), 540, 950, 1.1, -2); qmark(c, 540, 560, 260, T); tag(c, "¿POR QUÉ?", 540, 1560, (242, 183, 62), -3, 90); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_firma(T, t0, t1, k, lid):
    c = MESA.copy(); spr(c, AN.sobre("ÑUÑOA", True), 540, 520, .8, -3 + 2 * math.sin(T * 2)); mateo(c, T, 540, 1580, .9, "feliz", lid); tag(c, "SU FIRMA", 540, 830, (226, 72, 74), -3, 90); hearts(c, T, t0 + .5, t1 + .5, 540, 1700, 4, 500, 300); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_pila(T, t0, t1, k, lid):
    c = MESA.copy(); a = WI("N10_esquina", 8)
    for i in range(6):
        u = ease(pr(T, a + i * .12, a + i * .12 + .3)); ang = -14 + i * 6; spr(c, AN.carta_con_gorrito(rot=ang), 540 + (i - 2.5) * 40, 1000 + 40 * i - 200 * (1 - u), 1.1, 0, u)
    tag(c, "TODAS CON GORRITO", 540, 560, (226, 72, 74), -3, 80); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_abuela(T, t0, t1, k, lid):
    c = MESA.copy(); abuela(c, T, 540, 1480, .9, "sonrie"); hearts(c, T, t0, t1 + .5, 540, 1500, 7, 800, 400)
    if T >= WI("N10_esquina", 19): tag(c, "TE QUIERO", 540, 640, (236, 90, 120), -3, 100)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_final(T, t0, t1, k, lid):
    c = bg_plain((255, 233, 191), (248, 201, 134)); spr(c, AN.enie_saluda(T), 540, 1000, 2.2, 0); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_pregunta(T, t0, t1, k, lid):
    c = MESA.copy(); mateo(c, T, 540, 1480, .9, "timido", lid); tag(c, "¿QUÉ DIBUJA?", 540, 520, (63, 127, 208), -3, 90)
    for i, (x, y, r) in enumerate(((190, 760, -12), (880, 800, 10), (230, 1100, 8))): spr(c, AN.carta_con_gorrito(rot=r), x, y + 14 * math.sin(T * 2 + i), .6, 0)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_loop(T, t0, t1, k, lid):
    return sh_hook(T, t0, t1, 0, lid)
SPEC = {"L1_hook": [sh_hook, sh_hook2], "N2_carta": [sh_lejos, sh_falta, sh_letra_mist], "L3_ola": [sh_postal], "N4_enie": [sh_eñe_tarj, sh_copia, sh_olas, sh_mosq, sh_chueco],
        "L5_mosquito": [sh_mosq_grande], "N6_gorrito": [sh_ojos, sh_saluda, sh_saluda2], "L7_ya": [sh_ya], "N8_nunoa": [sh_escribe, sh_saluda, sh_escribe, sh_gorro_corner, sh_porque],
        "L9_firma": [sh_firma], "N10_esquina": [sh_pila, sh_abuela], "N11_share": [sh_final, sh_pregunta, sh_loop]}
CUTS = {"L1_hook": lambda: [WI("L1_hook", 10) - .05], "N2_carta": lambda: [WI("N2_carta", 10) - .05, WI("N2_carta", 19) - .05],
        "N4_enie": lambda: [WI("N4_enie", 3) - .05, WI("N4_enie", 6) - .05, WI("N4_enie", 10) - .05, WI("N4_enie", 13) - .05],
        "N6_gorrito": lambda: [WI("N6_gorrito", 7) - .05, WI("N6_gorrito", 11) - .05], "N8_nunoa": lambda: [WI("N8_nunoa", 4) - .05, WI("N8_nunoa", 8) - .05, WI("N8_nunoa", 14) - .05, WI("N8_nunoa", 18) - .05],
        "N10_esquina": lambda: [WI("N10_esquina", 15) - .05], "N11_share": lambda: [WI("N11_share", 8) - .05, TOTAL - 1.4]}
def build_shots():
    out = []
    for lid in IDS:
        a, b = span(lid); fs = SPEC[lid]
        ts = [a] + (CUTS[lid]() if lid in CUTS else [a + (b - a) * i / len(fs) for i in range(1, len(fs))]) + [b]
        for i, fn in enumerate(fs): out.append((ts[i], ts[i + 1], fn, i, lid))
    res = []
    for t0, t1, fn, k, lid in out:
        m = max(1, math.ceil((t1 - t0) / 2.6)) if fn not in (sh_loop,) else 1
        for j in range(m): res.append((t0 + (t1 - t0) * j / m, t0 + (t1 - t0) * (j + 1) / m, fn, k + j, lid))
    return res
SHOTS = build_shots(); SHOTS[-1] = (SHOTS[-1][0], TOTAL, *SHOTS[-1][2:])
SHAKES += [(S("L1_hook") + .02, 7, .3), (WI("L5_mosquito", 3), 6, .3), (S("L7_ya") + .02, 6, .3)]
PUNCH += [(S("L1_hook"), .05), (WI("N4_enie", 2), .05), (S("L7_ya"), .06), (S("L9_firma"), .05)]
def frame(T):
    for t0, t1, fn, k, lid in SHOTS:
        if t0 <= T < t1 or (t1 == TOTAL and T >= t0): break
    c = fn(T, t0, t1, k, lid).convert("RGBA"); c = apply_cam_fx(c, T)
    top_bar(c, T); draw_caption(c, T); return c.convert("RGB")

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
