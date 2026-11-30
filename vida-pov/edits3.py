import sys, math, subprocess
import numpy as np
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import make_vida_2d as M

W, H, FPS = M.W, M.H, M.FPS
T, DUR, WORDS, GROUPS = M.T, M.DUR, M.WORDS, M.GROUPS
fred, eb, eo = M.fred, M.eb, M.eo
BND = [0, T["b"], T["s2"], T["s4"], T["s5"], T["s6"], T["s7"], T["s8"], 1e9]
INK = (60, 40, 70)
PAL = [((255, 228, 214), (255, 244, 232)), ((255, 236, 226), (255, 218, 214)), ((236, 244, 226), (255, 240, 226)), ((255, 226, 232), (255, 208, 222)),
       ((232, 236, 252), (255, 232, 238)), ((226, 240, 250), (255, 226, 236)), ((255, 244, 214), (255, 226, 200)), ((62, 68, 124), (118, 104, 166))]


def scene_of(t):
    for i in range(8):
        if t < BND[i + 1]:
            return i
    return 7


@lru_cache(None)
def lora(size, w=700):
    f = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf", size)
    try:
        f.set_variation_by_axes([w])
    except Exception:
        pass
    return f


@lru_cache(None)
def lilita(size):
    return ImageFont.truetype("/home/claude/fonts/LilitaOne-Regular.ttf", size)


@lru_cache(None)
def grad(w, h, top, bot):
    y = np.linspace(0, 1, h)[:, None, None]
    a = np.array(top) * (1 - y) + np.array(bot) * y
    return Image.fromarray(np.broadcast_to(a, (h, w, 3)).astype(np.uint8)).convert("RGBA")


def rmask(w, h, r):
    m = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=255)
    return m.resize((w, h), Image.LANCZOS)


def tx(d, xy, s, f, fill, anchor="la", **k):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, **k)


def chip2(c, text, cx, cy, t, t0, fill=(255, 212, 80, 250), size=44):
    if t < t0:
        return
    f = fred(size, 700)
    bb = f.getbbox(text)
    w, h = bb[2] - bb[0] + 70, bb[3] - bb[1] + 44
    p = M.glass_panel(w, h, r=h // 2, fill=fill)
    ImageDraw.Draw(p).text((35 - bb[0], 22 - bb[1]), text, font=f, fill=INK)
    M.place(c, p, cx, cy, eb((t - t0) / 0.35))


def crib(c, mood, t, ts, cyb=420):
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((90, cyb - 90, 710, cyb - 68), 11, fill=(255, 255, 255, 235))
    for x in range(130, 700, 78):
        d.rounded_rectangle((x - 10, cyb - 90, x + 10, cyb + 440), 10, fill=(255, 255, 255, 235))
    k = eb(ts / 0.3)
    M.place(c, M.baby_s(mood, 640), 400, cyb + math.sin(t * 2) * 4, k * 0.8, shadow=False)
    M.place(c, M.bassinet_front(), 400, cyb + 232, 0.8, shadow=False)


def content(i, t, cw, ch):
    c = Image.new("RGBA", (800, 900), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    ts = t - BND[i]
    if i == 0:
        labels = ["Bebé", "Niño", "Joven", "Adulto", "Abuelo"]
        xs = [100, 250, 400, 550, 700]
        d.line([xs[0], 150, xs[0] + (xs[-1] - xs[0]) * eo(t / 0.9), 150], fill=(255, 255, 255), width=12)
        for k, x in enumerate(xs):
            if t < k * 0.16:
                continue
            r = int(44 * eb((t - k * 0.16) / 0.25))
            lit = k == 0 or t > T["vida"] - 0.1
            d.ellipse([x - r, 150 - r, x + r, 150 + r], fill=(255, 212, 80) if lit else (255, 255, 255), outline=(255, 255, 255), width=5)
            if lit:
                d.text((x, 150), str(k + 1), font=fred(48), fill=INK, anchor="mm")
            else:
                d.rounded_rectangle([x - 14, 144, x + 14, 168], 5, fill=(190, 170, 200))
                d.arc([x - 11, 124, x + 11, 150], 180, 360, fill=(190, 170, 200), width=5)
            d.text((x, 222), labels[k], font=fred(32, 700), fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(150, 90, 120))
        chip2(c, "Si me sigues, eres su dueño", 400, 330, t, 0.5)
        M.place(c, M.baby_s("happy", 600), 400, 640 + math.sin(t * 2) * 6, eb(t / 0.25), shadow=False)
    elif i == 1:
        for k in range(6):
            a = k / 6 * math.tau + t
            rr = 260 * eo(ts / 0.8)
            al = int(255 * max(0, 1 - ts / 1.6))
            if al > 0:
                x, y = 400 + math.cos(a) * rr, 520 + math.sin(a) * rr * 0.7
                d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=(255, 230, 140, al))
        crib(c, "open" if ts < 1.2 else "happy", t, ts)
    elif i == 2:
        for k, (key, txt, ic) in enumerate([("nombre", "Nombre:", "smile"), ("familia", "Familia:", "heart"), ("futuro", "Futuro:", "coin")]):
            t0 = T[key] - 0.15
            if t >= t0:
                M.place(c, M.card(txt, "???", ic), 400, 160 + k * 170, eb((t - t0) / 0.35) * 0.9, rot=math.sin(t * 3 + k) * 1.2)
        M.place(c, M.baby_s("worried" if t > T["futuro"] + 0.3 else "open", 380), 400, 760 + math.sin(t * 2) * 5, eb(ts / 0.4))
    elif i == 3:
        pnl = M.glass_panel(680, 360, r=60)
        pd = ImageDraw.Draw(pnl)
        pd.text((340, 70), "1 SEGUIDOR = 1 DUEÑO", font=fred(42, 700), fill=(170, 120, 160), anchor="mm")
        pd.text((400, 220), "0", font=fred(150, 700), fill=INK, anchor="mm")
        pnl.alpha_composite(M.heart3d(140), (180, 150))
        M.place(c, pnl, 400, 300, eb(ts / 0.45) * (1 + 0.03 * math.sin(t * 5)))
        for k in range(8):
            ph = (t * 0.45 + k / 8) % 1
            x = 70 + (k * 97) % 660 + math.sin(t * 2 + k) * 18
            M.place(c, M.heart3d(int(38 + (k % 3) * 12)), x, 820 - ph * 480, 1 - ph * 0.3, shadow=False)
        M.place(c, M.baby_s("happy", 480), 400, 710 + math.sin(t * 2.4) * 8, eb((ts - 0.2) / 0.4))
    elif i == 4:
        w = t > T["mala"] - 0.1
        z = 1 + 0.06 * eo((t - T["mala"]) / 0.6) if w else 1
        sh = math.sin(t * 30) * 3 if w and t < T["mala"] + 0.4 else 0
        M.place(c, M.baby_s("worried" if w else "open", 820), 400 + sh, 480, z, shadow=False)
    elif i == 5:
        pts = [(x, 110 + 70 * math.sin(math.pi * x / 800)) for x in range(0, 801, 20)]
        d.line(pts, fill=(170, 140, 120), width=7)
        for k, (col, lab, key) in enumerate([(M.BLUE, "NIÑO", "nino"), (M.PINK, "NIÑA", "nina")]):
            x = 200 if k == 0 else 600
            yt = 110 + 70 * math.sin(math.pi * x / 800) - 10
            t0 = T["s6"] + 0.2 + k * 0.25
            if t < t0:
                continue
            hl = T[key] - 0.1 <= t <= T[key] + 0.7
            kk = eb((t - t0) / 0.4) * (1.1 if hl else 1.0)
            M.place(c, M.onesie(col), x, yt, kk * 1.1, rot=math.sin(t * 2.2 + k * 1.7) * 4, pivot_top=True)
            d.rounded_rectangle([x - 18, yt - 22, x + 18, yt + 26], 7, fill=(222, 180, 130))
            ch_ = M.glass_panel(200, 80, r=40)
            ImageDraw.Draw(ch_).text((100, 42), lab, font=fred(48, 700), fill=INK if hl else col, anchor="mm")
            M.place(c, ch_, x, yt + 430, kk)
        chip2(c, "Vota en la encuesta", 400, 690, t, T["vota"] - 0.1, size=46)
        M.place(c, M.baby_s("open" if t < T["nina"] + 0.8 else "happy", 210), 400, 815 + math.sin(t * 2) * 5, 1.0)
    elif i == 6:
        band = Image.new("RGBA", (900, 230), (0, 0, 0, 0))
        bd = ImageDraw.Draw(band)
        bd.rounded_rectangle([0, 50, 899, 180], 65, fill=(180, 215, 255))
        bd.rounded_rectangle([10, 58, 889, 110], 50, fill=(205, 230, 255))
        bd.rounded_rectangle([170, 0, 730, 229], 40, fill=(255, 255, 255))
        bd.text((210, 26), "NOMBRE:", font=fred(40, 600), fill=(150, 130, 160))
        n = int(max(0, t - T["s7"] - 0.6) * 9)
        txt = "..........."[:n]
        if t > T["sunombre"] - 0.1:
            txt = "¿?"
        bd.text((210, 90), txt + ("|" if int(t * 3) % 2 == 0 else ""), font=fred(90, 700), fill=INK)
        bd.ellipse([60, 95, 100, 135], fill=(120, 170, 230)); bd.ellipse([800, 95, 840, 135], fill=(120, 170, 230))
        M.place(c, band, 400, 210, eb(ts / 0.45) * 0.82)
        if t > T["mas"] - 0.6:
            M.place(c, M.heart3d(150), 400, 440, eb((t - T["mas"] + 0.6) / 0.35) * (1 + 0.1 * abs(math.sin(t * 6))))
        M.place(c, M.baby_s("happy", 450), 400, 700 + math.sin(t * 2) * 6)
    else:
        crib(c, "sleep", t, 9, cyb=470)
        for k in range(3):
            ph = (t * 0.6 + k / 3) % 1
            d.text((570 + ph * 80, 330 - ph * 160), "z", font=fred(int(46 + 30 * ph), 700), fill=(255, 255, 255, int(255 * (1 - ph))))
        chip2(c, "Mañana: su familia", 400, 110, t, T["manana"] - 0.1, size=46)
    s = min(cw / 800, ch / 900)
    c = c.resize((int(800 * s), int(900 * s)), Image.LANCZOS)
    out = grad(cw, ch, *PAL[i]).copy()
    out.alpha_composite(c, ((cw - c.width) // 2, (ch - c.height) // 2))
    return out


def cur_group(t):
    g = None
    for grp in GROUPS:
        if WORDS[grp[0]]["inicio"] - 0.05 <= t <= WORDS[grp[-1]]["fin"] + 0.25:
            g = grp
    if g is None:
        return None, -1, []
    toks = [WORDS[j]["p"].strip(" .,;:…") for j in g]
    act = max([j for j in range(len(g)) if WORDS[g[j]]["inicio"] - 0.03 <= t] or [-1])
    return g, act, toks


def fit_line(font_fn, size, toks, gap, maxw):
    f = font_fn(size)
    wd = [f.getlength(x) for x in toks]
    tot = sum(wd) + gap * (len(toks) - 1)
    if tot > maxw:
        size = int(size * maxw / tot)
        f = font_fn(size)
        wd = [f.getlength(x) for x in toks]
        tot = sum(wd) + gap * (len(toks) - 1)
    return f, wd, tot


# ============ EDICIÓN 1: LIBRO DE CUENTOS ============
@lru_cache(None)
def book_bg():
    im = Image.new("RGBA", (W, H), (250, 241, 224, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 40, W - 40, H - 40], 50, outline=(206, 170, 130), width=6)
    d.rounded_rectangle([58, 58, W - 58, H - 58], 40, outline=(226, 196, 160), width=3)
    for x, y in [(90, 90), (W - 90, 90), (90, H - 90), (W - 90, H - 90)]:
        d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(226, 196, 160))
    return im


FR = (110, 340, 820, 900)


def book_pic(i, t):
    p = content(i, t, FR[2], FR[3])
    return p


def book(t):
    fr = book_bg().copy()
    d = ImageDraw.Draw(fr)
    i = scene_of(t)
    d.text((W // 2, 195), "CAPÍTULO 1", font=lora(34, 600), fill=(176, 130, 96), anchor="mm")
    d.text((W // 2, 262), "Creamos una vida", font=lora(70, 700), fill=(104, 70, 54), anchor="mm")
    for k in range(8):
        x = W // 2 + (k - 3.5) * 44
        d.ellipse((x - 9, 316 - 9, x + 9, 316 + 9), fill=(214, 120, 100) if k == i else (226, 204, 176))
    x0, y0, w, h = FR
    tt = t - BND[i]
    strip = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if i >= 1 and tt < 0.45:
        e = eo(tt / 0.45)
        strip.alpha_composite(book_pic(i - 1, t), (int(-e * w), 0))
        strip.alpha_composite(book_pic(i, t), (int(w - e * w), 0))
        sx = int(w - e * w)
        sh = Image.new("RGBA", (50, h), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        for xx in range(50):
            sd.line((xx, 0, xx, h), fill=(80, 50, 30, int(70 * (1 - xx / 50))))
        strip.alpha_composite(sh, (sx, 0))
    else:
        strip.alpha_composite(book_pic(i, t), (0, 0))
    m = rmask(w, h, 120)
    strip.putalpha(Image.fromarray(np.minimum(np.asarray(strip.split()[3]), np.asarray(m)).astype(np.uint8)))
    shd = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    shd.paste((120, 80, 50, 90), (40, 52), m)
    shd = shd.filter(ImageFilter.GaussianBlur(16))
    fr.alpha_composite(shd, (x0 - 40, y0 - 40))
    fr.alpha_composite(strip, (x0, y0))
    bd = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0))
    ImageDraw.Draw(bd).rounded_rectangle((0, 0, w + 23, h + 23), 132, outline=(158, 112, 82), width=14)
    fr.alpha_composite(bd, (x0 - 12, y0 - 12))
    g, act, toks = cur_group(t)
    if g:
        f, wd, tot = fit_line(lambda s: lora(s, 700), 62, toks, 22, 800)
        cap = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cap)
        bx0, bx1 = (W - tot) / 2 - 44, (W + tot) / 2 + 44
        cd.rounded_rectangle([bx0, 40, bx1, 160], 36, fill=(255, 250, 238, 250), outline=(158, 112, 82), width=5)
        x = (W - tot) / 2
        for j, (tk, wj) in enumerate(zip(toks, wd)):
            on = j == act
            cd.text((x, 100), tk, font=f, fill=(206, 96, 76) if on else (84, 58, 46), anchor="lm")
            if on:
                cd.line((x, 138, x + wj, 138), fill=(206, 96, 76), width=5)
            x += wj + 22
        sp, o = M.shadowed(cap, blur=8, off=(0, 8), op=50)
        fr.alpha_composite(sp, (-o, 1275 - o))
    return fr.convert("RGB")


# ============ EDICIÓN 2: CHAT / VIDEOLLAMADA ============
SENT = []
cur = []
for j, w in enumerate(WORDS):
    cur.append(j)
    if w["p"].endswith((".", "?", "!")):
        SENT.append(cur); cur = []
if cur:
    SENT.append(cur)


@lru_cache(None)
def chat_bg():
    im = Image.new("RGBA", (W, H), (236, 228, 216, 255))
    d = ImageDraw.Draw(im, "RGBA")
    for yy in range(60, H, 130):
        for xx in range(40 + (yy // 130 % 2) * 65, W, 130):
            d.ellipse((xx - 7, yy - 7, xx + 7, yy + 7), fill=(222, 208, 190, 255))
    d.rectangle((0, 150, W, 300), fill=(22, 140, 130, 255))
    return im


@lru_cache(None)
def avatar():
    sp = M.baby_s("happy", 520)
    s = sp.crop((int(sp.width * .12), 0, int(sp.width * .88), int(sp.width * .76)))
    s = s.resize((112, 112), Image.LANCZOS)
    bgc = Image.new("RGBA", (112, 112), (255, 236, 226, 255))
    bgc.alpha_composite(s)
    out = Image.new("RGBA", (112, 112), (0, 0, 0, 0))
    out.paste(bgc, (0, 0), rmask(112, 112, 56))
    return out


def wrap_words(f, words, maxw):
    lines, cur_ = [], []
    for w in words:
        test = " ".join(cur_ + [w])
        if f.getlength(test) > maxw and cur_:
            lines.append(cur_); cur_ = [w]
        else:
            cur_.append(w)
    if cur_:
        lines.append(cur_)
    return lines


def bubble(words, t, typing=False, alpha=255):
    f = fred(50, 600)
    if typing:
        w, h = 170, 90
    else:
        lines = wrap_words(f, words, 680)
        w = int(max(f.getlength(" ".join(l)) for l in lines)) + 64
        h = len(lines) * 62 + 40
    b = Image.new("RGBA", (w + 30, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(b)
    d.polygon([(0, 22), (30, 12), (30, 52)], fill=(255, 255, 255))
    d.rounded_rectangle((20, 0, w + 29, h - 1), 34, fill=(255, 255, 255))
    if typing:
        for k in range(3):
            yy = 45 - abs(math.sin(t * 8 - k * 0.7)) * 10
            d.ellipse((62 + k * 36 - 9, yy - 9, 62 + k * 36 + 9, yy + 9), fill=(150, 150, 160))
    else:
        for li, l in enumerate(lines):
            x = 52
            for wi, wd in enumerate(l):
                last = li == len(lines) - 1 and wi == len(l) - 1
                d.text((x, 22 + li * 62), wd, font=f, fill=(22, 140, 130) if last else (40, 40, 52))
                x += f.getlength(wd + " ")
    if alpha < 255:
        b.putalpha(b.split()[3].point(lambda v: v * alpha // 255))
    return b


def chat(t):
    fr = chat_bg().copy()
    d = ImageDraw.Draw(fr)
    fr.alpha_composite(avatar(), (60, 170))
    d.text((200, 205), "Bebé de todos", font=fred(46, 700), fill=(255, 255, 255), anchor="lm")
    d.text((200, 256), "en línea · 0 dueños", font=fred(30, 500), fill=(200, 240, 235), anchor="lm")
    i = scene_of(t)
    cw, ch = 860, 860
    tt = t - BND[i]
    pic = content(i, t, cw, ch)
    if i >= 1 and tt < 0.3:
        e = eo(tt / 0.3)
        pic = Image.blend(content(i - 1, t, cw, ch), pic, e)
    k = 1.0 if tt >= 0.3 or i == 0 else 0.94 + 0.06 * eo(tt / 0.3)
    live = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    live.alpha_composite(pic)
    ld = ImageDraw.Draw(live)
    ld.rounded_rectangle((24, 24, 160, 78), 27, fill=(230, 50, 60, 245))
    pulse = 6 + 2 * math.sin(t * 6)
    ld.ellipse((46 - pulse, 51 - pulse, 46 + pulse, 51 + pulse), fill=(255, 255, 255))
    xx = 66
    for chh in "LIVE":
        ld.text((xx, 52), chh, font=fred(32, 700), fill=(255, 255, 255), anchor="lm")
        xx += fred(32, 700).getlength(chh) + 4
    ld.rounded_rectangle((cw - 230, 24, cw - 24, 78), 27, fill=(0, 0, 0, 120))
    live.alpha_composite(M.heart3d(34), (cw - 212, 34))
    ld.text((cw - 160, 52), "0 dueños" if t < T["duenos"] else "0 dueños", font=fred(26, 700), fill=(255, 255, 255), anchor="lm")
    live.putalpha(Image.fromarray(np.minimum(np.asarray(live.split()[3]), np.asarray(rmask(cw, ch, 44))).astype(np.uint8)))
    if k != 1:
        live = live.resize((int(cw * k), int(ch * k)), Image.LANCZOS)
    sp, o = M.shadowed(live, blur=14, off=(0, 10), op=70)
    fr.alpha_composite(sp, (500 - live.width // 2 + 0 - o + 20 - 20 + (0), 760 - live.height // 2 - o))
    # chat bubbles
    cur_s = None
    for sidx, s in enumerate(SENT):
        if t >= WORDS[s[0]]["inicio"] - 0.5:
            cur_s = sidx
    if cur_s is not None:
        s = SENT[cur_s]
        st = WORDS[s[0]]["inicio"]
        shown = [WORDS[j]["p"] for j in s if WORDS[j]["inicio"] <= t + 0.02]
        if shown:
            shown[0] = shown[0][0].upper() + shown[0][1:]
        bottom = 1440
        if shown:
            b = bubble(shown, t)
            e = eb((t - st) / 0.3) if t - st < 0.3 else 1
            if e != 1:
                b = b.resize((max(1, int(b.width * e)), max(1, int(b.height * e))), Image.LANCZOS)
            fr.alpha_composite(b, (60, bottom - b.height))
            top = bottom - b.height
        else:
            b = bubble([], t, typing=True)
            fr.alpha_composite(b, (60, bottom - b.height))
            top = bottom - b.height
        if cur_s > 0:
            pw = [WORDS[j]["p"] for j in SENT[cur_s - 1]]
            pw[0] = pw[0][0].upper() + pw[0][1:]
            pb = bubble(pw, t, alpha=120)
            if top - 14 - pb.height > 1215:
                fr.alpha_composite(pb, (60, top - 14 - pb.height))
    return fr.convert("RGB")


# ============ EDICIÓN 3: CÓMIC ============
CP = [(255, 214, 60), (90, 200, 240), (255, 128, 176), (255, 170, 60), (160, 120, 236), (110, 222, 170), (255, 214, 60), (60, 70, 160)]
SFXW = ["¡HOLA!", "¡PLOP!", "¿¿¿???", "¡DUEÑO!", "¡UY!", "¡VOTA!", "¡NOMBRE!", "ZZZ"]


@lru_cache(None)
def comic_bg(i):
    col = CP[i]
    im = Image.new("RGBA", (W, H), col + (255,))
    d = ImageDraw.Draw(im)
    dk = tuple(int(v * 0.86) for v in col)
    for yy in range(0, H + 40, 34):
        for xx in range(-20 + (yy // 34 % 2) * 17, W + 40, 34):
            r = 3 + 9 * (yy / H)
            d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=dk)
    return im


def burst(txt, ts):
    S = 360
    b = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(b)
    pts = []
    for k in range(24):
        r = 170 if k % 2 == 0 else 112
        a = k / 24 * math.tau
        pts.append((S / 2 + r * math.cos(a), S / 2 + r * math.sin(a)))
    d.polygon(pts, fill=(255, 255, 255), outline=(0, 0, 0), width=8)
    f = lilita(64)
    bb = f.getbbox(txt)
    sc = min(1, 250 / (bb[2] - bb[0]))
    f = lilita(int(64 * sc))
    d.text((S / 2 + 4, S / 2 + 5), txt, font=f, fill=(0, 0, 0), anchor="mm")
    d.text((S / 2, S / 2), txt, font=f, fill=(235, 40, 70), anchor="mm")
    return b.rotate(-12, resample=Image.BICUBIC)


def comic(t):
    i = scene_of(t)
    ts = t - BND[i]
    fr = comic_bg(i).copy()
    # título banner
    ban = Image.new("RGBA", (820, 150), (0, 0, 0, 0))
    bd = ImageDraw.Draw(ban)
    bd.polygon([(20, 30), (800, 10), (790, 130), (30, 140)], fill=(0, 0, 0))
    bd.polygon([(10, 20), (790, 0), (780, 120), (20, 130)], fill=(255, 255, 255), outline=(0, 0, 0), width=7)
    bd.text((400, 66), "¡TÚ DECIDES SU VIDA!", font=lilita(70), fill=(235, 40, 70), anchor="mm", stroke_width=0)
    fr.alpha_composite(ban.rotate(1.5, resample=Image.BICUBIC, expand=True), (130, 170))
    # panel
    pw, ph = 840, 900
    pic = content(i, t, pw - 28, ph - 28)
    pan = Image.new("RGBA", (pw, ph), (0, 0, 0, 255))
    pan.paste(pic, (14, 14), rmask(pw - 28, ph - 28, 22))
    m = rmask(pw, ph, 34)
    pan.putalpha(m)
    ang = -2.2 if i % 2 == 0 else 2.2
    slam = 1 + 0.4 * max(0, 1 - ts / 0.25) ** 2
    shk = math.sin(ts * 90) * 14 * max(0, 1 - ts / 0.3)
    sh = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 255), (0, 0), m)
    big = Image.new("RGBA", (pw + 40, ph + 40), (0, 0, 0, 0))
    big.alpha_composite(sh, (34, 36))
    big.alpha_composite(pan, (20, 20))
    big = big.rotate(ang, resample=Image.BICUBIC, expand=True)
    if slam != 1:
        big = big.resize((int(big.width * slam), int(big.height * slam)), Image.LANCZOS)
    fr.alpha_composite(big, (int(540 + shk - big.width / 2), int(830 - big.height / 2)))
    # caption
    g, act, toks = cur_group(t)
    if g:
        f, wd, tot = fit_line(lambda s: lilita(s), 66, [x.upper() for x in toks], 22, 800)
        cap = Image.new("RGBA", (W, 220), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cap)
        bx0, bx1 = (W - tot) / 2 - 36, (W + tot) / 2 + 36
        cd.rounded_rectangle([bx0 + 10, 56, bx1 + 10, 176], 14, fill=(0, 0, 0))
        cd.rounded_rectangle([bx0, 46, bx1, 166], 14, fill=(255, 240, 120), outline=(0, 0, 0), width=7)
        x = (W - tot) / 2
        for j, (tk, wj) in enumerate(zip([x_.upper() for x_ in toks], wd)):
            on = j == act
            cd.text((x, 108), tk, font=f, fill=(235, 40, 70) if on else (20, 20, 30), anchor="lm", stroke_width=2 if on else 0, stroke_fill=(255, 255, 255))
            x += wj + 22
        cap = cap.rotate(-1.5, resample=Image.BICUBIC)
        fr.alpha_composite(cap, (0, 1290))
    # burst
    if ts < 1.0:
        b = burst(SFXW[i], ts)
        k = eb(ts / 0.25) * (1 - max(0, ts - 0.7) / 0.3)
        if k > 0.02:
            b = b.resize((max(1, int(b.width * k)), max(1, int(b.height * k))), Image.LANCZOS)
            fr.alpha_composite(b, (200 - b.width // 2, 470 - b.height // 2))
    if ts < 0.08:
        fl = Image.new("RGBA", (W, H), (255, 255, 255, int(160 * (1 - ts / 0.08))))
        fr.alpha_composite(fl)
    return fr.convert("RGB")


if __name__ == "__main__":
    V, out = sys.argv[1], sys.argv[2]
    fn = {"1": book, "2": chat, "3": comic}[V]
    if len(sys.argv) > 3:
        for ts_ in sys.argv[3:]:
            fn(float(ts_)).save(f"/home/claude/vida/e{V}_{ts_}.png")
        sys.exit(0)
    M.make_audio(f"/home/claude/vida/audio_e{V}.m4a")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", f"/home/claude/vida/audio_e{V}.m4a", "-map", "0:v", "-map", "1:a", "-c:a", "copy", "-c:v", "libx264", "-crf", "21",
                          "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)):
        p.stdin.write(fn(k / FPS).tobytes())
    p.stdin.close()
    sys.exit(p.wait())
