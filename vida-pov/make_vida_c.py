import sys, math, json, subprocess, unicodedata
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from baby3d import render
from sdf_baby import baby

W, H, FPS = 1080, 1920, 30
FD = "/home/claude/fonts/"
INK = (60, 40, 70)
YEL = (255, 212, 80)
BLUE = (110, 170, 255)
PINK = (255, 135, 180)
RED = (255, 80, 100)
GRN = (110, 200, 130)
VD = "/home/claude/videostime/descargas/vida_ep1c/"
OUT = "/home/claude/vida/"

# ---- silencios largos -> recortados (voz mas rapida) ----
RAW = json.load(open(VD + "voz.json"))
_sil = subprocess.run(["ffmpeg", "-hide_banner", "-i", VD + "voz.mp3", "-af", "silencedetect=n=-33dB:d=0.16", "-f", "null", "-"],
                      capture_output=True, text=True).stderr
_s0, _sl = None, []
for ln in _sil.splitlines():
    if "silence_start:" in ln:
        _s0 = float(ln.split("silence_start:")[1])
    elif "silence_end:" in ln and _s0 is not None:
        _sl.append((_s0, float(ln.split("silence_end:")[1].split("|")[0])))
        _s0 = None
RAW_DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VD + "voz.mp3"],
                               capture_output=True, text=True).stdout)
GAP = 0.09
PAD = 0.05
SEGS = []
_p = 0.0
for a, b in _sl:
    SEGS.append((_p, a + PAD))
    _p = b - PAD
SEGS.append((_p, RAW_DUR))
SEG_OUT = []
_o = 0.0
for a, b in SEGS:
    SEG_OUT.append(_o)
    _o += (b - a) + GAP
VOICE_END = _o - GAP
DUR = round(VOICE_END + 0.4, 2)


def remap(t):
    for (a, b), o in zip(SEGS, SEG_OUT):
        if t < b:
            return o + max(0.0, t - a)
    return VOICE_END


WORDS = []
for w in RAW:
    nw = dict(w)
    nw["inicio"] = remap(max(0.0, w["inicio"] - 0.1))
    nw["fin"] = remap(w["fin"] - 0.04)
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
T["nota"] = at("nota")
T["suerte"] = at("suerte")
T["suerte2"] = at("suerte", 2)
T["euros"] = at("euros")
T["exp"] = at("experiencia")
T["panal"] = at("pañal")
T["s3"] = at("ni") - 0.05
T["coge"] = at("coge")
T["balon"] = at("balon")
T["s4"] = at("asi") - 0.05
T["padrino"] = at("padrino")
T["tu"] = at("tu")
T["enh"] = at("enhorabuena")
T["s5"] = at("pero") - 0.05
T["mayoria"] = at("mayoria")
T["locura"] = at("locura")
T["pesima"] = at("pesima")
T["s6"] = at("primera") - 0.05
T["meses"] = at("meses")
T["pure"] = at("pure")
T["pizza"] = at("pizza")
T["entera"] = at("entera")
T["s7"] = at("vota") - 0.05
T["comenta"] = at("comenta")
T["likes"] = at("likes")
T["s8"] = at("si", after=T["likes"]) - 0.05
T["paco"] = at("paco")
T["paco2"] = at("paco", 2)
T["muera"] = at("muera")
T["s9"] = at("sigueme") - 0.05
T["madre"] = at("madre")
T["maleta"] = at("maleta")
T["quien"] = at("quien")
T["nose"] = at("no", after=T["quien"])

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


# ====================== ESCENAS ======================
PUNCH = [("suerte", .04, 0), ("suerte2", .07, 14), ("tu", .04, 0), ("pesima", .06, 14), ("entera", .03, 0), ("nose", .09, 18), ("muera", .03, 0)]


def fx(fr, t):
    z = 0.0
    sh = 0.0
    for k, st, amp in PUNCH:
        u = t - T[k]
        if 0 <= u < 1.0:
            z = max(z, st * math.exp(-u * 9))
            sh = max(sh, amp * math.exp(-u * 5))
    if z > 0.004:
        s = 1 + z
        w2, h2 = int(W * s), int(H * s)
        im = fr.resize((w2, h2), Image.BILINEAR)
        fr = im.crop(((w2 - W) // 2, (h2 - H) // 2, (w2 - W) // 2 + W, (h2 - H) // 2 + H))
    if sh > 0.5:
        fr = ImageChops.offset(fr, int(math.sin(t * 80) * sh), int(math.cos(t * 67) * sh * .5))
    return fr


def frame_at(t):
    if t < T["euros"] - 0.15:                       # 1 gancho: bebe en la puerta + nota SUERTE
        fr = bg_door().copy()
        jit = math.sin(t * 22) * 4 if t < T["nota"] else math.sin(t * 9) * 3
        place(fr, baby_s("open", 640), 540, 1090 + jit, eb(t / 0.18), shadow=False)
        place(fr, bassinet_front(), 540, 1372, 1.0, shadow=False)
        if t < T["nota"]:
            f = fred(190, 700)
            for i, (x, y, rot) in enumerate([(190, 1000, -14), (890, 960, 12)]):
                k = pop(t, i * 0.1, 0.25) * (1 + 0.08 * math.sin(t * 14 + i))
                im = Image.new("RGBA", (160, 260), (0, 0, 0, 0))
                ImageDraw.Draw(im).text((80, 130), "!", font=f, fill=RED, anchor="mm", stroke_width=9, stroke_fill=(255, 255, 255))
                place(fr, im, x, y, k, rot=rot, shadow=False)
        else:
            k = pop(t, T["nota"], 0.35)
            txt = "..." if t < T["suerte"] - 0.05 else "SUERTE."
            col = RED if t >= T["suerte2"] - 0.05 else INK
            place(fr, note_img(txt, col), 540, 735, k, rot=math.sin(t * 3) * 2.2 + (-3))
            if t >= T["suerte"] - 0.05:
                for i, (x, y, rot) in enumerate([(165, 780, -16), (915, 740, 14)]):
                    kk = pop(t, T["suerte"] + i * .08, .3) * (1 + 0.1 * math.sin(t * 12 + i))
                    im = Image.new("RGBA", (150, 240), (0, 0, 0, 0))
                    ImageDraw.Draw(im).text((75, 120), "?" if i == 0 else "!", font=fred(170, 700), fill=RED, anchor="mm", stroke_width=8, stroke_fill=(255, 255, 255))
                    place(fr, im, x, y, kk, rot=rot, shadow=False)
        hud(fr, t)
    elif t < T["s3"]:                               # 2 stats: 0 euros, 0 experiencia, pañal
        fr = bg_soft().copy()
        for i, (key, txt, sub, ic) in enumerate([("euros", "Dinero:", "0 €", "coin"), ("exp", "Experiencia:", "0", "smile"), ("panal", "Pañal:", "¡UPS!", "stink")]):
            t0 = T[key] - 0.1
            if t >= t0:
                p = glass_panel(760, 150, r=40)
                d = ImageDraw.Draw(p)
                if ic == "stink":
                    draw_stink(d, 80, 75, 76)
                else:
                    icon(d, ic, 80, 75, 70)
                f = fred(56, 700)
                d.text((150, 30), txt, font=f, fill=INK)
                d.text((150 + f.getbbox(txt)[2] + 22, 30), sub, font=f, fill=RED if ic == "stink" else (200, 120, 150))
                place(fr, p, 540, 740 + i * 190, eb((t - t0) / 0.33), rot=math.sin(t * 3 + i) * 1.4)
        mood = "worried" if t > T["panal"] else "open"
        place(fr, baby_s(mood, 460), 540, 1400 + math.sin(t * 2.4) * 5, eb((t - T["euros"] + .15) / 0.4))
        if t > T["panal"]:
            d = ImageDraw.Draw(fr, "RGBA")
            for i in range(4):
                ph = (t * 0.9 + i / 4) % 1
                x = 700 + i * 55 + math.sin(t * 5 + i) * 10
                draw_stink(d, x, 1330 - ph * 140, 60, (120, 190, 90, int(230 * (1 - ph))))
        hud(fr, t)
    elif t < T["s4"]:                               # 3 balon
        fr = bg_soft((255, 242, 224), (255, 220, 200)).copy()
        u = t - T["s3"]
        FL = 1330
        hgt = abs(math.sin(u * 4.3)) * 250
        y = FL - hgt
        q = 0.15 * max(0.0, 1 - hgt / 40)
        sp = baby_s("open", 500)
        sp = sp.resize((int(sp.width * (1 + q)), int(sp.height * (1 - q))), Image.BILINEAR)
        d = ImageDraw.Draw(fr, "RGBA")
        sw = 150 * (1 - hgt / 340)
        d.ellipse((540 - sw, FL + 205, 540 + sw, FL + 240), fill=(150, 90, 110, 90))
        place(fr, sp, 520, y + 10, 1.0, shadow=False)
        if t >= T["balon"] - 0.1:
            bu = t - T["balon"]
            bh = abs(math.sin(bu * 4.3 + 1.2)) * 230
            place(fr, ball(150), 850, FL + 80 - bh, pop(t, T["balon"] - 0.1), rot=bu * 300, shadow=True)
        chip(fr, "¿Cómo se coge?", 690, t, T["coge"] - 0.15, size=52)
        chip(fr, "= UN BALÓN", 800, t, T["balon"] - 0.15, fill=(255, 212, 80, 250), size=52)
        hud(fr, t)
    elif t < T["s5"]:                               # 4 padrinos
        fr = bg_soft((255, 232, 238), (250, 190, 210)).copy()
        k = eb((t - T["s4"]) / 0.45)
        pnl = glass_panel(700, 360, r=60)
        d = ImageDraw.Draw(pnl)
        f = fred(40, 700)
        lab = "1 SEGUIDOR = 1 PADRINO"
        bb = f.getbbox(lab)
        d.text((350 - (bb[2] - bb[0]) / 2 - bb[0], 40), lab, font=f, fill=(170, 120, 160))
        n = padrinos(t)
        f2 = fred(150, 700)
        bb = f2.getbbox(str(n))
        d.text((350 - (bb[2] - bb[0]) / 2 - bb[0] + 60, 120), str(n), font=f2, fill=INK)
        pnl.alpha_composite(heart3d(140), (180 - (30 if n > 9 else 0), 125))
        place(fr, pnl, 540, 820, k * (1 + 0.03 * math.sin(t * 5)))
        for i in range(9):
            ph = (t * 0.45 + i / 9) % 1
            x = 130 + (i * 113) % 820 + math.sin(t * 2 + i) * 20
            place(fr, heart3d(int(40 + (i % 3) * 14)), x, 1350 - ph * 560, 1.0 - ph * 0.3, shadow=False)
        place(fr, baby_s("happy", 440), 380, 1400 + math.sin(t * 2.4) * 8, eb((t - T["s4"] - 0.2) / 0.4))
        if t >= T["padrino"] - 0.1:
            txt = "¡ENHORABUENA!" if t >= T["enh"] - 0.1 else "PADRINO"
            k2 = pop(t, T["enh"] - 0.1 if t >= T["enh"] - 0.1 else T["padrino"] - 0.1, 0.35)
            place(fr, sticker(txt, 66, (255, 255, 255), INK, 50, 26, outline=(255, 190, 70), ow=10), 540, 1090, k2, rot=-4 + math.sin(t * 4) * 1.5)
        if t >= T["tu"] - 0.1:
            k3 = pop(t, T["tu"] - 0.1, 0.3) * (1 + 0.07 * math.sin(t * 10))
            place(fr, sticker("¡TÚ!", 120, RED, (255, 255, 255), 54, 20), 780, 1330, k3, rot=8)
        confetti(fr, t, T["enh"] - 0.1)
        hud(fr, t, pulse=1.0)
    elif t < T["s6"]:                               # 5 la mayoria manda
        fr = bg_soft((255, 238, 232), (255, 205, 200)).copy()
        worried = t > T["locura"] - 0.2
        shake = math.sin(t * 40) * 4 if t > T["locura"] else 0
        place(fr, baby_s("worried" if worried else "open", 760), 540 + shake, 1335 + math.sin(t * 2) * 5, 1.0 + (0.05 * eo((t - T["locura"]) / 0.6) if worried else 0), shadow=False)
        if t >= T["mayoria"] - 0.15:
            place(fr, sticker("LA MAYORÍA MANDA", 58, (255, 255, 255), INK, 50, 26), 540, 770, pop(t, T["mayoria"] - 0.15, 0.35))
        if t >= T["pesima"] - 0.1:
            u = (t - T["pesima"] + .1)
            k = 1 + 1.4 * max(0.0, 1 - u / 0.18)
            place(fr, sticker("PÉSIMA IDEA", 80, (255, 255, 255), RED, 60, 24, outline=RED, ow=12), 540, 910, k, rot=-7 + math.sin(t * 30) * (1.2 if u < 1.2 else 0), shadow=True)
        hud(fr, t)
    elif t < T["s7"]:                               # 6 encuesta
        fr = bg_soft((235, 245, 255), (255, 214, 232)).copy()
        place(fr, sticker("PRIMERA DECISIÓN", 56, (255, 212, 80), INK, 46, 22), 540, 700, pop(t, T["s6"], 0.35))
        pz = t >= T["pizza"] - 0.1
        for i, (lab, kind, key) in enumerate([("Puré de verduras", "b", "pure"), ("Pizza entera", "p", "pizza")]):
            x = 280 if i == 0 else 730
            t0 = T["s6"] + 0.35 + i * 0.2
            if t < t0:
                continue
            hl = T[key] - 0.1 <= t <= T[key] + 0.7
            big = key == "pizza" and t >= T["entera"] - 0.1
            k = eb((t - t0) / 0.4) * (1.1 if hl else 1.0) * (1.1 if big else 1.0)
            place(fr, pollcard(lab, kind, big), x, 960, k, rot=math.sin(t * 2.2 + i * 1.7) * 2.5)
        if t >= T["entera"] - 0.1:
            place(fr, sticker("¡ENTERA!", 52, RED, (255, 255, 255), 36, 16), 800, 770, pop(t, T["entera"] - 0.1, 0.3), rot=10)
        place(fr, baby_s("happy" if pz else "worried", 400), 380, 1380 + math.sin(t * 2.4) * 6, 1.0)
        if t >= T["meses"] - 0.1:
            place(fr, sticker("3 MESES", 58, (255, 255, 255), INK, 44, 20, outline=(255, 190, 70), ow=8), 790, 1380, pop(t, T["meses"] - 0.1, 0.35), rot=7)
        hud(fr, t)
    elif t < T["s8"]:                               # 7 vota + comenta un nombre
        fr = bg_soft().copy()
        place(fr, sticker("VOTA EN LA ENCUESTA", 50, (255, 212, 80), INK, 46, 22), 540, 690, pop(t, T["s7"], 0.35))
        if t >= T["comenta"] - 0.15:
            pw, ph_ = 800, 440
            pnl = glass_panel(pw, ph_, r=50)
            d = ImageDraw.Draw(pnl)
            d.rounded_rectangle((0, 0, pw - 1, 110), 50, fill=(255, 226, 120))
            d.rectangle((0, 60, pw - 1, 110), fill=(255, 226, 120))
            f = fred(48, 700)
            lab = "COMENTA UN NOMBRE"
            bb = f.getbbox(lab)
            d.text((pw / 2 - (bb[2] - bb[0]) / 2 - bb[0], 55 - (bb[3] - bb[1]) / 2 - bb[1]), lab, font=f, fill=INK)
            u = t - T["comenta"]
            rows = [("Paco", (255, 150, 120), 440), ("Lucía", (150, 190, 255), 330), ("Thor", (170, 220, 150), 160)]
            lead = t >= T["likes"] - 0.2
            for i, (nm, col, mx) in enumerate(rows):
                y0 = 128 + i * 104
                cnt = int(min(1.0, max(0.0, (u - 0.25 - i * 0.2) / 2.2)) * mx)
                if i == 0 and lead:
                    d.rounded_rectangle((18, y0 - 6, pw - 18, y0 + 92), 30, fill=(255, 243, 200))
                d.ellipse((34, y0 + 6, 106, y0 + 78), fill=col)
                d.text((70, y0 + 42), nm[0], font=fred(40, 700), fill=(255, 255, 255), anchor="mm")
                d.text((130, y0 + 42), nm, font=fred(48, 700), fill=INK, anchor="lm")
                hh = heart3d(46)
                pnl.alpha_composite(hh, (pw - 250, y0 + 20))
                d.text((pw - 190, y0 + 42), str(cnt), font=fred(48, 700), fill=INK, anchor="lm")
            place(fr, pnl, 520, 990, pop(t, T["comenta"] - 0.15, 0.4))
        if t >= T["likes"] + 0.9:
            place(fr, sticker("= SU NOMBRE", 52, RED, (255, 255, 255), 38, 18), 770, 1400, pop(t, T["likes"] + 0.9, 0.35), rot=6)
        place(fr, baby_s("happy", 360), 340, 1430 + math.sin(t * 2.4) * 6, 1.0)
        hud(fr, t)
    elif t < T["s9"]:                               # 8 Paco
        fr = bg_soft((255, 242, 224), (255, 220, 200)).copy()
        place(fr, baby_s("happy", 720), 540, 1290 + math.sin(t * 2.4) * 8, 1.0)
        if t >= T["paco"] - 0.15:
            k = pop(t, T["paco"] - 0.15, 0.35) * (1 + 0.1 * max(0.0, 1 - (t - T["paco2"]) / 0.3) * (t >= T["paco2"]))
            place(fr, sticker("NOMBRE: PACO", 78, (255, 255, 255), INK, 50, 26, outline=(255, 190, 70), ow=10), 540, 770, k, rot=-3)
        if t >= T["muera"] - 0.1:
            kk = pop(t, T["muera"] - 0.1, 0.35)
            hs = Image.new("RGBA", (300, 90), (0, 0, 0, 0))
            hd = ImageDraw.Draw(hs)
            hd.ellipse((20, 20, 280, 70), outline=(255, 214, 90), width=14)
            place(fr, hs, 540, 985 + math.sin(t * 3) * 6, kk, shadow=False)
            place(fr, sticker("¡PARA SIEMPRE!", 46, (255, 255, 255), INK, 36, 16), 540, 890, kk, rot=2)
        hud(fr, t)
    else:                                           # 9 madre + maleta
        fr = bg_door().copy()
        nose = t >= T["nose"] - 0.1
        place(fr, baby_s("open", 640), 500, 1090 + (math.sin(t * 40) * 4 if nose else math.sin(t * 2) * 5), 1.0, shadow=False)
        place(fr, bassinet_front(), 500, 1372, 1.0, shadow=False)
        place(fr, sticker("¡SÍGUEME!", 56, (255, 212, 80), INK, 46, 22), 540, 700, pop(t, T["s9"] + .05, 0.35) * (1 + 0.04 * math.sin(t * 6)))
        for i, tk in enumerate((T["madre"] - 0.1, T["madre"] + 0.25)):
            if tk <= t < T["quien"]:
                place(fr, sticker("¡TOC!", 64, (255, 255, 255), INK, 44, 20), 540 + (i - .5) * 300, 830, pop(t, tk, 0.2), rot=-6 + i * 12)
        if t >= T["maleta"] - 0.1:
            u = eo((t - T["maleta"] + 0.1) / 0.35)
            place(fr, suitcase(220), 830 + (1 - u) * 260, 1010, 1.0, rot=(1 - u) * 20)
        if t >= T["quien"] - 0.1:
            place(fr, sticker("¿¿¿???", 80, RED, (255, 255, 255), 50, 22), 540, 830, pop(t, T["quien"] - 0.1, 0.3) * (1 + 0.06 * math.sin(t * 16)), rot=math.sin(t * 8) * 3)
        hud(fr, t)
    subs(fr, t)
    return fx(fr.convert("RGB"), t)


def audio_events():
    ev = [0.0, 0.12, T["nota"], T["suerte"], T["suerte2"], T["euros"], T["exp"], T["panal"], T["coge"] - 0.1, T["balon"],
          T["s4"], T["padrino"], T["tu"], T["enh"], T["mayoria"], T["pesima"], T["s6"] + 0.35, T["s6"] + 0.55,
          T["meses"], T["pure"], T["pizza"], T["entera"], T["s7"], T["comenta"], T["likes"], T["likes"] + 0.9,
          T["paco"], T["paco2"], T["muera"], T["s9"] + 0.1, T["maleta"], T["quien"], T["nose"]]
    return sorted(set(round(e, 3) for e in ev))


def audio_knocks():
    return [T["madre"] - 0.1, T["madre"] + 0.25]


def make_audio(path):
    import wave
    sr = 44100
    n = int(DUR * sr)
    mus = np.zeros(n, np.float32)
    bpm = 104
    beat = 60 / bpm / 2
    chords = [[60, 64, 67, 72], [57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67]]
    melody = [76, None, 74, 72, None, 72, 74, None, 72, None, 69, 67, None, 67, 69, 72]
    def note(m, t0, amp, dur=1.2):
        f = 440 * 2 ** ((m - 69) / 12)
        i0 = int(t0 * sr)
        L = min(int(dur * sr), n - i0)
        if i0 >= n or L <= 0:
            return
        x = np.arange(L) / sr
        env = np.exp(-x * 4.0) * np.minimum(1, x * 200)
        w = np.sin(2 * np.pi * f * x) + 0.35 * np.sin(2 * np.pi * 2 * f * x + 0.3) * np.exp(-x * 5)
        mus[i0:i0 + L] += (w * env * amp).astype(np.float32)
    tt, step = 0.0, 0
    while tt < DUR:
        ch = chords[(step // 8) % 4]
        note(ch[[0, 1, 2, 3, 2, 1, 2, 3][step % 8]] + 12, tt, 0.16)
        if step % 4 == 0:
            note(ch[0] - 12, tt, 0.12, 2.0)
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
        ph = 2 * np.pi * np.cumsum(500 + 900 * x / 0.12) / sr
        sfx[i0:i0 + L] += (np.sin(ph) * np.exp(-x * 40) * 0.22).astype(np.float32)
    for e in audio_knocks():
        i0 = int(e * sr)
        L = int(0.2 * sr)
        if i0 + L >= n:
            continue
        x = np.arange(L) / sr
        sfx[i0:i0 + L] += (np.sin(2 * np.pi * 95 * x) * np.exp(-x * 22) * 0.45 + np.sin(2 * np.pi * 210 * x) * np.exp(-x * 40) * 0.2).astype(np.float32)
    fade = np.ones(n, np.float32)
    fl = int(0.45 * sr)
    fade[-fl:] = np.linspace(1, 0, fl)
    mus *= fade
    for name, arr in (("mus.wav", mus), ("sfx.wav", sfx)):
        a = np.clip(arr, -1, 1)
        with wave.open(OUT + name, "w") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
            wf.writeframes((a * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", VD + "voz.mp3", "-ar", str(sr), "-ac", "1", OUT + "voz_raw.wav"], check=True)
    with wave.open(OUT + "voz_raw.wav") as wf:
        raw = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32)
    parts = []
    for s0, s1 in SEGS:
        seg = raw[int(s0 * sr):int(s1 * sr)].copy()
        r = min(int(0.012 * sr), len(seg) // 2)
        if r > 0:
            seg[:r] *= np.linspace(0, 1, r); seg[-r:] *= np.linspace(1, 0, r)
        parts += [seg, np.zeros(int(GAP * sr), np.float32)]
    vo = np.concatenate(parts)
    with wave.open(OUT + "voz_edit.wav", "w") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(np.clip(vo, -32768, 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", OUT + "voz_edit.wav", "-i", OUT + "mus.wav", "-i", OUT + "sfx.wav",
                    "-filter_complex",
                    "[0:a]volume=1.0[v];[1:a]aecho=0.8:0.7:60|120:0.25|0.15,volume=0.22,lowpass=f=6000[m];[2:a]volume=0.5[s];"
                    f"[v][m][s]amix=inputs=3:normalize=0:duration=longest,atrim=0:{DUR},volume=6dB,alimiter=limit=0.93,aformat=channel_layouts=stereo[a]",
                    "-map", "[a]", "-c:a", "aac", "-b:a", "160k", path], check=True)


if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for ts in sys.argv[2:]:
            frame_at(float(ts)).save(OUT + f"c_{ts}.png")
    elif sys.argv[1] == "times":
        print(DUR, {k: round(v, 2) for k, v in T.items()})
    else:
        out = sys.argv[2]
        make_audio(OUT + "audio_c.m4a")
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-i", OUT + "audio_c.m4a", "-map", "0:v", "-map", "1:a", "-c:a", "copy",
                              "-c:v", "libx264", "-crf", "23", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-shortest", out],
                             stdin=subprocess.PIPE)
        for i in range(int(DUR * FPS)):
            p.stdin.write(frame_at(i / FPS).tobytes())
        p.stdin.close()
        sys.exit(p.wait())
