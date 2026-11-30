import sys, math, json, subprocess, unicodedata
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from baby3d import render
from sdf_baby import baby

W, H, FPS = 1080, 1920, 30
OFF = 0.4
FD = "/home/claude/fonts/"
INK = (60, 40, 70)
YEL = (255, 212, 80)
BLUE = (110, 170, 255)
PINK = (255, 135, 180)

SEGS = [(7.95, 10.29), (0.0, 6.68), (10.56, 14.97), (15.27, 31.04)]
GAP = 0.12
OFF = 0.0
RAW = json.load(open("/home/claude/vida/voz.json"))
FIX = {"escriba": "escribe", "niña.": "¿niña?", "niño": "¿niño"}
WORDS = []
SEG_OUT = []
o = 0.0
for s0, s1 in SEGS:
    SEG_OUT.append(o)
    for w in RAW:
        st = max(0.0, w["inicio"] - 0.12)
        if s0 - 0.05 <= st < s1 - 0.05:
            nw = dict(w)
            nw["p"] = FIX.get(w["p"], w["p"])
            nw["inicio"] = o + max(0, st - s0)
            nw["fin"] = o + min(s1, w["fin"] - 0.05) - s0
            WORDS.append(nw)
    o += (s1 - s0) + GAP
VOICE_END = o - GAP
DUR = round(VOICE_END + 0.6, 2)


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if c.isalnum() and unicodedata.category(c) != "Mn")


def at(word, nth=1, after=0.0):
    n = 0
    for w in WORDS:
        if w["inicio"] >= after and norm(w["p"]) == norm(word):
            n += 1
            if n == nth:
                return w["inicio"]
    raise KeyError(word)


T = {}
T["s3"] = 0.0
T["vida"] = at("vida")
T["b"] = at("este") - 0.05
T["s2"] = at("todavia") - 0.2
T["nombre"] = at("nombre")
T["familia"] = at("familia")
T["futuro"] = at("futuro")
T["s4"] = at("aqui") - 0.05
T["duenos"] = at("dueno")
T["sigues"] = at("sigues")
T["s5"] = at("lo") - 0.05
T["mala"] = at("aunque")
T["s6"] = at("primera") - 0.05
T["nino"] = at("nino")
T["nina"] = at("nina")
T["vota"] = at("vota")
T["s7"] = at("escribe") - 0.3
T["mas"] = at("gusta")
T["sunombre"] = at("nombre", after=T["s7"] + 2)
T["s8"] = at("sigueme") - 0.05
T["manana"] = at("manana")


@lru_cache(None)
def fred(size, wght=700):
    f = ImageFont.truetype(FD + "Fredoka", size)
    f.set_variation_by_axes([wght, 100])
    return f


def eb(x):
    x = max(0.0, min(1.0, x))
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def eo(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def shadowed(sprite, blur=18, off=(0, 16), op=90):
    a = sprite.split()[3]
    sh = Image.new("RGBA", (sprite.width + blur * 4, sprite.height + blur * 4), (0, 0, 0, 0))
    m = Image.new("L", sh.size, 0)
    m.paste(a.point(lambda v: v * op // 255), (blur * 2 + off[0], blur * 2 + off[1]))
    m = m.filter(ImageFilter.GaussianBlur(blur))
    sh = Image.merge("RGBA", (Image.new("L", sh.size, 70), Image.new("L", sh.size, 40), Image.new("L", sh.size, 60), m))
    sh.alpha_composite(sprite, (blur * 2, blur * 2))
    return sh, blur * 2


def place(fr, sprite, cx, cy, k=1.0, rot=0.0, shadow=True, pivot_top=False):
    if k <= 0.01:
        return
    sp = sprite
    if abs(k - 1) > 0.002:
        sp = sp.resize((max(1, int(sp.width * k)), max(1, int(sp.height * k))), Image.BILINEAR)
    if abs(rot) > 0.05:
        sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    if shadow:
        sp, o = shadowed(sp)
    else:
        o = 0
    if pivot_top:
        fr.alpha_composite(sp, (int(cx - sp.width / 2), int(cy - o)))
    else:
        fr.alpha_composite(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)))


# ---------------- backgrounds ----------------
def grad(top, bot, h0=0, h1=H):
    y = np.clip((np.arange(H) - h0) / (h1 - h0), 0, 1)[:, None, None]
    return np.array(top, np.float32) * (1 - y) + np.array(bot, np.float32) * y


def glow(img, cx, cy, r, col, a):
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.exp(-((X - cx) ** 2 + (Y - cy) ** 2) / (2 * r * r))[..., None] * a
    return img * (1 - g) + np.array(col, np.float32) * g


@lru_cache(None)
def bg_nursery(night=False):
    img = np.broadcast_to(grad((255, 238, 226), (255, 214, 198), 0, 1400), (H, W, 3)).copy()
    floor = np.broadcast_to(grad((222, 170, 128), (176, 120, 86), 1400, H), (H, W, 3))
    img[1400:] = floor[1400:]
    img = glow(img, 170, 980, 330, (255, 250, 220), 0.55)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    lay = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    d = ImageDraw.Draw(lay)
    for i, (x, y, r) in enumerate([(120, 640, 50), (930, 760, 70), (820, 1180, 40), (240, 1260, 34), (990, 1030, 30), (60, 1120, 44)]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 110))
    lay = lay.filter(ImageFilter.GaussianBlur(10))
    im.alpha_composite(lay)
    d = ImageDraw.Draw(im)
    # window
    d.rounded_rectangle([60, 860, 290, 1120], 30, fill=(186, 224, 245), outline=(255, 255, 255), width=18)
    d.line([175, 868, 175, 1112], fill=(255, 255, 255), width=12)
    d.line([68, 990, 282, 990], fill=(255, 255, 255), width=12)
    # floor planks + rug
    for x in range(-100, W + 200, 200):
        d.line([x, 1400, x - 120, H], fill=(190, 135, 98), width=4)
    rug = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(rug).ellipse([150, 1420, 930, 1620], fill=(250, 196, 210, 255))
    rug = rug.filter(ImageFilter.GaussianBlur(3))
    im.alpha_composite(rug)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([300, 1490, 780, 1580], fill=(90, 40, 60, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
    if night:
        a = np.asarray(im.convert("RGB")).astype(np.float32)
        a = a * np.array([0.42, 0.45, 0.72]) + np.array([10, 12, 40])
        a = glow(a, 880, 900, 260, (255, 210, 150), 0.35)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([60, 860, 290, 1120], 30, fill=(40, 52, 110), outline=(150, 160, 210), width=18)
        d.ellipse([185, 900, 255, 970], fill=(255, 244, 200))
        d.ellipse([205, 892, 270, 955], fill=(40, 52, 110))
        for sx, sy in [(100, 920), (130, 1060), (240, 1050)]:
            d.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=(255, 250, 220))
        lamp = render([dict(c=(500, 500, 0), r=(300, 300, 300), col=(255, 226, 160), spec=0.6)], 140)
        im.alpha_composite(lamp, (810, 830))
    return im


@lru_cache(None)
def bg_soft(col1=(255, 236, 224), col2=(255, 205, 190)):
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt((X - 540) ** 2 + (Y - 900) ** 2) / 1300
    r = np.clip(r, 0, 1)[..., None]
    img = np.array(col1, np.float32) * (1 - r) + np.array(col2, np.float32) * r
    im = Image.fromarray(img.astype(np.uint8)).convert("RGBA")
    lay = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    d = ImageDraw.Draw(lay)
    for x, y, rr in [(130, 700, 60), (950, 640, 44), (900, 1250, 70), (150, 1350, 50), (540, 600, 30)]:
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255, 120))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(12)))
    return im


# ---------------- 3D props ----------------
@lru_cache(None)
def bassinet_front():
    P = [dict(c=(500, 380, 0), r=(440, 64, 250), col=(255, 250, 252), spec=0.3),
         dict(c=(500, 380, -10), r=(420, 300, 240), col=(214, 200, 246), spec=0.25, ymin=380),
         dict(c=(500, 560, 225), r=(380, 22, 30), col=(255, 255, 255), spec=0.4),
         dict(c=(260, 760, 120), r=(20, 110, 20), col=(240, 236, 250)),
         dict(c=(740, 760, 120), r=(20, 110, 20), col=(240, 236, 250))]
    return render(P, 900)


@lru_cache(None)
def onesie(col):
    c2 = tuple(min(255, v + 30) for v in col)
    P = [dict(c=(500, 500, 0), r=(185, 240, 130), col=col, spec=0.12),
         dict(c=(320, 360, -20), r=(120, 80, 80), col=col, spec=0.12),
         dict(c=(680, 360, -20), r=(120, 80, 80), col=col, spec=0.12),
         dict(c=(400, 760, -10), r=(95, 130, 80), col=col, spec=0.12),
         dict(c=(600, 760, -10), r=(95, 130, 80), col=col, spec=0.12),
         dict(c=(500, 300, 70), r=(85, 40, 60), col=(255, 255, 255), spec=0.2),
         dict(c=(500, 470, 120), r=(16, 16, 14), col=c2, spec=0.5),
         dict(c=(500, 560, 120), r=(16, 16, 14), col=c2, spec=0.5)]
    return render(P, 330)


@lru_cache(None)
def heart3d(size, col=(255, 90, 120)):
    P = [dict(c=(370, 380, 0), r=(200, 190, 170), col=col, spec=0.6, shin=40),
         dict(c=(630, 380, 0), r=(200, 190, 170), col=col, spec=0.6, shin=40)]
    im = render(P, size)
    d = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
    s = size * 2 / 1000
    tri = render([dict(c=(500, 560, -10), r=(330, 300, 160), col=col, spec=0.5, shin=40)], size)
    mask = Image.new("L", (size, size), 0)
    s = size / 1000
    ImageDraw.Draw(mask).polygon([(178 * s, 470 * s), (822 * s, 470 * s), (500 * s, 900 * s)], fill=255)
    tri.putalpha(Image.composite(tri.split()[3], Image.new("L", tri.size, 0), mask))
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.alpha_composite(tri)
    out.alpha_composite(im)
    return out


@lru_cache(None)
def baby_s(mood, w):
    return baby(mood, w)


# ---------------- UI ----------------
def glass_panel(w, h, r=36, fill=(255, 255, 255, 235)):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], r, fill=fill)
    return im


def icon(d, kind, cx, cy, s):
    if kind == "cake":
        d.rounded_rectangle([cx - s * .45, cy - s * .05, cx + s * .45, cy + s * .42], 8, fill=(255, 180, 200))
        d.rectangle([cx - s * .45, cy + s * .08, cx + s * .45, cy + s * .16], fill=(255, 255, 255))
        d.rectangle([cx - s * .05, cy - s * .35, cx + s * .05, cy - s * .05], fill=(130, 180, 255))
        d.ellipse([cx - s * .09, cy - s * .55, cx + s * .09, cy - s * .33], fill=(255, 190, 60))
    elif kind == "heart":
        h = heart3d(int(s * 1.1))
        d._image.alpha_composite(h, (int(cx - h.width / 2), int(cy - h.height / 2)))
    elif kind == "coin":
        d.ellipse([cx - s * .45, cy - s * .45, cx + s * .45, cy + s * .45], fill=(255, 200, 70), outline=(220, 150, 30), width=5)
        f = fred(int(s * .6))
        bb = f.getbbox("€")
        d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1]), "€", font=f, fill=(190, 120, 20))
    elif kind == "smile":
        d.ellipse([cx - s * .45, cy - s * .45, cx + s * .45, cy + s * .45], fill=(255, 220, 90))
        d.ellipse([cx - s * .2, cy - s * .15, cx - s * .08, cy], fill=INK)
        d.ellipse([cx + s * .08, cy - s * .15, cx + s * .2, cy], fill=INK)
        d.arc([cx - s * .22, cy - s * .1, cx + s * .22, cy + s * .26], 20, 160, fill=INK, width=5)


@lru_cache(None)
def hud_base():
    w, h = 920, 128
    p = glass_panel(w, h)
    d = ImageDraw.Draw(p)
    items = [("cake", "Edad", "0 días"), ("heart", "Dueños", "0"), ("coin", "Dinero", "?"), ("smile", "Felicidad", "?")]
    cw = w / 4
    for i, (ic, lab, val) in enumerate(items):
        x = i * cw
        if i:
            d.line([x, 24, x, h - 24], fill=(230, 215, 225), width=3)
        icon(d, ic, x + 50, h / 2, 52)
        d.text((x + 88, 20), lab, font=fred(26, 600), fill=(150, 130, 150))
        d.text((x + 88, 54), val, font=fred(46, 700), fill=INK)
    return p


def hud(fr, t, pulse=0.0):
    b = hud_base()
    sp, o = shadowed(b, blur=14, off=(0, 10), op=60)
    fr.alpha_composite(sp, (80 - o, 210 - o))
    if pulse > 0:
        k = 1 + 0.12 * abs(math.sin(t * 6)) * pulse
        hh = heart3d(int(60 * k))
        fr.alpha_composite(hh, (int(80 + 230 + 50 - hh.width / 2), int(210 + 64 - hh.height / 2)))


# subtitles
GROUPS = []
cur = []
for i, w in enumerate(WORDS):
    cur.append(i)
    end_p = any(c in w["p"] for c in ".?,!:…")
    if len(cur) >= 3 or end_p:
        GROUPS.append(cur)
        cur = []
if cur:
    GROUPS.append(cur)
CONN = {"y", "o", "de", "su", "una", "a", "la", "el", "con", "se", "ni", "que", "sus", "lo"}
for gi in range(len(GROUPS) - 1):
    g = GROUPS[gi]
    if len(g) > 1 and WORDS[g[-1]]["p"].lower().strip(" .,") in CONN and not any(c in WORDS[g[-1]]["p"] for c in ".?,!:"):
        GROUPS[gi + 1].insert(0, g.pop())


def subs(fr, t):
    g = None
    for grp in GROUPS:
        s0 = WORDS[grp[0]]["inicio"] - 0.05
        s1 = WORDS[grp[-1]]["fin"] + 0.25
        if s0 <= t <= s1:
            g = grp
    if g is None:
        return
    f = fred(84, 700)
    toks = [WORDS[i]["p"].strip(" .,;:…") for i in g]
    toks = [x for x in toks]
    widths = [f.getbbox(x.upper())[2] - f.getbbox(x.upper())[0] for x in toks]
    gap = 24
    total = sum(widths) + gap * (len(toks) - 1)
    sc = min(1.0, 880 / max(1, total))
    f2 = fred(int(84 * sc), 700) if sc < 1 else f
    widths = [f2.getbbox(x.upper())[2] - f2.getbbox(x.upper())[0] for x in toks]
    total = sum(widths) + gap * (len(toks) - 1)
    lay = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x = (W - total) / 2
    act = max([j for j in range(len(g)) if WORDS[g[j]]["inicio"] - 0.03 <= t] or [-1])
    for i, (tok, wd) in enumerate(zip(toks, widths)):
        active = i == act
        txt = tok.upper()
        bb = f2.getbbox(txt)
        y = 100 - (bb[3] - bb[1]) / 2 - bb[1]
        if active:
            d.rounded_rectangle([x - 14, 100 - 56, x + wd + 14, 100 + 56], 26, fill=YEL)
            d.text((x - bb[0], y), txt, font=f2, fill=INK)
        else:
            d.text((x - bb[0], y), txt, font=f2, fill=(255, 255, 255), stroke_width=7, stroke_fill=(120, 70, 100))
        x += wd + gap
    sp, o = shadowed(lay, blur=10, off=(0, 8), op=70)
    fr.alpha_composite(sp, (-o, 430 - o))


def chip(fr, text, cy, t, t0, fill=(255, 255, 255, 240), tc=INK, size=50, ic=None):
    if t < t0:
        return
    k = eb((t - t0) / 0.35)
    f = fred(size, 700)
    bb = f.getbbox(text)
    extra = 70 if ic else 0
    w, h = bb[2] - bb[0] + 80 + extra, bb[3] - bb[1] + 50
    p = glass_panel(w, h, r=h // 2, fill=fill)
    d = ImageDraw.Draw(p)
    if ic:
        icon(d, ic, 50, h / 2, 50)
    d.text((40 + extra - bb[0], 25 - bb[1]), text, font=f, fill=tc)
    place(fr, p, W / 2, cy, k)


def card(text, sub, kind, filled=False):
    w, h = 760, 150
    p = glass_panel(w, h, r=40)
    d = ImageDraw.Draw(p)
    icon(d, kind, 80, h / 2, 70)
    d.text((150, 30), text, font=fred(56, 700), fill=INK)
    d.text((150 + fred(56, 700).getbbox(text)[2] + 20, 30), sub, font=fred(56, 700), fill=(200, 160, 190))
    return p


def frame_at(t):
    if t < T["b"]:
        fr = bg_soft().copy()
        place(fr, baby_s("happy", 680), 540, 1300 + math.sin(t * 2) * 6, eb(t / 0.25), shadow=False)
        labels = ["Bebé", "Niño", "Joven", "Adulto", "Abuelo"]
        d = ImageDraw.Draw(fr)
        xs = [150, 335, 520, 705, 890]
        prog = eo(t / 0.9)
        d.line([xs[0], 760, xs[0] + (xs[-1] - xs[0]) * prog, 760], fill=(255, 255, 255), width=14)
        for i, x in enumerate(xs):
            t0 = i * 0.16
            if t < t0:
                continue
            n = Image.new("RGBA", (190, 220), (0, 0, 0, 0))
            dd = ImageDraw.Draw(n)
            lit = i == 0 or t > T["vida"] - 0.1
            dd.ellipse([35, 10, 155, 130], fill=(255, 212, 80) if lit else (255, 255, 255), outline=(255, 255, 255), width=8)
            if lit:
                dd.text((95 - fred(52).getbbox(str(i + 1))[2] / 2, 40), str(i + 1), font=fred(52), fill=INK)
            else:
                dd.rounded_rectangle([72, 62, 118, 102], 8, fill=(190, 170, 200))
                dd.arc([78, 38, 112, 76], 180, 360, fill=(190, 170, 200), width=8)
            f = fred(36, 700)
            bb = f.getbbox(labels[i])
            dd.text((95 - (bb[2] - bb[0]) / 2 - bb[0], 150), labels[i], font=f, fill=(255, 255, 255), stroke_width=4, stroke_fill=(150, 90, 120))
            place(fr, n, x, 790, eb((t - t0) / 0.25), shadow=True)
        chip(fr, "Si me sigues, eres su dueño", 975, t, 0.5, fill=(255, 212, 80, 250), size=50, ic="heart")
        hud(fr, t)
    elif t < T["s2"]:
        fr = bg_nursery().copy()
        k = eb((t - T["b"]) / 0.3)
        mood = "open" if t < T["b"] + 1.2 else "happy"
        bob = math.sin(t * 2.0) * 6
        if t > T["b"]:
            d = ImageDraw.Draw(fr)
            for i in range(6):
                a = i / 6 * math.tau + t
                rr = 260 * eo((t - T["b"]) / 0.8)
                al = int(255 * max(0, 1 - (t - T["b"]) / 1.6))
                if al > 0:
                    x, y = 540 + math.cos(a) * rr, 980 + math.sin(a) * rr * 0.7
                    d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(255, 230, 140, al))
        if k > 0.01:
            place(fr, baby_s(mood, 640), 540, 950 + bob, k, shadow=False)
        place(fr, bassinet_front(), 540, 1232, 1.0, shadow=False)
        hud(fr, t)
    elif t < T["s4"]:
        fr = bg_soft().copy()
        for i, (key, txt, ic) in enumerate([("nombre", "Nombre:", "smile"), ("familia", "Familia:", "heart"), ("futuro", "Futuro:", "coin")]):
            t0 = T[key] - 0.15
            if t >= t0:
                c = card(txt, "???", ic)
                wob = math.sin(t * 3 + i) * 1.2
                place(fr, c, 540, 720 + i * 200, eb((t - t0) / 0.35), rot=wob)
        place(fr, baby_s("worried" if t > T["futuro"] + 0.3 else "open", 460), 540, 1380 + math.sin(t * 2) * 5, eb((t - T["s2"]) / 0.4), shadow=True)
        hud(fr, t)
    elif t < T["s5"]:
        fr = bg_soft((255, 232, 238), (250, 190, 210)).copy()
        k = eb((t - T["s4"]) / 0.45)
        pnl = glass_panel(680, 360, r=60)
        d = ImageDraw.Draw(pnl)
        f = fred(42, 700)
        bb = f.getbbox("1 SEGUIDOR = 1 DUEÑO")
        d.text((340 - (bb[2] - bb[0]) / 2 - bb[0], 40), "1 SEGUIDOR = 1 DUEÑO", font=f, fill=(170, 120, 160))
        f2 = fred(150, 700)
        bb = f2.getbbox("0")
        d.text((340 - (bb[2] - bb[0]) / 2 - bb[0] + 60, 120), "0", font=f2, fill=INK)
        hh = heart3d(140)
        pnl.alpha_composite(hh, (180, 125))
        place(fr, pnl, 540, 820, k * (1 + 0.03 * math.sin(t * 5)))
        for i in range(9):
            ph = (t * 0.45 + i / 9) % 1
            x = 130 + (i * 113) % 820 + math.sin(t * 2 + i) * 20
            y = 1350 - ph * 600
            s = int(40 + (i % 3) * 14)
            place(fr, heart3d(s), x, y, 1.0 - ph * 0.3, shadow=False)
        place(fr, baby_s("happy", 520), 540, 1330 + math.sin(t * 2.4) * 8, eb((t - T["s4"] - 0.2) / 0.4))
        hud(fr, t, pulse=1.0 if t > T["duenos"] - 0.1 else 0)
    elif t < T["s6"]:
        fr = bg_soft().copy()
        worried = t > T["mala"] - 0.1
        z = 1 + 0.06 * eo((t - T["mala"]) / 0.6) if worried else 1
        place(fr, baby_s("worried" if worried else "open", 1100), 540 + (math.sin(t * 30) * 3 if worried and t < T["mala"] + 0.4 else 0), 1105, z, shadow=False)
        hud(fr, t)
    elif t < T["s7"]:
        fr = bg_soft((235, 245, 255), (255, 214, 232)).copy()
        d = ImageDraw.Draw(fr)
        pts = [(x, 640 + 90 * math.sin(math.pi * x / W)) for x in range(0, W + 1, 20)]
        d.line(pts, fill=(170, 140, 120), width=7)
        for i, (col, lab, key) in enumerate([(BLUE, "NIÑO", "nino"), (PINK, "NIÑA", "nina")]):
            x = 300 if i == 0 else 780
            ytop = 640 + 90 * math.sin(math.pi * x / W) - 10
            t0 = T["s6"] + 0.2 + i * 0.25
            if t < t0:
                continue
            hl = T[key] - 0.1 <= t <= T[key] + 0.7
            k = eb((t - t0) / 0.4) * (1.12 if hl else 1.0)
            rot = math.sin(t * 2.2 + i * 1.7) * 4
            place(fr, onesie(col), x, ytop, k * 1.45, rot=rot, pivot_top=True)
            d.rounded_rectangle([x - 22, ytop - 26, x + 22, ytop + 30], 8, fill=(222, 180, 130))
            chip_img = glass_panel(220, 86, r=43)
            dd = ImageDraw.Draw(chip_img)
            f = fred(50, 700)
            bb = f.getbbox(lab)
            dd.text((110 - (bb[2] - bb[0]) / 2 - bb[0], 18 - bb[1] + 4), lab, font=f, fill=col if not hl else INK)
            place(fr, chip_img, x, ytop + 480, k)
        place(fr, baby_s("open" if t < T["nina"] + 0.8 else "happy", 250), 540, 1480 + math.sin(t * 2) * 6, 1.0)
        chip(fr, "Vota en la encuesta", 1340, t, T["vota"] - 0.1, fill=(255, 212, 80, 250), size=52)
        hud(fr, t)
    elif t < T["s8"]:
        fr = bg_soft().copy()
        k = eb((t - T["s7"]) / 0.45)
        band = Image.new("RGBA", (900, 230), (0, 0, 0, 0))
        d = ImageDraw.Draw(band)
        d.rounded_rectangle([0, 50, 899, 180], 65, fill=(180, 215, 255))
        d.rounded_rectangle([10, 58, 889, 110], 50, fill=(205, 230, 255))
        d.rounded_rectangle([170, 0, 730, 229], 40, fill=(255, 255, 255))
        d.text((210, 26), "NOMBRE:", font=fred(40, 600), fill=(150, 130, 160))
        full = "..........."
        n = int(max(0, t - T["s7"] - 0.6) * 9)
        txt = full[:min(len(full), n)]
        if t > T["sunombre"] - 0.1:
            txt = "¿?"
        d.text((210, 90), txt + ("|" if int(t * 3) % 2 == 0 else ""), font=fred(90, 700), fill=INK)
        d.ellipse([60, 95, 100, 135], fill=(120, 170, 230))
        d.ellipse([800, 95, 840, 135], fill=(120, 170, 230))
        place(fr, band, 540, 820, k)
        if t > T["mas"] - 0.6:
            pk = eb((t - T["mas"] + 0.6) / 0.35) * (1 + 0.1 * abs(math.sin(t * 6)))
            place(fr, heart3d(150), 540, 1060, pk, shadow=True)
        place(fr, baby_s("happy", 430), 540, 1360 + math.sin(t * 2) * 6, 1.0)
        hud(fr, t)
    else:
        fr = bg_nursery(True).copy()
        bob = math.sin(t * 1.6) * 5
        place(fr, baby_s("sleep", 640), 540, 950 + bob, 1.0, shadow=False)
        place(fr, bassinet_front(), 540, 1232, 1.0, shadow=False)
        d = ImageDraw.Draw(fr)
        for i in range(3):
            ph = (t * 0.6 + i / 3) % 1
            f = fred(int(46 + 30 * ph), 700)
            d.text((730 + ph * 90, 820 - ph * 200), "z", font=f, fill=(255, 255, 255, int(255 * (1 - ph))))
        chip(fr, "Mañana: su familia", 680, t, T["manana"] - 0.1, size=50)
        hud(fr, t)
    subs(fr, t)
    return fr.convert("RGB")


def audio_events():
    ev = [0.0, T["b"], T["s2"]]
    ev += [T["nombre"] - 0.15, T["familia"] - 0.15, T["futuro"] - 0.15]
    ev += [T["s4"], T["s6"] + 0.2, T["s6"] + 0.45, T["vota"] - 0.1, T["s7"], T["mas"] - 0.6, T["manana"] - 0.1]
    ev += [i * 0.16 for i in range(1, 5)]
    return sorted(ev)


def make_audio(path):
    sr = 44100
    n = int(DUR * sr)
    mus = np.zeros(n, np.float32)
    bpm = 72
    beat = 60 / bpm / 2
    chords = [[60, 64, 67, 72], [57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67]]
    melody = [76, None, 74, 72, None, 72, 74, None, 72, None, 69, 67, None, 67, 69, 72]
    tt = 0.0
    step = 0
    def note(m, t0, amp, dur=1.6):
        f = 440 * 2 ** ((m - 69) / 12)
        i0 = int(t0 * sr)
        L = int(dur * sr)
        if i0 >= n:
            return
        L = min(L, n - i0)
        x = np.arange(L) / sr
        env = np.exp(-x * 3.2) * np.minimum(1, x * 200)
        w = np.sin(2 * np.pi * f * x) + 0.35 * np.sin(2 * np.pi * 2 * f * x + 0.3) * np.exp(-x * 5) + 0.12 * np.sin(2 * np.pi * 3.01 * f * x) * np.exp(-x * 8)
        mus[i0:i0 + L] += (w * env * amp).astype(np.float32)
    while tt < DUR:
        ch = chords[(step // 8) % 4]
        note(ch[[0, 1, 2, 3, 2, 1, 2, 3][step % 8]] + 12, tt, 0.16)
        if step % 4 == 0:
            note(ch[0] - 12, tt, 0.12, 2.5)
        m = melody[(step // 2) % len(melody)] if step % 2 == 0 else None
        if m:
            note(m + 12, tt, 0.13)
        tt += beat
        step += 1
    sfx = np.zeros(n, np.float32)
    for e in audio_events():
        i0 = int(e * sr)
        L = int(0.12 * sr)
        if i0 + L >= n:
            continue
        x = np.arange(L) / sr
        f = 500 + 900 * x / 0.12
        ph = 2 * np.pi * np.cumsum(f) / sr
        sfx[i0:i0 + L] += (np.sin(ph) * np.exp(-x * 40) * 0.22).astype(np.float32)
    fade = np.ones(n, np.float32)
    fl = int(0.5 * sr)
    fade[-fl:] = np.linspace(1, 0, fl)
    mus *= fade
    import wave
    for name, arr in (("mus.wav", mus), ("sfx.wav", sfx)):
        a = np.clip(arr, -1, 1)
        with wave.open("/home/claude/vida/" + name, "w") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
            wf.writeframes((a * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/home/claude/vida/voz.mp3", "-ar", str(sr), "-ac", "1", "/home/claude/vida/voz_raw.wav"], check=True)
    with wave.open("/home/claude/vida/voz_raw.wav") as wf:
        raw = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32)
    parts = []
    for s0, s1 in SEGS:
        seg = raw[int(s0 * sr):int(s1 * sr)].copy()
        r = int(0.01 * sr)
        seg[:r] *= np.linspace(0, 1, r); seg[-r:] *= np.linspace(1, 0, r)
        parts += [seg, np.zeros(int(GAP * sr), np.float32)]
    vo = np.concatenate(parts)
    with wave.open("/home/claude/vida/voz_edit.wav", "w") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(np.clip(vo, -32768, 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-v", "error",
                    "-i", "/home/claude/vida/voz_edit.wav", "-i", "/home/claude/vida/mus.wav", "-i", "/home/claude/vida/sfx.wav",
                    "-filter_complex",
                    f"[0:a]adelay={int(OFF*1000)}|{int(OFF*1000)},volume=1.0[v];"
                    "[1:a]aecho=0.8:0.7:60|120:0.25|0.15,volume=0.32,lowpass=f=6000[m];"
                    "[2:a]volume=0.45[s];"
                    f"[v][m][s]amix=inputs=3:normalize=0:duration=longest,atrim=0:{DUR},volume=8dB,alimiter=limit=0.93,aformat=channel_layouts=stereo[a]",
                    "-map", "[a]", "-c:a", "aac", "-b:a", "160k", path], check=True)


# ================= 2D KAWAII OVERRIDES =================
import bebe1 as B1
from bebes6b import head as _head
SKc = B1.SK
HAIR = (150, 105, 80)


def _crop(im):
    bb = im.getbbox()
    return im.crop(bb)


@lru_cache(None)
def baby_s(mood, w):
    if w == 640:
        S = Image.new("RGBA", (760, 560), (0, 0, 0, 0))
        d = ImageDraw.Draw(S)
        eyes, mouth = {"sleep": ("sleep", "cat"), "open": ("big", "o"), "happy": ("happy", "laugh")}.get(mood, ("big", "smile"))
        _head(d, 380, 250, 210, SKc, eyes=eyes, mouth=mouth)
        for dx, a in [(-18, 200), (0, 230), (18, 260)]:
            d.arc((350 + dx, 20, 410 + dx, 80), a, a + 200, fill=HAIR, width=9)
        return S
    eyes, mouth = {"happy": ("big", "laugh"), "open": ("big", "o"), "worried": ("sparkle", "cat")}.get(mood, ("big", "laugh"))
    im = B1.bebe1(mouth, eyes)
    if mood == "worried":
        d = ImageDraw.Draw(im)
        d.line((450, 380, 525, 350), fill=HAIR, width=13)
        d.line((675, 350, 750, 380), fill=HAIR, width=13)
    sp = _crop(im)
    k = w * 0.78 / sp.height
    return sp.resize((int(sp.width * k), int(sp.height * k)), Image.LANCZOS)


@lru_cache(None)
def heart3d(size, col=(255, 90, 120)):
    S = size * 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    dk = tuple(int(v * 0.84) for v in col)
    r = S * 0.265
    for cx in (S * 0.32, S * 0.68):
        d.ellipse((cx - r, S * 0.36 - r, cx + r, S * 0.36 + r), fill=col)
    d.polygon([(S * 0.075, S * 0.45), (S * 0.925, S * 0.45), (S * 0.5, S * 0.93)], fill=col)
    d.ellipse((S * 0.5 - S * .01, S * 0.55, S * 0.5 + S * .01, S * 0.56), fill=col)
    sh = Image.new("RGBA", (S, S), dk + (0,))
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).ellipse((S * 0.48, S * 0.2, S * 1.05, S * 1.0), fill=90)
    sh.putalpha(Image.fromarray(np.minimum(np.asarray(m), np.asarray(im.split()[3])).astype(np.uint8)))
    im.alpha_composite(sh)
    d = ImageDraw.Draw(im)
    d.ellipse((S * 0.17, S * 0.2, S * 0.34, S * 0.34), fill=(255, 255, 255, 190))
    d.ellipse((S * 0.36, S * 0.17, S * 0.42, S * 0.22), fill=(255, 255, 255, 170))
    return im.resize((size, size), Image.LANCZOS)


@lru_cache(None)
def onesie(col):
    Q2 = 2
    S = 330 * Q2
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    dk = tuple(int(v * 0.88) for v in col)
    def cap(p0, p1, w, f):
        d.line([p0[0] * Q2, p0[1] * Q2, p1[0] * Q2, p1[1] * Q2], fill=f, width=int(w * Q2))
        for x, y in (p0, p1):
            d.ellipse(((x - w / 2) * Q2, (y - w / 2) * Q2, (x + w / 2) * Q2, (y + w / 2) * Q2), fill=f)
    cap((100, 70), (44, 135), 62, col)
    cap((230, 70), (286, 135), 62, col)
    cap((115, 245), (118, 300), 62, col)
    cap((215, 245), (212, 300), 62, col)
    d.rounded_rectangle((92 * Q2, 30 * Q2, 238 * Q2, 280 * Q2), 56 * Q2, fill=col)
    d.rounded_rectangle((185 * Q2, 40 * Q2, 238 * Q2, 270 * Q2), 40 * Q2, fill=dk)
    d.ellipse((128 * Q2, 6 * Q2, 202 * Q2, 66 * Q2), fill=(255, 255, 255))
    for y in (130, 190):
        d.ellipse((158 * Q2, (y - 9) * Q2, 176 * Q2, (y + 9) * Q2), fill=(255, 255, 255))
    return im.resize((330, 330), Image.LANCZOS)


@lru_cache(None)
def bassinet_front():
    Q2 = 2
    Wc, Hc = 900, 560
    im = Image.new("RGBA", (Wc * Q2, Hc * Q2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    top = 150
    d.rounded_rectangle((60 * Q2, top * Q2, 840 * Q2, 540 * Q2), 90 * Q2, fill=(222, 206, 250))
    for i in range(12):
        x = 105 + i * 63
        d.ellipse(((x - 40) * Q2, (top - 26) * Q2, (x + 40) * Q2, (top + 40) * Q2), fill=(222, 206, 250))
    d.rounded_rectangle((60 * Q2, (top + 70) * Q2, 840 * Q2, (top + 150) * Q2), 0, fill=(255, 255, 255))
    for i in range(13):
        d.ellipse(((100 + i * 58 - 9) * Q2, (top + 100) * Q2, (100 + i * 58 + 9) * Q2, (top + 118) * Q2), fill=(255, 196, 214))
    d.rounded_rectangle((60 * Q2, (top + 270) * Q2, 840 * Q2, 540 * Q2), 90 * Q2, fill=(205, 188, 240))
    im = im.resize((Wc, Hc), Image.LANCZOS)
    for sx in (-1, 1):
        B1.put(im, B1.hand("grip"), None, (450 + sx * 150, top + 40), ang=-20 * sx, scale=0.5, mirror=(sx < 0), shadow=True)
    return im


def cloud(d, cx, cy, s, col=(255, 255, 255, 230)):
    for dx, dy, r in [(-60, 0, 55), (0, -30, 70), (65, 0, 55), (0, 20, 60)]:
        d.ellipse((cx + dx * s - r * s, cy + dy * s - r * s, cx + dx * s + r * s, cy + dy * s + r * s), fill=col)


def star(d, x, y, r, col=(255, 214, 120)):
    d.regular_polygon((x, y, r), 5, rotation=18, fill=col)


@lru_cache(None)
def bg_soft(col1=(255, 240, 244), col2=(220, 232, 255)):
    if col1 == (255, 236, 224):
        col1, col2 = (255, 240, 244), (220, 232, 255)
    y = np.linspace(0, 1, H)[:, None, None]
    img = np.array(col1) * (1 - y) + np.array(col2) * y
    im = Image.fromarray(np.broadcast_to(img, (H, W, 3)).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    for cx, cy, s in [(110, 760, 0.7), (960, 700, 0.6), (930, 1260, 0.8), (120, 1330, 0.6)]:
        cloud(d, cx, cy, s, (255, 255, 255, 200))
    for x, yy, r in [(300, 700, 18), (820, 840, 20), (90, 1060, 16), (980, 1060, 18), (540, 1180, 14), (240, 1560, 18), (870, 1580, 16)]:
        star(d, x, yy, r)
    return im


@lru_cache(None)
def bg_nursery(night=False):
    y = np.linspace(0, 1, H)[:, None, None]
    if night:
        top, bot = np.array([62, 66, 130]), np.array([120, 110, 175])
    else:
        top, bot = np.array([255, 238, 242]), np.array([255, 222, 226])
    img = top * (1 - y) + bot * y
    im = Image.fromarray(np.broadcast_to(img, (H, W, 3)).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    fl = (196, 168, 214) if night else (255, 214, 190)
    d.rectangle((0, 1400, W, H), fill=fl)
    d.ellipse((150, 1440, 930, 1660), fill=(255, 190, 210) if not night else (170, 130, 190))
    if night:
        d.ellipse((780, 330, 960, 510), fill=(255, 244, 200))
        d.ellipse((830, 310, 1000, 480), fill=(78, 80, 148))
        for sx, sy, r in [(150, 800, 16), (300, 700, 12), (880, 860, 14), (90, 1100, 12), (960, 1120, 16)]:
            star(d, sx, sy, r, (255, 244, 200))
    else:
        cloud(d, 150, 800, 0.7, (255, 255, 255, 230))
        cloud(d, 930, 760, 0.6, (255, 255, 255, 230))
        for sx, sy, r in [(300, 700, 16), (820, 860, 18), (90, 1100, 14), (980, 1100, 14)]:
            star(d, sx, sy, r)
    bc = (255, 255, 255, 235) if not night else (236, 232, 255, 235)
    d.rounded_rectangle((110, 780, 970, 806), 13, fill=bc)
    for x in range(150, 960, 86):
        d.rounded_rectangle((x - 12, 780, x + 12, 1500), 12, fill=bc)
    return im

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for ts in sys.argv[2:]:
            frame_at(float(ts)).save(f"/home/claude/vida/st_{ts}.png")
    elif sys.argv[1] == "times":
        print(DUR, {k: round(v, 2) for k, v in T.items()})
    else:
        out = sys.argv[2]
        make_audio("/home/claude/vida/audio.m4a")
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-i", "/home/claude/vida/audio.m4a", "-map", "0:v", "-map", "1:a", "-c:a", "copy",
                              "-c:v", "libx264", "-crf", "21", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-shortest", out],
                             stdin=subprocess.PIPE)
        for i in range(int(DUR * FPS)):
            p.stdin.write(frame_at(i / FPS).tobytes())
        p.stdin.close()
        sys.exit(p.wait())
