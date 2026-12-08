"""Mini episodio «El número en la mano» (Leo). Uso: python3 render_dn3.py still 3 12.5 | scenes | info"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_dn3"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dn3")
sys.path.insert(0, HERE)
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py")); R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter
import art as A
import art_c as C
import art_m2 as M
from art import font, F_ANTON, F_AND, F_BAL, W, H
TMP = os.path.join(HERE, "tmp_dn3"); os.makedirs(TMP, exist_ok=True); FPS = 30
ease, clamp, back = R.ease, R.clamp, R.back

# ---------------------------------------------------------------- tiempos
R.GAP.clear()
IDL = ["N1_hook","N2_mano","L3_borra","N4_noche","N4b_sonrie","N5_cuelgas","L6_carmen","N7_vecina","N8_numero","L9_puedo","N10_concl","N11_share"]
BASE = {k: .2 for k in IDL}; BASE["N1_hook"] = .1
FLEXW = {"N2_mano": .3, "L3_borra": .6, "N4_noche": .4, "N4b_sonrie": .4, "N5_cuelgas": .5, "L6_carmen": .6, "N7_vecina": .8, "N8_numero": .5, "L9_puedo": .5, "N10_concl": .9, "N11_share": .3}
COLA = 1.3; LAST = "N11_share"
R.GAP.update(BASE); _tl, _ = R.timeline(); _fin = _tl[LAST][1] - .1 + COLA
OBJ = round(_fin + .05, 1); _extra = (OBJ - COLA) - (_tl[LAST][1] - .1)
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

import art_n3 as AN
def top_bar(c, T):
    ov = Image.new("RGBA", (W, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); y0 = 150; rev = T >= WI("N7_vecina", 1) - .05
    d.rounded_rectangle((70, y0, 1010, y0 + 108), 54, fill=(27, 29, 42, 242))
    d.rounded_rectangle((88, y0 - 14, 208, y0 + 124), 16, fill=(255, 252, 240, 255), outline=(29, 22, 48, 255), width=5); d.rounded_rectangle((88, y0 - 14, 208, y0 + 28), 16, fill=(79, 184, 106, 255)); d.rectangle((90, y0 + 14, 206, y0 + 28), fill=(79, 184, 106, 255))
    d.text((148, y0 + 12), "LEO", font=font(F_ANTON, 30), fill=(255, 255, 255, 255), anchor="mm"); d.text((148, y0 + 74), "6", font=font(F_ANTON, 78), fill=(29, 22, 48, 255), anchor="mm"); d.text((148, y0 + 112), "AÑOS", font=font(F_ANTON, 24), fill=(29, 22, 48, 255), anchor="mm")
    d.line((250, y0 + 22, 250, y0 + 86), fill=(120, 126, 150, 255), width=3)
    if not rev:
        d.text((282, y0 + 54), "612 345 678", font=font(F_ANTON, 52), fill=(255, 255, 255, 255), anchor="lm"); d.text((700, y0 + 54), "¿de quién es?", font=_caveat(44), fill=(255, 214, 84, 255), anchor="lm")
    else:
        u = pr(T, WI("N7_vecina", 1) - .05, WI("N7_vecina", 1) + .3); k = 1 + .15 * math.sin(u * 3.14)
        d.text((282, y0 + 54), "612 345 678", font=font(F_ANTON, 52), fill=(255, 255, 255, 255), anchor="lm"); d.text((700, y0 + 54), "doña Carmen", font=_caveat(int(46 * k)), fill=(255, 214, 84, 255), anchor="lm")
    c.alpha_composite(ov, (0, 0))
EXPR = {"L3_borra": "hope", "L6_carmen": "smile", "L9_puedo": "hope"}
def leo(c, T, cx, cy, s, expr=None, rot=0.0, lid=None):
    lid = lid or cur_line(T); ex = expr or EXPR.get(lid, "neutral"); mo = 0
    if WHO[lid] == "L" and talk(lid, T):
        v = math.sin(T * 13) * (.6 + .4 * math.sin(T * 3.1)); mo = 2 if v > .45 else (1 if v > -.1 else 0)
    if ex not in ("smile", "laugh", "cry") and (T * 1.0) % 3.3 < .12: ex = "blink"
    s *= 1 + .012 * math.sin(T * 2.2); y = cy + 6 * math.sin(T * 3.4); spr(c, AN.leo(ex, mo), cx, y, s, rot + 1.0 * math.sin(T * 1.3)); return ex, y, s
def place_hand(c, wx, wy, hs, rot, prog=1.0, tip_out=None):
    th = math.radians(rot); dx, dy = -4 * hs, 250 * hs; ox, oy = dx * math.cos(th) + dy * math.sin(th), -dx * math.sin(th) + dy * math.cos(th)
    spr(c, AN.mano(prog, tip_out), wx - ox, wy - oy, hs, rot)
def sleeve(c, p, q, w):
    d = ImageDraw.Draw(c); d.line((p, q), fill=(29, 22, 48, 255), width=int(w + 18)); d.line((p, q), fill=(79, 184, 106, 255), width=int(w))
    for r_, col in ((w / 2 + 9, (29, 22, 48, 255)), (w / 2, (79, 184, 106, 255))): d.ellipse((q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_), fill=col)
def leo_arm(c, cx, cy, s, raise_=1.0, prog=1.0, side=1):
    sx, sy = cx + 250 * s * side, cy + 280 * s; wx, wy = cx + (300 + 40 * raise_) * s * side, cy + (330 - 400 * raise_) * s
    sleeve(c, (sx, sy), (wx, wy), 110 * s); place_hand(c, wx, wy - 10 * s, .55 * s, -8 * side, prog)
def bg_plain(a, b):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    for y in range(0, H, 8): t = y / H; d.rectangle((0, y, W, y + 8), fill=tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,))
    return im
BGM = bg_plain((255, 236, 200), (248, 206, 160)); BGDARK = bg_plain((20, 26, 56), (44, 54, 100))
BGF, BGFN, BGB, BGS, BGSD, BGC = AN.fachada(), AN.fachada(True), AN.bano(), AN.salon_noche(), AN.salon_dia(), AN.comedor_carmen()
def tag(c, text, x, y, col=(232, 72, 59), rot=-6, size=60):
    f = font(F_ANTON, size); w = ImageDraw.Draw(c).textlength(text, font=f) + 60; im = Image.new("RGBA", (int(w), size + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 20, fill=col + (255,), outline=(29, 22, 48, 255), width=6); d.text((im.width / 2, im.height / 2 + 2), text, font=f, fill=(255, 255, 255, 255), anchor="mm")
    spr(c, im, x, y, 1.0, rot)
def sh_mano(label=None, z=(1.0, 1.15), s=2.3, bg=None, q=False, glow=False):
    def f(T, t0, t1, k, lid):
        c = (bg or BGM).copy(); u = (T - t0) / max(.1, t1 - t0); sleeve(c, (560, 2100), (540, 1370), 400); place_hand(c, 540, 1390, s, 4 * math.sin(T * 1.3))
        if label: tag(c, label, 300, 560, rot=-7)
        if q:
            d = ImageDraw.Draw(c)
            for i in range(4): ph = (T * .6 + i / 4) % 1.0; d.text((200 + 680 * ((i * .37) % 1), 1250 - 700 * ph), "?", font=font(F_ANTON, int(90 + 60 * ph)), fill=(255, 214, 84, int(255 * (1 - ph))), anchor="mm", stroke_width=6, stroke_fill=(29, 22, 48, int(255 * (1 - ph))))
        if glow: chispas(c, T, 540, 1000, t0 + .1, 8, 120, 380, 1.0)
        return cam(c, T, t0, t1, k, .5, .6, z)
    return f
def sh_leo_cole(T, t0, t1, k, lid):
    c = BGF.copy(); u = (T - t0) / max(.1, t1 - t0); ex, y, ss = leo(c, T, 540, 980, 1.2, "neutral", rot=2, lid=lid); leo_arm(c, 540, y, ss, ease(pr(T, t0, t0 + .5)), 1.0)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.15))
def panel_num(c, txt, x, y, w, col, lab):
    d = ImageDraw.Draw(c); d.rounded_rectangle((x - w // 2, y - 150, x + w // 2, y + 150), 36, fill=col + (255,), outline=(29, 22, 48, 255), width=8)
    d.text((x, y - 90), lab, font=font(F_ANTON, 56), fill=(255, 255, 255, 255), anchor="mm"); d.text((x, y + 40), txt, font=font(F_ANTON, 96), fill=(255, 255, 255, 255), anchor="mm")
def sh_compara(T, t0, t1, k, lid):
    c = BGDARK.copy(); u = pr(T, t0, t0 + .5)
    panel_num(c, "655 112 233", 540, 640 - 40 * (1 - ease(u)), 820, (70, 130, 220), "TU NÚMERO"); panel_num(c, "612 345 678", 540, 1060 + 40 * (1 - ease(u)), 820, (232, 72, 59), "SU MANO")
    d = ImageDraw.Draw(c); a = pr(T, t0 + .5, t0 + .9); kk = (.6 + .4 * back(a)) if a > 0 else 0
    if kk: hw = 95 * kk; [d.line((540 - hw, 850 + o, 540 + hw, 850 + o), fill=(255, 214, 84, 255), width=int(26 * kk)) for o in (-24 * kk, 24 * kk)]; d.line((540 + 50 * kk, 850 - 90 * kk, 540 - 50 * kk, 850 + 90 * kk), fill=(232, 72, 59, 255), width=int(24 * kk))
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_bano(T, t0, t1, k, lid):
    c = BGB.copy(); u = (T - t0) / max(.1, t1 - t0); d = ImageDraw.Draw(c, "RGBA")
    for i in range(7): ph = (T * 2.2 + i / 7) % 1.0; d.ellipse((530 - 8, 880 + 300 * ph, 530 + 8, 880 + 300 * ph + 26), fill=(120, 190, 240, int(220 * (1 - ph * .6))))
    ex, y, ss = leo(c, T, 440, 1060, 1.25, None, rot=-3 + 6 * math.sin(T * 5), lid=lid); leo_arm(c, 440, y, ss, 1.0 - .25 * math.sin(T * 5) ** 2, 1.0, side=1)
    return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.12))
def sh_dos_manos(T, t0, t1, k, lid):
    c = BGM.copy(); sleeve(c, (300, 1900), (320, 1540), 200); sleeve(c, (780, 1900), (760, 1540), 200); place_hand(c, 320, 1570, 1.0, 6); place_hand(c, 760, 1570, 1.0, -6)
    tag(c, "DÍA 1", 300, 520, rot=-6); tag(c, "DÍA 2", 780, 520, (70, 130, 220), 6); d = ImageDraw.Draw(c)
    d.text((540, 1020), "=", font=font(F_ANTON, int(200 * (1 + .08 * math.sin(T * 6)))), fill=(255, 255, 255, 255), anchor="mm", stroke_width=12, stroke_fill=(29, 22, 48, 255))
    return cam(c, T, t0, t1, k, .5, .6, (1.0, 1.1))
def sh_salon(T, t0, t1, k, lid):
    c = BGS.copy(); u = (T - t0) / max(.1, t1 - t0); d = ImageDraw.Draw(c, "RGBA"); spr(c, AN.movil("marcar", 0), 760, 1160, .45, -8)
    ov = Image.new("RGBA", (W, H), (255, 217, 138, int(40 + 20 * math.sin(T * 2)))); c.alpha_composite(ov)
    return cam(c, T, t0, t1, k, .55, .62, (1.0, 1.25))
def sh_marcar(T, t0, t1, k, lid):
    c = BGS.copy(); dg = int(clamp((T - (WI("N4_noche", 4) - .1)) / max(.1, WE("N4_noche", 6) - WI("N4_noche", 4) + .1)) * 9 + .001)
    spr(c, AN.movil("marcar", dg), 540, 960, 1.35, -3); return cam(c, T, t0, t1, k, .5, .45, (1.0, 1.2))
def sh_llamada(power=1.0):
    def f(T, t0, t1, k, lid):
        c = BGS.copy(); c.alpha_composite(Image.new("RGBA", (W, H), (10, 8, 30, 90))); u = (T - t0) / max(.1, t1 - t0)
        spr(c, AN.movil("llamada", 0, T, "Llamando…", ring=1.0), 540, 960, 1.35 + .1 * u, 0); d = ImageDraw.Draw(c, "RGBA")
        if T > WI("N4_noche", 7):
            for i in range(4): ph = (T * 1.2 + i / 4) % 1.0; rr = 190 + 200 * ph; d.ellipse((540 - rr, 730 - rr, 540 + rr, 730 + rr), outline=(255, 214, 84, int(170 * (1 - ph))), width=7)
        return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
    return f
def sh_oyes(z):
    def f(T, t0, t1, k, lid):
        c = BGS.copy(); c.alpha_composite(Image.new("RGBA", (W, H), (10, 8, 30, 90))); u = (T - t0) / max(.1, t1 - t0)
        spr(c, AN.movil("llamada", 0, T, "En llamada", ring=0), 540, 980, 1.3 * z + .08 * u, 0); d = ImageDraw.Draw(c, "RGBA")
        for i in range(3): ph = (T * .8 + i / 3) % 1.0; rr = 90 + 120 * ph; d.ellipse((534 - rr, 745 - rr, 534 + rr, 745 + rr), outline=(255, 214, 84, int(170 * (1 - ph))), width=6)
        return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
    return f
def sh_corazon(T, t0, t1, k, lid):
    c = BGDARK.copy(); spr(c, AN.movil("llamada", 0, T, "Llamada terminada", ring=0), 760, 1250, .8, 12); d = ImageDraw.Draw(c, "RGBA")
    p = 1 + .18 * max(0, math.sin(T * 9)) ** 3; hx, hy, hs = 380, 900, 260 * p
    pts = [(hx + hs * .5 * math.sin(t) ** 3, hy - hs * .5 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16 * 1.0) for t in [j / 40 * 2 * math.pi for j in range(41)]]
    d.polygon(pts, fill=(236, 70, 100, 255), outline=(29, 22, 48, 255)); d.line(pts + [pts[0]], fill=(29, 22, 48, 255), width=9)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.15))
def sh_leo_telefono(T, t0, t1, k, lid):
    c = BGSD.copy(); u = (T - t0) / max(.1, t1 - t0); ex, y, ss = leo(c, T, 540, 980, 1.25 + .1 * u, "smile", rot=-2, lid=lid)
    d = ImageDraw.Draw(c); rx, ry = 540 + 255 * ss / 1.0 * .0 + 210 * ss, y - 20 * ss
    d.rounded_rectangle((rx - 34, ry - 120, rx + 34, ry + 120), 30, fill=(245, 240, 228, 255), outline=(29, 22, 48, 255), width=8); d.ellipse((rx - 16, ry - 100, rx + 16, ry - 70), fill=(232, 72, 59, 255))
    place_hand(c, rx + 6, ry + 120, .5, 0, 1.0)
    for i in range(3): ph = (T * 1.1 + i / 3) % 1.0; d.arc((rx + 60 + 60 * ph, ry - 80 - 20 * ph, rx + 160 + 60 * ph, ry + 80 + 20 * ph), -50, 50, fill=(255, 214, 84, int(230 * (1 - ph))), width=8)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_fachada(T, t0, t1, k, lid):
    c = BGF.copy(); u = ease((T - t0) / max(.1, t1 - t0)); d = ImageDraw.Draw(c, "RGBA"); cx, cy = 535, 1050 - 300 * 0
    ring = 90 + 20 * math.sin(T * 6); d.rounded_rectangle((200 + 250 - 15, 400 + 224 - 15, 200 + 250 + 185, 400 + 224 + 165), 18, outline=(255, 214, 84, 255), width=10)
    tag(c, "4º", 540, 700, (232, 72, 59), -4, 60)
    return camf(c, 540, 1200 - 600 * u, 1.0 + .5 * u, 540, 900)
def sh_carmen(expr, z=(1.15, 1.35), phone=True, hearts_=False):
    def f(T, t0, t1, k, lid):
        c = BGC.copy(); u = (T - t0) / max(.1, t1 - t0); ex, y, ss = (lambda: (expr, 980, 1.25))(); sc = 1.25 * (z[0] + (z[1] - z[0]) * u) / 1.2
        spr(c, AN.carmen(expr, 0), 540, 980 + 6 * math.sin(T * 3.4), sc, 1.0 * math.sin(T * 1.3))
        if phone: spr(c, AN.telefono_fijo(), 880, 1100, .5, 0)
        if hearts_: hearts(c, T, t0 + .1, t1 + .6, 540, 1500, 6, 800, 300)
        return cam(c, T, t0, t1, k + 1, .5, .5, (1.0, 1.08))
    return f
def _cuaderno(prog=1.0):
    im = Image.new("RGBA", (860, 1100), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, 852, 1092), 20, fill=(255, 253, 244, 255), outline=(29, 22, 48, 255), width=8)
    for y in range(120, 1060, 90): d.line((24, y, 836, y), fill=(176, 208, 236, 255), width=3)
    d.line((90, 20, 90, 1080), fill=(236, 150, 150, 255), width=4); f = _caveat(120); rn = random.Random(4)
    for i, ch in enumerate("1234567890"):
        r, cc = divmod(i, 5)
        if i / 10 <= prog: d.text((200 + cc * 120 + rn.randint(-8, 8), 190 + r * 270 + rn.randint(-10, 10)), ch, font=f, fill=(38, 70, 170, 255), anchor="mm", stroke_width=3, stroke_fill=(38, 70, 170, 255))
    d.text((430, 960), "¿mamá?", font=_caveat(90), fill=(232, 72, 59, 255), anchor="mm") if prog >= 1 else None
    return im
def sh_cuaderno(T, t0, t1, k, lid):
    c = M_wood().copy(); u = (T - t0) / max(.1, t1 - t0); spr(c, _cuaderno(pr(T, t0, t0 + 1.6)), 540, 960, .95, -3); return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.2))
def M_wood(): return M.madera()
def sh_escribe(T, t0, t1, k, lid):
    c = BGM.copy(); a = WI("N8_numero", 14) - .1; b = WE("N8_numero", 17); ph = pr(T, a, b); hs, wx, wy, rot = 2.0, 540, 1400, 4; sleeve(c, (560, 2100), (540, 1390), 330); tip = []
    place_hand(c, wx, wy, hs, rot, ph, tip)
    if tip and tip[0] is not None and 0 < ph < 1:
        th = math.radians(rot); dx, dy = -4 * hs, 250 * hs; ox, oy = dx * math.cos(th) + dy * math.sin(th), -dx * math.sin(th) + dy * math.cos(th); cx0, cy0 = wx - ox, wy - oy
        lx, ly = tip[0][0] / 2 - 210, tip[0][1] / 2 - 310; px, py = cx0 + (lx * math.cos(th) + ly * math.sin(th)) * hs, cy0 + (-lx * math.sin(th) + ly * math.cos(th)) * hs
        d = ImageDraw.Draw(c); d.line((px + 14, py - 14, px + 190, py - 330), fill=(29, 22, 48, 255), width=62); d.line((px + 14, py - 14, px + 190, py - 330), fill=(38, 70, 170, 255), width=44); d.polygon([(px - 10, py + 16), (px + 8, py - 12), (px + 36, py - 8)], fill=(38, 70, 170, 255))
    return cam(c, T, t0, t1, k, .5, .6, (1.0, 1.1))
def sh_leo_wave(expr, z=(1.15, 1.35), bg=None, hearts_=False, arm=False):
    def f(T, t0, t1, k, lid):
        c = (bg or BGSD).copy(); u = (T - t0) / max(.1, t1 - t0); sc = 1.25 * (z[0] + (z[1] - z[0]) * u) / 1.2
        ex, y, ss = leo(c, T, 540, 980, sc, expr, rot=3 if k % 2 else -3, lid=lid)
        if arm: leo_arm(c, 540, y, ss, ease(pr(T, t0, t0 + .4)), 1.0)
        if hearts_: hearts(c, T, t0 + .1, t1 + .6, 540, 1500, 6, 800, 300)
        return cam(c, T, t0, t1, k + 1, .5, .5, (1.0, 1.08))
    return f
def sh_hilo(T, t0, t1, k, lid):
    c = BGFN.copy(); u = (T - t0) / max(.1, t1 - t0); d = ImageDraw.Draw(c, "RGBA"); a, b = (285, 680), (535, 1040)
    for xy in (((200, 624, 370, 774)), ((450, 400 + 224 * 1 - 0, 620, 550 + 0))): pass
    ptsL = [(285 + 10, 1010), (285 + 10, 1010)]; x1, y1, x2, y2 = 285, 1010 - 112, 535, 584
    d.line((x1, y1, x2, y2), fill=(255, 214, 84, 230), width=8)
    for i in range(5): ph = (T * .8 + i / 5) % 1.0; px, py = x1 + (x2 - x1) * ph, y1 + (y2 - y1) * ph; d.ellipse((px - 14, py - 14, px + 14, py + 14), fill=(255, 120, 150, 255))
    hearts(c, T, t0, t1 + .6, 535, 600, 7, 420, 120)
    return camf(c, 540, 1000 - 250 * u, 1.05 + .3 * u, 540, 900)
def sh_contactos(T, t0, t1, k, lid):
    c = BGDARK.copy(); u = (T - t0) / max(.1, t1 - t0); names = ["Abuela", "Tío Pepe", "Doña Carmen", "Marta (cole)", "Papá", "Vecina 2º", "Tía Lola"]
    spr(c, AN.movil_base(), 540, 1000, 1.45, 0); d = ImageDraw.Draw(c, "RGBA"); f = font(F_ANTON, 58)
    for i, n in enumerate(names):
        y = 1000 + (i - 2) * 110 + 130 * (1 - clamp(u * 1.2)); hi = abs(y - 1000) < 55
        if 560 < y < 1440: d.rounded_rectangle((330, y - 44, 750, y + 44), 22, fill=(255, 214, 84, 230) if hi else (60, 68, 100, 230)); d.text((540, y), n, font=f, fill=(29, 22, 48, 255) if hi else (235, 240, 255, 255), anchor="mm")
    hearts(c, T, t0 + .2, t1 + .5, 540, 1300, 5, 500, 200)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.08))
SPEC = {"N1_hook": [sh_mano(None, (1.0, 1.15), glow=True), sh_leo_cole, sh_compara],
        "N2_mano": [sh_mano("DÍA 2", (1.05, 1.2), s=1.5), sh_dos_manos, sh_bano],
        "L3_borra": [sh_bano],
        "N4_noche": [sh_salon, sh_marcar, sh_llamada(), sh_llamada()],
        "N4b_sonrie": [sh_oyes(1.0), sh_oyes(1.25), sh_mano(None, (1.0, 1.15), bg=BGDARK, q=True)],
        "N5_cuelgas": [sh_corazon, sh_mano(None, (1.0, 1.15), bg=BGDARK, q=True)],
        "L6_carmen": [sh_leo_telefono],
        "N7_vecina": [sh_fachada, sh_carmen("neutral", (1.1, 1.3)), sh_carmen("neutral", (1.3, 1.5))],
        "N8_numero": [sh_cuaderno, sh_escribe],
        "L9_puedo": [sh_leo_wave("hope", (1.25, 1.5), arm=True), sh_carmen("smile", (1.15, 1.35), hearts_=True)],
        "N10_concl": [sh_leo_wave("smile", (1.15, 1.3), hearts_=True), sh_hilo],
        "N11_share": [sh_carmen("smile", (1.1, 1.3), hearts_=True), sh_contactos, sh_leo_wave("smile", (1.2, 1.4), hearts_=True, arm=True)]}
CUTS = {"N1_hook": lambda: [WI("N1_hook", 8) - .05, WI("N1_hook", 17) - .05], "N2_mano": lambda: [WI("N2_mano", 5) - .05, WI("N2_mano", 9) - .05],
        "N4_noche": lambda: [WI("N4_noche", 4) - .05, WI("N4_noche", 7) - .05, WI("N4_noche", 14) - .05], "N4b_sonrie": lambda: [WI("N4b_sonrie", 5) - .05, WI("N4b_sonrie", 10) - .05], "N5_cuelgas": lambda: [WI("N5_cuelgas", 6) - .05],
        "N7_vecina": lambda: [WI("N7_vecina", 3) - .05, WI("N7_vecina", 7) - .05], "N8_numero": lambda: [WI("N8_numero", 10) - .05],
        "L9_puedo": lambda: [WI("L9_puedo", 5) - .05], "N10_concl": lambda: [WI("N10_concl", 4) - .05], "N11_share": lambda: [WI("N11_share", 6) - .05, WI("N11_share", 11) - .05]}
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
SHAKES += [(S("N1_hook") + .02, 7, .3), (S("L3_borra") + .3, 8, .3), (WI("N5_cuelgas", 0) + .1, 8, .4)]
PUNCH += [(S("N1_hook"), .05), (S("L3_borra"), .06), (WI("N7_vecina", 1), .05), (WI("L9_puedo", 5), .05)]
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
