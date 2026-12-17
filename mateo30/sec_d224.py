
# ================================================================ DÍA 13 (224) — «PA» (la P con la A) · el comedor de la abuela, armando el nacimiento
NOCHES = 8; DIAS_FALTAN = 13; LETRAS_ON = "NADAPARAMÍ.TRAEAPA"
PARED_C, PARED_D = (250, 222, 160), (232, 196, 130)
MANTEL, MANTEL_D = (200, 50, 56), (160, 34, 40)
PAJA, PAJA_D, MADP, MADP_D = (240, 200, 100), (200, 154, 60), (150, 100, 60), (110, 70, 40)
ORO_P, ORO_PD = (250, 200, 60), (200, 150, 30)
def rotulo_r(c, txt, T, t, bg, fg, y=420, sz=100, rot=-3):
    k = pop(T, t, .22)
    if k > 0: rotulo(c, txt, 556, y, sz, bg, fg, rot, k=k)
    return c
def burbuja(c, x, y, r, T, k=1.0, cola=(-1, 1)):
    if k <= 0: return
    r *= back(clamp(k)); d = ImageDraw.Draw(c); d.ellipse((x - r, y - r * .85, x + r, y + r * .85), fill=CREMA, outline=OL, width=8)
    for i, rr in enumerate((34, 22, 14)): bx = x + cola[0] * (r * .6 + i * 46); by = y + cola[1] * (r * .8 + i * 54); d.ellipse((bx - rr * k, by - rr * k, bx + rr * k, by + rr * k), fill=CREMA, outline=OL, width=6)
def perrito(c, x, y, s, T, k=1.0):
    if k <= 0: return
    s *= back(clamp(k)); d = ImageDraw.Draw(c); MAR, MAR_D = (214, 160, 100), (170, 116, 66)
    d.ellipse((x - 150 * s, y + 60 * s, x + 150 * s, y + 260 * s), fill=MAR, outline=OL, width=7)
    for sx_ in (-1, 1): d.ellipse((x + sx_ * 150 * s - 50 * s, y - 120 * s, x + sx_ * 150 * s + 50 * s, y + 60 * s), fill=MAR_D, outline=OL, width=7)
    d.ellipse((x - 130 * s, y - 150 * s, x + 130 * s, y + 110 * s), fill=MAR, outline=OL, width=7)
    for sx_ in (-1, 1): d.ellipse((x + sx_ * 50 * s - 16 * s, y - 50 * s, x + sx_ * 50 * s + 16 * s, y - 14 * s), fill=OL)
    d.ellipse((x - 26 * s, y + 4 * s, x + 26 * s, y + 38 * s), fill=OL); d.arc((x - 40 * s, y + 20 * s, x, y + 60 * s), 0, 160, fill=OL, width=5); d.arc((x, y + 20 * s, x + 40 * s, y + 60 * s), 20, 180, fill=OL, width=5)

# ---- el comedor: pared amarilla con papel picado, ventana de noche, mantel rojo; el nacimiento a medio armar
@lru_cache(4)
def _comedor(blur=0):
    im = Image.new("RGBA", (W, H), PARED_C + (255,)); d = ImageDraw.Draw(im); r = random.Random(1324)
    for x in range(0, W, 120): d.rectangle((x, 0, x + 60, 1240), fill=PARED_D)
    d.rounded_rectangle((640, 420, 1000, 900), 20, fill=(30, 40, 90), outline=MADP_D, width=18); d.line((820, 430, 820, 890), fill=MADP_D, width=12); d.line((650, 660, 990, 660), fill=MADP_D, width=12)
    for i in range(30): x, y = r.randint(660, 980), r.randint(440, 880); d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(255, 250, 220))
    d.ellipse((880, 470, 950, 540), fill=(250, 240, 200))
    d.rectangle((120, 500, 440, 800), fill=(200, 170, 120), outline=MADP_D, width=14); d.rectangle((150, 530, 410, 770), fill=(120, 170, 210)); d.polygon([(150, 770), (260, 640), (330, 720), (410, 620), (410, 770)], fill=(90, 150, 90))
    cols = ((240, 80, 120), (60, 170, 230), (250, 200, 50), (120, 200, 90), (180, 100, 220))
    for j, y0 in enumerate((150, 300)):
        P = [(x, y0 + 40 * math.sin(PI_ * x / W)) for x in range(0, W + 1, 20)]; d.line(P, fill=OL, width=4)
        for i in range(9):
            x = 30 + i * 125 + j * 60; y = y0 + 40 * math.sin(PI_ * x / W); col = cols[(i + j) % 5]
            d.polygon([(x - 46, y), (x + 46, y), (x + 46, y + 92), (x + 30, y + 110), (x + 15, y + 92), (x, y + 110), (x - 15, y + 92), (x - 30, y + 110), (x - 46, y + 92)], fill=col, outline=OL)
            d.ellipse((x - 14, y + 34, x + 14, y + 62), fill=PARED_C)
    d.rectangle((0, 1240, W, H), fill=MANTEL); d.rectangle((0, 1240, W, 1262), fill=MANTEL_D)
    for x in range(-40, W, 90): d.polygon([(x, 1262), (x + 45, 1300), (x + 90, 1262)], fill=(250, 240, 220))
    for i in range(14): x, y = r.randint(0, W), r.randint(1320, H); d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=MANTEL_D)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return im
def comedor(T, blur=0): return _comedor(blur).copy()
def pesebre(c, x, y, s, T, star_k=0.0, star_y=None, figuras=True):
    """El nacimiento: casita de madera con techo de paja, musgo, María, José y el niño en su cunita; la estrella dorada arriba."""
    d = ImageDraw.Draw(c)
    d.ellipse((x - 330 * s, y - 40 * s, x + 330 * s, y + 70 * s), fill=(90, 160, 80), outline=OL, width=6)
    for sx_ in (-1, 1): d.rectangle((x + sx_ * 230 * s - 18 * s, y - 330 * s, x + sx_ * 230 * s + 18 * s, y), fill=MADP, outline=OL, width=6)
    d.rectangle((x - 230 * s, y - 330 * s, x + 230 * s, y - 10 * s), fill=(120, 80, 50)); d.rectangle((x - 210 * s, y - 310 * s, x + 210 * s, y - 10 * s), fill=(90, 60, 40))
    d.polygon([(x - 300 * s, y - 300 * s), (x, y - 470 * s), (x + 300 * s, y - 300 * s)], fill=PAJA, outline=OL); d.line([(x - 300 * s, y - 300 * s), (x, y - 470 * s), (x + 300 * s, y - 300 * s), (x - 300 * s, y - 300 * s)], fill=OL, width=7)
    for i in range(9): xx = x - 240 * s + i * 60 * s; d.line((xx, y - 300 * s, xx + 30 * s, y - 330 * s - (1 - abs(i - 4) / 4) * 120 * s), fill=PAJA_D, width=5)
    if figuras:
        def fig(fx, col, vel):
            d.polygon([(fx - 60 * s, y - 10 * s), (fx + 60 * s, y - 10 * s), (fx + 38 * s, y - 170 * s), (fx - 38 * s, y - 170 * s)], fill=col, outline=OL); d.line([(fx - 60 * s, y - 10 * s), (fx - 38 * s, y - 170 * s), (fx + 38 * s, y - 170 * s), (fx + 60 * s, y - 10 * s)], fill=OL, width=5)
            d.ellipse((fx - 38 * s, y - 250 * s, fx + 38 * s, y - 170 * s), fill=PIEL, outline=OL, width=5); d.pieslice((fx - 46 * s, y - 262 * s, fx + 46 * s, y - 180 * s), 180, 360, fill=vel, outline=OL, width=5)
        fig(x - 140 * s, (90, 140, 220), (240, 240, 250)); fig(x + 140 * s, (150, 110, 70), (120, 80, 50))
        d.rounded_rectangle((x - 70 * s, y - 70 * s, x + 70 * s, y - 10 * s), 10, fill=PAJA_D, outline=OL, width=5); d.ellipse((x - 30 * s, y - 110 * s, x + 30 * s, y - 58 * s), fill=PIEL, outline=OL, width=5)
        d.ellipse((x - 60 * s, y - 80 * s, x + 50 * s, y - 40 * s), fill=(250, 250, 250), outline=OL, width=4)
    if star_k > 0:
        sy = y - 520 * s if star_y is None else star_y; k = back(clamp(star_k)); estrella(c, x, sy, 62 * s * k, ORO_P, 0)
        if star_k >= 1: chispas(c, x, sy, T, T - .3, 5, 120 * s)
def dulce(c, x, y, s, col, rot=0):
    g = Image.new("RGBA", (int(300 * s) + 20, int(160 * s) + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(g); cx, cy = g.width / 2, g.height / 2
    for sx_ in (-1, 1): d.polygon([(cx + sx_ * 60 * s, cy), (cx + sx_ * 140 * s, cy - 50 * s), (cx + sx_ * 140 * s, cy + 50 * s)], fill=col, outline=OL)
    d.ellipse((cx - 75 * s, cy - 55 * s, cx + 75 * s, cy + 55 * s), fill=col, outline=OL, width=max(3, int(6 * s))); d.arc((cx - 50 * s, cy - 36 * s, cx + 30 * s, cy + 10 * s), 200, 300, fill=(255, 255, 255), width=max(3, int(8 * s)))
    paste_rot(c, g, x, y, 1.0, rot)
DULCES = ((240, 80, 120), (80, 180, 240), (120, 210, 90))
def bolillo(c, x, y, s):
    d = ImageDraw.Draw(c); d.ellipse((x - 150 * s, y - 70 * s, x + 150 * s, y + 70 * s), fill=(226, 160, 80), outline=OL, width=7); d.arc((x - 100 * s, y - 40 * s, x + 100 * s, y + 30 * s), 200, 340, fill=(170, 110, 50), width=8)
def pato(c, x, y, s):
    d = ImageDraw.Draw(c); A = (250, 214, 60); d.ellipse((x - 140 * s, y - 40 * s, x + 120 * s, y + 120 * s), fill=A, outline=OL, width=7); d.ellipse((x + 20 * s, y - 160 * s, x + 160 * s, y - 20 * s), fill=A, outline=OL, width=7)
    d.polygon([(x + 150 * s, y - 100 * s), (x + 230 * s, y - 80 * s), (x + 150 * s, y - 60 * s)], fill=(250, 140, 40), outline=OL); d.ellipse((x + 90 * s, y - 120 * s, x + 114 * s, y - 96 * s), fill=OL); d.arc((x - 80 * s, y, x + 40 * s, y + 80 * s), 200, 340, fill=(220, 180, 40), width=7)
def paleta(c, x, y, s, T):
    d = ImageDraw.Draw(c); d.line((x, y + 60 * s, x, y + 330 * s), fill=(250, 250, 250), width=int(22 * s)); d.line((x, y + 60 * s, x, y + 330 * s), fill=OL, width=3)
    d.ellipse((x - 130 * s, y - 190 * s, x + 130 * s, y + 70 * s), fill=(240, 90, 130), outline=OL, width=7)
    for i in range(3): r = (110 - i * 34) * s; d.arc((x - r, y - 60 * s - r, x + r, y - 60 * s + r), 30 * i + T * 90, 30 * i + 250 + T * 90, fill=(255, 220, 230), width=int(14 * s))
def lupa(c, x, y, s):
    d = ImageDraw.Draw(c); d.line((x + 90 * s, y + 90 * s, x + 230 * s, y + 230 * s), fill=MADP_D, width=int(36 * s)); d.ellipse((x - 120 * s, y - 120 * s, x + 120 * s, y + 120 * s), fill=(200, 230, 255, 120), outline=(90, 90, 100), width=int(18 * s))
def reloj(c, x, y, s, T):
    d = ImageDraw.Draw(c); d.ellipse((x - 170 * s, y - 170 * s, x + 170 * s, y + 170 * s), fill=CREMA, outline=MADP_D, width=int(22 * s))
    for i in range(12): a = i * PI_ / 6; d.line((x + 130 * s * math.sin(a), y - 130 * s * math.cos(a), x + 150 * s * math.sin(a), y - 150 * s * math.cos(a)), fill=OL, width=6)
    m = 50 + 2 * (T % 1.0); a = m / 60 * 2 * PI_; d.line((x, y, x + 120 * s * math.sin(a), y - 120 * s * math.cos(a)), fill=OL, width=10)
    a = (7 + m / 60) / 12 * 2 * PI_; d.line((x, y, x + 80 * s * math.sin(a), y - 80 * s * math.cos(a)), fill=OL, width=14); d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=ROJO_N)
def p_plasti(c, x, y, s, T, k=1.0):
    """La P de plastilina dorada: un churrito de palito y su panza."""
    if k <= 0: return
    s *= back(clamp(k)); d = ImageDraw.Draw(c); w = int(46 * s)
    pal = [(x - 60 * s, y + 140 * s), (x - 60 * s, y - 140 * s)]; pz = [(x - 60 * s + 120 * s * math.sin(PI_ * i / 16), y - 140 * s + 70 * s * (1 - math.cos(PI_ * i / 16))) for i in range(17)]
    for P in (pal, pz): d.line(P, fill=OL, width=w + 12, joint="curve")
    for P in (pal, pz): d.line(P, fill=ORO_P, width=w, joint="curve")
    for P in (pal, pz): d.line([(px - 8 * s, py - 8 * s) for px, py in P], fill=(255, 240, 170), width=max(3, int(w * .25)), joint="curve")
    for px, py in (pal[0], pal[-1], pz[-1]): d.ellipse((px - w / 2, py - w / 2, px + w / 2, py + w / 2), fill=ORO_P)
def nariz_oro(c, hx, hy, s, T):
    d = ImageDraw.Draw(c); x, y = hx - 9 * s, hy + 66 * s; r = 30 * s * (1 + .05 * math.sin(T * 9))
    d.ellipse((x - r, y - r * .9, x + r, y + r * .9), fill=ORO_P, outline=OL, width=max(3, int(5 * s))); d.ellipse((x - r * .5, y - r * .6, x - r * .05, y - r * .2), fill=(255, 245, 190))
def manos_tapa(c, cx, cy, s):
    """Las dos manos de Mateo tapando la hoja (palmas abajo, mangas del suéter)."""
    d = ImageDraw.Draw(c)
    for sx_ in (-1, 1):
        x = cx + sx_ * 180 * s; d.rounded_rectangle((x - 90 * s, cy + 120 * s, x + 90 * s, cy + 420 * s), 30 * s, fill=(200, 40, 50), outline=OL, width=7)
        d.rectangle((x - 90 * s, cy + 120 * s, x + 90 * s, cy + 160 * s), fill=CREMA, outline=OL, width=6)
        d.rounded_rectangle((x - 110 * s, cy - 70 * s, x + 110 * s, cy + 140 * s), 70 * s, fill=PIEL, outline=OL, width=7)
        for j in range(4): fx = x - 84 * s + j * 56 * s; d.rounded_rectangle((fx - 24 * s, cy - 170 * s + abs(j - 1.5) * 18 * s, fx + 24 * s, cy - 30 * s), 24 * s, fill=PIEL, outline=OL, width=6)
        tx0, tx1 = sorted((x - sx_ * 150 * s, x - sx_ * 90 * s)); d.rounded_rectangle((tx0 - 26 * s, cy - 40 * s, tx1 + 26 * s, cy + 60 * s), 26 * s, fill=PIEL, outline=OL, width=6)

# ---- la carta: la del Día 10 (TRAE A P) + la A suelta de hoy, que luego se borra y se vuelve a escribir pegadita a la P
A_FAR = LN("A", 610, SUELO_Y, GH, 96, 7041); A_NEW = LN("A", 478, SUELO_Y, GH, 96, 7042)
def carta_pa(T, far=1.0, new_u=0.0, p_u=0.0, mano=False, glow=0.0, corazon=0.0):
    c = carta13(T, messy=0, at=3).crop((0, 0, W, H)); tip = None
    if far > 0:
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); grafito(L, [(s_, 1) for s_ in A_FAR], 18, ROJO_L)
        if far < 1: L.putalpha(L.getchannel("A").point(lambda v: int(v * far)))
        c.alpha_composite(L)
    if p_u > 0:
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); n = len(P3); items = [(s_, clamp(p_u * n - i)) for i, s_ in enumerate(P3)]; grafito(L, items, 22, ROJO_L); c.alpha_composite(L)
        for s_, uu in items:
            if 0 < uu < 1: tip = parcial(s_, uu)[-1]
    if new_u > 0:
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); n = len(A_NEW); items = [(s_, clamp(new_u * n - i)) for i, s_ in enumerate(A_NEW)]; grafito(L, items, 22, ROJO_L)
        if glow > 0: c.alpha_composite(L.filter(ImageFilter.GaussianBlur(12)))
        c.alpha_composite(L)
        for s_, uu in items:
            if 0 < uu < 1: tip = parcial(s_, uu)[-1]
    if corazon > 0:
        k = back(clamp(corazon)); d = ImageDraw.Draw(c); hx, hy = 428, SUELO_Y - 150; r = 26 * k
        d.ellipse((hx - 2 * r, hy - r, hx, hy + r), fill=(240, 80, 120)); d.ellipse((hx, hy - r, hx + 2 * r, hy + r), fill=(240, 80, 120)); d.polygon([(hx - 2 * r, hy + 2), (hx + 2 * r, hy + 2), (hx, hy + 2.4 * r)], fill=(240, 80, 120))
    if glow > 0: chispas(c, 430, SUELO_Y - 55, T, glow, 6, 200)
    if mano and tip is not None: mano_crayon(c, tip, T, .72, gira=-40, col=ROJO_L, cold=(150, 26, 30))
    return c
@lru_cache(2)
def _carta_mesa(far):
    return carta13(0, messy=0, at=3).crop((96, 548, 986, 1316)) if far else carta_pa(0, 0, 1).crop((96, 548, 986, 1316))
def carta_mesa(c, cx, cy, s, rot, far=1):
    im = _carta_mesa(far); sh = Image.new("RGBA", im.size, (40, 30, 20, 0)); sh.putalpha(im.getchannel("A").point(lambda v: v * 90 // 255)); paste_rot(c, sh, cx + 18 * s, cy + 26 * s, s, rot); paste_rot(c, im, cx, cy, s, rot)
    if far:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); grafito(g, [(s_, 1) for s_ in A_FAR], 18, ROJO_L); im2 = g.crop((96, 548, 986, 1316)); paste_rot(c, im2, cx, cy, s, rot)

# ================================================================ tiempos
T_ESC = S("L10") + .25; T_JUNTA = WW("L10", "esta") - .1
# ---------------------------------------------------------------- L01 · tu mamá leyó en voz alta la carta… y casi adivina
@esc(0)
def gancho1(T, t0):
    c = comedor(T, 4); pesebre(c, 860, 1330, .55, T)
    abuela(c, "sorpresa", 400, 820, .95, T); carta_mesa(c, 430, 1260, .42, 8 * math.sin(T * 3)); lupa(c, 470, 1180 + 20 * math.sin(T * 4), .9)
    hop = abs(math.sin(T * 9)) * 70; nav(c, "susto", 860, 980 - hop, .62, T)
    c = view(c, 540, 1000, 1.04 + .04 * u_(T, 0, 2)); rotulo(c, "¡LA ABUELA LEE LA CARTA!", 548, 420, 70, ROJO_N, CREMA, -3, k=pop(T, -.3, .2)); return c
@esc(WW("L01", "casi") - .12)
def adivina1(T, t0):
    c = comedor(T, 12); nav(c, "susto", 540, 820, 1.3, T); c = view(c, 540, 860, 1.06 + .06 * u_(T, t0, 1.5))
    return rotulo_r(c, "¡CASI ADIVINA!", T, WW("L01", "adivina") - .05, ORO, OL, sz=110)
# ---------------------------------------------------------------- L02 · abuela: «A ver… TRAE A PA… ¿Trae a pan? ¿Quieres pan, mijo?»
@esc(S("L02") - .12)
def lee2(T, t0):
    c = carta_pa(T); x = 200 + 420 * clamp((T - WW("L02", "trae")) / max(.4, WW("L02", "pa") + .3 - WW("L02", "trae"))); y = 1180 if T < WW("L02", "a", 1) else 1300
    y = 1155 if T < WW("L02", "a", 1) - .05 else 1300
    lupa(c, x, y, .8); return view(c, 420, 1150, 1.6)
@esc(WW("L02", "trae", 1) - .12)
def duda2(T, t0):
    c = comedor(T, 10); abuela(c, "habla", 540, 820, 1.25, T, "L02"); carta_mesa(c, 540, 1560, .55, 6, far=1); c = view(c, 540, 900, 1.06 + .05 * u_(T, t0, 1.4))
    return rotulo_r(c, "¿TRAE A PAN?", T, WW("L02", "pan") - .05, ORO, OL, y=420, sz=118)
@esc(WW("L02", "quieres") - .12)
def pan2(T, t0):
    c = comedor(T, 10); abuela(c, "habla", 540, 820, 1.2, T, "L02"); bolillo(c, 760, 1400 - 30 * math.sin(T * 5), .9); return view(c, 540, 900, 1.04 + .05 * u_(T, t0, 1.5))
# ---------------------------------------------------------------- L03 · «¡No, abuela! ¡No leas! ¡No es pan!»
@esc(S("L03") - .12)
def no3(T, t0):
    c = comedor(T, 10); nav(c, "enojado", 540, 840, 1.25, T, "L03"); c = view(c, 540, 900, 1.06 + .06 * u_(T, t0, 2)); return rotulo_r(c, "¡NO LEAS!", T, WW("L03", "leas") - .05, ROJO_N, CREMA, sz=130)
# ---------------------------------------------------------------- L04 · Mateo tapa la hoja con las dos manos
@esc(S("L04") - .12)
def tapa4(T, t0):
    c = comedor(T, 6); carta_mesa(c, 540, 1180, .9, -2); e = ease(u_(T, t0 + .15, .35)); manos_tapa(c, 540, 1060 + 600 * (1 - e), 1.35)
    c = view(c, 540, 1080, 1.02 + .04 * u_(T, t0, 2)); return rotulo_r(c, "¡TAPADA!", T, WW("L04", "manos") - .05, ROJO_N, CREMA, sz=120)
# ---------------------------------------------------------------- L05 · «¡Mira, mami! ¡Tengo plastilina de oro en la nariz! ¡Hice una P!»
@esc(S("L05") - .12)
def nariz5(T, t0):
    c = comedor(T, 10); hx, hy, s = 540, 800, 1.3; nav(c, "feliz", hx, hy, s, T, "L05"); nariz_oro(c, hx, hy, s, T); chispas(c, hx, hy + 80, T, t0 + .3, 4, 160)
    return view(c, 540, 860, 1.08 + .06 * u_(T, t0, 2))
@esc(WW("L05", "nariz") - .2)
def nariz5b(T, t0):
    c = comedor(T, 14); hx, hy, s = 540, 640, 2.2; nav(c, "feliz", hx, hy, s, T, "L05"); nariz_oro(c, hx, hy, s, T); chispas(c, hx, hy + 140, T, t0, 5, 240)
    return rotulo_r(c, "¡NARIZ DE ORO!", T, WW("L05", "nariz") - .05, ORO, OL, y=420, sz=110)
@esc(WW("L05", "hice") - .12)
def p5(T, t0):
    c = comedor(T, 14); oscuro(c, .15); d = ImageDraw.Draw(c); d.rounded_rectangle((300, 1000, 780, 1300), 120, fill=PIEL, outline=OL, width=8)
    p_plasti(c, 560, 820, 1.4, T, u_(T, t0, .3)); chispas(c, 540, 820, T, t0 + .2, 6, 260); c = view(c, 540, 900, 1.02 + .04 * u_(T, t0, 1.2)); return rotulo_r(c, "¡UNA P!", T, t0 + .1, ROJO_N, CREMA, sz=130)
# ---------------------------------------------------------------- L06 · Tomás sigue esperando su perrito y pide pan también
@esc(S("L06") - .12)
def tomas6(T, t0):
    c = comedor(T, 8); tomas(c, "feliz", 330, 900, 1.0, T); burbuja(c, 770, 700, 230, T, u_(T, t0 + .1, .3)); perrito(c, 770, 680, .8, T, u_(T, t0 + .25, .3))
    c = view(c, 540, 960, 1.02 + .04 * u_(T, t0, 2)); return rotulo_r(c, "SU PERRITO…", T, WW("L06", "perrito") - .05, ORO, OL, y=1190, sz=100)
@esc(WW("L06", "pide") - .12)
def pan6(T, t0):
    c = comedor(T, 8); tomas(c, "travieso", 540, 880, 1.05, T); bolillo(c, 540, 1420 - 60 * ease(u_(T, t0, .4)), 1.0); c = view(c, 540, 960, 1.04)
    return rotulo_r(c, "¡Y PAN!", T, WW("L06", "pan") - .05, ROJO_N, CREMA, sz=130)
# ---------------------------------------------------------------- L07 · abuela: «Pues si no es pan… ¿qué dice ahí?»
@esc(S("L07") - .12)
def dice7(T, t0):
    c = comedor(T, 10); abuela(c, "sorpresa", 540, 820, 1.2, T, "L07"); c = view(c, 540, 880, 1.06 + .06 * u_(T, t0, 2)); return rotulo_r(c, "¿QUÉ DICE AHÍ?", T, WW("L07", "dice") - .05, AZULC, CREMA, sz=110)
# ---------------------------------------------------------------- L08 · le señalas las dos letras: la P con la A suena PA
@esc(S("L08") - .12)
def senala8(T, t0):
    c = carta_pa(T); tp = WW("L08", "p"); ta = WW("L08", "a")
    tip = (380, SUELO_Y + 30) if T < ta - .1 else (610, SUELO_Y + 30); e = ease(u_(T, t0, .3)); dedo_mama(c, (tip[0], tip[1] + 300 * (1 - e)), T, .8)
    d = ImageDraw.Draw(c)
    if T > tp - .05: d.ellipse((380 - 70, SUELO_Y - 140, 380 + 70, SUELO_Y + 20), outline=ORO, width=10)
    if T > ta - .05: d.ellipse((610 - 70, SUELO_Y - 140, 610 + 70, SUELO_Y + 20), outline=ORO, width=10)
    return view(c, 480, 1170, 1.7)
@esc(WW("L08", "suena") - .12)
def suena8(T, t0):
    c = comedor(T, 18); oscuro(c, .25); d = ImageDraw.Draw(c); d.rounded_rectangle((140, 560, 940, 1260), 40, fill=CREMA, outline=OL, width=10)
    f = font(F_BAL, 260); kp, ka, kk = (pop(T, t0 + dt, .2) for dt in (0, .25, .5))
    if kp > 0: d.text((310, 800), "P", font=f, fill=ROJO_L, anchor="mm")
    if ka > 0: d.text((540, 800), "+A", font=f, fill=AZULC, anchor="mm")
    if kk > 0: d.text((540, 1090), "= PA", font=font(F_BAL, 230), fill=VERDE_N, anchor="mm")
    return view(c, 540, 900, 1.0 + .04 * u_(T, t0, 1.5))
# ---------------------------------------------------------------- L09 · «P… A… ¡PA! ¡Como pato! ¡Como paleta!»
@esc(S("L09") - .12)
def pa9(T, t0):
    c = comedor(T, 10); nav(c, "concentra", 540, 860, 1.15, T, "L09"); f = font(F_BAL, 190); d = ImageDraw.Draw(c)
    for txt, x, w_, col in (("P", 220, "p", ROJO_L), ("A", 860, "a", AZULC)):
        k = pop(T, WW("L09", w_) - .05, .2)
        if k > 0: d.text((x, 700), txt, font=f, fill=col, anchor="mm", stroke_width=8, stroke_fill=OL)
    c = view(c, 540, 920, 1.04); return rotulo_r(c, "¡PA!", T, WW("L09", "pa") - .05, ORO, OL, sz=150)
@esc(WW("L09", "pato") - .15)
def pato9(T, t0):
    c = comedor(T, 16); oscuro(c, .2); pato(c, 500, 900 + 20 * math.sin(T * 8), 1.6); c = view(c, 540, 900, 1.02); return rotulo_r(c, "PA-TO", T, t0 + .05, ORO, OL, y=1200, sz=130)
@esc(WW("L09", "paleta") - .15)
def paleta9(T, t0):
    c = comedor(T, 16); oscuro(c, .2); paleta(c, 540, 860, 1.7, T); c = view(c, 540, 900, 1.02); return rotulo_r(c, "PA-LE-TA", T, t0 + .05, ROJO_N, CREMA, y=1240, sz=124)
# ---------------------------------------------------------------- L10 · escribe PA otra vez, despacito; las dos letras se dan la mano
@esc(S("L10") - .12)
def escribe10(T, t0):
    far = 1 - u_(T, t0 + .05, .3); p_u = u_(T, T_ESC, .8); a_u = u_(T, T_ESC + .9, T_JUNTA - T_ESC - .9)
    c = carta_pa(T, far=far, new_u=a_u, p_u=p_u, mano=p_u < 1 or a_u < 1); c = view(c, 450, 1150, 1.75)
    return rotulo_r(c, "DESPACITO", T, WW("L10", "despacito") - .05, VERDE_N, CREMA, y=420, sz=100)
@esc(T_JUNTA)
def mano10(T, t0):
    c = carta_pa(T, far=0, new_u=1, p_u=1, glow=t0, corazon=u_(T, WW("L10", "mano") - .1, .3)); c = view(c, 440, 1150, 1.9 - .15 * u_(T, t0, 1.5))
    return rotulo_r(c, "¡SE DAN LA MANO!", T, WW("L10", "mano") - .05, ORO, OL, y=420, sz=100)
# ---------------------------------------------------------------- L11 · abuela: «Trae a PA… ¡Ay, mijo, creo que ya sé!»
@esc(S("L11") - .12)
def lee11(T, t0):
    c = comedor(T, 8); abuela(c, "habla", 540, 760, 1.0, T, "L11"); carta_mesa(c, 540, 1440, .62, 3, far=0); return view(c, 540, 1000, 1.02 + .05 * u_(T, t0, 1.6))
@esc(WW("L11", "ay") - .12)
def yase11(T, t0):
    c = comedor(T, 12); abuela(c, "guino" if not talk("L11", T) else "habla", 540, 820, 1.3, T, "L11"); c = view(c, 540, 880, 1.08 + .06 * u_(T, t0, 1.5))
    return rotulo_r(c, "¡CREO QUE YA SÉ!", T, WW("L11", "creo") - .05, ORO, OL, sz=104)
# ---------------------------------------------------------------- L12 · «¡Ni modo, abuela! ¡Es secreto!»
@esc(S("L12") - .12)
def secreto12(T, t0):
    c = comedor(T, 10); nav(c, "travieso", 540, 840, 1.25, T, "L12"); c = view(c, 540, 900, 1.06 + .06 * u_(T, t0, 1.6)); return rotulo_r(c, "¡ES SECRETO!", T, WW("L12", "secreto") - .05, ROJO_N, CREMA, sz=120)
# ---------------------------------------------------------------- L13 · esconde la carta bajo el pesebre; pone él solito la estrella dorada junto al niño
@esc(S("L13") - .12)
def esconde13(T, t0):
    c = comedor(T, 6); e = ease(u_(T, t0 + .2, 1.0)); carta_mesa(c, 540 + 0 * e, 1500 - 220 * e, .5, -4, far=0); pesebre(c, 540, 1330, 1.0, T)
    c = view(c, 540, 1080, 1.02 + .04 * u_(T, t0, 2)); return rotulo_r(c, "BAJO EL PESEBRE", T, WW("L13", "pesebre") - .05, VERDE_N, CREMA, sz=100)
@esc(WW("L13", "luego") - .12)
def estrella13(T, t0):
    c = comedor(T, 6); pesebre(c, 540, 1330, 1.0, T, 0); e = ease(u_(T, t0 + .2, 1.1)); sy = 380 + (1330 - 520 - 380) * e
    estrella(c, 540, sy, 62, ORO_P, 0); chispas(c, 540, sy - 40, T, t0 + .1, 3, 90) if e < 1 else None
    if e >= 1: chispas(c, 540, sy, T, t0 + 1.3, 6, 160)
    c = view(c, 540, 1000, 1.08); return rotulo_r(c, "¡ÉL SOLITO!", T, WW("L13", "solito") - .05, ORO, OL, y=1500, sz=100)
@esc(WW("L13", "estrella") - .12)
def nino13(T, t0):
    c = comedor(T, 6); pesebre(c, 540, 1330, 1.0, T, 1); c = view(c, 540, 1100, 1.5 + .1 * u_(T, t0, 1.5)); return c
# ---------------------------------------------------------------- L14 · abuela: «Ten, mi rey. Unos dulces, por guardar tan bien tu secreto.»
@esc(S("L14") - .12)
def dulces14(T, t0):
    c = comedor(T, 10); abuela(c, "habla", 400, 820, 1.05, T, "L14"); d = ImageDraw.Draw(c); d.ellipse((620, 1180, 1000, 1340), fill=(240, 240, 250), outline=OL, width=8)
    for i, col in enumerate(DULCES * 2): dulce(c, 680 + (i % 3) * 110, 1220 + (i // 3) * 50, .5, col, 20 * i)
    c = view(c, 540, 960, 1.04 + .05 * u_(T, t0, 2)); return rotulo_r(c, "¡DULCES!", T, WW("L14", "dulces") - .05, ROJO_N, CREMA, sz=130)
@esc(WW("L14", "por") - .12)
def recibe14(T, t0):
    c = comedor(T, 10); nav(c, "feliz", 540, 820, 1.25, T); corazones(c, 540, 640, T, t0 + .2, 4, 41); return view(c, 540, 880, 1.06 + .05 * u_(T, t0, 2))
# ---------------------------------------------------------------- L15 · faltan diez minutos para la cena; ya tiene tres dulces en la mano, y te mira
@esc(S("L15") - .12)
def reloj15(T, t0):
    c = comedor(T, 8); reloj(c, 540, 800, 1.6, T); c = view(c, 540, 860, 1.04 + .05 * u_(T, t0, 1.5)); return rotulo_r(c, "10 MIN PARA LA CENA", T, WW("L15", "diez") - .05, AZULC, CREMA, y=420, sz=90)
@esc(WW("L15", "mateo") - .12)
def tres15(T, t0):
    c = comedor(T, 14); oscuro(c, .1); d = ImageDraw.Draw(c); d.rounded_rectangle((240, 900, 840, 1360), 160, fill=PIEL, outline=OL, width=9)
    for i, col in enumerate(DULCES):
        k = pop(T, t0 + .1 + i * .3, .2)
        if k > 0: dulce(c, 380 + i * 160, 1060 - 30 * (i == 1), .9 * k, col, -15 + 15 * i)
    return view(c, 540, 1060, 1.04 + .04 * u_(T, t0, 1.5))
def mira15(T, t0):
    c = comedor(T, 12); calido(c, .35); nav(c, "timido", 540, 800, 1.35, T); c = view(c, 540, 860, 1.1 + .06 * u_(T, t0, 1.5)); return c
# ---------------------------------------------------------------- L16 · «¿Sí puedo, mami?»
@esc(S("L16") - .12)
def puedo16(T, t0):
    c = comedor(T, 12); calido(c, .4); nav(c, "timido", 540, 760, 1.3, T, "L16")
    for i, col in enumerate(DULCES): dulce(c, 420 + i * 120, 1330, .7, col, -15 + 15 * i)
    c = view(c, 540, 900, 1.12 + .05 * u_(T, t0, 1.2)); return rotulo_r(c, "¿SÍ PUEDO?", T, t0 + .1, ORO, OL, sz=120)
# ---------------------------------------------------------------- L17 · el dilema + cierre (corte seco)
T_Q = S("L17") - .12; T_O = WW("L17", "o") - .12
def _chips(c, T, voto=False):
    k = pop(T, T_Q + .05, .25)
    if k > 0: rotulo(c, "LE DAS LOS DULCES", 556, 385, 72, ORO, OL, -3, k=k)
    k = pop(T, T_O, .25)
    if k > 0: rotulo(c, "SE LOS QUITAS", 556, 500, 74, ROJO_N, CREMA, 3, k=k)
    if voto:
        k = pop(T, T_O + .5, .25)
        if k > 0: rotulo(c, "VOTA Y COMENTA", 556, 608, 58, VERDE_N, CREMA, -2, k=k)
@esc(T_Q)
def dilema17(T, t0):
    c = comedor(T, 6); calido(c, .3); nav(c, "timido", 540, 1060, .95, T)
    for i, col in enumerate(DULCES): dulce(c, 420 + i * 120, 1560, .6, col, -15 + 15 * i)
    c = view(c, 540, 1100, 1.02 + .04 * u_(T, t0, 2)); _chips(c, T); return c
@esc(T_O)
def final17(T, t0):
    c = comedor(T, 8); calido(c, .4); nav(c, "feliz", 540, 1060, .95, T)
    for i, col in enumerate(DULCES): dulce(c, 420 + i * 120, 1560, .6, col, -15 + 15 * i)
    c = view(c, 540, 1100, 1.04 + .04 * u_(T, t0, 2)); _chips(c, T, voto=True); return c

DIA_T[:] = []
_BARRAS.clear()

SC.sort(key=lambda x: x[0])

SCENES = [(t, f) for t, f, s_ in SC]; SUAVES = {t for t, f, s_ in SC if s_}
IMPACTS = [.03, WW("L03", "no") + .05, T_JUNTA + .05]
