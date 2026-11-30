import sys, math, subprocess, random
import numpy as np
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import make_vida_2d as M
import edits3 as E

W, H, FPS = M.W, M.H, M.FPS
T, DUR, WORDS = M.T, M.DUR, M.WORDS
fred, eb, eo = M.fred, M.eb, M.eo
norm = M.norm
BND = E.BND
at = M.at
NAVY = (28, 32, 92)
PF = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
MF = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


@lru_cache(None)
def pop(s):
    return ImageFont.truetype(PF, s)


@lru_cache(None)
def mono(s):
    return ImageFont.truetype(MF, s)


def new():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def lerp(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


def head_sp(mood):
    if mood != "worried":
        return M.baby_s(mood, 640)
    return _worried()


@lru_cache(None)
def _worried():
    from bebes6b import head
    S = Image.new("RGBA", (760, 560), (0, 0, 0, 0))
    d = ImageDraw.Draw(S)
    head(d, 380, 250, 210, M.SKc, eyes="sparkle", mouth="cat")
    for dx, a in [(-18, 200), (0, 230), (18, 260)]:
        d.arc((350 + dx, 20, 410 + dx, 80), a, a + 200, fill=M.HAIR, width=9)
    d.line((300, 218, 362, 192), fill=M.HAIR, width=11)
    d.line((398, 192, 460, 218), fill=M.HAIR, width=11)
    return S


def widx(t0, t1):
    return [j for j, w in enumerate(WORDS) if t0 - 0.06 <= w["inicio"] < t1 - 0.02]


def tok(j):
    return WORDS[j]["p"].strip(" .,;:…")


def cap_first(s):
    return s


# =====================================================================
# R1  TIPOGRAFÍA CINÉTICA
# =====================================================================
n1, n2, n3 = at("ni", 1), at("ni", 2), at("ni", 3)
SI = at("si")
SERA = at("sera")
PH = [
    (0, T["b"], (255, 205, 50), NAVY, "hook"),
    (T["b"], T["s2"], (110, 195, 255), NAVY, "born"),
    (T["s2"], n1, (255, 150, 170), NAVY, "nothing"),
    (n1, n2, (150, 110, 240), (255, 255, 255), "slam"),
    (n2, n3, (255, 160, 60), NAVY, "slam"),
    (n3, T["s4"], (60, 200, 170), NAVY, "slam"),
    (T["s4"], SI, (255, 100, 150), (255, 255, 255), "owners"),
    (SI, T["s5"], NAVY, (255, 255, 255), "follow"),
    (T["s5"], T["mala"], (130, 220, 160), NAVY, "majority"),
    (T["mala"], T["s6"], (120, 40, 90), (255, 255, 255), "bad"),
    (T["s6"], T["vota"] - 0.1, (110, 170, 255), (255, 255, 255), "split"),
    (T["vota"] - 0.1, T["s7"], (255, 255, 255), NAVY, "poll"),
    (T["s7"], SERA, (255, 232, 150), NAVY, "comment"),
    (SERA, T["s8"], (255, 205, 50), NAVY, "name"),
    (T["s8"], 1e9, NAVY, (255, 255, 255), "night"),
]


def stack(fr, t, ws, t0, size, cy, col, sh=None, skip=()):
    ws = [j for j in ws if norm(WORDS[j]["p"]) not in skip]
    if not ws:
        return
    toks = [tok(j).upper() for j in ws]
    s = size
    while True:
        f = pop(s)
        lines, cur, cw = [], [], 0
        for k, x in enumerate(toks):
            wl = f.getlength(x)
            if cur and cw + wl + 24 > 900:
                lines.append(cur); cur, cw = [], 0
            cur.append(k); cw += wl + 24
        lines.append(cur)
        if len(lines) * s * 1.12 <= 640 or s <= 60:
            break
        s -= 6
    lh = s * 1.12
    y0 = cy - len(lines) * lh / 2 + lh / 2
    sh = sh or tuple(int(v * 0.55) for v in col) if col != (255, 255, 255) else (0, 0, 0, 90)
    for li, ln in enumerate(lines):
        tw = sum(f.getlength(toks[k]) for k in ln) + 24 * (len(ln) - 1)
        x = 540 - tw / 2
        for k in ln:
            wl = f.getlength(toks[k])
            st = WORDS[ws[k]]["inicio"]
            if t >= st - 0.02:
                kk = eb((t - st) / 0.22)
                im = Image.new("RGBA", (int(wl) + 60, int(s * 1.5)), (0, 0, 0, 0))
                d = ImageDraw.Draw(im)
                bb = f.getbbox(toks[k])
                cx, cyy = im.width // 2, im.height // 2
                d.text((cx + 0, cyy + 9), toks[k], font=f, fill=(0, 0, 0, 70), anchor="mm")
                d.text((cx, cyy), toks[k], font=f, fill=col, anchor="mm")
                im = im.resize((max(1, int(im.width * kk)), max(1, int(im.height * kk))), Image.LANCZOS)
                im = im.rotate(((k * 7 + li * 3) % 5 - 2) * 1.4 * (1 - min(1, (t - st) / 0.4)), resample=Image.BICUBIC)
                fr.alpha_composite(im, (int(x + wl / 2 - im.width / 2), int(y0 + li * lh - im.height / 2)))
            x += wl + 24


def rays(fr, t, cx, cy, col, a=50):
    lay = new()
    d = ImageDraw.Draw(lay)
    for k in range(16):
        a0 = k * 22.5 + t * 14
        d.pieslice((cx - 1500, cy - 1500, cx + 1500, cy + 1500), a0, a0 + 11, fill=col + (a,))
    fr.alpha_composite(lay)


def r1(t):
    pi = next(i for i, p in enumerate(PH) if t < p[1])
    t0, t1, bg, tc, kind = PH[pi]
    lt = t - t0
    fr = Image.new("RGBA", (W, H), bg + (255,))
    # wipe in from previous colour
    if pi > 0 and lt < 0.28:
        r = int(1900 * (1 - eo(lt / 0.28)))
        prev = Image.new("RGBA", (W, H), PH[pi - 1][2] + (255,))
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).rectangle((0, 0, W, H), fill=255)
        ImageDraw.Draw(m).ellipse((540 - (1900 - r), 1250 - (1900 - r), 540 + (1900 - r), 1250 + (1900 - r)), fill=0)
        fr.paste(prev, (0, 0), m)
    ws = widx(t0, t1)
    place = M.place
    if kind == "hook":
        rays(fr, t, 540, 1150, (255, 255, 255), 55)
        d = ImageDraw.Draw(fr)
        xs = [150, 345, 540, 735, 930]
        lab = ["Bebé", "Niño", "Joven", "Adulto", "Abuelo"]
        d.line((xs[0], 960, xs[0] + 780 * eo(t / 1.2), 960), fill=NAVY, width=10)
        for k, x in enumerate(xs):
            if t < 0.5 + k * 0.1:
                continue
            r = int(34 * eb((t - 0.5 - k * 0.1) / 0.25))
            d.ellipse((x - r, 960 - r, x + r, 960 + r), fill=NAVY if k else (255, 255, 255), outline=NAVY, width=7)
            d.text((x, 1020), lab[k], font=fred(30, 700), fill=NAVY, anchor="mm")
        place(fr, M.baby_s("happy", 560), 540, 1290 + math.sin(t * 3) * 8, eb(t / 0.25), shadow=False)
        stack(fr, t, ws, t0, 150, 520, tc)
    elif kind == "born":
        rays(fr, t, 540, 1150, (255, 255, 255), 70)
        stack(fr, t, ws, t0, 150, 520, tc)
        k = eb(lt / 0.3) * 0.8
        place(fr, head_sp("open" if lt < 1 else "happy"), 540, 1040 + math.sin(t * 2) * 5, k, shadow=False)
        place(fr, M.bassinet_front(), 540, 1272, 0.8, shadow=False)
    elif kind == "nothing":
        stack(fr, t, ws, t0, 150, 520, tc)
        for k in range(5):
            a = t * 1.2 + k * 1.26
            x, y = 540 + math.cos(a) * 330, 1130 + math.sin(a) * 120
            ImageDraw.Draw(fr).text((x, y), "?", font=pop(110), fill=(255, 255, 255), anchor="mm")
        place(fr, M.baby_s("worried", 520), 540, 1320, eb(lt / 0.3), shadow=False)
    elif kind == "slam":
        sh = math.sin(lt * 70) * 14 * max(0, 1 - lt / 0.25)
        d = ImageDraw.Draw(fr)
        d.text((540 + sh, 1120), "?", font=pop(760), fill=tuple(min(255, v + 40) for v in bg), anchor="mm")
        stack(fr, t, ws, t0, 190, 560, tc)
        place(fr, M.baby_s("worried", 400), 540, 1330, eb(lt / 0.3), shadow=False)
    elif kind == "owners":
        stack(fr, t, ws, t0, 140, 480, tc)
        k = eb((t - at("dueno") + 0.1) / 0.3) if t > at("dueno") - 0.1 else 0.0
        if k > 0:
            place(fr, M.heart3d(420), 540, 1010, k * (1 + 0.05 * math.sin(t * 8)), shadow=False)
            for q in range(10):
                ph = ((t - at("dueno")) * 0.9 + q / 10) % 1
                place(fr, M.heart3d(46), 540 + math.cos(q * 1.9) * (260 + 120 * ph), 1010 - ph * 420 + math.sin(q) * 90, 1 - ph, shadow=False)
        place(fr, M.baby_s("happy", 360), 540, 1370, 1.0, shadow=False)
    elif kind == "follow":
        stack(fr, t, ws, t0, 130, 470, tc)
        press = max(0, 1 - abs(t - at("sigues")) / 0.2) if abs(t - at("sigues")) < 0.2 else 0
        b = M.glass_panel(560, 150, r=75, fill=(255, 70, 100, 255))
        ImageDraw.Draw(b).text((280, 78), "+ SEGUIR", font=pop(64), fill=(255, 255, 255), anchor="mm")
        place(fr, b, 540, 900, eb(lt / 0.3) * (1 - 0.1 * press))
        d = ImageDraw.Draw(fr)
        if t > at("sigues"):
            kk = eb((t - at("sigues")) / 0.3)
            d.polygon([(540 - 40 * kk, 1000), (540 + 40 * kk, 1000), (540, 1060 * 1.0 + 0)], fill=(255, 212, 80))
            place(fr, M.baby_s("happy", 400), 540, 1300, kk, shadow=False)
            chip = M.glass_panel(360, 90, r=45, fill=(255, 212, 80, 255))
            ImageDraw.Draw(chip).text((180, 46), "DUEÑO", font=pop(52), fill=NAVY, anchor="mm")
            place(fr, chip, 540, 1480 - 120, kk)
    elif kind == "majority":
        stack(fr, t, ws, t0, 120, 440, tc)
        d = ImageDraw.Draw(fr)
        g = eo(lt / 1.2)
        d.rounded_rectangle((230, 1450 - 520 * g, 450, 1450), 24, fill=(40, 170, 110))
        d.rounded_rectangle((630, 1450 - 190 * g, 850, 1450), 24, fill=(190, 200, 205))
        d.text((340, 1450 - 520 * g - 50), "MAYORÍA", font=pop(40), fill=NAVY, anchor="mm")
        d.line((120, 1452, 960, 1452), fill=NAVY, width=8)
        if g > 0.9:
            place(fr, M.heart3d(120), 340, 1450 - 520 * g - 150, eb((g - 0.9) / 0.1))
    elif kind == "bad":
        sh = math.sin(t * 40) * 8
        stack(fr, t, ws, t0, 130, 470, tc)
        a = int(120 + 120 * math.sin(t * 9))
        ImageDraw.Draw(fr).text((540, 1000), "!", font=pop(520), fill=(255, 90, 90, 255), anchor="mm")
        place(fr, M.baby_s("worried", 620), 540 + sh, 1260, 1.0, shadow=False)
    elif kind == "split":
        d = ImageDraw.Draw(fr)
        hl_n = T["nino"] - 0.1 <= t <= T["nino"] + 0.8
        hl_a = T["nina"] - 0.1 <= t <= T["nina"] + 0.8
        d.polygon([(560, 0), (W, 0), (W, H), (520, H)], fill=(255, 140, 180))
        if hl_n:
            d.polygon([(0, 0), (560, 0), (520, H), (0, H)], fill=(150, 195, 255))
        if hl_a:
            d.polygon([(560, 0), (W, 0), (W, H), (520, H)], fill=(255, 170, 205))
        stack(fr, t, ws, t0, 110, 400, (255, 255, 255), skip=("nino", "o", "nina"))
        for x, col, lab, hl, key in [(260, M.BLUE, "NIÑO", hl_n, "nino"), (800, M.PINK, "NIÑA", hl_a, "nina")]:
            if t > T[key] - 0.2:
                k = eb((t - T[key] + 0.2) / 0.35) * (1.15 if hl else 1.0)
                place(fr, M.onesie(col), x, 740, k * 1.25, rot=math.sin(t * 4 + x) * 4 if hl else 0, pivot_top=True)
                ImageDraw.Draw(fr).text((x, 1300), lab, font=pop(96), fill=(255, 255, 255), anchor="mm", stroke_width=0)
        place(fr, M.baby_s("open" if t < T["nina"] + 0.8 else "happy", 330), 540, 1450, 1.0)
    elif kind == "poll":
        stack(fr, t, ws, t0, 130, 440, tc)
        d = ImageDraw.Draw(fr)
        for k, (col, lab, pct) in enumerate([(M.BLUE, "NIÑO", 0.58), (M.PINK, "NIÑA", 0.42)]):
            y = 800 + k * 190
            kk = eo((lt - 0.1 * k) / 0.6)
            d.rounded_rectangle((120, y, 900, y + 140), 36, fill=(238, 238, 246))
            fw = int(780 * (pct + 0.04 * math.sin(t * 3 + k)) * kk)
            if fw > 72:
                d.rounded_rectangle((120, y, 120 + fw, y + 140), 36, fill=col)
            d.text((170, y + 70), lab, font=pop(60), fill=NAVY if fw < 300 else (255, 255, 255), anchor="lm")
        place(fr, M.baby_s("happy", 330), 540, 1330, 1.0)
    elif kind == "comment":
        stack(fr, t, ws, t0, 100, 400, tc)
        d = ImageDraw.Draw(fr)
        cols = [(255, 150, 170), (120, 190, 255), (150, 220, 160)]
        for k in range(3):
            y = 760 + k * 190
            kk = eb((lt - 0.4 - 0.35 * k) / 0.4)
            if kk <= 0:
                continue
            row = Image.new("RGBA", (860, 160), (0, 0, 0, 0))
            rd = ImageDraw.Draw(row)
            win = k == 0 and t > T["mas"] - 0.2
            rd.rounded_rectangle((0, 0, 859, 159), 36, fill=(255, 255, 255), outline=(255, 190, 40) if win else (230, 225, 235), width=8 if win else 3)
            rd.ellipse((24, 30, 124, 130), fill=cols[k])
            rd.rounded_rectangle((150, 44, 560, 70), 13, fill=(210, 205, 220))
            rd.rounded_rectangle((150, 90, 460 - 60 * k, 116), 13, fill=(230, 226, 236))
            hh = M.heart3d(64)
            row.alpha_composite(hh, (700, 40))
            rd.rounded_rectangle((770, 56, 770 + (60 if win else 28), 84), 8, fill=(255, 100, 130) if win else (210, 205, 220))
            place(fr, row, 540, y + 80, kk)
        place(fr, M.baby_s("happy", 260), 540, 1380, 1.0)
    elif kind == "name":
        stack(fr, t, ws, t0, 120, 460, tc)
        pl = M.glass_panel(820, 260, r=60)
        pd = ImageDraw.Draw(pl)
        pd.text((410, 70), "SU NOMBRE", font=pop(44), fill=(160, 120, 170), anchor="mm")
        pd.text((410, 175), "¿?", font=pop(130), fill=NAVY, anchor="mm")
        place(fr, pl, 540, 960, eb(lt / 0.4))
        place(fr, M.heart3d(180), 540, 1210, eb((lt - 0.2) / 0.4) * (1 + 0.08 * abs(math.sin(t * 6))))
        place(fr, M.baby_s("happy", 260), 540, 1400, 1.0)
    else:
        d = ImageDraw.Draw(fr)
        for k, (x, y, r) in enumerate([(120, 600, 7), (900, 700, 9), (260, 880, 6), (800, 960, 8), (80, 1100, 6), (960, 520, 7)]):
            rr = r + 2 * math.sin(t * 2 + k)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 244, 205))
        d.ellipse((740, 880, 900, 1040), fill=(255, 244, 205)); d.ellipse((790, 860, 940, 1010), fill=NAVY)
        stack(fr, t, ws, t0, 120, 640, tc)
        place(fr, head_sp("sleep"), 540, 1130 + math.sin(t * 1.6) * 5, 0.8, shadow=False)
        place(fr, M.bassinet_front(), 540, 1362, 0.8, shadow=False)
    return fr.convert("RGB")


# =====================================================================
# R2  VIAJE (parallax)
# =====================================================================
XS = [i * 1300 for i in range(8)]
SKY = [((255, 206, 170), (255, 238, 214)), ((150, 214, 255), (226, 244, 255)), ((190, 214, 240), (240, 236, 250)), ((255, 170, 210), (255, 224, 236)),
       ((84, 88, 126), (150, 142, 172)), ((176, 226, 255), (255, 236, 246)), ((255, 214, 130), (255, 240, 206)), ((26, 30, 86), (96, 72, 142))]
GRASS = [(150, 215, 160)] * 4 + [(110, 150, 130)] + [(150, 215, 160)] * 2 + [(54, 70, 120)]


def camx(t):
    i = E.scene_of(t)
    tt = t - BND[i]
    if i == 0:
        return 0 + 25 * t
    e = eo(tt / 1.0)
    return XS[i - 1] + (XS[i] - XS[i - 1]) * e + 25 * max(0, tt - 1.0)


def blend_scene(t, arr):
    i = E.scene_of(t)
    tt = t - BND[i]
    if i > 0 and tt < 1.0:
        e = eo(tt / 1.0)
        return tuple(lerp(arr[i - 1][k], arr[i][k], e) if isinstance(arr[i][k], tuple) else None for k in range(len(arr[i]))) if isinstance(arr[i], tuple) and isinstance(arr[i][0], tuple) else lerp(arr[i - 1], arr[i], e)
    return arr[i]


def hill(d, cam, f, base, amp, per, col, ph=0):
    pts = [(0, H)]
    for x in range(0, W + 30, 30):
        pts.append((x, base - amp * math.sin((x + cam * f) / per + ph) - amp * 0.4 * math.sin((x + cam * f) / (per * 0.43) + ph * 2)))
    pts.append((W, H))
    d.polygon(pts, fill=col)


def sx(X, cam):
    return 540 + X - cam


def r2(t):
    cam = camx(t)
    i = E.scene_of(t)
    top, bot = blend_scene(t, SKY)
    gr = blend_scene(t, GRASS)
    y = np.linspace(0, 1, H)[:, None, None]
    img = np.array(top) * (1 - y) + np.array(bot) * y
    fr = Image.fromarray(np.broadcast_to(img, (H, W, 3)).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(fr, "RGBA")
    night = i == 7
    # sol/luna lejanos
    if night:
        d.ellipse((730, 560, 910, 740), fill=(255, 244, 205)); d.ellipse((790, 540, 960, 710), fill=(40, 40, 100))
        for k in range(30):
            xx, yy = (k * 197) % W, 380 + (k * 131) % 700
            r = 3 + 2 * math.sin(t * 2 + k)
            d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 250, 225))
    # nubes parallax
    for k in range(7):
        cx = ((k * 420 - cam * 0.22) % (W + 500)) - 250
        cy = 420 + (k * 97) % 420
        for dx, dy, r in [(-50, 0, 46), (0, -26, 60), (55, 0, 46), (0, 16, 50)]:
            d.ellipse((cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r), fill=(255, 255, 255, 120 if night else 210))
    hc = lambda c, a: tuple(int(v * a) for v in c)
    hill(d, cam, 0.25, 1060, 50, 260, hc(gr, 0.93) if not night else (40, 52, 104), 1)
    hill(d, cam, 0.5, 1110, 40, 210, hc(gr, 0.97) if not night else (46, 60, 114), 3)
    d.rectangle((0, 1150, W, H), fill=gr)
    # camino
    d.rectangle((0, 1190, W, 1340), fill=(240, 222, 190) if not night else (96, 90, 140))
    for k in range(-2, 12):
        xx = k * 160 - (cam % 160)
        d.rounded_rectangle((xx, 1262, xx + 80, 1274), 6, fill=(255, 255, 255, 150))
    # flores / arbustos parallax 1.0
    for k in range(-1, 10):
        xx = k * 170 - (cam % 170) + 40
        for q, c in enumerate([(255, 140, 170), (255, 214, 90), (170, 150, 255)]):
            fx = xx + q * 38
            fy = 1385 + (q % 2) * 30
            d.ellipse((fx - 11, fy - 11, fx + 11, fy + 11), fill=c if not night else tuple(int(v * 0.6) for v in c))
    # ---------- estaciones ----------
    lay = new()
    L = ImageDraw.Draw(lay)
    X = lambda k: sx(XS[k], cam)
    tt = t - BND[i]
    # 0: mojones
    x0 = X(0)
    labs = ["Bebé", "Niño", "Joven", "Adulto", "Abuelo"]
    L.line((x0 - 420, 540, x0 + 420, 560), fill=(150, 108, 80), width=5)
    for k in range(5):
        px = x0 - 390 + k * 195
        if t < 0.3 + k * 0.18:
            continue
        kk = eb((t - 0.3 - k * 0.18) / 0.3)
        r = int(52 * kk)
        lit = k == 0 or t > T["vida"] - 0.1
        L.line((px, 548, px, 580), fill=(150, 108, 80), width=4)
        L.ellipse((px - r, 630 - r, px + r, 630 + r), fill=(255, 212, 80) if lit else (255, 255, 255), outline=(150, 108, 80), width=6)
        if lit:
            L.text((px, 630), str(k + 1), font=fred(44), fill=NAVY, anchor="mm")
        L.text((px, 706), labs[k], font=fred(28, 700), fill=NAVY, anchor="mm")
    # 1: globos
    x1 = X(1)
    for k in range(6):
        ph = ((t * 0.18 + k / 6) % 1)
        bx = x1 + (-1) ** k * (260 + 40 * (k // 2)) + math.sin(t * 2 + k) * 12
        by = 1000 - ph * 640
        cc = [(255, 120, 160), (255, 214, 90), (120, 190, 255), (150, 220, 160), (190, 150, 255), (255, 160, 100)][k]
        L.line((bx, by + 56, bx, by + 190), fill=(150, 130, 130), width=3)
        L.ellipse((bx - 42, by - 52, bx + 42, by + 56), fill=cc)
        L.ellipse((bx - 24, by - 36, bx - 8, by - 16), fill=(255, 255, 255, 170))
    # 2: tablones colgantes
    x2 = X(2)
    for k, (lab, key) in enumerate([("NOMBRE:", "nombre"), ("FAMILIA:", "familia"), ("FUTURO:", "futuro")]):
        t0 = T[key] - 0.15
        if t < t0:
            continue
        kk = eb((t - t0) / 0.4)
        bw, bh = 560, 120
        bx, by = x2, 480 + k * 170
        sw = math.sin(t * 2.4 + k) * 12
        L.line((bx - 200, 400, bx - 200 + sw, by - bh / 2), fill=(150, 108, 80), width=6)
        L.line((bx + 200, 400, bx + 200 + sw, by - bh / 2), fill=(150, 108, 80), width=6)
        wood = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        wd = ImageDraw.Draw(wood)
        wd.rounded_rectangle((0, 0, bw - 1, bh - 1), 22, fill=(214, 176, 130), outline=(150, 108, 80), width=6)
        wd.text((40, bh / 2), lab, font=fred(52, 700), fill=(104, 70, 54), anchor="lm")
        wd.text((bw - 50, bh / 2), "???", font=fred(52, 700), fill=(214, 96, 76), anchor="rm")
        wood = wood.resize((int(bw * kk), max(1, int(bh * kk))), Image.LANCZOS).rotate(sw * 0.4, expand=True, resample=Image.BICUBIC)
        lay.alpha_composite(wood, (int(bx + sw - wood.width / 2), int(by - wood.height / 2)))
    # 3: multitud
    x3 = X(3)
    cols = [(255, 140, 170), (120, 190, 255), (255, 214, 90), (150, 220, 160), (190, 150, 255), (255, 160, 100)]
    n = 14
    for k in range(n):
        st = T["s4"] + 0.25 + k * (T["s5"] - T["s4"] - 0.7) / n
        if t < st:
            continue
        kk = eb((t - st) / 0.35)
        side = -1 if k % 2 == 0 else 1
        px = x3 + side * (330 + (k // 2) * 62 - (k // 4) * 0) + (0)
        px = x3 + side * (320 + (k // 2) * 40)
        if abs(px - x3) > 560:
            px = x3 + side * (330 + (k % 5) * 40)
        py = 1140 + (k % 3) * 22
        r = int(40 * kk)
        L.ellipse((px - r, py - r - 20, px + r, py + r - 20), fill=cols[k % 6])
        L.ellipse((px - 14, py - 34, px - 6, py - 22), fill=NAVY); L.ellipse((px + 6, py - 34, px + 14, py - 22), fill=NAVY)
        L.arc((px - 14, py - 28, px + 14, py - 8), 20, 160, fill=NAVY, width=4)
        hy = py - 90 - 14 * math.sin(t * 4 + k)
        lay.alpha_composite(M.heart3d(int(40 * kk) + 1), (int(px - 20 * kk), int(hy)))
    if i == 3:
        pan = M.glass_panel(760, 150, r=40)
        ImageDraw.Draw(pan).text((380, 78), "1 SEGUIDOR = 1 DUEÑO", font=fred(54, 700), fill=(170, 120, 160), anchor="mm")
        M.place(lay, pan, x3, 520, eb((t - T["s4"]) / 0.4))
    # 4: tormenta
    x4 = X(4)
    if i == 4 or (i == 5 and tt < 1.0):
        for q, (dx, dy, r) in enumerate([(-170, 0, 90), (0, -50, 120), (170, 0, 90), (0, 40, 110)]):
            L.ellipse((x4 + dx - r, 520 + dy - r, x4 + dx + r, 520 + dy + r), fill=(70, 72, 96, 245))
        for q in range(30):
            rx = x4 - 340 + (q * 59) % 680
            ry = 640 + ((t * 900 + q * 173) % 520)
            L.line((rx, ry, rx - 10, ry + 36), fill=(190, 215, 255, 200), width=4)
        if int(t * 3.1) % 3 == 0:
            L.polygon([(x4 + 10, 600), (x4 - 50, 820), (x4 - 5, 820), (x4 - 40, 1020), (x4 + 60, 780), (x4 + 10, 780), (x4 + 55, 600)], fill=(255, 240, 120))
    # 5: bifurcación
    x5 = X(5)
    if i >= 5 or (i == 4 and tt > 0):
        for sgn, col, lab, key in [(-1, M.BLUE, "NIÑO", "nino"), (1, M.PINK, "NIÑA", "nina")]:
            t0 = T["s6"] + 0.2 + (0 if sgn < 0 else 0.25)
            if t < t0 or i > 5:
                continue
            kk = eb((t - t0) / 0.4)
            hl = T[key] - 0.1 <= t <= T[key] + 0.7
            bx = x5 + sgn * 250
            L.rectangle((bx - 6, 1190 - 440 * kk, bx + 6, 1190), fill=(150, 108, 80))
            sg = Image.new("RGBA", (300, 130), (0, 0, 0, 0))
            sgd = ImageDraw.Draw(sg)
            sgd.polygon([(0, 20), (230, 20), (290, 65), (230, 110), (0, 110)] if sgn > 0 else [(300, 20), (70, 20), (10, 65), (70, 110), (300, 110)], fill=col, outline=(255, 255, 255), width=6)
            sgd.text((150 + (-10 if sgn > 0 else 10), 65), lab, font=fred(52, 700), fill=(255, 255, 255), anchor="mm")
            sg = sg.resize((max(1, int(300 * kk * (1.15 if hl else 1))), max(1, int(130 * kk * (1.15 if hl else 1)))), Image.LANCZOS)
            lay.alpha_composite(sg, (int(bx - sg.width / 2), int(1190 - 440 * kk - sg.height / 2)))
        if i == 5:
            chip_t = T["vota"] - 0.1
            if t > chip_t:
                chp = M.glass_panel(560, 100, r=50, fill=(255, 212, 80, 250))
                ImageDraw.Draw(chp).text((280, 52), "Vota en la encuesta", font=fred(46, 700), fill=NAVY, anchor="mm")
                M.place(lay, chp, x5, 560, eb((t - chip_t) / 0.35))
    # 6: comentario gigante
    x6 = X(6)
    if i == 6:
        bw, bh = 780, 300
        bub = Image.new("RGBA", (bw, bh + 60), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bub)
        bd.rounded_rectangle((0, 0, bw - 1, bh), 70, fill=(255, 255, 255))
        bd.polygon([(120, bh - 4), (190, bh - 4), (130, bh + 56)], fill=(255, 255, 255))
        bd.text((60, 70), "NOMBRE:", font=fred(44, 600), fill=(150, 130, 160), anchor="lm")
        n = int(max(0, t - T["s7"] - 0.6) * 9)
        txt = "..........."[:n]
        if t > T["sunombre"] - 0.1:
            txt = "¿?"
        bd.text((60, 190), txt + ("|" if int(t * 3) % 2 == 0 else ""), font=fred(110, 700), fill=NAVY, anchor="lm")
        M.place(lay, bub, x6, 560, eb(tt / 0.45), rot=math.sin(t * 1.5) * 1.5)
        if t > T["mas"] - 0.6:
            M.place(lay, M.heart3d(150), x6 + 250, 760, eb((t - T["mas"] + 0.6) / 0.35) * (1 + 0.1 * abs(math.sin(t * 6))))
    # 7: cartel mañana
    x7 = X(7)
    if i == 7:
        sg = M.glass_panel(520, 130, r=30, fill=(255, 250, 238, 250))
        ImageDraw.Draw(sg).text((260, 68), "MAÑANA: SU FAMILIA", font=fred(40, 700), fill=NAVY, anchor="mm")
        if t > T["manana"] - 0.1:
            M.place(lay, sg, x7 - 120, 520, eb((t - T["manana"] + 0.1) / 0.35))
        for k in range(3):
            ph = (t * 0.6 + k / 3) % 1
            L.text((x7 + 170 + ph * 80, 840 - ph * 200), "z", font=fred(int(46 + 30 * ph), 700), fill=(255, 255, 255, int(255 * (1 - ph))), anchor="mm")
    fr.alpha_composite(lay)
    # carrito
    bob = math.sin(t * 3) * 4 + (math.sin(cam * 0.05) * 3)
    mood = "sleep" if i == 7 else ("worried" if (i == 4 and t > T["mala"] - 0.1) else ("open" if i in (0, 5) else "happy"))
    d = ImageDraw.Draw(fr)
    for sgn in (-1, 1):
        wx, wy = 540 + sgn * 190, 1232 + bob
        d.ellipse((wx - 50, wy - 50, wx + 50, wy + 50), fill=(120, 80, 60), outline=(70, 46, 36), width=6)
        for q in range(4):
            a = cam * 0.03 + q * math.pi / 4
            d.line((wx - 44 * math.cos(a), wy - 44 * math.sin(a), wx + 44 * math.cos(a), wy + 44 * math.sin(a)), fill=(214, 176, 130), width=6)
    kk = 1.0 if i > 0 or t > 0.25 else eb(t / 0.25)
    M.place(fr, head_sp(mood), 540, 862 + bob, 0.62 * kk, shadow=False)
    M.place(fr, M.bassinet_front(), 540, 1042 + bob, 0.62 * kk, shadow=False)
    DY = 110
    sh_ = Image.new('RGBA', (W, H))
    sh_.paste(fr.crop((0, 0, W, 1)).resize((W, DY)), (0, 0))
    sh_.paste(fr, (0, DY))
    fr = sh_
    # subtítulo arriba
    g, act, toks = E.cur_group(t)
    if g:
        f, wd, tot = E.fit_line(lambda s: pop(s), 72, toks, 20, 900)
        cap = Image.new("RGBA", (W, 160), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cap)
        x = (W - tot) / 2
        for j, (tk, wj) in enumerate(zip(toks, wd)):
            on = j == act
            cd.text((x, 80), tk, font=f, fill=(255, 224, 110) if on else (255, 255, 255), anchor="lm", stroke_width=9, stroke_fill=(40, 40, 90, 230) if night or i == 4 else (70, 70, 130, 230))
            x += wj + 20
        fr.alpha_composite(cap, (0, 250))
    return fr.convert("RGB")


# =====================================================================
# R3  VIDEOJUEGO
# =====================================================================
CY, MG, YL, GR_, RD = (80, 235, 255), (255, 80, 200), (255, 220, 70), (90, 240, 140), (255, 80, 90)


def pbox(w, h, border, fill=(16, 20, 54, 245), n=14, bw=6):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(n, 0), (w - n, 0), (w, n), (w, h - n), (w - n, h), (n, h), (0, h - n), (0, n)]
    d.polygon(pts, fill=border)
    q = bw
    pts2 = [(n + q, q), (w - n - q, q), (w - q, n + q), (w - q, h - n - q), (w - n - q, h - q), (n + q, h - q), (q, h - n - q), (q, n + q)]
    d.polygon(pts2, fill=fill)
    return im


@lru_cache(None)
def game_bg_static():
    y = np.linspace(0, 1, H)[:, None, None]
    img = np.array([10, 12, 36]) * (1 - y) + np.array([40, 16, 80]) * y
    return Image.fromarray(np.broadcast_to(img, (H, W, 3)).astype(np.uint8)).convert("RGBA")


def game_bg(t):
    fr = game_bg_static().copy()
    d = ImageDraw.Draw(fr, "RGBA")
    hz = 1000
    for k in range(-14, 15):
        d.line((540 + k * 60, hz, 540 + k * 520, H), fill=MG + (110,), width=3)
    for k in range(14):
        yy = hz + ((k + (t * 0.8) % 1) / 14) ** 2.2 * (H - hz)
        d.line((0, yy, W, yy), fill=MG + (110,), width=3)
    d.ellipse((290, 760, 790, 1260), fill=(255, 90, 160, 70))
    d.rectangle((0, 1000, W, 1004), fill=CY + (200,))
    for k in range(40):
        xx, yy = (k * 233) % W, (k * 97) % 980 + 40
        r = 2 + (1 if (int(t * 3) + k) % 4 == 0 else 0)
        d.rectangle((xx, yy, xx + r * 2, yy + r * 2), fill=(255, 255, 255, 200))
    return fr


def gtxt(d, xy, s, size, fill, anchor="mm", glow=None):
    f = mono(size)
    if glow:
        d.text((xy[0] + 3, xy[1] + 4), s, font=f, fill=glow, anchor=anchor)
    d.text(xy, s, font=f, fill=fill, anchor=anchor)


def pcard(baby_mood, w, h, border, t, rattle=True, crib=False, glitch=False):
    p = pbox(w, h, border, fill=(36, 28, 84, 255))
    if crib:
        M.place(p, head_sp(baby_mood), w // 2, h // 2 - 10, min(0.62, w / 1000), shadow=False)
        M.place(p, M.bassinet_front(), w // 2, h // 2 + 110 * w / 560, min(0.62, w / 1000), shadow=False)
    else:
        sp = M.baby_s(baby_mood, int(h * 0.88 / 0.78))
        if glitch:
            for dx, col in [(-9, (255, 60, 80)), (9, (60, 240, 255))]:
                tint = Image.new("RGBA", sp.size, col + (0,))
                tint.putalpha(sp.split()[3].point(lambda v: int(v * 0.6)))
                p.alpha_composite(tint, (w // 2 - sp.width // 2 + dx, h // 2 - sp.height // 2))
        p.alpha_composite(sp, (w // 2 - sp.width // 2, h // 2 - sp.height // 2))
    return p


def hud(fr, t):
    d = ImageDraw.Draw(fr)
    p = pbox(900, 86, CY)
    fr.alpha_composite(p, (90, 180))
    d = ImageDraw.Draw(fr)
    gtxt(d, (210, 223), "NIVEL 1", 34, YL)
    gtxt(d, (490, 223), "EDAD 0", 34, CY)
    gtxt(d, (760, 223), "DUEÑOS 0", 34, MG)


def dialog(fr, t):
    g, act, toks = E.cur_group(t)
    p = pbox(900, 190, (255, 255, 255), fill=(12, 14, 40, 255))
    fr.alpha_composite(p, (90, 1250))
    d = ImageDraw.Draw(fr)
    tab = pbox(150, 52, (255, 255, 255), fill=(255, 80, 200, 255), n=8, bw=4)
    fr.alpha_composite(tab, (120, 1222))
    d = ImageDraw.Draw(fr)
    gtxt(d, (195, 1248), "VOZ", 28, (255, 255, 255))
    if g:
        toks = [x.upper() for x in toks]
        s = 58
        while True:
            f = mono(s)
            tot = sum(f.getlength(x) for x in toks) + f.getlength(" ") * (len(toks) - 1)
            if tot <= 820:
                break
            s -= 3
        x = 540 - tot / 2
        for j, tk in enumerate(toks):
            on = j == act
            col = YL if on else (255, 255, 255)
            d.text((x, 1355), tk, font=f, fill=col, anchor="lm")
            if on:
                d.rectangle((x, 1392, x + f.getlength(tk), 1398), fill=YL)
            x += f.getlength(tk + " ")
        if int(t * 4) % 2 == 0:
            d.polygon([(900, 1405), (930, 1405), (915, 1425)], fill=YL)


def r3(t):
    i = E.scene_of(t)
    tt = t - BND[i]
    fr = game_bg(t)
    hud(fr, t)
    place = M.place
    d = ImageDraw.Draw(fr)
    blink = int(t * 3) % 2 == 0
    if i == 0:
        for k, (s, c) in enumerate([("CREAMOS", CY), ("UNA VIDA", MG)]):
            if t > 0.15 + k * 0.2:
                gtxt(ImageDraw.Draw(fr), (540, 370 + k * 120), s, 108, c, glow=(255, 255, 255, 0) and (20, 20, 60))
        place(fr, pcard("happy", 440, 440, CY, t), 540, 820 + math.sin(t * 3) * 6, eb(t / 0.3))
        d = ImageDraw.Draw(fr)
        if blink:
            gtxt(d, (540, 1075), "▶ VOSOTROS DECIDÍS ◀", 38, YL)
        labs = ["BEBÉ", "NIÑO", "JOVEN", "ADULTO", "ABUELO"]
        for k in range(5):
            x = 150 + k * 195
            lit = k == 0 or t > T["vida"] - 0.1
            d.rectangle((x - 40, 1115, x + 40, 1150), fill=YL if lit else (50, 50, 90), outline=CY, width=4)
            gtxt(d, (x, 1182), labs[k], 20, (255, 255, 255) if lit else (140, 140, 180))
    elif i == 1:
        if tt < 0.12:
            fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(220 * (1 - tt / 0.12)))))
        d = ImageDraw.Draw(fr)
        if blink or tt < 1.5:
            gtxt(d, (540, 340), "¡PERSONAJE CREADO!", 46, GR_)
        place(fr, pcard("open" if tt < 1.2 else "happy", 600, 600, YL, t, crib=True), 540, 800 + math.sin(t * 2) * 5, eb(tt / 0.35))
        gtxt(ImageDraw.Draw(fr), (540, 1140), "NIVEL 1 · RECIÉN NACIDO", 34, CY)
    elif i == 2:
        place(fr, pcard("worried" if t > T["futuro"] + 0.3 else "open", 380, 380, MG, t), 540, 520, eb(tt / 0.3))
        for k, (lab, key) in enumerate([("NOMBRE", "nombre"), ("FAMILIA", "familia"), ("FUTURO", "futuro")]):
            t0 = T[key] - 0.15
            if t < t0:
                continue
            kk = eb((t - t0) / 0.3)
            row = pbox(840, 120, CY)
            rd = ImageDraw.Draw(row)
            gtxt(rd, (60, 60), lab, 38, (255, 255, 255), anchor="lm")
            rd.rectangle((330, 42, 700, 78), fill=(40, 36, 90), outline=(100, 100, 160), width=3)
            gtxt(rd, (770, 60), "???", 36, RD if blink else YL)
            place(fr, row, 540, 880 + k * 150, kk)
    elif i == 3:
        gtxt(d, (540, 340), "1 SEGUIDOR = 1 DUEÑO", 46, YL)
        cnt = 0
        for r in range(4):
            for c in range(5):
                k = r * 5 + c
                x, y = 140 + c * 190, 450 + r * 165
                st = T["s4"] + 0.3 + k * (T["s5"] - T["s4"] - 0.9) / 20
                on = t >= st
                p = pbox(150, 150, GR_ if on else (70, 70, 120), fill=(30, 50, 70, 255) if on else (24, 22, 56, 255), n=10, bw=5)
                fr.alpha_composite(p, (x - 75, y - 75))
                if on:
                    place(fr, M.heart3d(int(70 * eb((t - st) / 0.3)) + 1), x, y, 1.0, shadow=False)
                else:
                    gtxt(ImageDraw.Draw(fr), (x, y), "?", 60, (110, 110, 170))
        place(fr, pcard("happy", 200, 200, MG, t), 540, 1120, 1.0)
    elif i == 4:
        w_ = t > T["mala"] - 0.1
        warn = pbox(820, 130, RD if blink else (120, 30, 50), fill=(60, 10, 30, 255))
        wd = ImageDraw.Draw(warn)
        gtxt(wd, (410, 65), "¡ATENCIÓN!" if not w_ else "¿MALA IDEA?", 56, (255, 255, 255))
        place(fr, warn, 540, 400, 1.0)
        gtxt(ImageDraw.Draw(fr), (540, 520), "LA MAYORÍA MANDA", 36, YL)
        d = ImageDraw.Draw(fr)
        g = eo(tt / 1.2)
        d.rectangle((120, 570, 960, 620), fill=(40, 36, 90), outline=(255, 255, 255), width=4)
        d.rectangle((124, 574, 124 + int(832 * 0.7 * g), 616), fill=GR_)
        sh = math.sin(t * 40) * 6 if w_ and t < T["mala"] + 0.5 else 0
        place(fr, pcard("worried" if w_ else "open", 500, 500, RD if w_ else MG, t, glitch=w_), 540 + sh, 930, 1.0)
    elif i == 5:
        for x, col, lab, key in [(290, M.BLUE, "NIÑO", "nino"), (750, M.PINK, "NIÑA", "nina")]:
            hl = T[key] - 0.1 <= t <= T[key] + 0.8
            t0 = T["s6"] + 0.2 + (0 if lab == "NIÑO" else 0.25)
            if t < t0:
                continue
            card = pbox(360, 560, YL if hl else col, fill=(36, 28, 84, 255))
            M.place(card, M.onesie(col), 180, 70, 1.15, rot=math.sin(t * 5) * 4 if hl else 0, pivot_top=True)
            gtxt(ImageDraw.Draw(card), (180, 500), lab, 50, (255, 255, 255))
            place(fr, card, x, 760, eb((t - t0) / 0.35) * (1.06 if hl else 1.0))
            if hl:
                ImageDraw.Draw(fr).polygon([(x - 40, 1080), (x + 40, 1080), (x, 1040)], fill=YL)
        if blink:
            gtxt(ImageDraw.Draw(fr), (540, 1140), "▶ VOTA EN LA ENCUESTA ◀", 38, YL)
    elif i == 6:
        pl = pbox(840, 140, CY)
        pd = ImageDraw.Draw(pl)
        gtxt(pd, (50, 70), "NOMBRE:", 44, (255, 255, 255), anchor="lm")
        n = int(max(0, t - T["s7"] - 0.6) * 9)
        txt = "_" * 8
        shown = "█" * min(n, 8)
        if t > T["sunombre"] - 0.1:
            shown = "¿?"
        gtxt(pd, (330, 70), (shown + ("▌" if blink else ""))[:10], 52, YL, anchor="lm")
        place(fr, pl, 540, 430, eb(tt / 0.4))
        gtxt(d, (540, 580), "TOP COMENTARIOS", 34, MG)
        for k in range(3):
            y = 700 + k * 130
            st = T["s7"] + 0.8 + k * 0.4
            if t < st:
                continue
            kk = eb((t - st) / 0.35)
            row = pbox(840, 104, YL if k == 0 else CY, fill=(36, 28, 84, 255), n=10, bw=5)
            rd = ImageDraw.Draw(row)
            gtxt(rd, (50, 52), str(k + 1), 44, YL if k == 0 else (255, 255, 255))
            bl = [600, 380, 220][k] * (eo((t - st) / 0.9) if t < T["mas"] + 1 else 1)
            rd.rectangle((120, 40, 120 + bl, 66), fill=MG if k == 0 else (100, 100, 170))
            row.alpha_composite(M.heart3d(60), (750, 22))
            place(fr, row, 540, y, kk)
        place(fr, pcard("happy", 210, 210, MG, t), 540, 1125, 1.0)
    else:
        gtxt(d, (540, 340), "GUARDANDO PARTIDA…", 46, GR_)
        g = min(1, tt / (DUR - BND[7] - 0.5))
        d.rectangle((120, 400, 960, 450), fill=(40, 36, 90), outline=(255, 255, 255), width=4)
        d.rectangle((124, 404, 124 + int(832 * g), 446), fill=GR_)
        place(fr, pcard("sleep", 580, 560, (150, 130, 255), t, crib=True), 540, 800 + math.sin(t * 1.6) * 5, 1.0)
        for k in range(3):
            ph = (t * 0.6 + k / 3) % 1
            ImageDraw.Draw(fr).text((780 + ph * 80, 620 - ph * 200), "z", font=mono(int(46 + 30 * ph)), fill=(255, 255, 255), anchor="mm")
        if t > T["manana"] - 0.1:
            pn = pbox(780, 110, YL)
            gtxt(ImageDraw.Draw(pn), (390, 55), "MAÑANA: SU FAMILIA", 42, YL)
            place(fr, pn, 540, 1130, eb((t - T["manana"] + 0.1) / 0.35))
    dialog(fr, t)
    return fr.convert("RGB")


if __name__ == "__main__":
    V, out = sys.argv[1], sys.argv[2]
    fn = {"1": r1, "2": r2, "3": r3}[V]
    if len(sys.argv) > 3:
        for ts_ in sys.argv[3:]:
            fn(float(ts_)).save(f"/home/claude/vida/r{V}_{ts_}.png")
        sys.exit(0)
    M.make_audio(f"/home/claude/vida/audio_r{V}.m4a")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", f"/home/claude/vida/audio_r{V}.m4a", "-map", "0:v", "-map", "1:a", "-c:a", "copy", "-c:v", "libx264", "-crf", "21",
                          "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)):
        p.stdin.write(fn(k / FPS).tobytes())
    p.stdin.close()
    sys.exit(p.wait())
