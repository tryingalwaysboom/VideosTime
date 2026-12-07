"""Serie «Cartas para papá» · DÍA 1 — La P: un palo con una bandera. Arte nuevo (art_c.py); tiempos/subtítulos reutilizan taller-pov/render.py.
Uso: python3 render_d1.py still 3 12.5 | scenes | info"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_d1"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_d1")
sys.path.insert(0, HERE)
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py")); R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter
import art as A
import art_c as C
from art import font, F_ANTON, F_AND, F_BAL, W, H
TMP = os.path.join(HERE, "tmp_d1"); os.makedirs(TMP, exist_ok=True); FPS = 30
ease, clamp, back = R.ease, R.clamp, R.back

# ---------------------------------------------------------------- tiempos (entero de segundos ≥ 63, corte justo tras la última palabra)
R.GAP.clear()
BASE = {"N1_msg": .12, "L0_ven": .1, "N2_guardas": .2, "L1_alreves": .1, "N2_p": .2, "N4_pasos": .2, "L3_atras": .15, "N5_mano": .2, "L4_sale": .2, "L5_acuerda": .4, "N7_concl": .25,
        "N3_timbre": .15, "N4_sobre": .2, "L6_sobre": .12, "N8_dilema2": .22}
FLEXW = {"L5_acuerda": 1.0, "N7_concl": 1.0, "N4_sobre": .5}
COLA = .15; LAST = "N8_dilema2"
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

# ---------------------------------------------------------------- barra superior: sobre con sellos P-A-P-Á (cada letra aprendida se sella)
SLOTS = [(612, "P"), (716, "A"), (820, "P"), (924, "Á")]
SELLO_T = {}
def _hud_base():
    im = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    tx, ty, tw, th = 52, 236, 470, 118
    d.rounded_rectangle((tx + 4, ty + 8, tx + tw + 4, ty + th + 8), 12, fill=(0, 0, 0, 80)); d.rounded_rectangle((tx, ty, tx + tw, ty + th), 12, fill=(255, 248, 228, 255), outline=(214, 176, 130, 255), width=4)
    d.polygon([(tx + 6, ty + 6), (tx + tw / 2, ty + th * .52), (tx + tw - 6, ty + 6)], fill=(240, 226, 196, 255)); d.line([(tx + 6, ty + 6), (tx + tw / 2, ty + th * .52), (tx + tw - 6, ty + 6)], fill=(214, 176, 130, 255), width=3)
    d.text((tx + 26, ty + 80), "DÍA 1", font=font(F_ANTON, 58), fill=(176, 62, 52, 255), anchor="lm"); d.text((tx + 196, ty + 78), "de 24", font=font(F_AND, 30), fill=(150, 110, 90, 255), anchor="lm")
    for x, ch in SLOTS:
        y0 = 244
        d.rounded_rectangle((x - 44, y0, x + 44, y0 + 112), 8, fill=(255, 255, 255, 38))
        for i in range(9): d.line((x - 44 + i * 10, y0, x - 38 + i * 10, y0), fill=(255, 255, 255, 150), width=3); d.line((x - 44 + i * 10, y0 + 112, x - 38 + i * 10, y0 + 112), fill=(255, 255, 255, 150), width=3)
        d.text((x, y0 + 58), ch, font=font(F_BAL, 64), fill=(255, 255, 255, 70), anchor="mm")
    return im
HUD0 = _hud_base()
def draw_hud(c, T):
    u = ease((T - 2.3) / .35); off = int(-300 * (1 - u))
    if u > 0: c.alpha_composite(HUD0, (0, off))
    for x, ch in SLOTS:
        te = SELLO_T.get((x, ch))
        if te is None or T < te: continue
        s = back((T - te) / .3); sw = 6 * math.sin((T - te) * 9) * math.exp(-(T - te) * 2.2)
        im = C.sello(ch).resize((max(1, int(96 * s * .98)), max(1, int(104 * s * .98))), Image.BILINEAR).rotate(sw, expand=True, resample=Image.BILINEAR); c.alpha_composite(im, (int(x - im.width / 2), int(300 + off - im.height / 2)))
def draw_rotulo(c, T, t0, t1):
    if not (t0 <= T < t1 + .4): return
    u = back(min(1, (T - t0) / .35)); o = 1 - ease(clamp((T - t1) / .35))
    if u <= .03 or o <= 0: return
    w_, h_ = 900, 128; im = Image.new("RGBA", (w_ + 40, h_ + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((24, 28, w_ + 24, h_ + 28), 20, fill=(0, 0, 0, 70)); d.rounded_rectangle((16, 16, w_ + 16, h_ + 16), 20, fill=(255, 248, 226, 255), outline=(214, 164, 98, 255), width=6)
    d.text((w_ // 2 + 16, 46), "HOY APRENDEMOS", font=font(F_AND, 28), fill=(150, 100, 70, 255), anchor="mm")
    d.text((w_ // 2 + 16, 98), "LA P: UN PALO + UNA BANDERA", font=font(F_ANTON, 54), fill=(176, 62, 40, 255), anchor="mm")
    im = im.resize((int(im.width * u), int(im.height * u)), Image.BILINEAR)
    if o < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * o)))
    c.alpha_composite(im, (int(540 - im.width / 2), int(540 - im.height * .5)))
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
EXPR = {"N1_msg": "sad", "L0_ven": "smile", "N2_guardas": "sad", "L1_alreves": "angry", "N2_p": "focus", "N4_pasos": "focus", "L3_atras": "sad", "N5_mano": "hope", "L4_sale": "wow",
        "L5_acuerda": "sad", "N7_concl": "smile", "N3_timbre": "focus", "N4_sobre": "wow", "L6_sobre": "wow", "N8_dilema2": "hope"}
def lucia(c, T, cx, cy, s, expr=None, rot=0.0, bob=1.0):
    lid = cur_line(T); ex = expr or EXPR.get(lid, "neutral"); mo = 0
    if WHO[lid] == "L" and talk(lid, T):
        v = math.sin(T * 13) * (.6 + .4 * math.sin(T * 3.1)); mo = 2 if v > .45 else (1 if v > -.1 else 0)
    spr(c, C.lucia(ex, mo), cx, cy + bob * 6 * math.sin(T * 4), s, rot)
def mano_m(c, tip_x, tip_y, s=1.0):
    h, T0 = C.mano_marta(); h2 = h.resize((int(h.width * s), int(h.height * s)), Image.BILINEAR); c.alpha_composite(h2, (int(tip_x - T0[0] * s), int(tip_y - T0[1] * s)))

# ---------------------------------------------------------------- hoja con la letra
HX, HY = 540, 980                      # centro de la hoja
PX, PY, PH = 440, 650, 500             # P correcta: palo en x=PX, arriba y=PY, alto PH
def hoja_img(T, items=None, bolas=(), ghost=None):
    """Mesa + hoja + dibujos. items: lista de callables(d) que dibujan sobre la capa de la hoja (coordenadas de pantalla)."""
    c = C.mesa().copy(); sh = C.hoja(); c.alpha_composite(sh.rotate(-2, resample=Image.BILINEAR, expand=True), (int(HX - sh.width / 2 - 30), int(HY - sh.height / 2 - 30)))
    ly = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ly)
    for f in items or []: f(d)
    c.alpha_composite(ly)
    for (x, y, sd, sc, rot) in bolas: spr(c, C.bola_papel(sd), x, y, sc, rot)
    return c
BOLAS = [(170, 520, 1, .9, 10), (930, 640, 2, 1.0, -20), (150, 1450, 3, .95, 30), (900, 1530, 4, .85, 5)]
def sh_hoja(mode):
    def f(T, t0, t1, k, lid):
        items = []; tip = None; bolas = list(BOLAS); extra = []
        if mode == "hook":     # P al revés ya escrita en el frame 0, con una tachadura; entra otra bola de papel
            items.append(lambda d: C.letra_p(d, 640, PY, PH, flip=True)); items.append(lambda d: C.trazo(d, [(300, 650), (560, 1150)], clamp((T - .5) / .5), 20, (214, 60, 66, 255)) and C.trazo(d, [(560, 650), (300, 1150)], clamp((T - 1.0) / .5), 20, (214, 60, 66, 255)))
            u = ease(clamp((T - 1.0) / .7)); bolas.append((1180 - 520 * u, 160 + 560 * u - 280 * math.sin(u * 3.14), 7, .9, 360 * u))
        elif mode == "demo":   # N2: palo + bandera con lápiz
            a = WI("N2_p", 3) - .1; b = WE("N2_p", 4); a2 = WI("N2_p", 6) - .2; b2 = WE("N2_p", 7)
            pa, pb = pr(T, a, b), pr(T, a2, b2); items.append(lambda d: C.letra_p(d, PX, PY, PH, palo=pa, bandera=pb)); tip = C.letra_p(ImageDraw.Draw(Image.new("RGBA", (4, 4))), PX, PY, PH, palo=pa, bandera=pb)
            if pa > .95: extra.append(("PALO", 250, 930, (214, 86, 60), pa))
            if pb > .5: extra.append(("BANDERA", 650, 690, (70, 128, 190), pb))
        elif mode == "nueve":  # L2: parece un nueve
            items.append(lambda d: C.letra_p(d, 640, PY, PH, flip=True)); u = back(pr(T, S("L2_nueve") + .5, S("L2_nueve") + .9)); extra.append(("9", 330, 1240, (214, 60, 66), u))
        elif mode == "pasos":  # N4: 1 palo, 2 bandera a la derecha
            a, b = WI("N4_pasos", 0), WE("N4_pasos", 2); a2, b2 = WI("N4_pasos", 4), WE("N4_pasos", 6)
            pa, pb = pr(T, a, b), pr(T, a2, b2); items.append(lambda d: C.letra_p(d, PX, PY, PH, palo=pa, bandera=pb)); tip = C.letra_p(ImageDraw.Draw(Image.new("RGBA", (4, 4))), PX, PY, PH, palo=pa, bandera=pb)
            if pa > .1: extra.append(("1", 330, 920, (214, 86, 60), back(pa * 3)))
            if pb > .05: extra.append(("2", 760, 650, (70, 128, 190), back(pb * 3)))
            ar = pr(T, WI("N4_pasos", 7), WE("N4_pasos", 10))
            if ar > 0: items.append(lambda d: (C.trazo(d, [(560, 1260), (560 + 300 * ar, 1260)], 1.0, 14, (70, 150, 90, 255)), ar > .9 and d.polygon([(880, 1236), (930, 1260), (880, 1284)], fill=(70, 150, 90, 255))))
        elif mode == "normal":  # N4b: es normal, la bandera se escapa al otro lado
            items.append(lambda d: C.letra_p(d, 330, 700, 380, flip=True, w=16, col=(214, 60, 66, 255))); items.append(lambda d: C.letra_p(d, 690, 700, 380, w=16, col=(60, 140, 90, 255)))
            u = back(pr(T, WI("N4b_normal", 1) - .1, WI("N4b_normal", 1) + .3)); extra.append(("ES NORMAL", 540, 1210, (70, 128, 190), u))
        elif mode == "atras":  # L3: la bandera sale hacia atrás
            items.append(lambda d: C.letra_p(d, 640, PY, PH, flip=True)); u = back(pr(T, S("L3_atras") + .6, S("L3_atras") + .95)); extra.append(("X", 330, 1240, (214, 60, 66), u))
        elif mode == "mano":   # N5: Marta guía: el palo baja y la bandera gira
            a, b = WI("N5_mano", 4), WE("N5_mano", 6); a2, b2 = WI("N5_mano", 8), WE("N5_mano", 10)
            pa, pb = pr(T, a, b), pr(T, a2, b2); items.append(lambda d: C.letra_p(d, 640, PY, PH, flip=True, col=(190, 190, 200, 255)))
            items.append(lambda d: C.letra_p(d, PX, PY, PH, palo=pa, bandera=pb, tem=1.0 if False else 0)); tip = C.letra_p(ImageDraw.Draw(Image.new("RGBA", (4, 4))), PX, PY, PH, palo=pa, bandera=pb)
            if tip is None or (pa == 0): tip = (PX, PY)
        elif mode == "sale":   # L4: P buena + destello
            items.append(lambda d: C.letra_p(d, PX, PY, PH, col=(60, 140, 90, 255))); u = pr(T, S("L4_sale") + .2, S("L4_sale") + .7); extra.append(("V", 780, 1240, (60, 150, 90), back(u)))
        elif mode == "papa":   # N6: PAPÁ con letras temblorosas
            a = S("N6_tembloroso") + .35; per = (WE("N6_tembloroso", 4) - a) / 4
            def draw(d):
                for i, g in enumerate("PAPÁ"):
                    p = pr(T, a + i * per, a + (i + 1) * per); x = 190 + i * 195
                    if p <= 0: continue
                    if g in "PA" or g == "Á":
                        pass
                    if g == "P": C.letra_p(d, x, 700, 300, palo=min(1, p * 2), bandera=clamp(p * 2 - 1), w=13, tem=2.2)
                    else:
                        C.trazo(d, [(x - 10, 1000), (x + 70, 700), (x + 150, 1000)], clamp(p * 1.5), 13, GR_ := (66, 66, 80, 255)); 
                        if p > .66: C.trazo(d, [(x + 18, 910), (x + 122, 910)], clamp((p - .66) * 3), 11)
                        if g == "Á" and p > .9: C.trazo(d, [(x + 30, 640), (x + 80, 600)], 1.0, 11)
            items.append(draw); fin = pr(T, a, a + per * 4); tip = (190 + min(3, int(fin * 4)) * 195 + 100, 860)
        elif mode == "concl":  # N7: la P con "UN PALO" y "UNA BANDERA"
            items.append(lambda d: C.letra_p(d, PX, PY, PH, col=(60, 140, 90, 255))); u1 = back(pr(T, WI("N7_concl", 1) - .1, WI("N7_concl", 1) + .3)); u2 = back(pr(T, WI("N7_concl", 3) - .3, WI("N7_concl", 3) + .1))
            extra.append(("UN PALO", 250, 970, (214, 86, 60), u1)); extra.append(("UNA BANDERA", 690, 690, (70, 128, 190), u2))
        c = hoja_img(T, items, bolas)
        for txt, x, y, col, u in extra:
            if u <= .02: continue
            d = ImageDraw.Draw(c)
            if txt in ("X", "V"):
                s_ = min(1.0, u); pts = [(x - 60 * s_, y - 60 * s_), (x + 60 * s_, y + 60 * s_)] if txt == "X" else [(x - 70 * s_, y), (x - 20 * s_, y + 55 * s_), (x + 70 * s_, y - 60 * s_)]
                C.trazo(d, pts, 1.0, 22, col + (255,))
                if txt == "X": C.trazo(d, [(x + 60 * s_, y - 60 * s_), (x - 60 * s_, y + 60 * s_)], 1.0, 22, col + (255,))
                continue
            sz = (70 if len(txt) < 3 else 46) * (u if u < 1.3 else 1); w2 = d.textlength(txt, font=font(F_ANTON, max(8, sz)))
            if len(txt) > 3: d.rounded_rectangle((x - w2 / 2 - 22, y - 44, x + w2 / 2 + 22, y + 44), 16, fill=(255, 250, 236, 255), outline=col + (255,), width=6)
            d.text((x, y), txt, font=font(F_ANTON, max(8, sz)) if len(txt) > 3 else font(F_ANTON, max(8, sz * 2.6)), fill=col + (255,), anchor="mm")
        if mode in ("demo", "pasos", "mano", "papa") and tip is not None and not (mode == "papa" and T > WE("N6_tembloroso", 4) + .3 and lid != "N5b_nada"):
            if mode == "mano":
                mano_m(c, tip[0] - 40, tip[1] + 10, .74)
            mano_m(c, tip[0] + 4 + (46 if mode == "mano" else 0), tip[1] + 6 + (30 if mode == "mano" else 0), 1.05 if mode != "mano" else 1.15)
        if mode == "sale" and T > S("L4_sale") + .3:
            for i in range(8):
                a = i * .785 + T * 2; r = 40 + 190 * ease(pr(T, S("L4_sale") + .3, S("L4_sale") + .9)); x, y = PX + 160 + math.cos(a) * r, PY + 240 + math.sin(a) * r; sz = 18 * (1 - pr(T, S("L4_sale") + .8, S("L4_sale") + 1.6))
                A.estrella(ImageDraw.Draw(c), x, y, sz + 6, (255, 226, 120, 255)) if sz > 0 else None
        z = (1.0, 1.1) if mode != "papa" else (1.0, 1.08)
        return cam(c, T, t0, t1, k, .5, .5, z)
    return f
def sh_lucia(z=(1.2, 1.38), dark=0, s=1.25, pos=(540, 1010)):
    def f(T, t0, t1, k, lid):
        c = cam(C.cocina_blur(), T, t0, t1, k, .5, .5, z)
        if dark: c.alpha_composite(Image.new("RGBA", (W, H), (20, 14, 40, dark)))
        lucia(c, T, pos[0] + (18 if k % 2 else -18), pos[1], s, rot=3 if k % 2 else -3); return c
    return f
def cocina_wide(T, t0, t1, k, lid, foto=False):
    bg = C.cocina().copy(); sm = EXPR.get(lid, "sad")
    ex = "sad" if lid in ("N1_msg", "N2_guardas") else ("hope" if lid == "L0_ven" else "focus")
    spr(bg, C.lucia(ex, 0), 330, 1215 + 4 * math.sin(T * 3), .62, 0)
    bg.alpha_composite(C.cocina().crop((0, 1330, W, H)), (0, 1330))
    ld = C.lapiz_suelto(300); bg.alpha_composite(ld.rotate(-8, expand=True), (560, 1520))
    for (x, y, sd, sc, rot) in ((760, 1480, 1, .55, 0), (900, 1600, 2, .5, 20)): spr(bg, C.bola_papel(sd), x, y, sc, rot)
    return cam(bg, T, t0, t1, k, .45, .5, (1.0, 1.18))
def sh_foto(T, t0, t1, k, lid):
    bg = C.cocina().copy(); u = ease(pr(T, t0, t1)); z = 1.7 + .25 * u
    c = cam(bg, T, t0, t1, k, .75, .38, (1.7, 1.95)); return c
def sh_calendario(T, t0, t1, k, lid):
    bg = C.cocina().copy(); cal = C.calendario(circ=0).resize((260, 322), Image.LANCZOS); bg.alpha_composite(C.cocina().crop((356, 470, 616, 792)), (356, 470)); bg.alpha_composite(cal, (356, 470))
    cu = ease(pr(T, WI("N3_marta", 6) - .1, WI("N3_marta", 8) + .1)); d = ImageDraw.Draw(bg); x, y = 356 + (26 + 1 * 48 + 16) * 260 / 380, 470 + (140 + 2 * 64) * 322 / 470; r = 22
    if cu > 0: d.arc((x - r, y - r * .9, x + r, y + r * .9), -90, -90 + 360 * cu, fill=(214, 54, 66, 255), width=5)
    return cam(bg, T, t0, t1, k, .35, .35, (1.9, 2.2))
def sh_telefono(estado, z=(1.0, 1.12), lit=True):
    def f(T, t0, t1, k, lid):
        bg = C.mesa().copy(); sc = 1.25
        for (x, y, sd, s_, rot) in ((190, 420, 1, .8, 10), (900, 520, 2, .9, -20), (210, 1560, 3, .85, 30), (880, 1500, 4, .8, 5)): spr(bg, C.bola_papel(sd), x, y, s_, rot)
        ph = C.telefono(estado if lit else "0", 1.0 if lit else 0.0)
        pulse = 1 + (.035 * math.sin((T - t0) * 6) if estado == "9dias" else 0)
        spr(bg, ph, 540, 980, sc * pulse, -4)
        return cam(bg, T, t0, t1, k, .5, .5, z)
    return f

def sh_mensaje(T, t0, t1, k, lid):
    bg = C.mesa().copy(); bg.alpha_composite(Image.new("RGBA", (W, H), (14, 10, 30, 150)))
    ph = C.msg_movil(); u = back(clamp((T - t0) / .25)) if t0 == 0 else 1.0
    pul = 1 + .018 * math.sin((T - t0) * 7); spr(bg, ph, 540, 790, (1.12 if t0 == 0 else .96) * pul * (u if u < 1.2 else 1), -2 if k % 2 else 2)
    return cam(bg, T, t0, t1, k, .5, .5, (1.0, 1.1))
def sh_porche(T, t0, t1, k, lid):
    bg = C.porche().copy(); spr(bg, C.tito(0), 440, 880 + 5 * math.sin(T * 3.2), .86, 0)
    if lid == "N4_sobre" or T > S("N3_timbre") + 3.0: spr(bg, C.sobre(), 760, 1120 + 8 * math.sin(T * 2.4), .5, 9)
    return cam(bg, T, t0, t1, k, .5, .55, (1.0, 1.16))
def sh_sobre(T, t0, t1, k, lid):
    bg = C.mesa().copy(); bg.alpha_composite(Image.new("RGBA", (W, H), (14, 10, 30, 80)))
    spr(bg, C.sobre(), 540, 800, 1.1 + .03 * math.sin(T * 3), -4 + 3 * math.sin(T * 2))
    return cam(bg, T, t0, t1, k, .5, .45, (1.0, 1.12))
def sh_dilema(T, t0, t1, k, lid):
    c = C.cocina_blur().copy(); c.alpha_composite(Image.new("RGBA", (W, H), (20, 12, 36, 175)))
    tw = [(WI(lid, 6), "SE LO DAS|AHORA", (214, 70, 76), "h", 300), (WI(lid, 10), "ESPERAS|COMO PIDIÓ", (240, 176, 56), "c", 780)]
    for ti, (te, txt, col, ico, cx) in enumerate(tw):
        lit = T >= te - .05; sw = 2.5 * math.sin(T * 2.2 + ti * 2); w_, h_ = 390, 740
        im = Image.new("RGBA", (w_ + 40, h_ + 40), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); body = (255, 248, 228, 255) if lit else (112, 104, 120, 255); edge = col if lit else (150, 142, 158)
        dd.rounded_rectangle((26, 36, w_ + 20, h_ + 36), 22, fill=(0, 0, 0, 90)); dd.rounded_rectangle((16, 16, w_ + 10, h_ + 16), 22, fill=body, outline=edge, width=10)
        dd.polygon([(20, 20), (w_ / 2 + 13, 190), (w_ + 6, 20)], fill=(238, 222, 190, 255) if lit else (92, 86, 102, 255)); dd.line([(20, 20), (w_ / 2 + 13, 190), (w_ + 6, 20)], fill=edge, width=6)
        ic = col if lit else (140, 132, 148); mx = w_ / 2 + 13
        if ico == "h":   # sobre con corazón
            dd.rounded_rectangle((mx - 130, 280, mx + 130, 430), 14, fill=ic); dd.polygon([(mx - 130, 280), (mx, 370), (mx + 130, 280)], fill=body); dd.line([(mx - 130, 280), (mx, 370), (mx + 130, 280)], fill=ic, width=8)
            dd.ellipse((mx - 34, 346, mx, 380), fill=body); dd.ellipse((mx, 346, mx + 34, 380), fill=body); dd.polygon([(mx - 33, 368), (mx + 33, 368), (mx, 406)], fill=body)
        else:            # reloj
            dd.ellipse((mx - 120, 270, mx + 120, 510), fill=ic); dd.ellipse((mx - 98, 292, mx + 98, 488), fill=body); dd.line([(mx, 390), (mx, 320)], fill=ic, width=14); dd.line([(mx, 390), (mx + 62, 420)], fill=ic, width=14); dd.ellipse((mx - 12, 378, mx + 12, 402), fill=ic)
        for li, ln in enumerate(txt.split("|")): dd.text((mx, 580 + li * 92), ln, font=font(F_ANTON, 74 if len(ln) < 8 else 64), fill=(86, 44, 30, 255) if lit else (176, 168, 186, 255), anchor="mm")
        u = max(.01, back((T - te + .05) / .3)) if lit else 1.0
        spr(c, im, cx, 930 + (0 if not lit else -10 * math.sin(min(1, (T - te) * 4) * 3.14)), .93 * (u if lit and u < 1.2 else 1), sw)
    return c

SPEC = {"N1_msg": [sh_mensaje, cocina_wide], "L0_ven": [sh_lucia(z=(1.3, 1.5), s=1.25)], "N2_guardas": [sh_telefono("0", (1.05, 1.2)), cocina_wide, sh_hoja("hook")],
        "L1_alreves": [sh_lucia(z=(1.3, 1.5), s=1.25), sh_hoja("hook")], "N2_p": [sh_hoja("demo")], "N4_pasos": [sh_hoja("pasos")], "L3_atras": [sh_lucia(z=(1.3, 1.5), s=1.25), sh_hoja("atras")],
        "N5_mano": [sh_hoja("mano")], "L4_sale": [sh_lucia(z=(1.25, 1.45), s=1.25), sh_hoja("sale")], "L5_acuerda": [sh_lucia(z=(1.35, 1.6), dark=70, s=1.3), sh_hoja("sale"), sh_lucia(z=(1.5, 1.7), dark=70, s=1.3)],
        "N7_concl": [sh_hoja("concl")], "N3_timbre": [cocina_wide, sh_porche], "N4_sobre": [sh_porche, sh_sobre, sh_mensaje], "L6_sobre": [sh_lucia(z=(1.25, 1.5), s=1.25), sh_sobre],
        "N8_dilema2": [sh_sobre, sh_dilema]}
SELLO_T[(612, "P")] = WI("L4_sale", 3)
def build_shots():
    out = []
    for lid in IDS:
        a, b = span(lid); fs = SPEC[lid]
        if lid == "N8_dilema2":
            cut = WI(lid, 6) - .1; out += [(a, cut, fs[0], 0, lid), (cut, b, fs[1], 0, lid)]; continue
        if lid == "N1_msg": cuts = [0, 2.3, b]; out += [(cuts[i], cuts[i + 1], fs[i], i, lid) for i in range(2)]; continue
        n = max(1, math.ceil((b - a) / 2.45)) if len(fs) == 1 else min(len(fs), max(1, round((b - a) / 1.2)))
        for i in range(n): out.append((a + (b - a) * i / n, a + (b - a) * (i + 1) / n, fs[i % len(fs)], i, lid))
    res = []
    for sh in out:   # ningún plano pasa de ~2.6 s
        t0, t1, fn, k, lid = sh; m = max(1, math.ceil((t1 - t0) / 2.6))
        for j in range(m): res.append((t0 + (t1 - t0) * j / m, t0 + (t1 - t0) * (j + 1) / m, fn, k + j, lid))
    return res
SHOTS = build_shots(); SHOTS[-1] = (SHOTS[-1][0], TOTAL, *SHOTS[-1][2:])
def frame(T):
    for t0, t1, fn, k, lid in SHOTS:
        if t0 <= T < t1 or (t1 == TOTAL and T >= t0): break
    c = fn(T, t0, t1, k, lid)
    if T - t0 < .12 and t0 > 0: c.alpha_composite(Image.new("RGBA", (W, H), (255, 244, 220, int(110 * (1 - (T - t0) / .12)))))
    if lid != "N8_dilema2": draw_motes(c, T)
    draw_rotulo(c, T, S("N2_p") + .05, E("N2_p") + .2); draw_hud(c, T); draw_caption(c, T); return c.convert("RGB")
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
