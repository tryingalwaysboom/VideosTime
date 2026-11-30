import sys, math, subprocess
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
DUR = 37.0
FD = "/home/claude/fonts/"
DARK = (43, 27, 61)
YEL = (255, 210, 63)
PINK = (255, 93, 143)
BLUE = (77, 163, 255)
WALL = (255, 232, 214)
DOT = (255, 217, 191)


@lru_cache(None)
def lil(size):
    return ImageFont.truetype(FD + "LilitaOne-Regular.ttf", size)


@lru_cache(None)
def fred(size):
    f = ImageFont.truetype(FD + "Fredoka", size)
    try:
        f.set_variation_by_axes([700, 100])
    except Exception:
        pass
    return f


def ease_back(x):
    x = max(0.0, min(1.0, x))
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def heart(d, cx, cy, s, fill):
    r = s * 0.28
    d.ellipse([cx - s * 0.5, cy - s * 0.42, cx - s * 0.5 + 2 * r, cy - s * 0.42 + 2 * r], fill=fill)
    d.ellipse([cx + s * 0.5 - 2 * r, cy - s * 0.42, cx + s * 0.5, cy - s * 0.42 + 2 * r], fill=fill)
    d.polygon([(cx - s * 0.5 + 2, cy - s * 0.1), (cx + s * 0.5 - 2, cy - s * 0.1), (cx, cy + s * 0.45)], fill=fill)


# ---------- text lines ----------
@lru_cache(None)
def render_line(segs, size=104):
    f = lil(size)
    pad_x, pad_y, gap = 22, 10, 22
    parts = []
    for text, style in segs:
        fs = f if style != "s" else lil(int(size * 0.62))
        bb = fs.getbbox(text)
        w, h = bb[2] - bb[0], bb[3] - bb[1]
        parts.append((text, style, fs, bb, w, h))
    total = sum(p[4] + (2 * pad_x if p[1] in "yp" else 0) for p in parts) + gap * (len(parts) - 1)
    hh = int(size * 1.35)
    img = Image.new("RGBA", (total + 40, hh + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = 20
    base = 10 + hh // 2
    for text, style, fs, bb, w, h in parts:
        if style in "yp":
            col = YEL if style == "y" else PINK
            bw = w + 2 * pad_x
            d.rounded_rectangle([x, base - h // 2 - pad_y - 6, x + bw, base + h // 2 + pad_y + 6], 18, fill=col, outline=DARK, width=6)
            tc = DARK if style == "y" else (255, 255, 255)
            d.text((x + pad_x - bb[0], base - h // 2 - bb[1]), text, font=fs, fill=tc)
            x += bw + gap
        else:
            d.text((x - bb[0], base - h // 2 - bb[1]), text, font=fs, fill=(255, 255, 255), stroke_width=9, stroke_fill=DARK)
            x += w + gap
    return img


def paste_line(frame, segs, cx, cy, t, t0, size=104, maxw=880):
    if t < t0:
        return
    img = render_line(segs, size)
    sc = 1.0
    if img.width > maxw + 40:
        sc = (maxw + 40) / img.width
    k = ease_back((t - t0) / 0.28) * sc
    if k <= 0.01:
        return
    im = img.resize((max(1, int(img.width * k)), max(1, int(img.height * k))), Image.BILINEAR) if abs(k - 1) > 0.001 else img
    frame.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


# ---------- baby ----------
M = 1200


@lru_cache(None)
def baby_master(mood):
    S = 2
    im = Image.new("RGBA", (M * S // 2 * 2, M * S // 2 * 2), (0, 0, 0, 0))
    im = Image.new("RGBA", (M * S, M * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = M * S / 100.0
    o = int(1.3 * u)
    skin, blank, blank2 = (247, 203, 170), (255, 222, 120), (255, 196, 70)
    # blanket body
    d.ellipse([18 * u, 52 * u, 82 * u, 104 * u], fill=blank, outline=DARK, width=o)
    for i in range(3):
        y = 70 * u + i * 9 * u
        d.arc([22 * u, y - 6 * u, 78 * u, y + 6 * u], 10, 170, fill=blank2, width=int(2.2 * u))
    # little hands
    d.ellipse([30 * u, 60 * u, 40 * u, 69 * u], fill=skin, outline=DARK, width=o)
    d.ellipse([60 * u, 60 * u, 70 * u, 69 * u], fill=skin, outline=DARK, width=o)
    # ears
    d.ellipse([17 * u, 33 * u, 27 * u, 45 * u], fill=skin, outline=DARK, width=o)
    d.ellipse([73 * u, 33 * u, 83 * u, 45 * u], fill=skin, outline=DARK, width=o)
    # head
    d.ellipse([22 * u, 10 * u, 78 * u, 64 * u], fill=skin, outline=DARK, width=o)
    # hair curl
    d.arc([44 * u, 4 * u, 58 * u, 18 * u], 160, 400, fill=DARK, width=int(1.8 * u))
    d.arc([47 * u, 9 * u, 55 * u, 17 * u], 200, 360, fill=DARK, width=int(1.6 * u))
    # cheeks
    d.ellipse([27 * u, 42 * u, 37 * u, 49 * u], fill=(255, 150, 160))
    d.ellipse([63 * u, 42 * u, 73 * u, 49 * u], fill=(255, 150, 160))
    ey = 36 * u
    if mood in ("open", "happy", "worried"):
        for ex in (39 * u, 61 * u):
            d.ellipse([ex - 5.5 * u, ey - 6.5 * u, ex + 5.5 * u, ey + 6.5 * u], fill=DARK)
            d.ellipse([ex - 3.2 * u, ey - 5 * u, ex + 0.2 * u, ey - 1.4 * u], fill=(255, 255, 255))
            d.ellipse([ex + 1.2 * u, ey + 1.5 * u, ex + 3 * u, ey + 3.3 * u], fill=(255, 255, 255))
    else:
        for ex in (39 * u, 61 * u):
            d.arc([ex - 5 * u, ey - 4 * u, ex + 5 * u, ey + 4 * u], 10, 170, fill=DARK, width=int(1.6 * u))
    if mood == "worried":
        d.line([33 * u, 27.5 * u, 43 * u, 24 * u], fill=DARK, width=int(1.5 * u))
        d.line([67 * u, 27.5 * u, 57 * u, 24 * u], fill=DARK, width=int(1.5 * u))
        d.ellipse([75 * u, 22 * u, 81 * u, 30 * u], fill=(120, 190, 255), outline=DARK, width=int(0.8 * u))
        d.polygon([(76 * u, 24 * u), (80 * u, 24 * u), (78 * u, 18 * u)], fill=(120, 190, 255))
        d.arc([45 * u, 50 * u, 55 * u, 56 * u], 200, 340, fill=DARK, width=int(1.4 * u))
    elif mood == "happy":
        d.chord([43 * u, 45 * u, 57 * u, 56 * u], 0, 180, fill=(200, 70, 90), outline=DARK, width=int(1.2 * u))
    elif mood == "sleep":
        d.ellipse([48 * u, 49 * u, 52 * u, 53 * u], fill=(200, 110, 120))
    else:
        d.arc([46 * u, 46 * u, 54 * u, 53 * u], 20, 160, fill=DARK, width=int(1.4 * u))
    return im.resize((M, M), Image.LANCZOS)


@lru_cache(maxsize=64)
def baby_sized(mood, w):
    return baby_master(mood).resize((w, w), Image.LANCZOS)


def paste_baby(frame, mood, cx, cy, w, k=1.0):
    w2 = int(w * k) // 4 * 4
    if w2 < 8:
        return
    b = baby_sized(mood, w2)
    frame.alpha_composite(b, (int(cx - w2 / 2), int(cy - w2 / 2)))


# ---------- backgrounds ----------
@lru_cache(None)
def bg_room(with_basket=True):
    im = Image.new("RGBA", (W, H), WALL + (255,))
    d = ImageDraw.Draw(im)
    for yy in range(380, 1380, 110):
        for xx in range(40 + (yy // 110 % 2) * 55, W, 110):
            d.ellipse([xx - 9, yy - 9, xx + 9, yy + 9], fill=DOT)
    # window
    d.rounded_rectangle([50, 880, 250, 1100], 24, fill=(158, 216, 245), outline=(255, 255, 255), width=16)
    d.ellipse([170, 910, 230, 970], fill=(255, 214, 90))
    d.ellipse([70, 1010, 150, 1050], fill=(255, 255, 255))
    d.ellipse([105, 990, 175, 1040], fill=(255, 255, 255))
    d.line([150, 888, 150, 1092], fill=(255, 255, 255), width=10)
    # shelf + toys
    d.rounded_rectangle([840, 1000, 1040, 1022], 8, fill=(201, 139, 94))
    d.rounded_rectangle([860, 912, 930, 1000], 10, fill=(127, 119, 221), outline=DARK, width=5)
    d.text((878, 922), "A", font=lil(60), fill=(255, 255, 255))
    d.ellipse([950, 930, 1020, 1000], fill=(29, 158, 117), outline=DARK, width=5)
    # floor
    d.rectangle([0, 1380, W, H], fill=(201, 139, 94))
    for x in range(0, W, 180):
        d.line([x, 1380, x, H], fill=(178, 118, 78), width=5)
    d.line([0, 1380, W, 1380], fill=(160, 104, 66), width=8)
    d.ellipse([170, 1330, 910, 1480], fill=(143, 211, 193), outline=(110, 185, 165), width=8)
    return im


@lru_cache(None)
def basket_back():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([250, 1080, 830, 1200], fill=(245, 245, 250), outline=DARK, width=7)
    return im


@lru_cache(None)
def basket_front():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.chord([250, 960, 830, 1420], 0, 180, fill=(255, 255, 255), outline=DARK, width=7)
    d.rectangle([258, 1186, 822, 1192], fill=(255, 255, 255))
    for x in range(310, 800, 60):
        d.line([x, 1200, x, 1390], fill=(225, 225, 235), width=6)
    d.arc([250, 1150, 830, 1250], 0, 180, fill=(255, 160, 190), width=12)
    d.rectangle([380, 1400, 400, 1440], fill=DARK)
    d.rectangle([680, 1400, 700, 1440], fill=DARK)
    return im


@lru_cache(None)
def bg_plain(col):
    im = Image.new("RGBA", (W, H), col + (255,))
    d = ImageDraw.Draw(im)
    for yy in range(380, H, 110):
        for xx in range(40 + (yy // 110 % 2) * 55, W, 110):
            d.ellipse([xx - 9, yy - 9, xx + 9, yy + 9], fill=DOT if col == WALL else tuple(min(255, c + 18) for c in col))
    return im


@lru_cache(None)
def bg_split():
    im = Image.new("RGBA", (W, H), BLUE + (255,))
    d = ImageDraw.Draw(im)
    d.rectangle([W // 2, 0, W, H], fill=(255, 126, 182))
    d.rectangle([0, 1380, W, H], fill=(201, 139, 94))
    d.line([0, 1380, W, 1380], fill=(160, 104, 66), width=8)
    return im


# ---------- HUD ----------
def hud(frame, t, pulse_owner=False):
    d = ImageDraw.Draw(frame)
    labels = [("EDAD", "0 días"), ("DUEÑOS", "0"), ("DINERO", "???"), ("FELICIDAD", "???")]
    x0, y0, bw, bh, gap = 80, 222, 218, 112, 16
    for i, (lab, val) in enumerate(labels):
        k = 1.0
        if pulse_owner and i == 1:
            k = 1 + 0.09 * abs(math.sin(t * 5))
        x = x0 + i * (bw + gap)
        cx, cy = x + bw / 2, y0 + bh / 2
        w2, h2 = bw * k / 2, bh * k / 2
        fill = (255, 255, 255) if not (pulse_owner and i == 1) else YEL
        d.rounded_rectangle([cx - w2, cy - h2, cx + w2, cy + h2], 20, fill=fill, outline=DARK, width=5)
        f = fred(24)
        bb = f.getbbox(lab)
        d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], cy - h2 + 12), lab, font=f, fill=(120, 110, 140))
        fv = lil(44)
        bb = fv.getbbox(val)
        vw = bb[2] - bb[0]
        if i == 1:
            heart(d, cx - vw / 2 - 18, cy + 22, 34, (230, 60, 90))
            d.text((cx - vw / 2 + 12 - bb[0], cy + 22 - (bb[3] - bb[1]) / 2 - bb[1]), val, font=fv, fill=DARK)
        else:
            d.text((cx - vw / 2 - bb[0], cy + 22 - (bb[3] - bb[1]) / 2 - bb[1]), val, font=fv, fill=DARK)


def pill(frame, text, cy, t, t0, fill=(255, 255, 255), tc=DARK, size=50):
    if t < t0:
        return
    k = ease_back((t - t0) / 0.3)
    f = fred(size)
    bb = f.getbbox(text)
    w, h = bb[2] - bb[0] + 70, bb[3] - bb[1] + 44
    im = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, w + 6, h + 6], h // 2, fill=fill, outline=DARK, width=6)
    d.text((6 + 35 - bb[0], 6 + 22 - bb[1]), text, font=f, fill=tc)
    if k < 0.999:
        im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.BILINEAR)
    frame.alpha_composite(im, (int(W / 2 - im.width / 2), int(cy - im.height / 2)))


def sparkle(d, cx, cy, r, col):
    d.polygon([(cx, cy - r), (cx + r * 0.25, cy - r * 0.25), (cx + r, cy), (cx + r * 0.25, cy + r * 0.25),
               (cx, cy + r), (cx - r * 0.25, cy + r * 0.25), (cx - r, cy), (cx - r * 0.25, cy - r * 0.25)], fill=col, outline=DARK)


def room_baby(fr, t, mood, k=1.0):
    fr.alpha_composite(basket_back())
    bob = math.sin(t * 2.2) * 6
    paste_baby(fr, mood, W / 2, 940 + bob, 520, k)
    fr.alpha_composite(basket_front())


def tile(fr, x, y, w, h, label, t, t0, unlocked=False):
    if t < t0:
        return
    k = ease_back((t - t0) / 0.3)
    im = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, w + 6, h + 6], 26, fill=YEL if unlocked else (236, 230, 245), outline=DARK, width=6)
    lx, ly = w / 2 + 6, 80
    col = DARK if unlocked else (150, 140, 170)
    d.rounded_rectangle([lx - 34, ly - 6, lx + 34, ly + 46], 10, fill=col)
    if unlocked:
        d.arc([lx - 22, ly - 52, lx + 22, ly + 4], 180, 300, fill=col, width=11)
    else:
        d.arc([lx - 22, ly - 40, lx + 22, ly + 16], 180, 360, fill=col, width=11)
    f = lil(54)
    bb = f.getbbox(label)
    d.text((w / 2 + 6 - (bb[2] - bb[0]) / 2 - bb[0], h - 60), label, font=f, fill=DARK if unlocked else (130, 120, 150))
    if k < 0.999:
        im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.BILINEAR)
    fr.alpha_composite(im, (int(x + w / 2 - im.width / 2), int(y + h / 2 - im.height / 2)))


def frame_at(t):
    if t < 4.0:
        fr = bg_room().copy()
        d = ImageDraw.Draw(fr)
        fr.alpha_composite(basket_back())
        fr.alpha_composite(basket_front())
        if t > 2.6:
            for i, (sx, sy) in enumerate([(540, 1010), (430, 960), (650, 950), (540, 900)]):
                r = 30 * ease_back((t - 2.6 - i * 0.15) / 0.3) * (1 + 0.15 * math.sin(t * 9 + i))
                if r > 1:
                    sparkle(d, sx, sy, r, YEL)
        paste_line(fr, (("¿Y SI ENTRE TODOS", "w"),), 540, 470, t, 0.15)
        paste_line(fr, (("CREAMOS UNA", "w"),), 540, 600, t, 0.8)
        paste_line(fr, (("VIDA?", "y"),), 540, 740, t, 1.5, size=120)
        hud(fr, t)
    elif t < 8.0:
        fr = bg_room().copy()
        k = ease_back((t - 4.0) / 0.4)
        mood = "open"
        if 6.2 < t < 6.4:
            mood = "sleep"
        if t > 6.9:
            mood = "happy"
        room_baby(fr, t, mood, k)
        paste_line(fr, (("¡ACABA DE", "w"),), 540, 500, t, 4.35)
        paste_line(fr, (("NACER!", "y"),), 540, 640, t, 4.9, size=120)
        hud(fr, t)
    elif t < 12.5:
        fr = bg_plain(WALL).copy()
        z = 1 + 0.05 * ease_out((t - 8.0) / 4.5)
        mood = "open" if not (10.6 < t < 10.8) else "sleep"
        paste_baby(fr, mood, 540, 1500, 1150 * z)
        paste_line(fr, (("Y VOSOTROS", "w"),), 540, 470, t, 8.1)
        paste_line(fr, (("SOIS SUS", "w"),), 540, 600, t, 8.6)
        paste_line(fr, (("DUEÑOS", "y"),), 540, 745, t, 9.2, size=124)
        hud(fr, t, pulse_owner=t > 9.2)
    elif t < 17.5:
        fr = bg_plain(WALL).copy()
        paste_line(fr, (("DECIDIRÉIS", "w"),), 540, 470, t, 12.6)
        paste_line(fr, (("TODA SU", "w"), ("VIDA", "p")), 540, 610, t, 13.1)
        names = ["NOMBRE", "FAMILIA", "AMOR", "TRABAJO"]
        for i, nm in enumerate(names):
            x = 130 + (i % 2) * 420
            y = 760 + (i // 2) * 300
            unl = t > 15.6 + i * 0.35
            tile(fr, x, y, 380, 260, nm, t, 13.7 + i * 0.25, unlocked=unl)
        paste_baby(fr, "happy", 540, 1440, 300, ease_back((t - 14.8) / 0.35))
        hud(fr, t)
    elif t < 21.5:
        fr = bg_plain(WALL).copy()
        mood = "open" if t < 19.2 else "worried"
        paste_baby(fr, mood, 540, 1500, 1150)
        if t < 19.2:
            paste_line(fr, (("LO QUE GANE,", "w"),), 540, 520, t, 17.6)
            paste_line(fr, (("PASA.", "y"),), 540, 665, t, 18.2, size=120)
        else:
            paste_line(fr, (("AUNQUE SEA", "w"),), 540, 520, t, 19.25)
            paste_line(fr, (("MALA", "p"), ("IDEA.", "p")), 540, 665, t, 19.8, size=120)
        hud(fr, t)
    elif t < 27.0:
        fr = bg_split().copy()
        paste_line(fr, (("PRIMERA", "w"),), 540, 470, t, 21.6)
        paste_line(fr, (("DECISIÓN:", "w"),), 540, 600, t, 22.0)
        for i, (lt, nm, col) in enumerate([("A", "NIÑO", BLUE), ("B", "NIÑA", (255, 126, 182))]):
            t0 = 22.7 + i * 0.35
            if t < t0:
                continue
            k = ease_back((t - t0) / 0.3) * (1 + (0.05 * math.sin(t * 6 + i * 3) if t > 24 else 0))
            im = Image.new("RGBA", (300, 300), (0, 0, 0, 0))
            dd = ImageDraw.Draw(im)
            dd.rounded_rectangle([6, 6, 294, 294], 34, fill=(255, 255, 255), outline=DARK, width=7)
            f = lil(140)
            bb = f.getbbox(lt)
            dd.text((150 - (bb[2] - bb[0]) / 2 - bb[0], 40 - bb[1]), lt, font=f, fill=col, stroke_width=5, stroke_fill=DARK)
            f2 = lil(62)
            bb = f2.getbbox(nm)
            dd.text((150 - (bb[2] - bb[0]) / 2 - bb[0], 205 - bb[1]), nm, font=f2, fill=DARK)
            im = im.resize((max(1, int(300 * k)), max(1, int(300 * k))), Image.BILINEAR)
            cx = 290 if i == 0 else 790
            fr.alpha_composite(im, (int(cx - im.width / 2), int(900 - im.height / 2)))
        paste_baby(fr, "open", 540, 1180, 380)
        d = ImageDraw.Draw(fr)
        if t > 23.4:
            f = lil(130)
            q = "?"
            bb = f.getbbox(q)
            yy = 980 + math.sin(t * 4) * 10
            d.text((540 - (bb[2] - bb[0]) / 2 - bb[0], yy - bb[3]), q, font=f, fill=YEL, stroke_width=8, stroke_fill=DARK)
        pill(fr, "Vota en la encuesta", 1480, t, 23.8, fill=YEL, size=54)
        hud(fr, t)
    elif t < 32.0:
        fr = bg_plain(WALL).copy()
        paste_line(fr, (("Y COMENTA SU", "w"),), 540, 470, t, 27.1)
        paste_line(fr, (("NOMBRE", "y"),), 540, 615, t, 27.6, size=124)
        if t > 28.3:
            k = ease_back((t - 28.3) / 0.3)
            im = Image.new("RGBA", (840, 230), (0, 0, 0, 0))
            dd = ImageDraw.Draw(im)
            dd.rounded_rectangle([6, 6, 834, 224], 34, fill=(255, 255, 255), outline=DARK, width=6)
            dd.ellipse([40, 55, 160, 175], fill=(205, 200, 230), outline=DARK, width=5)
            dd.ellipse([78, 75, 122, 119], fill=(150, 140, 180))
            dd.chord([62, 118, 138, 190], 180, 360, fill=(150, 140, 180))
            full = "Escribe su nombre..."
            n = int(max(0, (t - 28.8)) * 12)
            txt = full[:min(len(full), n)]
            cur = "|" if int(t * 3) % 2 == 0 else ""
            dd.text((190, 90), txt + cur, font=fred(46), fill=(90, 80, 110))
            heart(dd, 790, 118, 40, (230, 60, 90) if t > 30.2 else (200, 195, 215))
            im = im.resize((max(1, int(840 * k)), max(1, int(230 * k))), Image.BILINEAR)
            fr.alpha_composite(im, (int(540 - im.width / 2), int(860 - im.height / 2)))
        paste_line(fr, (("EL DE MÁS", "w"), ("LIKES", "p")), 540, 1080, t, 30.0, size=92)
        paste_line(fr, (("DECIDE", "w"),), 540, 1200, t, 30.4, size=92)
        paste_baby(fr, "happy", 540, 1440, 280, ease_back((t - 30.8) / 0.35))
        hud(fr, t)
    else:
        fr = bg_room().copy()
        room_baby(fr, t, "sleep")
        d = ImageDraw.Draw(fr)
        for i in range(3):
            ph = (t * 0.7 + i / 3) % 1
            f = lil(int(50 + 30 * ph))
            d.text((690 + ph * 80 + i * 10, 880 - ph * 220), "z", font=f, fill=(255, 255, 255), stroke_width=6, stroke_fill=DARK)
        paste_line(fr, (("¡SÍGUEME Y SÉ", "w"),), 540, 500, t, 32.1)
        paste_line(fr, (("SU", "w"), ("DUEÑO!", "y")), 540, 640, t, 32.6, size=116)
        pill(fr, "Mañana: su familia", 1500, t, 33.4)
        hud(fr, t)
    return fr.convert("RGB")


if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for ts in sys.argv[2:]:
            frame_at(float(ts)).save(f"/home/claude/vida/still_{ts}.png")
    else:
        out = sys.argv[2]
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k",
                              "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        for i in range(int(DUR * FPS)):
            p.stdin.write(frame_at(i / FPS).tobytes())
        p.stdin.close()
        sys.exit(p.wait())
