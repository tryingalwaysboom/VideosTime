"""Mini episodio «La carta al cielo» — la A: un techo con un puente en medio. Uso: python3 render_dm1.py still 3 12.5 | scenes | info"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_dm1"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_dm1")
sys.path.insert(0, HERE)
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py")); R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter
import art as A
import art_c as C
import art_m1 as M
from art import font, F_ANTON, F_AND, F_BAL, W, H
TMP = os.path.join(HERE, "tmp_dm1"); os.makedirs(TMP, exist_ok=True); FPS = 30
ease, clamp, back = R.ease, R.clamp, R.back

# ---------------------------------------------------------------- tiempos (entero de segundos >= 63; la cola final es el globo subiendo)
R.GAP.clear()
BASE = {k: .25 for k in ("E1_cielo", "N2_lapiz", "E2_a", "E3_despacito", "N3_techo", "E4_cayo", "N4_mano", "E5_ya", "N5_caramelo", "E6_mando", "N6_concl", "N7_globo")}
BASE["E4_cayo"] = .15; BASE["N1_hook"] = .2; BASE.pop("E1_cielo")
FLEXW = {"N3_techo": 1.0, "N4_mano": 1.2, "E5_ya": .8, "N5_caramelo": 1.0, "E6_mando": 1.3, "N6_concl": 1.0, "N7_globo": 1.4}
COLA = 3.0; LAST = "N7_globo"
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
OLN = (70, 38, 22); YEL = (255, 214, 84)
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
    return bg.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + bw, y0 + bh)).convert("RGBA")
def spr(c, im, cx, cy, s=1.0, rot=0, alpha=1.0):
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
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
    if abs(dx) < .3 and abs(dy) < .3 and z < 1.002: return c
    return c.transform((W, H), Image.AFFINE, (1 / z, 0, W / 2 - W / (2 * z) - dx, 0, 1 / z, H / 2 - H / (2 * z) - dy), resample=Image.BILINEAR)
_vg = Image.new("L", (W, H), 0); ImageDraw.Draw(_vg).ellipse((-240, 60, W + 240, H - 60), fill=255); _vg = _vg.filter(ImageFilter.GaussianBlur(190))
VIGN = Image.new("RGBA", (W, H), (24, 10, 30, 0)); VIGN.putalpha(Image.eval(_vg, lambda v: 135 - v * 135 // 255))
def tears(c, T, cx, cy, s, t_on, strength=1.0):
    if T < t_on: return
    d = ImageDraw.Draw(c, "RGBA")
    for si, sx in enumerate((-96, 96)):
        for j in range(2):
            ph = ((T - t_on) * .9 + j * .5 + si * .22) % 1.0; x = cx + sx * s + (-4 if sx < 0 else 4) * s * ph; y0 = cy + (472 - 470 + 52) * s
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
    d = ImageDraw.Draw(c, "RGBA"); d.rounded_rectangle((x - 22 * s, y, x + 22 * s, y + 130 * s), 8, fill=(250, 240, 220, 255)); d.rectangle((x - 3, y - 14 * s, x + 3, y), fill=(60, 50, 50, 255))
    fl = 1 + .14 * math.sin(T * 17) + .08 * math.sin(T * 29); g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g); gd.ellipse((x - 150 * s, y - 190 * s, x + 150 * s, y + 110 * s), fill=(255, 190, 90, int(70 * fl))); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(26)))
    d = ImageDraw.Draw(c, "RGBA"); d.ellipse((x - 16 * s * fl, y - 66 * s * fl, x + 16 * s * fl, y - 8 * s), fill=(255, 150, 50, 255)); d.ellipse((x - 9 * s, y - 48 * s * fl, x + 9 * s, y - 10 * s), fill=(255, 236, 150, 255))

def banner(c, T):
    if T >= 4.7: return
    u = back(clamp(T / .22)) if T < .22 else 1.0; o = 1 - ease(clamp((T - 4.3) / .4))
    if o <= 0: return
    w_, h_ = 940, 230; im = Image.new("RGBA", (w_ + 40, h_ + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((22, 28, w_ + 20, h_ + 28), 30, fill=(0, 0, 0, 90)); d.rounded_rectangle((14, 14, w_ + 14, h_ + 14), 30, fill=(46, 22, 54, 238), outline=(255, 214, 120, 255), width=6)
    d.text((w_ // 2 + 14, 78), "SU ABUELA YA NO ESTÁ…", font=font(F_ANTON, 86), fill=(255, 255, 255, 255), anchor="mm")
    d.text((w_ // 2 + 14, 170), "y aun así, él le escribe una carta", font=font(F_AND, 48), fill=(255, 214, 120, 255), anchor="mm")
    im = im.resize((max(1, int(im.width * u)), max(1, int(im.height * u))), Image.BILINEAR)
    if o < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * o)))
    c.alpha_composite(im, (int(540 - im.width / 2), int(405 - im.height / 2 + 6 * math.sin(T * 3))))

# ---------------------------------------------------------------- personajes
EXPR = {"E1_cielo": "hope", "N1_hook": "sad", "N2_lapiz": "focus", "E2_a": "smile", "E3_despacito": "hope", "N3_techo": "focus", "E4_cayo": "cry", "N4_mano": "hope",
        "E5_ya": "laugh", "N5_caramelo": "smile", "E6_mando": "hope", "N6_concl": "smile", "N7_globo": "hope"}
def emi(c, T, cx, cy, s, expr=None, rot=0.0, lid=None):
    lid = lid or cur_line(T); ex = expr or EXPR.get(lid, "neutral"); mo = 0
    if WHO[lid] == "L" and talk(lid, T):
        v = math.sin(T * 13) * (.6 + .4 * math.sin(T * 3.1)); mo = 2 if v > .45 else (1 if v > -.1 else 0)
    if ex not in ("smile", "laugh", "cry") and (T * 1.0) % 3.3 < .12: ex = "blink"
    s *= 1 + .012 * math.sin(T * 2.2); spr(c, M.emi(ex, mo), cx, cy + 6 * math.sin(T * 3.4), s, rot + 1.2 * math.sin(T * 1.3))
    return ex
def mano_m(c, tip_x, tip_y, s=1.0):
    h, T0 = C.mano_marta(); h2 = h.resize((max(1, int(h.width * s)), max(1, int(h.height * s))), Image.BILINEAR); c.alpha_composite(h2, (int(tip_x - T0[0] * s), int(tip_y - T0[1] * s)))

# ---------------------------------------------------------------- escenas
def sh_sobre_hook(T, t0, t1, k, lid):
    bg = M.madera().copy(); vela(bg, T, 170, 560, .9); bg.alpha_composite(M.abuela_foto().resize((400, 492)), (590, 640))
    u = pr(T, 0, 1.6); spr(bg, C.lapiz_suelto(380), 440, 1230, 1.0, -12)
    spr(bg, M.sobre_cielo(), 520 + 4 * math.sin(T * 2), 960 + 6 * math.sin(T * 1.7), 1.0 + .06 * u, -5 + 2 * math.sin(T * 1.2))
    d = ImageDraw.Draw(bg); chispas(bg, T, 840, 880, .3, 8, 30, 120, 1.2)
    return cam(bg, T, t0, t1, k, .5, .56, (1.0, 1.22))
def sh_emi(expr=None, z=(1.15, 1.35), pos=(540, 930), s=1.2, dark=0, lagrimas=False, par=True):
    def f(T, t0, t1, k, lid):
        u = (T - t0) / max(.1, t1 - t0); bgc = cam(M.cuarto_blur(), T, t0, t1, k + 1, .5, .5, (1.05, 1.15))
        if dark: bgc.alpha_composite(Image.new("RGBA", (W, H), (30, 14, 50, dark)))
        x = pos[0] + (60 * (u - .5) if k % 2 else -60 * (u - .5)); sc = s * (z[0] + (z[1] - z[0]) * u) / 1.2
        ex = emi(bgc, T, x, pos[1], sc, expr, rot=3 if k % 2 else -3, lid=lid)
        if lagrimas or ex == "cry": tears(bgc, T, x, pos[1] + 6 * math.sin(T * 3.4), sc, t0 + .05)
        return bgc
    return f
def sh_cuarto_wide(T, t0, t1, k, lid):
    bg = M.cuarto().copy(); bg.alpha_composite(M.abuela_foto().resize((220, 270)), (710, 960)); vela(bg, T, 640, 1060, .6)
    bg.alpha_composite(Image.new("RGBA", (W, H), (30, 14, 50, 30)))
    emi(bg, T, 350, 1330, .66, "sad", lid=lid); spr(bg, C.lapiz_suelto(260), 690, 1560, .9, -8)
    return cam(bg, T, t0, t1, k, .4, .62, (1.0, 1.35))
def sh_ventana(T, t0, t1, k, lid):
    bg = M.cuarto().copy(); d = ImageDraw.Draw(bg)
    pl = pr(T, t0, t1); px = 300 + 440 * pl; py = 760 - 160 * math.sin(pl * 3.0); sp = Image.new("RGBA", (120, 80), (0, 0, 0, 0)); sd = ImageDraw.Draw(sp); sd.polygon([(0, 40), (120, 6), (70, 40), (120, 74)], fill=(255, 255, 255, 235)); sd.polygon([(70, 40), (120, 6), (50, 34)], fill=(210, 220, 245, 255))
    spr(bg, sp, px, py, 1.1, -18 + 20 * pl)       # avioncito de papel hacia el cielo
    chispas(bg, T, px, py, t0 + .2, 6, 30, 100, 1.0)
    return cam(bg, T, t0, t1, k, .5, .38, (1.4, 1.75))
def sh_foto(T, t0, t1, k, lid, fin=False):
    bg = M.madera().copy(); spr(bg, M.abuela_foto(), 540, 900, 1.38, 0); vela(bg, T, 150, 960, 1.1)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((40, 320, 1040, 1480), fill=(255, 210, 140, int(60 + 30 * math.sin(T * 2.4)))); bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(70)))
    if fin:
        d = ImageDraw.Draw(bg); rn = _rn(5)
        for i in range(16):
            x = rn.uniform(120, 960); sp = rn.uniform(60, 160); y = (1500 - (T - t0) * sp - rn.uniform(0, 900)) % 1500 + 200; A.estrella(d, x, y, rn.uniform(6, 13) * (1 + .3 * math.sin(T * 4 + i)), (255, 232, 150, 255))
    return cam(bg, T, t0, t1, k, .5, .45, (1.0, 1.18))
def sh_foto_fin(T, t0, t1, k, lid): return sh_foto(T, t0, t1, k, lid, True)

# ---------- hoja con la A
HX, HY = 540, 980; AX, AY, AH = 540, 640, 520
def hoja_base():
    c = M.madera().copy(); sh = C.hoja(); c.alpha_composite(sh.rotate(-2, resample=Image.BILINEAR, expand=True), (int(HX - sh.width / 2 - 30), int(HY - sh.height / 2 - 30))); return c
def tip_pos(izq, der, puente, caido, tem=0):
    return M.letra_a(ImageDraw.Draw(Image.new("RGBA", (4, 4))), AX, AY, AH, izq, der, puente, caido, tem=tem)
def _bounce(p):
    if p < .62: return ease(p / .62) * 1.0
    q = (p - .62) / .38; return 1 - .10 * math.sin(q * 3.14) * (1 - q)
def sh_hoja(mode, zf=None):
    def f(T, t0, t1, k, lid):
        c = hoja_base(); ly = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ly); tip = None; extra = []; tem = 0; hands = 1
        if mode == "blank":
            tip = (AX + 140 + 10 * math.sin(T * 9), AY + 70 + 8 * math.cos(T * 7)); extra.append(("?", AX, AY + 220, (120, 120, 170), back(pr(T, S("N2_lapiz") + .3, S("N2_lapiz") + .7))))
        elif mode == "a1":
            p = pr(T, WI("E2_a", 3), E("E2_a") + .3); tem = 2.2; M.letra_a(d, AX, AY, AH, izq=p, der=0, puente=0, tem=tem); tip = tip_pos(p, 0, 0, 0, tem) if p > 0 else (AX, AY)
        elif mode == "a2":
            pd = pr(T, WI("N3_techo", 3), WE("N3_techo", 5)); pp = pr(T, WI("N3_techo", 6), WE("N3_techo", 8)); tem = 2.2
            M.letra_a(d, AX, AY, AH, 1, pd, pp, tem=tem); tip = tip_pos(1, pd, pp, 0, tem)
            if pd > .9: extra.append(("TECHO", AX + 250, AY - 10, (70, 128, 190), back(pr(T, WE("N3_techo", 4) - .1, WE("N3_techo", 4) + .25))))
            if pp > .5: extra.append(("PUENTE", AX + 330, AY + AH * .64 + 10, (214, 86, 60), back(pr(T, WI("N3_techo", 8), WI("N3_techo", 8) + .3))))
        elif mode == "cayo":
            p = pr(T, S("E4_cayo") + .15, S("E4_cayo") + .95); u = _bounce(p); tem = 2.2
            M.letra_a(d, AX, AY, AH, 1, 1, 1, caido=u, tem=tem)
            if p > .55:
                dd = pr(T, S("E4_cayo") + .6, S("E4_cayo") + 1.4)
                for i in range(7): a = i * .9; r = 30 + 130 * ease(dd); d.ellipse((AX + 270 + math.cos(a) * r - 18 * (1 - dd), AY + AH - 30 + math.sin(a) * r * .35 - 14 * (1 - dd), AX + 270 + math.cos(a) * r + 18 * (1 - dd), AY + AH - 30 + math.sin(a) * r * .35 + 14 * (1 - dd)), fill=(214, 190, 150, int(180 * (1 - dd))))
            extra.append(("X", AX + 270, AY + 260, (214, 60, 66), back(pr(T, S("E4_cayo") + .7, S("E4_cayo") + 1.05))))
        elif mode == "mano":
            u = pr(T, WI("N4_mano", 4), WE("N4_mano", 8)); cd = 1 - ease(u)
            M.letra_a(d, AX, AY, AH, 1, 1, 0, caido=cd)
            ub = pr(T, WI("N4_mano", 11), WE("N4_mano", 15)); tip = tip_pos(1, 1, 0, cd) if ub <= 0 else (AX - 150 + 300 * ub, AY + AH * .64)
            if ub > 0: C.trazo(d, [(AX - 150, AY + AH * .64), (AX + 150, AY + AH * .64)], ub, 22, (214, 86, 60, 255))
            if u > .02 and u < .98: extra.append(("→←", AX, AY - 70, (70, 128, 190), 1.0))
            hands = 2
        elif mode == "lluvia":
            M.letra_a(d, AX, AY, AH, 1, 1, 1, col=(60, 140, 90, 255)); rnd = random.Random(4); tt = T - S("E5_ya") + 2.0
            for i in range(44):
                x0 = rnd.uniform(AX - 340, AX + 340); sp = rnd.uniform(520, 760); y0 = (rnd.uniform(0, 1600) + sp * tt) % 1500 + 200
                roof = AY + (abs(x0 - AX) / (AH * .38)) * AH if abs(x0 - AX) < AH * .38 else 9999
                if y0 < roof - 8: d.line((x0, y0 - 28, x0 - 4, y0), fill=(110, 170, 230, 230), width=5)
            for i in range(16):
                a = (tt * 2 + i * .45) % 1; x0 = AX + (i - 8) * 20; yy = AY + abs(x0 - AX) / (AH * .38) * AH - 6
                if abs(x0 - AX) < AH * .38: d.ellipse((x0 - 5 - a * 14, yy - 10 * a - 3, x0 + 5 - a * 14, yy - 10 * a + 5), fill=(160, 205, 245, int(220 * (1 - a))))
            extra.append(("V", AX + 270, AY + AH * .9, (60, 150, 90), back(pr(T, S("E5_ya") + .35, S("E5_ya") + .8))))
        elif mode == "concl":
            M.letra_a(d, AX, AY, AH, 1, 1, 1, col=(60, 140, 90, 255))
            extra.append(("UN TECHO", AX + 230, AY - 10, (70, 128, 190), back(pr(T, WI("N6_concl", 1) - .1, WI("N6_concl", 1) + .3)))); extra.append(("UN PUENTE", AX + 300, AY + AH * .64 + 10, (214, 86, 60), back(pr(T, WI("N6_concl", 3) - .1, WI("N6_concl", 3) + .3))))
        c.alpha_composite(ly); d = ImageDraw.Draw(c)
        for txt, x, y, colr, u in extra:
            if u <= .02: continue
            if txt in ("X", "V"):
                s_ = min(1.0, u); pts = [(x - 60 * s_, y - 60 * s_), (x + 60 * s_, y + 60 * s_)] if txt == "X" else [(x - 70 * s_, y), (x - 20 * s_, y + 55 * s_), (x + 70 * s_, y - 60 * s_)]
                C.trazo(d, pts, 1.0, 22, colr + (255,))
                if txt == "X": C.trazo(d, [(x + 60 * s_, y - 60 * s_), (x - 60 * s_, y + 60 * s_)], 1.0, 22, colr + (255,))
                continue
            if txt == "?": d.text((x, y), "?", font=font(F_ANTON, 300 * min(u, 1.2)), fill=colr + (200,), anchor="mm"); continue
            if txt == "→←":
                ar = 20 * math.sin(T * 10); d.line((x - 120 + ar, y, x - 30 + ar, y), fill=colr + (255,), width=12); d.line((x + 120 - ar, y, x + 30 - ar, y), fill=colr + (255,), width=12); d.polygon([(x - 30 + ar, y - 22), (x - 30 + ar, y + 22), (x + ar, y)], fill=colr + (255,)); d.polygon([(x + 30 - ar, y - 22), (x + 30 - ar, y + 22), (x - ar, y)], fill=colr + (255,)); continue
            sz = 46 * (u if u < 1.3 else 1); w2 = d.textlength(txt, font=font(F_ANTON, max(8, sz)))
            d.rounded_rectangle((x - w2 / 2 - 22, y - 44, x + w2 / 2 + 22, y + 44), 16, fill=(255, 250, 236, 255), outline=colr + (255,), width=6)
            d.text((x, y), txt, font=font(F_ANTON, max(8, sz)), fill=colr + (255,), anchor="mm")
        if mode in ("a1", "a2", "blank") and tip is not None: mano_m(c, tip[0] + 4, tip[1] + 6, .95)
        if mode == "mano" and tip is not None: mano_m(c, tip[0] - 40, tip[1] + 10, .74); mano_m(c, tip[0] + 50, tip[1] + 36, 1.15)
        if mode == "lluvia": chispas(c, T, AX, AY + 260, S("E5_ya") + .3, 8, 40, 230, 1.2); confetti(c, T, S("E5_ya") + .1)
        fy = .5 if zf is None else zf
        return cam(c, T, t0, t1, k, .5, fy, (1.0, 1.1) if zf is None else (1.35, 1.6))
    return f
def sh_mano_cerca(T, t0, t1, k, lid): return sh_hoja("mano", zf=.62)(T, t0, t1, k, lid)

def sh_bolsillo(T, t0, t1, k, lid):
    c = M.madera().copy(); c.alpha_composite(Image.new("RGBA", (W, H), (30, 14, 20, 60)))
    spr(c, M.bolsillo(), 540, 1000, 1.28, -3 + 2 * math.sin(T * 3))
    u = ease(pr(T, S("N5_caramelo") + .9, S("N5_caramelo") + 2.2)); cy_ = 1010 - 330 * u
    spr(c, M.caramelo(), 540 + 8 * math.sin(T * 6), cy_, 1.25, -14 + 10 * u)
    chispas(c, T, 540, 690, S("N5_caramelo") + 1.8, 8, 100, 240, 1.0)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.15))
def sh_caramelo_mano(T, t0, t1, k, lid):
    c = M.madera().copy(); spr(c, M.caramelo(), 540, 900 + 6 * math.sin(T * 2.4), 2.1, -10 + 3 * math.sin(T * 1.6))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((140, 560, 940, 1240), fill=(180, 255, 214, 60)); c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
    spr(c, C.lapiz_suelto(300), 400, 1450, .9, 8); chispas(c, T, 540, 900, t0 + .1, 6, 160, 330, 1.2)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.15))
def sh_sobre_dentro(T, t0, t1, k, lid):
    c = M.madera().copy(); u = ease(pr(T, S("E6_mando") + .2, S("E6_mando") + 1.4)); spr(c, M.sobre_cielo(), 540, 920, 1.05, -3)
    spr(c, M.caramelo(), 540 + 80 * (1 - u), 560 + 320 * u, 1.2 - .5 * u, -12 * (1 - u))
    if u > .9: chispas(c, T, 540, 920, S("E6_mando") + 1.35, 10, 120, 330, 1.2)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.14))
def sh_globo_atado(T, t0, t1, k, lid):
    c = M.cielo(T).copy(); g, (sx, sy) = M.globo(); gy = 640 + 10 * math.sin(T * 2.2); u = pr(T, S("N7_globo") + 1.0, S("N7_globo") + 2.6)
    spr(c, g, 540, gy, 1.0, 2 * math.sin(T * 1.6)); spr(c, M.sobre_cielo(), 540, 1180 + 10 * math.sin(T * 2.2), .38 + .04 * u, -4 + 3 * math.sin(T * 1.6))
    d = ImageDraw.Draw(c); d.line((540 + 4, gy + 252, 540, 1180 - 85), fill=(250, 244, 230, 255), width=4)
    emi(c, T, 540, 1680, .9, "hope", lid=lid)
    return cam(c, T, t0, t1, k, .5, .6, (1.0, 1.12))
def sh_cielo_emi(T, t0, t1, k, lid):
    c = M.cielo(T).copy(); emi(c, T, 540, 1650, .95, "hope", lid=lid); d = ImageDraw.Draw(c)
    for i, (x, y) in enumerate(((220, 420), (860, 330), (700, 640))): A.estrella(d, x, y, 18 + 7 * math.sin(T * 3 + i), (255, 236, 160, 255))
    return cam(c, T, t0, t1, k, .5, .55, (1.0, 1.14))
def sh_globo_sube(T, t0, t1, k, lid):
    tr = WI("N7_globo", 16); r = max(0.0, T - tr); up = ease(clamp(r / 1.5)); rise = 1100 * ease(clamp(r / 4.2))
    c = M.cielo(T, dy=rise * .9).copy(); g, (sx, sy) = M.globo(); sc = 1.0 - .5 * clamp(r / 4.5)
    by = 700 - 120 * up + 10 * math.sin(T * 2.2) * (r > 0); bx = 540 + (70 * math.sin(r * 1.2) if r > 0 else 0)
    ey = by + (252 + 100) * sc
    if r > 0:
        for i in range(9):    # estela de chispas
            tt = r - i * .12
            if tt > 0: A.estrella(ImageDraw.Draw(c), bx + 40 * math.sin(tt * 1.2 + 1), by + 260 * sc + i * 46 * sc, max(3, 11 - i), (255, 232, 150, int(255 * (1 - i / 9))))
    spr(c, M.sobre_cielo(), bx + 3, ey, .38 * sc, -4 + 3 * math.sin(T * 1.6)); d = ImageDraw.Draw(c); d.line((bx + 4, by + 252 * sc, bx, ey - 85 * sc), fill=(250, 244, 230, 255), width=4)
    spr(c, g, bx, by, sc, 2 * math.sin(T * 1.6))
    hy = 1680 + 700 * ease(clamp(r / 1.6))        # Emi se queda abajo y sale de cuadro mientras la cámara sigue al globo
    if hy < 2300: emi(c, T, 540, hy, .9, "smile" if r > .2 else "hope", lid=lid)
    return cam(c, T, t0, t1, k, .5, .5, (1.0, 1.04))

SPEC = {"E1_cielo": [sh_sobre_hook, sh_emi("hope", (1.25, 1.5))], "N1_hook": [sh_cuarto_wide, sh_foto, sh_emi("sad", (1.2, 1.45), lagrimas=True)],
        "N2_lapiz": [sh_hoja("blank"), sh_emi("focus", (1.2, 1.45)), sh_ventana], "E2_a": [sh_emi("smile", (1.25, 1.5)), sh_hoja("a1")],
        "E3_despacito": [sh_foto, sh_emi("hope", (1.3, 1.55), dark=40)], "N3_techo": [sh_hoja("a2"), sh_emi("focus", (1.2, 1.4), dark=20), sh_hoja("a2")],
        "E4_cayo": [sh_hoja("cayo"), sh_emi("cry", (1.3, 1.6), dark=60)], "N4_mano": [sh_hoja("mano"), sh_mano_cerca, sh_hoja("mano")],
        "E5_ya": [sh_emi("laugh", (1.2, 1.45)), sh_hoja("lluvia")], "N5_caramelo": [sh_emi("smile", (1.1, 1.3)), sh_bolsillo, sh_caramelo_mano],
        "E6_mando": [sh_emi("hope", (1.35, 1.65), dark=40, lagrimas=True), sh_sobre_dentro], "N6_concl": [sh_hoja("concl"), sh_emi("smile", (1.2, 1.4)), sh_foto],
        "N7_globo": [sh_globo_atado, sh_globo_sube, sh_foto_fin]}
def build_shots():
    out = []
    for lid in IDS:
        a, b = span(lid); fs = SPEC[lid]
        if lid == "N7_globo":
            cut = WI(lid, 8) - .05; fin = TOTAL - 1.6; mid = a + 2.0; out += [(a, mid, sh_cielo_emi, 0, lid), (mid, cut, fs[0], 1, lid), (cut, fin, fs[1], 0, lid), (fin, TOTAL, fs[2], 0, lid)]; continue
        n = max(1, round((b - a) / 1.75))
        for i in range(n): out.append((a + (b - a) * i / n, a + (b - a) * (i + 1) / n, fs[i % len(fs)], i, lid))
    res = []
    for sh in out:
        t0, t1, fn, k, lid = sh; m = max(1, math.ceil((t1 - t0) / 2.6)) if lid != "N7_globo" else 1
        for j in range(m): res.append((t0 + (t1 - t0) * j / m, t0 + (t1 - t0) * (j + 1) / m, fn, k + j, lid))
    return res
SHOTS = build_shots(); SHOTS[-1] = (SHOTS[-1][0], TOTAL, *SHOTS[-1][2:])
SHAKES += [(S("E4_cayo") + .4, 16, .5), (S("E5_ya") + .1, 7, .3), (WI("N7_globo", 16), 5, .3)]
PUNCH += [(S("E1_cielo") + .0, .05), (S("E4_cayo") + .1, .05), (S("E5_ya") + .05, .06), (WI("N6_concl", 6), .04), (WI("N7_globo", 16), .05)]
def frame(T):
    for t0, t1, fn, k, lid in SHOTS:
        if t0 <= T < t1 or (t1 == TOTAL and T >= t0): break
    c = fn(T, t0, t1, k, lid)
    if T - t0 < .12 and t0 > 0: c.alpha_composite(Image.new("RGBA", (W, H), (255, 244, 220, int(110 * (1 - (T - t0) / .12)))))
    c = apply_cam_fx(c, T); c.alpha_composite(VIGN)
    fl = int(14 + 10 * math.sin(T * 3.7) + 6 * math.sin(T * 9.1)); c.alpha_composite(Image.new("RGBA", (W, H), (255, 190, 110, max(0, fl))))
    draw_motes(c, T); banner(c, T); draw_caption(c, T); return c.convert("RGB")

def pipe(path):
    return subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS), path], stdin=subprocess.PIPE)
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
