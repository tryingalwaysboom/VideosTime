
# ================================================================ DÍA 14 (225) — la firma (MATEO, abajo a la derecha) · la fila del buzón de Santa en el centro comercial
NOCHES = 7; DIAS_FALTAN = 14; LETRAS_ON = "NADAPARAMÍ.TRAEAPA"
PISO, PISO_D = (236, 230, 220), (214, 206, 194)
BUZ, BUZ_D = (210, 40, 46), (160, 24, 30)
RENO, RENO_D = (170, 116, 70), (130, 84, 46)
ORO_G = (250, 206, 70)
def rotulo_r(c, txt, T, t, bg, fg, y=420, sz=100, rot=-3):
    k = pop(T, t, .22)
    if k > 0: rotulo(c, txt, 556, y, sz, bg, fg, rot, k=k)
    return c

# ---- el centro comercial: tiendas, árbol gigante, guirnaldas; la fila con cordón rojo
@lru_cache(4)
def _mall(blur=0):
    im = Image.new("RGBA", (W, H), (250, 240, 226, 255)); d = ImageDraw.Draw(im); r = random.Random(1425)
    d.rectangle((0, 0, W, 300), fill=(232, 220, 204))
    for i, (txt, col) in enumerate((("JUGUETES", (60, 140, 220)), ("DULCES", (240, 110, 150)), ("LIBROS", (90, 180, 120)))):
        x0 = -40 + i * 390; d.rectangle((x0, 330, x0 + 360, 1180), fill=(255, 250, 240), outline=(180, 170, 160), width=8)
        d.rectangle((x0, 330, x0 + 360, 430), fill=col, outline=(180, 170, 160), width=8); d.text((x0 + 180, 380), txt, font=font(F_BAL, 56), fill=(255, 255, 255), anchor="mm")
        d.rectangle((x0 + 30, 470, x0 + 330, 1120), fill=(200, 226, 240), outline=(170, 160, 150), width=6)
        for j in range(6): bx, by = x0 + 60 + (j % 3) * 90, 700 + (j // 3) * 200; d.rounded_rectangle((bx, by, bx + 70, by + 90), 12, fill=r.choice(((250, 200, 80), (240, 120, 120), (140, 200, 250), (170, 230, 140))), outline=OL, width=3)
    for y in range(1180, H): k = (y - 1180) / (H - 1180); d.line((0, y, W, y), fill=(int(PISO[0] - 20 * k), int(PISO[1] - 20 * k), int(PISO[2] - 20 * k)))
    for x in range(-200, W + 200, 160): d.line((540 + (x - 540) * .3, 1180, x, H), fill=PISO_D, width=3)
    for y in (1260, 1380, 1540, 1740): d.line((0, y, W, y), fill=PISO_D, width=3)
    P = [(x, 150 + 60 * math.sin(PI_ * x / W)) for x in range(0, W + 1, 20)]; d.line(P, fill=(40, 130, 70), width=26)
    for i in range(14): x = 20 + i * 78; y = 150 + 60 * math.sin(PI_ * x / W); d.ellipse((x - 14, y + 6, x + 14, y + 34), fill=((240, 60, 60), (250, 210, 60), (80, 170, 250))[i % 3], outline=OL, width=3)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return im
def mall(T, blur=0): return _mall(blur).copy()
def cordon(c, y, x0=-20, x1=1100, s=1.0):
    d = ImageDraw.Draw(c)
    for x in range(int(x0), int(x1) + 1, 360):
        d.rectangle((x - 12 * s, y - 220 * s, x + 12 * s, y + 40 * s), fill=ORO_G, outline=OL, width=5); d.ellipse((x - 26 * s, y - 250 * s, x + 26 * s, y - 198 * s), fill=ORO_G, outline=OL, width=5)
        if x + 360 <= x1 + 360: d.line([(x + t * 360, y - 200 * s + 50 * s * math.sin(PI_ * t)) for t in [i / 12 for i in range(13)]], fill=(200, 30, 40), width=int(16 * s))
def gente(c, x, y, s, col, cara="neutral", T=0.0, i=0):
    d = ImageDraw.Draw(c); b = 6 * math.sin(T * 3 + i)
    d.rounded_rectangle((x - 110 * s, y - 120 * s + b, x + 110 * s, y + 380 * s), 80 * s, fill=col, outline=OL, width=7)
    d.ellipse((x - 85 * s, y - 300 * s + b, x + 85 * s, y - 120 * s + b), fill=PIEL, outline=OL, width=7)
    hx, hy = x, y - 210 * s + b
    for sx_ in (-1, 1): d.ellipse((hx + sx_ * 32 * s - 8 * s, hy - 14 * s, hx + sx_ * 32 * s + 8 * s, hy + 6 * s), fill=OL)
    if cara == "enojado":
        for sx_ in (-1, 1): d.line((hx + sx_ * 52 * s, hy - 40 * s, hx + sx_ * 14 * s, hy - 26 * s), fill=OL, width=6)
        d.arc((hx - 30 * s, hy + 30 * s, hx + 30 * s, hy + 60 * s), 200, 340, fill=OL, width=6)
    else: d.line((hx - 24 * s, hy + 40 * s, hx + 24 * s, hy + 40 * s), fill=OL, width=6)
    d.pieslice((x - 90 * s, y - 320 * s + b, x + 90 * s, y - 180 * s + b), 180, 360, fill=((90, 60, 40), (40, 40, 50), (200, 150, 60), (120, 70, 50))[i % 4])
FILA_COL = ((90, 140, 210), (120, 190, 120), (220, 120, 160), (240, 180, 80), (150, 120, 210), (90, 190, 200))
def fila(c, T, x0, y, s, n=5, enojo=0.0):
    for i in range(n): gente(c, x0 + i * 230 * s, y - 20 * (i % 2) * s, s, FILA_COL[i % 6], "enojado" if enojo > 0 and i % 2 == 0 else "neutral", T, i)
def queja(c, x, y, txt, T, k):
    if k <= 0: return
    d = ImageDraw.Draw(c); s = back(clamp(k)); f = font(F_BAL, int(56 * s)); w_ = d.textlength(txt, font=f)
    d.rounded_rectangle((x - w_ / 2 - 26, y - 46 * s, x + w_ / 2 + 26, y + 46 * s), 30, fill=CREMA, outline=OL, width=6); d.polygon([(x - 20, y + 40 * s), (x + 10, y + 40 * s), (x - 30, y + 90 * s)], fill=CREMA, outline=OL)
    d.text((x, y), txt, font=f, fill=ROJO_N, anchor="mm")
def buzon(c, x, y, s, T, abierto=0.0, mano=0.0, carta_k=1.0, letrero=True):
    """El buzón de Santa: rojo, grande, con la ranura dorada (que brilla cuando está abierto) y el letrero «CARTAS A SANTA»."""
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((x - 300 * s, y - 520 * s, x + 300 * s, y + 520 * s), 60 * s, fill=BUZ, outline=OL, width=10); d.pieslice((x - 300 * s, y - 820 * s, x + 300 * s, y - 220 * s), 180, 360, fill=BUZ, outline=OL, width=10)
    d.rectangle((x - 290 * s, y - 525 * s, x + 290 * s, y - 505 * s), fill=BUZ)
    if letrero: d.rounded_rectangle((x - 240 * s, y + 160 * s, x + 240 * s, y + 360 * s), 20 * s, fill=CREMA, outline=OL, width=7)
    if letrero: d.text((x, y + 215 * s), "CARTAS", font=font(F_BAL, int(64 * s)), fill=BUZ_D, anchor="mm"); None if not letrero else d.text((x, y + 305 * s), "A SANTA", font=font(F_BAL, int(64 * s)), fill=VERDE_N, anchor="mm")
    if abierto > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle((x - 230 * s, y - 230 * s, x + 230 * s, y - 70 * s), 40 * s, fill=(255, 230, 140, int(200 * abierto))); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(30 * s)))
    d.rounded_rectangle((x - 200 * s, y - 190 * s, x + 200 * s, y - 110 * s), 30 * s, fill=(30, 20, 20) if abierto <= 0 else (255, 236, 170), outline=ORO_G, width=int(14 * s))
    estrella(c, x, y - 640 * s, 70 * s, ORO_G, 0)
    for i in range(6): a = i * PI_ / 3 + T; d.ellipse((x + 260 * s * math.cos(a) * 0 - 8 + (i - 2.5) * 90 * s, y - 470 * s - 8, x + (i - 2.5) * 90 * s + 8, y - 470 * s + 8), fill=((250, 230, 120), (255, 255, 255))[(i + int(T * 4)) % 2])
def mano_carta(c, x, y, s, rot=0):
    """La mano de Mateo con la carta doblada (sobre blanco) entre los dedos."""
    g = Image.new("RGBA", (int(520 * s), int(620 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(g); cx = g.width / 2
    d.rounded_rectangle((cx - 170 * s, 20 * s, cx + 170 * s, 250 * s), 14 * s, fill=(250, 246, 236), outline=OL, width=max(4, int(7 * s))); d.line((cx - 170 * s, 20 * s, cx, 140 * s, cx + 170 * s, 20 * s), fill=(210, 200, 180), width=max(3, int(5 * s)))
    d.rounded_rectangle((cx - 110 * s, 200 * s, cx + 110 * s, 400 * s), 70 * s, fill=PIEL, outline=OL, width=max(4, int(7 * s)))
    for j in range(4): fx = cx - 78 * s + j * 52 * s; d.rounded_rectangle((fx - 22 * s, 150 * s, fx + 22 * s, 260 * s), 22 * s, fill=PIEL, outline=OL, width=max(3, int(5 * s)))
    d.rounded_rectangle((cx - 90 * s, 380 * s, cx + 90 * s, 600 * s), 20 * s, fill=(200, 40, 50), outline=OL, width=max(4, int(7 * s))); d.rectangle((cx - 90 * s, 380 * s, cx + 90 * s, 420 * s), fill=CREMA, outline=OL, width=5)
    paste_rot(c, g, x, y, 1.0, rot)
def reno(c, x, y, s, T, pata=1.0):
    """El reno de peluche gigante: cuerpo de felpa, astas, nariz roja, bufanda, y la pata que saluda."""
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((x - 300 * s, y + 80 * s, x + 300 * s, y + 900 * s), 260 * s, fill=RENO, outline=OL, width=9); d.ellipse((x - 200 * s, y + 260 * s, x + 200 * s, y + 760 * s), fill=(220, 180, 130))
    for sx_ in (-1, 1):
        ax = x + sx_ * 170 * s; d.line((ax, y - 260 * s, ax + sx_ * 120 * s, y - 520 * s), fill=(120, 80, 40), width=int(34 * s)); d.line((ax + sx_ * 60 * s, y - 380 * s, ax + sx_ * 170 * s, y - 420 * s), fill=(120, 80, 40), width=int(28 * s)); d.line((ax + sx_ * 90 * s, y - 450 * s, ax + sx_ * 40 * s, y - 560 * s), fill=(120, 80, 40), width=int(26 * s))
        d.ellipse((x + sx_ * 270 * s - 70 * s, y - 230 * s, x + sx_ * 270 * s + 70 * s, y - 130 * s), fill=RENO_D, outline=OL, width=7)
    d.ellipse((x - 250 * s, y - 330 * s, x + 250 * s, y + 160 * s), fill=RENO, outline=OL, width=9); d.ellipse((x - 150 * s, y - 40 * s, x + 150 * s, y + 150 * s), fill=(220, 180, 130), outline=OL, width=6)
    for sx_ in (-1, 1): d.ellipse((x + sx_ * 95 * s - 34 * s, y - 160 * s, x + sx_ * 95 * s + 34 * s, y - 80 * s), fill=OL); d.ellipse((x + sx_ * 95 * s - 10 * s, y - 150 * s, x + sx_ * 95 * s + 8 * s, y - 130 * s), fill=(255, 255, 255))
    d.ellipse((x - 62 * s, y - 50 * s, x + 62 * s, y + 50 * s), fill=(230, 40, 40), outline=OL, width=7); d.ellipse((x - 30 * s, y - 34 * s, x - 4 * s, y - 12 * s), fill=(255, 160, 160))
    d.arc((x - 70 * s, y + 40 * s, x + 70 * s, y + 130 * s), 20, 160, fill=OL, width=7)
    d.rounded_rectangle((x - 280 * s, y + 140 * s, x + 280 * s, y + 230 * s), 40 * s, fill=(60, 160, 90), outline=OL, width=7); d.rectangle((x + 120 * s, y + 200 * s, x + 220 * s, y + 420 * s), fill=(60, 160, 90), outline=OL, width=7)
    d.ellipse((x - 340 * s, y + 520 * s, x - 160 * s, y + 700 * s), fill=RENO, outline=OL, width=8)
    a = math.radians(-60 + 40 * math.sin(T * 9) * pata); px, py = x + 280 * s, y + 380 * s; ex, ey = px + 320 * s * math.cos(a), py + 320 * s * math.sin(a)
    d.line((px, py, ex, ey), fill=OL, width=int(150 * s)); d.line((px, py, ex, ey), fill=RENO, width=int(134 * s)); d.ellipse((ex - 85 * s, ey - 85 * s, ex + 85 * s, ey + 85 * s), fill=RENO_D, outline=OL, width=8)
def mejillas(c, hx, hy, s):
    d = ImageDraw.Draw(c)
    for sx_ in (-1, 1): x, y = hx + sx_ * 112 * s, hy + 128 * s; d.ellipse((x - 58 * s, y - 46 * s, x + 58 * s, y + 46 * s), fill=PIEL, outline=OL, width=max(2, int(3 * s))); d.ellipse((x - 34 * s, y - 20 * s, x + 14 * s, y + 14 * s), fill=(250, 170, 170))
def dibujo(c, x, y, s, rot, T, firma_k=0.0, dino=False):
    g = Image.new("RGBA", (int(560 * s), int(440 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(g); w_, h_ = g.size
    d.rectangle((4, 4, w_ - 4, h_ - 4), fill=(255, 255, 255), outline=OL, width=6)
    if dino:
        G = (110, 190, 110); d.ellipse((120 * s, 160 * s, 380 * s, 330 * s), fill=G, outline=OL, width=6); d.ellipse((330 * s, 80 * s, 450 * s, 190 * s), fill=G, outline=OL, width=6); d.line((360 * s, 200 * s, 380 * s, 150 * s), fill=G, width=int(50 * s))
        d.polygon([(120 * s, 240 * s), (30 * s, 210 * s), (120 * s, 280 * s)], fill=G, outline=OL); d.ellipse((400 * s, 110 * s, 420 * s, 130 * s), fill=OL)
        for i in range(4): xx = 170 * s + i * 50 * s; d.polygon([(xx, 168 * s), (xx + 22 * s, 118 * s), (xx + 44 * s, 168 * s)], fill=(250, 140, 60), outline=OL)
    else:
        d.ellipse((40 * s, 30 * s, 150 * s, 140 * s), fill=(250, 210, 60), outline=OL, width=5); d.polygon([(200 * s, 340 * s), (200 * s, 210 * s), (300 * s, 120 * s), (400 * s, 210 * s), (400 * s, 340 * s)], fill=(240, 140, 120), outline=OL)
    if firma_k > 0:
        k = back(clamp(firma_k)); d.text((w_ - 30 * s, h_ - 40 * s), "MATEO", font=font(F_HAND, int(54 * s * k)), fill=AZULC, anchor="rm")
        d.ellipse((w_ - 210 * s, h_ - 90 * s, w_ - 10 * s, h_ - 0 * s), outline=ORO, width=6)
    paste_rot(c, g, x, y, 1.0, rot)

# ---- la carta de hoy: la de siempre («…TRAE A PA») con «MATEO» arriba en medio y, después, la firma abajo a la derecha con brillantina
A_NEW = LN("A", 478, SUELO_Y, GH, 96, 7042)
def carta_pa(T, far=0, new_u=1, p_u=1):
    c = carta13(T, messy=0, at=3).crop((0, 0, W, H)); L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grafito(L, [(s_, 1) for s_ in P3] + [(s_, 1) for s_ in A_NEW], 22, ROJO_L); c.alpha_composite(L); return c
def palabra(word, x0, base, h, w, gap, seed):
    out = []; x = x0
    for i, ch in enumerate(word):
        cx = x + w / 2
        out += [_oval(cx, base - h / 2, w / 2, h / 2, 40, seed + i)] if ch == "O" else LN(ch, cx, base, h, w, seed + i)
        x += w + gap
    return out
CX0, CY0, CX1, CY1 = 70, 380, 1010, 1520                                   # el papel (alto: el nombre arriba y la firma abajo)
NOMBRE = palabra("MATEO", 380, 500, 80, 56, 14, 7101)
FIRMA = palabra("MATEO", 590, 1440, 92, 64, 14, 7201)
@lru_cache(1)
def _carta14_base():
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((CX0 + 20, CY0 + 26, CX1 + 20, CY1 + 26), fill=(40, 30, 60, 90)); g.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(g); d.rectangle((CX0, CY0, CX1, CY1), fill=(250, 244, 226))
    n = 0
    for (a, b) in (((CX0, CY0), (CX1, CY0)), ((CX1, CY0), (CX1, CY1)), ((CX1, CY1), (CX0, CY1)), ((CX0, CY1), (CX0, CY0))):
        L_ = math.dist(a, b); k = int(L_ / 26)
        for i in range(k):
            p0 = (a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k); p1 = (a[0] + (b[0] - a[0]) * (i + 1) / k, a[1] + (b[1] - a[1]) * (i + 1) / k)
            d.line((p0, p1), fill=(220, 40, 50) if n % 2 == 0 else (255, 255, 255), width=22); n += 1
    inner = carta_pa(0, far=0, new_u=1, p_u=1).crop((130, 590, 950, 1290)); g.alpha_composite(inner, (int((CX0 + CX1) / 2 - inner.width / 2), 560))
    for y in (1450,): d.line((CX0 + 40, y, CX1 - 40, y), fill=(225, 215, 195), width=3)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); grafito(lay, [(s_, 1) for s_ in NOMBRE], 12, AZULC); g.alpha_composite(lay)
    return g
def carta14(T, firma_u=0.0, glow=0.0, circ_nombre=0.0, flecha=0.0, mano=False):
    g = _carta14_base().copy(); tip = None
    if firma_u > 0:
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); n = len(FIRMA); items = [(s_, clamp(firma_u * n - i)) for i, s_ in enumerate(FIRMA)]
        grafito(L, items, 16, ORO_G); g.alpha_composite(L.filter(ImageFilter.GaussianBlur(8))); g.alpha_composite(L)
        r = random.Random(int(T * 12)); dl = ImageDraw.Draw(g)
        for s_, uu in items:
            if uu <= 0: continue
            P = parcial(s_, uu)
            for j in range(0, len(P), 2):
                px, py = P[j]; col = r.choice(((255, 255, 255), (255, 120, 200), (120, 220, 255), (255, 240, 120)))
                qx, qy = px + r.uniform(-12, 12), py + r.uniform(-12, 12)
                if r.random() < .5: dl.ellipse((qx - 3, qy - 3, qx + 3, qy + 3), fill=col)
            if 0 < uu < 1: tip = P[-1]
    if glow > 0: chispas(g, 800, 1395, T, glow, 7, 220)
    d = ImageDraw.Draw(g)
    if circ_nombre > 0: k = back(clamp(circ_nombre)); d.ellipse((540 - 230 * k, 460 - 80 * k, 540 + 230 * k, 460 + 80 * k), outline=ORO, width=10)
    if flecha > 0:
        k = clamp(flecha); d.rounded_rectangle((560, 1360, 990, 1500), 20, outline=AZULC, width=8)
        ax, ay = 640 - 120 * (1 - k), 1240 - 120 * (1 - k); d.line((ax - 140, ay - 140, ax, ay), fill=AZULC, width=16); d.polygon([(ax + 20, ay + 20), (ax - 50, ay + 10), (ax + 10, ay - 50)], fill=AZULC)
    if mano and tip is not None: mano_crayon(g, tip, T, .72, gira=-40, col=(230, 120, 200), cold=(170, 60, 140))
    return g
def carta14_en(c, cx, cy, s, rot, **kw):
    g = carta14(0, **kw).crop((CX0 - 30, CY0 - 30, CX1 + 50, CY1 + 50)); paste_rot(c, g, cx, cy, s, rot)

# ================================================================ tiempos
T_FIRMA = WW("L09", "m") - .1
# ---------------------------------------------------------------- L01 · esperó dos horas… y en su turno retiró la mano
@esc(0)
def gancho1(T, t0):
    c = mall(T, 6); buzon(c, 540, 1000, 1.6, T, abierto=1, letrero=False)
    e = ease(clamp(T / .45)); mano_carta(c, 540, 700 + 560 * e, 1.25, -8 * e)
    c = view(c, 540, 940, 1.15 - .08 * e); rotulo(c, "¡RETIRÓ LA MANO!", 548, 420, 86, ROJO_N, CREMA, -3, k=pop(T, -.3, .2)); return c
@esc(WW("L01", "horas") - .12)
def fila1(T, t0):
    c = mall(T, 2); buzon(c, 900, 900, .7, T); fila(c, T, -40, 1150, .62, 5); nav(c, "neutral", 700, 960, .6, T); cordon(c, 1560, -20, 1100, .8)
    x = 540 + 60 * u_(T, t0, 2); c = view(c, x, 1000, 1.02); return rotulo_r(c, "2 HORAS DE FILA", T, t0 + .1, ORO, OL, sz=96)
@esc(WW("L01", "turno") - .12)
def turno1(T, t0):
    c = mall(T, 8); buzon(c, 760, 960, .9, T, abierto=1); nav(c, "susto", 340, 900, 1.0, T); return view(c, 540, 980, 1.04 + .05 * u_(T, t0, 1.6))
# ---------------------------------------------------------------- L02 · «¡Luego luego, mami! ¡Todavía no la mando!»
@esc(S("L02") - .12)
def luego2(T, t0):
    c = mall(T, 10); nav(c, "travieso", 540, 820, 1.25, T, "L02"); mano_carta(c, 540, 1420, .9, 6); c = view(c, 540, 880, 1.06 + .05 * u_(T, t0, 1.6))
    return rotulo_r(c, "¡LUEGO LUEGO!", T, WW("L02", "luego") - .05, ORO, OL, sz=120)
# ---------------------------------------------------------------- L03 · la boca llena de dulces y la carta bien apretada
@esc(S("L03") - .12)
def dulces3(T, t0):
    c = mall(T, 10); hx, hy, s = 540, 780, 1.35; nav(c, "neutral", hx, hy, s, T); mejillas(c, hx, hy, s * (1 + .03 * math.sin(T * 12)))
    c = view(c, 540, 840, 1.08 + .05 * u_(T, t0, 1.5)); return rotulo_r(c, "BOCA LLENA DE DULCES", T, WW("L03", "dulces") - .05, ROJO_N, CREMA, sz=90)
@esc(WW("L03", "carta") - .12)
def apretada3(T, t0):
    c = mall(T, 16); oscuro(c, .1); sq = .04 * math.sin(T * 18); mano_carta(c, 540, 1000, 2.0 + sq, 4); return view(c, 540, 960, 1.02 + .04 * u_(T, t0, 1.2))
# ---------------------------------------------------------------- L04 · «¡Mira, mami! ¡Un reno gigante! ¡Me está saludando con la pata!»
@esc(S("L04") - .12)
def mira4(T, t0):
    c = mall(T, 10); nav(c, "feliz", 540, 820, 1.2, T, "L04"); d = ImageDraw.Draw(c); x = 860 + 20 * math.sin(T * 10); d.polygon([(x, 600), (x + 90, 560), (x + 70, 640)], fill=ORO, outline=OL); return view(c, 540, 880, 1.06)
@esc(WW("L04", "un") - .12)
def reno4(T, t0):
    c = mall(T, 6); e = ease(u_(T, t0, .6)); reno(c, 540, 820 + 140 * (1 - e), 1.0, T); c = view(c, 540, 1000, 1.0 + .05 * u_(T, t0, 2))
    return rotulo_r(c, "¡RENO GIGANTE!", T, WW("L04", "reno") - .05, ORO, OL, sz=120)
@esc(WW("L04", "saludando") - .12)
def pata4(T, t0):
    c = mall(T, 8); reno(c, 700, 760, .9, T); nav(c, "feliz", 260, 1080, .7, T, "L04"); c = view(c, 540, 1000, 1.04)
    return rotulo_r(c, "¡HOLA!", T, WW("L04", "pata") - .05, VERDE_N, CREMA, sz=130)
# ---------------------------------------------------------------- L05 · el reno le saca una sonrisa; atrás, la fila se queja
@esc(S("L05") - .12)
def sonrisa5(T, t0):
    c = mall(T, 10); reno(c, 820, 700, .55, T, .5); nav(c, "feliz", 460, 840, 1.15, T); corazones(c, 460, 640, T, t0 + .2, 4, 51); return view(c, 540, 900, 1.04 + .05 * u_(T, t0, 2))
@esc(WW("L05", "atrás") - .12)
def queja5(T, t0):
    c = mall(T, 4); fila(c, T, 120, 1080, .8, 4, 1); cordon(c, 1600, -20, 1100, .9)
    queja(c, 250, 620, "¡YA!", T, u_(T, t0 + .1, .25)); queja(c, 760, 560, "¡ÁNDALE!", T, u_(T, t0 + .4, .25))
    c = view(c, 540, 980, 1.02 + .04 * u_(T, t0, 1.6)); return rotulo_r(c, "LA FILA SE QUEJA", T, WW("L05", "queja") - .05, ROJO_N, CREMA, y=1500, sz=96)
# ---------------------------------------------------------------- L06 · «Es que mi nombre quedó arriba, en medio. ¡Así Santa no sabe quién la manda!»
@esc(S("L06") - .12)
def nombre6(T, t0):
    c = mall(T, 16); oscuro(c, .2); c.alpha_composite(carta14(T, circ_nombre=u_(T, WW("L06", "arriba") - .05, .3))); c = view(c, 540, 700, 1.4)
    return rotulo_r(c, "ARRIBA, EN MEDIO", T, WW("L06", "medio") - .05, ORO, OL, y=1240, sz=100)
@esc(WW("L06", "así") - .12)
def quien6(T, t0):
    c = mall(T, 10); nav(c, "susto", 540, 840, 1.25, T, "L06"); c = view(c, 540, 900, 1.06 + .05 * u_(T, t0, 1.5)); return rotulo_r(c, "¿QUIÉN LA MANDA?", T, WW("L06", "quién") - .05, AZULC, CREMA, sz=104)
# ---------------------------------------------------------------- L07 · la firma va abajo, a la derecha; como en tus dibujos
@esc(S("L07") - .12)
def firma7(T, t0):
    c = mall(T, 16); oscuro(c, .2); c.alpha_composite(carta14(T, flecha=u_(T, WW("L07", "abajo") - .05, .4))); c = view(c, 640, 1200, 1.35)
    return rotulo_r(c, "ABAJO A LA DERECHA", T, WW("L07", "derecha") - .05, VERDE_N, CREMA, y=420, sz=96)
@esc(WW("L07", "como") - .12)
def dibujos7(T, t0):
    c = mall(T, 16); oscuro(c, .15); dibujo(c, 540, 900, 1.6, -4, T, firma_k=u_(T, t0 + .2, .3)); return view(c, 540, 900, 1.02 + .04 * u_(T, t0, 1.5))
# ---------------------------------------------------------------- L08 · «¿Abajo? ¿Como cuando firmo mis dibujos de dinosaurios?»
@esc(S("L08") - .12)
def abajo8(T, t0):
    c = mall(T, 10); nav(c, "concentra", 540, 840, 1.2, T, "L08"); return view(c, 540, 900, 1.06 + .05 * u_(T, t0, 1.2))
@esc(WW("L08", "como") - .12)
def dino8(T, t0):
    c = mall(T, 14); oscuro(c, .15); dibujo(c, 540, 900, 1.6, 4, T, firma_k=u_(T, t0 + .3, .3), dino=True); c = view(c, 540, 900, 1.02 + .04 * u_(T, t0, 1.5))
    return rotulo_r(c, "¡DINOSAURIOS!", T, WW("L08", "dinosaurios") - .05, VERDE_N, CREMA, y=1300, sz=110)
# ---------------------------------------------------------------- L09 · saca la pluma con brillantina y escribe, letra por letra: M, A, T, E, O
@esc(S("L09") - .12)
def pluma9(T, t0):
    c = mall(T, 16); oscuro(c, .25); d = ImageDraw.Draw(c); a = math.radians(-35 + 6 * math.sin(T * 4)); x, y = 540, 900; L_ = 520
    x0, y0, x1, y1 = x - L_ * math.cos(a), y - L_ * math.sin(a), x + L_ * math.cos(a), y + L_ * math.sin(a)
    d.line((x0, y0, x1, y1), fill=OL, width=96); d.line((x0, y0, x1, y1), fill=(230, 120, 200), width=80)
    d.polygon([(x1, y1), (x1 + 90 * math.cos(a) - 40 * math.sin(a), y1 + 90 * math.sin(a) + 40 * math.cos(a)), (x1 + 130 * math.cos(a), y1 + 130 * math.sin(a))], fill=ORO_G, outline=OL)
    r = random.Random(int(T * 10))
    for i in range(40): px, py = r.uniform(200, 880), r.uniform(560, 1240); dd = r.uniform(3, 9); d.ellipse((px - dd, py - dd, px + dd, py + dd), fill=r.choice(((255, 255, 255), (255, 120, 200), (120, 220, 255), (255, 240, 120))))
    c = view(c, 540, 900, 1.02 + .05 * u_(T, t0, 2)); return rotulo_r(c, "PLUMA DE BRILLANTINA", T, WW("L09", "brillantina") - .05, (230, 120, 200), CREMA, sz=88)
@esc(WW("L09", "escribe") - .12)
def escribe9(T, t0):
    c = mall(T, 10); nav(c, "concentra", 540, 820, 1.2, T); d = ImageDraw.Draw(c); d.line((760, 1500, 900, 1180), fill=OL, width=60); d.line((760, 1500, 900, 1180), fill=(230, 120, 200), width=46); chispas(c, 900, 1180, T, t0, 5, 120)
    return view(c, 540, 900, 1.06 + .05 * u_(T, t0, 1.4))
@esc(T_FIRMA)
def firma9(T, t0):
    ts = [WW("L09", l, k) - .1 for l, k in (("m", 0), ("a", 0), ("t", 0), ("e", 1), ("o", 0))]; u = 0.0
    for i, t in enumerate(ts): u = max(u, (i + clamp((T - t) / .38)) / 5 if T >= t else u)
    c = mall(T, 16); oscuro(c, .2); c.alpha_composite(carta14(T, firma_u=u, mano=u < 1)); c = view(c, 760, 1380, 2.0)
    i = sum(1 for t in ts if T >= t)
    if i: rotulo(c, "MATEO"[:i], 556, 420, 110, (230, 120, 200), CREMA, -3, k=pop(T, ts[i - 1], .18))
    return c
# ---------------------------------------------------------------- L10 · «¡MATEO! ¡Abajo a la derecha! ¡Brilla, mami!»
@esc(S("L10") - .12)
def brilla10(T, t0):
    c = mall(T, 16); oscuro(c, .2); c.alpha_composite(carta14(T, firma_u=1, glow=t0)); c = view(c, 700, 1260, 1.5 - .1 * u_(T, t0, 1.6)); return rotulo_r(c, "¡MATEO!", T, t0 + .05, ORO, OL, sz=130)
@esc(WW("L10", "brilla") - .12)
def feliz10(T, t0):
    c = mall(T, 10); nav(c, "feliz", 540, 820, 1.25, T, "L10"); chispas(c, 540, 820, T, t0, 8, 420); return view(c, 540, 880, 1.06)
# ---------------------------------------------------------------- L11 · les toca otra vez; el buzón abierto, esperándolo; y él vuelve a esconder la carta
@esc(S("L11") - .12)
def toca11(T, t0):
    c = mall(T, 4); buzon(c, 760, 1000, .85, T, abierto=.6); nav(c, "neutral", 330, 960, .85, T); fila(c, T, -300, 1300, .5, 2); c = view(c, 540, 1000, 1.02)
    return rotulo_r(c, "¡TE TOCA!", T, t0 + .15, ORO, OL, sz=120)
@esc(WW("L11", "buzón") - .12)
def buzon11(T, t0):
    c = mall(T, 10); buzon(c, 540, 1100, 1.4, T, abierto=.7 + .3 * math.sin(T * 5), letrero=False); e = ease(u_(T, t0, 2.2)); return view(c, 540, 860 + 60 * e, 1.0 + .15 * e)
@esc(WW("L11", "y") - .12)
def esconde11(T, t0):
    c = mall(T, 8); buzon(c, 860, 1000, .7, T, abierto=.8); e = ease(u_(T, t0 + .1, .5)); mano_carta(c, 540 - 260 * e, 1450 + 60 * e, .8, 20 * e)
    nav(c, "timido", 480, 860, 1.05, T); c = view(c, 540, 960, 1.04 + .05 * u_(T, t0, 1.6)); return rotulo_r(c, "LA ESCONDE", T, WW("L11", "esconder") - .05, ROJO_N, CREMA, sz=110)
# ---------------------------------------------------------------- L12 · «No está lista. Me falta una palabra.»
@esc(S("L12") - .12)
def lista12(T, t0):
    c = mall(T, 12); calido(c, .3); nav(c, "neutral", 540, 820, 1.3, T, "L12"); c = view(c, 540, 880, 1.08 + .06 * u_(T, t0, 2)); return rotulo_r(c, "ME FALTA UNA PALABRA", T, WW("L12", "palabra") - .05, ORO, OL, sz=90)
# ---------------------------------------------------------------- L13 · «¿Cuál?», le preguntas bajito
@esc(S("L13") - .12)
def cual13(T, t0):
    c = mall(T, 14); calido(c, .45); nav(c, "timido", 540, 760, 1.5, T); c = view(c, 540, 820, 1.12 + .05 * u_(T, t0, 1.6)); return rotulo_r(c, "¿CUÁL?", T, WW("L13", "cuál") - .05, CREMA, OL, sz=110)
# ---------------------------------------------------------------- L14 · «Una que me da miedo escribir.» (también escrita en pantalla)
@esc(S("L14") - .12)
def miedo14(T, t0):
    c = mall(T, 18); oscuro(c, .35); calido(c, .4); nav(c, "timido", 540, 1180, 1.1, T, "L14"); d = ImageDraw.Draw(c); txt = "Una que me da|miedo escribir."
    n = int(len(txt) * clamp((T - t0 - .05) / max(.3, E("L14") - t0 - .05)) + .999); fnt = font(F_HAND, 120); a, _, b = txt[:n].partition("|")
    d.text((540, 560), a, font=fnt, fill=CREMA, anchor="mm", stroke_width=8, stroke_fill=OL)
    if b: d.text((540, 720), b, font=fnt, fill=ORO, anchor="mm", stroke_width=8, stroke_fill=OL)
    return view(c, 540, 900, 1.02 + .03 * u_(T, t0, 1.5))
# ---------------------------------------------------------------- L15 · aprieta la carta contra el pecho y se sale de la fila; dos horas de pie, la carta vuelve a casa
@esc(S("L15") - .12)
def pecho15(T, t0):
    c = mall(T, 10); calido(c, .3); nav(c, "timido", 540, 820, 1.2, T); mano_carta(c, 560, 1360, .85, -4); return view(c, 540, 900, 1.06 + .05 * u_(T, t0, 1.6))
@esc(WW("L15", "se") - .12)
def sale15(T, t0):
    c = mall(T, 4); fila(c, T, 60, 1100, .66, 4, 0); cordon(c, 1560, -20, 1100, .8); e = ease(u_(T, t0, 1.8)); nav(c, "neutral", 560 + 400 * e, 1050, .7, T)
    return view(c, 540, 1000, 1.02)
@esc(WW("L15", "dos") - .12)
def horas15(T, t0):
    c = mall(T, 12); calido(c, .3); d = ImageDraw.Draw(c); x, y, s = 540, 860, 1.4
    d.ellipse((x - 170 * s, y - 170 * s, x + 170 * s, y + 170 * s), fill=CREMA, outline=(120, 80, 40), width=int(22 * s))
    m = 360 * u_(T, t0, 1.8) * 2; a = math.radians(m); d.line((x, y, x + 120 * s * math.sin(a), y - 120 * s * math.cos(a)), fill=OL, width=10); d.line((x, y, x + 70 * s * math.sin(a / 12 + 1), y - 70 * s * math.cos(a / 12 + 1)), fill=OL, width=14)
    c = view(c, 540, 900, 1.04); return rotulo_r(c, "2 HORAS DE PIE", T, WW("L15", "horas") - .05, ORO, OL, y=420, sz=100)
@esc(WW("L15", "casa") - .4)
def casa15(T, t0):
    c = mall(T, 6); calido(c, .45); e = ease(u_(T, t0, 1.3)); nav(c, "timido", 540 + 120 * e, 1000, .85, T); mano_carta(c, 560 + 120 * e, 1430, .6, -4); return view(c, 540, 1000, 1.04)
# ---------------------------------------------------------------- L16 · el dilema + cierre (corte seco)
T_Q = S("L16") - .12; T_O = WW("L16", "o") - .12
def _chips(c, T, voto=False):
    k = pop(T, T_Q + .05, .25)
    if k > 0: rotulo(c, "HORAS PERDIDAS, MALA FILA", 556, 385, 60, ROJO_N, CREMA, -3, k=k)
    k = pop(T, T_O, .25)
    if k > 0: rotulo(c, "VALIÓ LA PENA ESPERAR", 556, 500, 64, ORO, OL, 3, k=k)
    if voto:
        k = pop(T, T_O + .5, .25)
        if k > 0: rotulo(c, "VOTA Y COMENTA", 556, 608, 58, VERDE_N, CREMA, -2, k=k)
@esc(T_Q)
def dilema16(T, t0):
    c = mall(T, 6); calido(c, .35); nav(c, "timido", 540, 1100, .95, T); mano_carta(c, 560, 1600, .66, -4); c = view(c, 540, 1120, 1.02 + .04 * u_(T, t0, 2)); _chips(c, T); return c
@esc(T_O)
def final16(T, t0):
    c = mall(T, 8); calido(c, .45); buzon(c, 860, 1080, .6, T, abierto=.5); nav(c, "neutral", 420, 1100, .95, T); mano_carta(c, 440, 1600, .66, -4); c = view(c, 540, 1120, 1.04 + .04 * u_(T, t0, 2)); _chips(c, T, voto=True); return c

DIA_T[:] = []
_BARRAS.clear()
CH[:] = [ch for ch in CH if ch[4] != "L14"]      # «Una que me da miedo escribir» ya va escrito en pantalla

SC.sort(key=lambda x: x[0])

SCENES = [(t, f) for t, f, s_ in SC]; SUAVES = {t for t, f, s_ in SC if s_}
IMPACTS = [.03, WW("L02", "luego") + .05]
