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


def scene_base(t):
    # 1. Es una niña (amanecer + confeti)
    if t < T["vos1"] - 0.05:
        fr = bgv("dawn", t)
        rays(fr, t)
        drift_clouds(fr, t, 4)
        pb2(fr, "happy", "up", 540, 690, 0.95 * (0.94 + 0.06 * eb(t / 0.4)), sway(t, 4, 2.6), t, 1.4, bounce=abs(math.sin(t * 5)) * 26)
        p, _ = card_ni("nina", t, 0.0, 1.0)
        place(fr, p, 540, 1240, (0.55 + 0.45 * eb(t / 0.4)) * (1 + 0.04 * math.sin(t * 7)), rot=sway(t, 2, 3))
        hearts_float(fr, t, 0.0, 9, 31, 2.2, 540, 1200, 330)
        confetti(fr, t, 0.15, 1.5, 50, 5)
        return fr
    # 2. lo habeis decidido... tiene que tener nombre (dia azul)
    if t < T["encontre"] - 0.1:
        fr = bgv("day", t)
        drift_clouds(fr, t, 5)
        if t < T["nombre1"] - 0.1:
            pb2(fr, "happy", "clap", 540, 1040, 0.85, sway(t, 3, 2.0), t, 2.4, bounce=abs(math.sin(t * 6)) * 14)
            p = glass_panel(760, 140, r=70)
            d = ImageDraw.Draw(p)
            p.alpha_composite(heart3d(96, (255, 120, 170)), (34, 22))
            d.text((150, 70), "Ganó NIÑA", font=fred(64, 700), fill=INK, anchor="lm")
            place(fr, p, 540, 640, pop(t, T["vos1"] - 0.05, 0.4) * (1 + 0.03 * math.sin(t * 6)))
        else:
            pb2(fr, "open", "down", 540, 1040, 0.85, sway(t, 9, 1.6), t)
            hang(fr, tag_sprite("Sin nombre", BLUE), 540, 330, sway(t - T["nombre1"], 10, 3.2) * math.exp(-(t - T["nombre1"]) * 0.4))
        return fr
    # 3. encontre a una bebe en mi puerta (portal de noche)
    if t < T["vosotros"] - 0.05:
        fr = door_night(t, "sleep")
        zzz(fr, t)
        return fr
    # 4. padrinos: toda su vida (dia luminoso)
    if t < T["anoche1"] - 0.1:
        fr = bgv("day", t + 3)
        drift_clouds(fr, t, 6)
        pb2(fr, "happy", "up", 540, 600 + math.sin(t * 2.4) * 8, 0.85, sway(t, 3, 2.2), t, 1.8)
        p = max(0.0, min(1.0, (t - T["vosotros"]) / (T["dia"] + 0.5 - T["vosotros"])))
        place(fr, life_panel(int(p * 40)), 540, 1240, pop(t, T["vosotros"] - 0.05, 0.4), shadow=True)
        hearts_float(fr, t, T["vosotros"], 8, 12, 2.4, 540, 1100, 320)
        return fr
    # 5. anoche no hubo manera de dormirla / lloraba
    if t < T["cante"] - 0.1:
        fr = night_scene(t, "open", 1.0, rock=(math.sin(t * 16) * 2.2 if t >= T["lloraba"] - 0.1 else 0))
        if t < T["lloraba"] - 0.1:
            for i, (x, y, r) in enumerate([(300, 820, -16), (790, 790, 14)]):
                im = Image.new("RGBA", (150, 240), (0, 0, 0, 0))
                ImageDraw.Draw(im).text((75, 120), "!" if i else "?", font=fred(150, 700), fill=(255, 150, 175), anchor="mm", stroke_width=8, stroke_fill=(255, 255, 255))
                place(fr, im, x, y, pop(t, T["anoche1"] + 0.3 + i * .15, .3), rot=r, shadow=False)
        else:
            tears(fr, t, T["lloraba"])
            for i, (x, y, r) in enumerate([(310, 800, -12), (770, 760, 10), (540, 640, 0)]):
                place(fr, stk("¡Buaaa!", 64, (170, 205, 255)), x, y + math.sin(t * 9 + i) * 6, pop(t, T["lloraba"] + i * 0.35, 0.3), rot=r + math.sin(t * 8 + i) * 4)
        return fr
    # 6. le cante bajito (luz calida, mecida)
    if t < T["cayo"] - 0.1:
        fr = bgv("lamp", t)
        drift_clouds(fr, t, 3)
        rk = math.sin((t - T["cante"]) * 2.6) * 5
        place(fr, baby_s("open", 640), 540 + rk * 6, 1090 + math.sin(t * 1.6) * 6, breathe(t), rot=rk, shadow=False)
        place(fr, bassinet_front(), 540, 1372, 1.0, rot=rk * .6, shadow=False)
        notes_float(fr, t, T["cante"], 8, 3, 540, 1250, 300)
        return fr
    # 7. se callo
    if t < T["miro"] - 0.1:
        fr = bgv("lamp", t)
        place(fr, baby_s("sleep", 640), 540, 1090 + math.sin(t * 1.6) * 5, breathe(t), shadow=False)
        place(fr, bassinet_front(), 540, 1372, 1.0, shadow=False)
        zzz(fr, t)
        place(fr, stk("Shhh…", 60, (255, 240, 210)), 540, 700, pop(t, T["cayo"], 0.35), rot=-3)
        return fr
    # 8. me miro fijamente
    if t < T["rio"] - 0.1:
        fr = night_scene(t, "open", 1.05)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        rnd = np.random.RandomState(8)
        for i in range(14):
            x = 540 + rnd.uniform(-340, 340); y = 1000 + rnd.uniform(-300, 200)
            tw = 0.5 + 0.5 * math.sin(t * 5 + i)
            d.ellipse((x - 7 * tw, y - 7 * tw, x + 7 * tw, y + 7 * tw), fill=(255, 245, 210, int(200 * tw)))
        fr.alpha_composite(ov)
        return fr
    # 9. se rio. por primera vez (amanecer, risa)
    if t < T["ahi"] - 0.1:
        fr = bgv("dawn", t)
        rays(fr, t)
        sh = math.sin(t * 28) * 5 * math.exp(-(t - T["rio"]) * 0.7)
        pb2(fr, "happy", "up", 540, 850, 0.95 * (0.9 + 0.1 * eb((t - T["rio"] + .1) / 0.3)), sh, t, 2.2, bounce=abs(math.sin(t * 9)) * 24)
        hearts_float(fr, t, T["rio"], 12, 3, 2.2, 540, 1000, 330)
        place(fr, stk("¡Su primera risa!", 60, (255, 212, 80)), 540, 560, pop(t, T["primera"] - 0.05, 0.4) * (1 + 0.03 * math.sin(t * 7)), rot=-4)
        confetti(fr, t, T["rio"], 1.4, 40, 9)
        return fr
    # 10. llevo dos dias llamandola bebe (habitacion calida)
    if t < T["reconoce"] - 0.1:
        fr = bgv("warm", t, dots=True)
        pb2(fr, "open", "wave", 540, 1040 + math.sin(t * 2.0) * 8, 0.85, sway(t, 3, 2.0), t, 1.8)
        if t >= T["llamando"] - 0.05:
            hang(fr, tag_sprite("Bebé", PINK), 540, 330, sway(t - T["llamando"], 10, 3.0) * math.exp(-(t - T["llamando"]) * 0.4))
        return fr
    # 11. reconoce mi voz, pero no tiene nombre (lila)
    if t < T["tengo"] - 0.1:
        fr = bgv("lilac", t)
        drift_clouds(fr, t, 7)
        rings(fr, t, T["reconoce"], 540, 1040)
        pb2(fr, "happy", "hug", 540, 1040 + math.sin(t * 2.2) * 8, 0.85, sway(t, 6, 1.6), t, 1.6)
        if t >= T["nombre2"] - 0.1:
            hang(fr, tag_sprite("Sin nombre", BLUE), 540, 330, sway(t - T["nombre2"], 10, 3.2) * math.exp(-(t - T["nombre2"]) * 0.4))
        return fr
    # 12. Luna / Alma (pantalla partida)
    if t < T["raro"] - 0.1:
        fr = bgv("split")
        pose = "up" if (T["luna1"] <= t < T["luna1"] + 1.2 or T["alma1"] <= t < T["alma1"] + 1.2) else "wave"
        pb2(fr, "happy", pose, 540, 660 + math.sin(t * 2.6) * 10, 0.85, sway(t, 4, 2.6), t, 2.0)
        for kind, t0, cx in (("luna", T["luna1"] - 0.1, 290), ("alma", T["alma1"] - 0.1, 790)):
            if t >= t0:
                p, k = name_card(kind, t, t0, 1.0 if t >= t0 + 0.4 else 0.0)
                place(fr, p, cx, 1140, k, rot=sway(t, 2.5, 3.0, cx))
        return fr
    # 13. lo raro: mira la ventana / sonrie
    if t < T["anoche2"] - 0.1:
        fr = bgv("lamp", t)
        place(fr, window_sprite(), 250, 1020, 0.95 * pop(t, T["raro"] - 0.1, 0.4), rot=-2, shadow=True)
        if T["luna2"] <= t < T["alma2"]:
            u = eo((t - T["luna2"]) / 0.5)
            cx, rot, mood = 640 - 70 * u, -9 * u, "open"
        elif t >= T["alma2"]:
            u = eo((t - T["alma2"]) / 0.5)
            cx, rot, mood = 570 + 80 * u, -9 * (1 - u) + 5 * u, "happy"
        else:
            cx, rot, mood = 640, 0, "open"
        place(fr, baby_s(mood, 640), cx, 1050 + math.sin(t * 2.2) * 7, 0.95 * breathe(t), rot=rot + sway(t, 1.2, 1.4), shadow=False)
        if T["luna2"] <= t < T["alma2"]:
            chip(fr, "Luna: mira la ventana", 1400, t, T["luna2"] - 0.05, size=50)
        elif T["alma2"] <= t < T["signif"]:
            chip(fr, "Alma: sonríe", 1400, t, T["alma2"] - 0.05, size=54)
            hearts_float(fr, t, T["alma2"], 6, 17, 2.2, 640, 1050, 220)
        elif t >= T["signif"]:
            im = Image.new("RGBA", (260, 360), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((130, 180), "?", font=fred(300, 700), fill=(255, 214, 120), anchor="mm", stroke_width=12, stroke_fill=(255, 255, 255))
            place(fr, im, 540, 720, pop(t, T["signif"] - 0.1, 0.35), rot=sway(t, 6, 3), shadow=False)
        return fr
    # 14. tierno: apreté su mantita (noche)
    if t < T["este"] - 0.1:
        fr = night_scene(t, "sleep", 1.0 + 0.05 * min(1, max(0, (t - T["pierde"]) / 4)))
        hearts_float(fr, t, T["anoche2"] + 0.5, 10, 14, 3.0, 540, 1150, 330)
        if t >= T["pecho"] - 0.1:
            beat = 1 + 0.08 * max(0, math.sin((t - T["pecho"]) * 7)) ** 3
            place(fr, heart3d(230, (255, 120, 170)), 540, 760, pop(t, T["pecho"] - 0.1, 0.45) * beat, shadow=False)
        return fr
    # 15. este nombre lo llevaras siempre (dia dorado)
    if t < T["tu"] - 0.1:
        fr = bgv("dawn", t + 1)
        drift_clouds(fr, t, 9)
        pose = "hug" if t >= T["ultimo"] - 0.1 else ("clap" if t >= T["boda"] - 0.1 else "wave")
        pb2(fr, "happy", pose, 540, 610 + math.sin(t * 2.2) * 8, 0.72, sway(t, 3, 2.2), t, 2.0)
        chip(fr, "En el colegio", 1120, t, T["colegio"] - 0.1, size=58)
        chip(fr, "El día de su boda", 1290, t, T["boda"] - 0.1, size=58)
        chip(fr, "Hasta su último día", 1460, t, T["ultimo"] - 0.1, size=58)
        confetti(fr, t, T["boda"], 1.3, 36, 12)
        return fr
    # 16. final: Luna o Alma
    fr = bgv("split")
    pb2(fr, "happy", "up", 540, 660 + math.sin(t * 2.2) * 8, 0.85, sway(t, 4, 2.4), t, 2.0, bounce=abs(math.sin(t * 5)) * 10)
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


def build_shots():
    B = [0.0] + bounds() + [DUR]
    PAT = [(1.0, 1.15, (.5, .5), (.5, .56)), (1.25, 1.05, (.45, .5), (.5, .5)), (1.05, 1.28, (.5, .5), (.52, .58)), (1.28, 1.08, (.56, .5), (.5, .52))]
    SAFE = [(T["vosotros"] - 0.05, T["anoche1"] - 0.1, 1.03), (T["tengo"] - 0.1, T["raro"] - 0.1, 1.08), (T["tu"] - 0.1, DUR, 1.08),
            (T["raro"] - 0.1, T["anoche2"] - 0.1, 1.1), (T["este"] - 0.1, T["tu"] - 0.1, 1.05)]
    out, i = [], 0
    for a, b in zip(B[:-1], B[1:]):
        n = max(1, int(math.ceil((b - a) / 2.0)))
        for j in range(n):
            s0 = a + (b - a) * j / n
            s1 = a + (b - a) * (j + 1) / n
            z0, z1, c0, c1 = PAT[i % 4]
            i += 1
            if T["miro"] - 0.1 <= s0 < T["rio"] - 0.1:
                z0, z1, c0, c1 = 1.5, 1.95, (.5, .57), (.5, .57)
            for (x0, x1, zm) in SAFE:
                if x0 <= s0 < x1:
                    z0, z1 = 1.0, zm
                    c0, c1 = (.5, .5), (.5, .5 + 0.04 * (j % 2))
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
            punch = 0.1 * math.exp(-(t - t0) * 9) if t0 > 0.01 else 0.0
            z *= 1 + punch
            return z, c0[0] + (c1[0] - c0[0]) * e, c0[1] + (c1[1] - c0[1]) * e
    return 1.0, 0.5, 0.5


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
            fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(110 * (1 - u) ** 2))))
    txt = "Parte 2 · ¿Cómo se llamará?" if t < T["tengo"] - 0.1 else "¿Luna o Alma? Tú decides"
    p = glass_panel(760, 84, r=42, fill=(255, 255, 255, 235))
    ImageDraw.Draw(p).text((380, 42), txt, font=fred(42, 700), fill=INK, anchor="mm")
    place(fr, p, 540, 205, 1.0, shadow=False)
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

    for b in bounds():
        add(b - 0.1, noise(0.3, 400, 3500), 0.35)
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

