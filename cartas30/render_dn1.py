"""Mini episodio «La carta al cielo» — la A: un techo con un puente en medio. Uso: python3 render_dn1.py still 3 12.5 | scenes | info"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_dn1"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dn1")
sys.path.insert(0, HERE)
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py")); R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter
import art as A
import art_c as C
import art_m2 as M
from art import font, F_ANTON, F_AND, F_BAL, W, H
TMP = os.path.join(HERE, "tmp_dn1"); os.makedirs(TMP, exist_ok=True); FPS = 30
ease, clamp, back = R.ease, R.clamp, R.back

# ---------------------------------------------------------------- tiempos (entero de segundos >= 63; la cola final es el globo subiendo)
R.GAP.clear()
BASE = {k: .25 for k in ("N4_dice","E3_sola","N2_noche","N5_levanto","E6_despacito","N7_torcidas","E8_feo","N9_dejas","E10_firma","E11_vuelve","N12_concl","N13_share")}
BASE["N1_hook"] = .2
FLEXW = {"E3_sola": .8, "N5_levanto": .8, "E8_feo": .9, "N9_dejas": .9, "E10_firma": .6, "N12_concl": 1.0, "N13_share": .3}
COLA = 3.0; LAST = "N13_share"
R.GAP.update(BASE); _tl, _ = R.timeline(); _fin = _tl[LAST][1] - .1 + COLA
OBJ = float(max(63, math.ceil(_fin))); _extra = (OBJ - COLA) - (_tl[LAST][1] - .1)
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

import art_n1 as AN
def top_bar(c, T):
    ov = Image.new("RGBA", (W, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); y0 = 150
    d.rounded_rectangle((70, y0, 1010, y0 + 108), 54, fill=(27, 29, 42, 242))
    d.rounded_rectangle((88, y0 - 14, 208, y0 + 124), 16, fill=(255, 252, 240, 255), outline=(29, 22, 48, 255), width=5); d.rounded_rectangle((88, y0 - 14, 208, y0 + 28), 16, fill=(56, 185, 168, 255)); d.rectangle((90, y0 + 14, 206, y0 + 28), fill=(56, 185, 168, 255))
    d.text((148, y0 + 12), "NOA", font=font(F_ANTON, 30), fill=(255, 255, 255, 255), anchor="mm"); d.text((148, y0 + 74), "5", font=font(F_ANTON, 78), fill=(29, 22, 48, 255), anchor="mm"); d.text((148, y0 + 112), "AÑOS", font=font(F_ANTON, 24), fill=(29, 22, 48, 255), anchor="mm")
    for i, ch in enumerate("NOA"):
        x = 250 + i * 92; tf = WI("E10_firma", 1) + .05 + i * .16; p = clamp((T - tf) / .25); k = 1 + .25 * math.sin(p * 3.14) if 0 < p < 1 else 1
        col = _TILEC[i] if p > 0 else (52, 60, 80); half = 38 * k
        d.rounded_rectangle((x + 38 - half, y0 + 54 - half, x + 38 + half, y0 + 54 + half), 12, fill=col + (255,))
        d.text((x + 38, y0 + 56), ch, font=font(F_ANTON, int(52 * k)), fill=(255, 255, 255, 255) if p > 0 else (132, 140, 162, 255), anchor="mm")
    d.line((548, y0 + 22, 548, y0 + 86), fill=(120, 126, 150, 255), width=3)
    d.text((580, y0 + 36), "su nota", font=_caveat(40), fill=(255, 214, 84, 255), anchor="lm"); d.text((580, y0 + 78), "para papá", font=_caveat(40), fill=(255, 214, 84, 255), anchor="lm")
    c.alpha_composite(ov, (0, 0))
_TILEC = [(226, 72, 59), (246, 196, 60), (70, 170, 100)]
def banner(c, T): return

EXPR = {"E3_sola": "hope", "E6_despacito": "focus", "E8_feo": "sad", "E10_firma": "smile", "E11_vuelve": "smile"}
def noa(c, T, cx, cy, s, expr=None, rot=0.0, lid=None):
    lid = lid or cur_line(T); ex = expr or EXPR.get(lid, "neutral"); mo = 0
    if WHO[lid] == "L" and talk(lid, T):
        v = math.sin(T * 13) * (.6 + .4 * math.sin(T * 3.1)); mo = 2 if v > .45 else (1 if v > -.1 else 0)
    if ex not in ("smile", "laugh", "cry") and (T * 1.0) % 3.3 < .12: ex = "blink"
    s *= 1 + .012 * math.sin(T * 2.2); spr(c, AN.noa(ex, mo), cx, cy + 6 * math.sin(T * 3.4), s, rot + 1.0 * math.sin(T * 1.3)); return ex
BGC, BGA = AN.cocina(), AN.alba()
def wood(): return M.madera().copy()
_SH = {}
def put_nota(c, T, cx, cy, s, rot=-3.0, **kw):
    im = AN.nota(**kw)
    sh = Image.new("RGBA", im.size, (20, 10, 14, 0)); sh.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * .45)))
    spr(c, sh, cx + 16, cy + 22, s, rot); spr(c, im, cx, cy, s, rot)
def n2s(px, py, cx, cy, s, rot=-3.0):
    dx, dy = (px - AN.NW / 2) * s, (py - AN.NH / 2) * s; a = math.radians(rot)
    return cx + dx * math.cos(a) + dy * math.sin(a), cy - dx * math.sin(a) + dy * math.cos(a)
def _firma_p(T): return pr(T, WI("E10_firma", 1) - .05, WI("E10_firma", 1) + .55)
def _st_final(T): return dict(prog=1, fall=1, flip=1, firma=_firma_p(T) if T >= S("E10_firma") - .2 else 0, heart=pr(T, WE("E10_firma", 1) + .1, WE("E10_firma", 1) + .65) if T >= S("E10_firma") - .2 else 0)
def _st_dice(T):
    a = WI("N4_dice", 8) - .1; return dict(prog=1, fall=1, flip=1, circ_q=pr(T, a, a + .4))
def _st_torc(T):
    a, b = WI("N7_torcidas", 6) - .1, WI("N7_torcidas", 10) - .1; fade = 1 - pr(T, E("N7_torcidas") - .1, E("N7_torcidas") + .35)
    return dict(prog=1, fall=pr(T, WI("N7_torcidas", 7) - .1, WI("N7_torcidas", 7) + .45), flip=pr(T, WI("N7_torcidas", 11) - .1, WI("N7_torcidas", 11) + .45),
                circ_p=pr(T, a, a + .4) * fade, circ_q=pr(T, b, b + .4) * fade)
def sh_nota(st, z=(1.0, 1.15), focus=None, s=1.0, bg=None, extra=None, rot=-3.0, pos=(540, 860)):
    def f(T, t0, t1, k, lid):
        c = (bg() if bg else wood()); put_nota(c, T, pos[0], pos[1], s, rot, **st(T))
        if extra: extra(c, T, t0, t1)
        u = (T - t0) / max(.1, t1 - t0); z0, z1 = z if k % 2 == 0 else z[::-1]; zz = z0 + (z1 - z0) * u
        fx, fy = (n2s(*focus(), pos[0], pos[1], s, rot) if callable(focus) else (focus and n2s(*focus, pos[0], pos[1], s, rot)) or (540, 860))
        return camf(c, fx, fy, zz, 540, 840)
    return f
def sh_hook_mochila(T, t0, t1, k, lid):
    c = BGC.copy(); u = ease(pr(T, 0, .45)); rise = 190 * (1 - u) * .0
    put_nota(c, T, 540, 575 + 60 * (1 - u) + 6 * math.sin(T * 2.4), .66, -4 + 2 * math.sin(T * 1.8), prog=1, fall=1, flip=1)
    spr(c, AN.mochila(), 540, 1160, 1.0, 0); chispas(c, T, 540, 700, .05, 8, 60, 300, 1.2)
    return cam(c, T, t0, t1, k, .5, .45, (1.0, 1.22))
def sh_cocina_wide(T, t0, t1, k, lid):
    c = BGC.copy(); spr(c, AN.mochila(), 640, 1010, .72, 0); put_nota(c, T, 640, 690 + 5 * math.sin(T * 2), .38, -5, prog=1, fall=1, flip=1)
    spr(c, AN.reloj(3, 0, 120), 300, 1290, .9, 0)
    return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.3))
def sh_noche(T, t0, t1, k, lid):
    c = BGC.copy(); sp = AN.reloj(3, 0); u = (T - t0) / max(.1, t1 - t0); spr(c, sp, 540, 900, 1.25 + .12 * u, 4 * math.sin(T * 1.4))
    spr(c, AN.mochila(), 300, 1530, .62, -6)
    d = ImageDraw.Draw(c)
    for i, (x, y) in enumerate(((180, 380), (900, 330), (800, 560))): A.estrella(d, x, y, 14 + 6 * math.sin(T * 3 + i), (255, 236, 160, 255))
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_dormida(T, t0, t1, k, lid):
    c = BGA.copy(); u = (T - t0) / max(.1, t1 - t0); spr(c, AN.noa_dormida(), 420, 1180, 1.0 + .1 * u, 0)
    d = ImageDraw.Draw(c)
    for i in range(3):
        ph = (T * .7 + i / 3) % 1.0; d.text((640 + 80 * ph, 940 - 330 * ph), "Z", font=font(F_ANTON, int(70 + 70 * ph)), fill=(120, 140, 220, int(255 * (1 - ph))), anchor="mm", stroke_width=5, stroke_fill=(29, 22, 48, int(255 * (1 - ph))))
    return cam(c, T, t0, t1, k, .45, .6, (1.0, 1.2))
def sh_reloj6(T, t0, t1, k, lid):
    c = BGA.copy(); u = (T - t0) / max(.1, t1 - t0); sh = 7 * math.sin(T * 38) * (1 if u < .8 else .3); spr(c, AN.reloj(6, 0), 540 + sh, 900, 1.3 + .08 * u, 3 * math.sin(T * 30))
    d = ImageDraw.Draw(c)
    for sgn in (-1, 1):
        for j in range(3): a = (-.5 + j * .5) * sgn; d.line((540 + sgn * (400 + j * 14), 900 + j * 60 - 70, 540 + sgn * (470 + j * 14), 900 + j * 60 - 90), fill=(29, 22, 48, 255), width=10)
    return cam(c, T, t0, t1, k, .5, .52, (1.0, 1.12))
def _wr(T): a = WI("N5_levanto", 11) - .1; return pr(T, a, E("E6_despacito") + .7)
def sh_escribe(z=(1.0, 1.15)):
    def f(T, t0, t1, k, lid):
        c = BGA.copy(); NS = .82; cx, cy = 540, 1000; ph = _wr(T); tipl = []
        put_nota(c, T, cx, cy, NS, -2, prog=ph, fall=1, flip=1, tip_out=tipl) if False else None
        im_t = []
        _im = AN.nota(prog=ph, fall=1, flip=1, tip_out=im_t); sh = Image.new("RGBA", _im.size, (20, 10, 14, 0)); sh.putalpha(_im.getchannel("A").filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * .45)))
        spr(c, sh, cx + 16, cy + 22, NS, -2); spr(c, _im, cx, cy, NS, -2)
        noa(c, T, 540, 520, .8, "focus", rot=2 * math.sin(T * 1.1), lid=lid)
        tp = im_t[0]
        if tp is not None and 0 < ph < 1:
            sx, sy = n2s(tp[0], tp[1], cx, cy, NS, -2); mano_m(c, sx + 4 + 3 * math.sin(T * 9), sy + 6, .8); polvo(c, T, (sx, sy + 6))
        else:
            off = 1 - ease(pr(T, WI("N5_levanto", 11) - .5, WI("N5_levanto", 11) - .1)) if ph <= 0 else ease(pr(T, E("E6_despacito") + .7, E("E6_despacito") + 1.1))
            if off > 0: mano_m(c, 760 + 520 * off, 1150 + 400 * off, .8)
        u = (T - t0) / max(.1, t1 - t0); z0, z1 = z if k % 2 == 0 else z[::-1]
        return camf(c, 540, 820, z0 + (z1 - z0) * u, 540, 840)
    return f
def sh_noa(expr=None, z=(1.15, 1.35), s=1.2, pos=(540, 960), lag=False, bg=None, hearts_=None):
    def f(T, t0, t1, k, lid):
        c = (bg or BGA).copy(); u = (T - t0) / max(.1, t1 - t0); x = pos[0] + (50 * (u - .5) if k % 2 else -50 * (u - .5)); sc = s * (z[0] + (z[1] - z[0]) * u) / 1.2
        ex = noa(c, T, x, pos[1], sc, expr, rot=3 if k % 2 else -3, lid=lid)
        if lag or ex == "sad": tears(c, T, x, pos[1] - 250 * sc * .0 + 6 * math.sin(T * 3.4), sc, t0 + .05)
        if hearts_: hearts(c, T, t0 + .1, t1 + .6, 540, 1500, 6, 800, 300)
        return cam(c, T, t0, t1, k + 1, .5, .5, (1.0, 1.08))
    return f
def ex_goma(c, T, t0, t1):
    a, b = S("N9_dejas") - .05, WI("N9_dejas", 4) + .1; px, py = n2s(*(AN.GL[AN.I_P]["x"], AN.GL[AN.I_P]["y"]), 540, 860, 1.0, -3)
    u = ease(pr(T, a, a + .55)); out = ease(pr(T, WI("N9_dejas", 2), WI("N9_dejas", 3) + .3)); q = u * (1 - out)
    if q > 0: mano_goma(c, px + 40 + 460 * (1 - q), py + 20 + 520 * (1 - q), .95)
def ex_goma7(c, T, t0, t1):
    a, b = WI("N7_torcidas", 15) - .1, E("N7_torcidas") + .2; px, py = n2s(AN.GL[AN.I_P]["x"], AN.GL[AN.I_P]["y"], 540, 860, 1.0, -3)
    u = ease(pr(T, a, a + .5)); out = ease(pr(T, WI("N7_torcidas", 18) - .1, b)); q = u * (1 - out)
    if q > 0: mano_goma(c, px + 40 + 460 * (1 - q) + 8 * math.sin(T * 14) * q, py + 20 + 520 * (1 - q), .95)
def sh_doblar(T, t0, t1, k, lid):
    c = wood(); sheet = AN.nota(prog=1, fall=1, flip=1); pg = sheet; pw, ph = pg.size; half = ph // 2; top = pg.crop((0, 0, pw, half)); bot = pg.crop((0, half, pw, ph))
    u = clamp((T - t0 - .1) / max(.3, (t1 - t0) - .35)); th = ease(clamp(u * 1.25)) * math.pi; s_ = math.cos(th)
    comp = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); comp.alpha_composite(top, (0, 0))
    if s_ >= 0:
        bb = bot.resize((pw, max(1, int(half * s_)))); bb.alpha_composite(Image.new("RGBA", bb.size, (40, 30, 20, int(60 * (1 - s_))))); comp.alpha_composite(bb, (0, half))
    else:
        hh = max(1, int(half * -s_)); back_ = Image.new("RGBA", (pw, hh), (246, 242, 230, 255)); ImageDraw.Draw(back_).rectangle((0, 0, pw - 1, hh - 1), outline=(29, 22, 48, 255), width=6); comp.alpha_composite(back_, (0, half - hh))
    if th >= math.pi * .97: comp = comp.crop((0, 0, pw, half))
    d = ImageDraw.Draw(comp, "RGBA"); d.line((0, half - 1, pw, half - 1), fill=(120, 100, 80, 120), width=5)
    sc = .95 - .22 * ease(clamp(u * 1.25 - .15)); spr(c, comp, 540, 900 + 40 * u, sc, -3 + 5 * u); chispas(c, T, 540, 900, t0 + .8, 6, 100, 280, 1.0)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_cartera(T, t0, t1, k, lid):
    c = wood(); u = ease(pr(T, t0, t0 + 1.6)); spr(c, AN.cartera(), 540, 1000, 1.1, 0)
    fold = Image.new("RGBA", (440, 230), (246, 242, 230, 255)); d = ImageDraw.Draw(fold); d.rectangle((0, 0, 439, 229), outline=(29, 22, 48, 255), width=7); d.text((220, 118), "PAPÁ", font=font(F_ANTON, 100), fill=AN.INK, anchor="mm")
    spr(c, fold, 540, 520 + 400 * u, .8, -6 * (1 - u)); chispas(c, T, 540, 940, t0 + 1.4, 9, 120, 330, 1.2)
    if u > .98: hearts(c, T, t0 + 1.6, t1 + .5, 540, 1100, 6, 700, 240)
    return cam(c, T, t0, t1, k, .5, .52, (1.0, 1.16))
def sh_cartera_noche(T, t0, t1, k, lid):
    c = BGC.copy(); spr(c, AN.cartera(), 540, 960, 1.15, 0)
    fold = Image.new("RGBA", (440, 230), (246, 242, 230, 255)); d = ImageDraw.Draw(fold); d.rectangle((0, 0, 439, 229), outline=(29, 22, 48, 255), width=7); d.text((220, 118), "PAPÁ", font=font(F_ANTON, 100), fill=AN.INK, anchor="mm")
    spr(c, fold, 540, 800 + 6 * math.sin(T * 2.2), .8, -5)
    d = ImageDraw.Draw(c)
    for i, (x, y) in enumerate(((220, 420), (860, 380), (700, 640), (360, 700))): A.estrella(d, x, y, 16 + 7 * math.sin(T * 3 + i), (255, 236, 160, 255))
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.16))
def sh_final(T, t0, t1, k, lid):
    c = BGA.copy(); u = (T - t0) / max(.1, t1 - t0); spr(c, AN.mochila(), 540, 1010, 1.05, 0); put_nota(c, T, 540, 600 + 6 * math.sin(T * 2.2), .7, -3, **_st_final(T)); hearts(c, T, t0, t1 + 1, 540, 1000, 10, 900, 300)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.12))
def sh_nota_firma(T, t0, t1, k, lid):
    c = wood(); put_nota(c, T, 540, 860, 1.0, -3, **_st_final(T)); chispas(c, T, 780, 1060, WI("E10_firma", 1) + .3, 8, 60, 220, 1.0)
    u = (T - t0) / max(.1, t1 - t0); return camf(c, 700, 1000, 1.2 + .25 * u, 540, 900)

def _hn(i): return AN.GL[i]["x"], AN.GL[i]["y"]
SPEC = {"N1_hook": [sh_hook_mochila, sh_cocina_wide, sh_nota(_st_dice, (1.1, 1.3), pos=(540, 860))],
        "N4_dice": [sh_nota(_st_dice, (1.25, 1.45), focus=lambda: (AN.NW / 2, 300)), sh_nota(_st_dice, (1.6, 1.9), focus=lambda: _hn(AN.I_Q))],
        "E3_sola": [sh_noa("hope", (1.2, 1.4))],
        "N2_noche": [sh_noche, sh_dormida],
        "N5_levanto": [sh_reloj6, sh_escribe((1.0, 1.15))],
        "E6_despacito": [sh_escribe((1.2, 1.45))],
        "N7_torcidas": [sh_nota(_st_torc, (1.4, 1.6), focus=lambda: _hn(AN.I_P)), sh_nota(_st_torc, (1.6, 1.8), focus=lambda: _hn(AN.I_Q)), sh_nota(_st_torc, (1.1, 1.25), extra=ex_goma7)],
        "E8_feo": [sh_noa("sad", (1.3, 1.55), lag=True)],
        "N9_dejas": [sh_nota(lambda T: dict(prog=1, fall=1, flip=1), (1.2, 1.4), extra=ex_goma, focus=lambda: _hn(AN.I_P)), sh_doblar, sh_cartera],
        "E10_firma": [sh_nota_firma],
        "E11_vuelve": [sh_noa("smile", (1.2, 1.4), hearts_=True)],
        "N12_concl": [sh_cartera_noche, sh_nota(_st_final, (1.05, 1.0))],
        "N13_share": [sh_final, sh_cocina_wide, sh_final]}
CUTS = {"N7_torcidas": lambda: [WI("N7_torcidas", 9) - .05, WI("N7_torcidas", 15) - .05],
        "N4_dice": lambda: [WI("N4_dice", 7) - .05], "N9_dejas": lambda: [WI("N9_dejas", 5) - .05, WI("N9_dejas", 11) - .05],
        "N5_levanto": lambda: [WI("N5_levanto", 5) - .05], "N1_hook": lambda: [WI("N1_hook", 8) - .05, WI("N1_hook", 13) - .05],
        "N12_concl": lambda: [WI("N12_concl", 5) - .05], "N13_share": lambda: [WI("N13_share", 5) - .05, E("N13_share") - .05]}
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
SHAKES += [(WI("N7_torcidas", 7) + .3, 10, .35), (WI("N7_torcidas", 11) + .3, 7, .25), (WI("E8_feo", 2), 7, .3), (WI("N5_levanto", 4), 8, .4)]
PUNCH += [(S("N1_hook"), .05), (WI("N4_dice", 8), .05), (WI("N7_torcidas", 7) + .3, .05), (WI("E10_firma", 1) + .1, .05), (WI("N9_dejas", 11), .05)]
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
