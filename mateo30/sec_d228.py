
# ================================================================ DÍA 16 (228) — los signos de pregunta: ¿VIENES? · la nota encima de la carta; papá: «Lo intento, campeón»
NOCHES = 5; DIAS_FALTAN = 16; LETRAS_ON = "NADAPARAMÍ.TRAEAPAPÁ."
ORO_G = (250, 206, 70)
AZ_INK = (47, 70, 137)
NOTA_C, NOTA_D = (255, 247, 196), (226, 208, 140)
def rotulo_r(c, txt, T, t, bg, fg, y=420, sz=100, rot=-3):
    k = pop(T, t, .22)
    if k > 0: rotulo(c, txt, 556, y, sz, bg, fg, rot, k=k)
    return c

# ---- fondos: mesa de madera (desenfocada), luces cálidas, la calle de noche
@lru_cache(2)
def _mesa():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im); r = random.Random(1677)
    for y in range(H): d.line((0, y, W, y), fill=(146 - y // 40, 98 - y // 60, 68 - y // 80))
    for i in range(40): x = r.randint(0, W); d.line((x, 0, x + r.randint(-40, 40), H), fill=(118, 78, 52), width=r.randint(2, 5))
    for i in range(10): x, y, rr = r.randint(0, W), r.randint(0, H), r.randint(30, 70); d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 210, 120))
    return im.filter(ImageFilter.GaussianBlur(10))
@lru_cache(4)
def _calido16(blur=18):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im); r = random.Random(1628)
    for y in range(H): k = y / H; d.line((0, y, W, y), fill=(int(60 - 30 * k), int(56 - 26 * k), int(96 - 30 * k)))
    for i in range(44):
        x, y, rr = r.randint(-40, W + 40), r.randint(0, H), r.randint(18, 64); col = r.choice(((255, 200, 90), (255, 120, 90), (120, 220, 140), (255, 240, 200), (120, 170, 255)))
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col + (255,))
    return im.filter(ImageFilter.GaussianBlur(blur))
def casa_bg(T, blur=18): return _calido16(blur).copy()
@lru_cache(3)
def _calle16(blur=8):
    im = _calle_bg().crop((W, 0, 2 * W, H)); d = ImageDraw.Draw(im)
    d.rectangle((380, 880, 700, 1300), fill=(60, 44, 40)); d.rectangle((400, 900, 680, 1300), fill=(255, 200, 120)); d.rectangle((530, 900, 550, 1300), fill=(60, 44, 40))   # el portal del edificio
    for x in (140, 940): d.rectangle((x - 8, 700, x + 8, 1300), fill=(40, 40, 56)); d.ellipse((x - 40, 660, x + 40, 720), fill=(255, 226, 150))                    # farolas
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
def calle16(T, blur=8):
    c = _calle16(blur).copy(); nieve(c, T, 40, 16, (0, 0, W, H), -20, 90); return c

# ---- la carta completa (con tilde y estrella), pequeña arriba; la nota encima
P2 = [[(x + 212, y) for x, y in s] for s in P3]
A_NEW = LN("A", 478, SUELO_Y, GH, 96, 7042)
A2 = [[(x + 212, y) for x, y in s] for s in A_NEW]
A_NADA = LN("A", 750, 738, 150, 118, 7501)
A2X = 690; TILDE = _poli([(A2X - 18, SUELO_Y - GH - 22), (A2X + 34, SUELO_Y - GH - 68)], 6, 7502, .8)
@lru_cache(1)
def _carta16():
    c = carta13(0, messy=0, at=3).crop((0, 0, W, H)); L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grafito(L, [(s_, 1) for s_ in P3 + A_NEW + P2 + A2 + [TILDE]], 22, ROJO_L); grafito(L, [(s_, 1) for s_ in A_NADA], 20, AZ_INK); c.alpha_composite(L)
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle((96, 548, 986, 1316), fill=255); c.putalpha(ImageChops.multiply(c.getchannel("A"), m))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((116, 574, 1006, 1342), fill=(30, 20, 40, 110)); out = sh.filter(ImageFilter.GaussianBlur(16)); out.alpha_composite(c)
    return out.crop((80, 530, 1030, 1370))                               # 950 × 840
CS, CX, CY = .7, 540, 700                                                # la carta, escalada, centrada arriba
@lru_cache(1)
def _carta_pq(): im = _carta16(); return im.resize((int(im.width * CS), int(im.height * CS)), Image.LANCZOS)

# la nota: hoja amarilla de libreta, marcador verde. Coordenadas de lienzo.
NB, NH = 1236, 170                                                       # renglón base y alto de letra
NX = {"¿": 160, "V": 282, "I": 382, "E": 462, "N": 574, "E2": 690, "S": 800, "?": 912}
def _ab(c0, c1, n=14):
    (x0, y0), (cx, cy), (x1, y1) = c0, c1[0], c1[1]
    return [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1) for t in [i / n for i in range(n + 1)]]
_x = NX["V"]
V_MAL = [_ab((_x - 66, NB - 150), ((_x - 30, NB - 20), (_x + 6, NB - 2))), _ab((_x + 6, NB - 2), ((_x + 10, NB - 110), (_x + 70, NB - 120)))]   # alas curvas: un pajarito chueco
V_MAL[1] += _ab((_x + 70, NB - 120), ((_x + 82, NB - 118), (_x + 84, NB - 104)), 5)[1:]
V_OK = [_poli([(_x - 56, NB - NH), (_x, NB)], 9, 1601, 1.2), _poli([(_x, NB), (_x + 56, NB - NH)], 9, 1602, 1.2)]
I_ = [_poli([(NX["I"], NB - NH), (NX["I"], NB)], 8, 1603, 1.2)]
E1 = LN("E", NX["E"], NB, NH, 78, 1604); E2 = LN("E", NX["E2"], NB, NH, 78, 1614)
N_ = Nn(NX["N"], NB, NH, 92, 1608)
_s = NX["S"]
S_ = [_ab((_s + 40, NB - 146), ((_s - 66, NB - 186), (_s - 30, NB - 100)), 10) + _ab((_s - 30, NB - 100), ((_s + 82, NB - 70), (_s + 20, NB - 4)), 10)[1:] + _ab((_s + 20, NB - 4), ((_s - 26, NB + 6), (_s - 44, NB - 20)), 6)[1:]]
def _gancho(cx, inv=False):
    """¿ o ?: el ganchito (un solo trazo) + el punto. inv=True: abre (¿), dibujado hacia abajo."""
    if not inv:
        g = _ab((cx - 40, NB - 130), ((cx - 30, NB - 186), (cx + 20, NB - 170)), 8) + _ab((cx + 20, NB - 170), ((cx + 66, NB - 140), (cx + 2, NB - 86)), 8)[1:] + [(cx + 2, NB - 60)]
        p = _oval(cx + 2, NB - 14, 10, 10, 16, int(cx))
    else:
        g = [(cx - 2, NB - NH + 80)] + _ab((cx - 2, NB - NH + 104), ((cx - 66, NB - 34), (cx - 20, NB)), 8)[0:] + _ab((cx - 20, NB), ((cx + 30, NB + 16), (cx + 40, NB - 40)), 8)[1:]
        p = _oval(cx - 2, NB - NH + 26, 10, 10, 16, int(cx))
    return [g, p]
Q_ABRE = _gancho(NX["¿"], True); Q_CIERRA = _gancho(NX["?"])
VIENES_SIN_V = I_ + E1 + N_ + E2 + S_
NOTA_BOX = (84, 958, 996, 1318); NOTA_ROT = -2.5
@lru_cache(1)
def _nota_papel():
    x0, y0, x1, y1 = NOTA_BOX; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((x0 + 10, y0 + 18, x1 + 10, y1 + 18), fill=(20, 12, 20, 120)); lay = lay.filter(ImageFilter.GaussianBlur(12)); d = ImageDraw.Draw(lay)
    r = random.Random(16); top = [(x0 + (x1 - x0) * i / 24, y0 + r.uniform(-6, 6)) for i in range(25)]          # borde de arriba arrancado de la libreta
    d.polygon(top + [(x1, y1), (x0, y1)], fill=NOTA_C)
    for y in range(y0 + 70, y1, 62): d.line((x0 + 20, y, x1 - 20, y), fill=(170, 200, 230), width=3)
    d.line((x0 + 64, y0 + 10, x0 + 64, y1), fill=(236, 150, 150), width=3)
    return lay.rotate(NOTA_ROT, center=((x0 + x1) / 2, (y0 + y1) / 2), resample=Image.BICUBIC)
def nota_items(v_mal=1.0, v_ok=0.0, qa=0.0, qc=0.0):
    it = [(s_, 1) for s_ in VIENES_SIN_V]
    if v_mal > 0: it += [(s_, 1) for s_ in V_MAL]
    it += [(s_, u) for s_, u in zip(V_OK, (clamp(v_ok * 2), clamp(v_ok * 2 - 1)))]
    it += [(Q_ABRE[0], clamp(qa * 1.25)), (Q_ABRE[1], clamp(qa * 5 - 4))] if NB else []
    it += [(Q_CIERRA[0], clamp(qc * 1.25)), (Q_CIERRA[1], clamp(qc * 5 - 4))]
    return it
def mesa16(T, carta=True, v_mal=1.0, v_ok=0.0, qa=0.0, qc=0.0, s_u=1.0, hl=None, guia_v=0.0, guia_q=0.0, glow=0.0, mano=None, arruga=0.0, manos=0.0):
    """La mesa: la carta pequeña arriba y la nota «VIENES» encima. mano: 'S' (acaba la S), 'qa', 'qc', 'v' → la mano con el marcador en la punta."""
    c = _mesa().copy()
    if carta: cp = _carta_pq(); c.alpha_composite(cp, (int(CX - cp.width / 2), int(CY - cp.height / 2)))
    c.alpha_composite(_nota_papel()); d = ImageDraw.Draw(c)
    if arruga > 0:
        for (x, y, a) in ((150, 1010, .5), (150, 1250, -.4), (930, 1000, -.5), (930, 1260, .4), (200, 1130, 0), (880, 1140, 0)):
            d.line((x, y, x + 70 * math.cos(a) * (1 if x < 540 else -1), y + 70 * math.sin(a)), fill=NOTA_D, width=int(6 * arruga))
    if hl:
        x0, y0, x1, y1, k = hl; g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle((x0, y0, x1, y1), 24, fill=(255, 230, 120, int(130 * k))); c.alpha_composite(g)
    if guia_v > 0:
        k = (.5 + .5 * math.sin(T * 9)) * clamp(guia_v)
        for s_ in V_OK:
            for i in range(0, len(s_) - 1, 2): d.line((s_[i], s_[i + 1]), fill=(60, 130, 230, int(255 * k)), width=12)
    if guia_q > 0:
        k = (.5 + .5 * math.sin(T * 9)) * clamp(guia_q)
        for s_ in Q_ABRE + Q_CIERRA:
            for i in range(0, len(s_) - 1, 2): d.line((s_[i], s_[i + 1]), fill=(60, 130, 230, int(255 * k)), width=12)
    items = nota_items(v_mal, v_ok, qa, qc)
    if s_u < 1: items = [(st, (s_u if st is S_[0] else u)) for st, u in items]
    if v_mal < 1 and v_mal > 0:
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); plumon(L, [(s_, 1) for s_ in V_MAL], 26, VERDE_P, v_mal); c.alpha_composite(L)
        items = [(st, u) for st, u in items if not any(st is v for v in V_MAL)]
    if glow > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); plumon(g, items, 40, ORO_G); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(16)))
    tip = plumon(c, items, 26, VERDE_P)
    if glow > 0: chispas(c, 540, 1140, T, glow, 9, 440)
    if mano and tip is None:
        tip = {"S": S_[0][-1], "qa": Q_ABRE[1][0], "qc": Q_CIERRA[1][0], "v": V_OK[1][-1]}[mano]
    if mano: mano_plumon(c, tip, T, .62, manga=AZULC)
    if manos > 0: manos_aprietan(c, T, manos)
    return c
def manos_aprietan(c, T, k=1.0, box=NOTA_BOX, s=1.0):
    """Las dos manos de Mateo agarrando la nota por los lados (sin contorno negro): pulgar encima del papel, dedos detrás."""
    x0, y0, x1, y1 = box; ym = (y0 + y1) / 2 + 30; d = ImageDraw.Draw(c); tr = 4 * k * math.sin(T * 40)
    for sx_, xe in ((-1, x0 + 30 * s), (1, x1 - 30 * s)):
        bx = xe + sx_ * 10 * s; by = ym + 30 * s + tr
        d.line((bx + sx_ * 60 * s, by + 120 * s, bx + sx_ * 260 * s, by + 420 * s), fill=(48, 92, 160), width=int(190 * s)); d.line((bx + sx_ * 60 * s, by + 120 * s, bx + sx_ * 260 * s, by + 420 * s), fill=AZULC, width=int(170 * s))
        for col, g in ((PIEL_S, 8), (PIEL, 0)):
            d.ellipse((bx - (110 + g) * s, by - (100 + g) * s, bx + (110 + g) * s, by + (120 + g) * s), fill=col)
            tx0, tx1 = (bx, xe - sx_ * 50 * s)                                               # el pulgar, encima de la hoja
            d.line((tx0, by - 40 * s, tx1, by - 70 * s + tr), fill=col, width=int((56 + g) * s)); d.ellipse((tx1 - (28 + g / 2) * s, by - (98 + g / 2) * s + tr, tx1 + (28 + g / 2) * s, by - (42 - g / 2) * s + tr), fill=col)
        d.ellipse((xe - sx_ * 50 * s - 14 * s, by - 90 * s + tr, xe - sx_ * 50 * s + 14 * s, by - 72 * s + tr), fill=(255, 226, 214))
NOTA_MINI_BOX = (NOTA_BOX[0] - 20, NOTA_BOX[1] - 30, NOTA_BOX[2] + 20, NOTA_BOX[3] + 30)
@lru_cache(2)
def _nota_mini(listo=True):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); c.alpha_composite(_nota_papel())
    plumon(c, nota_items(0 if listo else 1, 1 if listo else 0, 1 if listo else 0, 1 if listo else 0), 26, VERDE_P); return c.crop(NOTA_MINI_BOX)
def nota_en(c, x, y, s, rot=0, listo=True): paste_rot(c, _nota_mini(listo), x, y, s, rot)

# ---- el dedo de Mateo sobre el cristal (sin contorno negro) y papá
def dedo_suave(c, tip, T, s=1.0):
    x, y = tip[0] + 2 * math.sin(T * 30), tip[1] + 2 * math.cos(T * 26); d = ImageDraw.Draw(c)
    d.line((x + 260 * s, y + 330 * s, x + 700 * s, y + 1000 * s), fill=(48, 92, 160), width=int(250 * s)); d.line((x + 260 * s, y + 330 * s, x + 700 * s, y + 1000 * s), fill=AZULC, width=int(230 * s))
    for col, g in ((PIEL_S, 8), (PIEL, 0)):
        d.ellipse((x + (110 - g) * s, y + (110 - g) * s, x + (370 + g) * s, y + (360 + g) * s), fill=col)
        d.line((x + 20 * s, y + 20 * s, x + 190 * s, y + 180 * s), fill=col, width=int((62 + g) * s)); d.ellipse((x - (12 + g / 2) * s, y - (12 + g / 2) * s, x + (50 + g / 2) * s, y + (50 + g / 2) * s), fill=col)
        for k_ in (0, 1, 2): fx, fy = x + (330 + 10 * k_) * s, y + (150 + 60 * k_) * s; d.ellipse((fx - (48 + g) * s, fy - (40 + g) * s, fx + (48 + g) * s, fy + (40 + g) * s), fill=col)
    d.ellipse((x + 2 * s, y + 2 * s, x + 30 * s, y + 26 * s), fill=(255, 226, 214))
def papa_mochila(c, x, y, s, T, paso=0.0, espalda=True):
    """Papá a lo lejos (silueta) de espaldas, con la mochila de trabajo y las correas; camina."""
    by = 6 * s * abs(math.sin(paso * 6)); put(c, "papa_silueta", x, y - 810 * s - by, s)          # (x, y) = los pies
    if espalda:
        d = ImageDraw.Draw(c); top = y - by - 1330 * s; w = max(2, int(8 * s))
        d.rounded_rectangle((x - 175 * s, top, x + 175 * s, top + 400 * s), 70 * s, fill=(54, 96, 80), outline=(20, 18, 34), width=w)
        d.rounded_rectangle((x - 120 * s, top + 200 * s, x + 120 * s, top + 370 * s), 40 * s, fill=(44, 80, 66))
        d.arc((x - 60 * s, top - 50 * s, x + 60 * s, top + 40 * s), 180, 360, fill=(20, 18, 34), width=max(2, int(18 * s)))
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
def papa_lay(T, lid=None, expr="feliz", s=1.0, rot=0.0, cx=540, cy=900, nota=False):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); papa_cara(lay, cx, cy, s, T, lid, expr)
    if nota:
        nota_en(lay, cx - 20 * s, cy + 300 * s, .4 * s, -6); dl = ImageDraw.Draw(lay)
        for sx_ in (-1, 1):
            x_ = cx - 20 * s + sx_ * 190 * s
            for col, g in ((P_PIEL_S, 6), (P_PIEL, 0)): dl.ellipse((x_ - (34 + g) * s, cy + (262 - g) * s, x_ + (34 + g) * s, cy + (318 + g) * s), fill=col)
    if rot: lay = lay.rotate(rot, center=(cx, cy + 300 * s), resample=Image.BICUBIC)
    return lay
def calle_bg(T, blur=10): c = calle16(T, blur); calido(c, .25); return c

# ================================================================ tiempos
HL_V = (NX["V"] - 90, NB - NH - 30, NX["V"] + 100, NB + 24)
HL_W = (NX["V"] - 90, NB - NH - 30, NX["S"] + 70, NB + 24)
# ---------------------------------------------------------------- L01 · una sola pregunta a su papá; la respuesta no te la esperabas (frame 0: el marcador acaba la S)
@esc(0)
def gancho1(T, t0):
    su = .35 + .65 * u_(T, 0, .9); c = mesa16(T, s_u=su, mano="S" if su < 1 else None); e = ease(clamp(T / 2.4)); c = view(c, 540, 1000 - 40 * e, 1.0 + .07 * e)
    rotulo(c, "UNA SOLA PREGUNTA", 548, 420, 84, ROJO_N, CREMA, -3, k=pop(T, -.3, .2)); return c
@esc(WW("L01", "y") - .12)
def fin1(T, t0):
    c = mesa16(T, hl=(*HL_W, .5 + .5 * math.sin(T * 5))); c = view(c, 540, 1130, 1.5 - .1 * u_(T, t0, 2)); return rotulo_r(c, "NO TE LA ESPERABAS", T, WW("L01", "esperabas") - .05, ORO, OL, y=430, sz=90)
# ---------------------------------------------------------------- L02 · «¡Ándale, mami, que ya se va! ¡Mira, mi V parece un pajarito chueco!»
@esc(S("L02") - .12)
def andale2(T, t0):
    c = casa_bg(T); nav(c, "susto", 540, 800, 1.25, T, "L02"); c = view(c, 540, 880, 1.06 + .05 * u_(T, t0, 1.4)); return rotulo_r(c, "¡QUE YA SE VA!", T, WW("L02", "va") - .05, ROJO_N, CREMA, sz=110)
@esc(WW("L02", "mira") - .12)
def pajaro2(T, t0):
    c = mesa16(T, hl=(*HL_V, .7)); d = ImageDraw.Draw(c); k = u_(T, WW("L02", "pajarito") - .2, .3)
    if k > 0:                                                                               # el pajarito que «es» la V: aletea
        x, y = NX["V"] + 170, NB - 230; a = 22 * math.sin(T * 14); s = back(k)
        d.ellipse((x - 46 * s, y - 30 * s, x + 46 * s, y + 30 * s), fill=(120, 190, 240), outline=OL, width=5); d.ellipse((x + 30 * s, y - 40 * s, x + 66 * s, y - 4 * s), fill=(120, 190, 240), outline=OL, width=5)
        d.polygon([(x + 64 * s, y - 24 * s), (x + 90 * s, y - 18 * s), (x + 64 * s, y - 12 * s)], fill=ORO); d.ellipse((x + 46 * s, y - 30 * s, x + 54 * s, y - 22 * s), fill=OL)
        d.polygon([(x - 20 * s, y - 10 * s), (x - 70 * s, y - 60 * s - a * s), (x + 10 * s, y - 16 * s)], fill=(90, 160, 220), outline=OL)
    c = view(c, NX["V"] + 70, NB - 120, 2.3 - .15 * u_(T, t0, 2)); return rotulo_r(c, "¿UN PAJARITO CHUECO?", T, WW("L02", "pajarito") - .05, AZULC, CREMA, y=430, sz=86)
# ---------------------------------------------------------------- L03 · la nota dice VIENES, con marcador; no sonríe: aprieta el papel con las dos manos
@esc(S("L03") - .12)
def dice3(T, t0):
    ts = [WW("L03", "vienes"), WW("L03", "marcador")]; hl = (*HL_W, 1.0) if T >= ts[0] - .08 else None
    c = mesa16(T, hl=hl); e = ease(u_(T, t0, 2)); c = view(c, 540, 1120, 1.25 + .1 * e)
    return rotulo_r(c, "VIENES", T, WW("L03", "vienes") - .05, VERDE_N, CREMA, y=430, sz=120)
@esc(WW("L03", "sonríe") - .12)
def serio3(T, t0):
    c = casa_bg(T, 22); nav(c, "enojado", 540, 700, 2.0, T); return view(c, 540, 720, 1.0 + .08 * u_(T, t0, 1.2))
@esc(WW("L03", "aprieta") - .12)
def aprieta3(T, t0):
    k = u_(T, t0, .3); c = mesa16(T, arruga=k, manos=1); c = view(c, 540, 1100, 1.04 + .03 * math.sin(T * 3))
    return rotulo_r(c, "CON LAS DOS MANOS", T, WW("L03", "manos") - .05, ROJO_N, CREMA, y=430, sz=90)
# ---------------------------------------------------------------- L04 · «¡Y le falta algo! ¡No parece pregunta!»
@esc(S("L04") - .12)
def falta4(T, t0):
    c = casa_bg(T); nav(c, "concentra", 540, 800, 1.25, T, "L04"); c = view(c, 540, 880, 1.08); return rotulo_r(c, "LE FALTA ALGO", T, WW("L04", "algo") - .05, ORO, OL, sz=110)
@esc(WW("L04", "parece") - .12)
def nopreg4(T, t0):
    c = mesa16(T, arruga=1); d = ImageDraw.Draw(c); k = .5 + .5 * math.sin(T * 8)
    for x in (NX["¿"], NX["?"]): d.rounded_rectangle((x - 46, NB - NH - 10, x + 46, NB + 14), 14, outline=(214, 60, 60, int(255 * k)), width=8)
    c = view(c, 540, 1110, 1.2); return rotulo_r(c, "¿NO PARECE PREGUNTA?", T, WW("L04", "pregunta") - .05, ROJO_N, CREMA, y=430, sz=86)
# ---------------------------------------------------------------- L05 · la V son dos palitos que se juntan abajo; las preguntas llevan dos signos (guías sobre la nota)
@esc(S("L05") - .12)
def palitos5(T, t0):
    c = mesa16(T, arruga=1, guia_v=u_(T, WW("L05", "palitos") - .2, .3)); c = view(c, NX["V"] + 40, NB - 90, 2.4 - .15 * u_(T, t0, 2.4))
    return rotulo_r(c, "DOS PALITOS QUE SE JUNTAN", T, WW("L05", "palitos") - .05, AZULC, CREMA, y=430, sz=78)
@esc(WW("L05", "le") - .12)
def juntan5(T, t0):
    c = mesa16(T, arruga=1, guia_v=1); d = ImageDraw.Draw(c); k = .5 + .5 * math.sin(T * 8); x = NX["V"]
    d.ellipse((x - 26, NB - 26, x + 26, NB + 26), outline=(214, 60, 60, int(255 * k)), width=8)
    u = ease(u_(T, t0, .5))
    for sx_ in (-1, 1):
        ax, ay = x + sx_ * 120, NB - 190; bx, by = ax + (x + sx_ * 40 - ax) * u, ay + (NB - 40 - ay) * u
        if u > 0: d.line((ax, ay, bx, by), fill=ORO, width=14); ang = math.atan2(by - ay, bx - ax); d.polygon([(bx + 30 * math.cos(ang), by + 30 * math.sin(ang)), (bx + 24 * math.cos(ang + 2.2), by + 24 * math.sin(ang + 2.2)), (bx + 24 * math.cos(ang - 2.2), by + 24 * math.sin(ang - 2.2))], fill=ORO)
    return view(c, x + 10, NB - 80, 2.0)
@esc(WW("L05", "las") - .12)
def signos5(T, t0):
    c = mesa16(T, arruga=1, guia_q=u_(T, t0 + .1, .3)); c = view(c, 540, 1130, 1.22); return rotulo_r(c, "DOS SIGNOS", T, WW("L05", "signos") - .05, ORO, OL, y=430, sz=110)
# ---------------------------------------------------------------- L06 · «¿Dos? ¿Uno para abrir y otro para cerrar?»
@esc(S("L06") - .12)
def dos6(T, t0):
    c = casa_bg(T); nav(c, "susto", 540, 800, 1.25, T, "L06"); c = view(c, 540, 880, 1.06 + .05 * u_(T, t0, 1.4)); return rotulo_r(c, "¿DOS?", T, WW("L06", "dos") - .05, ORO, OL, sz=130)
@esc(WW("L06", "uno") - .12)
def abrir6(T, t0):
    c = mesa16(T, arruga=1, guia_q=1); c = view(c, 540, 1100, 1.22)
    for txt, x, t, col, fg in (("ABRIR", 210, WW("L06", "abrir"), VERDE_N, CREMA), ("CERRAR", 870, WW("L06", "cerrar"), ROJO_N, CREMA)):
        k = pop(T, t - .05, .22)
        if k > 0: rotulo(c, txt, x, 430, 80, col, fg, -3 if x < 540 else 3, k=k)
    return c
# ---------------------------------------------------------------- L07 · como dos abrazos; dibuja uno al principio, otro al final; la V ya no es pajarito (trazo a trazo)
@esc(S("L07") - .12)
def abrazos7(T, t0):
    c = mesa16(T, arruga=1, guia_q=1); d = ImageDraw.Draw(c); k = ease(u_(T, t0 + .1, .6))
    for sx_ in (-1, 1):                                                                     # dos bracitos que abrazan la palabra
        x = 540 + sx_ * (380 - 30 * k); d.arc((x - 160, 990, x + 160, 1300), 100 if sx_ < 0 else -80, 260 if sx_ < 0 else 80, fill=ROJO_N, width=24)
    if k > .5: corazones(c, 540, 1080, T, t0 + .4, 4, 16)
    c = view(c, 540, 1110, 1.2); return rotulo_r(c, "COMO DOS ABRAZOS", T, WW("L07", "abrazos") - .05, ROJO_N, CREMA, y=430, sz=96)
_T_A = WW("L07", "dibuja") - .05; _T_C = WW("L07", "otro") - .05; _T_V = WW("L07", "y") - .05
def _qa(T): return u_(T, _T_A + .05, max(.5, _T_C - _T_A - .25))
def _qc(T): return u_(T, _T_C + .05, max(.5, _T_V - _T_C - .2))
def _vk(T): return u_(T, _T_V + .25, max(.5, E("L07") - _T_V - .35))
@esc(_T_A - .07)
def abre7(T, t0):
    u = _qa(T); c = mesa16(T, arruga=1, qa=u, mano="qa" if u < 1 else None); return view(c, NX["¿"] + 40, NB - 90, 2.4)
@esc(_T_C - .07)
def cierra7(T, t0):
    u = _qc(T); c = mesa16(T, arruga=1, qa=1, qc=u, mano="qc" if u < 1 else None); return view(c, NX["?"] - 40, NB - 90, 2.4)
@esc(_T_V - .07)
def ve7(T, t0):
    k = _vk(T); c = mesa16(T, arruga=1, qa=1, qc=1, v_mal=1 - clamp(k * 8), v_ok=clamp((k - .1) / .9), mano="v" if 0 < k < 1 else None); c = view(c, NX["V"] + 30, NB - 90, 2.3)
    return rotulo_r(c, "YA NO ES PAJARITO", T, WW("L07", "pajarito") - .05, AZULC, CREMA, y=430, sz=92)
# ---------------------------------------------------------------- L08 · «¿VIENES? ¡Ya pregunta, mami!» (la nota completa brilla)
@esc(S("L08") - .12)
def vienes8(T, t0):
    c = mesa16(T, arruga=1, v_mal=0, v_ok=1, qa=1, qc=1, glow=t0 + .05); e = ease(u_(T, t0, .5)); c = view(c, 540, 1130, 1.45 - .25 * e)
    rotulo(c, "¿VIENES?", 556, 430, 140, ORO, OL, -3, k=pop(T, t0 + .05, .22)); return c
@esc(WW("L08", "ya") - .12)
def pregunta8(T, t0):
    c = casa_bg(T); nav(c, "feliz", 540, 800, 1.2, T, "L08"); nota_en(c, 820, 1110, .36, 8); c = view(c, 540, 900, 1.04)
    return rotulo_r(c, "¡YA PREGUNTA!", T, WW("L08", "pregunta") - .05, VERDE_N, CREMA, sz=110)
# ---------------------------------------------------------------- L09 · vaho en el cristal del balcón, un corazón; abajo, su papá sale con la mochila
def _vidrio(T, heart_u=0.0, papa_k=0.0, zoom=1.0, fog=1.0):
    fuera = calle16(T, 0); papa_mochila(fuera, 700 - 260 * papa_k, 1300, .16 + .0 * papa_k, T, paso=T)
    c = fuera.filter(ImageFilter.GaussianBlur(14)); fogl = Image.new("RGBA", (W, H), (214, 222, 236, int(150 * fog))); c.alpha_composite(fogl)
    HC = (560, 1120); R_ = 300
    pts = [(HC[0] + R_ * 16 * math.sin(t) ** 3 / 16, HC[1] - R_ * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in [math.pi * i / 40 for i in range(81)]]
    tip = None
    if heart_u > 0:
        q = parcial(pts, heart_u); m = Image.new("L", (W, H), 0); dm = ImageDraw.Draw(m); dm.line(q, fill=255, width=70, joint="curve")
        if heart_u >= 1: dm.polygon(pts, fill=255)
        c.paste(fuera, (0, 0), m.filter(ImageFilter.GaussianBlur(3))); tip = q[-1] if heart_u < 1 else None
    d = ImageDraw.Draw(c); r = random.Random(9)
    for i in range(9): x = r.randint(120, 960); y0 = r.randint(400, 1300); d.line((x, y0, x + 2, y0 + 60 + 40 * ((T * .3 + i * .1) % 1)), fill=(236, 242, 255), width=6)    # gotitas
    d.rectangle((0, 0, W, 170), fill=(236, 232, 220)); d.rectangle((0, 1640, W, H), fill=(236, 232, 220)); d.rectangle((0, 0, 70, H), fill=(236, 232, 220)); d.rectangle((W - 70, 0, W, H), fill=(236, 232, 220))  # marco del balcón
    d.line((70, 170, 70, 1640), fill=(190, 184, 170), width=10); d.line((W - 70, 170, W - 70, 1640), fill=(190, 184, 170), width=10)
    if tip: dedo_suave(c, tip, T, .9)
    return c
@esc(S("L09") - .12)
def vaho9(T, t0):
    c = Image.new("RGBA", (W, H), (20, 26, 52, 255)); c.alpha_composite(casa_bg(T, 26)); oscuro(c, .45); nav(c, "neutral", 540, 760, 1.5, T)
    vid = Image.new("RGBA", (W, H), (180, 200, 230, 40)); c.alpha_composite(vid); k = ease(u_(T, t0 + .25, .7)); g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if k > 0: ImageDraw.Draw(g).ellipse((540 - 300 * k, 1040 - 200 * k, 540 + 300 * k, 1040 + 200 * k), fill=(236, 242, 255, 200)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(c); d.line((0, 1500, W, 1500), fill=(236, 232, 220), width=40); d.line((540, 0, 540, 260), fill=(236, 232, 220), width=30)
    c = view(c, 540, 900, 1.04 + .05 * u_(T, t0, 1.5)); return rotulo_r(c, "VAHO EN EL CRISTAL", T, WW("L09", "vaho") - .05, AZULC, CREMA, y=430, sz=86)
@esc(WW("L09", "dibuja") - .12)
def corazon9(T, t0):
    u = u_(T, t0 + .1, max(.6, WW("L09", "abajo") - t0 - .3)); c = _vidrio(T, heart_u=u); return view(c, 540, 1050, 1.05)
@esc(WW("L09", "abajo") - .12)
def papa9(T, t0):
    c = _vidrio(T, heart_u=1, papa_k=u_(T, t0, 2.2)); c = view(c, 560, 1170, 1.55 + .15 * u_(T, t0, 2))
    return rotulo_r(c, "PAPÁ YA SALE", T, WW("L09", "papá") - .05, ROJO_N, CREMA, y=430, sz=100)
# ---------------------------------------------------------------- L10 · «¡Papá, espera! ¡Es para ti!»
@esc(S("L10") - .12)
def espera10(T, t0):
    c = calle_bg(T); x = 540 + 30 * math.sin((T - t0) * 9); nav(c, "susto", x, 820, 1.2, T, "L10"); d = ImageDraw.Draw(c)
    for i in range(4): y = 900 + i * 90; d.line((60, y, 220 - 40 * i, y), fill=(255, 255, 255), width=8)
    c = view(c, 540, 900, 1.06); return rotulo_r(c, "¡PAPÁ, ESPERA!", T, WW("L10", "espera") - .05, ROJO_N, CREMA, sz=110)
@esc(WW("L10", "es") - .12)
def parati10(T, t0):
    c = calle_bg(T, 16); e = ease(u_(T, t0, .5)); bx = (40, 840, 1040, 1300)
    nota_en(c, 540, 960 - 60 * e, 1.0 + .06 * e, -3); manos_aprietan(c, T, 1, (64, 758, 1016, 1102), .9); return view(c, 540, 1060, 1.04)
# ---------------------------------------------------------------- L11 · papá lee la nota despacio; se agacha a su altura; tarda en hablar
@esc(S("L11") - .12)
def lee11(T, t0):
    c = calle_bg(T); c.alpha_composite(papa_lay(T, None, "feliz", 1.2, 0, 560, 800, nota=True)); c = view(c, 560, 1000, 1.04 + .05 * u_(T, t0, 2))
    return rotulo_r(c, "LA LEE DESPACIO", T, WW("L11", "despacio") - .05, AZULC, CREMA, y=420, sz=96)
@esc(WW("L11", "se") - .12)
def agacha11(T, t0):
    c = calle_bg(T); e = ease(u_(T, t0 + .1, 1.2)); c.alpha_composite(papa_lay(T, None, "feliz", .8, 0, 770, 380 + 380 * e)); nav(c, "timido", 300, 760, .95, T)
    c = view(c, 540, 960, 1.04); return rotulo_r(c, "A SU ALTURA", T, WW("L11", "altura") - .05, ORO, OL, y=430, sz=100)
@esc(WW("L11", "tarda") - .12)
def tarda11(T, t0):
    c = calle_bg(T, 14); c.alpha_composite(papa_lay(T, None, "cansado", 1.5, 0, 540, 760)); c = view(c, 540, 820, 1.04 + .1 * ease(u_(T, t0, 2.6)))
    return rotulo_r(c, "TARDA EN HABLAR", T, WW("L11", "hablar") - .05, AZULC, CREMA, y=430, sz=96)
# ---------------------------------------------------------------- L12 · papá: «Lo intento, campeón. Primero tengo que pedírselo a mi jefe.»
@esc(S("L12") - .12)
def intento12(T, t0):
    c = calle_bg(T); c.alpha_composite(papa_lay(T, "L12", "feliz", 1.2, 0, 540, 800, nota=True)); c = view(c, 540, 960, 1.04 + .04 * u_(T, t0, 2))
    return rotulo_r(c, "LO INTENTO", T, WW("L12", "intento") - .05, ORO, OL, sz=110)
@esc(WW("L12", "primero") - .12)
def jefe12(T, t0):
    c = calle_bg(T, 14); c.alpha_composite(papa_lay(T, "L12", "cansado", 1.6, 0, 540, 760)); c = view(c, 540, 800, 1.06)
    return rotulo_r(c, "PRIMERO, SU JEFE", T, WW("L12", "jefe") - .05, AZULC, CREMA, y=430, sz=100)
# ---------------------------------------------------------------- L13 · «¿Intentar es sí, papá?» (también escrito en pantalla)
@esc(S("L13") - .12)
def essi13(T, t0):
    c = calle_bg(T, 16); calido(c, .3); nav(c, "timido", 540, 760, 1.45, T, "L13"); c = view(c, 540, 820, 1.1 + .06 * u_(T, t0, 1.6))
    k = u_(T, S("L13"), .3)
    if k > 0:
        d = ImageDraw.Draw(c); d.rounded_rectangle((90, 1170, 990, 1340), 40, fill=(30, 24, 40, int(210 * k))); d.text((540, 1255), "¿Intentar es sí, papá?", font=font(F_HAND, 100), fill=(255, 236, 170, int(255 * k)), anchor="mm")
    return c
# ---------------------------------------------------------------- L14 · papá no contesta; le besa la frente y se va (sin palabras)
@esc(E("L13") + .08)
def silencio14(T, t0):
    c = calle_bg(T, 14); c.alpha_composite(papa_lay(T, None, "cansado", 1.5, 0, 540, 760)); return view(c, 540, 820, 1.08 + .05 * u_(T, t0, 1.6))
@esc(WW("L14", "le") - .12)
def beso14(T, t0):
    c = calle_bg(T); e = ease(u_(T, t0, .6)); nav(c, "timido", 380, 860, 1.0, T); c.alpha_composite(papa_lay(T, None, "feliz", .9, 24 * e, 820 - 40 * e, 600 + 20 * e))
    if e > .8: corazones(c, 520, 560, T, t0 + .5, 3, 21)
    return view(c, 540, 900, 1.06)
# ---------------------------------------------------------------- L15 · Mateo lo ve alejarse, con la carta a Santa apretada en el pecho
@esc(WW("L14", "y") - .12)
def aleja15(T, t0):
    c = calle16(T, 6); calido(c, .2); k = ease(u_(T, t0, 3.4)); papa_mochila(c, 660 + 220 * k, 1400 - 110 * k, .3 - .16 * k, T, paso=T); mateo_espalda(c, 380, 1300, 1.0, T)
    return view(c, 520, 1060, 1.04 + .04 * u_(T, t0, 2))
@esc(WW("L15", "con") - .12)
def pecho15(T, t0):
    c = calle_bg(T, 18); nav(c, "timido", 540, 600, 1.35, T); d = ImageDraw.Draw(c)
    cp = _carta_pq(); m = cp.resize((int(cp.width * .72), int(cp.height * .72))); paste_rot(c, m, 540, 1080, 1.0, 6)
    for sx_ in (-1, 1):
        for col, g in ((PIEL_S, 8), (PIEL, 0)): d.ellipse((540 + sx_ * 200 - 70 - g, 1050 - 60 - g, 540 + sx_ * 200 + 70 + g, 1050 + 60 + g), fill=col)
    c = view(c, 540, 1000, 1.04 + .05 * u_(T, t0, 2)); return rotulo_r(c, "LA CARTA EN EL PECHO", T, WW("L15", "pecho") - .05, ORO, OL, y=420, sz=90)
# ---------------------------------------------------------------- L16 · el dilema + cierre (corte seco)
T_Q = S("L16") - .12; T_O = WW("L16", "o") - .12
def _chips(c, T, voto=False):
    k = pop(T, T_Q + .05, .25)
    if k > 0: rotulo(c, "LE EXIGES QUE VENGA", 556, 385, 64, ROJO_N, CREMA, -3, k=k)
    k = pop(T, T_O, .25)
    if k > 0: rotulo(c, "LE DEJAS INTENTARLO", 556, 500, 64, ORO, OL, 3, k=k)
    if voto:
        k = pop(T, T_O + .5, .25)
        if k > 0: rotulo(c, "VOTA Y COMENTA", 556, 608, 58, VERDE_N, CREMA, -2, k=k)
@esc(T_Q)
def dilema16(T, t0):
    c = calle16(T, 6); calido(c, .25); papa_mochila(c, 880, 1290, .14, T, paso=T); mateo_espalda(c, 460, 1260, 1.05, T); c = view(c, 540, 1080, 1.04 + .03 * u_(T, t0, 2)); _chips(c, T); return c
@esc(T_O)
def final16(T, t0):
    c = calle_bg(T, 16); calido(c, .4); nav(c, "timido", 540, 900, 1.15, T); c = view(c, 540, 1000, 1.04 + .04 * u_(T, t0, 2)); _chips(c, T, voto=True); return c

DIA_T[:] = []
_BARRAS.clear()
CH[:] = [ch for ch in CH if ch[4] != "L13"]      # «¿Intentar es sí, papá?» va escrito en pantalla

SC.sort(key=lambda x: x[0])

SCENES = [(t, f) for t, f, s_ in SC]; SUAVES = {t for t, f, s_ in SC if s_}
IMPACTS = [.03, WW("L08", "vienes") + .05]
