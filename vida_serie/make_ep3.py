import sys, math, json, subprocess, unicodedata
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from baby3d import render
from sdf_baby import baby

W, H, FPS = 1080, 1920, 30
import os
THEME = os.environ.get("THEME", "A")
PAL = {
 "A": dict(top=(255, 226, 214), bot=(236, 226, 255), soft=((255, 240, 244), (220, 232, 255)), hl=(255, 212, 80), body=(255, 205, 225), stroke=(120, 70, 100), vig=(255, 170, 200), beat=0.5, oct=0),
 "B": dict(top=(150, 206, 255), bot=(226, 248, 240), soft=((190, 226, 255), (232, 250, 244)), hl=(150, 226, 190), body=(255, 232, 160), stroke=(50, 100, 160), vig=(130, 190, 255), beat=0.42, oct=7),
 "C": dict(top=(46, 36, 96), bot=(132, 98, 178), soft=((64, 50, 122), (150, 112, 190)), hl=(255, 196, 120), body=(196, 232, 214), stroke=(36, 22, 76), vig=(20, 14, 60), beat=0.62, oct=-5),
}[THEME]
YEL = PAL["hl"]

FD = "/home/claude/fonts/"
INK = (60, 40, 70)
YEL0 = (255, 212, 80)
BLUE = (110, 170, 255)
PINK = (255, 135, 180)
RED = (255, 80, 100)
GRN = (110, 200, 130)
VD = "/home/claude/videostime/descargas/vida_ep3b/"
OUT = "/home/claude/vida/"
RAW = json.load(open(VD + "voz.json"))
RAW_DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VD + "voz.mp3"],
                               capture_output=True, text=True).stdout)
GAP = 0.5
SEGS = [(0.0, RAW_DUR)]
SEG_OUT = [0.0]
OFF = 0.0
VOICE_END = RAW_DUR
DUR = 63.0


def remap(t):
    return t


WORDS = []
for w in RAW:
    nw = dict(w)
    nw["inicio"] = max(0.0, w["inicio"] - 0.1)
    nw["fin"] = w["fin"] - 0.04
    if nw["fin"] < nw["inicio"] + 0.08:
        nw["fin"] = nw["inicio"] + 0.08
    WORDS.append(nw)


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
T["luna"] = at("luna", 1)
T["dejo"] = at("dejo")
T["encima"] = T["dejo"] - 0.05
T["lo_juro"] = at("juro") - 0.24
T["giro"] = at("giro")
T["miro"] = at("miro", 1)
T["quieta"] = at("quieta")
T["hace"] = at("hace")
T["bebe"] = at("bebe")
T["hoy"] = at("hoy")
T["luna2"] = at("luna", 2)
T["gracias"] = at("gracias")
T["pero"] = at("pero")
T["problema"] = at("problema")
T["son"] = at("son")
T["madrugada"] = at("madrugada")
T["y_luna"] = at("luna", 3) - 0.1
T["sola"] = at("sola")
T["cada"] = at("cada")
T["busca"] = at("busca")
T["algo2"] = at("algo", 2)
T["en_casa"] = at("casa") - 0.2
T["dos"] = at("dos")
T["conejito"] = at("conejito", 1)
T["mio"] = at("mio")
T["osito"] = at("osito", 1)
T["caja"] = at("caja")
T["nadie"] = at("nadie")
T["probe1"] = at("probe", 1)
T["agarro"] = at("agarro")
T["olio"] = at("olio")
T["solto"] = at("solto")
T["probe2"] = at("probe", 2)
T["miro2"] = at("miro", 2)
T["conociera"] = at("conociera")
T["y_no_se"] = at("se", after=44) - 0.2
T["por_eso"] = at("por")
T["es_la"] = at("es", after=47)
T["y_no"] = at("mia") - 0.5
T["lo_que"] = at("abrace") - 0.26
T["y_que"] = at("dentro") - 0.56
T["dentro"] = at("dentro")
T["veinte"] = at("veinte")
T["cajon"] = at("cajon")
T["tu"] = at("tu", after=58)
T["conejito2"] = at("conejito", 3)
T["osito2"] = at("osito", 3)
T["coment"] = at("comenta")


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
            d.text((x - bb[0], y), txt, font=f2, fill=(255, 255, 255), stroke_width=7, stroke_fill=PAL["stroke"])
        x += wd + gap
    sp, o = shadowed(lay, blur=10, off=(0, 8), op=70)
    fr.alpha_composite(sp, (-o, 250 - o))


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



# ====================== EP1 COMICO: PROPS NUEVOS ======================
def sprite(w, h, fn, Q=2):
    im = Image.new("RGBA", (int(w * Q), int(h * Q)), (0, 0, 0, 0))
    fn(ImageDraw.Draw(im), Q)
    return im.resize((int(w), int(h)), Image.LANCZOS)


@lru_cache(None)
def broccoli(s):
    def f(d, Q):
        d.rounded_rectangle((s * .40 * Q, s * .50 * Q, s * .60 * Q, s * .94 * Q), s * .08 * Q, fill=(160, 214, 124))
        for cx, cy, r in [(.28, .42, .20), (.50, .28, .25), (.72, .42, .20), (.38, .54, .17), (.62, .54, .17)]:
            d.ellipse(((cx - r) * s * Q, (cy - r) * s * Q, (cx + r) * s * Q, (cy + r) * s * Q), fill=(72, 172, 96))
        for cx, cy, r in [(.30, .38, .05), (.52, .22, .06), (.70, .40, .05)]:
            d.ellipse(((cx - r) * s * Q, (cy - r) * s * Q, (cx + r) * s * Q, (cy + r) * s * Q), fill=(130, 214, 140))
    return sprite(s, s, f)


@lru_cache(None)
def pizza(s):
    def f(d, Q):
        P = lambda x, y: (x * s * Q, y * s * Q)
        d.polygon([P(.08, .16), P(.92, .16), P(.5, .96)], fill=(255, 205, 96))
        d.rounded_rectangle((.04 * s * Q, .08 * s * Q, .96 * s * Q, .26 * s * Q), .09 * s * Q, fill=(232, 168, 92))
        for x, y, r in [(.30, .38, .07), (.62, .36, .07), (.46, .58, .07), (.50, .78, .045)]:
            d.ellipse(((x - r) * s * Q, (y - r) * s * Q, (x + r) * s * Q, (y + r) * s * Q), fill=(232, 76, 84))
        d.ellipse((.66 * s * Q, .52 * s * Q, .72 * s * Q, .58 * s * Q), fill=(120, 190, 100))
    return sprite(s, s, f)


@lru_cache(None)
def ball(s):
    def f(d, Q):
        d.ellipse((2 * Q, 2 * Q, (s - 2) * Q, (s - 2) * Q), fill=(255, 255, 255), outline=INK, width=int(4 * Q))
        c = s / 2
        pts = [(c + s * .17 * math.cos(math.radians(a)), c + s * .17 * math.sin(math.radians(a))) for a in range(-90, 270, 72)]
        d.polygon([(x * Q, y * Q) for x, y in pts], fill=INK)
        for a in range(-90, 270, 72):
            x0, y0 = c + s * .17 * math.cos(math.radians(a)), c + s * .17 * math.sin(math.radians(a))
            x1, y1 = c + s * .40 * math.cos(math.radians(a)), c + s * .40 * math.sin(math.radians(a))
            d.line([x0 * Q, y0 * Q, x1 * Q, y1 * Q], fill=INK, width=int(4 * Q))
    return sprite(s, s, f)


@lru_cache(None)
def suitcase(s):
    def f(d, Q):
        P = lambda x, y: (x * s * Q, y * s * Q)
        d.arc((.30 * s * Q, .06 * s * Q, .70 * s * Q, .50 * s * Q), 180, 360, fill=(120, 80, 70), width=int(.07 * s * Q))
        d.rounded_rectangle((.08 * s * Q, .26 * s * Q, .92 * s * Q, .90 * s * Q), .10 * s * Q, fill=(214, 128, 104))
        d.rounded_rectangle((.08 * s * Q, .26 * s * Q, .30 * s * Q, .90 * s * Q), .10 * s * Q, fill=(196, 110, 88))
        d.rectangle((.08 * s * Q, .52 * s * Q, .92 * s * Q, .58 * s * Q), fill=(255, 226, 150))
        d.rounded_rectangle((.44 * s * Q, .46 * s * Q, .56 * s * Q, .64 * s * Q), .03 * s * Q, fill=(255, 205, 90))
        d.ellipse((.62 * s * Q, .66 * s * Q, .82 * s * Q, .84 * s * Q), fill=(130, 190, 255))
    return sprite(s, s, f)


def draw_stink(d, cx, cy, s, col=(120, 190, 90)):
    for i, dx in enumerate((-s * .25, 0, s * .25)):
        pts = [(cx + dx + math.sin(k * 1.3 + i) * s * .07, cy + s * .45 - k * s * .15) for k in range(7)]
        d.line(pts, fill=col, width=int(s * .09), joint="curve")


@lru_cache(None)
def sticker(text, size=64, fill=(255, 212, 80), tc=INK, px=44, py=22, outline=None, ow=8):
    f = fred(size, 700)
    bb = f.getbbox(text)
    w, h = bb[2] - bb[0] + px * 2, bb[3] - bb[1] + py * 2
    p = glass_panel(w, h, r=h // 2, fill=tuple(fill) + (255,))
    d = ImageDraw.Draw(p)
    if outline:
        d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, outline=outline, width=ow)
    d.text((px - bb[0], py - bb[1]), text, font=f, fill=tc)
    return p


@lru_cache(None)
def note_img(txt, col=INK):
    w, h = 540, 250
    p = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    d.rounded_rectangle((0, 20, w - 1, h - 1), 22, fill=(255, 247, 214), outline=(232, 206, 140), width=6)
    d.rounded_rectangle((w / 2 - 70, 0, w / 2 + 70, 44), 8, fill=(255, 150, 170, 230))
    f = fred(92, 700)
    bb = f.getbbox(txt)
    d.text((w / 2 - (bb[2] - bb[0]) / 2 - bb[0], 140 - (bb[3] - bb[1]) / 2 - bb[1]), txt, font=f, fill=col)
    return p


@lru_cache(None)
def pollcard(label, kind, big):
    w, h = 380, 400
    p = glass_panel(w, h, r=48)
    d = ImageDraw.Draw(p)
    ic = broccoli(220) if kind == "b" else pizza(220)
    p.alpha_composite(ic, ((w - 220) // 2, 40))
    f = fred(44, 700)
    bb = f.getbbox(label)
    d.text((w / 2 - (bb[2] - bb[0]) / 2 - bb[0], 306 - bb[1]), label, font=f, fill=INK)
    d.rounded_rectangle((26, 270, w - 26, 276), 3, fill=(235, 225, 240))
    return p


def pop(t, t0, dur=0.32):
    return eb((t - t0) / dur) if t >= t0 else 0.0


@lru_cache(None)
def bg_door():
    y = np.linspace(0, 1, H)[:, None, None]
    img = np.array((255, 232, 244)) * (1 - y) + np.array((236, 228, 255)) * y
    im = Image.fromarray(np.broadcast_to(img, (H, W, 3)).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    cloud(d, 130, 760, 0.6, (255, 255, 255, 200))
    cloud(d, 960, 700, 0.5, (255, 255, 255, 200))
    d.rounded_rectangle((190, 470, 890, 1500), 44, fill=(255, 255, 255))
    d.rounded_rectangle((222, 502, 858, 1500), 30, fill=(255, 196, 160))
    for (x0, y0, x1, y1) in [(262, 552, 534, 900), (566, 552, 818, 900), (262, 950, 534, 1400), (566, 950, 818, 1400)]:
        d.rounded_rectangle((x0, y0, x1, y1), 26, fill=(247, 178, 140))
        d.rounded_rectangle((x0 + 14, y0 + 14, x1 - 14, y1 - 14), 18, outline=(255, 216, 188), width=6)
    d.ellipse((770, 980, 832, 1042), fill=(255, 214, 90), outline=(236, 176, 50), width=5)
    d.rectangle((0, 1500, W, H), fill=(255, 218, 208))
    d.rounded_rectangle((150, 1470, 930, 1590), 50, fill=(255, 172, 202))
    for x in range(190, 900, 70):
        d.line([x, 1486, x, 1574], fill=(255, 205, 224), width=6)
    return im


def inf_sym(d, cx, cy, w, col, width=8):
    r = w / 4
    d.ellipse((cx - w / 2, cy - r, cx, cy + r), outline=col, width=width)
    d.ellipse((cx, cy - r, cx + w / 2, cy + r), outline=col, width=width)


def padrinos(t):
    return 0 if t < T["tu"] else min(99, 1 + int((t - T["tu"]) / 0.55))


@lru_cache(None)
def hud_img(n, pb):
    w, h = 920, 128
    p = glass_panel(w, h)
    d = ImageDraw.Draw(p)
    items = [("cake", "Día", "1/"), ("heart", "Padrinos", str(n)), ("coin", "Dinero", "0 €"), ("smile", "Pánico", "100%")]
    cw = w / 4
    for i, (ic, lab, val) in enumerate(items):
        x = i * cw
        if i:
            d.line([x, 24, x, h - 24], fill=(230, 215, 225), width=3)
        if ic == "heart":
            hh = heart3d(int(56 * (1.18 if pb else 1.0)))
            p.alpha_composite(hh, (int(x + 50 - hh.width / 2), int(h / 2 - hh.height / 2)))
        else:
            icon(d, ic, x + 50, h / 2, 52)
        d.text((x + 88, 20), lab, font=fred(26, 600), fill=(150, 130, 150))
        d.text((x + 88, 54), val, font=fred(46, 700), fill=INK)
        if ic == "cake":
            inf_sym(d, x + 88 + fred(46, 700).getlength("1/") + 30, 78, 46, INK, 7)
    return p


def hud(fr, t, pulse=0.0):
    n = padrinos(t)
    pb = 1 if (n > 0 and ((t - T["tu"]) % 0.55) < 0.14) else 0
    sp, o = shadowed(hud_img(n, pb), blur=14, off=(0, 10), op=60)
    fr.alpha_composite(sp, (80 - o, 210 - o))


def confetti(fr, t, t0, dur=1.6, n=46, seed=3):
    if not (t0 <= t <= t0 + dur):
        return
    rnd = np.random.RandomState(seed)
    d = ImageDraw.Draw(fr, "RGBA")
    cols = [(255, 120, 150), (255, 212, 80), (120, 190, 255), (140, 220, 150), (200, 150, 255)]
    for i in range(n):
        a = rnd.uniform(-math.pi * .95, -math.pi * .05)
        v = rnd.uniform(500, 1100)
        x0, y0 = rnd.uniform(200, 880), 1000
        u = t - t0
        x = x0 + math.cos(a) * v * u * .5
        y = y0 + math.sin(a) * v * u + 900 * u * u
        al = int(255 * max(0, min(1, (dur - u) / .4)))
        s = rnd.randint(14, 26)
        c = cols[i % 5] + (al,)
        d.rounded_rectangle([x, y, x + s, y + s * .6], 4, fill=c)


# ====================== VERSION TIERNA ======================
SKIN = B1.SK
SKIN2 = tuple(max(0, c - 22) for c in SKIN[:3])


def theme_bg(t, gx=540, gy=520, ga=0.5, gr=430):
    y = np.linspace(0, 1, H)[:, None, None]
    img = np.array(PAL["top"], np.float32) * (1 - y) + np.array(PAL["bot"], np.float32) * y
    img = np.broadcast_to(img, (H, W, 3)).astype(np.float32)
    col = (255, 244, 200) if THEME != "C" else (255, 214, 150)
    img = glow(img, gx, gy, gr, col, ga)
    return Image.fromarray(img.astype(np.uint8)).convert("RGBA")


def sun_bg(t):
    return theme_bg(t)


def bgs(*a):
    return bg_soft(*PAL["soft"])


def hearts_float(fr, t, t0, n=7, seed=5, dur=2.6, x0=540, y0=1000, spread=300):
    rnd = np.random.RandomState(seed)
    for i in range(n):
        s0 = t0 + i * 0.22
        u = (t - s0) / dur
        if not (0 <= u <= 1):
            continue
        x = x0 + rnd.uniform(-spread, spread) + math.sin(u * 6 + i) * 26
        y = y0 - u * 700 - rnd.uniform(0, 120)
        a = min(1, u * 6) * min(1, (1 - u) * 3)
        sz = int(rnd.choice([56, 72, 90]))
        h = heart3d(sz, (255, 130, 165) if i % 2 else (255, 100, 140)).copy()
        al = h.split()[3].point(lambda v: int(v * a))
        h.putalpha(al)
        place(fr, h, x, y, 1.0, rot=math.sin(u * 5 + i) * 14, shadow=False)


def zzz(fr, t):
    for i in range(3):
        u = ((t * 0.55 + i / 3) % 1.0)
        f = fred(int(70 + 40 * u), 700)
        im = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((100, 100), "z", font=f, fill=(150, 150, 235, int(255 * min(1, u * 5) * (1 - u))), anchor="mm")
        place(fr, im, 700 + u * 130 + i * 6, 850 - u * 330, 1.0, shadow=False)


def _cap(d, x0, y0, x1, y1, fill, ol=None, ow=0):
    d.rounded_rectangle((x0, y0, x1, y1), min(x1 - x0, y1 - y0) // 2, fill=fill, outline=ol, width=ow)


@lru_cache(None)
def hand_sprite(c, Q=2):
    """manita de bebe (vista de la espalda) agarrando un dedo vertical. c: 0 abierta -> 1 agarrando. Lienzo 700x1000."""
    Wl, Hl = 700, 1090
    im = Image.new("RGBA", (Wl * Q, Hl * Q), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    S = lambda *v: [x * Q for x in v]
    SK1, SK2, SK3 = (255, 218, 194), (238, 180, 152), (255, 238, 226)
    OL = (226, 160, 134, 255)
    # dedo del adulto (sube desde abajo)
    d.rounded_rectangle(S(290, 230, 426, 1300), 68 * Q, fill=(232, 182, 154, 255))
    d.rounded_rectangle(S(290, 230, 414, 1300), 62 * Q, fill=(250, 206, 180, 255))
    d.ellipse(S(312, 262, 340, 300), fill=(255, 238, 226, 200))
    d.arc(S(330, 330, 400, 350), 20, 160, fill=(226, 170, 144, 255), width=3 * Q)
    for yy in (840, 890):
        d.arc(S(280, yy, 420, yy + 36), 20, 160, fill=(226, 170, 144, 255), width=3 * Q)
    base = im
    im = Image.new("RGBA", (Wl * Q, Hl * Q), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    # muneca + manga
    d.rounded_rectangle(S(470, 700, 668, 980), 80 * Q, fill=SK2 + (255,))
    d.rounded_rectangle(S(470, 690, 658, 960), 80 * Q, fill=SK1 + (255,))
    # dorso de la mano
    d.rounded_rectangle(S(430, 372, 662, 780), 112 * Q, fill=SK2 + (255,))
    d.rounded_rectangle(S(430, 362, 656, 768), 112 * Q, fill=SK1 + (255,))
    d.ellipse(S(470, 400, 560, 470), fill=SK3 + (150,))
    d.ellipse(S(500, 560, 600, 640), fill=(255, 150, 160, 95))
    for i, x in enumerate((482, 526, 570, 612)):
        d.ellipse(S(x - 13, 420 + i * 6, x + 13, 446 + i * 6), fill=SK2 + (255,))
        d.ellipse(S(x - 8, 423 + i * 6, x + 7, 438 + i * 6), fill=SK1 + (255,))
    # manga lavanda con volante
    d.rounded_rectangle(S(430, 930, 720, 1010), 34 * Q, fill=(228, 216, 252, 255))
    for k in range(7):
        d.ellipse(S(420 + k * 42, 902, 474 + k * 42, 962), fill=(244, 238, 255, 255), outline=(214, 200, 244, 255), width=2 * Q)
    # dedos que envuelven el dedo del adulto
    for i in range(4):
        y = 388 + i * 84 + (1 - c) * (i - 1.5) * 28
        x0 = 218 - (1 - c) * 150 + (16 if i == 3 else 0) + (6 if i == 0 else 0)
        h = 86
        d.rounded_rectangle(S(x0, y + 8, 590, y + h + 8), 43 * Q, fill=OL)
        d.rounded_rectangle(S(x0, y, 590, y + h), 43 * Q, fill=SK1 + (255,))
        d.rounded_rectangle(S(x0 + 26, y + 10, 400, y + 26), 8 * Q, fill=SK3 + (170,))
        d.arc(S(x0 + 64, y + 18, x0 + 104, y + h - 14), 100, 260, fill=SK2 + (255,), width=3 * Q)
        d.arc(S(x0 + 150, y + 18, x0 + 190, y + h - 14), 100, 260, fill=SK2 + (255,), width=3 * Q)
    # pulgar por encima
    tx = 292 - (1 - c) * 120
    for (ex, ey) in ((590, 378), (tx + 40, 332 - (1 - c) * 40)):
        d.ellipse(S(ex - 50, ey - 40, ex + 50, ey + 60), fill=OL)
    d.line(S(590, 378, tx + 40, 332 - (1 - c) * 40), fill=OL, width=100 * Q)
    for (ex, ey) in ((590, 368), (tx + 40, 322 - (1 - c) * 40)):
        d.ellipse(S(ex - 48, ey - 38, ex + 48, ey + 58), fill=SK1 + (255,))
    d.line(S(590, 368, tx + 40, 322 - (1 - c) * 40), fill=SK1 + (255,), width=96 * Q)
    d.ellipse(S(tx + 14, 298 - (1 - c) * 40, tx + 66, 340 - (1 - c) * 40), fill=(255, 228, 224, 255), outline=(244, 192, 188, 255), width=2 * Q)
    d.ellipse(S(tx + 120, 296 - (1 - c) * 40, tx + 170, 316 - (1 - c) * 40), fill=(255, 255, 255, 110))
    base.alpha_composite(im, (0, 80 * Q))
    return base.resize((Wl, Hl), Image.LANCZOS)


def hand_scene(t, t0):
    fr = bg_soft((255, 236, 240), (255, 222, 214)).copy()
    u = eo((t - t0) / 0.9)
    close = eo((t - T["juntos"]) / 0.45)
    cq = round(close * 8) / 8
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    gd.ellipse((120, 880, 960, 1560), fill=(255, 236, 200, 150))
    g = g.filter(ImageFilter.GaussianBlur(80))
    fr.alpha_composite(g)
    sp = hand_sprite(cq)
    dy = 420 * (1 - u)
    place(fr, sp, 540 - 70, 1290 + dy + math.sin(t * 2) * 6 - (10 * close * math.sin(t * 5)), 1.05, shadow=True)
    baby = baby_s("happy" if t > T["juntos"] else "open", 640)
    place(fr, baby, 540, 700 + math.sin(t * 2.2) * 6, 1.2 * (0.9 + 0.1 * eb((t - t0) / 0.5)), shadow=False)
    return fr


def card_ni(kind, t, t0, pulse):
    col = BLUE if kind == "nino" else PINK
    txt = "NIÑO" if kind == "nino" else "NIÑA"
    p = glass_panel(400, 360, r=60, fill=(255, 255, 255, 240))
    d = ImageDraw.Draw(p)
    d.rounded_rectangle((16, 16, 384, 344), 48, outline=col + (255,), width=10)
    h = heart3d(150, (110, 170, 255) if kind == "nino" else (255, 120, 170))
    p.alpha_composite(h, (200 - h.width // 2, 40))
    f = fred(84, 700)
    bb = f.getbbox(txt)
    d.text((200 - (bb[2] - bb[0]) / 2 - bb[0], 250 - bb[1]), txt, font=f, fill=INK)
    k = pop(t, t0, 0.4) * (1 + pulse * 0.045 * math.sin((t - t0) * 6))
    return p, k


@lru_cache(None)
def vignette():
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((X - W / 2) / (W * .75)) ** 2 + ((Y - H / 2) / (H * .72)) ** 2)
    a = np.clip((r - .55) * .5, 0, .28 if THEME != 'C' else .5)
    arr = np.zeros((H, W, 4), np.uint8)
    arr[..., 0], arr[..., 1], arr[..., 2] = PAL["vig"]
    arr[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(arr)


def polish(fr, t):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")
    rnd = np.random.RandomState(11)
    for i in range(14):
        x = rnd.uniform(0, W); y0 = rnd.uniform(0, H); r = rnd.uniform(40, 110); sp = rnd.uniform(14, 40)
        y = (y0 - t * sp) % (H + 200) - 100
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 34))
    ov = ov.filter(ImageFilter.GaussianBlur(16))
    d = ImageDraw.Draw(ov, "RGBA")
    for i in range(16):
        x = rnd.uniform(60, 1020); y = rnd.uniform(160, 1450)
        tw = 0.5 + 0.5 * math.sin(t * 3 + i * 1.7)
        r = 5 + 9 * tw
        a = int(150 * tw)
        d.line((x - r, y, x + r, y), fill=(255, 255, 255, a), width=3)
        d.line((x, y - r, x, y + r), fill=(255, 255, 255, a), width=3)
    if THEME == 'C':
        d2 = ImageDraw.Draw(ov, 'RGBA')
        r2 = np.random.RandomState(4)
        for i in range(40):
            x = r2.uniform(0, W); y = r2.uniform(150, 1500); tw = 0.5 + 0.5 * math.sin(t * 2 + i); rr = 3 + 5 * tw
            d2.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 245, 210, int(80 + 150 * tw)))
    fr.alpha_composite(ov)
    fr.alpha_composite(vignette())
    return fr



@lru_cache(None)
def baby_full(mood, ph):
    Q = 2
    Wc, Hc = 900, 900
    im = Image.new("RGBA", (Wc * Q, Hc * Q), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    S = lambda *v: [x * Q for x in v]
    sk = tuple(SKIN[:3]) + (255,)
    sk2 = tuple(max(0, c - 22) for c in SKIN[:3]) + (255,)
    BC = tuple(PAL["body"]) + (255,)
    BC2 = tuple(max(0, c - 28) for c in PAL["body"]) + (255,)
    for x in (385, 515):
        d.ellipse(S(x - 58, 792, x + 58, 868), fill=sk2)
        d.ellipse(S(x - 58, 784, x + 58, 858), fill=sk)
        d.ellipse(S(x - 28, 808, x + 28, 846), fill=(255, 170, 170, 120))
    d.rounded_rectangle(S(290, 440, 610, 840), 125 * Q, fill=BC2)
    d.rounded_rectangle(S(290, 440, 610, 826), 125 * Q, fill=BC)
    d.ellipse(S(330, 470, 420, 520), fill=(255, 255, 255, 90))
    for yy in (650, 705, 760):
        d.ellipse(S(440, yy, 462, yy + 22), fill=(255, 255, 255, 230))
    # bracitos que saludan
    for side in (-1, 1):
        a = math.radians(38 + 24 * math.sin(ph * 2 * math.pi / 24 + (0 if side < 0 else 1.6)))
        sx, sy = 450 + side * 122, 540
        ex, ey = sx + side * math.cos(a) * 190, sy - math.sin(a) * 190
        mx, my = sx + (ex - sx) * 0.45, sy + (ey - sy) * 0.45
        d.line(S(sx, sy, ex, ey), fill=sk2, width=88 * Q)
        d.ellipse(S(ex - 44, ey - 44, ex + 44, ey + 44), fill=sk2)
        d.line(S(sx, sy - 4, ex, ey - 4), fill=sk, width=84 * Q)
        d.ellipse(S(ex - 42, ey - 46, ex + 42, ey + 38), fill=sk)
        d.ellipse(S(ex - 24, ey - 6, ex + 4, ey + 20), fill=(255, 150, 160, 110))
        d.line(S(sx, sy - 4, mx, my - 4), fill=BC, width=96 * Q)
        d.ellipse(S(mx - 48, my - 52, mx + 48, my + 44), fill=BC)
    im = im.resize((Wc, Hc), Image.LANCZOS)
    head = baby_s(mood, 640)
    im.alpha_composite(head, (70, 0))
    return im


def pb(fr, mood, cx, cy, k, rot, t):
    ph = int((t * 1.6 % 1.0) * 24)
    place(fr, baby_full(mood, ph), cx, cy + 200 * k, k, rot=rot, shadow=False)


def tag_sprite(txt, col):
    w, h = 420, 640
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    d.line((w // 2, 0, w // 2, 300), fill=(200, 160, 190, 255), width=8)
    d.rounded_rectangle((20, 300, w - 20, 560), 46, fill=(255, 255, 255, 255), outline=col + (255,), width=10)
    d.ellipse((w // 2 - 16, 316, w // 2 + 16, 348), fill=col + (255,))
    f = fred(58, 700)
    bb = f.getbbox(txt)
    d.text((w // 2 - (bb[2] - bb[0]) / 2 - bb[0], 450 - (bb[3] - bb[1]) / 2 - bb[1]), txt, font=f, fill=INK)
    return im


def hang(fr, im, ax, ay, ang):
    sp = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    a = math.radians(ang)
    h = im.height
    cx = ax + h / 2 * math.sin(a)
    cy = ay + h / 2 * math.cos(a)
    sp2, o = shadowed(sp, blur=14, off=(0, 10), op=60)
    fr.alpha_composite(sp2, (int(cx - sp.width / 2 - o), int(cy - sp.height / 2 - o)))


def rays(fr, t):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")
    for i in range(7):
        a = -math.pi / 2 + (i - 3) * 0.28 + math.sin(t * 0.7 + i) * 0.04
        x1 = 540 + math.cos(a) * 1800
        y1 = 420 - math.sin(a) * 1800 * -1
        d.polygon([(540, 420), (540 + math.cos(a - .05) * 1800, 420 - math.sin(a - .05) * -1800), (540 + math.cos(a + .05) * 1800, 420 - math.sin(a + .05) * -1800)], fill=(255, 244, 210, 46))
    ov = ov.filter(ImageFilter.GaussianBlur(10))
    fr.alpha_composite(ov)


def drift_clouds(fr, t, seed=2):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")
    rnd = np.random.RandomState(seed)
    for i in range(4):
        y = rnd.uniform(250, 1350); s = rnd.uniform(.5, .9); sp = rnd.uniform(30, 70) * (1 if i % 2 else -1)
        x = (rnd.uniform(0, W) + t * sp) % (W + 400) - 200
        cloud(d, x, y, s, (255, 255, 255, 190))
    fr.alpha_composite(ov)


def sway(t, a=3.0, f=1.7, ph=0):
    return math.sin(t * f + ph) * a


def breathe(t):
    return 1 + 0.018 * math.sin(t * 2.6)


def balloons(fr, t):
    d = ImageDraw.Draw(fr, "RGBA")
    for i, (x, col) in enumerate([(170, (255, 150, 180)), (910, (255, 214, 100)), (760, (170, 150, 255))]):
        y = 520 + 50 * math.sin(t * 1.3 + i * 2) + i * 120
        d.line((x, y + 70, x + math.sin(t + i) * 20, y + 330), fill=(255, 255, 255, 200), width=4)
        d.ellipse((x - 60, y - 80, x + 60, y + 80), fill=col + (255,))
        d.ellipse((x - 34, y - 56, x - 14, y - 30), fill=(255, 255, 255, 140))


def moon(fr, t):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    cx, cy = 840, 560
    d.ellipse((cx - 120, cy - 120, cx + 120, cy + 120), fill=(255, 236, 170, 255))
    d.ellipse((cx - 70, cy - 150, cx + 150, cy + 80), fill=(0, 0, 0, 0))
    g = ov.filter(ImageFilter.GaussianBlur(40))
    fr.alpha_composite(g)
    fr.alpha_composite(ov)


def door_scene(t, mood, k=1.0, y=1090):
    if THEME == "B":
        fr = theme_bg(t, 800, 380, 0.6, 380)
        drift_clouds(fr, t, 1)
        balloons(fr, t)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        cloud(d, 540, 1290, 2.6, (255, 255, 255, 255))
        fr.alpha_composite(ov)
        place(fr, baby_s(mood, 640), 540, y + 40 + math.sin(t * 1.6) * 8, k * breathe(t), rot=sway(t, 1.5, 1.2), shadow=False)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        cloud(d, 380, 1370, 1.5, (255, 255, 255, 255))
        cloud(d, 720, 1380, 1.6, (255, 255, 255, 255))
        fr.alpha_composite(ov)
        return fr
    if THEME == "C":
        fr = theme_bg(t, 540, 1000, 0.55, 520)
        moon(fr, t)
        place(fr, baby_s(mood, 640), 540, y + math.sin(t * 1.6) * 7, k * breathe(t), rot=sway(t, 1.5, 1.2), shadow=False)
        place(fr, bassinet_front(), 540, 1372, 1.0, shadow=False)
        return fr
    fr = sun_bg(min(t + 3, 6))
    rays(fr, t)
    dr = bg_door().copy()
    dr.putalpha(Image.new("L", (W, H), 150))
    fr.alpha_composite(dr)
    place(fr, baby_s(mood, 640), 540, y + math.sin(t * 1.6) * 7, k * breathe(t), rot=sway(t, 1.5, 1.2), shadow=False)
    place(fr, bassinet_front(), 540, 1372, 1.0, shadow=False)
    return fr



@lru_cache(None)
def life_panel(q):
    p = q / 40.0
    w, h = 940, 300
    im = glass_panel(w, h, r=60, fill=(255, 255, 255, 240))
    d = ImageDraw.Draw(im)
    f = fred(50, 700)
    d.text((w / 2, 58), "Toda su vida", font=f, fill=INK, anchor="mm")
    x0, x1, y = 110, 830, 150
    d.line((x0, y, x1, y), fill=(225, 215, 235, 255), width=14)
    d.line((x0, y, x0 + (x1 - x0) * p, y), fill=(255, 130, 170, 255), width=14)
    labs = ["Bebé", "Niñez", "Joven", "Adulto", "Final"]
    fl = fred(32, 600)
    for i, lb in enumerate(labs):
        x = x0 + (x1 - x0) * i / 4
        on = p >= i / 4 - 0.01
        d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=(255, 130, 170, 255) if on else (240, 232, 246, 255), outline=(255, 255, 255, 255), width=5)
        d.text((x, y + 58), lb, font=fl, fill=INK if on else (170, 150, 180), anchor="mm")
    return im


def life_scene(t):
    fr = bgs().copy()
    drift_clouds(fr, t, 6)
    pb(fr, "happy", 540, 600 + math.sin(t * 2.4) * 8, 0.85, sway(t, 3, 2.2), t)
    p = max(0.0, min(1.0, (t - T["vosotros"]) / (T["dia"] + 0.5 - T["vosotros"])))
    place(fr, life_panel(int(p * 40)), 540, 1240, pop(t, T["vosotros"] - 0.05, 0.4), shadow=True)
    hearts_float(fr, t, T["vosotros"], 8, 12, 2.4, 540, 1100, 320)
    return fr


# ================= EP 2 : el nombre =================
def note_sprite(col):
    im = Image.new("RGBA", (120, 160), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((12, 100, 66, 140), fill=col)
    d.rectangle((56, 22, 68, 122), fill=col)
    d.polygon([(68, 22), (108, 52), (68, 66)], fill=col)
    return im


def notes_float(fr, t, t0, n=8, seed=2, x0=540, y0=1250, spread=300, dur=2.6):
    rnd = np.random.RandomState(seed)
    cols = [(255, 214, 120, 255), (255, 150, 190, 255), (190, 170, 255, 255)]
    for i in range(n):
        s0 = t0 + i * 0.3
        u = (t - s0) / dur
        if not (0 <= u <= 1):
            continue
        x = x0 + rnd.uniform(-spread, spread) + math.sin(u * 5 + i) * 30
        y = y0 - u * 760
        a = min(1, u * 6) * min(1, (1 - u) * 3)
        s = note_sprite(cols[i % 3])
        s.putalpha(s.split()[3].point(lambda v: int(v * a)))
        place(fr, s, x, y, 1.0, rot=math.sin(u * 4 + i) * 14, shadow=False)


def rings(fr, t, t0, cx, cy):
    if t < t0:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")
    for i in range(3):
        u = ((t - t0) * 0.7 + i / 3.0) % 1.0
        r = 170 + u * 420
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 214, 150, int(190 * (1 - u))), width=9)
    fr.alpha_composite(ov)


@lru_cache(None)
def moon_icon(size=150):
    S = size * 3
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((S * .1, S * .1, S * .9, S * .9), fill=(255, 214, 110, 255))
    cut = Image.new("L", (S, S), 0)
    ImageDraw.Draw(cut).ellipse((S * .32, S * .02, S * 1.0, S * .78), fill=255)
    im.paste((0, 0, 0, 0), (0, 0), cut)
    return im.resize((size, size), Image.LANCZOS)


def name_card(kind, t, t0, hi):
    col = (170, 150, 255) if kind == "luna" else PINK
    txt = "LUNA" if kind == "luna" else "ALMA"
    p = glass_panel(400, 360, r=60, fill=(255, 255, 255, 240))
    d = ImageDraw.Draw(p)
    d.rounded_rectangle((16, 16, 384, 344), 48, outline=col + (255,), width=10)
    ic = moon_icon(150) if kind == "luna" else heart3d(150, (255, 120, 170))
    p.alpha_composite(ic, (200 - ic.width // 2, 40))
    f = fred(84, 700)
    bb = f.getbbox(txt)
    d.text((200 - (bb[2] - bb[0]) / 2 - bb[0], 250 - bb[1]), txt, font=f, fill=INK)
    k = pop(t, t0, 0.4) * (1 + hi * 0.05 * math.sin((t - t0) * 7))
    return p, k


@lru_cache(None)
def window_sprite():
    w, h = 380, 560
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 60, fill=(255, 244, 232, 255))
    g = Image.new("RGBA", (w - 56, h - 56))
    gd = ImageDraw.Draw(g)
    for y in range(h - 56):
        u = y / (h - 56)
        gd.line((0, y, w, y), fill=(int(40 + 60 * u), int(36 + 40 * u), int(110 + 50 * u), 255))
    m = Image.new("L", g.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, g.width - 1, g.height - 1), 40, fill=255)
    im.paste(g, (28, 28), m)
    mi = moon_icon(130)
    im.alpha_composite(mi, (190, 90))
    d = ImageDraw.Draw(im)
    for (x, y, r) in ((100, 120, 6), (150, 250, 5), (90, 330, 7), (250, 330, 5), (220, 440, 6)):
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 245, 210, 255))
    d.rectangle((w // 2 - 6, 28, w // 2 + 6, h - 28), fill=(255, 244, 232, 255))
    d.rectangle((28, h // 2 - 6, w - 28, h // 2 + 6), fill=(255, 244, 232, 255))
    return im


@lru_cache(None)
def stk(text, size=64, fill=(255, 212, 80)):
    return sticker(text, size, fill, INK)



# ---------- fondos variados ----------
@lru_cache(None)
def _bgk(kind):
    y = np.linspace(0, 1, H)[:, None, None]
    P = {
     "dawn": ((255, 196, 170), (255, 150, 182), 540, 520, 480, .8, (255, 244, 200)),
     "day": ((140, 206, 255), (255, 232, 244), 540, 330, 520, .7, (255, 255, 255)),
     "warm": ((255, 216, 190), (255, 168, 170), 540, 1000, 560, .7, (255, 242, 212)),
     "lamp": ((86, 52, 108), (255, 168, 138), 540, 1050, 560, .75, (255, 214, 150)),
     "lilac": ((186, 166, 255), (255, 200, 232), 540, 800, 520, .6, (255, 255, 255)),
    }
    if kind == "split":
        L = np.array((24, 24, 80), np.float32) * (1 - y) + np.array((74, 64, 156), np.float32) * y
        R = np.array((255, 214, 196), np.float32) * (1 - y) + np.array((255, 140, 176), np.float32) * y
        L = L * np.ones((H, W, 3), np.float32); R = R * np.ones((H, W, 3), np.float32)
        X = np.arange(W)[None, :, None] * np.ones((H, W, 1)); Yp = np.arange(H)[:, None, None] * np.ones((H, W, 1))
        mk = (X < 540 + (Yp - 960) * 0.12).astype(np.float32)
        return Image.fromarray((L * mk + R * (1 - mk)).astype(np.uint8)).convert("RGBA")
    top, bot, gx, gy, gr, ga, gc = P[kind]
    img = np.array(top, np.float32) * (1 - y) + np.array(bot, np.float32) * y
    img = np.broadcast_to(img, (H, W, 3)).astype(np.float32)
    img = glow(img, gx, gy, gr, gc, ga)
    return Image.fromarray(img.astype(np.uint8)).convert("RGBA")


def bgv(kind, t=0.0, dots=False):
    fr = _bgk(kind).copy()
    if dots:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for gy in range(0, H, 150):
            for gx in range(-60 + (gy // 150 % 2) * 75, W + 60, 150):
                d.ellipse((gx - 7, gy - 7, gx + 7, gy + 7), fill=(255, 255, 255, 70))
        fr.alpha_composite(ov)
    return fr


# ---------- bebe con poses ----------
def arm_end(side, pose, ph):
    sx, sy = 450 + side * 122, 540
    s = math.sin(ph)
    if pose == "wave":
        a = math.radians(38 + 24 * math.sin(ph + (0 if side < 0 else 1.6)))
        return sx + side * math.cos(a) * 190, sy - math.sin(a) * 190
    if pose == "up":
        return sx + side * (62 + 18 * s), sy - 205 + 22 * math.sin(ph + side)
    if pose == "clap":
        g = abs(math.sin(ph * 0.75))
        return 450 + side * (16 + 78 * g), 640 - 24 * g
    if pose == "hug":
        return 450 - side * 40, 590
    if pose == "cover":
        return 450 + side * 64, 262 + 5 * s
    return sx + side * 95, sy + 175


@lru_cache(None)
def baby_full2(mood, pose, ph):
    Q = 2
    Wc, Hc = 900, 900
    im = Image.new("RGBA", (Wc * Q, Hc * Q), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    S = lambda *v: [x * Q for x in v]
    sk = tuple(SKIN[:3]) + (255,)
    sk2 = tuple(max(0, c - 22) for c in SKIN[:3]) + (255,)
    BC = tuple(PAL["body"]) + (255,)
    BC2 = tuple(max(0, c - 28) for c in PAL["body"]) + (255,)
    for x in (385, 515):
        d.ellipse(S(x - 58, 792, x + 58, 868), fill=sk2)
        d.ellipse(S(x - 58, 784, x + 58, 858), fill=sk)
        d.ellipse(S(x - 28, 808, x + 28, 846), fill=(255, 170, 170, 120))
    d.rounded_rectangle(S(290, 440, 610, 840), 125 * Q, fill=BC2)
    d.rounded_rectangle(S(290, 440, 610, 826), 125 * Q, fill=BC)
    d.ellipse(S(330, 470, 420, 520), fill=(255, 255, 255, 90))
    for yy in (650, 705, 760):
        d.ellipse(S(440, yy, 462, yy + 22), fill=(255, 255, 255, 230))
    phase = ph * 2 * math.pi / 24

    def arm(layer_d, side):
        sx, sy = 450 + side * 122, 540
        ex, ey = arm_end(side, pose, phase)
        mx, my = sx + (ex - sx) * 0.45, sy + (ey - sy) * 0.45
        layer_d.line(S(sx, sy, ex, ey), fill=sk2, width=88 * Q)
        layer_d.ellipse(S(ex - 44, ey - 44, ex + 44, ey + 44), fill=sk2)
        layer_d.line(S(sx, sy - 4, ex, ey - 4), fill=sk, width=84 * Q)
        layer_d.ellipse(S(ex - 42, ey - 46, ex + 42, ey + 38), fill=sk)
        layer_d.ellipse(S(ex - 24, ey - 6, ex + 4, ey + 20), fill=(255, 150, 160, 110))
        layer_d.line(S(sx, sy - 4, mx, my - 4), fill=BC, width=96 * Q)
        layer_d.ellipse(S(mx - 48, my - 52, mx + 48, my + 44), fill=BC)

    if pose != "cover":
        for side in (-1, 1):
            arm(d, side)
    im = im.resize((Wc, Hc), Image.LANCZOS)
    head = baby_s(mood, 640)
    im.alpha_composite(head, (70, 0))
    if pose == "cover":
        im2 = Image.new("RGBA", (Wc * Q, Hc * Q), (0, 0, 0, 0))
        d2 = ImageDraw.Draw(im2, "RGBA")
        for side in (-1, 1):
            arm(d2, side)
        im.alpha_composite(im2.resize((Wc, Hc), Image.LANCZOS))
    return im


def pb2(fr, mood, pose, cx, cy, k, rot, t, speed=1.6, bounce=0.0):
    ph = int((t * speed % 1.0) * 24)
    place(fr, baby_full2(mood, pose, ph), cx, cy + 200 * k - bounce, k, rot=rot, shadow=False)


def tears(fr, t, t0, y0=1088, k=1.0):
    if t < t0:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")
    for side in (-1, 1):
        for j in range(2):
            u = ((t - t0) * 1.5 + j * 0.5 + (0.2 if side > 0 else 0)) % 1.0
            x = 540 + side * 96 * k + side * u * 8
            y = y0 + 34 + u * 180
            a = int(235 * (1 - u) * min(1, u * 8))
            d.ellipse((x - 11, y - 5, x + 11, y + 20), fill=(120, 190, 255, a))
            d.polygon([(x - 9, y), (x + 9, y), (x, y - 20)], fill=(120, 190, 255, a))
    fr.alpha_composite(ov)


def night_scene(t, mood, k=1.0, rock=0.0, y=1090):
    fr = theme_bg(t, 540, 1000, .55, 520)
    moon(fr, t)
    place(fr, baby_s(mood, 640), 540 + rock * 5, y + math.sin(t * 1.6) * 6, k * breathe(t), rot=sway(t, 1.2, 1.2) + rock, shadow=False)
    place(fr, bassinet_front(), 540, 1372, 1.0, rot=rock * 0.5, shadow=False)
    return fr


def door_night(t, mood):
    fr = theme_bg(t, 540, 1000, .5, 520)
    dr = bg_door().copy()
    dr.putalpha(Image.new("L", (W, H), 120))
    fr.alpha_composite(dr)
    place(fr, baby_s(mood, 640), 540, 1090 + math.sin(t * 1.6) * 6, breathe(t), rot=sway(t, 1.2, 1.2), shadow=False)
    place(fr, bassinet_front(), 540, 1372, 1.0, shadow=False)
    return fr


def polish(fr, t):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")
    rnd = np.random.RandomState(11)
    for i in range(16):
        x = rnd.uniform(60, 1020); y = rnd.uniform(160, 1450)
        tw = 0.5 + 0.5 * math.sin(t * 3 + i * 1.7)
        r = 5 + 9 * tw
        a = int(150 * tw)
        d.line((x - r, y, x + r, y), fill=(255, 255, 255, a), width=3)
        d.line((x, y - r, x, y + r), fill=(255, 255, 255, a), width=3)
    fr.alpha_composite(ov)
    fr.alpha_composite(vignette())
    return fr


def bounds():
    return sorted(set([T["vos1"] - 0.05, T["encontre"] - 0.1, T["vosotros"] - 0.05, T["anoche1"] - 0.1, T["cante"] - 0.1,
                       T["cayo"] - 0.1, T["miro"] - 0.1, T["rio"] - 0.1, T["ahi"] - 0.1, T["reconoce"] - 0.1, T["tengo"] - 0.1,
                       T["raro"] - 0.1, T["anoche2"] - 0.1, T["este"] - 0.1, T["tu"] - 0.1]))


STAGE = 0          # 0 = cuna (bebe). Siguientes etapas cambian cuna->cama, juguetes->libros, etc.
AGE_LABEL = "0"
HAIRc = (150, 105, 80)
GIRL_BODY = (255, 192, 214)


def _lin(top, bot, h, y0=0, y1=None):
    y1 = h if y1 is None else y1
    y = np.clip((np.arange(h) - y0) / max(1, (y1 - y0)), 0, 1)[:, None, None]
    return np.array(top, np.float32) * (1 - y) + np.array(bot, np.float32) * y


@lru_cache(None)
def baby_s3(mood, girl=True):
    S = Image.new("RGBA", (760, 560), (0, 0, 0, 0))
    d = ImageDraw.Draw(S)
    E = {"sleep": ("sleep", "cat"), "happy": ("happy", "laugh"), "open": ("big", "o"), "smile": ("big", "smile"),
         "worried": ("big", "cat"), "cry": ("sleep", "laugh"), "wow": ("sparkle", "o"), "sparkle": ("sparkle", "smile"),
         "shy": ("happy", "smile")}[mood]
    R, cx, cy = 210, 380, 250
    _head(d, cx, cy, R, SKc, eyes=E[0], mouth=E[1])
    ey = cy + R * .12
    brow = (112, 78, 86, 255)

    def brows(a_in, a_out):
        for s in (-1, 1):
            ex = cx + s * R * .42
            yb = ey - R * .38
            p0 = (ex - s * R * .17, yb + a_in)
            p1 = (ex + s * R * .17, yb + a_out)
            d.line((p0, p1), fill=brow, width=9)
            for p in (p0, p1):
                d.ellipse((p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4), fill=brow)
    if mood in ("worried", "cry"):
        brows(-16, 8)
    if mood == "wow":
        brows(-24, -24)
        d.ellipse((cx - R * .09, cy + R * .46, cx + R * .09, cy + R * .7), fill=(206, 96, 112))
        d.ellipse((cx - R * .05, cy + R * .56, cx + R * .05, cy + R * .68), fill=(255, 150, 160))
    if mood == "cry":
        for s in (-1, 1):
            ex = cx + s * R * .42
            d.polygon([(ex - 9, ey + R * .12), (ex + 9, ey + R * .12), (ex + s * 22 + 12, ey + R * .7), (ex + s * 22 - 12, ey + R * .7)], fill=(130, 200, 255, 190))
    if mood == "shy":
        for s in (-1, 1):
            ex = cx + s * R * .42
            d.ellipse((ex - R * .22, ey + R * .2, ex + R * .22, ey + R * .42), fill=(255, 130, 150, 150))
    for dx, a in [(-18, 200), (0, 230), (18, 260)]:
        d.arc((350 + dx, 20, 410 + dx, 80), a, a + 200, fill=HAIRc, width=9)
    if girl:
        P, P2 = (255, 120, 170, 255), (255, 170, 205, 255)
        d.ellipse((424, 50, 470, 98), fill=P)
        d.ellipse((474, 50, 520, 98), fill=P)
        d.ellipse((432, 58, 452, 74), fill=P2)
        d.ellipse((492, 58, 512, 74), fill=P2)
        d.ellipse((456, 62, 488, 92), fill=(235, 84, 140, 255))
    return S


@lru_cache(None)
def baby_full3(mood, pose, ph):
    Q = 2
    Wc, Hc = 900, 900
    im = Image.new("RGBA", (Wc * Q, Hc * Q), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    S = lambda *v: [x * Q for x in v]
    sk = tuple(SKIN[:3]) + (255,)
    sk2 = tuple(max(0, c - 22) for c in SKIN[:3]) + (255,)
    BC = GIRL_BODY + (255,)
    BC2 = tuple(max(0, c - 28) for c in GIRL_BODY) + (255,)
    for x in (385, 515):
        d.ellipse(S(x - 58, 792, x + 58, 868), fill=sk2)
        d.ellipse(S(x - 58, 784, x + 58, 858), fill=sk)
    d.rounded_rectangle(S(290, 440, 610, 840), 125 * Q, fill=BC2)
    d.rounded_rectangle(S(290, 440, 610, 826), 125 * Q, fill=BC)
    d.ellipse(S(330, 470, 420, 520), fill=(255, 255, 255, 110))
    for yy in (650, 705, 760):
        d.ellipse(S(440, yy, 462, yy + 22), fill=(255, 255, 255, 230))
    phase = ph * 2 * math.pi / 24

    def arm(dd, side):
        sx, sy = 450 + side * 122, 540
        ex, ey = arm_end(side, pose, phase)
        mx, my = sx + (ex - sx) * 0.45, sy + (ey - sy) * 0.45
        dd.line(S(sx, sy, ex, ey), fill=sk2, width=88 * Q)
        dd.ellipse(S(ex - 44, ey - 44, ex + 44, ey + 44), fill=sk2)
        dd.line(S(sx, sy - 4, ex, ey - 4), fill=sk, width=84 * Q)
        dd.ellipse(S(ex - 42, ey - 46, ex + 42, ey + 38), fill=sk)
        dd.ellipse(S(ex - 24, ey - 6, ex + 4, ey + 20), fill=(255, 150, 160, 110))
        dd.line(S(sx, sy - 4, mx, my - 4), fill=BC, width=96 * Q)
        dd.ellipse(S(mx - 48, my - 52, mx + 48, my + 44), fill=BC)
    if pose != "cover":
        for side in (-1, 1):
            arm(d, side)
    im = im.resize((Wc, Hc), Image.LANCZOS)
    im.alpha_composite(baby_s3(mood), (70, 0))
    if pose == "cover":
        im2 = Image.new("RGBA", (Wc * Q, Hc * Q), (0, 0, 0, 0))
        d2 = ImageDraw.Draw(im2, "RGBA")
        for side in (-1, 1):
            arm(d2, side)
        im.alpha_composite(im2.resize((Wc, Hc), Image.LANCZOS))
    return im


def pb3(fr, mood, pose, cx, cy, k, rot, t, speed=1.6, bounce=0.0):
    ph = int((t * speed % 1.0) * 24)
    place(fr, baby_full3(mood, pose, ph), cx, cy + 200 * k - bounce, k, rot=rot, shadow=False)


# ---------- habitacion ----------
WOOD, WOOD_D, WOOD_L, OUTL = (214, 156, 98), (176, 120, 72), (244, 196, 136), (118, 76, 50)


def _heart_poly(d, cx, cy, s, col):
    d.ellipse((cx - s, cy - s * .9, cx, cy + s * .1), fill=col)
    d.ellipse((cx, cy - s * .9, cx + s, cy + s * .1), fill=col)
    d.polygon([(cx - s * .98, cy - s * .15), (cx + s * .98, cy - s * .15), (cx, cy + s * 1.05)], fill=col)


@lru_cache(None)
def room_static(stage=0):
    Q = 2
    w, h = W * Q, H * Q
    arr = _lin((166, 154, 220), (222, 200, 238), h, 0, int(h * .78))
    im = Image.fromarray(np.broadcast_to(arr, (h, w, 3)).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    S = lambda *v: [x * Q for x in v]
    # papel pintado de estrellitas
    for gy in range(40, 1700, 130):
        for gx in range(30 + (gy // 130 % 2) * 65, W, 130):
            r = 9
            d.polygon(S(gx, gy - r, gx + r * .3, gy - r * .3, gx + r, gy, gx + r * .3, gy + r * .3, gx, gy + r, gx - r * .3, gy + r * .3, gx - r, gy, gx - r * .3, gy - r * .3), fill=(255, 255, 255, 60))
    # zocalo
    d.rectangle(S(0, 1640, W, 1730), fill=(196, 176, 230, 255))
    d.rectangle(S(0, 1640, W, 1650), fill=(232, 216, 248, 255))
    # suelo de madera
    fl = _lin((232, 196, 186), (212, 174, 170), h, 1730 * Q, h)
    fim = Image.fromarray(np.broadcast_to(fl, (h, w, 3)).astype(np.uint8)).convert("RGBA")
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rectangle(S(0, 1730, W, H), fill=255)
    im.paste(fim, (0, 0), mask)
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(-200, W + 400, 140):
        d.line(S(540 + (x - 540) * 1.0, 1730, 540 + (x - 540) * 1.9, H), fill=(160, 120, 120, 90), width=3 * Q)
    d.line(S(0, 1730, W, 1730), fill=(160, 120, 124, 200), width=5 * Q)
    # alfombra
    d.ellipse(S(90, 1790, 990, 1930), fill=(255, 168, 190, 255))
    d.ellipse(S(120, 1802, 960, 1918), outline=(255, 244, 232, 255), width=5 * Q)
    d.ellipse(S(190, 1822, 890, 1898), fill=(255, 190, 208, 255))
    # ventana
    d.rounded_rectangle(S(60, 560, 330, 960), 40 * Q, fill=(255, 240, 224, 255))
    gw, gh = 230 * Q, 360 * Q
    g = Image.fromarray(np.broadcast_to(_lin((112, 132, 204), (176, 176, 230), gh), (gh, gw, 3)).astype(np.uint8)).convert("RGBA")
    gm = Image.new("L", (gw, gh), 0)
    ImageDraw.Draw(gm).rounded_rectangle((0, 0, gw - 1, gh - 1), 26 * Q, fill=255)
    im.paste(g, (80 * Q, 580 * Q), gm)
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse(S(130, 640, 260, 770), fill=(255, 218, 120, 255))
    d.ellipse(S(168, 622, 290, 744), fill=(130, 146, 210, 255))
    for (x, y, r) in ((110, 650, 5), (290, 700, 6), (120, 800, 6), (260, 840, 5), (210, 880, 6), (300, 610, 4)):
        d.ellipse(S(x - r, y - r, x + r, y + r), fill=(255, 246, 214, 255))
    d.rectangle(S(190, 580, 202, 940), fill=(255, 240, 224, 255))
    d.rectangle(S(80, 750, 310, 762), fill=(255, 240, 224, 255))
    d.rounded_rectangle(S(40, 950, 350, 980), 10 * Q, fill=(244, 222, 204, 255))
    # cortinas + barra
    d.rounded_rectangle(S(10, 520, 380, 534), 7 * Q, fill=(244, 200, 120, 255))
    for x in (10, 380):
        d.ellipse(S(x - 14, 512, x + 14, 542), fill=(244, 200, 120, 255))
    for (x0, x1, sgn) in ((22, 96, 1), (294, 368, -1)):
        pts = [(x0, 534)]
        for yy in range(534, 975, 22):
            pts.append((x1 + sgn * 8 * math.sin(yy / 38.0), yy))
        pts += [(x0, 975)]
        d.polygon(S(*[c for p in pts for c in p]), fill=(196, 156, 226, 255))
        for yy in range(560, 960, 80):
            d.line(S(x0 + 10, yy, x1 - 6, yy + 30), fill=(170, 128, 206, 120), width=3 * Q)
    # cuadro del corazon
    d.line(S(890, 510, 820, 600), fill=(226, 200, 150, 255), width=3 * Q)
    d.line(S(890, 510, 960, 600), fill=(226, 200, 150, 255), width=3 * Q)
    d.ellipse(S(880, 500, 900, 520), fill=(255, 220, 130, 255))
    d.rounded_rectangle(S(770, 596, 1010, 890), 18 * Q, fill=(176, 120, 80, 255))
    d.rounded_rectangle(S(790, 616, 990, 870), 10 * Q, fill=(255, 246, 232, 255))
    _heart_poly(d, 890 * Q // Q, 735, 62, (240, 70, 100, 255))
    d.ellipse(S(850, 690, 875, 712), fill=(255, 170, 185, 220))
    # estante con peluche y cubos
    d.rounded_rectangle(S(760, 975, 1030, 1000), 8 * Q, fill=WOOD + (255,))
    d.rectangle(S(790, 1000, 806, 1030), fill=WOOD_D + (255,))
    d.rectangle(S(980, 1000, 996, 1030), fill=WOOD_D + (255,))
    bear = (176, 120, 86, 255)
    d.ellipse(S(814, 922, 870, 976), fill=bear)
    d.ellipse(S(822, 888, 862, 928), fill=bear)
    for ex in (820, 856):
        d.ellipse(S(ex - 4, 880, ex + 18, 902), fill=bear)
    d.ellipse(S(830, 902, 842, 914), fill=(40, 30, 40, 255)); d.ellipse(S(848, 902, 860, 914), fill=(40, 30, 40, 255))
    d.ellipse(S(836, 910, 854, 924), fill=(240, 210, 180, 255))
    for (x, y, col) in ((900, 935, (255, 130, 160, 255)), (936, 935, (120, 190, 255, 255)), (918, 900, (255, 212, 90, 255))):
        d.rounded_rectangle(S(x, y, x + 38, y + 40), 6 * Q, fill=col)
    return im.resize((W, H), Image.LANCZOS)


@lru_cache(None)
def crib_back(stage=0):
    Q = 2
    im = Image.new("RGBA", (W * Q, H * Q), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    S = lambda *v: [x * Q for x in v]
    d.rounded_rectangle(S(140, 1200, 940, 1250), 20 * Q, fill=WOOD_D + (255,), outline=OUTL + (255,), width=4 * Q)
    return im.resize((W, H), Image.LANCZOS)


@lru_cache(None)
def crib_front(stage=0):
    Q = 2
    im = Image.new("RGBA", (W * Q, H * Q), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    S = lambda *v: [x * Q for x in v]
    # colchon visible entre barrotes
    d.rectangle(S(190, 1350, 890, 1700), fill=(255, 244, 240, 255))
    d.rectangle(S(190, 1560, 890, 1700), fill=(255, 214, 226, 255))
    for xx in range(215, 890, 70):
        d.ellipse(S(xx - 7, 1620, xx + 7, 1634), fill=(255, 244, 240, 255))
    # barrotes
    for x in range(222, 870, 58):
        d.rounded_rectangle(S(x - 13, 1350, x + 13, 1700), 8 * Q, fill=WOOD + (255,), outline=OUTL + (255,), width=3 * Q)
        d.rectangle(S(x - 8, 1356, x - 4, 1694), fill=WOOD_L + (255,))
    # postes laterales
    for (x0, x1) in ((110, 190), (890, 970)):
        d.rounded_rectangle(S(x0, 1110, x1, 1780), 18 * Q, fill=WOOD + (255,), outline=OUTL + (255,), width=4 * Q)
        d.rectangle(S(x0 + 12, 1130, x0 + 20, 1760), fill=WOOD_L + (255,))
        cx = (x0 + x1) // 2
        d.ellipse(S(cx - 38, 1052, cx + 38, 1128), fill=WOOD + (255,), outline=OUTL + (255,), width=4 * Q)
        d.ellipse(S(cx - 22, 1066, cx - 4, 1084), fill=WOOD_L + (255,))
    # barandilla superior e inferior
    d.rounded_rectangle(S(100, 1300, 980, 1352), 22 * Q, fill=WOOD + (255,), outline=OUTL + (255,), width=4 * Q)
    d.rectangle(S(124, 1308, 956, 1316), fill=WOOD_L + (255,))
    d.rounded_rectangle(S(100, 1700, 980, 1744), 18 * Q, fill=WOOD + (255,), outline=OUTL + (255,), width=4 * Q)
    for x in (120, 940):
        d.rounded_rectangle(S(x - 20, 1744, x + 20, 1800), 10 * Q, fill=WOOD_D + (255,), outline=OUTL + (255,), width=3 * Q)
    return im.resize((W, H), Image.LANCZOS)


def mobile(fr0, t, amp=1.0):
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(fr, "RGBA")
    d.line((540, 0, 540, 250), fill=(255, 236, 200, 255), width=5)
    ang = t * 0.9
    sw = math.sin(t * 1.7) * 6 * amp
    d.ellipse((330 + sw, 238, 750 + sw, 288), outline=(255, 214, 140, 255), width=7)
    for i in range(4):
        a = ang + i * math.pi / 2
        x = 540 + sw + math.cos(a) * 190
        depth = 0.6 + 0.4 * (math.sin(a) + 1) / 2
        y0 = 262
        ln = 150 + 30 * (i % 2)
        y = y0 + ln + math.sin(t * 2.2 + i) * 6 * amp
        d.line((x, y0, x, y - 26), fill=(255, 236, 200, 255), width=3)
        s = 34 * depth
        if i == 0:
            d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 214, 110, 255))
            d.ellipse((x - s * .2, y - s * 1.1, x + s * 1.3, y + s * .7), fill=(130, 146, 210, 255))
        elif i == 1:
            pts = []
            for j in range(10):
                rr = s * (1.2 if j % 2 == 0 else .5)
                aa = -math.pi / 2 + j * math.pi / 5
                pts.append((x + math.cos(aa) * rr, y + math.sin(aa) * rr))
            d.polygon(pts, fill=(255, 240, 150, 255))
        elif i == 2:
            _heart_poly(d, x, y - s * .2, s * .9, (255, 130, 170, 255))
        else:
            for dx, dy, rr in ((-s * .5, 0, s * .55), (s * .5, 0, s * .55), (0, -s * .4, s * .65), (0, s * .1, s * .8)):
                d.ellipse((x + dx - rr, y + dy - rr * .8, x + dx + rr, y + dy + rr * .8), fill=(255, 255, 255, 255))
    fr0.alpha_composite(fr, (0, 130))
    ImageDraw.Draw(fr0).line((540, 0, 540, 130), fill=(255, 236, 200, 255), width=5)


def sign_board(fr, t, text, dx=0, hl=0.0, col=(120, 76, 56)):
    w, h = 400, 150
    p = Image.new("RGBA", (w, h + 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    d.line((90, 0, 130, 118), fill=(226, 200, 150, 255), width=5)
    d.line((310, 0, 270, 118), fill=(226, 200, 150, 255), width=5)
    d.rounded_rectangle((0, 112, w, 112 + h - 12), 26, fill=(255, 246, 232, 255), outline=(176, 120, 80, 255), width=8)
    f = fred(70 if len(text) <= 5 else 50, 700)
    d.text((w // 2, 112 + (h - 12) // 2), text, font=f, fill=col, anchor="mm")
    if hl > 0:
        d.rounded_rectangle((0, 112, w, 112 + h - 12), 26, outline=(255, 120, 170, int(255 * hl)), width=12)
    place(fr, p, 540 + dx, 1432, 1.0, rot=sway(t, 1.2, 1.6), shadow=False)


def lightfx(fr, kind, t, a=1.0):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if kind == "warm":
        g = np.zeros((H, W, 4), np.uint8)
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
        gg = np.exp(-((X - 540) ** 2 + (Y - 1000) ** 2) / (2 * 520 ** 2))
        g[..., 0], g[..., 1], g[..., 2] = 255, 176, 96
        g[..., 3] = (gg * 90 * a).astype(np.uint8)
        ov = Image.fromarray(g)
    elif kind == "pink":
        ov = Image.new("RGBA", (W, H), (255, 130, 180, int(46 * a)))
    elif kind == "dark":
        ov = Image.new("RGBA", (W, H), (120, 108, 176, int(60 * a)))
    elif kind == "moon":
        g = np.zeros((H, W, 4), np.uint8)
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
        gg = np.exp(-((X - 200) ** 2 + (Y - 760) ** 2) / (2 * 420 ** 2))
        g[..., 0], g[..., 1], g[..., 2] = 190, 200, 255
        g[..., 3] = (gg * 70 * a).astype(np.uint8)
        ov = Image.fromarray(g)
    fr.alpha_composite(ov)


def compose(t, mood, pose, sign="¿???", cx=540, k=0.7, rot=0.0, bounce=0.0, dy=0.0, speed=1.6, shake=0.0, mob=1.0, light=None, la=1.0, hl=0.0, sign_col=(120, 76, 56)):
    fr = room_static(STAGE).copy()
    mobile(fr, t, mob)
    fr.alpha_composite(crib_back(STAGE))
    pb3(fr, mood, pose, cx, 897 + dy, k, rot, t, speed, bounce)
    cf = crib_front(STAGE)
    if shake:
        fr.alpha_composite(cf, (int(shake), 0))
    else:
        fr.alpha_composite(cf)
    sign_board(fr, t, sign, shake, hl, sign_col)
    if light:
        lightfx(fr, light, t, la)
    return fr


def dim(fr, dark=0.35, blur=10):
    sm = fr.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(blur / 4)).resize((W, H), Image.BICUBIC)
    sm.alpha_composite(Image.new("RGBA", (W, H), (150, 134, 196, int(255 * dark))))
    return sm


# ================= EP3: Luna / conejito vs osito =================
FOLLOWERS = "257"
_subs0 = subs


def subs(fr, t):
    tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _subs0(tmp, t)
    fr.alpha_composite(tmp.crop((0, 0, W, H - 100)), (0, 100))


@lru_cache(None)
def vignette():
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((X - W / 2) / (W * .75)) ** 2 + ((Y - H / 2) / (H * .72)) ** 2)
    a = np.clip((r - .55) * .4, 0, .16)
    arr = np.zeros((H, W, 4), np.uint8)
    arr[..., 0], arr[..., 1], arr[..., 2] = 120, 100, 170
    arr[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(arr)


@lru_cache(None)
def toy_sprite(kind):
    Q = 2
    w = h = 360
    im = Image.new("RGBA", (w * Q, h * Q), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    S = lambda *v: [x * Q for x in v]
    if kind == "bunny":
        FUR, FUR2, IN = (255, 252, 250, 255), (236, 226, 236, 255), (255, 176, 200, 255)
        for x, rot in ((130, -8), (230, 8)):
            d.ellipse(S(x - 38, 6, x + 38, 170), fill=FUR2)
            d.ellipse(S(x - 34, 10, x + 34, 164), fill=FUR)
            d.ellipse(S(x - 18, 40, x + 18, 150), fill=IN)
        d.ellipse(S(90, 300, 270, 352), fill=(0, 0, 0, 40))
        d.ellipse(S(100, 214, 260, 346), fill=FUR2)
        d.ellipse(S(104, 208, 256, 336), fill=FUR)
        d.ellipse(S(60, 120, 300, 300), fill=FUR2)
        d.ellipse(S(64, 112, 296, 292), fill=FUR)
        d.ellipse(S(112, 188, 142, 222), fill=(40, 30, 50, 255)); d.ellipse(S(218, 188, 248, 222), fill=(40, 30, 50, 255))
        d.ellipse(S(122, 194, 132, 204), fill=(255, 255, 255, 255)); d.ellipse(S(228, 194, 238, 204), fill=(255, 255, 255, 255))
        d.ellipse(S(160, 222, 200, 248), fill=(255, 130, 160, 255))
        d.arc(S(160, 236, 182, 262), 20, 160, fill=(120, 70, 90, 255), width=4 * Q)
        d.arc(S(178, 236, 200, 262), 20, 160, fill=(120, 70, 90, 255), width=4 * Q)
        for x in (84, 276):
            d.ellipse(S(x - 26, 224, x + 26, 256), fill=(255, 160, 190, 140))
        d.polygon(S(150, 292, 180, 276, 210, 292, 180, 308), fill=(255, 120, 170, 255))
    elif kind == "bear":
        FUR, FUR2, MZ = (196, 140, 96, 255), (164, 112, 76, 255), (246, 220, 190, 255)
        for x in (96, 264):
            d.ellipse(S(x - 52, 50, x + 52, 154), fill=FUR2)
            d.ellipse(S(x - 30, 72, x + 30, 132), fill=MZ)
        d.ellipse(S(90, 300, 270, 352), fill=(0, 0, 0, 40))
        d.ellipse(S(96, 226, 264, 346), fill=FUR2)
        d.ellipse(S(100, 220, 260, 336), fill=FUR)
        d.ellipse(S(130, 250, 230, 330), fill=MZ)
        d.ellipse(S(54, 80, 306, 300), fill=FUR2)
        d.ellipse(S(58, 74, 302, 292), fill=FUR)
        d.ellipse(S(122, 168, 152, 202), fill=(40, 30, 40, 255)); d.ellipse(S(208, 168, 238, 202), fill=(40, 30, 40, 255))
        d.ellipse(S(132, 174, 142, 184), fill=(255, 255, 255, 255)); d.ellipse(S(218, 174, 228, 184), fill=(255, 255, 255, 255))
        d.ellipse(S(130, 200, 230, 268), fill=MZ)
        d.ellipse(S(166, 208, 194, 228), fill=(70, 44, 44, 255))
        d.arc(S(158, 220, 182, 248), 20, 160, fill=(90, 56, 56, 255), width=4 * Q)
        d.arc(S(178, 220, 202, 248), 20, 160, fill=(90, 56, 56, 255), width=4 * Q)
        for x in (84, 276):
            d.ellipse(S(x - 24, 214, x + 24, 244), fill=(255, 150, 170, 120))
        d.polygon(S(150, 292, 180, 276, 210, 292, 180, 308), fill=(110, 170, 255, 255))
    else:  # mystery
        d.ellipse(S(40, 40, 320, 320), fill=(255, 214, 120, 120))
        d.ellipse(S(80, 80, 280, 280), fill=(255, 226, 150, 200))
        d.text((180 * Q, 184 * Q), "?", font=fred(190 * Q, 700), fill=(255, 255, 255, 255), anchor="mm", stroke_width=8 * Q, stroke_fill=(236, 150, 90, 255))
    return im.resize((w, h), Image.LANCZOS)


def clock_sprite(t):
    p = Image.new("RGBA", (360, 360), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    d.ellipse((10, 10, 350, 350), fill=(255, 246, 232, 255), outline=(176, 120, 80, 255), width=12)
    for i in range(12):
        a = i * math.pi / 6
        d.line((180 + math.cos(a) * 130, 180 + math.sin(a) * 130, 180 + math.cos(a) * 150, 180 + math.sin(a) * 150), fill=(120, 76, 56, 255), width=8)
    d.line((180, 180, 180 + 96, 180), fill=(60, 40, 70, 255), width=14)      # hora: las 3
    d.line((180, 180, 180, 180 - 126), fill=(60, 40, 70, 255), width=9)       # minutos: 00
    d.ellipse((166, 166, 194, 194), fill=(236, 90, 130, 255))
    return p


def toy_card(kind, t, t0, hi, shown=True):
    col = (255, 150, 190) if kind == "bunny" else (120, 170, 255)
    txt = "CONEJITO" if kind == "bunny" else "OSITO"
    p = glass_panel(420, 410, r=60, fill=(255, 255, 255, 240))
    d = ImageDraw.Draw(p)
    d.rounded_rectangle((16, 16, 404, 394), 48, outline=col + (255,), width=10)
    if shown:
        sp = toy_sprite(kind).resize((250, 250), Image.LANCZOS)
        p.alpha_composite(sp, (85, 26))
        f = fred(60, 700)
    else:
        d.text((210, 150), "?", font=fred(210, 700), fill=(255, 214, 120, 255), anchor="mm", stroke_width=8, stroke_fill=(255, 255, 255, 255))
        f = fred(60, 700)
    bb = f.getbbox(txt if shown else "¿QUÉ?")
    d.text((210 - (bb[2] - bb[0]) / 2 - bb[0], 322 - bb[1]), txt if shown else "¿QUÉ?", font=f, fill=INK)
    k = pop(t, t0, 0.4) * (1 + hi * 0.05 * math.sin((t - t0) * 7))
    return p, k


def compose3(t, mood, pose, sign="¿???", cx=540, k=0.7, rot=0.0, bounce=0.0, dy=0.0, speed=1.6, shake=0.0, mob=1.0, light=None, la=1.0, hl=0.0,
             sign_col=(120, 76, 56), toy=None):
    fr = room_static(STAGE).copy()
    mobile(fr, t, mob)
    fr.alpha_composite(crib_back(STAGE))
    pb3(fr, mood, pose, cx, 897 + dy, k, rot, t, speed, bounce)
    if toy:
        kind, tx, ty, ts, tr = toy
        place(fr, toy_sprite(kind), tx, ty, ts, rot=tr, shadow=False)
    cf = crib_front(STAGE)
    if shake:
        fr.alpha_composite(cf, (int(shake), 0))
    else:
        fr.alpha_composite(cf)
    sign_board(fr, t, sign, shake, hl, sign_col)
    if light:
        lightfx(fr, light, t, la)
    return fr


def two_cards(fr, t, t0a, t0b, shown=True, hia=0.0, hib=0.0, y=1140):
    if t >= t0a:
        p, k = toy_card("bunny", t, t0a, hia, shown)
        place(fr, p, 290, y, k, rot=sway(t, 2.5, 3.0, 1))
    if t >= t0b:
        p, k = toy_card("bear", t, t0b, hib, shown)
        place(fr, p, 790, y, k, rot=sway(t, 2.5, 3.0, 2))


def tint_split(fr):
    tint = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(tint)
    td.rectangle((0, 0, 540, H), fill=(255, 150, 190, 40)); td.rectangle((540, 0, W, H), fill=(120, 170, 255, 40))
    fr.alpha_composite(tint)


def scene_base(t):
    S = "LUNA"
    # 1. Ganó Luna (gancho)
    if t < T["encima"]:
        cry = t >= 0.9
        flip = t >= T["luna"] + 0.1
        fr = compose3(t, "cry" if (cry and t < T["dejo"]) else "happy", "up", S if flip else "¿???", 540, 0.7, sway(t, 4, 2.6) if cry else 0, abs(math.sin(t * 5)) * 14 if not cry else 0, 0, 3.0 if (cry and t < T["dejo"]) else 1.6,
                      mob=2.0, light="pink", la=min(1, t * 2), hl=1.0 if flip else 0.0, sign_col=(150, 110, 230) if flip else (120, 76, 56))
        if t < 1.2:
            p, k = name_card("luna", t, 0.0, 1.0)
            place(fr, p, 540, 700, k * 0.8, rot=sway(t, 2, 3))
            confetti(fr, t, 0.1, 1.2, 44, 5)
        if cry and t < T["dejo"]:
            tears(fr, t, 0.9, 897 + 17 * 0.7, 0.64)
        return fr
    # 2. dejó de llorar. Lo juro.
    if t < T["giro"] - 0.05:
        fr = compose3(t, "wow" if t < T["lo_juro"] else "sparkle", "hug", S, 540, 0.7, sway(t, 2, 1.8), 0, 0, 1.4, sign_col=(150, 110, 230), light="moon", la=0.9)
        place(fr, stk("¡Silencio!" if t < T["lo_juro"] else "Lo juro", 60, (255, 212, 80)), 540, 680, pop(t, T["dejo"] if t < T["lo_juro"] else T["lo_juro"], 0.35), rot=-3)
        rings(fr, t, T["dejo"], 540, 900)
        return fr
    # 3. giró la cabeza, me miró, se quedó quieta
    if t < T["hace"] - 0.05:
        u = eo((t - T["giro"]) / 0.6)
        quiet = t >= T["quieta"] - 0.05
        mood = "sparkle" if t >= T["miro"] else "open"
        fr = compose3(t, "smile" if quiet else mood, "hug", S, 540 + (60 * (1 - u) if t < T["miro"] else 0), 0.7, sway(t, 8, 2.0) * (1 - u) if t < T["miro"] else 0, 0, 0, 1.2, light="moon", la=0.8, sign_col=(150, 110, 230))
        return fr
    # 4. hace tres días era la bebé de mi puerta / hoy es Luna
    if t < T["gracias"] - 0.05:
        today = t >= T["hoy"] - 0.05
        old = t < T["hoy"] - 0.05
        fr = compose3(t, "sleep" if old else "happy", "down" if old else "up", "BEBÉ" if (T["bebe"] - 0.05 <= t < T["hoy"] - 0.05) else ("¿???" if old else S), 540, 0.7, sway(t, 3, 2.0), abs(math.sin(t * 6)) * 12 if today else 0, 0,
                      1.0 if old else 2.2, light="dark" if old else "pink", la=0.55 if old else 0.8, sign_col=(150, 110, 230) if today else (120, 76, 56), hl=1.0 if today else 0.0)
        if old:
            chip(fr, "Hace 3 días", 640, t, T["hace"] - 0.05, size=54)
            zzz(fr, t)
        else:
            place(fr, stk("¡Hoy es Luna!", 62, (255, 212, 80)), 540, 660, pop(t, T["hoy"] - 0.05, 0.4), rot=-4)
            hearts_float(fr, t, T["hoy"], 8, 21, 2.2, 540, 1100, 320)
            confetti(fr, t, T["luna2"], 1.4, 36, 8)
        return fr
    # 5. gracias padrinos
    if t < T["pero"] - 0.05:
        fr = compose3(t, "happy", "clap", S, 540, 0.7, sway(t, 3, 2.2), abs(math.sin(t * 6)) * 10, 0, 2.4, light="pink", la=.8, sign_col=(150, 110, 230))
        chip(fr, "Gracias, padrinos", 640, t, T["gracias"] - 0.05, size=58)
        hearts_float(fr, t, T["gracias"], 10, 24, 2.4, 540, 1100, 330)
        return fr
    # 6. pero esta noche hay un problema / 3 de la madrugada
    if t < T["y_luna"] - 0.05:
        fr = compose3(t, "worried", "down", S, 540, 0.7, sway(t, 4, 1.6), 0, 0, 1.4, light="dark", la=.8, sign_col=(150, 110, 230))
        if t < T["son"] - 0.05:
            place(fr, stk("¡Problema!", 64, (255, 150, 175)), 540, 680, pop(t, T["problema"] - 0.1, 0.35), rot=3)
        else:
            place(fr, clock_sprite(t), 540, 640, 0.5 * pop(t, T["son"] - 0.05, 0.4), rot=sway(t, 4, 6))
            chip(fr, "3:00 de la madrugada", 940, t, T["madrugada"], size=46)
        return fr
    # 7. Luna no quiere dormirse sola
    if t < T["cada"] - 0.05:
        sh = math.sin(t * 20) * 4
        fr = compose3(t, "cry", "up", S, 540, 0.7, sway(t, 3, 11), 0, 0, 3.0, shake=sh, mob=2.4, light="dark", la=.7, sign_col=(150, 110, 230))
        tears(fr, t, T["y_luna"], 897 + 17 * 0.7, 0.64)
        place(fr, stk("¡Buaaa!", 64, (170, 205, 255)), 340, 740 + math.sin(t * 9) * 6, pop(t, T["y_luna"] + 0.3, 0.3), rot=-12)
        place(fr, stk("Sola no", 60, (255, 150, 175)), 740, 720 + math.sin(t * 9 + 1) * 6, pop(t, T["sola"] - 0.1, 0.3), rot=10)
        return fr
    # 8. cada vez que la dejo en la cuna, busca algo con las manitas
    if t < T["algo2"] - 0.05:
        fr = compose3(t, "open" if t < T["busca"] else "worried", "up", S, 540, 0.7, sway(t, 4, 1.6), 0, 0, 3.4 if t >= T["busca"] else 1.8, light="dark", la=.5, sign_col=(150, 110, 230))
        if t >= T["busca"]:
            place(fr, stk("¿?", 110, (255, 214, 120)), 770, 780, pop(t, T["busca"], 0.3), rot=8)
            place(fr, stk("¿?", 110, (255, 214, 120)), 310, 800, pop(t, T["busca"] + 0.25, 0.3), rot=-8)
        return fr
    # 9. algo que abrazar
    if t < T["en_casa"] - 0.05:
        fr = compose3(t, "shy", "hug", S, 540, 0.7, sway(t, 3, 1.4), 0, 0, 1.0, light="warm", la=.7, sign_col=(150, 110, 230))
        hearts_float(fr, t, T["algo2"], 6, 31, 2.4, 540, 1100, 260)
        return fr
    # 10. en casa solo tengo dos cosas -> dos tarjetas
    if t < T["probe1"] - 0.05:
        fr = dim(compose3(t, "smile", "wave", S, 540, 0.7, sway(t, 3, 2.2), 0, 0, 1.8, sign_col=(150, 110, 230)), 0.28, 11)
        shown_b = t >= T["conejito"] - 0.15
        two_cards(fr, t, T["dos"] - 0.1, T["osito"] - 0.15, shown=False)
        if t >= T["conejito"] - 0.15:
            p, k = toy_card("bunny", t, T["conejito"] - 0.15, 1.0, True)
            place(fr, p, 290, 1140, k, rot=sway(t, 2.5, 3.0, 1))
        if t >= T["osito"] - 0.15:
            p, k = toy_card("bear", t, T["osito"] - 0.15, 1.0, True)
            place(fr, p, 790, 1140, k, rot=sway(t, 2.5, 3.0, 2))
        if T["mio"] - 0.1 <= t < T["osito"] - 0.15:
            chip(fr, "Fue mío de pequeño", 1420, t, T["mio"] - 0.1, size=50)
        elif T["caja"] - 0.1 <= t < T["nadie"] - 0.05:
            chip(fr, "Venía en una caja", 1420, t, T["caja"] - 0.1, size=50)
        elif t >= T["nadie"] - 0.05:
            chip(fr, "¿Quién lo puso?", 1420, t, T["nadie"] - 0.05, size=54)
        return fr
    # 11. probé con el conejito: agarró, olió, soltó
    if t < T["probe2"] - 0.05:
        a = T["agarro"]; b = T["olio"]; c = T["solto"]
        if t < a:
            ty, tx, tr_, ts = 1000 + 260 * (1 - eo((t - T["probe1"]) / 0.5)), 540, 0, 0.62
        elif t < b:
            ty, tx, tr_, ts = 1110, 540, 0, 0.62
        elif t < c:
            u = eo((t - b) / 0.5)
            ty, tx, tr_, ts = 1110 - 200 * u, 540, 8 * math.sin(t * 7), 0.62
        else:
            u = (t - c) / 0.8
            ty = 1000 + min(1, u * u) * 420
            tx, tr_, ts = 540 + 160 * eo(u), 90 * u, 0.62
        mood = "smile" if t < b else ("shy" if t < c else "open")
        fr = compose3(t, mood, "hug", S, 540, 0.7, sway(t, 3, 2.0), 0, 0, 1.8, sign_col=(150, 110, 230), toy=("bunny", tx, ty, ts, tr_))
        if c <= t < c + 0.9:
            place(fr, stk("Plof", 58, (255, 150, 175)), 820, 800, pop(t, c + 0.1, 0.3), rot=8)
        chip(fr, "Conejito", 640, t, T["probe1"] - 0.05, size=54)
        return fr
    # 12. probé con el osito: lo miró un buen rato
    if t < T["y_no_se"] - 0.05:
        u = eo((t - T["probe2"]) / 0.5)
        ty = 1000 + 260 * (1 - u)
        mood = "sparkle" if t >= T["miro2"] else "smile"
        fr = compose3(t, mood, "hug", S, 540, 0.7, sway(t, 3, 1.6), 0, 0, 1.2, light="warm", la=.6, sign_col=(150, 110, 230), toy=("bear", 540, ty - 8 * math.sin(t * 2.2), 0.62, 0))
        chip(fr, "Osito", 640, t, T["probe2"] - 0.05, size=54)
        if t >= T["conociera"]:
            hearts_float(fr, t, T["conociera"], 7, 41, 2.2, 540, 1000, 240)
        return fr
    # 13. no sé qué significa
    if t < T["por_eso"] - 0.05:
        fr = compose3(t, "wow", "hug", S, 540, 0.7, sway(t, 3, 1.6), 0, 0, 1.6, sign_col=(150, 110, 230), toy=("bear", 540, 1010, 0.62, 0))
        im = Image.new("RGBA", (260, 360), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((130, 180), "?", font=fred(300, 700), fill=(255, 214, 120), anchor="mm", stroke_width=12, stroke_fill=(255, 255, 255))
        place(fr, im, 540, 630, 0.75 * pop(t, T["y_no_se"], 0.35), rot=sway(t, 6, 3), shadow=False)
        return fr
    # 14. lo decidís vosotros / primera elección / vuestra
    if t < T["lo_que"] - 0.05:
        fr = dim(compose3(t, "smile", "wave", S, 540, 0.7, sway(t, 3, 2.2), 0, 0, 1.8, sign_col=(150, 110, 230)), 0.3, 11)
        tint_split(fr)
        two_cards(fr, t, T["por_eso"] - 0.1, T["por_eso"] + 0.1, True)
        if t < T["es_la"] - 0.05:
            chip(fr, "Lo decidís vosotros", 1420, t, T["por_eso"], size=54)
        elif t < T["y_no"] - 0.05:
            chip(fr, "Su primera elección", 1420, t, T["es_la"] - 0.05, size=54)
        else:
            chip(fr, "No es mía, es vuestra", 1420, t, T["y_no"] - 0.05, size=52)
            hearts_float(fr, t, T["y_no"], 8, 51, 2.2, 540, 1000, 330)
        return fr
    # 15. lo que abrace esta noche... toda su vida
    if t < T["y_que"] - 0.05:
        fr = compose3(t, "sleep", "hug", S, 540, 0.7 + 0.04 * min(1, (t - T["lo_que"]) / 3), 0, 0, 0, 1.0, light="warm", la=.9, mob=0.5, sign_col=(150, 110, 230),
                      toy=("mystery", 540, 1070 + 6 * math.sin(t * 2), 0.5, 0))
        hearts_float(fr, t, T["lo_que"], 10, 61, 3.0, 540, 1150, 330)
        return fr
    # 16. dentro de veinte años... cajón (HUD edad sube)
    if t < T["tu"] - 0.05:
        fr = compose3(t, "sleep", "hug", S, 540, 0.74, 0, 0, 0, 1.0, light="warm", la=.8, mob=0.4, sign_col=(150, 110, 230), toy=("mystery", 540, 1070, 0.5, 0))
        if t >= T["veinte"] - 0.3:
            chip(fr, "Dentro de 20 años", 640, t, T["dentro"] - 0.05, size=56)
        if t >= T["cajon"]:
            chip(fr, "Todavía en un cajón", 1420, t, T["cajon"] - 0.05, size=52)
        return fr
    # 17. final: tú decides
    fr = dim(compose3(t, "happy", "up", S, 540, 0.7, sway(t, 4, 2.4), abs(math.sin(t * 5)) * 10, 0, 2.0, sign_col=(150, 110, 230)), 0.25, 9)
    tint_split(fr)
    two_cards(fr, t, T["tu"] - 0.1, T["tu"] + 0.1, True,
              1.0 if t >= T["conejito2"] else 0.0, 1.0 if t >= T["osito2"] else 0.0)
    if t >= T["coment"] - 0.1:
        p = glass_panel(800, 130, r=65)
        dd = ImageDraw.Draw(p)
        dd.rounded_rectangle((44, 32, 124, 90), 22, fill=(255, 170, 200, 255))
        dd.polygon([(60, 88), (60, 112), (84, 88)], fill=(255, 170, 200, 255))
        for i in range(3):
            dd.ellipse((60 + i * 22, 54, 72 + i * 22, 66), fill=(255, 255, 255, 255))
        dd.text((160, 66), "Dilo en comentarios", font=fred(54, 700), fill=INK, anchor="lm")
        place(fr, p, 540, 1440, eb((t - T["coment"]) / 0.35) * (1 + 0.025 * math.sin(t * 8)))
    return fr


def bounds():
    ks = ["encima", "giro", "hace", "gracias", "pero", "y_luna", "cada", "algo2", "en_casa", "probe1", "probe2", "y_no_se", "por_eso", "lo_que", "y_que", "tu"]
    return sorted(set(T[k] - 0.05 for k in ks))


def build_shots():
    B = [0.0] + bounds() + [DUR]
    PAT = [(1.0, 1.35, (.5, .5), (.5, .47)), (1.5, 1.15, (.42, .47), (.5, .47)), (1.1, 1.6, (.5, .5), (.5, .45)), (1.45, 1.1, (.58, .46), (.5, .5)), (1.2, 1.5, (.5, .47), (.46, .47))]
    SAFE = [(T["en_casa"] - 0.05, T["probe1"] - 0.05, 1.03), (T["por_eso"] - 0.05, T["lo_que"] - 0.05, 1.04), (T["tu"] - 0.05, DUR, 1.05),
            (T["y_que"] - 0.05, T["tu"] - 0.05, 1.04), (T["lo_que"] - 0.05, T["y_que"] - 0.05, 1.12)]
    out, i = [], 0
    for a, b in zip(B[:-1], B[1:]):
        n = max(1, int(math.ceil((b - a) / 2.0)))
        for j in range(n):
            s0 = a + (b - a) * j / n
            s1 = a + (b - a) * (j + 1) / n
            z0, z1, c0, c1 = PAT[i % len(PAT)]
            i += 1
            if T["miro"] - 0.1 <= s0 < T["quieta"]:
                z0, z1, c0, c1 = 1.5, 1.95, (.5, .46), (.5, .46)
            for (x0, x1, zm) in SAFE:
                if x0 <= s0 < x1:
                    z0, z1 = 1.0, zm
                    c0, c1 = (.5, .5), (.5, .5 + 0.03 * (j % 2))
            out.append((s0, s1, z0, z1, c0, c1))
    out.append((DUR, 999, 1.0, 1.0, (.5, .5), (.5, .5)))
    return out


_SH = None


def shots():
    global _SH
    if _SH is None:
        _SH = build_shots()
    return _SH


def camera(t):
    for (t0, t1, z0, z1, c0, c1) in shots():
        if t0 <= t < t1:
            u = (t - t0) / max(0.01, t1 - t0)
            e = u * u * (3 - 2 * u)
            z = z0 + (z1 - z0) * e
            punch = 0.08 * math.exp(-(t - t0) * 9) if t0 > 0.01 else 0.0
            z *= 1 + punch
            return z, c0[0] + (c1[0] - c0[0]) * e, c0[1] + (c1[1] - c0[1]) * e
    return 1.0, 0.5, 0.5


def hud(fr, t):
    age = AGE_LABEL
    if T["dentro"] <= t < T["tu"] - 0.05:
        u = min(1.0, max(0.0, (t - T["dentro"]) / max(0.3, T["veinte"] - T["dentro"] + 0.5)))
        age = str(int(round(20 * u)))
    items = [("DÍA", "3"), ("EDAD", age), ("PADRINOS", FOLLOWERS)]
    ws = [210, 210, 290]
    x = 540 - (sum(ws) + 20 * 2) / 2
    for (lab, val), w in zip(items, ws):
        p = glass_panel(w, 112, r=20, fill=(255, 246, 232, 240))
        d = ImageDraw.Draw(p)
        d.rounded_rectangle((2, 2, w - 3, 109), 18, outline=(176, 120, 80, 255), width=4)
        d.text((16, 12), lab, font=fred(24, 700), fill=(150, 110, 130))
        d.text((16, 100), val, font=fred(52, 700), fill=INK, anchor="ls")
        fr.alpha_composite(p, (int(x), 150))
        x += w + 20
    txt = "Luna · ¿Conejito u osito?" if t >= T["probe1"] - 0.05 else "Luna"
    f = fred(34, 700)
    bb = f.getbbox(txt)
    w = bb[2] - bb[0] + 70
    p = glass_panel(w, 54, r=27, fill=(255, 246, 232, 240))
    ImageDraw.Draw(p).text((w // 2, 27), txt, font=f, fill=INK, anchor="mm")
    fr.alpha_composite(p, (int(540 - w / 2), 270))


def frame_at(t):
    fr = scene_base(t).convert("RGB")
    z, cx, cy = camera(t)
    z = max(1.0, z)
    w2, h2 = W / z, H / z
    x0 = min(max(cx * W - w2 / 2, 0), W - w2)
    y0 = min(max(cy * H - h2 / 2, 0), H - h2)
    fr = fr.transform((W, H), Image.EXTENT, (x0, y0, x0 + w2, y0 + h2), Image.BICUBIC).convert("RGBA")
    fr = polish(fr, t)
    for b in bounds():
        u = (t - b) / 0.2
        if 0 <= u < 1:
            fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(90 * (1 - u) ** 2))))
    hud(fr, t)
    subs(fr, t)
    return fr.convert("RGB")


def make_audio(path):
    import wave
    sr = 44100
    n = int(DUR * sr)
    mus = np.zeros(n, np.float32)

    def bell(m, t0, amp, dur=1.6):
        f = 440 * 2 ** ((m - 69) / 12)
        i0 = int(t0 * sr)
        L = min(int(dur * sr), n - i0)
        if i0 >= n or L <= 0:
            return
        x = np.arange(L) / sr
        env = np.exp(-x * 3.2) * np.minimum(1, x * 300)
        w = np.sin(2 * np.pi * f * x) + 0.28 * np.sin(2 * np.pi * 3 * f * x) * np.exp(-x * 7)
        mus[i0:i0 + L] += (w * env * amp).astype(np.float32)

    chords = [[72, 76, 79, 84], [69, 72, 76, 81], [65, 69, 72, 77], [67, 71, 74, 79]]
    tt, step = 0.0, 0
    beat = PAL["beat"]
    while tt < DUR:
        ch = chords[(step // 8) % 4]
        bell(ch[[0, 1, 2, 3, 2, 1, 2, 1][step % 8]] + PAL["oct"], tt, 0.17)
        if step % 8 == 0:
            bell(ch[0] - 24 + PAL["oct"], tt, 0.14, 2.4)
        tt += beat
        step += 1
    fade = np.ones(n, np.float32)
    fl = int(0.25 * sr)
    fade[-fl:] = np.linspace(1, 0, fl)
    mus *= fade
    sfx = np.zeros(n, np.float32)

    def add(t0, arr, amp=1.0):
        i0 = int(t0 * sr)
        if i0 < 0 or i0 >= n:
            return
        L = min(len(arr), n - i0)
        sfx[i0:i0 + L] += arr[:L] * amp

    def tone(f0, f1, dur, env=14, vib=0.0):
        x = np.arange(int(dur * sr)) / sr
        f = f0 + (f1 - f0) * x / dur
        ph = 2 * np.pi * np.cumsum(f) / sr
        if vib:
            ph = ph + vib * np.sin(2 * np.pi * 6 * x)
        return (np.sin(ph) * np.exp(-x * env) * np.minimum(1, x * 400)).astype(np.float32)

    for k in ["luna", "hoy", "gracias", "probe1", "probe2", "por_eso", "tu", "conejito2", "osito2", "coment"]:
        add(T[k] - 0.05, tone(520, 940, 0.13, 22), 0.45)
    for k in ["luna", "hoy", "gracias", "conociera"]:
        for i, f in enumerate((1318, 1568, 1976, 2637)):
            add(T[k] + i * 0.06, tone(f, f, 0.4, 9), 0.22)
    for j in range(3):
        add(0.95 + j * 0.6, tone(540, 430, 0.45, 2.2, vib=3.0), 0.16)
    for j in range(3):
        add(T["y_luna"] + 0.1 + j * 0.55, tone(540, 430, 0.45, 2.2, vib=3.0), 0.16)
    add(T["dejo"], tone(880, 1320, 0.25, 8), 0.3)
    for k in ("son",):
        for j in range(4):
            add(T[k] + j * 0.5, tone(1800, 1700, 0.05, 40), 0.3)
    for j in range(3):
        add(T["miro"] + j * 0.85, tone(75, 45, 0.15, 18), 0.7)
        add(T["miro"] + j * 0.85 + 0.2, tone(70, 42, 0.13, 18), 0.5)
    for k in ("conejito", "osito", "dos"):
        add(T[k], tone(660, 990, 0.14, 18), 0.3)
    add(T["agarro"], tone(500, 760, 0.1, 20), 0.3)
    add(T["solto"], tone(420, 150, 0.35, 8), 0.4)
    add(T["y_no_se"] + 0.3, tone(520, 190, 0.3, 7), 0.35)
    for j in range(3):
        add(T["lo_que"] + j * 0.9, tone(75, 45, 0.15, 18), 0.6)
        add(T["lo_que"] + j * 0.9 + 0.2, tone(70, 42, 0.13, 18), 0.4)
    for j in range(8):
        add(T["dentro"] + j * 0.2, tone(900 + 60 * j, 960 + 60 * j, 0.06, 20), 0.2)
    for name, arr in (("mus.wav", mus), ("sfx.wav", sfx)):
        a = np.clip(arr, -1, 1)
        with wave.open(OUT + name, "w") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
            wf.writeframes((a * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", VD + "voz.mp3", "-ar", str(sr), "-ac", "1", OUT + "voz_edit.wav"], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", OUT + "voz_edit.wav", "-i", OUT + "mus.wav", "-i", OUT + "sfx.wav",
                    "-filter_complex",
                    "[0:a]volume=1.0[v];[1:a]aecho=0.8:0.6:70|140:0.25|0.15,volume=0.2,lowpass=f=7000[m];[2:a]volume=0.4[s];"
                    f"[v][m][s]amix=inputs=3:normalize=0:duration=longest,atrim=0:{DUR},volume=6dB,alimiter=limit=0.93,aformat=channel_layouts=stereo[a]",
                    "-map", "[a]", "-c:a", "aac", "-b:a", "160k", path], check=True)


if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for ts in sys.argv[2:]:
            frame_at(float(ts)).save(OUT + f"f{THEME}_{ts}.png")
    elif sys.argv[1] == "times":
        print(DUR, {k: round(v, 2) for k, v in T.items()})
    else:
        out = sys.argv[2]
        make_audio(OUT + f"audio_{THEME}.m4a")
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-i", OUT + f"audio_{THEME}.m4a", "-map", "0:v", "-map", "1:a", "-c:a", "copy",
                              "-c:v", "libx264", "-crf", "23", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-shortest", out],
                             stdin=subprocess.PIPE)
        for i in range(int(DUR * FPS)):
            p.stdin.write(frame_at(i / FPS).tobytes())
        p.stdin.close()
        sys.exit(p.wait())
