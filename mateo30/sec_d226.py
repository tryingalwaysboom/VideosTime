
# ================================================================ DÍA 14 REHECHO (226) — la firma al final de la carta · la plaza al atardecer y el globo rojo
NOCHES = 7; DIAS_FALTAN = 14; LETRAS_ON = "NADAPARAMÍ.TRAEAPA"
GLOBO, GLOBO_D = (230, 40, 50), (170, 20, 30)
ORO_G = (250, 206, 70)
def rotulo_r(c, txt, T, t, bg, fg, y=420, sz=100, rot=-3):
    k = pop(T, t, .22)
    if k > 0: rotulo(c, txt, 556, y, sz, bg, fg, rot, k=k)
    return c

# ---- la plaza al atardecer: cielo naranja-rosa, kiosco, árboles, faroles, bancas y adoquín
@lru_cache(4)
def _plaza(blur=0):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im); r = random.Random(1426)
    for y in range(1150):
        k = y / 1150; c0, c1, c2 = (110, 90, 180), (250, 140, 120), (255, 210, 140)
        col = tuple(int(a + (b - a) * (k / .55)) for a, b in zip(c0, c1)) if k < .55 else tuple(int(a + (b - a) * ((k - .55) / .45)) for a, b in zip(c1, c2))
        d.line((0, y, W, y), fill=col)
    d.ellipse((380, 900, 700, 1220), fill=(255, 220, 150)); d.ellipse((440, 960, 640, 1160), fill=(255, 240, 200))
    for i in range(6): x = r.randint(0, W); y = r.randint(80, 500); d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(255, 250, 230))
    for x0 in (-60, 860):                                                                  # árboles
        d.rectangle((x0 + 100, 820, x0 + 150, 1180), fill=(110, 70, 50))
        for dx_, dy_, rr in ((0, 0, 150), (-90, 60, 110), (90, 60, 110), (0, -100, 120)): d.ellipse((x0 + 125 + dx_ - rr, 760 + dy_ - rr, x0 + 125 + dx_ + rr, 760 + dy_ + rr), fill=(60, 110, 80))
    kx, ky = 540, 1150                                                                     # el kiosco
    d.rectangle((kx - 260, ky - 60, kx + 260, ky), fill=(240, 230, 210), outline=OL, width=6)
    for i in range(6): xx = kx - 230 + i * 92; d.rectangle((xx - 10, ky - 330, xx + 10, ky - 60), fill=(250, 245, 235), outline=OL, width=4)
    d.polygon([(kx - 300, ky - 330), (kx, ky - 520), (kx + 300, ky - 330)], fill=(60, 150, 120), outline=OL); d.line([(kx - 300, ky - 330), (kx, ky - 520), (kx + 300, ky - 330), (kx - 300, ky - 330)], fill=OL, width=6)
    d.ellipse((kx - 18, ky - 560, kx + 18, ky - 524), fill=ORO_G, outline=OL, width=4)
    for i in range(12): x = kx - 280 + i * 51; d.ellipse((x - 8, ky - 340, x + 8, ky - 324), fill=((255, 230, 120), (255, 160, 160))[i % 2])
    for y in range(1150, H): k = (y - 1150) / (H - 1150); d.line((0, y, W, y), fill=(int(200 - 40 * k), int(170 - 40 * k), int(150 - 40 * k)))
    for row, y in enumerate(range(1170, H, 60)):
        for x in range(-60 + (row % 2) * 50, W, 100): d.rounded_rectangle((x, y, x + 92, y + 52), 12, outline=(160, 130, 110), width=3)
    for x in (120, 960):                                                                   # faroles
        d.rectangle((x - 10, 700, x + 10, 1250), fill=(50, 50, 60)); d.rounded_rectangle((x - 40, 620, x + 40, 720), 14, fill=(255, 230, 150), outline=(50, 50, 60), width=8)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return im
def plaza(T, blur=0): return _plaza(blur).copy()
def banca(c, x, y, s):
    d = ImageDraw.Draw(c)
    for i in range(3): d.rounded_rectangle((x - 320 * s, y - 220 * s + i * 60 * s, x + 320 * s, y - 180 * s + i * 60 * s), 10 * s, fill=(170, 110, 60), outline=OL, width=5)
    d.rounded_rectangle((x - 340 * s, y - 20 * s, x + 340 * s, y + 40 * s), 12 * s, fill=(190, 130, 70), outline=OL, width=6)
    for sx_ in (-1, 1): d.rectangle((x + sx_ * 280 * s - 16 * s, y + 40 * s, x + sx_ * 280 * s + 16 * s, y + 240 * s), fill=(60, 60, 70), outline=OL, width=4)
def globo(c, x, y, s, T, col=GLOBO, cold=GLOBO_D, brillo=0.0):
    if brillo > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((x - 260 * s, y - 280 * s, x + 260 * s, y + 280 * s), fill=(255, 120, 120, int(160 * brillo))); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(50 * s)))
    d = ImageDraw.Draw(c); d.ellipse((x - 150 * s, y - 180 * s, x + 150 * s, y + 170 * s), fill=col, outline=OL, width=max(4, int(8 * s)))
    d.polygon([(x - 22 * s, y + 186 * s), (x + 22 * s, y + 186 * s), (x, y + 160 * s)], fill=cold, outline=OL)
    d.ellipse((x - 100 * s, y - 130 * s, x - 40 * s, y - 40 * s), fill=(255, 190, 190))
def hilo(c, p0, p1, T, ondas=2, amp=14, w=4):
    d = ImageDraw.Draw(c); P = []
    for i in range(21):
        t = i / 20; P.append((p0[0] + (p1[0] - p0[0]) * t + amp * math.sin(t * PI_ * ondas + T * 4) * math.sin(PI_ * t), p0[1] + (p1[1] - p0[1]) * t))
    d.line(P, fill=(250, 250, 250), width=w + 3); d.line(P, fill=(120, 120, 130), width=max(1, w - 2)); return P
A_NEW = LN("A", 478, SUELO_Y, GH, 96, 7042)
FIRMA = [[(x, y + 6 * math.sin(x / 30)) for x, y in st] for st in LN("M", 680, SUELO_Y + 4, 80, 54, 7301) + LN("A", 742, SUELO_Y + 10, 80, 50, 7302) + LN("T", 800, SUELO_Y + 2, 80, 50, 7303) + LN("E", 858, SUELO_Y + 12, 80, 46, 7304) + [_oval(912, SUELO_Y - 36, 24, 40, 30, 7305)]]
@lru_cache(1)
def _carta_hoy():
    c = carta13(0, messy=0, at=3).crop((0, 0, W, H)); L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grafito(L, [(s_, 1) for s_ in P3] + [(s_, 1) for s_ in A_NEW], 22, ROJO_L); c.alpha_composite(L); return c
def carta_g(T, firma_u=0.0, glow=0.0, hueco=0.0, flecha=0.0, mano=False, ultima=0.0):
    """La carta (hasta «TRAE A PA…») con la firma de brillantina abajo a la derecha, un poco chueca."""
    c = _carta_hoy().copy(); d = ImageDraw.Draw(c); tip = None
    if hueco > 0:
        k = clamp(hueco)
        for i in range(0, 300, 30): d.line((650 + i, SUELO_Y + 10, 650 + i + 18, SUELO_Y + 10), fill=AZULC, width=6)
        d.text((800, SUELO_Y - 50), "?", font=font(F_BAL, int(110 * back(k))), fill=AZULC, anchor="mm")
    if flecha > 0:
        k = clamp(flecha); ax, ay = 760 - 140 * (1 - k), 1120 - 140 * (1 - k); d.line((ax - 170, ay - 170, ax, ay), fill=AZULC, width=18); d.polygon([(ax + 24, ay + 24), (ax - 56, ay + 10), (ax + 10, ay - 56)], fill=AZULC)
        d.rounded_rectangle((640, SUELO_Y - 110, 950, SUELO_Y + 30), 18, outline=AZULC, width=8)
    if firma_u > 0:
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); n = len(FIRMA); items = [(s_, clamp(firma_u * n - i)) for i, s_ in enumerate(FIRMA)]
        grafito(L, items, 14, ORO_G); c.alpha_composite(L.filter(ImageFilter.GaussianBlur(7))); c.alpha_composite(L)
        r = random.Random(int(T * 12)); dl = ImageDraw.Draw(c)
        for s_, uu in items:
            if uu <= 0: continue
            P = parcial(s_, uu)
            for j in range(0, len(P), 2):
                px, py = P[j]; qx, qy = px + r.uniform(-12, 12), py + r.uniform(-12, 12)
                if r.random() < .5: dl.ellipse((qx - 3, qy - 3, qx + 3, qy + 3), fill=r.choice(((255, 255, 255), (255, 120, 200), (120, 220, 255))))
            if 0 < uu < 1: tip = P[-1]
    if ultima > 0:
        k = clamp(ultima); g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle((590, SUELO_Y - 120, 640, SUELO_Y + 10), 16, fill=(255, 220, 120, int(230 * k * (.6 + .4 * math.sin(T * 8))))); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)))
    if glow > 0: chispas(c, 800, SUELO_Y - 40, T, glow, 7, 200)
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle((96, 548, 986, 1316), fill=255); c.putalpha(ImageChops.multiply(c.getchannel("A"), m))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((116, 574, 1006, 1342), fill=(30, 20, 40, 90)); out = sh.filter(ImageFilter.GaussianBlur(14)); out.alpha_composite(c)
    if mano and tip is not None: mano_crayon(out, tip, T, .7, gira=-35, col=(240, 140, 210), cold=(180, 70, 150))
    return out
@lru_cache(2)
def _carta_mini(firma):
    return carta_g(0, firma_u=1 if firma else 0).crop((96, 548, 986, 1316))
def carta_colgada(c, x, y, s, T, firma=False, amp=6):
    """La carta colgando del hilo (prendida de una esquina con un ojalito), meciéndose."""
    im = _carta_mini(firma); paste_rot(c, im, x, y + im.height * s / 2, s, amp * math.sin(T * 2.6))
    d = ImageDraw.Draw(c); d.ellipse((x - 10, y + 2, x + 10, y + 22), outline=OL, width=4)
def puno(c, x, y, s):
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((x - 80 * s, y, x + 80 * s, y + 300 * s), 26 * s, fill=(200, 40, 50), outline=OL, width=7); d.rectangle((x - 80 * s, y, x + 80 * s, y + 40 * s), fill=CREMA, outline=OL, width=5)
    d.rounded_rectangle((x - 100 * s, y - 150 * s, x + 100 * s, y + 20 * s), 60 * s, fill=PIEL, outline=OL, width=7)
    for j in range(4): fy = y - 130 * s + j * 36 * s; d.arc((x - 30 * s, fy, x + 110 * s, fy + 40 * s), 270, 90, fill=OL, width=5)
def globero(c, x, y, s, T, dedos=0, habla=False):
    """El señor de los globos: bigote, gorra, delantal, un ramo de globos de colores; levanta los dedos al contar."""
    for i, (dx_, dy_, col) in enumerate(((-160, -560, (80, 170, 240)), (0, -640, (250, 210, 60)), (160, -560, (120, 210, 110)), (-80, -760, (240, 120, 200)), (90, -780, (180, 120, 240)))):
        bx, by = x + 230 * s + dx_ * s + 10 * math.sin(T * 2 + i), y + dy_ * s
        hilo(c, (x + 230 * s, y - 40 * s), (bx, by + 180 * s * .6), T, 1, 6, 3); globo(c, bx, by, .6 * s, T, col, tuple(int(v * .7) for v in col))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((x - 170 * s, y + 80 * s, x + 170 * s, y + 700 * s), 90 * s, fill=(70, 110, 170), outline=OL, width=8); d.rectangle((x - 110 * s, y + 200 * s, x + 110 * s, y + 620 * s), fill=(240, 236, 220), outline=OL, width=6)
    d.ellipse((x - 140 * s, y - 180 * s, x + 140 * s, y + 120 * s), fill=PIEL, outline=OL, width=8)
    d.pieslice((x - 150 * s, y - 220 * s, x + 150 * s, y + 20 * s), 180, 360, fill=(200, 50, 50), outline=OL, width=7); d.rectangle((x - 20 * s, y - 112 * s, x + 200 * s, y - 86 * s), fill=(200, 50, 50), outline=OL, width=5)
    for sx_ in (-1, 1): d.ellipse((x + sx_ * 50 * s - 13 * s, y - 50 * s, x + sx_ * 50 * s + 13 * s, y - 22 * s), fill=OL)
    d.ellipse((x - 24 * s, y - 20 * s, x + 24 * s, y + 24 * s), fill=(230, 150, 120), outline=OL, width=4)
    d.pieslice((x - 80 * s, y + 10 * s, x + 80 * s, y + 70 * s), 180, 360, fill=(90, 70, 60), outline=OL, width=4)
    m = (14 + 10 * abs(math.sin(T * 14))) * s if habla else 6 * s; d.ellipse((x - 26 * s, y + 52 * s, x + 26 * s, y + 52 * s + m), fill=(120, 40, 40), outline=OL, width=4)
    if dedos:
        hx, hy = x - 280 * s, y + 40 * s; d.line((x - 150 * s, y + 220 * s, hx, hy + 80 * s), fill=OL, width=int(70 * s)); d.line((x - 150 * s, y + 220 * s, hx, hy + 80 * s), fill=(70, 110, 170), width=int(56 * s))
        d.rounded_rectangle((hx - 60 * s, hy, hx + 60 * s, hy + 110 * s), 40 * s, fill=PIEL, outline=OL, width=6)
        for j in range(dedos): fx = hx - 40 * s + j * 30 * s; d.rounded_rectangle((fx - 13 * s, hy - 110 * s, fx + 13 * s, hy + 20 * s), 13 * s, fill=PIEL, outline=OL, width=5)
def nino(c, x, y, s, col, T, i=0):
    d = ImageDraw.Draw(c); b = 8 * math.sin(T * 5 + i)
    d.rounded_rectangle((x - 80 * s, y - 40 * s + b, x + 80 * s, y + 260 * s), 50 * s, fill=col, outline=OL, width=6)
    d.ellipse((x - 70 * s, y - 180 * s + b, x + 70 * s, y - 40 * s + b), fill=PIEL, outline=OL, width=6); d.pieslice((x - 74 * s, y - 192 * s + b, x + 74 * s, y - 80 * s + b), 180, 360, fill=((60, 40, 30), (20, 20, 30), (150, 90, 40))[i % 3])
    for sx_ in (-1, 1): d.ellipse((x + sx_ * 26 * s - 7 * s, y - 112 * s + b, x + sx_ * 26 * s + 7 * s, y - 96 * s + b), fill=OL)
    d.arc((x - 24 * s, y - 92 * s + b, x + 24 * s, y - 60 * s + b), 20, 160, fill=OL, width=5)
    d.line((x + 70 * s, y + 20 * s, x + 130 * s, y - 120 * s), fill=OL, width=int(30 * s)); d.line((x + 70 * s, y + 20 * s, x + 130 * s, y - 120 * s), fill=col, width=int(20 * s))
def globo_suelto(c, x, y, s, T, col, i=0):
    hilo(c, (x, y + 180 * s), (x + 8 * math.sin(T * 3 + i), y + 420 * s), T, 1, 8, 3); globo(c, x, y, s, T, col, tuple(int(v * .7) for v in col))
    d = ImageDraw.Draw(c); cy = y + 380 * s; d.rectangle((x - 50 * s, cy, x + 50 * s, cy + 66 * s), fill=(250, 246, 236), outline=OL, width=4); d.line((x - 50 * s, cy, x, cy + 34 * s, x + 50 * s, cy), fill=(200, 190, 170), width=3)
def mejillas_dulce(c, hx, hy, s, T):
    d = ImageDraw.Draw(c)
    for sx_, col in ((-1, (240, 80, 120)), (1, (80, 180, 240))):
        x, y = hx + sx_ * 112 * s, hy + 128 * s; d.ellipse((x - 60 * s, y - 48 * s, x + 60 * s, y + 48 * s), fill=PIEL, outline=OL, width=max(2, int(3 * s))); d.ellipse((x - 34 * s, y - 20 * s, x + 14 * s, y + 14 * s), fill=(250, 170, 170))
        tx = x + sx_ * 54 * s; d.polygon([(tx, y), (tx + sx_ * 40 * s, y - 22 * s), (tx + sx_ * 40 * s, y + 22 * s)], fill=col, outline=OL)
def espalda_mama(c):
    """Tu espalda: suéter de punto verde con trenzas, donde Mateo apoya la hoja."""
    d = ImageDraw.Draw(c); d.rectangle((0, 0, W, H), fill=(70, 130, 100))
    for x in range(-40, W + 40, 140):
        for y in range(0, H, 60): d.arc((x, y, x + 70, y + 70), 200, 340, fill=(50, 105, 80), width=8); d.arc((x + 70, y, x + 140, y + 70), 200, 340, fill=(50, 105, 80), width=8)
        d.line((x + 70, 0, x + 70, H), fill=(90, 150, 118), width=6)
def mateo_espalda(c, x, y, s, T, paso=0.0):
    """Mateo de espaldas caminando: pelo, suéter navideño por detrás, piernas que se alternan."""
    d = ImageDraw.Draw(c); sw = math.sin(paso * 9)
    for sx_, ph in ((-1, sw), (1, -sw)): d.rounded_rectangle((x + sx_ * 50 * s - 32 * s, y + 360 * s - 20 * s * ph, x + sx_ * 50 * s + 32 * s, y + 560 * s), 22 * s, fill=(50, 60, 90), outline=OL, width=5)
    d.rounded_rectangle((x - 150 * s, y + 60 * s, x + 150 * s, y + 420 * s), 70 * s, fill=(200, 40, 50), outline=OL, width=7)
    for i in range(5): xx = x - 120 * s + i * 60 * s; d.polygon([(xx, y + 250 * s), (xx + 22 * s, y + 222 * s), (xx + 44 * s, y + 250 * s), (xx + 22 * s, y + 278 * s)], fill=(250, 250, 250))
    d.line((x - 150 * s, y + 200 * s, x + 150 * s, y + 200 * s), fill=(40, 130, 70), width=int(14 * s)); d.line((x - 150 * s, y + 300 * s, x + 150 * s, y + 300 * s), fill=(40, 130, 70), width=int(14 * s))
    d.ellipse((x - 130 * s, y - 200 * s, x + 130 * s, y + 80 * s), fill=(110, 70, 40), outline=OL, width=7)
    for sx_ in (-1, 1): d.ellipse((x + sx_ * 130 * s - 26 * s, y - 90 * s, x + sx_ * 130 * s + 26 * s, y - 30 * s), fill=PIEL, outline=OL, width=5)
    d.polygon([(x - 20 * s, y - 196 * s), (x + 10 * s, y - 250 * s), (x + 30 * s, y - 190 * s)], fill=(110, 70, 40), outline=OL)
    return (x + 150 * s, y + 260 * s)
def dibujo_cohete(c, x, y, s, rot, T, firma_k=0.0):
    g = Image.new("RGBA", (int(560 * s), int(440 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(g); w_, h_ = g.size
    d.rectangle((4, 4, w_ - 4, h_ - 4), fill=(20, 30, 70), outline=OL, width=6)
    for i in range(14): rr = random.Random(i); px, py = rr.uniform(20, w_ - 20), rr.uniform(20, h_ - 60); d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=(255, 250, 200))
    cx = w_ * .45; d.rounded_rectangle((cx - 50 * s, 120 * s, cx + 50 * s, 300 * s), 30 * s, fill=(240, 240, 250), outline=OL, width=5); d.polygon([(cx - 50 * s, 130 * s), (cx, 50 * s), (cx + 50 * s, 130 * s)], fill=(230, 60, 60), outline=OL)
    d.ellipse((cx - 22 * s, 170 * s, cx + 22 * s, 214 * s), fill=(120, 200, 250), outline=OL, width=4); d.polygon([(cx - 40 * s, 300 * s), (cx, 380 * s), (cx + 40 * s, 300 * s)], fill=(255, 170, 60))
    if firma_k > 0:
        k = back(clamp(firma_k)); d.text((w_ - 30 * s, h_ - 40 * s), "MATEO", font=font(F_HAND, int(54 * s * k)), fill=(255, 220, 120), anchor="rm")
        d.ellipse((w_ - 210 * s, h_ - 90 * s, w_ - 10 * s, h_ - 0 * s), outline=ORO, width=6)
    paste_rot(c, g, x, y, 1.0, rot)

# ================================================================ tiempos
T_FIRMA = WW("L08", "m") - .1
TS_FIRMA = [WW("L08", l, k) - .1 for l, k in (("m", 0), ("a", 1), ("t", 1), ("e", 3), ("o", 0))]
def u_firma(T):
    u = 0.0
    for i, t in enumerate(TS_FIRMA):
        if T >= t: u = (i + clamp((T - t) / .38)) / 5
    return u
# ---------------------------------------------------------------- L01 · amarró su carta a un globo rojo; cuando contaron tres, no lo soltó
@esc(0)
def gancho1(T, t0):
    c = plaza(T, 6); tir = 30 * math.sin(T * 7); gy = 380 + tir
    globo(c, 560 + 20 * math.sin(T * 3), gy, 1.15, T); P = hilo(c, (560, gy + 210), (540, 1360), T, 2, 18, 6)
    carta_colgada(c, P[10][0], P[10][1], .42, T, amp=10); puno(c, 540, 1340 + 20 * math.sin(T * 7 + .5), 1.2)
    c = view(c, 540, 900, 1.05 + .03 * math.sin(T * 7)); rotulo(c, "¡NO LO SOLTÓ!", 548, 420, 96, ROJO_N, CREMA, -3, k=pop(T, -.3, .2)); return c
@esc(WW("L01", "cuando") - .12)
def tres1(T, t0):
    c = plaza(T, 3); up = 380 * u_(T, WW("L01", "tres"), 1.6)
    for i, (x, col) in enumerate(((180, (80, 170, 240)), (860, (250, 210, 60)))): globo_suelto(c, x, 760 - up * (1 + .3 * i), .55, T, col, i); nino(c, x - 40, 1250, .8, ((120, 190, 120), (220, 120, 160))[i], T, i)
    globero(c, 540, 980, .8, T, dedos=3 if T > WW("L01", "tres") - .1 else (2 if T > WW("L01", "tres") - .5 else 1), habla=True)
    c = view(c, 540, 1000, 1.02); return rotulo_r(c, "1, 2… ¡3!", T, WW("L01", "tres") - .05, ORO, OL, sz=120)
@esc(WW("L01", "no") - .12)
def nosolto1(T, t0):
    c = plaza(T, 8); globo(c, 820, 360 + 20 * math.sin(T * 6), .8, T); hilo(c, (820, 510), (700, 1200), T, 2, 14, 5); nav(c, "enojado", 460, 860, 1.1, T); puno(c, 700, 1180, .9)
    return view(c, 540, 900, 1.04 + .05 * u_(T, t0, 1.5))
# ---------------------------------------------------------------- L02 · «¡No, no, no! ¡Le falta mi nombre! ¡Santa no va a saber quién se la manda!»
@esc(S("L02") - .12)
def nono2(T, t0):
    c = plaza(T, 10); nav(c, "susto", 540, 840, 1.25, T, "L02"); globo(c, 900, 300, .5, T); c = view(c, 540, 900, 1.06 + .05 * u_(T, t0, 1.2)); return rotulo_r(c, "¡NO, NO, NO!", T, t0 + .1, ROJO_N, CREMA, sz=120)
@esc(WW("L02", "le") - .12)
def falta2(T, t0):
    c = plaza(T, 16); oscuro(c, .15); c.alpha_composite(carta_g(T, hueco=u_(T, WW("L02", "nombre") - .1, .3))); c = view(c, 640, 1100, 1.45 + .05 * u_(T, t0, 1.6))
    return rotulo_r(c, "¡SIN NOMBRE!", T, WW("L02", "nombre") - .05, ROJO_N, CREMA, sz=120)
@esc(WW("L02", "santa") - .12)
def quien2(T, t0):
    c = plaza(T, 6); globo(c, 540, 520 + 20 * math.sin(T * 4), 1.0, T); P = hilo(c, (540, 710), (540, 1500), T, 2, 16, 5); carta_colgada(c, P[9][0], P[9][1], .5, T, amp=12)
    c = view(c, 540, 960, 1.02 + .05 * u_(T, t0, 1.6)); return rotulo_r(c, "¿QUIÉN LA MANDA?", T, WW("L02", "quién") - .05, AZULC, CREMA, sz=104)
# ---------------------------------------------------------------- L03 · el globo jala hacia arriba; Mateo jala hacia abajo
def flecha_v(c, x, y, s, up, col):
    d = ImageDraw.Draw(c); sg = -1 if up else 1; P = [(x - 50 * s, y), (x + 50 * s, y), (x + 50 * s, y + sg * 120 * s), (x + 110 * s, y + sg * 120 * s), (x, y + sg * 240 * s), (x - 110 * s, y + sg * 120 * s), (x - 50 * s, y + sg * 120 * s)]
    d.polygon(P, fill=col, outline=OL); d.line(P + [P[0]], fill=OL, width=7)
@esc(S("L03") - .12)
def arriba3(T, t0):
    c = plaza(T, 4); gy = 330 - 40 * abs(math.sin(T * 6)); globo(c, 540, gy, 1.1, T); P = hilo(c, (540, gy + 200), (540, 1500), T, 2, 12, 6); carta_colgada(c, P[8][0], P[8][1], .38, T)
    flecha_v(c, 860, 520, 1.0, True, ORO); c = view(c, 540, 900, 1.04); return rotulo_r(c, "ARRIBA", T, WW("L03", "arriba") - .05, ORO, OL, y=1240, sz=120)
@esc(WW("L03", "mateo") - .12)
def abajo3(T, t0):
    c = plaza(T, 8); hilo(c, (600, 0), (600, 1150), T, 1, 10, 6); nav(c, "enojado", 480, 860 + 20 * math.sin(T * 9), 1.05, T); puno(c, 600, 1140 + 20 * math.sin(T * 9), .9)
    flecha_v(c, 880, 900, .9, False, ROJO_N); c = view(c, 540, 940, 1.04); return rotulo_r(c, "ABAJO", T, WW("L03", "abajo") - .05, ROJO_N, CREMA, sz=120)
# ---------------------------------------------------------------- L04 · «¡Me lleva, mami! ¡Me voy volando al Polo Norte!» (momento para niños)
@esc(S("L04") - .12)
def lleva4(T, t0):
    c = plaza(T, 4); banca(c, 540, 1460, 1.0); lift = 40 * abs(math.sin(T * 5)); gy = 330 - lift
    globo(c, 600, gy, 1.2, T); hilo(c, (600, gy + 215), (640, 720 - lift), T, 1, 10, 6); nav(c, "susto", 540, 860 - lift, .9, T, "L04")
    c = view(c, 540, 960, 1.02); return rotulo_r(c, "¡ME LLEVA!", T, WW("L04", "lleva") - .05, ROJO_N, CREMA, y=1500, sz=110)
@esc(WW("L04", "me", 1) - .12)
def vuela4(T, t0):
    c = plaza(T, 3); banca(c, 540, 1560, .9); e = ease(u_(T, t0, .8)); lift = 120 * e + 30 * math.sin(T * 6); gy = 300 - lift
    globo(c, 560, gy, 1.25, T, brillo=.5); hilo(c, (560, gy + 225), (600, 780 - lift), T, 1, 10, 6); nav(c, "feliz", 520, 900 - lift, .85, T, "L04"); chispas(c, 520, 1300 - lift, T, t0, 6, 240)
    c = view(c, 540, 960, 1.02 + .04 * e); return rotulo_r(c, "¡AL POLO NORTE!", T, WW("L04", "polo") - .05, VERDE_N, CREMA, y=1500, sz=104)
# ---------------------------------------------------------------- L05 · lo bajas de la banca, con un dulce de la abuela en cada cachete
@esc(S("L05") - .12)
def baja5(T, t0):
    c = plaza(T, 6); banca(c, 540, 1520, 1.0); e = ease(u_(T, t0 + .1, .9)); y = 820 + 180 * e; nav(c, "neutral", 540, y, .95, T)
    d = ImageDraw.Draw(c)
    for sx_ in (-1, 1): d.line((540 + sx_ * 560, y + 700, 540 + sx_ * 170, y + 420), fill=OL, width=96); d.line((540 + sx_ * 560, y + 700, 540 + sx_ * 170, y + 420), fill=(90, 150, 118), width=80); d.ellipse((540 + sx_ * 170 - 56, y + 364, 540 + sx_ * 170 + 56, y + 476), fill=PIEL, outline=OL, width=6)
    return view(c, 540, 1000, 1.02)
@esc(WW("L05", "con") - .12)
def cachetes5(T, t0):
    c = plaza(T, 12); hx, hy, s = 540, 760, 1.4; nav(c, "neutral", hx, hy, s, T); mejillas_dulce(c, hx, hy, s * (1 + .03 * math.sin(T * 12)), T)
    c = view(c, 540, 840, 1.08 + .05 * u_(T, t0, 1.5)); return rotulo_r(c, "UN DULCE EN CADA CACHETE", T, WW("L05", "cachete") - .05, ORO, OL, sz=82)
# ---------------------------------------------------------------- L06 · el nombre va al final de la carta: abajo, a la derecha
@esc(S("L06") - .12)
def final6(T, t0):
    c = plaza(T, 16); oscuro(c, .2); c.alpha_composite(carta_g(T, flecha=u_(T, WW("L06", "abajo") - .1, .4))); e = ease(u_(T, t0, 1.2)); c = view(c, 540 + 140 * e, 900 + 300 * e, 1.0 + .45 * e)
    return rotulo_r(c, "AL FINAL", T, WW("L06", "final") - .05, VERDE_N, CREMA, y=420, sz=110)
@esc(WW("L06", "abajo") - .12)
def derecha6(T, t0):
    c = plaza(T, 16); oscuro(c, .2); c.alpha_composite(carta_g(T, flecha=1)); c = view(c, 720, 1180, 1.6)
    return rotulo_r(c, "ABAJO A LA DERECHA", T, WW("L06", "derecha") - .05, AZULC, CREMA, y=420, sz=96)
# ---------------------------------------------------------------- L07 · «¿Hasta abajo? ¿Como el nombre en mis dibujos?»
@esc(S("L07") - .12)
def hasta7(T, t0):
    c = plaza(T, 10); nav(c, "concentra", 540, 820, 1.2, T, "L07"); return view(c, 540, 880, 1.06 + .05 * u_(T, t0, 1.2))
@esc(WW("L07", "como") - .12)
def cohete7(T, t0):
    c = plaza(T, 16); oscuro(c, .2); dibujo_cohete(c, 540, 900, 1.6, -3, T, firma_k=u_(T, t0 + .25, .3)); return view(c, 540, 900, 1.02 + .04 * u_(T, t0, 1.5))
# ---------------------------------------------------------------- L08 · apoya la hoja en tu espalda y escribe con brillantina: M, A, T, E, O
@esc(S("L08") - .12)
def espalda8(T, t0):
    c = plaza(T, 6); e = ease(u_(T, t0 + .1, .6)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((220 - 300 * (1 - e), 900, 760 - 300 * (1 - e), 1920), 200, fill=(70, 130, 100), outline=OL, width=8); d.ellipse((330 - 300 * (1 - e), 620, 650 - 300 * (1 - e), 940), fill=(90, 60, 40), outline=OL, width=8)
    nav(c, "concentra", 820, 900, .85, T); im = _carta_mini(False); paste_rot(c, im, 490 - 300 * (1 - e), 1300, .5, -6)
    c = view(c, 540, 1100, 1.02); return rotulo_r(c, "EN TU ESPALDA", T, WW("L08", "espalda") - .05, ORO, OL, sz=110)
@esc(WW("L08", "escribe") - .12)
def pluma8(T, t0):
    c = plaza(T, 14); oscuro(c, .2); d = ImageDraw.Draw(c); a = math.radians(-40 + 6 * math.sin(T * 5)); x, y = 540, 900; L_ = 480
    x0, y0, x1, y1 = x - L_ * math.cos(a), y - L_ * math.sin(a), x + L_ * math.cos(a), y + L_ * math.sin(a)
    d.line((x0, y0, x1, y1), fill=OL, width=92); d.line((x0, y0, x1, y1), fill=(240, 140, 210), width=76)
    for i in range(7): t = i / 7; px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; d.ellipse((px - 10, py - 10, px + 10, py + 10), fill=(255, 240, 160))
    chispas(c, x1, y1, T, t0, 8, 220); c = view(c, 540, 900, 1.02 + .05 * u_(T, t0, 1.5)); return rotulo_r(c, "¡BRILLANTINA!", T, WW("L08", "brillantina") - .05, (240, 140, 210), CREMA, sz=110)
@esc(T_FIRMA)
def firma8(T, t0):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 255)); espalda_mama(c); g = carta_g(T, firma_u=u_firma(T), mano=u_firma(T) < 1)
    g = g.rotate(-6 + 2 * math.sin(T * 3), center=(800, SUELO_Y), resample=Image.BICUBIC); c.alpha_composite(g); c = view(c, 760, 1220, 2.0)
    i = sum(1 for t in TS_FIRMA if T >= t)
    if i: rotulo(c, "MATEO"[:i], 556, 420, 110, (240, 140, 210), CREMA, -3, k=pop(T, TS_FIRMA[i - 1], .18))
    return c
# ---------------------------------------------------------------- L09 · «¡MATEO! ¡Quedó chueca por tu espalda, pero brilla!»
@esc(S("L09") - .12)
def chueca9(T, t0):
    c = plaza(T, 16); oscuro(c, .2); c.alpha_composite(carta_g(T, firma_u=1, glow=t0)); c = view(c, 760, 1200, 1.6 - .1 * u_(T, t0, 1.6))
    k = pop(T, WW("L09", "chueca") - .05, .2)
    return rotulo_r(c, "¡CHUECA… PERO BRILLA!", T, WW("L09", "chueca") - .05, (240, 140, 210), CREMA, sz=92) if k > 0 else rotulo_r(c, "¡MATEO!", T, t0 + .05, ORO, OL, sz=130)
@esc(WW("L09", "pero") - .12)
def brilla9(T, t0):
    c = plaza(T, 10); nav(c, "feliz", 540, 820, 1.25, T, "L09"); chispas(c, 540, 820, T, t0, 8, 420); return view(c, 540, 880, 1.06)
# ---------------------------------------------------------------- L10 · doble nudo; el señor de los globos vuelve a contar: uno, dos…
def nudo(c, x, y, s, k):
    d = ImageDraw.Draw(c)
    for j in range(2):
        if k > j * .5: kk = clamp((k - j * .5) * 2); r = 40 * s * back(kk); d.ellipse((x - r * 1.4, y + j * 50 * s - r, x + r * 1.4, y + j * 50 * s + r), outline=(120, 120, 130), width=int(12 * s))
@esc(S("L10") - .12)
def nudo10(T, t0):
    c = plaza(T, 14); oscuro(c, .1); hilo(c, (540, 0), (540, 700), T, 1, 4, 10); im = _carta_mini(True); paste_rot(c, im, 540, 700 + im.height * .55 / 2, .55, 2 * math.sin(T * 3))
    nudo(c, 540, 660, 1.4, u_(T, WW("L10", "doble") - .2, .8)); c = view(c, 540, 820, 1.4)
    return rotulo_r(c, "DOBLE NUDO", T, WW("L10", "nudo") - .05, ORO, OL, y=1300, sz=110)
@esc(WW("L10", "el") - .12)
def cuenta10(T, t0):
    c = plaza(T, 6); n = 2 if T > WW("L10", "dos") - .1 else (1 if T > WW("L10", "uno") - .1 else 0); globero(c, 540, 900, .9, T, dedos=n, habla=n > 0)
    c = view(c, 540, 960, 1.04 + .05 * u_(T, t0, 2))
    if n: rotulo(c, ("UNO…", "DOS…")[n - 1], 556, 420, 130, ORO, OL, -3, k=pop(T, WW("L10", ("uno", "dos")[n - 1]) - .1, .2))
    return c
# ---------------------------------------------------------------- L11 · «¡Tampoco! Luego luego la mando. Le falta una palabra.»
@esc(WW("L10", "uno") - .12)
def uno10(T, t0):
    c = plaza(T, 10); n = 2 if T > WW("L10", "dos") - .1 else 1; globero(c, 640, 760, 1.25, T, dedos=n, habla=True)
    c = view(c, 520, 820, 1.08); rotulo(c, ("UNO…", "DOS…")[n - 1], 556, 420, 130, ORO, OL, -3, k=pop(T, WW("L10", ("uno", "dos")[n - 1]) - .1, .2)); return c
@esc(S("L11") - .12)
def tampoco11(T, t0):
    c = plaza(T, 6); globo(c, 700, 320, .9, T); hilo(c, (700, 485), (620, 1150), T, 2, 12, 5); nav(c, "enojado", 440, 880, 1.0, T, "L11"); puno(c, 620, 1140, .85)
    c = view(c, 540, 940, 1.04); return rotulo_r(c, "¡TAMPOCO!", T, t0 + .1, ROJO_N, CREMA, sz=130)
@esc(WW("L11", "le") - .12)
def palabra11(T, t0):
    c = plaza(T, 12); calido(c, .3); nav(c, "neutral", 540, 820, 1.3, T, "L11"); c = view(c, 540, 880, 1.08 + .05 * u_(T, t0, 1.5)); return rotulo_r(c, "LE FALTA UNA PALABRA", T, WW("L11", "palabra") - .05, ORO, OL, sz=90)
# ---------------------------------------------------------------- L12 · una sola: la última de toda la carta
@esc(S("L12") - .12)
def ultima12(T, t0):
    c = plaza(T, 16); oscuro(c, .25); c.alpha_composite(carta_g(T, firma_u=1, ultima=u_(T, t0 + .2, .3))); c = view(c, 480, 1150, 1.7 + .1 * u_(T, t0, 2.4))
    return rotulo_r(c, "LA ÚLTIMA", T, WW("L12", "última") - .05, ORO, OL, sz=120)
# ---------------------------------------------------------------- L13 · «Es que esa me da miedo escribirla.» (también escrita en pantalla)
@esc(S("L13") - .12)
def miedo13(T, t0):
    c = plaza(T, 18); oscuro(c, .3); calido(c, .5); nav(c, "timido", 540, 1180, 1.1, T, "L13"); d = ImageDraw.Draw(c); txt = "Esa me da miedo|escribirla."
    n = int(len(txt) * clamp((T - t0 - .05) / max(.3, E("L13") - t0 - .05)) + .999); fnt = font(F_HAND, 120); a, _, b = txt[:n].partition("|")
    d.text((540, 560), a, font=fnt, fill=CREMA, anchor="mm", stroke_width=8, stroke_fill=OL)
    if b: d.text((540, 720), b, font=fnt, fill=ORO, anchor="mm", stroke_width=8, stroke_fill=OL)
    return view(c, 540, 900, 1.02 + .03 * u_(T, t0, 1.5))
# ---------------------------------------------------------------- L14 · el globo a la muñeca; camina a casa con la carta flotando, como una estrella roja
@esc(S("L14") - .12)
def muneca14(T, t0):
    c = plaza(T, 14); calido(c, .3); d = ImageDraw.Draw(c); x, y = 540, 1100
    d.rounded_rectangle((x - 110, y, x + 110, y + 700), 40, fill=(200, 40, 50), outline=OL, width=8); d.rectangle((x - 110, y, x + 110, y + 50), fill=CREMA, outline=OL, width=6)
    d.rounded_rectangle((x - 120, y - 200, x + 120, y + 30), 80, fill=PIEL, outline=OL, width=8)
    k = u_(T, t0 + .2, .8); d.ellipse((x - 124, y + 60 - 30 * k, x + 124, y + 130 - 30 * k), outline=(120, 120, 130), width=12)
    for j in range(4): fy = y - 180 + j * 44; d.arc((x - 40, fy, x + 130, fy + 50), 270, 90, fill=OL, width=6)
    hilo(c, (x + 110, y + 90), (x + 200, 0), T, 1, 10, 8); return view(c, 540, 960, 1.04 + .05 * u_(T, t0, 1.6))
@esc(WW("L14", "camina") - .12)
def camina14(T, t0):
    c = plaza(T, 2); calido(c, .4); p = T - t0; e = clamp(p / 2.8); s = .75 - .2 * e; x, y = 540 + 30 * math.sin(p * 2), 1060 - 120 * e
    hand = mateo_espalda(c, x, y, s, T, p); gy = y - 560 * s; globo(c, x + 120 * s, gy, .8 * s / .75, T, brillo=.4); P = hilo(c, (x + 120 * s, gy + 160 * s), hand, T, 2, 10, 4)
    carta_colgada(c, P[2][0], P[2][1], .2 * s / .75, T, firma=True, amp=8); return view(c, 540, 1000, 1.02)
@esc(WW("L14", "con") - .12)
def flota14(T, t0):
    c = plaza(T, 6); calido(c, .45); x, y = 540, 1300; hand = mateo_espalda(c, x, y, .9, T, T); gy = 560 + 12 * math.sin(T * 3); globo(c, 640, gy, .9, T, brillo=.6)
    P = hilo(c, (640, gy + 170), hand, T, 2, 10, 5); carta_colgada(c, P[2][0], P[2][1], .26, T, firma=True, amp=10); return view(c, 540, 1000, 1.04 + .04 * u_(T, t0, 1.6))
@esc(WW("L14", "como") - .12)
def estrella14(T, t0):
    c = plaza(T, 6); calido(c, .5); oscuro(c, .1); gy = 520 + 15 * math.sin(T * 3); globo(c, 540, gy, 1.1, T, brillo=1.0); chispas(c, 540, gy, T, t0, 8, 300)
    P = hilo(c, (540, gy + 205), (560, 1700), T, 2, 10, 5); carta_colgada(c, P[6][0], P[6][1], .36, T, firma=True, amp=8)
    c = view(c, 540, 900, 1.02 + .05 * u_(T, t0, 2)); return rotulo_r(c, "UNA ESTRELLA ROJA", T, WW("L14", "estrella") - .05, ROJO_N, CREMA, y=1500, sz=96)
# ---------------------------------------------------------------- L15 · el dilema + cierre (corte seco)
T_Q = S("L15") - .12; T_O = WW("L15", "o") - .12
def _chips(c, T, voto=False):
    k = pop(T, T_Q + .05, .25)
    if k > 0: rotulo(c, "LE PREGUNTAS LA PALABRA", 556, 385, 62, ORO, OL, -3, k=k)
    k = pop(T, T_O, .25)
    if k > 0: rotulo(c, "ESPERAS A QUE LA DIGA", 556, 500, 64, ROJO_N, CREMA, 3, k=k)
    if voto:
        k = pop(T, T_O + .5, .25)
        if k > 0: rotulo(c, "VOTA Y COMENTA", 556, 608, 58, VERDE_N, CREMA, -2, k=k)
def _vuelta(c, T, t0):
    p = T - t0 + 3; s = .6; x, y = 540, 1180; hand = mateo_espalda(c, x, y, s, T, p); gy = y - 560 * s
    globo(c, x + 120 * s, gy, .64, T, brillo=.6); P = hilo(c, (x + 120 * s, gy + 128), hand, T, 2, 10, 4); carta_colgada(c, P[2][0], P[2][1], .16, T, firma=True, amp=8)
@esc(T_Q)
def dilema15(T, t0):
    c = plaza(T, 3); calido(c, .45); _vuelta(c, T, t0); c = view(c, 540, 1080, 1.02 + .04 * u_(T, t0, 2)); _chips(c, T); return c
@esc(T_O)
def final15(T, t0):
    c = plaza(T, 5); calido(c, .55); _vuelta(c, T, t0); c = view(c, 540, 1080, 1.06 + .04 * u_(T, t0, 2)); _chips(c, T, voto=True); return c

DIA_T[:] = []
_BARRAS.clear()
CH[:] = [ch for ch in CH if ch[4] != "L13"]      # «Esa me da miedo escribirla» ya va escrito en pantalla

SC.sort(key=lambda x: x[0])

SCENES = [(t, f) for t, f, s_ in SC]; SUAVES = {t for t, f, s_ in SC if s_}
IMPACTS = [.03, WW("L02", "no") + .05, WW("L11", "tampoco") + .05]
