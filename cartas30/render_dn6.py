"""Mini episodio «Mateo y el señor Ramón». Uso: python3 render_dn6.py still 3 12.5 | scenes | info"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_dn6"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dn6")
sys.path.insert(0, HERE)
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py")); R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter
import art as A
import art_c as C
import art_n6 as AN
import art_m2 as M
from art import font, F_ANTON, F_AND, F_BAL, W, H
TMP = os.path.join(HERE, "tmp_dn6"); os.makedirs(TMP, exist_ok=True); FPS = 30
ease, clamp, back = R.ease, R.clamp, R.back

# ---------------------------------------------------------------- tiempos
R.GAP.clear()
IDL = ["L1_hook","N2_panaderia","N3_aire","N4_oreja","L5_montanitas","N6_intento","N8_ven","N9_truco","L10_pan","N11_share"]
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
    ov = Image.new("RGBA", (W, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); y0 = 150; sorda = T >= WI("N4_oreja", 13) - .05
    d.rounded_rectangle((70, y0, 1010, y0 + 108), 54, fill=(27, 29, 42, 242))
    d.rounded_rectangle((88, y0 - 14, 208, y0 + 124), 16, fill=(255, 252, 240, 255), outline=(29, 22, 48, 255), width=5); d.rounded_rectangle((88, y0 - 14, 208, y0 + 28), 16, fill=(63, 127, 208, 255)); d.rectangle((90, y0 + 14, 206, y0 + 28), fill=(63, 127, 208, 255))
    d.text((148, y0 + 12), "MATEO", font=font(F_ANTON, 28), fill=(255, 255, 255, 255), anchor="mm"); d.text((148, y0 + 74), "5", font=font(F_ANTON, 78), fill=(29, 22, 48, 255), anchor="mm"); d.text((148, y0 + 112), "AÑOS", font=font(F_ANTON, 24), fill=(29, 22, 48, 255), anchor="mm")
    d.line((250, y0 + 22, 250, y0 + 86), fill=(120, 126, 150, 255), width=3)
    d.text((282, y0 + 54), "LA PANADERÍA", font=font(F_ANTON, 48), fill=(255, 255, 255, 255), anchor="lm")
    d.text((730, y0 + 54), "¿su secreto?" if not sorda else "no oye nada", font=AN.hand(46), fill=(255, 214, 84, 255), anchor="lm")
    c.alpha_composite(ov, (0, 0))

_MC = {}
def mimg(kind, hab=False):
    k = (kind, hab)
    if k not in _MC:
        im = Image.open(os.path.join(HERE, "..", "mateo30", "layers", f"mateo_{kind}{'_hab' if hab else ''}.png")).convert("RGBA"); im.info["q"] = 2; _MC[k] = im
    return _MC[k]
_ENV = {}
def _env(lid):
    if lid not in _ENV:
        import numpy as np
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "voz_dn6", lid + ".wav"), "-f", "f32le", "-ac", "1", "-ar", "8000", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, dtype=np.float32); n = int(8000 * .025); m = len(x) // n
        e = np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1)); thr = .30 * np.percentile(e, 90); _ENV[lid] = (e > thr, .025)
    return _ENV[lid]
def mouth_open(lid, T):
    on, dt = _env(lid); u = T - S(lid)
    if u < 0: return False
    i = int(u / dt); lo, hi = max(0, i - 1), min(len(on), i + 2)
    return bool(on[lo:hi].any()) if hi > lo else False
def mateo(c, T, cx, cy, s, kind="feliz", lid=None, rot=0.0, bob=True, talk_=None):
    lid = lid or cur_line(T); tk = (WHO[lid] == "K" and talk(lid, T)) if talk_ is None else talk_
    hab = tk and mouth_open(lid, T)
    if kind in ("feliz", "travieso", "neutral", "timido") and not tk and (T % 3.1) < .1: kind = "neutral"
    spr(c, mimg(kind, hab), cx, cy + (7 * math.sin(T * 3.4) if bob else 0), s * (1 + .012 * math.sin(T * 2.2)), rot + 1.0 * math.sin(T * 1.3))
def ramon(c, T, cx, cy, s, expr="neutral", rot=0.0, talking=False):
    mo = 0
    if talking: v = math.sin(T * 13); mo = 2 if v > .45 else (1 if v > -.1 else 0)
    if expr not in ("smile", "laugh") and (T % 3.3) < .12: expr = "blink"
    spr(c, AN.ramon(expr, mo), cx, cy + 6 * math.sin(T * 3.0), s * (1 + .012 * math.sin(T * 2.2)), rot + .8 * math.sin(T * 1.3))
CAL, INT = AN.calle(), AN.interior()
_CNT = INT.crop((0, 1180, W, H))
def mostrador(c): c.alpha_composite(_CNT, (0, 1180))
def air(c, T, letra, x, y, w, h, ta, tb, hold=None, col=(255, 226, 120), grosor=26, mano=True):
    p = pr(T, ta, tb)
    if p <= 0: return None
    al = 1.0
    if hold is not None and T > hold: al = max(0.0, 1 - (T - hold) / .35)
    if al <= 0: return None
    tip = AN.trazo(c, letra, x, y, w, h, p, col, grosor, True, al)
    if mano and tip and p < 1: spr(c, AN.mano_nino(), tip[0], tip[1] + 176, 1.0, 0)
    return tip
def claps(c, T, cx, cy, t0):
    d = ImageDraw.Draw(c, "RGBA")
    for i in range(4):
        ph = ((T - t0) * 3 + i * .25) % 1.0; a = int(255 * (1 - ph)); r = 60 + 140 * ph
        for sgn in (-1, 1): d.arc((cx - r + sgn * 30, cy - r, cx + r + sgn * 30, cy + r), 200 if sgn > 0 else 340, 250 if sgn > 0 else 390, fill=(255, 255, 255, a), width=8)
def harina(c, T, x, y, t0):
    rn = random.Random(int(T * 20)); d = ImageDraw.Draw(c, "RGBA")
    for i in range(7): a = rn.uniform(0, 6.28); r = rn.uniform(6, 60); d.ellipse((x + math.cos(a) * r - 4, y + math.sin(a) * r - 4, x + math.cos(a) * r + 4, y + math.sin(a) * r + 4), fill=(255, 255, 255, int(rn.uniform(110, 230))))
def pausa_vent(c):
    c.alpha_composite(AN.ventana())

# ---------------------------------------------------------------- planos
def sh_hook(T, t0, t1, k, lid):
    c = CAL.copy(); mateo(c, T, 540, 1300, 1.0, "travieso", lid); tag(c, "SECRETO", 780, 1090, (232, 72, 59), -6, 100); return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.1))
def sh_hook2(T, t0, t1, k, lid):
    c = CAL.copy().filter(ImageFilter.GaussianBlur(5)); mateo(c, T, 540, 1400, 1.35, "timido", lid); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_tarde(T, t0, t1, k, lid):
    c = CAL.copy(); u = ease(pr(T, span(lid)[0], WI("N2_panaderia", 11))); mateo(c, T, 240 + 280 * u, 1320 - 30 * abs(math.sin(T * 8)) * (1 - u * .5), .95, "feliz", lid)
    return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.15))
def sh_espera(T, t0, t1, k, lid):
    c = CAL.copy(); mateo(c, T, 740, 1320, .95, "timido", lid, -3); tag(c, "ESPERA AFUERA", 300, 1000, (63, 127, 208), -4, 80); return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.15))
def sh_ventana(T, t0, t1, k, lid):
    c = INT.copy(); ramon(c, T, 760, 1020, 1.1, "neutral"); mostrador(c); mateo(c, T, 300, 1330, .8, "feliz", lid, bob=False); pausa_vent(c); return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.1))
def _escena_mr(c, T, lid, ram="neutral", mk="concentra", tk=False):
    ramon(c, T, 800, 1020, 1.05, ram, talking=False); mostrador(c); mateo(c, T, 300, 1330, .8, mk, lid, talk_=tk)
def sh_P(T, t0, t1, k, lid):
    c = INT.copy(); _escena_mr(c, T, lid); a, b = WI("N3_aire", 7), WE("N3_aire", 7)
    air(c, T, "P", 330, 360, 280, 400, a - .1, b + .3, WI("N3_aire", 11)); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_AN(T, t0, t1, k, lid):
    c = INT.copy(); _escena_mr(c, T, lid)
    air(c, T, "P", 120, 360, 220, 400, 0, .01, 1e9, mano=False)
    air(c, T, "A", 380, 360, 280, 400, WI("N3_aire", 11) - .1, WE("N3_aire", 12) + .25, 1e9); air(c, T, "N", 740, 360, 240, 400, WI("N3_aire", 13) - .1, WE("N3_aire", 14) + .25, 1e9)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_pan(T, t0, t1, k, lid):
    c = INT.copy(); ramon(c, T, 540, 1000, 1.2, "smile"); mostrador(c); u = ease(pr(T, t0 + .1, t0 + .8)); spr(c, AN.bolsa_pan(), 540, 1450 - 120 * u, 1.0 + .1 * u, 4 * math.sin(T * 4)); chispas(c, T, 540, 1300, t0 + .6, 8, 80, 260, .9)
    return cam(c, T, t0, t1, k, .5, .6, (1.0, 1.12))
def sh_entras(T, t0, t1, k, lid):
    c = INT.copy(); ramon(c, T, 540, 1000, 1.25, "neutral"); mostrador(c); pausa_vent(c); return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.1))
def sh_oreja(T, t0, t1, k, lid):
    c = INT.copy(); ramon(c, T, 540, 1000, 1.4, "neutral", rot=-2); mostrador(c); u = ease(pr(T, WI("N4_oreja", 4), WI("N4_oreja", 5) + .3)); spr(c, AN.mano_oreja(), 830, 1040 + 300 * (1 - u), 1.0, 8)
    return cam(c, T, t0, t1, k, .55, .5, (1.0, 1.12))
def sh_nooye(T, t0, t1, k, lid):
    c = INT.copy(); ramon(c, T, 540, 1000, 1.3, "neutral"); mostrador(c); spr(c, AN.mano_oreja(), 830, 1040, 1.0, 8); tag(c, "NO OYE", 540, 600, (232, 72, 59), -4, 120); chispas(c, T, 540, 700, WI("N4_oreja", 13), 8, 80, 300, .9)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.12))
def sh_escribo(T, t0, t1, k, lid):
    c = INT.copy(); _escena_mr(c, T, lid, tk=None); return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.1))
def sh_M(T, t0, t1, k, lid):
    c = INT.copy(); _escena_mr(c, T, lid, "smile", "feliz", None)
    air(c, T, "M", 230, 340, 620, 420, WI("L5_montanitas", 9) - .1, WE("L5_montanitas", 12) + .1, 1e9, grosor=34)
    if T >= WE("L5_montanitas", 12): tag(c, "2 MONTAÑITAS", 540, 260, (63, 127, 208), -3, 80)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_intento1(T, t0, t1, k, lid):
    c = INT.copy(); _escena_mr(c, T, lid, "neutral", "concentra")
    a = WI("N6_intento", 3); p_end = WE("N6_intento", 8) + .3
    air(c, T, "M_mal", 180, 340, 720, 420, a - .1, WE("N6_intento", 8), WE("N6_intento", 8) + .8, (255, 150, 120), 30)
    if T >= WI("N6_intento", 8): tag(c, "¡UN GUSANO!", 540, 250, (232, 72, 59), -5, 90)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_intento2(T, t0, t1, k, lid):
    c = INT.copy(); _escena_mr(c, T, lid, "smile", "feliz", None)
    air(c, T, "M", 230, 340, 620, 420, WI("N6_intento", 10) - .1, WE("N6_intento", 11) + .1, 1e9, grosor=34)
    if T >= WE("N6_intento", 11) + .05: chispas(c, T, 540, 550, WE("N6_intento", 11) + .05, 10, 100, 320, 1.0)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_aplaude(T, t0, t1, k, lid):
    c = INT.copy(); ramon(c, T, 540, 1000, 1.25, "laugh"); mostrador(c); claps(c, T, 540, 760, t0); tag(c, "SIN HACER RUIDO", 540, 1560, (63, 127, 208), -3, 70); confetti(c, T, t0 + .2, 2.0)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_arroba(T, t0, t1, k, lid):
    c = INT.copy(); _escena_mr(c, T, lid, "neutral", "feliz", None)
    air(c, T, "@", 300, 330, 480, 480, WI("L7_casa", 5), WE("L7_casa", 7) + .1, 1e9, grosor=30)
    if T >= WI("L7_casa", 8): 
        u = ease(pr(T, WI("L7_casa", 8), WI("L7_casa", 8) + .4)); d = ImageDraw.Draw(c); d.text((540, 860), "@mateo.escribe", font=AN.hand(int(120 * (.7 + .3 * u))), fill=(255, 226, 120, 255), anchor="mm", stroke_width=6, stroke_fill=(29, 22, 48, 255))
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
_PERFIL = None
def sh_perfil(T, t0, t1, k, lid):
    global _PERFIL
    if _PERFIL is None: _PERFIL = Image.open(os.path.join(HERE, "..", "mateo30", "perfil_mateo_escribe_dic6.jpg")).convert("RGBA")
    c = INT.copy().filter(ImageFilter.GaussianBlur(20)); ov = Image.new("RGBA", (W, H), (0, 0, 0, 120)); c.alpha_composite(ov)
    p = _PERFIL; z = 1.55 + .05 * pr(T, t0, t1); vw, vh = 900 / z, 1300 / z; cx, cy = 300, 180
    box = (int(max(0, min(p.width - vw, cx - vw / 2))), int(max(0, min(p.height - vh, cy - vh / 2))))
    crop = p.crop((box[0], box[1], int(box[0] + vw), int(box[1] + vh))).resize((900, 1300), Image.LANCZOS); m = Image.new("L", (900, 1300), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 900, 1300), 50, fill=255)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((100, 330, 1000, 1630), 50, fill=(0, 0, 0, 120)); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20))); c.paste(crop, (90, 310), m)
    u = pr(T, t0 + .2, t0 + .5)
    if u > 0:
        x0 = 90 + (36 - box[0]) * z; y0 = 310 + (130 - box[1]) * z; x1 = 90 + (330 - box[0]) * z; y1 = 310 + (190 - box[1]) * z
        ImageDraw.Draw(c).rounded_rectangle((x0 - 14, y0 - 10, x1 + 14, y1 + 10), 26, outline=(255, 206, 96, 255), width=int(8 * u))
    return c
def sh_ramon_harina(T, t0, t1, k, lid):
    c = INT.copy(); ramon(c, T, 540, 980, 1.4, "smile"); mostrador(c); harina(c, T, 790, 1100, t0); tag(c, "HARINA EN EL DEDO", 540, 1560, (242, 183, 62), -3, 70); return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.1))
def sh_ven(T, t0, t1, k, lid):
    c = INT.copy().filter(ImageFilter.GaussianBlur(4)); ramon(c, T, 540, 1000, 1.25, "smile"); mostrador(c)
    a = WI("N8_ven", 15); col = (255, 255, 255)
    air(c, T, "V", 90, 330, 270, 460, WI("N8_ven", 11), WI("N8_ven", 13), 1e9, col, 34, False); air(c, T, "E", 400, 330, 230, 460, WI("N8_ven", 13), WI("N8_ven", 15), 1e9, col, 34, False); air(c, T, "N", 680, 330, 270, 460, WI("N8_ven", 15), WE("N8_ven", 17) + .1, 1e9, col, 34, False)
    if T >= WE("N8_ven", 17): tag(c, "PARA TI", 540, 1560, (232, 72, 59), -3, 90)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.06))
def sh_lapiz(T, t0, t1, k, lid):
    c = bg_plain((255, 233, 191), (248, 201, 134)); tag(c, "ANTES DEL LÁPIZ", 540, 560, (63, 127, 208), -3, 90); mateo(c, T, 540, 1470, .85, "concentra", lid); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_aire(T, t0, t1, k, lid):
    c = bg_plain((255, 233, 191), (248, 201, 134)); tag(c, "EN EL AIRE", 540, 460, (63, 127, 208), -3, 100); mateo(c, T, 540, 1470, .85, "feliz", lid)
    air(c, T, "A", 330, 600, 420, 500, WI("N9_truco", 7), WE("N9_truco", 9), 1e9, grosor=30); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
def sh_arena(T, t0, t1, k, lid):
    c = bg_plain((160, 210, 242), (244, 214, 150)); d = ImageDraw.Draw(c); d.rectangle((0, 700, W, H), fill=(240, 205, 140, 255)); d.ellipse((780, 330, 960, 510), fill=(255, 241, 181, 255)); tag(c, "EN LA ARENA", 540, 520, (242, 183, 62), -3, 100)
    air(c, T, "M", 230, 900, 620, 420, WI("N9_truco", 10), WE("N9_truco", 12) + .3, 1e9, (150, 100, 50), 30)
    spr(c, AN.mano_nino(), 600, 1000, .0001) if False else None; return cam(c, T, t0, t1, k, .5, .6, (1.0, 1.1))
def sh_espalda(T, t0, t1, k, lid):
    c = bg_plain((255, 233, 191), (248, 201, 134)); tag(c, "EN TU ESPALDA", 540, 460, (232, 72, 59), -3, 100); mateo(c, T, 540, 1480, .9, "timido", lid, talk_=False)
    air(c, T, "N", 360, 1000, 360, 420, WI("N9_truco", 13), WE("N9_truco", 16), 1e9, (255, 240, 200), 24); return cam(c, T, t0, t1, k, .5, .6, (1.0, 1.1))
def sh_cuerpo(T, t0, t1, k, lid):
    c = bg_plain((255, 233, 191), (248, 201, 134)); mateo(c, T, 540, 1480, .9, "concentra", lid)
    if T < WI("N9_truco", 22): tag(c, "EL CUERPO LA APRENDE", 540, 520, (63, 127, 208), -3, 80)
    else: tag(c, "LA MANO LA COPIA", 540, 520, (96, 196, 150), -3, 80)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_pan_mateo(T, t0, t1, k, lid):
    c = CAL.copy(); mateo(c, T, 540, 1300, 1.0, "feliz", lid); spr(c, AN.bolsa_pan(), 800, 1150, .8, 8 * math.sin(T * 3)); hearts(c, T, t0, t1 + .5, 540, 1500, 6, 800, 300); return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.1))
def sh_duo(T, t0, t1, k, lid):
    c = INT.copy(); ramon(c, T, 780, 1020, 1.1, "smile"); mostrador(c); mateo(c, T, 300, 1330, .8, "feliz", lid, talk_=False); hearts(c, T, t0, t1 + .5, 540, 1500, 7, 800, 400); return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.1))
def sh_pregunta(T, t0, t1, k, lid):
    c = CAL.copy(); mateo(c, T, 540, 1300, 1.0, "timido", lid, talk_=False); tag(c, "¿DÓNDE DIBUJA?", 540, 560, (63, 127, 208), -3, 90); return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.1))
def sh_loop(T, t0, t1, k, lid):
    c = CAL.copy(); mateo(c, T, 540, 1300, 1.0, "travieso", lid, talk_=False); tag(c, "SECRETO", 780, 1090, (232, 72, 59), -6, 100); return c
SPEC = {"L1_hook": [sh_hook, sh_hook2], "N2_panaderia": [sh_tarde, sh_espera, sh_ventana], "N3_aire": [sh_P, sh_AN, sh_pan], "N4_oreja": [sh_entras, sh_oreja, sh_nooye],
        "L5_montanitas": [sh_escribo, sh_M], "N6_intento": [sh_intento1, sh_intento2, sh_aplaude], "N8_ven": [sh_ramon_harina, sh_ven],
        "N9_truco": [sh_lapiz, sh_aire, sh_arena, sh_espalda, sh_cuerpo], "L10_pan": [sh_pan_mateo], "N11_share": [sh_duo, sh_pregunta, sh_loop]}
CUTS = {"L1_hook": lambda: [WI("L1_hook", 5) - .05], "N2_panaderia": lambda: [WI("N2_panaderia", 11) - .05, WI("N2_panaderia", 16) - .05],
        "N3_aire": lambda: [WI("N3_aire", 11) - .05, WI("N3_aire", 15) - .05], "N4_oreja": lambda: [WI("N4_oreja", 4) - .05, WI("N4_oreja", 13) - .05],
        "L5_montanitas": lambda: [WI("L5_montanitas", 8) - .05], "N6_intento": lambda: [WI("N6_intento", 9) - .05, WI("N6_intento", 13) - .05],
        "N8_ven": lambda: [WI("N8_ven", 9) - .05],
        "N9_truco": lambda: [WI("N9_truco", 7) - .05, WI("N9_truco", 10) - .05, WI("N9_truco", 13) - .05, WI("N9_truco", 17) - .05], "N11_share": lambda: [WI("N11_share", 10) - .05, TOTAL - 1.4]}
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
SHAKES += [(S("L1_hook") + .02, 7, .3), (WI("N4_oreja", 13), 8, .4), (WE("N6_intento", 11), 6, .3)]
PUNCH += [(S("L1_hook"), .05), (WI("N3_aire", 7), .04), (WI("L5_montanitas", 9), .05), (WI("N8_ven", 17), .06), (S("L10_pan"), .05)]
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
