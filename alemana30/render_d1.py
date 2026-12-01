"""Serie DE «30 Tage, ein Wunschzettel» · TAG 1 — Pony (Lena schreibt allein). Arte nuevo (art.py); tiempos/subtítulos reutilizan taller-pov/render.py.
Uso: python3 render_d1.py still 3 12.5 | scenes | info"""
import os, sys, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["GUION"] = "guion_d1"; os.environ["VOZDIR"] = os.path.join(HERE, "voz_d1")
sys.path.insert(0, HERE)
import importlib.util
_spec = importlib.util.spec_from_file_location("R", os.path.join(HERE, "..", "taller-pov", "render.py")); R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
from PIL import Image, ImageDraw, ImageFilter
import art as A
from art import font, F_ANTON, F_BAL, F_AND, GRUEN, GOLD, ROT, W, H
TMP = os.path.join(HERE, "tmp_d1"); os.makedirs(TMP, exist_ok=True); FPS = 30
ease, clamp, back = R.ease, R.clamp, R.back

# ---------------------------------------------------------------- tiempos (entero de segundos, corte justo tras la última palabra)
R.GAP.clear()
BASE = {"L1_nein_alleine": .12, "N1_hook": .12, "O1_oma_regel": .3, "N2_zwanzigster": .3, "L6_dann_schreib": .25, "N3_erster": .4, "F2_pfannkuchen": .4, "L2_gar_nicht": .15,
        "N4_zweiter": .35, "L3_geht_nicht": .3, "L4_p_wie_pony": .4, "M1_schoenes_p": .3, "F3_nur_ein_buchstabe": .3, "N7_still": .45, "L5_reicht_p": .35, "M2_christkind": .3,
        "F5_heimlich": .4, "N8_finn_bietet": .4, "N9_kommentiere": .3}
FLEX = ("N1_hook", "O1_oma_regel", "N2_zwanzigster", "N3_erster", "N4_zweiter", "N7_still", "N8_finn_bietet", "L4_p_wie_pony")
COLA = .15; LAST = "N9_kommentiere"
R.GAP.update(BASE); _tl, _ = R.timeline(); _fin = _tl[LAST][1] - .1 + COLA
OBJ = float(math.ceil(_fin)); _extra = (OBJ - COLA) - (_tl[LAST][1] - .1)
for _k in FLEX: R.GAP[_k] = BASE[_k] + _extra / len(FLEX)
R.TL, R.TOTAL = R.timeline(); R.TL = {k: (a - .1, b - .1) for k, (a, b) in R.TL.items()}; R.TOTAL = OBJ
TL, TOTAL = R.TL, R.TOTAL; S, E = R.S, R.E; LINEAS = R.LINEAS
IDS = [l[0] for l in LINEAS]; WHO = {l[0]: l[1] for l in LINEAS}
def WI(lid, i):
    cap = [x for x in LINEAS if x[0] == lid][0][3].split(); return R.word_times(lid, cap)[i][0]
def talk(lid, T): return S(lid) <= T < E(lid)
def span(lid):
    i = IDS.index(lid); a = 0.0 if i == 0 else S(lid) - (S(lid) - E(IDS[i - 1])) / 2
    b = TOTAL if i == len(IDS) - 1 else E(lid) + (S(IDS[i + 1]) - E(lid)) / 2
    return a, b

# ---------------------------------------------------------------- subtítulos (zona segura: centrados, y=1372)
def chunks():
    out = []
    for lid, who, tts, cap in LINEAS:
        words = cap.split(); times = R.word_times(lid, words); groups, cur = [], []
        for i, w in enumerate(words):
            cur.append(i)
            if sum(len(words[x].strip("*")) + 1 for x in cur) >= 11 or w.rstrip("*").endswith((".", ",", ":", "?", "!", "…")): groups.append(cur); cur = []
        if cur: groups.append(cur)
        for g in groups: out.append((times[g[0]][0], times[g[-1]][1], [(words[i].replace("*", "").rstrip(":").upper().replace("ß", "SS"), times[i], "*" in words[i]) for i in g], who, lid))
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
                d.text((x + wd / 2, cy), p, font=font(F_ANTON, size * k), fill=(255, 224, 92) if star else (255, 255, 255), anchor="mm", stroke_width=11, stroke_fill=(10, 52, 44))
            x += wd + sp
        return

# ---------------------------------------------------------------- barra superior
def _barra():
    K = 3; w, h = 720, 112; im = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im); k = lambda *v: tuple(int(x * K) for x in v)
    d.rounded_rectangle(k(0, 0, w, h), 56 * K, fill=(22, 96, 76, 245), outline=(255, 255, 255, 255), width=4 * K)
    d.ellipse(k(10, 10, 102, 102), fill=(255, 208, 80, 255), outline=(255, 255, 255, 255), width=4 * K); A.stern(d, 56 * K, 56 * K, 40 * K, (255, 240, 170, 255))
    d.text(k(56, 58), "1", font=font(F_ANTON, 54 * K), fill=(20, 80, 60, 255), anchor="mm")
    d.text(k(122, 34), "TAG 1 VON 30", font=font(F_ANTON, 44 * K), fill=(255, 255, 255, 255), anchor="lm")
    d.text(k(122, 80), "LENA SCHREIBT ALLEINE", font=font(F_AND, 27 * K), fill=(214, 255, 232, 255), anchor="lm")
    im = im.resize((w, h), Image.LANCZOS); pad = 22; o = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    a = Image.new("L", o.size, 0); a.paste(im.split()[3].point(lambda v: v * 80 // 255), (pad, pad + 7)); a = a.filter(ImageFilter.GaussianBlur(8)); o.paste((0, 0, 0, 255), (0, 0), a); o.alpha_composite(im, (pad, pad)); return o
BARRA = _barra(); T_HUD = S("L1_nein_alleine") - .1
def draw_hud(c, T):
    if T < T_HUD: return
    y = int(150 - 320 * (1 - ease((T - T_HUD) / .35))); x = (W - BARRA.width) // 2
    if y >= 0: c.alpha_composite(BARRA, (x, y))
    elif -y < BARRA.height: c.alpha_composite(BARRA, (x, 0), (0, -y, BARRA.width, BARRA.height))
_rn = random.Random(11); FLAKES = [(_rn.random() * W, _rn.random() * H, _rn.uniform(5, 13), _rn.uniform(60, 150), _rn.uniform(0, 6.28)) for _ in range(70)]
def draw_snow(c, T):
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    for x, y, r, v, ph in FLAKES: px = (x + 40 * math.sin(T * .9 + ph)) % W; py = (y + v * T) % H; d.ellipse((px - r, py - r, px + r, py + r), fill=(255, 255, 255, 190))
    c.alpha_composite(o)

# ---------------------------------------------------------------- personajes
KIND_OF = {"L": "lena", "F": "finn", "M": "mama", "O": "oma"}
EXPR = {  # línea -> {personaje: expresión}
 "F1_gib_her": {"lena": "shout", "finn": "angry"}, "L1_nein_alleine": {"lena": "shout", "finn": "angry"}, "N1_hook": {"lena": "angry", "finn": "smile"},
 "O1_oma_regel": {"oma": "focus", "lena": "sad", "finn": "neutral"}, "L6_dann_schreib": {"lena": "angry"}, "N3_erster": {"lena": "focus", "finn": "smile"},
 "F2_pfannkuchen": {"finn": "laugh", "lena": "angry"}, "L2_gar_nicht": {"lena": "angry", "finn": "laugh"}, "N4_zweiter": {"lena": "sad"}, "L3_geht_nicht": {"lena": "sad"},
 "L4_p_wie_pony": {"lena": "focus"}, "M1_schoenes_p": {"mama": "smile", "lena": "hope"}, "F3_nur_ein_buchstabe": {"finn": "angry", "lena": "sad"}, "N7_still": {"lena": "sad"},
 "L5_reicht_p": {"lena": "hope"}, "M2_christkind": {"mama": "smile", "lena": "hope"}, "F5_heimlich": {"finn": "sneak", "lena": "hope"}, "N8_finn_bietet": {"finn": "sneak", "lena": "sad"}, "N9_kommentiere": {"lena": "neutral", "finn": "sneak"}}
def cur_line(T):
    for l in IDS:
        a, b = span(l)
        if a <= T < b: return l
    return IDS[-1]
def char(c, kind, T, cx, cy, s, expr=None, rot=0.0, bob=1.0):
    lid = cur_line(T); ex = expr or EXPR.get(lid, {}).get(kind, "neutral"); mo = 0
    if KIND_OF.get(WHO[lid]) == kind and talk(lid, T):
        v = math.sin(T * 13) * (.6 + .4 * math.sin(T * 3.1)); mo = 2 if v > .45 else (1 if v > -.1 else 0)
    spr = A.bust(kind, ex, mo); y = cy + bob * 7 * math.sin(T * 5 + (0 if kind == "lena" else 2)); sx = spr.resize((int(spr.width * s), int(spr.height * s)), Image.BILINEAR)
    if rot: sx = sx.rotate(rot, resample=Image.BILINEAR, expand=True)
    c.alpha_composite(sx, (int(cx - sx.width / 2), int(y - sx.height / 2)))
def spr(c, im, cx, cy, s=1.0, rot=0, alpha=1.0):
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
    if rot: im = im.rotate(rot, resample=Image.BILINEAR, expand=True)
    if alpha < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def mao(c, tip_x, tip_y, s=1.0):
    h, T = A.hand_write(); h2 = h.resize((int(h.width * s), int(h.height * s)), Image.BILINEAR); c.alpha_composite(h2, (int(tip_x - T[0] * s), int(tip_y - T[1] * s)))
def tisch(c, y=1440):
    d = ImageDraw.Draw(c); d.rectangle((0, y, W, H), fill=(176, 122, 80)); d.rectangle((0, y, W, y + 18), fill=(214, 164, 116))
    for i in range(1, 6): d.line((0, y + 18 + i * 90, W, y + 18 + i * 90), fill=(154, 104, 66), width=4)
def holz():
    im = Image.new("RGB", (W, H), (176, 122, 80)); d = ImageDraw.Draw(im)
    for y in range(0, H, 120): d.line((0, y, W, y), fill=(156, 104, 66), width=4)
    return im.convert("RGBA")
HOLZ = holz()
def cam(bg, T, t0, t1, k, fx=.5, fy=.5, z=(1.2, 1.4)):
    u = (T - t0) / max(.1, t1 - t0); z0, z1 = z if k % 2 == 0 else z[::-1]; zz = z0 + (z1 - z0) * u; bw, bh = W / zz, H / zz
    px = (.08 if k % 2 == 0 else -.08) * (u - .5)
    x0 = clamp(fx + px - bw / 2 / W) * W if False else max(0, min(W - bw, (fx + px) * W - bw / 2)); y0 = max(0, min(H - bh, fy * H - bh / 2))
    return bg.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + bw, y0 + bh)).convert("RGBA")
def stube(): return A.bg_stube(True)

# ---------------------------------------------------------------- planos
def sh_tug(T, t0, t1, k, lid):
    c = cam(stube(), T, t0, t1, k, .5, .5, (1.25, 1.45)); u = (T - t0); sh = 14 * math.sin(T * 16)
    p, _ = A.papier(""); spr(c, p, 540 + sh * (1 if lid == "F1_gib_her" else 2.4), 1120, .5, -8 + sh * .3)
    char(c, "lena", T, 270, 1250, .8, rot=5); char(c, "finn", T, 810 + (-40 if lid == "N1_hook" else 0), 1230, .84, rot=-5 + sh * .1); return c
def sh_close(kind, bgfn=None):
    def f(T, t0, t1, k, lid):
        c = cam(stube(), T, t0, t1, k, .45, .5, (1.5, 1.7)); c.alpha_composite(Image.new("RGBA", (W, H), (255, 238, 214, 54)))
        sh = 5 * math.sin(T * 40) if (lid in ("L1_nein_alleine", "L2_gar_nicht") and kind == "lena") else 0
        char(c, kind, T, 540 + sh, 960, 1.22, rot=sh * .2); tisch(c); return c
    return f
def sh_two(T, t0, t1, k, lid):
    c = cam(stube(), T, t0, t1, k, .4, .5, (1.3, 1.5)); char(c, "lena", T, 300, 1180, .8, rot=4); char(c, "finn", T, 780, 1200, .8, rot=-4)
    if lid == "N8_finn_bietet":
        u = back((T - t0) / .4); spr(c, A.papier("")[0], 540, 1500, .34, -4); h, tp = A.hand_write(); mao(c, 640 - 60 * u, 1380, .5)
    return c
def sh_papier(version):
    def f(T, t0, t1, k, lid):
        c = HOLZ.copy(); a, b = S(lid), E(lid); zoom = 1.0 + .05 * (T - t0) / max(.1, t1 - t0)
        if version == 1:
            prog = clamp((T - a - .2) / max(.5, (b - a) - .6)); p, tip = A.papier("PONI", prog if prog < 1 else None, seed=1, jit=1.6)
        elif version == 3:
            prog = clamp((T - a - .1) / max(.5, (b - a) - .5)) if lid == "L4_p_wie_pony" else 1; p, tip = A.papier("P", prog if prog < 1 else None, seed=7, jit=.35, big=True)
        else: p, tip = A.papier("")
        spr(c, p, 540, 900, .98 * zoom, 0); tx, ty = 540 + (tip[0] - 490) * .98 * zoom, 900 + (tip[1] - 550) * .98 * zoom
        writing = (version == 1 and T < b - .3) or (version == 3 and lid == "L4_p_wie_pony" and clamp((T - a - .1) / max(.5, (b - a) - .5)) < 1)
        if writing: mao(c, tx, ty + 3 * math.sin(T * 30), .9)
        elif version == 3:
            d = ImageDraw.Draw(c); A.stern(d, 860, 560, 70 * (1 + .08 * math.sin(T * 8)), GOLD)
        return c
    return f
def sh_blank(T, t0, t1, k, lid):
    c = HOLZ.copy(); p, _ = A.papier(""); spr(c, p, 540, 900, .98 * (1 + .05 * (T - t0) / max(.1, t1 - t0))); return c
def sh_crumple(T, t0, t1, k, lid):
    c = HOLZ.copy(); u = clamp((T - t0) / 1.2); p, _ = A.papier("PONI", seed=2, jit=2.0); s = .98 - .6 * ease(u); spr(c, p, 540, 900 + 200 * u, s, 40 * u)
    d = ImageDraw.Draw(c)
    if u > .8:
        for i in range(5): a = i * 1.26 + T; d.line((540 + 120 * math.cos(a), 1100 + 120 * math.sin(a), 540 + 180 * math.cos(a), 1100 + 180 * math.sin(a)), fill=(255, 255, 255), width=8)
    return c
def sh_lena_sad(T, t0, t1, k, lid):
    c = cam(stube(), T, t0, t1, k, .5, .5, (1.5, 1.75)); c.alpha_composite(Image.new("RGBA", (W, H), (30, 30, 70, 70))); char(c, "lena", T, 540, 960, 1.22, "sad"); tisch(c); return c
def sh_kalender(T, t0, t1, k, lid):
    c = cam(stube(), T, t0, t1, k, .5, .5, (1.45, 1.5)); c.alpha_composite(Image.new("RGBA", (W, H), (20, 40, 40, 130)))
    wi = WI("N2_zwanzigster", 3); spr(c, A.adventskalender(T, wi), 540, 830, .98 * back((T - t0) / .4)); return c
def sh_fenster(T, t0, t1, k, lid):
    c = cam(A.bg_fenster(), T, t0, t1, k, .5, .55, (1.2, 1.4)); u = ease((T - t0) / .5)
    spr(c, A.brief(), 540, 1080 + 260 * (1 - u), .9 * back((T - t0) / .4), -5); d = ImageDraw.Draw(c)
    return c
def sh_split(T, t0, t1, k, lid):
    c = cam(stube(), T, t0, t1, k, .5, .5, (1.3, 1.35)); c.alpha_composite(Image.new("RGBA", (W, H), (10, 30, 30, 160))); d = ImageDraw.Draw(c)
    wf, wa = WI(lid, 1), WI(lid, 3)
    for name, col, xs, left in (("FINN", (60, 156, 108), 70, 1), ("ALLEINE", (250, 188, 62), 550, 0)):
        ys, w, h = 320, 400, 940; wi = wf if left else wa; lit = T >= wi - .05
        d.rounded_rectangle((xs, ys, xs + w, ys + h), 40, fill=(255, 250, 240) if lit else (60, 70, 72), outline=col if lit else (110, 120, 120), width=10)
        sub = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if left: char(sub, "finn", T, xs + w / 2, 760, .5, "sneak", bob=0); spr(sub, A.papier("PONI", seed=1, jit=1.2)[0], xs + w / 2, 1010, .22, 4); mao(sub, xs + 120, 1030, .4)
        else: char(sub, "lena", T, xs + w / 2, 760, .5, "hope", bob=0); spr(sub, A.papier("P", seed=7, jit=.35, big=True)[0], xs + w / 2, 1010, .22, -4); mao(sub, xs + 250, 1030, .4)
        if not lit: sub.putalpha(sub.getchannel("A").point(lambda v: int(v * .35)))
        c.alpha_composite(sub)
        if lit:
            u = max(.01, back((T - wi + .05) / .25)); ww, hh = 370 * u, 120 * u; cx, cy = xs + w / 2, 1190
            d.rounded_rectangle((cx - ww / 2, cy - hh / 2, cx + ww / 2, cy + hh / 2), 30, fill=col, outline=(255, 255, 255), width=6)
            d.text((cx, cy + 4), name, font=font(F_ANTON, (72 if left else 62) * u), fill=(255, 255, 255) if left else (60, 40, 20), anchor="mm")
        else:
            cx, cy = xs + w / 2, 1190; d.rounded_rectangle((cx - 185, cy - 60, cx + 185, cy + 60), 30, fill=(70, 80, 82), outline=(120, 130, 130), width=6)
            d.text((cx, cy + 4), name, font=font(F_ANTON, 72 if left else 62), fill=(150, 160, 160), anchor="mm")
    d.line((510, 320, 510, 1260), fill=(255, 255, 255), width=8)
    z = 1 + .03 * clamp((T - t0) / max(.1, t1 - t0)); bw, bh = W / z, H / z; return c.resize((W, H), Image.BILINEAR, box=((W - bw) / 2, (H - bh) / 2, (W + bw) / 2, (H + bh) / 2))

SPEC = {"F1_gib_her": [sh_tug], "L1_nein_alleine": [sh_close("lena")], "N1_hook": [sh_tug, sh_close("finn"), sh_two], "O1_oma_regel": [sh_close("oma"), sh_blank, sh_close("oma")],
        "N2_zwanzigster": [sh_kalender, sh_fenster], "L6_dann_schreib": [sh_close("lena")], "N3_erster": [sh_papier(1), sh_papier(1)], "F2_pfannkuchen": [sh_close("finn")],
        "L2_gar_nicht": [sh_close("lena")], "N4_zweiter": [sh_crumple, sh_lena_sad], "L3_geht_nicht": [sh_lena_sad], "L4_p_wie_pony": [sh_papier(3)],
        "M1_schoenes_p": [sh_close("mama"), sh_papier(3)], "F3_nur_ein_buchstabe": [sh_close("finn")], "N7_still": [sh_lena_sad, sh_lena_sad], "L5_reicht_p": [sh_close("lena")],
        "M2_christkind": [sh_close("mama")], "F5_heimlich": [sh_close("finn")], "N8_finn_bietet": [sh_two, sh_close("lena")], "N9_kommentiere": [sh_split]}
def build_shots():
    out = []
    for lid in IDS:
        a, b = span(lid); n = max(1, math.ceil((b - a) / 2.45)); fs = SPEC[lid]
        if lid == "N9_kommentiere": n = 1
        for i in range(n): out.append((a + (b - a) * i / n, a + (b - a) * (i + 1) / n, fs[i % len(fs)], i, lid))
    return out
SHOTS = build_shots(); SHOTS[-1] = (SHOTS[-1][0], TOTAL, *SHOTS[-1][2:])
def frame(T):
    for t0, t1, fn, k, lid in SHOTS:
        if t0 <= T < t1 or (fn is SHOTS[-1][2] and t1 == TOTAL and T >= t0): break
    c = fn(T, t0, t1, k, lid)
    if T - t0 < .12 and t0 > 0: c.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(120 * (1 - (T - t0) / .12)))))
    if lid != "N9_kommentiere": draw_snow(c, T)
    draw_hud(c, T); draw_caption(c, T); return c.convert("RGB")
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
