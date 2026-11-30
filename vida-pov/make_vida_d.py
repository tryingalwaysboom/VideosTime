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
VD = "/home/claude/videostime/descargas/vida_ep1d/"
OUT = "/home/claude/vida/"

# ---- silencios largos -> recortados (voz mas rapida) ----
RAW = json.load(open(VD + "voz.json"))
_sil = subprocess.run(["ffmpeg", "-hide_banner", "-i", VD + "voz.mp3", "-af", "silencedetect=n=-33dB:d=0.5", "-f", "null", "-"],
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
GAP = 0.3
PAD = 0.12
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
DUR = round(VOICE_END + 0.5, 2)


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

T = {}
T["manana"] = at("manana")
T["bebe"] = at("bebe")
T["dormia"] = at("dormia")
T["cuando"] = at("cuando")
T["sonrio"] = at("sonrio")
T["nombre"] = at("nombre")
T["familia"] = at("familia")
T["solo"] = at("solo")
T["mi"] = at("mi", after=T["solo"])
T["asi"] = at("asi")
T["criarlo"] = at("criarlo")
T["juntos"] = at("juntos")
T["ty"] = at("tu", after=T["juntos"])
T["lo1"] = at("lo")
T["nino"] = at("nino")
T["nina"] = at("nina")
T["decides"] = at("decides")
T["elige"] = at("elige")
T["corazon"] = at("corazon")
T["coment"] = at("comentarios")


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


def sun_bg(t):
    y = np.linspace(0, 1, H)[:, None, None]
    k = min(1, t / 6.0)
    top = np.array((255, 226, 214)) * (1 - k) + np.array((255, 240, 220)) * k
    img = top * (1 - y) + np.array((236, 226, 255)) * y
    img = np.broadcast_to(img, (H, W, 3)).astype(np.float32)
    img = glow(img, 540, 520, 420 + 60 * k, (255, 244, 200), 0.55 * (0.4 + 0.6 * k))
    return Image.fromarray(img.astype(np.uint8)).convert("RGBA")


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
    """c: 0 mano abierta -> 1 agarrando el dedo. Lienzo logico 1000x760."""
    Wl, Hl = 1000, 760
    im = Image.new("RGBA", (Wl * Q, Hl * Q), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    S = lambda *v: [x * Q for x in v]
    SK1, SK2, SK3 = (255, 216, 192), (243, 186, 160), (255, 236, 222)
    BL = (255, 150, 160, 120)
    # dedo adulto (entra por la derecha)
    d.rounded_rectangle(S(300, 290, 1100, 470), 90 * Q, fill=(238, 190, 162, 255))
    d.rounded_rectangle(S(300, 290, 1100, 450), 90 * Q, fill=(250, 208, 182, 255))
    d.rounded_rectangle(S(330, 305, 1100, 345), 20 * Q, fill=(255, 232, 214, 200))
    d.ellipse(S(318, 322, 430, 392), fill=(255, 214, 205, 255), outline=(244, 186, 170, 255), width=3 * Q)
    # muneca + manga del body
    wr = Image.new("RGBA", (Wl * Q, Hl * Q), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wr, "RGBA")
    wd.rounded_rectangle(S(-60, 420, 330, 600), 80 * Q, fill=SK2 + (255,))
    wd.rounded_rectangle(S(-60, 408, 330, 580), 80 * Q, fill=SK1 + (255,))
    for yy in (470, 520):
        wd.arc(S(120, yy - 40, 190, yy + 40), 250, 110, fill=SK2 + (255,), width=3 * Q)
    im.alpha_composite(wr)
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle(S(-80, 560, 150, 700), 40 * Q, fill=(236, 226, 255, 255))
    for i in range(5):
        d.ellipse(S(-60 + i * 48, 540, -4 + i * 48, 600), fill=(246, 240, 255, 255))
    # palma
    d.ellipse(S(190, 270, 470, 560), fill=SK2 + (255,))
    d.ellipse(S(190, 262, 470, 550), fill=SK1 + (255,))
    d.ellipse(S(235, 295, 340, 360), fill=SK3 + (170,))
    # dedos que se cierran sobre el dedo adulto
    for i in range(4):
        x = 340 + i * 66
        top = 235 + 120 * (1 - c) - (6 if i in (1, 2) else 0) + 60 * (1 - c) * (i - 1.5) * 0.4
        bot = 520 - 30 * c
        shade = _cap
        d.rounded_rectangle(S(x, top + 12, x + 76, bot + 10), 38 * Q, fill=SK2 + (255,))
        d.rounded_rectangle(S(x, top, x + 76, bot), 38 * Q, fill=SK1 + (255,))
        d.rounded_rectangle(S(x + 10, top + 14, x + 26, bot - 70), 8 * Q, fill=SK3 + (150,))
        # nudillo con colorete y pliegue
        d.ellipse(S(x + 14, (top + bot) / 2 - 18, x + 62, (top + bot) / 2 + 22), fill=BL)
        d.arc(S(x + 12, top + 70, x + 64, top + 120), 200, 340, fill=SK2 + (255,), width=3 * Q)
        # uña
        d.rounded_rectangle(S(x + 18, top + 8, x + 58, top + 40), 14 * Q, fill=(255, 226, 222, 255), outline=(246, 190, 186, 255), width=2 * Q)
    # pulgar
    th = 1.0 - 0.35 * c
    d.rounded_rectangle(S(250, 300 - 30 * (1 - c), 330, 470), 40 * Q, fill=SK2 + (255,))
    d.rounded_rectangle(S(250, 290 - 30 * (1 - c), 328, 462), 40 * Q, fill=SK1 + (255,))
    d.rounded_rectangle(S(262, 292 - 30 * (1 - c), 308, 322 - 30 * (1 - c)), 16 * Q, fill=(255, 226, 222, 255))
    # brillo
    d.ellipse(S(250, 330, 280, 360), fill=(255, 255, 255, 120))
    return im.resize((Wl, Hl), Image.LANCZOS)


def hand_scene(t, t0):
    fr = bg_soft((255, 236, 240), (255, 222, 214)).copy()
    u = eo((t - t0) / 0.9)
    close = eo((t - T["juntos"]) / 0.45)
    cq = round(close * 8) / 8
    # aureola calida detras de la mano
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    gd.ellipse((140, 900, 940, 1500), fill=(255, 236, 200, 150))
    g = g.filter(ImageFilter.GaussianBlur(80))
    fr.alpha_composite(g)
    sp = hand_sprite(cq)
    dx = 260 * (1 - u)
    place(fr, sp, 540 + dx + 60, 1260 + math.sin(t * 2) * 6 - (14 * close * math.sin(t * 5)), 1.12, shadow=True)
    baby = baby_s("happy" if t > T["juntos"] else "open", 640)
    place(fr, baby, 540, 760 + math.sin(t * 2.2) * 6, 1.25 * (0.9 + 0.1 * eb((t - t0) / 0.5)), shadow=False)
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
    a = np.clip((r - .55) * .5, 0, .28)
    arr = np.zeros((H, W, 4), np.uint8)
    arr[..., 0], arr[..., 1], arr[..., 2] = 255, 170, 200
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
    fr.alpha_composite(ov)
    fr.alpha_composite(vignette())
    return fr


def frame_at(t):
    if t < T["sonrio"] - 0.1:                               # puerta + bebe dormido
        fr = sun_bg(t)
        d0 = fr
        # puerta
        dr = bg_door().copy()
        dr.putalpha(Image.new("L", (W, H), 150))
        fr.alpha_composite(dr)
        place(fr, baby_s("sleep", 640), 540, 1090 + math.sin(t * 1.6) * 7, 1.0, shadow=False)
        place(fr, bassinet_front(), 540, 1372, 1.0, shadow=False)
        zzz(fr, t)
    elif t < T["nombre"] - 0.2:                             # sonrie
        fr = sun_bg(6)
        dr = bg_door().copy()
        dr.putalpha(Image.new("L", (W, H), 150))
        fr.alpha_composite(dr)
        place(fr, baby_s("happy", 640), 540, 1090 + math.sin(t * 2.4) * 8, eb((t - T["sonrio"] + .1) / 0.35) * 0.08 + 0.92, shadow=False)
        place(fr, bassinet_front(), 540, 1372, 1.0, shadow=False)
        hearts_float(fr, t, T["sonrio"], 8, 3, 2.4, 540, 950)
    elif t < T["asi"] - 0.15:                               # sin nombre / sin familia / solo me tiene
        fr = bg_soft().copy()
        place(fr, baby_s("open" if t < T["mi"] else "happy", 640), 540, 840 + math.sin(t * 2.0) * 7, 1.3, shadow=False)
        chip(fr, "Sin nombre", 1230, t, T["nombre"] - 0.05, ic=None, size=56)
        chip(fr, "Sin familia", 1360, t, T["familia"] - 0.05, ic=None, size=56)
        if t >= T["mi"] - 0.1:
            k = pop(t, T["mi"] - 0.1, 0.4)
            h = heart3d(170)
            place(fr, h, 540, 1130, k * (1 + 0.06 * math.sin(t * 7)), shadow=False)
    elif t < T["nino"] - 0.3:                               # criarlo juntos: manita + dedo
        fr = hand_scene(t, T["asi"])
        if t > T["juntos"]:
            hearts_float(fr, t, T["juntos"], 9, 8, 2.6, 540, 1250, 340)
    else:                                                   # elegir
        fr = bg_soft((255, 240, 246), (226, 236, 255)).copy()
        place(fr, baby_s("happy", 640), 540, 800 + math.sin(t * 2.2) * 6, 1.15, shadow=False)
        pulse = 1.0 if t >= T["elige"] else 0.0
        for kind, t0, cx in (("nino", T["nino"] - 0.1, 290), ("nina", T["nina"] - 0.1, 790)):
            if t >= t0:
                p, k = card_ni(kind, t, t0, pulse)
                place(fr, p, cx, 1140, k)
        if t >= T["elige"]:
            p = glass_panel(760, 130, r=65)
            dd = ImageDraw.Draw(p)
            f = fred(52, 700)
            dd.text((380, 65), "Dilo en comentarios", font=f, fill=INK, anchor="mm")
            place(fr, p, 540, 1440, eb((t - T["elige"]) / 0.35) * (1 + (0.03 * math.sin(t * 8) if t >= T["corazon"] else 0)))
    # corte suave cada ~2 s con zoom lento
    c = int(t / 2.0)
    u = (t % 2.0) / 2.0
    z = 1.0 + 0.045 * (c % 2) + 0.035 * u
    if z > 1.001:
        fr = fr.convert("RGB")
        w2, h2 = int(W / z), int(H / z)
        x0, y0 = (W - w2) // 2, (H - h2) // 2 - 40
        y0 = max(0, y0)
        fr = fr.crop((x0, y0, x0 + w2, y0 + h2)).resize((W, H), Image.BILINEAR).convert("RGBA")
    fr = polish(fr.convert("RGBA"), t)
    subs(fr, t)
    return fr.convert("RGB")


def audio_events():
    return sorted([T["sonrio"], T["nombre"], T["familia"], T["mi"] + 0.05, T["juntos"], T["nino"], T["nina"], T["elige"], T["corazon"]])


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
    beat = 0.5
    while tt < DUR:
        ch = chords[(step // 8) % 4]
        bell(ch[[0, 1, 2, 3, 2, 1, 2, 1][step % 8]], tt, 0.17)
        if step % 8 == 0:
            bell(ch[0] - 24, tt, 0.14, 2.4)
        tt += beat
        step += 1
    sfx = np.zeros(n, np.float32)
    for e in audio_events():
        i0 = int(e * sr)
        L = int(0.35 * sr)
        if i0 + L >= n:
            continue
        x = np.arange(L) / sr
        sfx[i0:i0 + L] += ((np.sin(2 * np.pi * 1318 * x) + 0.5 * np.sin(2 * np.pi * 1976 * x)) * np.exp(-x * 11) * 0.2).astype(np.float32)
    fade = np.ones(n, np.float32)
    fl = int(0.25 * sr)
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
                    "[0:a]volume=1.0[v];[1:a]aecho=0.8:0.6:70|140:0.25|0.15,volume=0.2,lowpass=f=7000[m];[2:a]volume=0.4[s];"
                    f"[v][m][s]amix=inputs=3:normalize=0:duration=longest,atrim=0:{DUR},volume=6dB,alimiter=limit=0.93,aformat=channel_layouts=stereo[a]",
                    "-map", "[a]", "-c:a", "aac", "-b:a", "160k", path], check=True)


if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for ts in sys.argv[2:]:
            frame_at(float(ts)).save(OUT + f"d_{ts}.png")
    elif sys.argv[1] == "times":
        print(DUR, {k: round(v, 2) for k, v in T.items()})
    else:
        out = sys.argv[2]
        make_audio(OUT + "audio_d.m4a")
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-i", OUT + "audio_d.m4a", "-map", "0:v", "-map", "1:a", "-c:a", "copy",
                              "-c:v", "libx264", "-crf", "23", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-shortest", out],
                             stdin=subprocess.PIPE)
        for i in range(int(DUR * FPS)):
            p.stdin.write(frame_at(i / FPS).tobytes())
        p.stdin.close()
        sys.exit(p.wait())
