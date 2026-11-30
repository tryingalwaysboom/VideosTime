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

