
# ================================================================ DÍA 15 (227) — la tilde: PAPA → PAPÁ · la carta llena la pantalla; el mandil de papá
NOCHES = 6; DIAS_FALTAN = 15; LETRAS_ON = "NADAPARAMÍ.TRAEAPA"
MAND, MAND_D = (246, 240, 226), (214, 204, 186)
ORO_G = (250, 206, 70)
AZ_INK = (47, 70, 137)
def rotulo_r(c, txt, T, t, bg, fg, y=420, sz=100, rot=-3):
    k = pop(T, t, .22)
    if k > 0: rotulo(c, txt, 556, y, sz, bg, fg, rot, k=k)
    return c

# ---- fondo cálido desenfocado (luces del árbol), nunca un plano general del cuarto
@lru_cache(4)
def _calido(blur=18):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im); r = random.Random(1527)
    for y in range(H): k = y / H; d.line((0, y, W, y), fill=(int(120 - 60 * k), int(70 - 30 * k), int(60 - 20 * k)))
    for i in range(46):
        x, y, rr = r.randint(-40, W + 40), r.randint(0, H), r.randint(20, 70); col = r.choice(((255, 200, 90), (255, 120, 90), (120, 220, 140), (255, 240, 200), (120, 170, 255)))
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col + (255,))
    im = im.filter(ImageFilter.GaussianBlur(blur)); return im
def calido_bg(T, blur=18): return _calido(blur).copy()
@lru_cache(2)
def _mesa():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im); r = random.Random(77)
    for y in range(H): d.line((0, y, W, y), fill=(150 - y // 40, 100 - y // 60, 70 - y // 80))
    for i in range(40): x = r.randint(0, W); d.line((x, 0, x + r.randint(-40, 40), H), fill=(120, 80, 54), width=r.randint(2, 5))
    for i in range(10): x, y, rr = r.randint(0, W), r.randint(0, H), r.randint(30, 70); d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 210, 120))
    return im.filter(ImageFilter.GaussianBlur(10))

# ---- la carta completa: NADA PARA MÍ. TRAE A PAPA(Á)
P2 = [[(x + 212, y) for x, y in s] for s in P3]
A_NEW = LN("A", 478, SUELO_Y, GH, 96, 7042)
A2 = [[(x + 212, y) for x, y in s] for s in A_NEW]
A_NADA = LN("A", 750, 738, 150, 118, 7501)
A2X = 690; TILDE = _poli([(A2X - 18, SUELO_Y - GH - 22), (A2X + 34, SUELO_Y - GH - 68)], 6, 7502, .8)
@lru_cache(1)
def _carta_base():
    c = carta13(0, messy=0, at=3).crop((0, 0, W, H)); L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grafito(L, [(s_, 1) for s_ in P3 + A_NEW + P2 + A2], 22, ROJO_L); grafito(L, [(s_, 1) for s_ in A_NADA], 20, AZ_INK); c.alpha_composite(L)
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle((96, 548, 986, 1316), fill=255); c.putalpha(ImageChops.multiply(c.getchannel("A"), m))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((116, 574, 1006, 1342), fill=(30, 20, 40, 110)); out = sh.filter(ImageFilter.GaussianBlur(16)); out.alpha_composite(c); return out
def carta15(T, tilde_u=0.0, mano=False, glow=0.0, hl=None, star=0.0, guia=0.0, sombrero=0.0):
    c = _mesa().copy(); c.alpha_composite(_carta_base()); tip = None; d = ImageDraw.Draw(c)
    if hl:
        x0, y0, x1, y1, k = hl; g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle((x0, y0, x1, y1), 24, fill=(255, 230, 120, int(110 * k))); c.alpha_composite(g)
    if guia > 0:
        k = .5 + .5 * math.sin(T * 9)
        for i in range(5): t0_, t1_ = i / 5, (i + .5) / 5; P = TILDE; a, b = P[int(t0_ * (len(P) - 1))], P[int(t1_ * (len(P) - 1))]; d.line((a, b), fill=(60, 130, 230, int(255 * k)), width=10)
    if sombrero > 0:
        s = back(clamp(sombrero)); x, y = A2X + 8, SUELO_Y - GH - 60 + 8 * math.sin(T * 6)
        d.ellipse((x - 70 * s, y - 14 * s, x + 70 * s, y + 18 * s), fill=(60, 50, 70), outline=OL, width=5); d.rounded_rectangle((x - 40 * s, y - 80 * s, x + 40 * s, y + 4 * s), 10, fill=(60, 50, 70), outline=OL, width=5); d.rectangle((x - 40 * s, y - 24 * s, x + 40 * s, y - 8 * s), fill=ROJO_N)
    if tilde_u > 0:
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); grafito(L, [(TILDE, clamp(tilde_u))], 22, ROJO_L); c.alpha_composite(L)
        if tilde_u < 1: tip = parcial(TILDE, clamp(tilde_u))[-1]
    if glow > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); grafito(g, [(s_, 1) for s_ in P3 + A_NEW + P2 + A2] + [(TILDE, 1)], 30, ORO_G); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(16)))
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); grafito(L, [(s_, 1) for s_ in P3 + A_NEW + P2 + A2] + [(TILDE, 1)], 22, ROJO_L); c.alpha_composite(L); chispas(c, 560, SUELO_Y - 60, T, glow, 9, 320)
    if star > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((850 - 90, 640 - 90, 850 + 90, 640 + 90), fill=(255, 220, 120, int(200 * star))); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(26))); chispas(c, 850, 640, T, T - .3, 4, 110)
    if mano and tip is not None: mano_crayon(c, tip, T, .74, gira=-35, col=(40, 40, 50), cold=(20, 20, 30))
    return c
# ---- la mano de Mateo, plana sobre la hoja (palma abajo): estructura anatómica y contorno suave sin negro
def mano_plana(c, x, y, s, rot=0):
    """Mano derecha, vista de dorso, dedos hacia arriba-izquierda; capas: articulaciones → contorno orgánico con sombreado suave."""
    g = Image.new("RGBA", (int(640 * s), int(760 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(g); cx, cy = g.width * .55, g.height * .62
    PIEL_D = (214, 160, 128); PIEL_L = (252, 214, 186)
    palma = [(cx - 120 * s, cy - 70 * s), (cx + 110 * s, cy - 90 * s), (cx + 135 * s, cy + 60 * s), (cx + 80 * s, cy + 170 * s), (cx - 90 * s, cy + 160 * s)]
    nudillos = [(cx - 95 * s, cy - 72 * s), (cx - 30 * s, cy - 92 * s), (cx + 38 * s, cy - 88 * s), (cx + 98 * s, cy - 70 * s)]
    largos = (.86, 1.0, .9, .66); H_P = 240 * s
    d.rounded_rectangle((cx - 100 * s, cy + 120 * s, cx + 110 * s, g.height), 50 * s, fill=(200, 40, 50)); d.rectangle((cx - 100 * s, cy + 140 * s, cx + 110 * s, cy + 190 * s), fill=CREMA)
    for col, ww in ((PIEL_D, 1.18), (PIEL, 1.0)):
        d.polygon(palma, fill=col) if ww > 1 else d.polygon([(px + (cx - px) * .05, py + (cy - py) * .05) for px, py in palma], fill=col)
        for (nx, ny), lg in zip(nudillos, largos):
            L_ = H_P * lg; tx, ty = nx - L_ * .28, ny - L_; r_ = 30 * s * ww
            d.line((nx, ny, tx, ty), fill=col, width=int(2 * r_)); d.ellipse((tx - r_, ty - r_, tx + r_, ty + r_), fill=col); d.ellipse((nx - r_, ny - r_, nx + r_, ny + r_), fill=col)
        bx, by = cx - 110 * s, cy + 110 * s; mx, my = bx - 90 * s, by - 60 * s; ex, ey = mx - 40 * s, my - 70 * s; r_ = 32 * s * ww
        d.line((bx, by, mx, my), fill=col, width=int(2 * r_)); d.line((mx, my, ex, ey), fill=col, width=int(2 * r_ * .9)); d.ellipse((ex - r_ * .9, ey - r_ * .9, ex + r_ * .9, ey + r_ * .9), fill=col); d.ellipse((mx - r_, my - r_, mx + r_, my + r_), fill=col)
    for (nx, ny) in nudillos: d.ellipse((nx - 10 * s, ny - 6 * s, nx + 10 * s, ny + 6 * s), fill=PIEL_L)
    for (nx, ny), lg in zip(nudillos, largos):
        L_ = H_P * lg; tx, ty = nx - L_ * .28, ny - L_; d.ellipse((tx - 16 * s, ty - 18 * s, tx + 16 * s, ty + 6 * s), fill=(255, 226, 214))
    paste_rot(c, g.filter(ImageFilter.GaussianBlur(1.2)), x, y, 1.0, rot)
def carta_tapada(T, mano_dx=0.0, **kw):
    c = carta15(T, **kw); mano_plana(c, 860 + mano_dx, 1250, 1.15, 62); return c
# ---- el mandil de papá: le llega a los pies, con bolsillo, harina y espiga bordada
def mandil(c, hx, hy, s, T, piso=None, abrazo=0.0):
    d = ImageDraw.Draw(c); top = hy + 300 * s; piso = piso if piso is not None else hy + 2000 * s
    d.line((hx - 110 * s, hy + 230 * s, hx - 120 * s, top), fill=MAND_D, width=int(26 * s)); d.line((hx + 110 * s, hy + 230 * s, hx + 120 * s, top), fill=MAND_D, width=int(26 * s))
    w0 = 150 * s; wz = 175 * s; z = top + 330 * s; n = 14
    def ancho(y): k = clamp((y - z) / (520 * s)); return wz + (330 * s - wz) * (1 - (1 - k) ** 2)
    R = [(hx + w0, top), (hx + wz, z)]; Lf = [(hx - w0, top), (hx - wz, z)]
    for i in range(1, n + 1):
        y = z + (piso - z) * i / n; w = ancho(y); o = 16 * s * math.sin(i * .9 + T * 2)
        R.append((hx + w + o, y)); Lf.append((hx - w + o * .6, y))
    B = [(hx + ancho(piso) - (2 * ancho(piso)) * t, piso + 22 * s * math.sin(t * 7)) for t in [i / 6 for i in range(7)]]
    P = R + B[1:-1] + Lf[::-1]
    d.polygon(P, fill=MAND); d.line(P + [P[0]], fill=OL, width=max(4, int(7 * s)))
    for j in (-.6, -.2, .2, .6): d.line((hx + j * 120 * s, z + 60 * s, hx + j * 300 * s, piso - 10 * s), fill=MAND_D, width=max(3, int(8 * s)))
    d.line((hx - wz, z, hx + wz, z), fill=MAND_D, width=max(3, int(10 * s))); d.line((hx + wz, z, hx + wz + 60 * s, z + 90 * s), fill=MAND_D, width=max(3, int(8 * s)))
    d.rounded_rectangle((hx - 70 * s, top + 150 * s, hx + 70 * s, top + 260 * s), 16 * s, fill=MAND_D, outline=OL, width=max(3, int(4 * s)))
    d.line((hx + 30 * s, top + 160 * s, hx + 44 * s, top + 90 * s), fill=(40, 40, 50), width=max(4, int(12 * s)))
    for k in range(5): d.ellipse((hx - 120 * s + k * 18 * s, top + 120 * s - k * 20 * s, hx - 94 * s + k * 18 * s, top + 138 * s - k * 20 * s), fill=(230, 180, 80))
    r = random.Random(5)
    for k in range(8): x, y = hx + r.uniform(-200, 200) * s, r.uniform(z + 40 * s, min(piso, z + 900 * s)); d.ellipse((x - 18 * s, y - 10 * s, x + 18 * s, y + 10 * s), fill=(255, 255, 255))
    if abrazo > 0:
        for sx_ in (-1, 1): d.ellipse((hx + sx_ * 60 * s - 70 * s, top + 220 * s, hx + sx_ * 60 * s + 70 * s, top + 330 * s), fill=PIEL, outline=OL, width=max(3, int(5 * s)))
def mateo_mandil(c, hx, hy, s, T, kind="neutral", lid=None, piso=None, abrazo=0.0):
    nav(c, kind, hx, hy, s, T, lid); mandil(c, hx, hy, s, T, piso, abrazo)
def papa_tuber(c, x, y, s, T, k=1.0):
    if k <= 0: return
    s *= back(clamp(k)); d = ImageDraw.Draw(c); B, BD = (200, 150, 90), (160, 110, 60)
    d.ellipse((x - 150 * s, y - 110 * s, x + 150 * s, y + 110 * s), fill=B, outline=OL, width=7)
    for px, py in ((-80, -40), (60, 50), (90, -60), (-40, 60)): d.ellipse((x + px * s - 10 * s, y + py * s - 6 * s, x + px * s + 10 * s, y + py * s + 6 * s), fill=BD)
    for sx_ in (-1, 1): d.ellipse((x + sx_ * 45 * s - 14 * s, y - 30 * s, x + sx_ * 45 * s + 14 * s, y), fill=OL)
    d.arc((x - 40 * s, y - 10 * s, x + 40 * s, y + 40 * s), 20, 160, fill=OL, width=6)
def regalo(c, x, y, s, T, abre=0.0):
    d = ImageDraw.Draw(c)
    d.rectangle((x - 160 * s, y - 120 * s, x + 160 * s, y + 140 * s), fill=(60, 150, 220), outline=OL, width=7); d.rectangle((x - 22 * s, y - 120 * s, x + 22 * s, y + 140 * s), fill=ROJO_N)
    ly = y - 120 * s - 120 * s * abre; d.rectangle((x - 180 * s, ly - 50 * s, x + 180 * s, ly), fill=(60, 150, 220), outline=OL, width=7); d.rectangle((x - 22 * s, ly - 50 * s, x + 22 * s, ly), fill=ROJO_N)
    papa_tuber(c, x, y - 140 * s - 60 * abre * s, .7 * s, T, abre)
def juguete_x(c, x, y, s, k):
    if k <= 0: return
    d = ImageDraw.Draw(c); s *= back(clamp(k))
    d.rounded_rectangle((x - 120 * s, y - 60 * s, x + 120 * s, y + 40 * s), 20 * s, fill=(60, 140, 230), outline=OL, width=6); d.ellipse((x - 100 * s, y + 10 * s, x - 40 * s, y + 70 * s), fill=OL); d.ellipse((x + 40 * s, y + 10 * s, x + 100 * s, y + 70 * s), fill=OL)
    d.line((x - 150 * s, y - 110 * s, x + 150 * s, y + 110 * s), fill=ROJO_N, width=int(22 * s)); d.line((x + 150 * s, y - 110 * s, x - 150 * s, y + 110 * s), fill=ROJO_N, width=int(22 * s))
def aroma(c, x, y, s, T):
    d = ImageDraw.Draw(c)
    for j in range(3):
        P = [(x + (j - 1) * 80 * s + 26 * s * math.sin(T * 3 + i * .5 + j), y - i * 22 * s) for i in range(14)]; d.line(P, fill=(255, 255, 255), width=int(12 * s), joint="curve")

# ================================================================ tiempos
HL_ULT = (560, SUELO_Y - GH - 30, 820, SUELO_Y + 20)
# ---------------------------------------------------------------- L01 · le pide una sola cosa a Santa; hoy por fin te deja leer su carta
@esc(0)
def gancho1(T, t0):
    c = carta_tapada(T, mano_dx=6 * math.sin(T * 4)); e = ease(clamp(T / 2.5)); c = view(c, 540, 860 + 60 * e, 1.0 + .08 * e)
    rotulo(c, "SOLO PIDE UNA COSA", 548, 420, 84, ROJO_N, CREMA, -3, k=pop(T, -.3, .2)); return c
@esc(WW("L01", "y") - .12)
def fin1(T, t0):
    c = carta_tapada(T, star=.6); c = view(c, 560, 1080, 1.35 - .08 * u_(T, t0, 2)); return rotulo_r(c, "¡POR FIN TE DEJA LEERLA!", T, WW("L01", "fin") - .05, ORO, OL, sz=84)
# ---------------------------------------------------------------- L02 · «Pero no te rías, mami. Creo que la última palabra me quedó mal escrita.»
@esc(S("L02") - .12)
def rias2(T, t0):
    c = calido_bg(T); mateo_mandil(c, 540, 820, 1.25, T, "timido", "L02"); c = view(c, 540, 900, 1.06 + .05 * u_(T, t0, 1.6)); return rotulo_r(c, "NO TE RÍAS", T, WW("L02", "rías") - .05, AZULC, CREMA, sz=110)
@esc(WW("L02", "creo") - .12)
def mal2(T, t0):
    c = carta_tapada(T, mano_dx=10 * math.sin(T * 9), hl=(*HL_ULT[:4], .5 + .5 * math.sin(T * 6))); c = view(c, 560, 1160, 1.55)
    return rotulo_r(c, "¿MAL ESCRITA?", T, WW("L02", "mal") - .05, ROJO_N, CREMA, sz=110)
# ---------------------------------------------------------------- L03 · quita la mano despacio: NADA PARA MÍ. TRAE A PAPA (la cámara no sale de la carta)
@esc(S("L03") - .12)
def quita3(T, t0):
    e = ease(u_(T, t0 + .1, 1.4)); c = carta15(T); mano_plana(c, 860 + 420 * e, 1250 + 120 * e, 1.15, 62); return view(c, 560, 1100, 1.3 - .25 * e)
@esc(WW("L03", "nada") - .12)
def lee3(T, t0):
    ts = [WW("L03", "nada"), WW("L03", "trae"), WW("L03", "papa")]; i = sum(1 for t in ts if T >= t - .08)
    zonas = ((140, 580, 960, 940), (140, 960, 960, SUELO_Y - GH - 20), HL_ULT[:4]); hl = (*zonas[max(0, i - 1)], 1.0) if i else None
    c = carta15(T, hl=hl); c = view(c, 540, 930, 1.0)
    return rotulo_r(c, "PAPA", T, WW("L03", "papa") - .05, ORO, OL, y=1460, sz=120)
# ---------------------------------------------------------------- L04 · «¡Papa no! ¡Yo no quiero una papa! ¡Santa me va a traer una papa!» (el chiste, encima de la carta)
@esc(S("L04") - .12)
def papa4(T, t0):
    c = carta15(T, hl=(*HL_ULT[:4], .8)); papa_tuber(c, 860, SUELO_Y - 220, 1.1, T, u_(T, t0 + .15, .3)); c = view(c, 640, 1100, 1.5)
    return rotulo_r(c, "¿UNA PAPA?", T, WW("L04", "papa", 1) - .05, ROJO_N, CREMA, sz=120)
@esc(WW("L04", "yo") - .12)
def papa4b(T, t0):
    c = calido_bg(T); mateo_mandil(c, 540, 820, 1.2, T, "susto", "L04"); papa_tuber(c, 860, 520, .8, T, u_(T, t0, .3)); return view(c, 540, 900, 1.06)
@esc(WW("L04", "santa") - .12)
def regalo4(T, t0):
    c = carta15(T); oscuro(c, .25); regalo(c, 540, 980, 1.6, T, u_(T, WW("L04", "papa", 2) - .3, .4)); c = view(c, 540, 960, 1.02)
    return rotulo_r(c, "¡SANTA LE TRAE UNA PAPA!", T, WW("L04", "traer") - .05, ROJO_N, CREMA, y=1460, sz=80)
# ---------------------------------------------------------------- L05 · le falta el sombrerito: una rayita arriba de la última A (sobre la carta)
@esc(S("L05") - .12)
def sombrero5(T, t0):
    c = carta15(T, sombrero=u_(T, WW("L05", "sombrerito") - .1, .3)); c = view(c, 690, 1150, 2.0 - .2 * u_(T, t0, 1.8)); return rotulo_r(c, "UN SOMBRERITO", T, WW("L05", "sombrerito") - .05, ORO, OL, sz=110)
@esc(WW("L05", "una") - .12)
def rayita5(T, t0):
    c = carta15(T, guia=1); c = view(c, 690, 1140, 2.2); return rotulo_r(c, "UNA RAYITA ARRIBA", T, WW("L05", "rayita") - .05, AZULC, CREMA, sz=96)
# ---------------------------------------------------------------- L06 · «¿Un sombrerito chiquito? ¿Y con eso ya no es papa?»
@esc(S("L06") - .12)
def chiquito6(T, t0):
    c = calido_bg(T); mateo_mandil(c, 540, 820, 1.25, T, "concentra", "L06"); c = view(c, 540, 900, 1.06 + .05 * u_(T, t0, 1.8)); return rotulo_r(c, "¿CHIQUITO?", T, WW("L06", "chiquito") - .05, ORO, OL, sz=120)
@esc(WW("L06", "y") - .12)
def papa6(T, t0):
    c = carta15(T, sombrero=1, hl=(*HL_ULT[:4], .6)); c = view(c, 640, 1130, 1.7 + .1 * u_(T, t0, 1.6)); return rotulo_r(c, "¿YA NO ES PAPA?", T, WW("L06", "papa") - .05, ROJO_N, CREMA, sz=110)
# ---------------------------------------------------------------- L07 · saca el bolígrafo del mandil (le llega a los pies) y pone la rayita, trazo a trazo
@esc(S("L07") - .12)
def boli7(T, t0):
    c = calido_bg(T); d = ImageDraw.Draw(c); d.rectangle((0, 0, W, H), fill=MAND); 
    for j in range(-3, 4): d.line((540 + j * 160, 0, 540 + j * 190, H), fill=MAND_D, width=10)
    d.rounded_rectangle((240, 820, 840, 1400), 50, fill=MAND_D, outline=OL, width=10); e = ease(u_(T, t0 + .2, .9)); y = 900 - 420 * e
    d.line((560, y, 610, y - 420), fill=OL, width=64); d.line((560, y, 610, y - 420), fill=(40, 40, 50), width=50); d.polygon([(560 - 20, y), (560 + 20, y), (555, y + 60)], fill=(200, 200, 210), outline=OL)
    c = view(c, 540, 900, 1.02); return rotulo_r(c, "EL BOLÍGRAFO", T, WW("L07", "bolígrafo") - .05, AZULC, CREMA, y=1500, sz=104)
@esc(WW("L07", "de", 1) - .12)
def mandil7(T, t0):
    c = calido_bg(T, 12); d = ImageDraw.Draw(c); d.rectangle((0, 1560, W, H), fill=(120, 80, 60)); mateo_mandil(c, 540, 700, .6, T, "feliz", None, piso=1640)
    c = view(c, 540, 1060, 1.02 + .04 * u_(T, t0, 2)); return rotulo_r(c, "EL MANDIL DE PAPÁ", T, WW("L07", "mandil") - .05, ORO, OL, sz=100)
@esc(WW("L07", "y", 0) - .12)
def tilde7(T, t0):
    u = u_(T, t0 + .15, max(.4, E("L07") - t0 - .1)); c = carta15(T, tilde_u=u, mano=u < 1); c = view(c, 690, 1150, 2.1)
    return rotulo_r(c, "LA RAYITA", T, WW("L07", "rayita") - .05, ROJO_N, CREMA, sz=110)
# ---------------------------------------------------------------- L08 · «Pa… pá. ¡PAPÁ! ¡La P era de papá, mami!» (la revelación: la palabra brilla)
@esc(S("L08") - .12)
def papa8(T, t0):
    t1, t2, t3 = WW("L08", "pa"), WW("L08", "pá"), WW("L08", "papá")
    hl = (380, SUELO_Y - GH - 30, 560, SUELO_Y + 20, 1) if T < t2 - .05 else ((560, SUELO_Y - GH - 80, 760, SUELO_Y + 20, 1) if T < t3 - .08 else None)
    c = carta15(T, tilde_u=1, hl=hl, glow=t3 if T >= t3 - .08 else 0); e = ease(u_(T, t3 - .08, .5)); c = view(c, 560, 1180 - 60 * e, 1.9 - .4 * e)
    if T >= t3 - .08: rotulo(c, "¡PAPÁ!", 556, 420, 150, ORO, OL, -3, k=pop(T, t3 - .05, .22))
    return c
@esc(WW("L08", "la") - .12)
def era8(T, t0):
    c = calido_bg(T); mateo_mandil(c, 540, 800, 1.2, T, "feliz", "L08"); chispas(c, 540, 820, T, t0, 9, 460); c = view(c, 540, 880, 1.06)
    return rotulo_r(c, "¡LA P ERA DE PAPÁ!", T, WW("L08", "p") - .05, ROJO_N, CREMA, sz=96)
# ---------------------------------------------------------------- L09 · la carta entera, legible: «Nada para mí. Trae a papá.» (también en pantalla)
@esc(S("L09") - .12)
def lee9(T, t0):
    c = carta15(T, tilde_u=1); e = ease(u_(T, t0, 1.6)); return view(c, 540, 1150 - 220 * e, 1.5 - .5 * e)
@esc(WW("L09", "con") - .12)
def estrella9(T, t0):
    c = carta15(T, tilde_u=1, star=1); c = view(c, 820, 700, 2.0 - .3 * u_(T, t0, 2)); return rotulo_r(c, "SU ESTRELLA DORADA", T, WW("L09", "dorada") - .05, ORO, OL, y=1300, sz=96)
@esc(WW("L09", "nada") - .5)
def completa9(T, t0):
    c = carta15(T, tilde_u=1, star=.5 + .5 * u_(T, WW("L09", "dorada") - .2, .3)); e = ease(u_(T, t0, 3)); c = view(c, 540, 930 + 10 * e, 1.0 + .03 * e)
    k = u_(T, WW("L09", "nada") - .1, .4)
    if k > 0:
        d = ImageDraw.Draw(c); f = font(F_HAND, 92); a = int(255 * k)
        d.rounded_rectangle((90, 1400, 990, 1560), 40, fill=(30, 24, 40, int(200 * k))); d.text((540, 1480), "Nada para mí. Trae a papá.", font=f, fill=(255, 236, 170, a), anchor="mm")
    return c
# ---------------------------------------------------------------- L10 · «Es que siempre trabaja en Nochebuena. Y yo no quiero juguetes. Quiero que cene con nosotros.»
@esc(S("L10") - .12)
def trabaja10(T, t0):
    c = calido_bg(T); mateo_mandil(c, 540, 800, 1.3, T, "timido", "L10"); c = view(c, 540, 880, 1.08 + .05 * u_(T, t0, 2)); return rotulo_r(c, "TRABAJA EN NOCHEBUENA", T, WW("L10", "nochebuena") - .05, AZULC, CREMA, sz=80)
@esc(WW("L10", "y") - .12)
def juguetes10(T, t0):
    c = calido_bg(T); mateo_mandil(c, 400, 860, 1.0, T, "neutral", "L10"); juguete_x(c, 830, 640, .9, u_(T, WW("L10", "juguetes") - .15, .3)); return view(c, 540, 920, 1.04)
@esc(WW("L10", "quiero", 1) - .12)
def cene10(T, t0):
    c = calido_bg(T); calido(c, .4); mateo_mandil(c, 540, 760, 1.4, T, "timido", "L10"); c = view(c, 540, 840, 1.12 + .05 * u_(T, t0, 2)); return rotulo_r(c, "QUE CENE CON NOSOTROS", T, WW("L10", "cene") - .05, ORO, OL, sz=86)
# ---------------------------------------------------------------- L11 · se abraza al mandil, que le arrastra por el suelo y todavía huele a pan
@esc(S("L11") - .12)
def abraza11(T, t0):
    c = calido_bg(T, 12); d = ImageDraw.Draw(c); d.rectangle((0, 1560, W, H), fill=(120, 80, 60)); x = 540 + 60 * math.sin((T - t0) * 2.2)
    mateo_mandil(c, x, 700, .6, T, "feliz", None, piso=1700, abrazo=1); c = view(c, 540, 1080, 1.02 + .04 * u_(T, t0, 2)); return rotulo_r(c, "LE ARRASTRA POR EL SUELO", T, WW("L11", "suelo") - .05, ORO, OL, sz=82)
@esc(WW("L11", "que") - .12)
def arrastra11(T, t0):
    c = calido_bg(T, 12); d = ImageDraw.Draw(c); d.rectangle((0, 1100, W, H), fill=(120, 80, 60)); x = 540 + 120 * math.sin((T - t0) * 1.8)
    mandil(c, x, -900, 1.0, T, piso=1500); return view(c, 540, 1000, 1.02)
@esc(WW("L11", "todavía") - .12)
def pan11(T, t0):
    c = calido_bg(T); calido(c, .5); mateo_mandil(c, 540, 820, 1.25, T, "timido", None, abrazo=1); aroma(c, 540, 1500, 1.4, T); c = view(c, 540, 900, 1.06 + .05 * u_(T, t0, 1.5))
    return rotulo_r(c, "HUELE A PAN", T, WW("L11", "pan") - .05, ORO, OL, sz=110)
# ---------------------------------------------------------------- L12 · «¿Sí va a venir, mami? ¿Me lo prometes?»
@esc(S("L12") - .12)
def promete12(T, t0):
    c = calido_bg(T); calido(c, .45); mateo_mandil(c, 540, 760, 1.45, T, "timido", "L12"); c = view(c, 540, 820, 1.12 + .06 * u_(T, t0, 2.2)); return rotulo_r(c, "¿ME LO PROMETES?", T, WW("L12", "prometes") - .05, ROJO_N, CREMA, sz=104)
# ---------------------------------------------------------------- L13 · tú no sabes si le darán la noche libre; él te mira sin parpadear
@esc(S("L13") - .12)
def libre13(T, t0):
    c = calido_bg(T, 22); oscuro(c, .3); d = ImageDraw.Draw(c); x, y = 540, 900
    d.rounded_rectangle((x - 260, y - 300, x + 260, y + 300), 30, fill=CREMA, outline=OL, width=10); d.rectangle((x - 260, y - 300, x + 260, y - 160), fill=ROJO_N, outline=OL, width=10)
    d.text((x, y - 230), "DICIEMBRE", font=font(F_BAL, 64), fill=CREMA, anchor="mm"); d.text((x, y + 60), "24", font=font(F_BAL, 260), fill=OL, anchor="mm")
    k = u_(T, WW("L13", "libre") - .3, .3)
    if k > 0: d.text((x + 230, y - 260), "?", font=font(F_BAL, int(200 * back(k))), fill=AZULC, anchor="mm", stroke_width=8, stroke_fill=OL)
    c = view(c, 540, 900, 1.02 + .05 * u_(T, t0, 2)); return rotulo_r(c, "¿NOCHE LIBRE?", T, WW("L13", "noche") - .05, AZULC, CREMA, y=1320, sz=104)
@esc(WW("L13", "y") - .12)
def mirada13(T, t0):
    c = calido_bg(T); calido(c, .5); nav(c, "neutral", 540, 700, 2.2, T); return view(c, 540, 700, 1.0 + .18 * ease(u_(T, t0, 2.4)))
# ---------------------------------------------------------------- L14 · el dilema + cierre (corte seco)
T_Q = S("L14") - .12; T_O = WW("L14", "o") - .12
def _chips(c, T, voto=False):
    k = pop(T, T_Q + .05, .25)
    if k > 0: rotulo(c, "LE PROMETES QUE ESTARÁ", 556, 385, 64, ORO, OL, -3, k=k)
    k = pop(T, T_O, .25)
    if k > 0: rotulo(c, "NO PROMETES SIN SABER", 556, 500, 64, ROJO_N, CREMA, 3, k=k)
    if voto:
        k = pop(T, T_O + .5, .25)
        if k > 0: rotulo(c, "VOTA Y COMENTA", 556, 608, 58, VERDE_N, CREMA, -2, k=k)
@esc(T_Q)
def dilema14(T, t0):
    c = calido_bg(T); calido(c, .4); mateo_mandil(c, 540, 1040, 1.0, T, "timido"); c = view(c, 540, 1100, 1.02 + .04 * u_(T, t0, 2)); _chips(c, T); return c
@esc(T_O)
def final14(T, t0):
    c = calido_bg(T); calido(c, .5); mateo_mandil(c, 540, 1040, 1.0, T, "neutral"); c = view(c, 540, 1100, 1.05 + .04 * u_(T, t0, 2)); _chips(c, T, voto=True); return c

DIA_T[:] = [(WW("L08", "papá") - .05, DIAS_FALTAN, "NADAPARAMÍ.TRAEAPAPÁ.")]      # la palabra completa se enciende en la barra con «¡PAPÁ!»
_BARRAS.clear()
CH[:] = [ch for ch in CH if ch[4] != "L09"]      # «Nada para mí. Trae a papá.» va escrito en pantalla con la carta entera

SC.sort(key=lambda x: x[0])

SCENES = [(t, f) for t, f, s_ in SC]; SUAVES = {t for t, f, s_ in SC if s_}
IMPACTS = [.03, WW("L04", "papa") + .05, WW("L08", "papá") + .05]
