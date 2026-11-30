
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
        place(fr, baby_s("worried" if worried else "open", 760), 540 + shake, 1290 + math.sin(t * 2) * 5, 1.0 + (0.05 * eo((t - T["locura"]) / 0.6) if worried else 0), shadow=False)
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
            x = 290 if i == 0 else 740
            t0 = T["s6"] + 0.35 + i * 0.2
            if t < t0:
                continue
            hl = T[key] - 0.1 <= t <= T[key] + 0.7
            big = key == "pizza" and t >= T["entera"] - 0.1
            k = eb((t - t0) / 0.4) * (1.1 if hl else 1.0) * (1.18 if big else 1.0)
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
        place(fr, sticker("SÍGUEME ➜", 56, (255, 212, 80), INK, 46, 22), 540, 700, pop(t, T["s9"] + .05, 0.35) * (1 + 0.04 * math.sin(t * 6)))
        for i, tk in enumerate((T["madre"] - 0.1, T["madre"] + 0.25)):
            if tk <= t < T["quien"]:
                place(fr, sticker("¡TOC!", 64, (255, 255, 255), INK, 44, 20), 540 + (i - .5) * 120, 830 + i * 10, pop(t, tk, 0.2), rot=-6 + i * 12)
        if t >= T["maleta"] - 0.1:
            u = eo((t - T["maleta"] + 0.1) / 0.35)
            place(fr, suitcase(190), 840 + (1 - u) * 260, 1000, 1.0, rot=(1 - u) * 20)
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
