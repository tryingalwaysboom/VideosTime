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


# ================= EP2 v3: habitacion fija que crece =================
_subs0 = subs
@lru_cache(None)
def vignette():
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((X - W / 2) / (W * .75)) ** 2 + ((Y - H / 2) / (H * .72)) ** 2)
    a = np.clip((r - .55) * .4, 0, .16)
    arr = np.zeros((H, W, 4), np.uint8)
    arr[..., 0], arr[..., 1], arr[..., 2] = 120, 100, 170
    arr[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(arr)
def subs(fr, t):
    tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _subs0(tmp, t)
    fr.alpha_composite(tmp.crop((0, 0, W, H - 100)), (0, 100))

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


def scene_base(t):
    # 1. Es una niña
    if t < T["vos1"] - 0.05:
        flip = t >= T["nina"] + 0.15
        fr = compose(t, "happy", "up", "NIÑA" if flip else "¿???", 540, 0.7, sway(t, 4, 2.6), abs(math.sin(t * 5)) * 22, 0.0, 1.4, light="pink", la=min(1, t * 2), hl=1.0 if flip else 0.0, sign_col=(220, 60, 120) if flip else (120, 76, 56))
        p, _ = card_ni("nina", t, 0.0, 1.0)
        place(fr, p, 540, 720, (0.55 + 0.45 * eb(t / 0.4)) * (1 + 0.04 * math.sin(t * 7)), rot=sway(t, 2, 3))
        hearts_float(fr, t, 0.2, 9, 31, 2.2, 540, 1200, 330)
        confetti(fr, t, 0.15, 1.5, 50, 5)
        return fr
    # 2. lo habeis decidido ... nombre
    if t < T["encontre"] - 0.1:
        if t < T["nombre1"] - 0.1:
            fr = compose(t, "smile", "clap", "NIÑA", 540, 0.7, sway(t, 3, 2.0), abs(math.sin(t * 6)) * 12, 0, 2.4, sign_col=(220, 60, 120))
            p = glass_panel(760, 140, r=70)
            d = ImageDraw.Draw(p)
            p.alpha_composite(heart3d(96, (255, 120, 170)), (34, 22))
            d.text((150, 70), "Ganó NIÑA", font=fred(64, 700), fill=INK, anchor="lm")
            place(fr, p, 540, 630, pop(t, T["vos1"] - 0.05, 0.4) * (1 + 0.03 * math.sin(t * 6)))
        else:
            sh = math.sin(t * 18) * 5 * math.exp(-(t - T["nombre1"]) * 2)
            fr = compose(t, "worried", "down", "¿???", 540, 0.7, sway(t, 7, 1.6), 0, 0, 1.6, shake=sh)
            im = Image.new("RGBA", (260, 360), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((130, 180), "?", font=fred(280, 700), fill=(255, 214, 120), anchor="mm", stroke_width=12, stroke_fill=(255, 255, 255))
            place(fr, im, 800, 760, pop(t, T["nombre1"], 0.35), rot=sway(t, 8, 3), shadow=False)
        return fr
    # 3. encontre a una bebe en mi puerta
    if t < T["vosotros"] - 0.05:
        fr = compose(t, "sleep", "down", "¿???", light="dark", la=0.6)
        zzz(fr, t)
        return fr
    # 4. padrinos: toda su vida
    if t < T["anoche1"] - 0.1:
        fr = dim(compose(t, "smile", "up", "¿???", 540, 0.7, sway(t, 3, 2.2), 0, 0, 1.8), 0.32, 12)
        p = max(0.0, min(1.0, (t - T["vosotros"]) / (T["dia"] + 0.5 - T["vosotros"])))
        place(fr, life_panel(int(p * 40)), 540, 1240, 0.84 * pop(t, T["vosotros"] - 0.05, 0.4), shadow=True)
        hearts_float(fr, t, T["vosotros"], 8, 12, 2.4, 540, 1100, 320)
        return fr
    # 5. anoche no hubo manera de dormirla / lloraba
    if t < T["cante"] - 0.1:
        cry = t >= T["lloraba"] - 0.1
        sh = math.sin(t * 22) * 4 if cry else 0
        fr = compose(t, "cry" if cry else "worried", "up" if cry else "down", "¿???", 540, 0.7, sway(t, 3, 12) if cry else 0, 0, 0, 3.0 if cry else 1.6, shake=sh, mob=2.4, light="dark", la=.7)
        if not cry:
            for i, (x, y, r) in enumerate([(340, 760, -16), (740, 740, 14)]):
                im = Image.new("RGBA", (150, 240), (0, 0, 0, 0))
                ImageDraw.Draw(im).text((75, 120), "!" if i else "?", font=fred(150, 700), fill=(255, 150, 175), anchor="mm", stroke_width=8, stroke_fill=(255, 255, 255))
                place(fr, im, x, y, pop(t, T["anoche1"] + 0.3 + i * .15, .3), rot=r, shadow=False)
        else:
            tears(fr, t, T["lloraba"], 897 + 17 * 0.7, 0.64)
            for i, (x, y, r) in enumerate([(340, 740, -12), (740, 720, 10), (540, 640, 0)]):
                place(fr, stk("¡Buaaa!", 64, (170, 205, 255)), x, y + math.sin(t * 9 + i) * 6, pop(t, T["lloraba"] + i * 0.35, 0.3), rot=r + math.sin(t * 8 + i) * 4)
        return fr
    # 6. le cante bajito (luz calida)
    if t < T["cayo"] - 0.1:
        rk = math.sin((t - T["cante"]) * 2.6) * 5
        fr = compose(t, "open", "hug", "¿???", 540 + rk * 4, 0.7, rk, 0, 0, 1.2, light="warm")
        notes_float(fr, t, T["cante"], 8, 3, 540, 1300, 300)
        return fr
    # 7. se callo
    if t < T["miro"] - 0.1:
        fr = compose(t, "sleep", "hug", "¿???", light="warm", la=.8)
        zzz(fr, t)
        place(fr, stk("Shhh…", 60, (255, 240, 210)), 540, 660, pop(t, T["cayo"], 0.35), rot=-3)
        return fr
    # 8. me miro fijamente
    if t < T["rio"] - 0.1:
        fr = compose(t, "sparkle", "hug", "¿???", light="moon")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(ov)
        rnd = np.random.RandomState(8)
        for i in range(14):
            x = 540 + rnd.uniform(-260, 260); y = 900 + rnd.uniform(-220, 200)
            tw = 0.5 + 0.5 * math.sin(t * 5 + i)
            dd.ellipse((x - 7 * tw, y - 7 * tw, x + 7 * tw, y + 7 * tw), fill=(255, 245, 210, int(200 * tw)))
        fr.alpha_composite(ov)
        return fr
    # 9. se rio. por primera vez
    if t < T["ahi"] - 0.1:
        sh = math.sin(t * 28) * 5 * math.exp(-(t - T["rio"]) * 0.7)
        fr = compose(t, "happy", "up", "¿???", 540, 0.7 * (0.92 + 0.08 * eb((t - T["rio"] + .1) / 0.3)), sh, abs(math.sin(t * 9)) * 22, 0, 2.2, light="pink", la=.8)
        hearts_float(fr, t, T["rio"], 12, 3, 2.2, 540, 1000, 330)
        place(fr, stk("¡Su primera risa!", 60, (255, 212, 80)), 540, 660, pop(t, T["primera"] - 0.05, 0.4) * (1 + 0.03 * math.sin(t * 7)), rot=-4)
        confetti(fr, t, T["rio"], 1.4, 40, 9)
        return fr
    # 10. llevo dos dias llamandola bebe
    if t < T["reconoce"] - 0.1:
        lab = "BEBÉ" if t >= T["llamando"] - 0.05 else "¿???"
        sh = math.sin(t * 16) * 4 * math.exp(-(t - T["llamando"]) * 3) if t >= T["llamando"] else 0
        return compose(t, "smile", "wave", lab, 540, 0.7, sway(t, 3, 2.0), 0, 0, 1.8, shake=sh)
    # 11. reconoce mi voz, pero no tiene nombre
    if t < T["tengo"] - 0.1:
        fr = compose(t, "wow", "hug", "¿???", 540, 0.7, sway(t, 6, 1.6), 0, 0, 1.6)
        rings(fr, t, T["reconoce"], 540, 900)
        if t >= T["nombre2"] - 0.1:
            fr = compose(t, "worried", "hug", "SIN NOMBRE", 540, 0.7, sway(t, 6, 1.6), 0, 0, 1.6, sign_col=(70, 90, 170))
            rings(fr, t, T["reconoce"], 540, 900)
        return fr
    # 12. Luna / Alma
    if t < T["raro"] - 0.1:
        pose = "up" if (T["luna1"] <= t < T["luna1"] + 1.2 or T["alma1"] <= t < T["alma1"] + 1.2) else "wave"
        fr = dim(compose(t, "smile", pose, "¿???", 540, 0.7, sway(t, 4, 2.6), 0, 0, 2.0), 0.22, 9)
        tint = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        td = ImageDraw.Draw(tint)
        td.rectangle((0, 0, 540, H), fill=(40, 50, 170, 46)); td.rectangle((540, 0, W, H), fill=(255, 120, 170, 46))
        fr.alpha_composite(tint)
        for kind, t0, cx in (("luna", T["luna1"] - 0.1, 290), ("alma", T["alma1"] - 0.1, 790)):
            if t >= t0:
                p, k = name_card(kind, t, t0, 1.0 if t >= t0 + 0.4 else 0.0)
                place(fr, p, cx, 1140, k, rot=sway(t, 2.5, 3.0, cx))
        return fr
    # 13. lo raro: mira la ventana / sonrie
    if t < T["anoche2"] - 0.1:
        if T["luna2"] <= t < T["alma2"]:
            u = eo((t - T["luna2"]) / 0.5)
            fr = compose(t, "open", "down", "¿???", 540 - 40 * u, 0.7, -9 * u, 0, 0, 1.6, light="moon", la=1.0)
        elif t >= T["alma2"]:
            u = eo((t - T["alma2"]) / 0.5)
            fr = compose(t, "happy", "wave", "¿???", 500 + 40 * u, 0.7, -9 * (1 - u) + 4 * u, abs(math.sin(t * 6)) * 10, 0, 2.0, light="pink", la=.8)
        else:
            fr = compose(t, "worried", "down", "¿???", light="moon", la=.5)
        if T["luna2"] <= t < T["alma2"]:
            chip(fr, "Luna: mira la ventana", 640, t, T["luna2"] - 0.05, size=50)
        elif T["alma2"] <= t < T["signif"]:
            chip(fr, "Alma: sonríe", 640, t, T["alma2"] - 0.05, size=54)
            hearts_float(fr, t, T["alma2"], 6, 17, 2.2, 540, 1000, 220)
        elif t >= T["signif"]:
            im = Image.new("RGBA", (260, 360), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((130, 180), "?", font=fred(300, 700), fill=(255, 214, 120), anchor="mm", stroke_width=12, stroke_fill=(255, 255, 255))
            place(fr, im, 540, 700, pop(t, T["signif"] - 0.1, 0.35), rot=sway(t, 6, 3), shadow=False)
        return fr
    # 14. tierno: apreté su mantita
    if t < T["este"] - 0.1:
        fr = compose(t, "sleep", "hug", "¿???", 540, 0.7 + 0.05 * min(1, max(0, (t - T["pierde"]) / 4)), 0, 0, 0, 1.0, light="warm", la=.9, mob=0.5)
        hearts_float(fr, t, T["anoche2"] + 0.5, 10, 14, 3.0, 540, 1150, 330)
        if t >= T["pecho"] - 0.1:
            beat = 1 + 0.08 * max(0, math.sin((t - T["pecho"]) * 7)) ** 3
            place(fr, heart3d(230, (255, 120, 170)), 540, 700, pop(t, T["pecho"] - 0.1, 0.45) * beat, shadow=False)
        return fr
    # 15. este nombre lo llevaras siempre
    if t < T["tu"] - 0.1:
        pose = "hug" if t >= T["ultimo"] - 0.1 else ("clap" if t >= T["boda"] - 0.1 else "wave")
        fr = dim(compose(t, "smile", pose, "¿???", 540, 0.7, sway(t, 3, 2.2), 0, 0, 2.0), 0.3, 10)
        chip(fr, "En el colegio", 1120, t, T["colegio"] - 0.1, size=58)
        chip(fr, "El día de su boda", 1290, t, T["boda"] - 0.1, size=58)
        chip(fr, "Hasta su último día", 1460, t, T["ultimo"] - 0.1, size=58)
        confetti(fr, t, T["boda"], 1.3, 36, 12)
        return fr
    # 16. final
    fr = dim(compose(t, "happy", "up", "¿???", 540, 0.7, sway(t, 4, 2.4), abs(math.sin(t * 5)) * 10, 0, 2.0), 0.22, 9)
    tint = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(tint)
    td.rectangle((0, 0, 540, H), fill=(40, 50, 170, 46)); td.rectangle((540, 0, W, H), fill=(255, 120, 170, 46))
    fr.alpha_composite(tint)
    for kind, t0, cx, tt in (("luna", T["decides"] - 0.1, 290, T["luna3"]), ("alma", T["decides"] + 0.1, 790, T["alma3"])):
        hi = 1.0 if t >= tt else 0.0
        p, k = name_card(kind, t, t0, hi)
        place(fr, p, cx, 1140, k * (1.06 if hi else 1.0), rot=sway(t, 2.5, 3.0, cx))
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


def build_shots():
    B = [0.0] + bounds() + [DUR]
    PAT = [(1.0, 1.35, (.5, .5), (.5, .47)), (1.5, 1.15, (.42, .47), (.5, .47)), (1.1, 1.6, (.5, .5), (.5, .45)), (1.45, 1.1, (.58, .46), (.5, .5)), (1.2, 1.5, (.5, .47), (.46, .47))]
    SAFE = [(T["vosotros"] - 0.05, T["anoche1"] - 0.1, 1.02), (T["tengo"] - 0.1, T["raro"] - 0.1, 1.06), (T["tu"] - 0.1, DUR, 1.06),
            (T["este"] - 0.1, T["tu"] - 0.1, 1.04), (T["encontre"] - 0.1, T["vosotros"] - 0.05, 1.3), (T["raro"] - 0.1, T["luna2"], 1.3)]
    out, i = [], 0
    for a, b in zip(B[:-1], B[1:]):
        n = max(1, int(math.ceil((b - a) / 2.0)))
        for j in range(n):
            s0 = a + (b - a) * j / n
            s1 = a + (b - a) * (j + 1) / n
            z0, z1, c0, c1 = PAT[i % len(PAT)]
            i += 1
            if T["miro"] - 0.1 <= s0 < T["rio"] - 0.1:
                z0, z1, c0, c1 = 1.5, 1.95, (.5, .46), (.5, .46)
            elif T["luna2"] <= s0 < T["alma2"]:
                z0, z1, c0, c1 = 1.0, 1.5, (.5, .5), (.32, .46)
            elif T["alma2"] <= s0 < T["anoche2"] - 0.1:
                z0, z1, c0, c1 = 1.45, 1.2, (.45, .47), (.5, .47)
            else:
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
    items = [("DÍA", "1"), ("EDAD", AGE_LABEL), ("PADRINOS", "4")]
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
    txt = "Bebé sin nombre" if t < T["luna1"] - 0.1 else "¿Luna o Alma? Tú decides"
    if T["luna1"] - 0.1 <= t < T["raro"] - 0.1 or t >= T["tu"] - 0.1 or t >= T["raro"] - 0.1:
        txt = "¿Luna o Alma? Tú decides"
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

    def noise(dur, f0, f1, swell=2):
        rng = np.random.RandomState(1)
        nz = rng.randn(int(dur * sr)).astype(np.float32)
        x = np.arange(len(nz)) / sr
        env = np.sin(np.pi * x / dur) ** swell
        out = np.zeros_like(nz)
        y = 0.0
        for i in range(len(nz)):
            fc = f0 + (f1 - f0) * x[i] / dur
            a = 1 - math.exp(-2 * math.pi * fc / sr)
            y += a * (nz[i] - y)
            out[i] = y
        return (out * env * 3).astype(np.float32)

    for k in ["nina", "vos1", "vosotros", "colegio", "boda", "ultimo", "luna1", "alma1", "decides", "coment"]:
        add(T[k] - 0.05, tone(520, 940, 0.13, 22), 0.45)
    for k in ["nina", "rio", "primera", "alma2"]:
        for i, f in enumerate((1318, 1568, 1976, 2637)):
            add(T[k] + i * 0.06, tone(f, f, 0.4, 9), 0.22)
    for k in ["nombre1", "nombre2", "llamando"]:
        add(T[k], tone(1046, 1046, 0.6, 6), 0.25)
    for j in range(3):
        add(T["lloraba"] + 0.1 + j * 0.55, tone(540, 430, 0.45, 2.2, vib=3.0), 0.16)
    for j in range(6):
        add(T["rio"] + 0.05 + j * 0.1, tone(760 + 70 * j, 820 + 70 * j, 0.07, 12), 0.22)
    for k in ("miro", "pecho"):
        for j in range(3):
            add(T[k] + j * 0.85, tone(75, 45, 0.15, 18), 0.7)
            add(T[k] + j * 0.85 + 0.2, tone(70, 42, 0.13, 18), 0.5)
    add(T["cayo"], noise(0.7, 2500, 4200, 3), 0.18)
    add(T["signif"] - 0.1, tone(520, 190, 0.3, 7), 0.35)
    for j in range(3):
        add(T["reconoce"] + j * 0.55, tone(880, 880, 0.7, 4), 0.15)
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

