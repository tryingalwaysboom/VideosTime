
# ================================================================ DÍA 12 (223) — «L» (palito y piecito) · la azotea, el sobre colgado entre la ropa
NOCHES = 9; DIAS_FALTAN = 12; LETRAS_ON = "NADAPARAMÍ.TRAEAP"
CIELO0, CIELO1 = (120, 186, 240), (250, 214, 170)
PRETIL, PRETIL_D, SUELO, SUELO_D = (232, 140, 120), (196, 104, 90), (186, 74, 60), (150, 54, 46)
TINACO, TINACO_D = (44, 46, 54), (24, 26, 32)
SAB, SAB_D = (236, 244, 255), (150, 186, 230)
def rotulo_r(c, txt, T, t, bg, fg, y=420, sz=100, rot=-3):
    k = pop(T, t, .22)
    if k > 0: rotulo(c, txt, 556, y, sz, bg, fg, rot, k=k)
    return c
def rotp(x, y, cx, cy, ang):
    a = math.radians(-ang); return (cx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a), cy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a))

@lru_cache(3)
def _azotea(blur=0, tarde=0):
    """La azotea: cielo de tarde, tinacos de las casas vecinas, el pretil rosa, el piso rojo impermeabilizado y los postes del tendedero."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im); r = random.Random(1223)
    c0 = CIELO0 if not tarde else (120, 120, 200); c1 = CIELO1 if not tarde else (255, 170, 110)
    for y in range(H): k = clamp(y / 1150); d.line((0, y, W, y), fill=tuple(int(a + (b - a) * k) for a, b in zip(c0, c1)))
    if tarde: d.ellipse((700, 820, 940, 1060), fill=(255, 214, 130)); d.ellipse((740, 860, 900, 1020), fill=(255, 236, 180))
    else:
        for cx, cy, s in ((230, 470, 1.0), (760, 360, .75)):
            for dx_, dy_, rr in ((-90, 10, 60), (-30, -24, 80), (50, -8, 70), (110, 14, 52)): d.ellipse((cx + dx_ * s - rr * s, cy + dy_ * s - rr * s * .7, cx + dx_ * s + rr * s, cy + dy_ * s + rr * s * .7), fill=(255, 255, 255))
    for i in range(9):                                                                  # casas vecinas con su tinaco
        x = -80 + i * 140 + r.randint(-20, 20); h = r.randint(160, 300); col = r.choice(((240, 200, 120), (170, 210, 190), (230, 160, 150), (200, 190, 230), (246, 226, 190)))
        if tarde: col = tuple(int(v * .78) for v in col)
        d.rectangle((x, 1150 - h, x + 150, 1150), fill=col, outline=OL, width=4)
        for wy in range(1150 - h + 40, 1120, 90): d.rectangle((x + 30, wy, x + 64, wy + 40), fill=(150, 200, 230) if not tarde else (255, 210, 130), outline=OL, width=3)
        if i % 2 == 0:
            tx = x + 40 + r.randint(0, 40); ty = 1150 - h; d.rounded_rectangle((tx, ty - 90, tx + 70, ty), 18, fill=TINACO, outline=OL, width=4); d.ellipse((tx + 4, ty - 104, tx + 66, ty - 80), fill=TINACO_D, outline=OL, width=4)
        else: d.line((x + 100, 1150 - h, x + 100, 1150 - h - 110), fill=OL, width=5); d.line((x + 70, 1150 - h - 80, x + 130, 1150 - h - 80), fill=OL, width=5)
    d.rectangle((0, 1150, W, 1290), fill=PRETIL, outline=OL, width=8); d.rectangle((0, 1150, W, 1176), fill=PRETIL_D)       # el pretil
    for y in range(1290, H): k = (y - 1290) / (H - 1290); d.line((0, y, W, y), fill=(int(SUELO[0] - 30 * k), int(SUELO[1] - 20 * k), int(SUELO[2] - 16 * k)))
    for i in range(60): x, y = r.randint(0, W), r.randint(1310, H); d.line((x, y, x + r.randint(20, 60), y), fill=SUELO_D, width=3)
    for x in (70, 1010): d.rectangle((x - 12, 520, x + 12, 1500), fill=(120, 124, 136), outline=OL, width=5); d.rectangle((x - 50, 500, x + 50, 530), fill=(120, 124, 136), outline=OL, width=5)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return im
def azotea(T, blur=0, tarde=0): return _azotea(blur, tarde).copy()
def cuerda(c, y, T, comba=46, x0=70, x1=1010):
    return [(x0 + (x1 - x0) * i / 30, y + comba * math.sin(PI_ * i / 30)) for i in range(31)]
def y_cuerda(x, y, comba=46, x0=70, x1=1010): return y + comba * math.sin(PI_ * clamp((x - x0) / (x1 - x0)))
def pinza(c, x, y, s=1.0, col=(80, 170, 230)):
    d = ImageDraw.Draw(c); d.rounded_rectangle((x - 14 * s, y - 34 * s, x + 14 * s, y + 46 * s), 8 * s, fill=col, outline=OL, width=max(3, int(5 * s))); d.line((x, y - 30 * s, x, y + 40 * s), fill=OL, width=max(2, int(3 * s)))
    d.ellipse((x - 9 * s, y - 2 * s, x + 9 * s, y + 16 * s), outline=(200, 200, 210), width=max(2, int(4 * s)))
ROPA = [("cami", 170, (240, 120, 80)), ("calce", 300, (90, 150, 230)), ("sab", 520, SAB), ("cami", 780, (120, 200, 120)), ("calce", 900, (250, 200, 80))]
def prenda(c, kind, x, y, T, col, viento=1.0, i=0):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g); sw = 6 * viento * math.sin(T * 3.1 + i * 1.3)
    if kind == "cami":
        d.polygon([(x - 90, y), (x + 90, y), (x + 130, y + 60), (x + 95, y + 90), (x + 75, y + 70), (x + 75, y + 230), (x - 75, y + 230), (x - 75, y + 70), (x - 95, y + 90), (x - 130, y + 60)], fill=col, outline=OL, width=6)
        d.arc((x - 30, y - 20, x + 30, y + 30), 0, 180, fill=OL, width=6)
    elif kind == "calce":
        d.rounded_rectangle((x - 30, y, x + 30, y + 120), 14, fill=col, outline=OL, width=6); d.rounded_rectangle((x - 30, y + 90, x + 60, y + 140), 24, fill=col, outline=OL, width=6); d.rectangle((x - 30, y, x + 30, y + 22), fill=(255, 255, 255), outline=OL, width=5)
    else:
        P = [(x - 170 + j * 34, y + 8 * math.sin(j)) for j in range(11)]; B = [(x + 170 - j * 34, y + 470 + 22 * math.sin(T * 2.4 + j * .8)) for j in range(11)]
        d.polygon(P + B, fill=SAB, outline=OL); d.line(P + B + [P[0]], fill=OL, width=6)
        for j in range(1, 6): d.line((x - 170 + j * 57, y + 10, x - 170 + j * 57 + 10 * math.sin(T * 2 + j), y + 460), fill=SAB_D, width=8)
    c.alpha_composite(g.rotate(sw, center=(x, y), resample=Image.BICUBIC)); pinza(c, x - 50, y, .9); pinza(c, x + 50, y, .9)
def tendedero(c, T, y=600, viento=1.0, sin_sobre=False, skip=()):
    d = ImageDraw.Draw(c); d.line(cuerda(c, y, T), fill=(250, 250, 250), width=7)
    for i, (k, x, col) in enumerate(ROPA):
        if k in skip: continue
        prenda(c, k, x, y_cuerda(x, y), T, col, viento, i)
    if not sin_sobre: sobre_mini(c, 650, y_cuerda(650, y) + 10, .34, T, viento)
def sobre_mini(c, x, y, s, T, viento=1.0, ang=None):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.rounded_rectangle((x - 300 * s, y, x + 300 * s, y + 420 * s), 16 * s, fill=(246, 236, 212), outline=OL, width=max(4, int(8 * s)))
    d.line((x - 300 * s, y, x, y + 220 * s), fill=(214, 200, 170), width=max(3, int(6 * s))); d.line((x + 300 * s, y, x, y + 220 * s), fill=(214, 200, 170), width=max(3, int(6 * s)))
    d.text((x, y + 300 * s), "POLO NORTE", font=font(F_BAL, int(70 * s)), fill=VERDE_PD, anchor="mm")
    a = (8 * viento * math.sin(T * 3.4)) if ang is None else ang
    c.alpha_composite(g.rotate(a, center=(x, y), resample=Image.BICUBIC)); pinza(c, x, y, 3.2 * s)

# ---- el sobre de cerca, colgado de su pinza: «POLO NORTE» con la L que toque
PX, PY = 540, 470                                                        # la pinza, arriba en el centro
E0, E1 = (100, 520), (980, 1220)
B1, H1 = 880, 230; B2, H2 = 1150, 180
L_X = 600; L_W = 130
def _Pp(cx, base, h, w, seed):
    x = cx - w / 2; return [_poli([(x, base), (x, base - h)], 8, seed, 1.2), bowl_line(x, base, h, w, seed + 1)]
def bowl_line(x, base, h, w, seed):
    r = random.Random(seed); P = [(x, base - h)]
    for i in range(1, 16): a = PI_ * i / 16; P.append((x + w * .9 * math.sin(a) + r.uniform(-1, 1), base - h + h * .26 * (1 - math.cos(a)) + r.uniform(-1, 1)))
    return P + [(x, base - h * .48)]
def _Rr(cx, base, h, w, seed):
    x = cx - w / 2; return _Pp(cx, base, h, w, seed) + [_poli([(x + w * .25, base - h * .48), (x + w, base)], 7, seed + 2, 1.2)]
def _Nn(cx, base, h, w, seed):
    x0, x1 = cx - w / 2, cx + w / 2; return [_poli([(x0, base), (x0, base - h)], 8, seed, 1.2), _poli([(x0, base - h), (x1, base)], 9, seed + 1, 1.2), _poli([(x1, base), (x1, base - h)], 8, seed + 2, 1.2)]
def _O(cx, base, h, w, seed): return [_oval(cx, base - h / 2, w / 2, h / 2, 40, seed)]
POLO_SIN_L = _Pp(260, B1, H1, 150, 8001) + _O(430, B1, H1, 150, 8002) + _O(790, B1, H1, 150, 8004)
NORTE = _Nn(230, B2, H2, 110, 8011) + _O(380, B2, H2, 120, 8012) + _Rr(530, B2, H2, 110, 8013) + LN("T", 690, B2, H2, 120, 8014) + LN("E", 850, B2, H2, 100, 8015)
def L_var(kind):
    x0 = L_X - L_W / 2; x1 = L_X + L_W / 2; top = B1 - H1
    if kind == "ok": return [_poli([(x0, top), (x0, B1)], 9, 8101, 1.0), _poli([(x0, B1), (x1, B1)], 7, 8102, 1.0)]
    if kind == "reves": return [_poli([(x1, top), (x1, B1)], 9, 8103, 1.0), _poli([(x1, B1), (x0, B1)], 7, 8104, 1.0)]
    if kind == "jota":
        P = [(x1 - 20, top + i * (H1 - 50) / 10) for i in range(11)] + [(x1 - 20 - 55 + 55 * math.cos(PI_ * i / 10), B1 - 50 + 50 * math.sin(PI_ * i / 10)) for i in range(1, 11)]
        P = [(x1 - 20, top + i * (H1 - 50) / 10) for i in range(11)] + [(x1 - 20 - 50 * (1 - math.cos(PI_ * i / 10)), B1 - 50 + 50 * math.sin(PI_ * i / 10)) for i in range(1, 11)]
        return [P]
    if kind == "torcido": return [_poli([(x0, top), (x0, B1)], 9, 8105, 1.0), _poli([(x0, B1), (x1 - 10, B1 + 95)], 7, 8106, 1.0)]
L_KINDS = {k: L_var(k) for k in ("ok", "reves", "jota", "torcido")}
@lru_cache(2)
def _sobre_base(norte=True):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((E0[0] + 20, E0[1] + 30, E1[0] + 20, E1[1] + 30), 30, fill=(40, 30, 60, 90)); g.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(g); d.rounded_rectangle((*E0, *E1), 26, fill=(246, 236, 212), outline=OL, width=8)
    d.line((E0[0], E0[1], 540, 640), fill=(214, 200, 170), width=6); d.line((E1[0], E0[1], 540, 640), fill=(214, 200, 170), width=6)
    d.rectangle((800, 560, 940, 700), fill=(250, 220, 120), outline=(200, 80, 80), width=6); estrella(g, 870, 630, 40, ROJO_N, 0)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); grafito(lay, [(st, 1) for st in POLO_SIN_L + (NORTE if norte else [])], 18, VERDE_PD); g.alpha_composite(lay)
    return g
def sobre12(T, bgc, letra=None, u=1.0, ang=0.0, glow=0.0, mano=False, circ=0.0, pie_k=0.0, z=1.0):
    """El sobre de cerca colgado de la pinza, con la L que toque; devuelve el lienzo con fondo bgc (la azotea desenfocada)."""
    c = bgc; g = _sobre_base().copy()
    tip = None
    if letra:
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); st = L_KINDS[letra]; n = len(st); items = [(s_, clamp(u * n - i)) for i, s_ in enumerate(st)]
        grafito(L, items, 22, ROJO_L)
        for i, (s_, uu) in enumerate(items):
            if 0 < uu < 1: tip = parcial(s_, uu)[-1]
        if pie_k > 0 and letra in ("reves", "ok"):                           # el piecito: un zapatito al final del trazo
            fx, fy = st[-1][-1]; dx = -1 if letra == "reves" else 1; k = back(clamp(pie_k)); dl = ImageDraw.Draw(L)
            dl.ellipse((fx + dx * 10 - 46 * k, fy - 26 * k, fx + dx * 10 + 46 * k, fy + 26 * k), fill=(120, 80, 50), outline=OL, width=6)
        if glow > 0: g.alpha_composite(L.filter(ImageFilter.GaussianBlur(14)))
        g.alpha_composite(L)
        if circ > 0:
            dg = ImageDraw.Draw(g); k = back(clamp(circ)); dg.ellipse((L_X - 130 * k, B1 - H1 / 2 - 170 * k, L_X + 130 * k, B1 - H1 / 2 + 170 * k), outline=ORO, width=12)
    if glow > 0: chispas(g, L_X, B1 - H1 / 2, T, T - glow, 7, 260)
    gr = g.rotate(ang, center=(PX, PY), resample=Image.BICUBIC); c.alpha_composite(gr)
    d = ImageDraw.Draw(c); d.line((0, PY - 40 + 20 * math.sin(ang / 20), W, PY - 40 - 20 * math.sin(ang / 20)), fill=(250, 250, 250), width=9); d.line((0, PY - 40, W, PY - 40), fill=(180, 180, 190), width=2)
    pinza(c, PX, PY - 20, 2.1)
    if mano and tip is not None: mano_crayon(c, rotp(*tip, PX, PY, ang), T, .72, gira=-40, col=ROJO_L, cold=(150, 26, 30))
    return view(c, 540, 860, z) if z != 1 else c
def fondo_sobre(T, blur=16): c = azotea(T, blur); oscuro(c, .12); return c

@lru_cache(1)
def _carta_hoy():
    im = carta13(0, messy=0, at=3).crop((96, 548, 986, 1316)); return im
def carta_hoy(c, cx, cy, s, rot):
    im = _carta_hoy(); sh = Image.new("RGBA", im.size, (40, 30, 20, 90)); sh.putalpha(im.getchannel("A").point(lambda v: v * 90 // 255)); paste_rot(c, sh, cx + 18 * s, cy + 26 * s, s, rot); paste_rot(c, im, cx, cy, s, rot)
# ---- dibujitos
def perrito(c, x, y, s, T, k=1.0):
    if k <= 0: return
    s *= back(clamp(k)); d = ImageDraw.Draw(c); MAR, MAR_D = (214, 160, 100), (170, 116, 66)
    d.ellipse((x - 150 * s, y + 60 * s, x + 150 * s, y + 260 * s), fill=MAR, outline=OL, width=7)
    for sx_ in (-1, 1): d.ellipse((x + sx_ * 150 * s - 50 * s, y - 120 * s, x + sx_ * 150 * s + 50 * s, y + 60 * s), fill=MAR_D, outline=OL, width=7)
    d.ellipse((x - 130 * s, y - 150 * s, x + 130 * s, y + 110 * s), fill=MAR, outline=OL, width=7)
    for sx_ in (-1, 1): d.ellipse((x + sx_ * 50 * s - 16 * s, y - 50 * s, x + sx_ * 50 * s + 16 * s, y - 14 * s), fill=OL)
    d.ellipse((x - 26 * s, y + 4 * s, x + 26 * s, y + 38 * s), fill=OL); d.arc((x - 40 * s, y + 20 * s, x, y + 60 * s), 0, 160, fill=OL, width=5); d.arc((x, y + 20 * s, x + 40 * s, y + 60 * s), 20, 180, fill=OL, width=5)
    d.ellipse((x - 18 * s, y + 52 * s, x + 18 * s, y + 92 * s), fill=(240, 100, 120), outline=OL, width=4)
    t = 30 * math.sin(T * 14); d.line((x + 140 * s, y + 150 * s, x + 210 * s, y + 90 * s + t * s), fill=OL, width=int(22 * s)); d.line((x + 140 * s, y + 150 * s, x + 210 * s, y + 90 * s + t * s), fill=MAR, width=int(12 * s))
def bebe(c, x, y, s, T, k=1.0):
    if k <= 0: return
    s *= back(clamp(k)); d = ImageDraw.Draw(c); AZ = (150, 200, 250)
    d.rounded_rectangle((x - 140 * s, y + 70 * s, x + 140 * s, y + 250 * s), 70 * s, fill=AZ, outline=OL, width=7)
    d.ellipse((x - 120 * s, y - 140 * s, x + 120 * s, y + 100 * s), fill=PIEL, outline=OL, width=7)
    d.pieslice((x - 124 * s, y - 150 * s, x + 124 * s, y + 60 * s), 180, 360, fill=AZ, outline=OL, width=7)
    for sx_ in (-1, 1): d.arc((x + sx_ * 45 * s - 20 * s, y - 20 * s, x + sx_ * 45 * s + 20 * s, y + 10 * s), 200, 340, fill=OL, width=6)
    d.ellipse((x - 26 * s, y + 30 * s, x + 26 * s, y + 70 * s), fill=(250, 210, 90), outline=OL, width=5); d.ellipse((x - 70 * s, y + 10 * s, x - 40 * s, y + 34 * s), fill=(250, 160, 160)); d.ellipse((x + 40 * s, y + 10 * s, x + 70 * s, y + 34 * s), fill=(250, 160, 160))
def burbuja(c, x, y, r, T, k=1.0, cola=(-1, 1)):
    if k <= 0: return
    r *= back(clamp(k)); d = ImageDraw.Draw(c); d.ellipse((x - r, y - r * .85, x + r, y + r * .85), fill=CREMA, outline=OL, width=8)
    for i, rr in enumerate((34, 22, 14)): bx = x + cola[0] * (r * .6 + i * 46); by = y + cola[1] * (r * .8 + i * 54); d.ellipse((bx - rr * k, by - rr * k, bx + rr * k, by + rr * k), fill=CREMA, outline=OL, width=6)
def capa(c, hx, hy, s, T, k=1.0, sopla=1.0):
    """La sábana pegada a la espalda, ondeando como capa (detrás de Mateo)."""
    if k <= 0: return
    d = ImageDraw.Draw(c); top = hy + 300 * s; n = 12; L = 1100 * s * k
    P = [(hx - 200 * s, top), (hx + 200 * s, top)]
    for i in range(n + 1):
        t = i / n; P.append((hx + 200 * s + 330 * s * t * sopla + 40 * s * math.sin(T * 7 + t * 5), top + L * t))
    for i in range(n, -1, -1):
        t = i / n; P.append((hx - 200 * s - 240 * s * t * sopla + 40 * s * math.sin(T * 7 + t * 5 + 1), top + L * t + 30 * s * math.sin(T * 6 + i)))
    d.polygon(P, fill=SAB, outline=OL); d.line(P + [P[0]], fill=OL, width=max(5, int(8 * s)), joint="curve")
    for j in (-80, 0, 80): d.line((hx + j * s, top + 20 * s, hx + j * s * 1.6 + 30 * s * math.sin(T * 7), top + L * .9), fill=SAB_D, width=max(4, int(10 * s)))
def escalera(c, x, y, s):
    """La boca de la escalera de la azotea: caseta con puerta abierta y barandal."""
    d = ImageDraw.Draw(c); d.rectangle((x - 200 * s, y - 520 * s, x + 200 * s, y + 200 * s), fill=(238, 226, 200), outline=OL, width=8); d.rectangle((x - 220 * s, y - 560 * s, x + 220 * s, y - 520 * s), fill=PRETIL_D, outline=OL, width=6)
    d.rectangle((x - 130 * s, y - 420 * s, x + 130 * s, y + 200 * s), fill=(60, 44, 50), outline=OL, width=6)
def barandal(c, x, y, s):
    d = ImageDraw.Draw(c); d.line((x - 150 * s, y, x + 150 * s, y - 40 * s), fill=(110, 90, 70), width=int(18 * s))
    for i in range(4): xx = x - 120 * s + i * 80 * s; d.line((xx, y - 10 * s * i, xx, y + 260 * s), fill=(110, 90, 70), width=int(12 * s))
def norte_flecha(c, x, y, s, T, k=1.0):
    if k <= 0: return
    s *= back(clamp(k)); d = ImageDraw.Draw(c); b = 10 * math.sin(T * 5)
    d.polygon([(x, y - 150 * s + b), (x + 90 * s, y - 20 * s + b), (x + 34 * s, y - 20 * s + b), (x + 34 * s, y + 120 * s + b), (x - 34 * s, y + 120 * s + b), (x - 34 * s, y - 20 * s + b), (x - 90 * s, y - 20 * s + b)], fill=ORO, outline=OL)
    d.line([(x, y - 150 * s + b), (x + 90 * s, y - 20 * s + b), (x + 34 * s, y - 20 * s + b), (x + 34 * s, y + 120 * s + b), (x - 34 * s, y + 120 * s + b), (x - 34 * s, y - 20 * s + b), (x - 90 * s, y - 20 * s + b), (x, y - 150 * s + b)], fill=OL, width=8)
def palito_card(c, T, t0, t1):
    """La lección: un palito que baja y un piecito (zapatito) que sale a la derecha."""
    d = ImageDraw.Draw(c); x0, y0, y1, x1 = 420, 560, 1180, 720
    u = ease(u_(T, t0, .5)); d.line((x0, y0, x0, y0 + (y1 - y0) * u), fill=OL, width=96); d.line((x0, y0, x0, y0 + (y1 - y0) * u), fill=ROJO_L, width=70)
    v = ease(u_(T, t1, .4))
    if v > 0:
        d.line((x0, y1, x0 + (x1 - x0) * v, y1), fill=OL, width=96); d.line((x0, y1, x0 + (x1 - x0) * v, y1), fill=ROJO_L, width=70)
        if v >= 1: k = back(u_(T, t1 + .35, .3)); d.ellipse((x1 - 20 - 80 * k, y1 - 50 * k, x1 + 70 + 40 * k, y1 + 50 * k), fill=(120, 80, 50), outline=OL, width=8) if k > 0 else None
    return c

# ================================================================ tiempos
T_J = WW("L06", "ay") - .1; T_TOR = WW("L08", "torció") - .1; T_OK = WW("L09", "derecha") + .15
def swing(T, amp=4): return amp * math.sin(T * 2.6)

# ---------------------------------------------------------------- L01 · dejó que su primo creyera algo sobre su carta… y tú sabes que no es cierto
@esc(0)
def gancho1(T, t0):
    c = azotea(T, 4); tendedero(c, T, 560, 1.2, skip=("sab",)); hop = abs(math.sin(T * 7)) * 90
    nav(c, "travieso", 330, 900, .78, T)
    tomas(c, "feliz", 760, 860 - hop, .78, T)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle((600, 1180 - hop, 920, 1440 - hop), 16, fill=CREMA, outline=OL, width=7); perrito(g, 760, 1290 - hop, .45, T); c.alpha_composite(g.rotate(-8 * math.sin(T * 7), center=(760, 1310 - hop)))
    c = view(c, 540, 980, 1.04 + .04 * u_(T, 0, 2)); rotulo(c, "¿QUÉ LE PIDIÓ A SANTA?", 548, 420, 74, ROJO_N, CREMA, -3, k=pop(T, -.3, .2)); return c
@esc(WW("L01", "carta") - .12)
def carta1(T, t0):
    c = fondo_sobre(T, 14); c = sobre12(T, c, "reves", 1, swing(T, 5)); return view(c, 540, 880, 1.02 + .04 * u_(T, t0, 1.6))
@esc(WW("L01", "y") - .12)
def cierto1(T, t0):
    c = azotea(T, 12); calido(c, .3); nav(c, "travieso", 540, 820, 1.3, T); c = view(c, 540, 860, 1.06 + .06 * u_(T, t0, 2))
    return rotulo_r(c, "…Y NO ES CIERTO", T, WW("L01", "cierto") - .05, ORO, OL, sz=100)

# ---------------------------------------------------------------- L02 · «¡Mami, mi L quedó al revés! ¡Así el sobre no llega al Polo Norte!»
@esc(S("L02") - .12)
def mira2(T, t0):
    c = azotea(T, 10); nav(c, "susto", 540, 860, 1.25, T, "L02"); return view(c, 540, 920, 1.05 + .05 * u_(T, t0, 1.5))
@esc(WW("L02", "l") - .15)
def reves2(T, t0):
    c = fondo_sobre(T); c = sobre12(T, c, "reves", 1, swing(T, 3), circ=u_(T, t0 + .15, .3)); c = view(c, 560, 800, 1.15 + .05 * u_(T, t0, 2))
    return rotulo_r(c, "¡AL REVÉS!", T, WW("L02", "revés") - .05, ROJO_N, CREMA, sz=120)
@esc(WW("L02", "así") - .12)
def norte2(T, t0):
    c = azotea(T, 6); tendedero(c, T, 560, 1.4); nav(c, "susto", 420, 940, .95, T, "L02"); norte_flecha(c, 820, 760, 1.0, T, u_(T, t0 + .3, .3))
    c = view(c, 560, 960, 1.04 + .04 * u_(T, t0, 2)); return rotulo_r(c, "¡AL POLO NORTE!", T, WW("L02", "polo") - .05, VERDE_N, CREMA, sz=104)

# ---------------------------------------------------------------- L03 · azotea; el sobre cuelga de una pinza, entre la ropa
@esc(S("L03") - .12)
def azotea3(T, t0):
    c = azotea(T); tendedero(c, T, 560, 1.4); e = ease(u_(T, t0, 1.6)); c = view(c, 540, 1100 - 200 * e, 1.0 + .08 * e)
    return rotulo_r(c, "LA AZOTEA", T, t0 + .2, ORO, OL, sz=120)
@esc(WW("L03", "pinza") - .12)
def pinza3(T, t0):
    c = fondo_sobre(T); c = sobre12(T, c, "reves", 1, swing(T, 5)); e = ease(u_(T, t0, 1.2)); c = view(c, 540, 560 + 100 * e, 2.0 - .4 * e)
    return rotulo_r(c, "UNA PINZA", T, WW("L03", "pinza") - .05, AZULC, CREMA, sz=104)
def ropa3(T, t0):
    c = azotea(T, 3); tendedero(c, T, 560, 2.0); x = 300 + 480 * ease(u_(T, t0, 1.8)); return view(c, x, 860, 1.45)

# ---------------------------------------------------------------- L04 · «¡El piecito mira para el otro lado!»
@esc(S("L04") - .12)
def piecito4(T, t0):
    c = fondo_sobre(T); c = sobre12(T, c, "reves", 1, swing(T, 3), pie_k=u_(T, WW("L04", "piecito"), .3)); c = view(c, 560, 860, 1.55 + .05 * u_(T, t0, 2))
    return rotulo_r(c, "¡MIRA PARA ALLÁ!", T, WW("L04", "otro") - .05, ROJO_N, CREMA)

# ---------------------------------------------------------------- L05 · la L es un palito y un piecito
@esc(S("L05") - .12)
def leccion5(T, t0):
    c = azotea(T, 18); oscuro(c, .25); d = ImageDraw.Draw(c); d.rounded_rectangle((180, 470, 900, 1290), 40, fill=CREMA, outline=OL, width=10)
    palito_card(c, T, WW("L05", "palito") - .05, WW("L05", "piecito") - .05)
    kk = pop(T, WW("L05", "palito") - .05, .22)
    if kk > 0: rotulo(c, "PALITO", 300, 860, 64, ORO, OL, -90, k=kk)
    kk = pop(T, WW("L05", "piecito") - .05, .22)
    if kk > 0: rotulo(c, "PIECITO", 690, 1030, 64, ROJO_N, CREMA, 0, k=kk)
    c = view(c, 540, 880, 1.02 + .03 * u_(T, t0, 2)); return rotulo_r(c, "LA L", T, t0 + .1, VERDE_N, CREMA, y=380, sz=110)
def dices5(T, t0):
    c = azotea(T, 8); nav(c, "concentra", 540, 860, 1.2, T); manos(c, 540, 1500, 260); return view(c, 540, 920, 1.06 + .05 * u_(T, t0, 1.2))

# ---------------------------------------------------------------- L06 · «Palito… piecito… ¡ay! ¡Me salió una jota!»
@esc(S("L06") - .12)
def escribe6(T, t0):
    u = u_(T, t0 + .2, T_J - t0 - .2); c = fondo_sobre(T); c = sobre12(T, c, "jota", u, swing(T, 2), mano=True); return view(c, 620, 820, 1.4)
@esc(T_J)
def jota6(T, t0):
    c = fondo_sobre(T); c = sobre12(T, c, "jota", 1, swing(T, 3), circ=u_(T, t0 + .1, .3)); c = view(c, 600, 800, 1.35 + .05 * u_(T, t0, 2))
    return rotulo_r(c, "¡UNA JOTA!", T, WW("L06", "jota") - .05, ROJO_N, CREMA, sz=124)

# ---------------------------------------------------------------- L07 · otra vez; el viento le mueve el sobre
@esc(S("L07") - .12)
def viento7(T, t0):
    c = azotea(T, 4); tendedero(c, T, 560, 4.0); viento9(c, T, t0, 1.2, 500, 1300); nav(c, "concentra", 400, 980, .9, T)
    c = view(c, 540, 960, 1.04); return rotulo_r(c, "¡EL VIENTO!", T, WW("L07", "viento") - .05, AZULC, CREMA, sz=116)
@esc(WW("L07", "le") - .1)
def mueve7(T, t0):
    c = fondo_sobre(T, 10); viento9(c, T, t0, 1.0, 500, 1400); c = sobre12(T, c, None, 0, 18 * math.sin(T * 5.5)); return view(c, 540, 860, 1.05)

# ---------------------------------------------------------------- L08 · «¡Quieto, sobre! Palito… ¡se me torció el pie!»
@esc(S("L08") - .12)
def quieto8(T, t0):
    c = azotea(T, 8); nav(c, "enojado", 540, 900, 1.15, T, "L08"); viento9(c, T, t0, .8, 500, 1300); c = view(c, 540, 940, 1.06 + .04 * u_(T, t0, 1.5))
    return rotulo_r(c, "¡QUIETO!", T, WW("L08", "quieto") - .05, ROJO_N, CREMA, sz=130)
@esc(WW("L08", "palito") - .12)
def torcido8(T, t0):
    u = u_(T, t0 + .1, T_TOR - t0 + .35); c = fondo_sobre(T); c = sobre12(T, c, "torcido", u, swing(T, 6), mano=u < 1, circ=u_(T, T_TOR + .4, .3)); c = view(c, 600, 840, 1.38)
    return rotulo_r(c, "¡PIE TORCIDO!", T, T_TOR + .3, ORO, OL, sz=110)

# ---------------------------------------------------------------- L09 · tercer intento: palito derecho, piecito a la derecha
@esc(S("L09") - .12)
def intento9(T, t0):
    c = azotea(T, 10); nav(c, "concentra", 540, 860, 1.25, T); c = view(c, 540, 900, 1.06 + .06 * u_(T, t0, 1.5)); return rotulo_r(c, "TERCER INTENTO", T, t0 + .2, VERDE_N, CREMA, sz=100)
@esc(WW("L09", "palito") - .12)
def escribe9(T, t0):
    u = u_(T, t0 + .1, T_OK - t0 - .1); c = fondo_sobre(T); g = u >= 1
    c = sobre12(T, c, "ok", u, swing(T, 1.5) * (1 - clamp(u)), mano=not g, glow=(T_OK + .05) if g else 0); c = view(c, 600, 840, 1.38)
    kk = pop(T, WW("L09", "derecho") - .05, .2)
    if kk > 0 and u < .55: rotulo(c, "DERECHO ↓", 556, 420, 86, ORO, OL, -3, k=kk)
    kk = pop(T, WW("L09", "derecha") - .05, .2)
    if kk > 0: rotulo(c, "A LA DERECHA →", 556, 420, 86, ROJO_N, CREMA, 3, k=kk)
    return c

# ---------------------------------------------------------------- L10 · «¡Ya! ¡POLO NORTE! ¡Solito!»
@esc(S("L10") - .12)
def polo10(T, t0):
    c = fondo_sobre(T); c = sobre12(T, c, "ok", 1, swing(T, 3), glow=t0); c = view(c, 540, 880, 1.0 + .06 * u_(T, t0, 1.5))
    return rotulo_r(c, "¡POLO NORTE!", T, WW("L10", "polo") - .05, VERDE_N, CREMA, sz=120)
@esc(WW("L10", "solito") - .45)
def solito10(T, t0):
    c = azotea(T, 6); tendedero(c, T, 560, 1.2, skip=("sab",)); hop = abs(math.sin((T - t0) * 8)) * 110; nav(c, "feliz", 540, 900 - hop, 1.0, T, "L10"); chispas(c, 540, 900, T, t0, 8, 380)
    c = view(c, 540, 980, 1.04); return rotulo_r(c, "¡SOLITO!", T, t0 + .1, ORO, OL, sz=130)

# ---------------------------------------------------------------- L11 · la sábana tendida se le pega a la espalda
@esc(S("L11") - .12)
def sabana11(T, t0):
    c = azotea(T, 4); tendedero(c, T, 560, 3.0, skip=("sab",)); viento9(c, T, t0, .9, 600, 1300)
    e = ease(u_(T, t0 + .2, 1.2)); sx_, sy_ = 1180 - 640 * e, 640 + 380 * e
    if e < 1:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); prenda(g, "sab", sx_, sy_, T, SAB, 2); c.alpha_composite(g.rotate(30 * (1 - e), center=(sx_, sy_)))
    else: capa(c, 540, 860, .9, T, 1, 1)
    nav(c, "susto" if e < 1 else "feliz", 540, 860, .9, T); c = view(c, 540, 1000, 1.02 + .04 * u_(T, t0, 2))
    return rotulo_r(c, "¡LA SÁBANA!", T, WW("L11", "sábana") - .05, AZULC, CREMA, sz=110)
@esc(WW("L11", "espalda") - .6)
def espalda11(T, t0):
    c = azotea(T, 8); capa(c, 540, 820, 1.2, T, 1, 1.2); nav(c, "travieso", 540, 820, 1.2, T); return view(c, 540, 1000, 1.08 + .06 * u_(T, t0, 1.5))

# ---------------------------------------------------------------- L12 · «¡Soy el superhéroe del correo!»
@esc(S("L12") - .12)
def heroe12(T, t0):
    c = azotea(T, 3); viento9(c, T, t0, 1.0, 500, 1300); e = ease(u_(T, t0, .5)); y = 1000 - 120 * e
    capa(c, 540, y, 1.0, T, 1, 1.6); nav(c, "feliz", 540, y, 1.0, T, "L12"); d = ImageDraw.Draw(c)
    d.ellipse((470, y + 330, 610, y + 470), fill=ORO, outline=OL, width=7); d.text((540, y + 400), "C", font=font(F_BAL, 100), fill=ROJO_N, anchor="mm")
    sobre_mini(c, 840, y + 160 - 40 * abs(math.sin(T * 6)), .3, T, 0, ang=-15)
    c = view(c, 540, 1000, 1.02 + .05 * u_(T, t0, 2)); return rotulo_r(c, "¡SÚPER CORREO!", T, WW("L12", "superhéroe") - .05, ROJO_N, CREMA, sz=110)

# ---------------------------------------------------------------- L13 · Tomás: «¡Yo sé qué le pediste a Santa! ¡Un perrito! ¡Vamos a tener perrito, primo!»
@esc(S("L13") - .12)
def tomas13(T, t0):
    c = azotea(T, 6); escalera(c, 200, 1180, 1.0); x = 200 + 340 * ease(u_(T, t0, .7)); tomas(c, "feliz", x, 860 - 40 * abs(math.sin(T * 10)) * (1 - u_(T, t0 + .7, .1)), 1.0, T, "L13")
    c = view(c, 520, 960, 1.04); return rotulo_r(c, "¡YO SÉ!", T, WW("L13", "sé") - .05, ORO, OL, sz=130)
@esc(WW("L13", "un") - .12)
def perrito13(T, t0):
    c = azotea(T, 10); tomas(c, "feliz", 300, 900, 1.05, T, "L13"); burbuja(c, 740, 700, 260, T, u_(T, t0, .3), (-1, 1)); perrito(c, 740, 680, .95, T, u_(T, t0 + .15, .3))
    c = view(c, 540, 940, 1.02 + .04 * u_(T, t0, 1.5)); return rotulo_r(c, "¡UN PERRITO!", T, WW("L13", "perrito") - .05, ROJO_N, CREMA, y=1180, sz=110)
@esc(WW("L13", "vamos") - .12)
def vamos13(T, t0):
    c = azotea(T, 6); tendedero(c, T, 560, 1.2, skip=("sab",)); hop = abs(math.sin((T - t0) * 9)) * 100
    capa(c, 360, 900, .78, T, 1, 1); nav(c, "neutral", 360, 900, .78, T); tomas(c, "feliz", 740, 880 - hop, .78, T, "L13"); return view(c, 540, 1020, 1.04 + .04 * u_(T, t0, 1.5))

# ---------------------------------------------------------------- L14 · la abuela, desde la escalera, apuesta que pidió un primo nuevo
@esc(S("L14") - .12)
def abuela14(T, t0):
    c = azotea(T, 8); escalera(c, 540, 1300, 1.2); e = ease(u_(T, t0, .9)); abuela(c, "sonrie", 540, 1180 - 300 * e, 1.05, T)
    c = view(c, 540, 1000, 1.06); return rotulo_r(c, "LA ABUELA", T, t0 + .2, VERDE_N, CREMA, sz=110)
@esc(WW("L14", "apuesta") - .12)
def primo14(T, t0):
    c = azotea(T, 10); abuela(c, "guino", 300, 880, 1.0, T); burbuja(c, 760, 720, 240, T, u_(T, t0, .3)); bebe(c, 760, 700, .9, T, u_(T, t0 + .15, .3))
    c = view(c, 540, 940, 1.02 + .04 * u_(T, t0, 1.5)); return rotulo_r(c, "¿UN PRIMO NUEVO?", T, WW("L14", "primo") - .05, ORO, OL, y=1190, sz=100)

# ---------------------------------------------------------------- L15 · Tomás, el chilpayate, brinca de gusto
@esc(S("L15") - .12)
def brinca15(T, t0):
    c = azotea(T, 4); tendedero(c, T, 560, 1.2, skip=("sab",)); hop = abs(math.sin((T - t0) * 9)) * 160; tomas(c, "feliz", 540, 900 - hop, .95, T)
    corazones(c, 540, 700, T, t0 + .3, 5, 31); c = view(c, 540, 1000, 1.04); return rotulo_r(c, "¡BRINCA DE GUSTO!", T, WW("L15", "brinca") - .05, ROJO_N, CREMA, sz=96)

# ---------------------------------------------------------------- L16 · Tomás: «¿Verdad que sí, Mateo? ¿Verdad que es perrito?»
@esc(S("L16") - .12)
def verdad16(T, t0):
    c = azotea(T, 12); tomas(c, "feliz", 540, 820, 1.35, T, "L16"); return view(c, 540, 860, 1.08 + .06 * u_(T, t0, 1.3))
@esc(WW("L16", "verdad", 1) - .12)
def mira16(T, t0):
    c = azotea(T, 8); capa(c, 330, 900, .82, T, 1, .8); nav(c, "neutral", 330, 900, .82, T); tomas(c, "feliz", 760, 880, .82, T, "L16")
    c = view(c, 560, 980, 1.04 + .05 * u_(T, t0, 1.5)); return rotulo_r(c, "¿ES PERRITO?", T, WW("L16", "perrito") - .05, ORO, OL, sz=110)

# ---------------------------------------------------------------- L17 · Mateo no contesta, solo sonríe… y tú sí viste la carta: no dice perrito
@esc(S("L17") - .12)
def calla17(T, t0):
    c = azotea(T, 12); calido(c, .4); nav(c, "timido", 540, 820, 1.4, T); c = view(c, 540, 860, 1.1 + .08 * u_(T, t0, 2))
    return rotulo_r(c, "…", T, WW("L17", "contesta") - .1, CREMA, OL, sz=120)
@esc(WW("L17", "solo") - .12)
def sonrie17(T, t0):
    c = azotea(T, 8); calido(c, .5); capa(c, 330, 900, .82, T, 1, .6); nav(c, "timido", 330, 900, .82, T); tomas(c, "feliz", 760, 880 - 30 * abs(math.sin(T * 8)), .82, T)
    corazones(c, 760, 760, T, t0 + .2, 4, 17); return view(c, 540, 980, 1.04 + .05 * u_(T, t0, 2))
@esc(WW("L17", "y") - .12)
def carta17(T, t0):
    c = azotea(T, 16); oscuro(c, .35); carta_hoy(c, 540, 830, .82, -3); c = view(c, 540, 900, 1.0 + .04 * u_(T, t0, 2))
    return rotulo_r(c, "NO DICE PERRITO", T, WW("L17", "no", 1) - .05, ROJO_N, CREMA, y=1230, sz=100)

# ---------------------------------------------------------------- L18 · Mateo mira al norte, con el sobre en el pecho
@esc(S("L18") - .12)
def norte18(T, t0):
    c = azotea(T, 3, tarde=1); calido(c, .6); capa(c, 470, 900, .95, T, 1, .5); nav(c, "neutral", 470, 900, .95, T)
    d = ImageDraw.Draw(c); d.rounded_rectangle((380, 1180, 560, 1300), 10, fill=(246, 236, 212), outline=OL, width=6); d.text((470, 1250), "POLO NORTE", font=font(F_BAL, 26), fill=VERDE_PD, anchor="mm")
    norte_flecha(c, 860, 640, .9, T, u_(T, WW("L18", "norte") - .05, .3)); c = view(c, 560, 1000, 1.02 + .06 * u_(T, t0, 2.6))
    return rotulo_r(c, "AL NORTE", T, WW("L18", "norte") - .05, ORO, OL, sz=110)

# ---------------------------------------------------------------- L19 · «Allá lo van a leer.» (también escrito en pantalla)
@esc(S("L19") - .12)
def leer19(T, t0):
    c = azotea(T, 14, tarde=1); oscuro(c, .3); calido(c, .5); d = ImageDraw.Draw(c); txt = "Allá lo van|a leer."
    n = int(len(txt) * clamp((T - t0 - .05) / max(.3, E("L19") - t0 - .05)) + .999); fnt = font(F_HAND, 170); a, _, b = txt[:n].partition("|")
    d.text((540, 760), a, font=fnt, fill=CREMA, anchor="mm", stroke_width=9, stroke_fill=OL)
    if b: d.text((540, 960), b, font=fnt, fill=ORO, anchor="mm", stroke_width=9, stroke_fill=OL)
    return view(c, 540, 900, 1.02 + .03 * u_(T, t0, 1.5))

# ---------------------------------------------------------------- L20 · el dilema + cierre
T_Q = S("L20") - .12; T_O = WW("L20", "o") - .12
def _chips(c, T, voto=False):
    k = pop(T, T_Q + .05, .25)
    if k > 0: rotulo(c, "LE DEJAS ILUSIÓN", 556, 385, 74, ORO, OL, -3, k=k)
    k = pop(T, T_O, .25)
    if k > 0: rotulo(c, "LE DICES LA VERDAD", 556, 500, 70, ROJO_N, CREMA, 3, k=k)
    if voto:
        k = pop(T, T_O + .5, .25)
        if k > 0: rotulo(c, "VOTA Y COMENTA", 556, 608, 58, VERDE_N, CREMA, -2, k=k)
@esc(T_Q)
def dilema20(T, t0):
    c = azotea(T, 6, tarde=1); calido(c, .5); capa(c, 330, 1120, .78, T, 1, .5); nav(c, "timido", 330, 1120, .78, T); tomas(c, "feliz", 760, 1100, .78, T)
    c = view(c, 540, 1100, 1.02 + .04 * u_(T, t0, 2)); _chips(c, T); return c
@esc(T_O)
def final20(T, t0):
    c = azotea(T, 10, tarde=1); calido(c, .6); capa(c, 540, 1120, 1.0, T, 1, .5); nav(c, "neutral", 540, 1120, 1.0, T); c = view(c, 540, 1100, 1.02 + .04 * u_(T, t0, 2)); _chips(c, T, voto=True); return c

DIA_T[:] = []
_BARRAS.clear()
CH[:] = [ch for ch in CH if ch[4] != "L19"]      # «Allá lo van a leer» ya va escrito en pantalla

SC.sort(key=lambda x: x[0])

SCENES = [(t, f) for t, f, s_ in SC]; SUAVES = {t for t, f, s_ in SC if s_}
IMPACTS = [.03, T_J + .05, T_TOR + .3, T_OK + .1]
