"""Serie «La escuelita de doña Rosa» · DÍA 1 — La raya del tendedero. Arte nuevo (art.py); tiempos/subtítulos reutilizan taller-pov/render.py.
Uso: python3 render_d1.py still 3 12.5 | scenes | info"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_d1"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_d1")
sys.path.insert(0, HERE)
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py")); R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter
import art as A
from art import font, F_ANTON, F_AND, F_BAL, W, H
TMP = os.path.join(HERE, "tmp_d1"); os.makedirs(TMP, exist_ok=True); FPS = 30
ease, clamp, back = R.ease, R.clamp, R.back

# ---------------------------------------------------------------- tiempos (entero de segundos ≥ 63, corte justo tras la última palabra)
R.GAP.clear()
BASE = {"N1_hook": .12, "B1_cayo": .12, "N2_raya": .3, "N3_dona_rosa": .35, "B2_ensena": .25, "N4_gis": .35, "B3_ropa": .3, "N5_chispa": .4, "N6_papel": .4,
        "N7_pinzas": .4, "B4_colgado": .3, "N8_conclusion": .3, "N9_dilema": .35}
FLEX = ("N3_dona_rosa", "N4_gis", "N5_chispa", "N6_papel", "N7_pinzas")
COLA = .15; LAST = "N9_dilema"
R.GAP.update(BASE); _tl, _ = R.timeline(); _fin = _tl[LAST][1] - .1 + COLA
OBJ = float(max(63, math.ceil(_fin))); _extra = (OBJ - COLA) - (_tl[LAST][1] - .1)
for _k in FLEX: R.GAP[_k] = BASE[_k] + _extra / len(FLEX)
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

# ---------------------------------------------------------------- barra superior: tendedero con pinzas; cada letra aprendida cuelga de una pinza
PIN_T = {}   # letra -> instante en que se cuelga (se completa más abajo)
SLOTS = [(590, "B"), (704, "E"), (818, "T"), (932, "O")]
def _rope_y(x): return 212 + 14 * math.sin(math.pi * (x - 40) / 1000)
def _hud_base():
    im = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(40 + u * 25, _rope_y(40 + u * 25)) for u in range(41)]
    d.line([(p[0], p[1] + 5) for p in pts], fill=(0, 0, 0, 60), width=8); d.line(pts, fill=(246, 238, 216, 255), width=7)
    for x in (40, 1040): d.ellipse((x - 11, _rope_y(x) - 11, x + 11, _rope_y(x) + 11), fill=(150, 100, 60, 255))
    # etiqueta del día (papel crema colgado con dos pinzas)
    tx, ty, tw, th = 72, _rope_y(200) + 12, 400, 104
    d.rounded_rectangle((tx + 4, ty + 8, tx + tw + 4, ty + th + 8), 10, fill=(0, 0, 0, 70)); d.rounded_rectangle((tx, ty, tx + tw, ty + th), 10, fill=(255, 248, 228, 255), outline=(220, 196, 160, 255), width=4)
    d.text((tx + 24, ty + 40), "DÍA 1", font=font(F_ANTON, 56), fill=(150, 70, 44, 255), anchor="lm"); d.text((tx + 190, ty + 34), "de 24", font=font(F_AND, 30), fill=(150, 110, 84, 255), anchor="lm")
    d.text((tx + 24, ty + 82), "LA ESCUELITA DE DOÑA ROSA", font=font(F_AND, 24), fill=(120, 84, 62, 255), anchor="lm")
    for px in (tx + 30, tx + tw - 56): d.rounded_rectangle((px, _rope_y(px) - 8, px + 26, _rope_y(px) + 54), 6, fill=(214, 164, 98, 255)); d.line((px + 13, _rope_y(px) - 4, px + 13, _rope_y(px) + 40), fill=(140, 96, 54, 255), width=3)
    for x, ch in SLOTS:   # huecos vacíos (contorno discontinuo)
        y0 = _rope_y(x) + 14
        for i in range(9): d.line((x - 40 + i * 10, y0 + 4, x - 34 + i * 10, y0 + 4), fill=(255, 255, 255, 120), width=3)
        d.rounded_rectangle((x - 40, y0 + 4, x + 40, y0 + 112), 10, outline=(255, 255, 255, 80), width=3)
    return im
HUD0 = _hud_base()
def draw_hud(c, T):
    if T < .0: return
    u = ease(T / .35); off = int(-300 * (1 - u)); c.alpha_composite(HUD0, (0, off + 0)) if off > -420 else None
    for x, ch in SLOTS:
        te = PIN_T.get(ch)
        if te is None or T < te: continue
        s = back((T - te) / .3) * .78; sw = 5 * math.sin((T - te) * 9) * math.exp(-(T - te) * 2.2)
        im = A.carta(ch).resize((max(1, int(300 * s * .29)), max(1, int(380 * s * .29))), Image.BILINEAR).rotate(sw, expand=True, resample=Image.BILINEAR)
        y0 = _rope_y(x) + 24 + off; c.alpha_composite(im, (int(x - im.width / 2), int(y0)))
        c.alpha_composite(A.pinza(), (int(x - 22), int(y0 - 26)))
def draw_rotulo(c, T, t0, t1):
    if not (t0 <= T < t1 + .4): return
    u = back(min(1, (T - t0) / .35)); o = 1 - ease(clamp((T - t1) / .35))
    if u <= 0 or o <= 0: return
    w_, h_ = 900, 128; im = Image.new("RGBA", (w_ + 40, h_ + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((24, 28, w_ + 24, h_ + 28), 20, fill=(0, 0, 0, 70)); d.rounded_rectangle((16, 16, w_ + 16, h_ + 16), 20, fill=(255, 248, 226, 255), outline=(214, 164, 98, 255), width=6)
    d.text((w_ // 2 + 16, 46), "HOY APRENDEMOS", font=font(F_AND, 28), fill=(150, 100, 70, 255), anchor="mm")
    d.text((w_ // 2 + 16, 98), "LAS LETRAS SE CUELGAN DE UNA RAYA", font=font(F_ANTON, 50), fill=(176, 62, 40, 255), anchor="mm")
    for px in (120, w_ - 80): d.rounded_rectangle((px, 0, px + 26, 52), 6, fill=(214, 164, 98, 255))
    sc = u
    if sc < .03: return
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.BILINEAR)
    if o < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * o)))
    c.alpha_composite(im, (int(540 - im.width / 2), int(452 - im.height * .5 + 0)))
_rn = random.Random(11); MOTES = [(_rn.random() * W, _rn.random() * H, _rn.uniform(3, 7), _rn.uniform(18, 50), _rn.uniform(0, 6.28)) for _ in range(40)]
def draw_motes(c, T):
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    for x, y, r, v, ph in MOTES: px = (x + 30 * math.sin(T * .7 + ph)) % W; py = (y - v * T) % H; d.ellipse((px - r, py - r, px + r, py + r), fill=(255, 240, 190, 110))
    c.alpha_composite(o)

# ---------------------------------------------------------------- utilidades de cámara y sprites
def cam(bg, T, t0, t1, k, fx=.5, fy=.5, z=(1.2, 1.4)):
    u = (T - t0) / max(.1, t1 - t0); z0, z1 = z if k % 2 == 0 else z[::-1]; zz = z0 + (z1 - z0) * u; bw, bh = W / zz, H / zz
    px = (.08 if k % 2 == 0 else -.08) * (u - .5); x0 = max(0, min(W - bw, (fx + px) * W - bw / 2)); y0 = max(0, min(H - bh, fy * H - bh / 2))
    return bg.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + bw, y0 + bh)).convert("RGBA")
def spr(c, im, cx, cy, s=1.0, rot=0, alpha=1.0):
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
    if rot: im = im.rotate(rot, resample=Image.BILINEAR, expand=True)
    if alpha < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def mano(c, tool, tip_x, tip_y, s=1.0):
    h, T0 = A.mano_rosa(tool); h2 = h.resize((int(h.width * s), int(h.height * s)), Image.BILINEAR); c.alpha_composite(h2, (int(tip_x - T0[0] * s), int(tip_y - T0[1] * s)))
def cur_line(T):
    for l in IDS:
        a, b = span(l)
        if a <= T < b: return l
    return IDS[-1]
EXPR = {"N1_hook": "sad", "B1_cayo": "shout", "N2_raya": "focus", "N3_dona_rosa": "neutral", "B2_ensena": "hope", "N4_gis": "hope", "B3_ropa": "wow", "N5_chispa": "smile", "N6_papel": "sneak",
        "N7_pinzas": "hope", "B4_colgado": "laugh", "N8_conclusion": "smile", "N9_dilema": "neutral"}
def beto(c, T, cx, cy, s, expr=None, rot=0.0, bob=1.0):
    lid = cur_line(T); ex = expr or EXPR.get(lid, "neutral"); mo = 0
    if WHO[lid] == "B" and talk(lid, T):
        v = math.sin(T * 13) * (.6 + .4 * math.sin(T * 3.1)); mo = 2 if v > .45 else (1 if v > -.1 else 0)
    sp = A.bust(ex, mo); y = cy + bob * 7 * math.sin(T * 5); spr(c, sp, cx, y, s, rot)
def beto_cuerpo(c, T, cx, feet, s, expr="neutral", run=0.0, bag=False, face=1):
    """Beto de cuerpo entero (pequeño, para planos generales). feet = y de los pies."""
    lid = cur_line(T); mo = 0
    if WHO[lid] == "B" and talk(lid, T): mo = 2 if math.sin(T * 13) > .2 else 1
    head = A.bust(expr, mo).crop((0, 0, 800, 860)); hs = head.resize((int(800 * s), int(860 * s)), Image.BILINEAR)
    leg = 330 * s; sh_h = 96 * s; bob = (abs(math.sin(T * 12)) * 14 * s if run else 1.5 * math.sin(T * 3) * s)
    top = feet - leg - sh_h - 860 * s * .94 - bob; d = ImageDraw.Draw(c); sw = math.sin(T * 12) * 70 * s * run
    for sx, ph in ((-1, 1), (1, -1)):
        x = cx + sx * 80 * s; d.line((x, feet - leg - 10 * s, x + ph * sw, feet - 22 * s - abs(ph * sw) * .15), fill=A.SKIN_S + (255,), width=int(66 * s))
        d.rounded_rectangle((x + ph * sw - 54 * s, feet - 36 * s, x + ph * sw + 54 * s + (22 * s) * face, feet), int(22 * s), fill=(250, 244, 230, 255))
    d.rounded_rectangle((cx - 190 * s, feet - leg - sh_h, cx + 190 * s, feet - leg + 6 * s), int(30 * s), fill=(122, 90, 66, 255))
    for sx in (-1, 1):
        asw = math.sin(T * 12 + (0 if sx > 0 else 3.14)) * 80 * s * run
        sh_x = cx + sx * 245 * s; sh_y = top + 800 * s * .94 - 20 * s
        d.line((sh_x, sh_y, sh_x + sx * 18 * s + asw * .3, sh_y + 250 * s), fill=A.SKIN_S + (255,), width=int(58 * s)); d.line((sh_x, sh_y, sh_x + sx * 10 * s, sh_y + 90 * s), fill=A.AZUL + (255,), width=int(76 * s))
        if bag and sx > 0: spr(c, A.bolsa(), sh_x + 16 * s + 4, sh_y + 300 * s, s * 1.0, 6 * math.sin(T * 3))
    c.alpha_composite(hs, (int(cx - hs.width / 2), int(top)))
    return top

# ---------------------------------------------------------------- pizarra (gis)
FALL = [(105 + 225 * i, (700, 790, 890, 1010)[i], (-5, 10, 20, 32)[i]) for i in range(4)]    # x izq, base, rotación
STAND_Y = 960; LINE_Y = 968
def pizarra(T, stand=0.0, raya=0.0, sway=0.0, dust=False, show_letters=True, slide=0.0):
    """Primer plano de la pizarra con BETO: cayéndose (stand=0) o de pie sobre la raya (stand=1)."""
    c = A.pared_pizarra().copy()
    if raya > 0:
        r = random.Random(5); ls = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ls); xe = 120 + 860 * raya
        for x in range(120, int(xe), 5): d.ellipse((x - 7, LINE_Y + r.uniform(-1.6, 1.6) - 7, x + 7, LINE_Y + r.uniform(-1.6, 1.6) + 7), fill=(250, 250, 244, 235))
        a = ls.getchannel("A"); ls.putalpha(Image.composite(a, a.point(lambda v: v * 6 // 10), A._noise(W, H))); c.alpha_composite(ls)
    if show_letters:
        for i, ch in enumerate("BETO"):
            x0, base, rot0 = FALL[i]; u = ease(clamp((stand - i * .16) / .55)); lt = A.letra_gis(ch, 300, i + 1)
            x = x0 + 99 + u * 0; base_t = base + (STAND_Y - base) * u + slide * (0, 5, 11, 18)[i] * (1 - u); rot0 = rot0 + slide * (0, .9, 1.8, 2.8)[i]; rot = rot0 * (1 - u) + (1.2 * (-1) ** i) * u + sway * math.sin(T * 3 + i) * 2.2
            if u > .55 and u < 1: base_t -= 18 * math.sin((u - .55) / .45 * math.pi)
            spr(c, lt, x, base_t - 150, 1.0, -rot)
    return c
def hen_x(T): return -140 + (860 + 140) * ease(clamp((T - S("N5_chispa") + .0) / max(.5, WI("N5_chispa", 11) - S("N5_chispa") + .3)))
def chispa_en_tray(c, T, x=None):
    lid_t = T - S("N5_chispa"); xx = hen_x(T) if x is None else x; moving = x is None and xx < 858
    st = int(T * 7) % 2 if moving else 0; hen = A.chispa(st); bob = abs(math.sin(T * 7)) * 8 if moving else 4 * math.sin(T * 9)
    spr(c, hen, xx, 1226 - 96 - bob, .6)
def pluma_cae(c, T):
    t0 = WI("N5_chispa", 13); t1 = WE("N5_chispa", 16)
    if T < t0: return
    u = clamp((T - t0) / max(.3, t1 - t0)); x = 829 + 40 * math.sin(u * 5) * (1 - u) ; y = 1060 + 160 * ease(u)
    spr(c, A.pluma(25 * math.sin(u * 6)), x, y, .75)

# ---------------------------------------------------------------- planos
def sh_pizarra_caida(T, t0, t1, k, lid):
    c = cam(pizarra(T, 0.0, slide=T), T, t0, t1, k, .5, .46, (1.0, 1.12)); sh = 6 * math.sin(T * 30) * (1 if T < 1.2 else 0); return c.transform(c.size, Image.AFFINE, (1, 0, sh, 0, 1, 0))
def sh_beto(bg="blur", fx=.5, fy=.5, z=(1.25, 1.4), pos=(540, 990), s=1.2, dark=0, shake=False):
    def f(T, t0, t1, k, lid):
        b = A.patio_blur(lid in ("N9_dilema",)); c = cam(b, T, t0, t1, k, fx if k % 2 == 0 else 1 - fx, fy, z)
        if dark: c.alpha_composite(Image.new("RGBA", (W, H), (30, 20, 50, dark)))
        sh = 5 * math.sin(T * 40) if shake and lid == "B1_cayo" else 0
        beto(c, T, pos[0] + (20 if k % 2 else -20) + sh, pos[1], s, rot=sh * .25 + (3 if k % 2 else -3)); return c
    return f
def sh_patio_wide(T, t0, t1, k, lid):
    c = cam(A.patio(), T, t0, t1, k, .55, .62, (1.05, 1.32)); 
    # pizarra apoyada en la pared (pequeña) y Beto con su bolsa
    z0 = 1.0; _bt = beto_cuerpo(c, T, 640, 1400, .46, "neutral", bag=True)
    return c
def sh_beto_bolsa(T, t0, t1, k, lid):
    c = cam(A.patio_blur(), T, t0, t1, k, .5, .5, (1.3, 1.45)); beto(c, T, 450, 980, 1.05, "neutral", rot=-3)
    spr(c, A.bolsa(), 800, 1120 + 12 * math.sin(T * 3), 1.35, 7 * math.sin(T * 2.6)); return c
def sh_cuerda(letras=(), ropa=True, wide=False, sway=1.0):
    """Cuerda del tendedero en primer plano; letras = lista de (letra, instante en que cuelga)."""
    def f(T, t0, t1, k, lid):
        c = cam(A.patio_blur(lid == "N9_dilema"), T, t0, t1, k, .5, .42, (1.0, 1.12)); d = ImageDraw.Draw(c); ry = lambda x: 560 + 40 * math.sin(math.pi * (x + 40) / (W + 80))
        d.line([(x, ry(x)) for x in range(-40, W + 41, 20)], fill=(246, 238, 216, 255), width=11)
        if ropa:
            for x, w_, h_, col, kind in ((90, 210, 330, (250, 250, 246), 0), (860, 150, 240, (126, 180, 120), 0)):
                sx = 3 * math.sin(T * 1.6 + x); y = ry(x + w_ / 2)
                d.polygon([(x + sx, y), (x + w_ + sx, y), (x + w_ + sx * 1.5, y + h_), (x + sx * 1.5, y + h_)], fill=col + (255,))
                for xx in (x + 16, x + w_ - 40): c.alpha_composite(A.pinza(), (int(xx + sx), int(y - 30)))
        for ch, te in letras:
            i = "BETO".index(ch); x = 160 + i * 225 + (0 if not wide else 0)
            if T < te - .5: continue
            u = ease(clamp((T - te + .5) / .5)); y = ry(x) - 360 * (1 - u); sw = 4 * math.sin((T - te) * 6) * math.exp(-max(0, T - te) * 1.3) * sway + 1.4 * math.sin(T * 1.7 + i)
            cd = A.carta(ch); cd = cd.resize((int(cd.width * .74), int(cd.height * .74)), Image.BILINEAR); cd = cd.rotate(sw, expand=True, resample=Image.BILINEAR, center=(cd.width / 2, 0)); c.alpha_composite(cd, (int(x - cd.width / 2), int(y + 26)))
            if T >= te - .05: c.alpha_composite(A.pinza(), (int(x - 22), int(y - 28)))
        return c
    return f
def sh_cuerda_letras(T, t0, t1, k, lid):
    ev = [(ch, PIN_T[ch]) for ch in "BETO"]; f = sh_cuerda(ev, ropa=True, wide=False)
    c = f(T, t0, t1, k, lid); ry = lambda x: 560 + 40 * math.sin(math.pi * (x + 40) / (W + 80))
    for ch, te in ev:   # mano con pinza que se acerca justo antes de cada pinza
        i = "BETO".index(ch); x = 160 + i * 225
        if te - .5 <= T < te + .25: u = ease(clamp((T - te + .5) / .5)); mano(c, "pinza", x + 330 * (1 - u) + 22, ry(x) - 24 + 160 * (1 - u), .72)
    return c
def sh_pizarra(z=(1.0, 1.2), fx=.5, fy=.5, chispa=False):
    def f(T, t0, t1, k, lid):
        a = WI("N4_gis", 1); b = WE("N4_gis", 4); p_st = WI("N4_gis", 9)
        raya = ease(clamp((T - a) / max(.4, b - a))); stand = clamp((T - p_st) / 1.0) if T >= p_st else 0.0
        if lid == "N4_gis" and T < p_st: stand = 0.0
        if lid in ("B3_ropa", "N5_chispa", "N6_papel"): stand = 1.0; raya = 1.0
        c = pizarra(T, stand, raya, sway=1.0 if lid in ("B3_ropa", "N5_chispa") and T > S("B3_ropa") else 0.0)
        if lid == "N4_gis" and raya < 1.0 and T < b + .05:
            tx = 120 + 860 * raya; mano(c, "tiza", tx, LINE_Y + 4, 1.0); A.tiza_dust(c, tx, LINE_Y, T)
        if lid == "N4_gis" and T >= p_st and T < p_st + .3: A.tiza_dust(c, 540, STAND_Y, T, 12)
        if chispa: chispa_en_tray(c, T); pluma_cae(c, T)
        return cam(c, T, t0, t1, k, fx, fy, z)
    return f
def sh_papel(T, t0, t1, k, lid):
    c = cam(A.patio_blur(), T, t0, t1, k, .5, .5, (1.2, 1.3)); sh = 4 * math.sin(T * 2.4)
    spr(c, A.torso_bolsillo(), 540, 1150 + sh, 1.15)
    tc = WI("N6_papel", 10)
    if T >= tc - .35:
        u = ease(clamp((T - tc + .35) / .35)); spr(c, A.mano_beto(), 560 + 340 * (1 - u), 1040 + 40 * (1 - u), 1.15, 14)
    return c
def sh_corre(T, t0, t1, k, lid):
    c = cam(A.patio(True), T, t0, t1, k, .5, .66, (1.0, 1.06)); u = clamp((T - t0 + .1) / max(.5, t1 - t0 + .1)); x = 220 + 820 * ease(u) ** 1.2
    # sombra y Beto corriendo hacia la puerta
    d = ImageDraw.Draw(c); d.ellipse((x - 120, 1370, x + 120, 1400), fill=(40, 20, 20, 70))
    if x < 1060: beto_cuerpo(c, T, x, 1400, .5, "sad", run=1.0, bag=True)
    return c
def sh_dilema(T, t0, t1, k, lid):
    c = A.patio_blur(True).copy(); c.alpha_composite(Image.new("RGBA", (W, H), (28, 16, 40, 150))); d = ImageDraw.Draw(c)
    ry = lambda x: 360 + 30 * math.sin(math.pi * x / W); d.line([(x, ry(x)) for x in range(-20, W + 21, 20)], fill=(246, 238, 216, 255), width=10)
    tw = [(WI(lid, 16), "SE LO PREGUNTAS", (214, 86, 60), "?", 300), (WI(lid, 18), "ESPERAS A QUE CUENTE", (240, 176, 56), "…", 780)]
    for ti, (te, txt, col, ico, cx) in enumerate(tw):
        lit = T >= te - .05; sw = 3 * math.sin(T * 2.2 + ti * 2) ; w_, h_ = 390, 760
        im = Image.new("RGBA", (w_ + 40, h_ + 40), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.rounded_rectangle((26, 36, w_ + 20, h_ + 36), 26, fill=(0, 0, 0, 80)); dd.rounded_rectangle((16, 16, w_ + 10, h_ + 16), 26, fill=(255, 248, 228, 255) if lit else (112, 104, 120, 255), outline=col if lit else (150, 142, 158), width=10)
        dd.ellipse((w_ / 2 + 13 - 110, 130, w_ / 2 + 13 + 110, 350), fill=col if lit else (140, 132, 148)); dd.text((w_ / 2 + 13, 244), ico, font=font(F_ANTON, 190), fill=(255, 255, 255, 255), anchor="mm")
        words = txt.split(); lines_ = [" ".join(words[:2]), " ".join(words[2:])] if len(words) > 2 else [txt]
        if len(words) == 3: lines_ = [" ".join(words[:1]) + " " + words[1] if False else words[0] + " " + words[1], words[2]]
        if txt == "SE LO PREGUNTAS": lines_ = ["SE LO", "PREGUNTAS"]
        if txt == "ESPERAS A QUE CUENTE": lines_ = ["ESPERAS", "A QUE", "CUENTE"]
        for li, ln in enumerate(lines_): dd.text((w_ / 2 + 13, 450 + li * 92), ln, font=font(F_ANTON, 78), fill=(86, 44, 30, 255) if lit else (176, 168, 186, 255), anchor="mm")
        u = max(.01, back((T - te + .05) / .3)) if lit else 1.0
        spr(c, im, cx, 360 + h_ / 2 + 40 + (0 if not lit else -8 * math.sin(min(1, (T - te) * 4) * 3.14)), .93 * (u if lit and u < 1.2 else 1), sw)
        for px in (cx - 150, cx + 120): c.alpha_composite(A.pinza(), (int(px), int(ry(px) - 34)))
    return c

SPEC = {"N1_hook": [sh_pizarra_caida, sh_beto(z=(1.35, 1.5))], "B1_cayo": [sh_beto(z=(1.5, 1.7), s=1.25, shake=True)],
        "N2_raya": [sh_cuerda((), ropa=True), sh_cuerda((("B", 0.0),), ropa=True)],
        "N3_dona_rosa": [sh_patio_wide, sh_beto_bolsa, sh_patio_wide], "B2_ensena": [sh_beto(z=(1.5, 1.7), s=1.25)],
        "N4_gis": [sh_pizarra((1.0, 1.15)), sh_pizarra((1.12, 1.28), .5, .55)], "B3_ropa": [sh_beto(z=(1.4, 1.6), s=1.25), sh_pizarra((1.05, 1.0))],
        "N5_chispa": [sh_pizarra((1.0, 1.15), chispa=True), sh_pizarra((1.35, 1.5), .5, .62, chispa=True)],
        "N6_papel": [sh_papel, sh_beto(z=(1.5, 1.7), s=1.25, dark=40), sh_papel],
        "N7_pinzas": [sh_cuerda_letras, sh_cuerda_letras], "B4_colgado": [sh_beto(z=(1.35, 1.55), s=1.25), sh_cuerda_letras],
        "N8_conclusion": [sh_cuerda_letras], "N9_dilema": [sh_corre, sh_dilema]}
# instantes en que cada letra se cuelga (línea N7), enlazados con las palabras "Una letra, una pinza"
PIN_T.update({"B": WI("N7_pinzas", 4) , "E": WI("N7_pinzas", 7), "T": WI("N7_pinzas", 9), "O": WI("N7_pinzas", 11)})
def build_shots():
    out = []
    for lid in IDS:
        a, b = span(lid); fs = SPEC[lid]
        if lid == "N9_dilema":
            cut = WI(lid, 14) - .15; mid = a + (cut - a) * .55; out += [(a, mid, fs[0], 0, lid), (mid, cut, sh_cuerda_letras, 1, lid), (cut, b, fs[1], 0, lid)]; continue
        n = max(1, math.ceil((b - a) / 2.45))
        for i in range(n): out.append((a + (b - a) * i / n, a + (b - a) * (i + 1) / n, fs[i % len(fs)], i, lid))
    return out
SHOTS = build_shots(); SHOTS[-1] = (SHOTS[-1][0], TOTAL, *SHOTS[-1][2:])
def frame(T):
    for t0, t1, fn, k, lid in SHOTS:
        if t0 <= T < t1 or (fn is SHOTS[-1][2] and t1 == TOTAL and T >= t0): break
    c = fn(T, t0, t1, k, lid)
    if T - t0 < .12 and t0 > 0: c.alpha_composite(Image.new("RGBA", (W, H), (255, 244, 220, int(120 * (1 - (T - t0) / .12)))))
    if lid != "N9_dilema": draw_motes(c, T)
    draw_rotulo(c, T, S("N2_raya") + .1, E("B3_ropa") + .2); draw_hud(c, T); draw_caption(c, T); return c.convert("RGB")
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
        with Pool(2) as pl: pl.map(render_scene, ids)
        with open(os.path.join(TMP, "list.txt"), "w") as fh:
            for i in range(len(SHOTS)): fh.write(f"file 's{i:02d}.mp4'\n")
