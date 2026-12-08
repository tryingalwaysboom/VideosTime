"""Mini episodio «Las notas de Teo». Uso: python3 render_dn5.py still 3 12.5 | scenes | info"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_dn5"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dn5")
sys.path.insert(0, HERE)
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py")); R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter
import art as A
import art_c as C
import art_m2 as M
from art import font, F_ANTON, F_AND, F_BAL, W, H
TMP = os.path.join(HERE, "tmp_dn5"); os.makedirs(TMP, exist_ok=True); FPS = 30
ease, clamp, back = R.ease, R.clamp, R.back

# ---------------------------------------------------------------- tiempos
R.GAP.clear()
IDL = ["L1_hook","N2_zapatos","N3_papel","N4_madrugada","N5_papa","N6_manana","L7_campeon","N8_palabra","N9_truco","N10_share"]
BASE = {k: .2 for k in IDL}; BASE["L1_hook"] = .1
FLEXW = {k: 1.0 for k in IDL[1:]}
COLA = 1.3; LAST = "N10_share"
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

_FC = font(F_ANTON, 56); _CV = None
def _caveat(sz):
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(HERE, "..", "mateo-pov", "fonts", "Caveat.ttf"), sz)
def mano_m(c, tip_x, tip_y, s=1.0):
    h, T0 = _GRN; h2 = h.resize((max(1, int(h.width * s)), max(1, int(h.height * s))), Image.BILINEAR); c.alpha_composite(h2, (int(tip_x - T0[0] * s), int(tip_y - T0[1] * s)))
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
def polvo(c, T, tip):
    if tip is None: return
    rn = random.Random(int(T * 30)); d = ImageDraw.Draw(c, "RGBA")
    for i in range(5):
        a = rn.uniform(0, 6.28); r = rn.uniform(8, 46); d.ellipse((tip[0] + math.cos(a) * r - 3, tip[1] + math.sin(a) * r - 3, tip[0] + math.cos(a) * r + 3, tip[1] + math.sin(a) * r + 3), fill=(110, 110, 124, int(rn.uniform(70, 170))))
def _mkgrn():
    src = C._marta_src().replace("(246, 196, 60, 255)", "(63, 174, 74, 255)").replace("(255, 226, 120, 255)", "(130, 214, 140, 255)").replace("def _m(", "def _m3("); ns = dict(vars(A)); exec(src, ns); return ns["_m3"]("tiza")
_GRN = _mkgrn()
def _mkgoma():
    h, T0 = _GRN; big = Image.new("RGBA", (h.width + 120, h.height + 160), (0, 0, 0, 0)); big.alpha_composite(h, (60, 120)); d = ImageDraw.Draw(big)
    tx, ty = T0[0] + 60, T0[1] + 120; ux, uy = -.38, -.925; nx, ny = .925, -.38      # hacia fuera de la punta / normal
    def P(a, b): return (tx + ux * a + nx * b, ty + uy * a + ny * b)
    d.polygon([P(-4, -19), P(-4, 19), P(30, 21), P(30, -21)], fill=(196, 202, 214, 255)); d.polygon([P(30, -21), P(30, 21), P(96, 23), P(96, -23)], fill=(244, 150, 164, 255))
    d.polygon([P(30, -21), P(30, 21), P(38, 21), P(38, -21)], fill=(150, 158, 176, 255)); d.polygon([P(40, -17), P(40, -9), P(92, -11), P(92, -19)], fill=(255, 196, 206, 255))
    return big, (tx, ty)
_GM = _mkgoma()
def mano_goma(c, x, y, s=1.0):
    h, T0 = _GM; h2 = h.resize((max(1, int(h.width * s)), max(1, int(h.height * s))), Image.BILINEAR); c.alpha_composite(h2, (int(x - T0[0] * s), int(y - T0[1] * s)))

import art_n5 as AN
def tag(c, text, x, y, col=(232, 72, 59), rot=-6, size=60):
    f = font(F_ANTON, size); w = ImageDraw.Draw(c).textlength(text, font=f) + 60; im = Image.new("RGBA", (int(w), size + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 20, fill=col + (255,), outline=(29, 22, 48, 255), width=6); d.text((im.width / 2, im.height / 2 + 2), text, font=f, fill=(255, 255, 255, 255), anchor="mm")
    spr(c, im, x, y, 1.0, rot)
def top_bar(c, T):
    ov = Image.new("RGBA", (W, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); y0 = 150; rev = T >= WI("N5_papa", 22) - .05
    d.rounded_rectangle((70, y0, 1010, y0 + 108), 54, fill=(27, 29, 42, 242))
    d.rounded_rectangle((88, y0 - 14, 208, y0 + 124), 16, fill=(255, 252, 240, 255), outline=(29, 22, 48, 255), width=5); d.rounded_rectangle((88, y0 - 14, 208, y0 + 28), 16, fill=(74, 120, 208, 255)); d.rectangle((90, y0 + 14, 206, y0 + 28), fill=(74, 120, 208, 255))
    d.text((148, y0 + 12), "TEO", font=font(F_ANTON, 30), fill=(255, 255, 255, 255), anchor="mm"); d.text((148, y0 + 74), "5", font=font(F_ANTON, 78), fill=(29, 22, 48, 255), anchor="mm"); d.text((148, y0 + 112), "AÑOS", font=font(F_ANTON, 24), fill=(29, 22, 48, 255), anchor="mm")
    d.line((250, y0 + 22, 250, y0 + 86), fill=(120, 126, 150, 255), width=3)
    d.text((282, y0 + 54), "NOTAS ×21", font=font(F_ANTON, 52), fill=(255, 255, 255, 255), anchor="lm")
    if not rev: d.text((690, y0 + 54), "¿para quién?", font=AN.hand(46), fill=(255, 214, 84, 255), anchor="lm")
    else:
        u = pr(T, WI("N5_papa", 22) - .05, WI("N5_papa", 22) + .3); k = 1 + .15 * math.sin(u * 3.14); d.text((690, y0 + 54), "papá contesta", font=AN.hand(int(46 * k)), fill=(255, 214, 84, 255), anchor="lm")
    c.alpha_composite(ov, (0, 0))
EXPR = {"L1_hook": "hope", "N6_manana": "smile", "L7_campeon": "laugh", "N8_palabra": "smile", "N9_truco": "smile", "N10_share": "smile"}
def person(c, fn, T, cx, cy, s, expr, rot=0.0, talking=False, bob=True):
    mo = 0
    if talking: v = math.sin(T * 13) * (.6 + .4 * math.sin(T * 3.1)); mo = 2 if v > .45 else (1 if v > -.1 else 0)
    if expr not in ("smile", "laugh", "cry") and (T * 1.0) % 3.3 < .12: expr = "blink"
    spr(c, fn(expr, mo), cx, cy + (6 * math.sin(T * 3.4) if bob else 0), s * (1 + .012 * math.sin(T * 2.2)), rot + 1.0 * math.sin(T * 1.3))
def teo(c, T, cx, cy, s, expr=None, rot=0.0, lid=None):
    lid = lid or cur_line(T); ex = expr or EXPR.get(lid, "neutral"); person(c, AN.teo, T, cx, cy, s, ex, rot, WHO[lid] == "L" and talk(lid, T))
def papa(c, T, cx, cy, s, expr="neutral", rot=0.0): person(c, AN.papa, T, cx, cy, s, expr, rot, False)
BGD, BGN, BGM = AN.entrada(), AN.entrada_noche(), AN.entrada_mañana()
NOTA1 = lambda: AN.papel("Papá, hoy me\nporté bien.", 380, 300, 68)
NOTA2 = lambda: AN.papel("GRACIAS,\nCAMPEÓN.", 380, 300, 80, (29, 22, 48, 255), True)
def nota_escribe(prog):
    full = NOTA2(); blank = AN.papel("", 380, 300); m = Image.new("L", full.size, 0); d = ImageDraw.Draw(m); hh = full.height // 2
    d.rectangle((0, 0, int(full.width * min(1, prog * 2)), hh), fill=255); d.rectangle((0, hh, int(full.width * max(0, prog * 2 - 1)), full.height), fill=255)
    out = blank.copy(); out.paste(full, (0, 0), ImageChops.multiply(m, full.getchannel("A"))); return out
def pr(T, a, b): return clamp((T - a) / max(.05, b - a))
def bota_wig(c, T, cx, cy, s, t_end=None, amp=5, papeles=1, fase=0.0):
    k = 1.0
    if t_end is not None: k = min(1.0, max(0.0, (T - t_end) / .3)) if T < t_end else 0.0
    spr(c, AN.bota(papeles), cx, cy, s, 0);
# ---------------------------------------------------------------- planos
def sh_hook_bota(T, t0, t1, k, lid):
    c = BGD.copy(); spr(c, AN.bota(1), 540, 880, 1.45, 0); return c
def sh_teo_ruega(T, t0, t1, k, lid):
    c = BGD.copy(); spr(c, AN.bota(1), 760, 1380, .8, 0); teo(c, T, 400, 1010, 1.3, "hope", lid=lid); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_botas_puerta(T, t0, t1, k, lid):
    c = BGD.copy(); u = pr(T, t0, t1); spr(c, AN.bota(1), 540, 1380, 1.0, 0); spr(c, AN.bota(0), 250, 1420, .75, 0)
    a = WI("N2_zapatos", 12) - .05
    if T >= a:
        lift = 90 * ease(pr(T, a, a + .5)); c = BGD.copy(); spr(c, AN.bota(1), 540, 1380 - lift, 1.0, -6 * ease(pr(T, a, a + .5))); spr(c, AN.bota(0), 250, 1420, .75, 0)
    return cam(c, T, t0, t1, k, .5, .6, (1.0, 1.25))
def sh_cruje(T, t0, t1, k, lid):
    c = BGD.copy(); sh = 8 * math.sin(T * 60) * max(0, 1 - (T - t0) / .6); spr(c, AN.bota(1), 540 + sh, 1000, 1.5, 0); chispas(c, T, 540, 620, t0 + .05, 8, 60, 260, .9)
    d = ImageDraw.Draw(c)
    for i, x in enumerate((260, 820, 330)): d.text((x, 700 + 90 * i), "crac", font=AN.hand(90), fill=(255, 214, 84, 255), anchor="mm", stroke_width=6, stroke_fill=(29, 22, 48, 255)) if T - t0 > .15 * (i + 1) else None
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_nota_sale(T, t0, t1, k, lid):
    c = BGD.copy(); spr(c, AN.bota(0), 540, 1500, .9, 0); u = ease(pr(T, span(lid)[0], WI('N3_papel', 8) - .5)); y = 1200 - 360 * u; s = .45 + .75 * u
    spr(c, NOTA1(), 540, y, s, -5 * (1 - u) + 2 * math.sin(T * 3)); chispas(c, T, 540, 800, t0 + .2, 8, 100, 300, .9); return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.08))
_MPOS = [(random.Random(i).uniform(130, 950), random.Random(i + 40).uniform(560, 1500), random.Random(i + 80).randint(-35, 35)) for i in range(21)]
def sh_monton(T, t0, t1, k, lid):
    c = BGD.copy(); a = WI("N3_papel", 8) - .1; n = int(21 * ease(pr(T, a, WI("N3_papel", 16) + .1))) if T >= a else 1
    for i in range(max(1, n)): x, y, r = _MPOS[i]; spr(c, AN.papel("", 230, 180, rot=r), x, y, .8, 0)
    if T >= WI("N3_papel", 16) - .05: tag(c, "×21", 540, 520, (232, 72, 59), -5, 130)
    return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.1))
def sh_noche_reloj(T, t0, t1, k, lid):
    c = BGN.copy(); spr(c, AN.bota(1), 440, 1400, .95, 0); spr(c, AN.bota(0), 790, 1440, .8, 0); u = pr(T, t0, t1); spr(c, AN.reloj(), 540, 760, 1.3 + .05 * math.sin(T * 6), 4 * math.sin(T * 8) * (1 - u))
    if T >= WI("N4_madrugada", 3) - .05: tag(c, "5:00 AM", 540, 1040, (74, 120, 208), -3, 90)
    return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.12))
def sh_puerta(T, t0, t1, k, lid):
    c = BGN.copy(); spr(c, AN.bota(1), 440, 1400, .95, 0); spr(c, AN.bota(0), 790, 1440, .8, 0); d = ImageDraw.Draw(c)
    for i in range(3): ph = (T * .6 + i / 3) % 1.0; d.text((300 + 380 * ((i * .37) % 1), 1000 - 420 * ph), "shh", font=AN.hand(110 + int(40 * ph)), fill=(255, 226, 160, int(255 * (1 - ph))), anchor="mm", stroke_width=5, stroke_fill=(29, 22, 48, int(255 * (1 - ph))))
    return cam(c, T, t0, t1, k + 1, .5, .55, (1.05, 1.25))
def sh_papa_llega(T, t0, t1, k, lid):
    c = BGN.copy(); u = ease(pr(T, span(lid)[0], WI('N5_papa', 7) - .1)); papa(c, T, 1050 - 500 * u, 1000, 1.3, "neutral", rot=4 * math.sin(T * 5)); spr(c, AN.bota(1), 300, 1500, .8, 0); return cam(c, T, t0, t1, k, .55, .55, (1.0, 1.12))
def sh_sentado(T, t0, t1, k, lid):
    c = BGN.copy(); papa(c, T, 540, 1130, 1.3, "neutral"); spr(c, AN.bota(1), 260, 1560, .7, 0); spr(c, AN.bota(0), 820, 1580, .7, 0); return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.15))
def sh_lee(T, t0, t1, k, lid):
    c = BGN.copy(); papa(c, T, 540, 1050, 1.25, "hope"); spr(c, NOTA1(), 540, 1380, .75, -3 + 2 * math.sin(T * 2.5)); return cam(c, T, t0, t1, k, .5, .6, (1.0, 1.2))
def sh_sonrie(T, t0, t1, k, lid):
    c = BGN.copy(); papa(c, T, 540, 1030, 1.5, "smile"); hearts(c, T, t0, t1 + .5, 540, 1500, 6, 800, 300); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_escribe(T, t0, t1, k, lid):
    c = BGN.copy(); a = WI("N5_papa", 22) - .05; ph = pr(T, a, WE("N5_papa", 28)); spr(c, nota_escribe(ph), 540, 960, 1.9, -3)
    if 0 < ph < 1: chispas(c, T, 540, 760, a + .1, 6, 80, 260, 1.0)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_mete(T, t0, t1, k, lid):
    c = BGN.copy(); spr(c, AN.bota(0), 540, 1180, 1.4, 0); u = ease(pr(T, t0 + .1, t1 - .2)); spr(c, NOTA2(), 540, 520 + 560 * u, 1.0 - .55 * u, -8 * (1 - u))
    d = ImageDraw.Draw(c); d.arc((540 - 146, 1180 - 330 + 60, 540 + 146, 1180 - 330 + 140), 0, 180, fill=(29, 22, 48, 255), width=9)
    return cam(c, T, t0, t1, k, .5, .6, (1.0, 1.18))
def sh_manana(T, t0, t1, k, lid):
    c = BGM.copy(); u = ease(pr(T, span(lid)[0], span(lid)[1] - .4)); spr(c, AN.bota(1), 820, 1400, 1.0, 0); teo(c, T, 200 + 360 * u, 1000 - 60 * abs(math.sin(T * 9)), 1.2, "smile", lid=lid)
    return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.12))
def sh_salta(T, t0, t1, k, lid):
    c = BGM.copy(); y = 1000 - 100 * abs(math.sin(T * 6)); teo(c, T, 540, y, 1.25, "laugh", rot=4 * math.sin(T * 6), lid=lid); spr(c, NOTA2(), 760, 1480, .7, 10 * math.sin(T * 6)); confetti(c, T, t0 + .1, 2.4)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_nota_grande(T, t0, t1, k, lid):
    c = BGM.copy(); spr(c, NOTA2(), 540, 960, 2.0, -3 + 2 * math.sin(T * 2)); chispas(c, T, 540, 760, t0 + .05, 10, 100, 360, 1.0); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_nadie(T, t0, t1, k, lid):
    c = BGM.copy(); teo(c, T, 540, 1060, 1.2, "smile", lid=lid); spr(c, NOTA2(), 540, 1500, .65, -3); hearts(c, T, t0 + .3, t1 + .5, 540, 1500, 5, 600, 260); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_papa_foto(T, t0, t1, k, lid):
    c = BGN.copy(); papa(c, T, 540, 1030, 1.4, "smile"); hearts(c, T, t0, t1 + .5, 540, 1500, 7, 800, 400); tag(c, "PAPÁ", 540, 560, (242, 138, 30), -4, 90); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def _lugar(c, x, y, nombre, t_on, T):
    u = ease(pr(T, t_on, t_on + .35)); s = .6 + .4 * u
    im = Image.new("RGBA", (360, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((10, 10, 350, 410), 30, fill=(255, 252, 240, 255), outline=(29, 22, 48, 255), width=7); d.text((180, 360), nombre, font=font(F_ANTON, 46), fill=(29, 22, 48, 255), anchor="mm")
    if nombre == "ZAPATO": im.alpha_composite(AN.bota(1).resize((250, 280)), (55, 40))
    elif nombre == "ALMOHADA": d.rounded_rectangle((50, 120, 310, 280), 40, fill=(170, 200, 244, 255), outline=(29, 22, 48, 255), width=7); im.alpha_composite(AN.papel("", 120, 90).resize((110, 90)), (125, 150))
    else: d.rounded_rectangle((70, 70, 290, 300), 50, fill=(224, 82, 74, 255), outline=(29, 22, 48, 255), width=7); d.rounded_rectangle((110, 190, 250, 270), 18, fill=(196, 60, 54, 255), outline=(29, 22, 48, 255), width=6); im.alpha_composite(AN.papel("", 120, 90).resize((100, 80)), (130, 214))
    spr(c, im, x, y, s * .9, 0, u)
def sh_lugares(T, t0, t1, k, lid):
    c = bg_plain((20, 26, 56), (44, 54, 100)); tag(c, "EL TRUCO", 540, 480, (242, 183, 62), -3, 80)
    for i, nm in enumerate(("ZAPATO", "ALMOHADA", "MOCHILA")): _lugar(c, 200 + i * 340, 1000, nm, span(lid)[0] + .4 + i * .8, T)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def bg_plain(a, b):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    for y in range(0, H, 8): t = y / H; d.rectangle((0, y, W, y + 8), fill=tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,))
    return im
def sh_frases(T, t0, t1, k, lid):
    c = bg_plain((20, 26, 56), (44, 54, 100)); items = [("1 FRASE", WI("N9_truco", 12), (255, 214, 84), -3), ("CADA DÍA", WI("N9_truco", 15), (130, 214, 140), 2), ("MISMO SITIO", WI("N9_truco", 19), (82, 160, 230), -2)]
    for i, (t, a, col, rot) in enumerate(items):
        if T >= a - .05: tag(c, t, 540, 640 + i * 250, col, rot, 120)
    spr(c, AN.bota(1), 540, 1620, .55, 0); return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.08))
def sh_teo_smile(T, t0, t1, k, lid):
    c = BGM.copy(); teo(c, T, 540, 1030, 1.4, "smile", lid=lid); hearts(c, T, t0, t1 + .5, 540, 1500, 6, 800, 300); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_duo(T, t0, t1, k, lid):
    c = BGN.copy(); papa(c, T, 760, 1060, 1.2, "smile"); spr(c, AN.bota(1), 280, 1420, .85, 0); hearts(c, T, t0, t1 + .5, 540, 1500, 7, 800, 400); return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.1))
def sh_loop(T, t0, t1, k, lid):
    c = BGD.copy(); spr(c, AN.bota(1), 540, 880, 1.45, 0); return c
SPEC = {"L1_hook": [sh_hook_bota, sh_teo_ruega],
        "N2_zapatos": [sh_botas_puerta, sh_cruje],
        "N3_papel": [sh_nota_sale, sh_monton],
        "N4_madrugada": [sh_noche_reloj, sh_puerta],
        "N5_papa": [sh_papa_llega, sh_sentado, sh_lee, sh_sonrie, sh_escribe, sh_mete],
        "N6_manana": [sh_manana],
        "L7_campeon": [sh_salta, sh_nota_grande],
        "N8_palabra": [sh_nadie, sh_papa_foto],
        "N9_truco": [sh_lugares, sh_frases, sh_teo_smile],
        "N10_share": [sh_duo, sh_loop]}
CUTS = {"L1_hook": lambda: [WI("L1_hook", 4) - .05], "N2_zapatos": lambda: [WI("N2_zapatos", 14) - .05],
        "N3_papel": lambda: [WI("N3_papel", 8) - .05], "N4_madrugada": lambda: [WI("N4_madrugada", 3) - .05],
        "N5_papa": lambda: [WI("N5_papa", 7) - .05, WI("N5_papa", 13) - .05, WI("N5_papa", 21) - .05, WI("N5_papa", 22) - .05, WI("N5_papa", 29) - .05],
        "L7_campeon": lambda: [WI("L7_campeon", 3) - .05], "N8_palabra": lambda: [WI("N8_palabra", 5) - .05],
        "N9_truco": lambda: [WI("N9_truco", 12) - .05, WI("N9_truco", 21) - .05], "N10_share": lambda: [WI("N10_share", 6) - .05]}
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
SHAKES += [(S("L1_hook") + .02, 7, .3), (WI("N2_zapatos", 14), 9, .4), (S("L7_campeon") + .02, 6, .3)]
PUNCH += [(S("L1_hook"), .05), (WI("N3_papel", 16), .06), (S("L7_campeon"), .06), (WI("N9_truco", 15), .05)]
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
