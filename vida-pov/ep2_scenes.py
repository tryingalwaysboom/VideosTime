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


def bgn():
    return bgs().copy()


def scene_base(t):
    # 1. Es una niña
    if t < T["vos1"] - 0.05:
        fr = bgn()
        drift_clouds(fr, t, 4)
        pb(fr, "happy", 540, 690 + math.sin(t * 2.4) * 10, 0.95 * (0.94 + 0.06 * eb(t / 0.4)), sway(t, 4, 2.6), t)
        p, _ = card_ni("nina", t, 0.0, 1.0)
        k = 0.55 + 0.45 * eb(t / 0.4)
        place(fr, p, 540, 1240, k * (1 + 0.04 * math.sin(t * 7)), rot=sway(t, 2, 3))
        hearts_float(fr, t, 0.0, 9, 31, 2.2, 540, 1200, 330)
        return fr
    # 2. lo habéis decidido... tiene que tener nombre
    if t < T["encontre"] - 0.1:
        fr = bgn()
        drift_clouds(fr, t, 5)
        pb(fr, "open", 540, 1040 + math.sin(t * 2.0) * 8, 0.85, sway(t, 3, 2.0), t)
        if t < T["nombre1"] - 0.1:
            p = glass_panel(760, 140, r=70)
            d = ImageDraw.Draw(p)
            h = heart3d(96, (255, 120, 170))
            p.alpha_composite(h, (34, 22))
            d.text((150, 70), "Ganó NIÑA", font=fred(64, 700), fill=INK, anchor="lm")
            place(fr, p, 540, 640, pop(t, T["vos1"] - 0.05, 0.4) * (1 + 0.03 * math.sin(t * 6)))
        else:
            hang(fr, tag_sprite("Sin nombre", BLUE), 540, 330, sway(t - T["nombre1"], 10, 3.2) * math.exp(-(t - T["nombre1"]) * 0.4))
        return fr
    # 3. encontré a una bebé en mi puerta
    if t < T["vosotros"] - 0.05:
        fr = door_scene(t, "sleep")
        zzz(fr, t)
        return fr
    # 4. padrinos: toda su vida
    if t < T["anoche1"] - 0.1:
        return life_scene(t)
    # 5. anoche no hubo manera de dormirla / lloraba
    if t < T["cante"] - 0.1:
        fr = door_scene(t, "open", 1.0)
        if t < T["lloraba"] - 0.1:
            for i, (x, y, r) in enumerate([(300, 820, -16), (790, 790, 14)]):
                im = Image.new("RGBA", (150, 240), (0, 0, 0, 0))
                ImageDraw.Draw(im).text((75, 120), "!" if i else "?", font=fred(150, 700), fill=(255, 150, 175), anchor="mm", stroke_width=8, stroke_fill=(255, 255, 255))
                place(fr, im, x, y, pop(t, T["anoche1"] + 0.3 + i * .15, .3), rot=r, shadow=False)
        else:
            for i, (x, y, r) in enumerate([(310, 800, -12), (770, 760, 10), (540, 640, 0)]):
                place(fr, stk("¡Buaaa!", 64, (170, 205, 255)), x, y + math.sin(t * 9 + i) * 6, pop(t, T["lloraba"] + i * 0.35, 0.3), rot=r + math.sin(t * 8 + i) * 4)
        return fr
    # 6. le canté bajito
    if t < T["cayo"] - 0.1:
        fr = door_scene(t, "open", 1.0)
        notes_float(fr, t, T["cante"], 8, 3, 540, 1250, 300)
        return fr
    # 7. se calló
    if t < T["miro"] - 0.1:
        fr = door_scene(t, "sleep")
        zzz(fr, t)
        return fr
    # 8. me miró fijamente
    if t < T["rio"] - 0.1:
        fr = door_scene(t, "open", 1.05)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        rnd = np.random.RandomState(8)
        for i in range(14):
            x = 540 + rnd.uniform(-340, 340); y = 1000 + rnd.uniform(-300, 200)
            tw = 0.5 + 0.5 * math.sin(t * 5 + i)
            d.ellipse((x - 7 * tw, y - 7 * tw, x + 7 * tw, y + 7 * tw), fill=(255, 245, 210, int(200 * tw)))
        fr.alpha_composite(ov)
        return fr
    # 9. se rió. por primera vez
    if t < T["ahi"] - 0.1:
        fr = door_scene(t, "happy", 0.92 + 0.08 * eb((t - T["rio"] + .1) / 0.35))
        hearts_float(fr, t, T["rio"], 12, 3, 2.2, 540, 1000, 330)
        place(fr, stk("¡Su primera risa!", 60, (255, 212, 80)), 540, 700, pop(t, T["primera"] - 0.05, 0.4) * (1 + 0.03 * math.sin(t * 7)), rot=-4)
        return fr
    # 10. llevo dos días llamándola bebé
    if t < T["reconoce"] - 0.1:
        fr = bgn()
        drift_clouds(fr, t, 6)
        pb(fr, "open", 540, 1040 + math.sin(t * 2.0) * 8, 0.85, sway(t, 3, 2.0), t)
        if t >= T["llamando"] - 0.05:
            hang(fr, tag_sprite("Bebé", PINK), 540, 330, sway(t - T["llamando"], 10, 3.0) * math.exp(-(t - T["llamando"]) * 0.4))
        return fr
    # 11. reconoce mi voz, pero no tiene nombre
    if t < T["tengo"] - 0.1:
        fr = bgn()
        drift_clouds(fr, t, 7)
        rings(fr, t, T["reconoce"], 540, 1040)
        pb(fr, "happy", 540, 1040 + math.sin(t * 2.2) * 8, 0.85, sway(t, 3, 2.2), t)
        if t >= T["nombre2"] - 0.1:
            hang(fr, tag_sprite("Sin nombre", BLUE), 540, 330, sway(t - T["nombre2"], 10, 3.2) * math.exp(-(t - T["nombre2"]) * 0.4))
        return fr
    # 12. tengo dos: Luna / Alma
    if t < T["raro"] - 0.1:
        fr = bgn()
        drift_clouds(fr, t, 3)
        pb(fr, "happy", 540, 660 + math.sin(t * 2.6) * 10, 0.85, sway(t, 4, 2.6), t)
        for kind, t0, cx in (("luna", T["luna1"] - 0.1, 290), ("alma", T["alma1"] - 0.1, 790)):
            if t >= t0:
                p, k = name_card(kind, t, t0, 1.0 if t >= t0 + 0.4 else 0.0)
                place(fr, p, cx, 1140, k, rot=sway(t, 2.5, 3.0, cx))
        return fr
    # 13. lo raro: mira la ventana / sonríe
    if t < T["anoche2"] - 0.1:
        fr = bgn()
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
    # 14. tender: apreté su mantita...
    if t < T["este"] - 0.1:
        fr = door_scene(t, "sleep", 1.0 + 0.04 * min(1, max(0, (t - T["pierde"]) / 4)))
        hearts_float(fr, t, T["anoche2"] + 0.5, 10, 14, 3.0, 540, 1150, 330)
        if t >= T["pecho"] - 0.1:
            place(fr, heart3d(230, (255, 120, 170)), 540, 760, pop(t, T["pecho"] - 0.1, 0.45) * (1 + 0.06 * math.sin(t * 6)), shadow=False)
        return fr
    # 15. este nombre lo llevarás siempre
    if t < T["tu"] - 0.1:
        fr = bgn()
        drift_clouds(fr, t, 9)
        pb(fr, "happy", 540, 640 + math.sin(t * 2.2) * 8, 0.72, sway(t, 3, 2.2), t)
        chip(fr, "En el colegio", 1150, t, T["colegio"] - 0.1, size=58)
        chip(fr, "El día de su boda", 1300, t, T["boda"] - 0.1, size=58)
        chip(fr, "Hasta su último día", 1450, t, T["ultimo"] - 0.1, size=58)
        hearts_float(fr, t, T["este"], 6, 19, 2.6, 540, 1000, 300)
        return fr
    # 16. final: Luna o Alma
    fr = bgn()
    drift_clouds(fr, t, 7)
    pb(fr, "happy", 540, 660 + math.sin(t * 2.2) * 8, 0.85, sway(t, 4, 2.4), t)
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
    B = sorted(set([0.0, T["vos1"] - 0.05, T["encontre"] - 0.1, T["vosotros"] - 0.05, T["anoche1"] - 0.1, T["cante"] - 0.1,
                    T["cayo"] - 0.1, T["miro"] - 0.1, T["rio"] - 0.1, T["ahi"] - 0.1, T["reconoce"] - 0.1, T["tengo"] - 0.1,
                    T["raro"] - 0.1, T["anoche2"] - 0.1, T["este"] - 0.1, T["tu"] - 0.1, DUR]))
    PAT = [(1.0, 1.15, (.5, .5), (.5, .56)), (1.25, 1.05, (.45, .5), (.5, .5)), (1.05, 1.28, (.5, .5), (.52, .58)), (1.28, 1.08, (.56, .5), (.5, .52))]
    SAFE = [(T["vosotros"] - 0.05, T["anoche1"] - 0.1, 1.03), (T["tengo"] - 0.1, T["raro"] - 0.1, 1.08), (T["tu"] - 0.1, DUR, 1.08), (T["raro"] - 0.1, T["anoche2"] - 0.1, 1.1)]
    out, i = [], 0
    for a, b in zip(B[:-1], B[1:]):
        n = max(1, int(math.ceil((b - a) / 2.2)))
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
    txt = "Parte 2 · ¿Cómo se llamará?" if t < T["tengo"] - 0.1 else "¿Luna o Alma? Tú decides"
    p = glass_panel(760, 84, r=42, fill=(255, 255, 255, 235))
    dd = ImageDraw.Draw(p)
    dd.text((380, 42), txt, font=fred(42, 700), fill=INK, anchor="mm")
    place(fr, p, 540, 205, 1.0, shadow=False)
    subs(fr, t)
    return fr.convert("RGB")


def audio_events():
    ks = ["nina", "nombre1", "vosotros", "dia", "lloraba", "cante", "rio", "primera", "luna1", "alma1", "luna2", "alma2", "pecho", "colegio", "boda", "ultimo", "decides", "luna3", "alma3"]
    return sorted(T[k] for k in ks)

