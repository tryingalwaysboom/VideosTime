
# ================================================================ DÍA 17 (230) — «POR FAVOR» con la F sin brazos · la puerta del jefe de papá, el perro enorme, el panqué
NOCHES = 4; DIAS_FALTAN = 17; LETRAS_ON = "NADAPARAMÍ.TRAEAPAPÁ."
MORADO, MORADO_D = (118, 58, 168), (80, 36, 120)       # la crayola de la nota
GRAF_G = (92, 92, 104)                                 # el lápiz gordo
ROSA_M = (226, 120, 160)                               # tu manga
SUETER = (200, 40, 50)
def rot_(c, txt, T, t, bg, fg, y=430, sz=96, r=-3):
    k = pop(T, t, .22)
    if k > 0: rotulo(c, txt, 556, y, sz, bg, fg, r, k=k)
    return c
def _bz(p0, p1, p2, n=12): return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]

# ---- fondos: la puerta de la casa del jefe (atardecer) y el recibidor con el árbol enorme (solo fondo)
@lru_cache(3)
def _puerta(blur=6):
    im = Image.new("RGBA", (W, H), (150, 70, 56, 255)); d = ImageDraw.Draw(im)
    for y in range(0, H, 60):
        for x in range(-60 * ((y // 60) % 2), W, 120): d.rectangle((x + 3, y + 3, x + 117, y + 57), fill=(170, 84, 66))              # ladrillo
    d.rectangle((150, 200, 930, 1800), fill=(236, 226, 206)); d.rectangle((190, 240, 890, 1800), fill=(34, 96, 74))                    # marco y puerta verde
    for x0, y0, x1, y1 in ((250, 320, 520, 900), (560, 320, 830, 900), (250, 980, 520, 1700), (560, 980, 830, 1700)): d.rectangle((x0, y0, x1, y1), outline=(24, 70, 54), width=16)
    d.ellipse((780, 1080, 840, 1140), fill=(230, 190, 90)); d.ellipse((340, 380, 740, 780), outline=(40, 120, 60), width=60)          # pomo y corona
    for a in range(0, 360, 30): x = 540 + 200 * math.cos(math.radians(a)); y = 580 + 200 * math.sin(math.radians(a)); d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(220, 50, 50))
    d.polygon([(500, 780), (540, 740), (580, 780), (560, 860), (520, 860)], fill=(220, 50, 50))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((880, 60, 1180, 360), fill=(255, 220, 140, 160)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(60)))
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
def puerta(T, blur=6): return _puerta(blur).copy()
@lru_cache(3)
def _recibidor(blur=14):
    im = Image.new("RGBA", (W, H), (236, 214, 176, 255)); d = ImageDraw.Draw(im)
    for x in range(0, W, 90): d.line((x, 0, x, 1150), fill=(226, 200, 160), width=30)                                                    # papel tapiz
    d.rectangle((0, 1150, W, 1200), fill=(150, 100, 64)); d.rectangle((0, 1200, W, H), fill=(170, 116, 76))
    for y in range(1240, H, 70): d.line((0, y, W, y), fill=(150, 100, 64), width=4)
    for i, (w_, y_) in enumerate(((420, 260), (520, 540), (620, 820), (720, 1100))):                                                      # el árbol enorme
        d.polygon([(760, y_ - 300), (760 - w_ / 2, y_ + 60), (760 + w_ / 2, y_ + 60)], fill=(30 + 8 * i, 110 + 6 * i, 70))
    r = random.Random(17)
    for i in range(60): x, y = r.randint(500, 1080), r.randint(100, 1150); d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=r.choice(((255, 220, 120), (240, 70, 70), (90, 160, 240), (255, 255, 255))))
    d.rectangle((730, 1160, 790, 1280), fill=(110, 70, 40))
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
def recibidor(T, blur=14): return _recibidor(blur).copy()

# ---- la nota: hoja cuadriculada, crayola morada. «POR» arriba, «FAVOR» abajo; la F empieza siendo un palito.
NOTA_BOX = (80, 700, 1000, 1400); POR_B, POR_H = 990, 210; FB2, FH2 = 1300, 220
def _Pl(x, base, h, seed, R=False):
    s = [_poli([(x - 62, base - h), (x - 60, base)], 8, seed, 1.4), _bz((x - 62, base - h), (x + 120, base - h + 10), (x + 50, base - h * .5), 10) + _bz((x + 50, base - h * .5), (x + 20, base - h * .45), (x - 58, base - h * .47), 6)[1:]]
    if R: s.append(_poli([(x - 30, base - h * .47), (x + 66, base)], 7, seed + 2, 1.4))
    return s
POR = _Pl(330, POR_B, POR_H, 3001) + [_oval(540, POR_B - POR_H / 2, 74, POR_H / 2, 40, 3003)] + _Pl(750, POR_B, POR_H, 3004, True)
F_PALO = [_poli([(170, FB2 - FH2), (172, FB2)], 8, 3010, 1.4)]
F_ARRIBA = _poli([(170, FB2 - FH2 + 2), (290, FB2 - FH2 - 6)], 7, 3011, 1.2)
F_MEDIO = _poli([(172, FB2 - FH2 / 2), (262, FB2 - FH2 / 2 - 4)], 6, 3012, 1.2)
AVOR = LN("A", 380, FB2, FH2, 140, 3013) + [_poli([(470, FB2 - FH2), (540, FB2)], 8, 3015, 1.4), _poli([(540, FB2), (612, FB2 - FH2 + 6)], 8, 3016, 1.4)] + [_oval(715, FB2 - FH2 / 2, 66, FH2 / 2, 40, 3017)] + _Pl(880, FB2, FH2, 3018, True)
TXT = POR + F_PALO + AVOR
@lru_cache(4)
def _nota_papel(arruga=0):
    """arruga: 0..4 (niveles cacheados)."""
    x0, y0, x1, y1 = NOTA_BOX; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((x0 + 16, y0 + 24, x1 + 16, y1 + 28), fill=(20, 20, 40, 110)); lay = lay.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(lay)
    d.rectangle((x0, y0, x1, y1), fill=(252, 252, 248))
    for x in range(x0 + 40, x1, 46): d.line((x, y0, x, y1), fill=(200, 218, 236), width=2)
    for y in range(y0 + 40, y1, 46): d.line((x0, y, x1, y), fill=(200, 218, 236), width=2)
    if arruga:
        r = random.Random(170 + arruga); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
        pts = [(r.randint(x0, x1), r.randint(y0, y1)) for _ in range(10 * arruga)]
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]; do.line((a, b), fill=(150, 150, 170, 40 + 22 * arruga), width=4)
            do.polygon([a, b, (b[0] + 40, b[1] + 60)], fill=(120, 120, 150, 10 + 8 * arruga))
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle((x0, y0, x1, y1), fill=255); ov.putalpha(ImageChops.multiply(ov.getchannel("A"), m)); lay.alpha_composite(ov)
    return lay
def nota_vista(T, arruga=0, f_arr=0.0, f_med=0.0, hl=None, glow=0.0, rot=-2.0, temblor=0.0, interroga=0.0, guia=0.0, mano=None):
    """La nota sola (capa transparente con sombra). f_arr/f_med: los brazos de la F (0..1). mano='arr'|'med' → mano con el lápiz gordo."""
    lay = _nota_papel(int(round(arruga * 4))).copy(); d = ImageDraw.Draw(lay)
    if hl:
        for (x0, y0, x1, y1, k) in hl: d.rounded_rectangle((x0, y0, x1, y1), 30, fill=(255, 236, 120, int(150 * k)))
    if guia > 0:
        k = (.5 + .5 * math.sin(T * 9)) * clamp(guia)
        for s_ in (F_ARRIBA, F_MEDIO):
            for i in range(0, len(s_) - 1, 2): d.line((s_[i], s_[i + 1]), fill=(60, 130, 230, int(255 * k)), width=14)
    items = [(s_, 1) for s_ in TXT]
    if glow > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); plumon(g, items + [(F_ARRIBA, 1), (F_MEDIO, 1)], 50, ORO); lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)))
    plumon(lay, items, 32, MORADO)
    tip = grafito(lay, [(F_ARRIBA, f_arr), (F_MEDIO, f_med)], 30, GRAF_G)
    if interroga > 0:
        for i, x in enumerate((300, 560, 820)):
            k = clamp(interroga * 3 - i)
            if k > 0: d.text((x, FB2 + 20 - 90 * k), "?", font=font(F_HAND, int(140 * k)), fill=(214, 60, 70, int(255 * k)), anchor="mm")
    ang = rot + temblor * math.sin(T * 38)
    lay = lay.rotate(ang, center=(540, 1050), resample=Image.BICUBIC)
    if mano:
        if tip is None: tip = (F_ARRIBA if mano == "arr" else F_MEDIO)[-1]
        lapiz_gordo(lay, tip, T)
    return lay
def mesa_nota(T, bg=None, **kw):
    c = bg if bg is not None else _mantel_b(); c = c.copy(); c.alpha_composite(nota_vista(T, **kw)); return c
@lru_cache(1)
def _mantel_b():
    im = Image.new("RGBA", (W, H), (60, 40, 36, 255)); d = ImageDraw.Draw(im)                                       # la alfombra del recibidor, de cerca
    for y in range(0, H, 80):
        for x in range(0, W, 80): d.rectangle((x, y, x + 76, y + 76), fill=(150, 50, 46) if (x // 80 + y // 80) % 2 else (130, 42, 40))
    for y in range(40, H, 160): d.line((0, y, W, y), fill=(220, 180, 100), width=6)
    return im.filter(ImageFilter.GaussianBlur(9))
def lapiz_gordo(c, tip, T, s=.66):
    """La mano de Mateo con el lápiz gordo amarillo (sin contorno negro)."""
    x, y = tip[0] + 1.5 * math.sin(T * 31), tip[1] + 1.5 * math.cos(T * 27); d = ImageDraw.Draw(c)
    d.line((x + 330 * s, y + 330 * s, x + 900 * s, y + 900 * s), fill=(150, 30, 40), width=int(300 * s)); d.line((x + 330 * s, y + 330 * s, x + 900 * s, y + 900 * s), fill=SUETER, width=int(276 * s))
    for k_ in range(3): d.line((x + (420 + 140 * k_) * s, y + (400 + 140 * k_) * s, x + (480 + 140 * k_) * s, y + (460 + 140 * k_) * s), fill=(250, 250, 250), width=int(40 * s))
    d.polygon([(x, y), (x + 70 * s, y + 20 * s), (x + 20 * s, y + 70 * s)], fill=(230, 196, 150)); d.polygon([(x, y), (x + 24 * s, y + 6 * s), (x + 6 * s, y + 24 * s)], fill=GRAF_G)
    d.line((x + 45 * s, y + 45 * s, x + 330 * s, y + 330 * s), fill=(214, 164, 30), width=int(96 * s)); d.line((x + 45 * s, y + 45 * s, x + 330 * s, y + 330 * s), fill=(250, 206, 60), width=int(78 * s))
    for col, g in ((PIEL_S, 8), (PIEL, 0)):
        d.ellipse((x + (170 - g) * s, y + (180 - g) * s, x + (430 + g) * s, y + (440 + g) * s), fill=col)
        d.line((x + 120 * s, y + 150 * s, x + 230 * s, y + 240 * s), fill=col, width=int((80 + g) * s)); d.ellipse((x + (80 - g / 2) * s, y + (110 - g / 2) * s, x + (160 + g / 2) * s, y + (190 + g / 2) * s), fill=col)
    d.ellipse((x + 96 * s, y + 124 * s, x + 132 * s, y + 156 * s), fill=(252, 222, 204))
def manitas(c, T, k=1.0, manga=SUETER, raya=True, s=1.0, box=NOTA_BOX, aprieta=0.0, lados=(-1, 1)):
    """Dos manos sujetando la nota por los lados (pulgar encima). manga ROSA_M = tus manos alisando."""
    x0, y0, x1, y1 = box; d = ImageDraw.Draw(c); e = ease(clamp(k)); ym = (y0 + y1) / 2 + 60
    for sx_, xe in [(a, b) for a, b in ((-1, x0), (1, x1)) if a in lados]:
        off = (1 - e) * 500; bx = xe + sx_ * (40 + off) - sx_ * 30 * aprieta * abs(math.sin(T * 20)); by = ym
        d.line((bx + sx_ * 30, by + 60, bx + sx_ * 300, by + 560), fill=tuple(int(v * .78) for v in manga), width=int(220 * s)); d.line((bx + sx_ * 30, by + 60, bx + sx_ * 300, by + 560), fill=manga, width=int(198 * s))
        if raya and manga == SUETER:
            for j in range(3): t_ = .3 + .2 * j; px, py = bx + sx_ * (30 + 270 * t_), by + 60 + 500 * t_; d.line((px - 70, py + sx_ * 40, px + 70, py - sx_ * 40), fill=(250, 250, 250), width=22)
        for col, g in ((PIEL_S, 8), (PIEL, 0)):
            d.ellipse((bx - (115 + g) * s, by - (100 + g) * s, bx + (115 + g) * s, by + (120 + g) * s), fill=col)
            tx = xe - sx_ * 70 * s; d.line((bx, by - 50 * s, tx, by - 90 * s), fill=col, width=int((58 + g) * s)); d.ellipse((tx - (30 + g / 2) * s, by - (120 + g / 2) * s, tx + (30 + g / 2) * s, by - (60 - g / 2) * s), fill=col)
        d.ellipse((xe - sx_ * 70 * s - 16, by - 112 * s, xe - sx_ * 70 * s + 16, by - 92 * s), fill=(255, 226, 214))

@lru_cache(1)
def _mini(): return nota_vista(0, arruga=.5, rot=0).crop((NOTA_BOX[0] - 30, NOTA_BOX[1] - 30, NOTA_BOX[2] + 50, NOTA_BOX[3] + 50))
# ---- personajes nuevos: el perro enorme y el jefe de papá (con contorno, como el resto de personajes)
def perro(c, x, y, s, T, lengua=0.0, mira=0.0):
    d = ImageDraw.Draw(c); w = max(3, int(8 * s)); col, cold, colc = (226, 172, 96), (190, 132, 66), (246, 216, 160); a = 8 * math.sin(T * 6)
    d.ellipse((x - 340 * s, y + 120 * s, x + 340 * s, y + 820 * s), fill=col, outline=OL, width=w)                                                   # cuerpo
    for sx_ in (-1, 1): d.ellipse((x + sx_ * 230 * s - 120 * s, y - 120 * s + sx_ * a, x + sx_ * 230 * s + 120 * s, y + 300 * s + sx_ * a), fill=cold, outline=OL, width=w)   # orejas
    d.ellipse((x - 240 * s, y - 260 * s, x + 240 * s, y + 220 * s), fill=col, outline=OL, width=w)                                                   # cabeza
    d.ellipse((x - 150 * s, y + 10 * s, x + 150 * s, y + 230 * s), fill=colc, outline=OL, width=w)                                                    # hocico
    d.ellipse((x - 54 * s, y + 20 * s, x + 54 * s, y + 90 * s), fill=(40, 30, 30)); d.ellipse((x - 30 * s, y + 30 * s, x - 6 * s, y + 46 * s), fill=(200, 200, 210))
    for sx_ in (-1, 1):
        ex, ey = x + sx_ * 100 * s + 14 * s * mira, y - 70 * s; d.ellipse((ex - 34 * s, ey - 38 * s, ex + 34 * s, ey + 38 * s), fill=(40, 30, 30)); d.ellipse((ex - 12 * s, ey - 24 * s, ex + 4 * s, ey - 8 * s), fill=(255, 255, 255))
    d.rounded_rectangle((x - 200 * s, y + 230 * s, x + 200 * s, y + 280 * s), 20 * s, fill=(220, 50, 50), outline=OL, width=w); d.ellipse((x - 26 * s, y + 270 * s, x + 26 * s, y + 322 * s), fill=(240, 200, 80), outline=OL, width=max(2, w // 2))
    if lengua > 0:
        L_ = 120 + 260 * lengua; ly = y + 170 * s; dx = 40 * s * math.sin(T * 22)
        d.rounded_rectangle((x - 60 * s + dx, ly, x + 60 * s + dx, ly + L_ * s), 60 * s, fill=(240, 110, 130), outline=OL, width=w); d.line((x + dx, ly + 20 * s, x + dx, ly + (L_ - 40) * s), fill=(210, 80, 100), width=max(2, int(6 * s)))
    else: d.arc((x - 70 * s, y + 120 * s, x + 70 * s, y + 200 * s), 20, 160, fill=OL, width=w)
def panque(c, x, y, s, T, plato=True, servilleta=0.0):
    d = ImageDraw.Draw(c); w = max(3, int(6 * s))
    if plato: d.ellipse((x - 190 * s, y + 40 * s, x + 190 * s, y + 120 * s), fill=(250, 250, 250), outline=OL, width=w)
    d.polygon([(x - 130 * s, y + 70 * s), (x + 130 * s, y + 70 * s), (x + 110 * s, y - 70 * s), (x - 110 * s, y - 70 * s)], fill=(236, 186, 100), outline=OL)
    d.chord((x - 130 * s, y - 160 * s, x + 130 * s, y + 10 * s), 180, 360, fill=(170, 100, 40), outline=OL, width=w)
    for i in (-1, 0, 1): d.ellipse((x + i * 60 * s - 10 * s, y - 20 * s + 20 * i * s, x + i * 60 * s + 10 * s, y + 20 * i * s), fill=(120, 60, 30))
    for i in (-1, 1):
        pts = [(x + i * 50 * s + 14 * s * math.sin(T * 6 + k * .8), y - 180 * s - k * 30 * s) for k in range(6)]; d.line(pts, fill=(255, 255, 255, 150), width=max(2, int(8 * s)))
    if servilleta > 0:
        e = ease(clamp(servilleta)); d.polygon([(x - 170 * s, y + 80 * s), (x + 170 * s, y + 80 * s), (x + 150 * s - 60 * s * e, y + 80 * s - 120 * s * e), (x - 150 * s + 60 * s * e, y + 80 * s - 120 * s * e)], fill=(240, 240, 250), outline=OL)
def jefe(c, x, y, s, T, plato=True, mira=0.0, sonrisa=1.0):
    """El jefe de papá, de cuerpo entero: señor mayor, pelo canoso, bigote, lentes, suéter vino. (x, y) = los pies."""
    d = ImageDraw.Draw(c); w = max(3, int(8 * s)); top = y - 1500 * s; bob = 4 * s * math.sin(T * 2.4)
    for sx_ in (-1, 1): d.rounded_rectangle((x + sx_ * 90 * s - 70 * s, y - 620 * s, x + sx_ * 90 * s + 70 * s, y - 40 * s), 30 * s, fill=(70, 74, 90), outline=OL, width=w)
    for sx_ in (-1, 1): d.rounded_rectangle((x + sx_ * 100 * s - 100 * s, y - 70 * s, x + sx_ * 100 * s + 100 * s, y), 30 * s, fill=(90, 56, 36), outline=OL, width=w)
    d.rounded_rectangle((x - 250 * s, top + 330 * s + bob, x + 250 * s, y - 560 * s), 90 * s, fill=(130, 36, 50), outline=OL, width=w)
    d.polygon([(x - 80 * s, top + 330 * s + bob), (x + 80 * s, top + 330 * s + bob), (x, top + 500 * s + bob)], fill=(250, 250, 250), outline=OL)
    for k in range(4): d.ellipse((x - 12 * s, top + 540 * s + k * 110 * s + bob, x + 12 * s, top + 564 * s + k * 110 * s + bob), fill=(230, 200, 120))
    d.rounded_rectangle((x - 330 * s, top + 360 * s + bob, x - 210 * s, top + 900 * s + bob), 60 * s, fill=(130, 36, 50), outline=OL, width=w)                       # brazo izq. abajo
    d.ellipse((x - 340 * s, top + 860 * s + bob, x - 200 * s, top + 990 * s + bob), fill=(240, 196, 160), outline=OL, width=w)
    if plato:
        d.polygon([(x + 210 * s, top + 380 * s + bob), (x + 300 * s, top + 360 * s + bob), (x + 520 * s, top + 640 * s + bob), (x + 440 * s, top + 700 * s + bob)], fill=(130, 36, 50), outline=OL)
        d.ellipse((x + 430 * s, top + 600 * s + bob, x + 560 * s, top + 720 * s + bob), fill=(240, 196, 160), outline=OL, width=w)
        panque(c, x + 520 * s, top + 560 * s + bob, .8 * s, T)
    else:
        d.rounded_rectangle((x + 210 * s, top + 360 * s + bob, x + 330 * s, top + 900 * s + bob), 60 * s, fill=(130, 36, 50), outline=OL, width=w); d.ellipse((x + 200 * s, top + 860 * s + bob, x + 340 * s, top + 990 * s + bob), fill=(240, 196, 160), outline=OL, width=w)
    hx, hy = x, top + 170 * s + bob
    d.rectangle((hx - 50 * s, hy + 140 * s, hx + 50 * s, hy + 220 * s), fill=(240, 196, 160), outline=OL, width=w)
    d.ellipse((hx - 160 * s, hy - 180 * s, hx + 160 * s, hy + 190 * s), fill=(240, 196, 160), outline=OL, width=w)
    for sx_ in (-1, 1): d.ellipse((hx + sx_ * 150 * s - 50 * s, hy - 120 * s, hx + sx_ * 150 * s + 50 * s, hy + 20 * s), fill=(214, 214, 222), outline=OL, width=w)  # canas
    d.chord((hx - 150 * s, hy - 190 * s, hx + 150 * s, hy - 40 * s), 180, 360, fill=(214, 214, 222), outline=OL, width=w)
    bl = abs(math.sin(T * 1.3)) > .97
    for sx_ in (-1, 1):
        ex = hx + sx_ * 62 * s + 10 * s * mira; ey = hy - 10 * s
        d.ellipse((ex - 46 * s, ey - 42 * s, ex + 46 * s, ey + 42 * s), outline=(60, 60, 70), width=max(2, int(7 * s)))
        if bl: d.line((ex - 18 * s, ey, ex + 18 * s, ey), fill=OL, width=w)
        else: d.ellipse((ex - 12 * s, ey - 12 * s, ex + 12 * s, ey + 12 * s), fill=OL)
    d.line((hx - 16 * s, hy - 10 * s, hx + 16 * s, hy - 10 * s), fill=(60, 60, 70), width=max(2, int(6 * s)))
    d.ellipse((hx - 26 * s, hy + 20 * s, hx + 26 * s, hy + 70 * s), fill=(226, 170, 140))
    d.chord((hx - 90 * s, hy + 60 * s, hx + 90 * s, hy + 130 * s), 180, 360, fill=(200, 200, 210), outline=OL, width=max(2, w // 2))                                 # bigote
    d.arc((hx - 60 * s, hy + 80 * s, hx + 60 * s, hy + 150 * s), 20, 160, fill=OL, width=w)
    for sx_ in (-1, 1): d.ellipse((hx + sx_ * 100 * s - 30 * s, hy + 50 * s, hx + sx_ * 100 * s + 30 * s, hy + 90 * s), fill=(244, 160, 150))
def mateo_sentado(c, T, kind="susto", x=540, y=1150, s=1.2, golpe=0.0):
    nav(c, kind, x, y + 120 * golpe * abs(math.sin(min(golpe, 1) * 3.14)), s, T); d = ImageDraw.Draw(c)
    if golpe > .3:
        for i in range(4): a = T * 5 + i * 1.57; sx, sy = x + 180 * math.cos(a), y - 330 * s + 40 * math.sin(a); d.regular_polygon((sx, sy, 22), 5, rotation=a * 40, fill=(255, 220, 80), outline=OL)

# ================================================================ tiempos
HL_POR = (220, POR_B - POR_H - 30, 860, POR_B + 30); HL_FAV = (110, FB2 - FH2 - 30, 980, FB2 + 34); HL_F = (110, FB2 - FH2 - 30, 300, FB2 + 34)
# ---------------------------------------------------------------- L01 · tocó la puerta del jefe de su papá con este papel; no quiso decirte para qué
@esc(0)
def gancho1(T, t0):
    c = puerta(T); c.alpha_composite(nota_vista(T, rot=-4)); manitas(c, T, 1, lados=(-1,))                # una mano sujeta la nota
    d = ImageDraw.Draw(c); k = abs(math.sin(T * 7)); fx, fy = 860 - 40 * k, 330                                                      # la otra toca la puerta
    d.line((fx + 30, fy + 60, fx + 260, fy + 460), fill=(150, 30, 40), width=200); d.line((fx + 30, fy + 60, fx + 260, fy + 460), fill=SUETER, width=180)
    for col, g in ((PIEL_S, 8), (PIEL, 0)): d.ellipse((fx - 100 - g, fy - 90 - g, fx + 100 + g, fy + 100 + g), fill=col)
    for j in range(3): d.arc((fx - 90 + 55 * j, fy - 110, fx - 30 + 55 * j, fy - 40), 180, 360, fill=PIEL_S, width=6)
    if k > .8: rotulo(c, "TOC TOC", 620, 200, 74, ORO, OL, 6, k=1)
    e = ease(clamp(T / 2.5)); c = view(c, 540, 960, 1.0 + .07 * e)
    return rot_(c, "LA PUERTA DEL JEFE", T, WW("L01", "jefe") - .05, ROJO_N, CREMA, y=590, sz=86)
@esc(WW("L01", "papel") - .12)
def papel1(T, t0):
    c = mesa_nota(T, bg=puerta(T, 14), hl=[(*HL_FAV, .5 + .5 * math.sin(T * 6))]); return view(c, 540, 1120, 1.3 - .06 * u_(T, t0, 1.4))
@esc(WW("L01", "y") - .12)
def secreto1(T, t0):
    c = puerta(T, 16); nav(c, "feliz", 540, 820, 1.3, T); c = view(c, 540, 900, 1.04 + .05 * u_(T, t0, 1.6)); return rot_(c, "¿PARA QUÉ?", T, WW("L01", "para") - .05, AZULC, CREMA, sz=110)
# ---------------------------------------------------------------- L02 · «¡Papá dijo que lo iba a intentar! ¡Pues yo le ayudo!»
@esc(S("L02") - .12)
def intentar2(T, t0):
    c = puerta(T, 14); nav(c, "susto", 540, 800, 1.25, T, "L02"); c = view(c, 540, 880, 1.06); return rot_(c, "¡LO VA A INTENTAR!", T, WW("L02", "intentar") - .05, ORO, OL, sz=96)
@esc(WW("L02", "pues") - .12)
def ayudo2(T, t0):
    c = puerta(T, 10); c.alpha_composite(nota_vista(T, rot=3)); manitas(c, T, 1); c = view(c, 540, 1060, 1.08 + .04 * u_(T, t0, 1.4))
    return rot_(c, "¡YO LE AYUDO!", T, WW("L02", "ayudo") - .05, VERDE_N, CREMA, sz=110)
# ---------------------------------------------------------------- L03 · abren; un perro enorme le lame la cara y lo sienta de golpe (momento para niños)
@esc(S("L03") - .12)
def abren3(T, t0):
    c = puerta(T, 4); e = ease(u_(T, t0 + .1, .5)); g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).rectangle((190, 240, 190 + 700 * e, 1800), fill=(255, 220, 150, 255))
    c.alpha_composite(g); return view(c, 540, 1000, 1.04 + .1 * e)
@esc(WW("L03", "un") - .12)
def lame3(T, t0):
    c = recibidor(T); k = u_(T, t0 + .2, .3); perro(c, 760 - 60 * k, 560, 1.0, T, lengua=0, mira=-1); nav(c, "susto", 380, 920, 1.15, T); d = ImageDraw.Draw(c)
    if k > 0:                                                                       # la lengua, del hocico a su cachete
        bx, by = 700 - 60 * k, 700; ex, ey = 500 + 25 * math.sin(T * 24), 990 + 20 * math.cos(T * 24); ex, ey = bx + (ex - bx) * k, by + (ey - by) * k
        d.line((bx, by, ex, ey), fill=OL, width=104); d.line((bx, by, ex, ey), fill=(240, 110, 130), width=90); d.ellipse((ex - 52, ey - 52, ex + 52, ey + 52), fill=(240, 110, 130), outline=OL, width=7)
    c = view(c, 540, 960, 1.08 + .04 * math.sin(T * 9) * k)
    return rot_(c, "¡UN PERRO ENORME!", T, WW("L03", "perro") - .05, ORO, OL, sz=100)
@esc(WW("L03", "lo") - .12)
def sienta3(T, t0):
    c = recibidor(T); g = u_(T, t0, .5); perro(c, 600, 420, .95, T, lengua=1, mira=-.5); mateo_sentado(c, T, "susto", 460, 1180, 1.05, g); c = view(c, 540, 1000, 1.04 + .05 * g)
    return rot_(c, "¡DE GOLPE!", T, WW("L03", "golpe") - .05, ROJO_N, CREMA, y=1500, sz=110)
# ---------------------------------------------------------------- L04 · «¡Guácala! ¡Mi papel! ¡Me lo arrugó!»
@esc(S("L04") - .12)
def guacala4(T, t0):
    c = recibidor(T, 18); nav(c, "enojado", 540, 760, 1.5, T, "L04"); d = ImageDraw.Draw(c)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(g); dg.ellipse((560, 820, 760, 960), fill=(190, 225, 255, 150))                  # la baba en el cachete
    for i in range(2): y = 940 + ((T * 160 + i * 60) % 120); dg.ellipse((640 + 40 * i, y, 664 + 40 * i, y + 34), fill=(190, 225, 255, 200)); c.alpha_composite(g)
    return view(c, 540, 800, 1.04 + .05 * u_(T, t0, 1))
@esc(WW("L04", "mi") - .12)
def arrugo4(T, t0):
    c = mesa_nota(T, arruga=1, rot=-9 + 6 * math.sin(T * 3)); c = view(c, 540, 1060, 1.06); return rot_(c, "¡ME LO ARRUGÓ!", T, WW("L04", "arrugó") - .05, ROJO_N, CREMA, sz=110)
# ---------------------------------------------------------------- L05 · lo alisas; dice POR… y luego algo que no se entiende
@esc(S("L05") - .12)
def alisa5(T, t0):
    k = u_(T, t0 + .1, WW("L05", "dice") - t0 - .2); c = mesa_nota(T, arruga=1 - .5 * k); manitas(c, T, 1, manga=ROSA_M, raya=False, box=(80 - 60 * (1 - k), 700, 1000 + 60 * (1 - k), 1400)); return view(c, 540, 1060, 1.04)
@esc(WW("L05", "dice") - .12)
def por5(T, t0):
    c = mesa_nota(T, arruga=.5, hl=[(*HL_POR, 1)]); c = view(c, 540, POR_B - 100, 1.55); return rot_(c, "POR…", T, WW("L05", "por") - .05, MORADO, CREMA, y=430, sz=120)
@esc(WW("L05", "y") - .12)
def nose5(T, t0):
    c = mesa_nota(T, arruga=.5, hl=[(*HL_FAV, .7)], interroga=u_(T, t0 + .2, .9)); c = view(c, 540, FB2 - 120, 1.4); return rot_(c, "NO SE ENTIENDE", T, WW("L05", "entiende") - .05, ROJO_N, CREMA, y=430, sz=96)
# ---------------------------------------------------------------- L06 · «¡Dice POR FAVOR! ¿Verdad que sí se lee, mami?»
@esc(S("L06") - .12)
def dice6(T, t0):
    c = recibidor(T, 18); nav(c, "feliz", 540, 780, 1.4, T, "L06"); c = view(c, 540, 840, 1.04 + .05 * u_(T, t0, 1.4)); return rot_(c, "¡POR FAVOR!", T, WW("L06", "por") - .05, MORADO, CREMA, sz=116)
@esc(WW("L06", "verdad") - .12)
def selee6(T, t0):
    c = mesa_nota(T, arruga=.5); e = ease(u_(T, t0, 1.6)); c = view(c, 540, 1050, 1.04 + .25 * e); return rot_(c, "¿SÍ SE LEE?", T, WW("L06", "lee") - .05, AZULC, CREMA, sz=110)
# ---------------------------------------------------------------- L07 · a tu efe le faltan los dos brazos; así parece un palito
@esc(S("L07") - .12)
def brazos7(T, t0):
    c = mesa_nota(T, arruga=.5, guia=u_(T, WW("L07", "brazos") - .2, .3)); c = view(c, 230, FB2 - 110, 2.4 - .15 * u_(T, t0, 2.4))
    return rot_(c, "LE FALTAN LOS BRAZOS", T, WW("L07", "brazos") - .05, AZULC, CREMA, y=430, sz=84)
@esc(WW("L07", "le", 1) - .12)
def dices7(T, t0):
    c = recibidor(T, 20); nav(c, "concentra", 540, 720, 1.6, T); return view(c, 540, 780, 1.04 + .05 * u_(T, t0, 1.2))
@esc(WW("L07", "así") - .12)
def palito7(T, t0):
    c = mesa_nota(T, arruga=.5, hl=[(*HL_F, .5 + .5 * math.sin(T * 7))]); c = view(c, 470, FB2 - 110, 1.6); return rot_(c, "¿UN PALITO?", T, WW("L07", "palito") - .05, ORO, OL, y=1500, sz=110)
# ---------------------------------------------------------------- L08 · «¡No! ¡Si el jefe no lo entiende, no me va a hacer caso!»
@esc(S("L08") - .12)
def no8(T, t0):
    c = recibidor(T, 20); nav(c, "enojado", 540, 700, 1.75, T, "L08"); return view(c, 540, 760, 1.04 + .06 * u_(T, t0, 1))
@esc(WW("L08", "si") - .12)
def caso8(T, t0):
    c = recibidor(T, 10); jefe(c, 780, 1400, .5, T, plato=False, mira=-1); c = c.filter(ImageFilter.GaussianBlur(4)); paste_rot(c, _mini(), 380, 1030, .62, -8)
    c = view(c, 540, 1000, 1.04); return rot_(c, "NO ME VA A HACER CASO", T, WW("L08", "caso") - .05, ROJO_N, CREMA, y=430, sz=82)
# ---------------------------------------------------------------- L09 · el lápiz gordo: un brazo arriba, otro en medio (trazo a trazo sobre la nota)
_TA9 = WW("L09", "un"); _TM9 = WW("L09", "otro")
@esc(S("L09") - .12)
def gordo9(T, t0):
    c = recibidor(T, 18); nav(c, "concentra", 540, 760, 1.4, T); lapiz_gordo(c, (700, 1200 - 120 * ease(u_(T, t0, .5))), T, 1.0); return view(c, 540, 900, 1.04)
@esc(_TA9 - .12)
def arriba9(T, t0):
    u = u_(T, _TA9 + .05, _TM9 - _TA9 - .25); c = mesa_nota(T, arruga=.5, f_arr=u, mano="arr" if u < 1 else None); return view(c, 250, FB2 - 130, 2.4)
@esc(_TM9 - .12)
def medio9(T, t0):
    u = u_(T, _TM9 + .05, max(.6, E("L09") - _TM9 - .2)); c = mesa_nota(T, arruga=.5, f_arr=1, f_med=u, mano="med" if u < 1 else None); return view(c, 250, FB2 - 110, 2.4)
# ---------------------------------------------------------------- L10 · «¡POR FAVOR! ¡Ya tiene brazos para abrazar!»
@esc(S("L10") - .12)
def porfavor10(T, t0):
    c = mesa_nota(T, arruga=.5, f_arr=1, f_med=1, glow=t0 + .05); chispas(c, 540, 1050, T, t0 + .05, 9, 460); e = ease(u_(T, t0, .5)); c = view(c, 540, 1050, 1.3 - .24 * e)
    rotulo(c, "¡POR FAVOR!", 556, 430, 130, MORADO, CREMA, -3, k=pop(T, t0 + .05, .22)); return c
@esc(WW("L10", "ya") - .12)
def abrazar10(T, t0):
    c = mesa_nota(T, arruga=.5, f_arr=1, f_med=1, hl=[(*HL_F, 1)]); corazones(c, 300, FB2 - 200, T, t0 + .1, 4, 31); c = view(c, 360, FB2 - 120, 1.8)
    return rot_(c, "BRAZOS PARA ABRAZAR", T, WW("L10", "abrazar") - .05, ROJO_N, CREMA, y=1500, sz=86)
# ---------------------------------------------------------------- L11 · el jefe de su papá (cuerpo entero, amable) le ofrece un panqué recién hecho
@esc(S("L11") - .12)
def jefe11(T, t0):
    c = recibidor(T, 10); e = ease(u_(T, t0, .7)); jefe(c, 640 + 120 * (1 - e), 1560, .62, T, plato=True, mira=-1); nav(c, "susto", 230, 1180, .7, T); c = view(c, 540, 1050, 1.04)
    return rot_(c, "EL JEFE DE PAPÁ", T, WW("L11", "jefe") - .05, AZULC, CREMA, sz=100)
@esc(WW("L11", "le") - .12)
def panque11(T, t0):
    c = recibidor(T, 22); panque(c, 540, 1060, 2.0 + .1 * u_(T, t0, 2), T); c = view(c, 540, 1000, 1.04); return rot_(c, "RECIÉN HECHO", T, WW("L11", "panqué") - .05, ORO, OL, sz=104)
# ---------------------------------------------------------------- L12 · «Sí… pero lo guardo para mi papá. Hoy sale tarde.» (lo envuelve en la servilleta)
@esc(S("L12") - .12)
def guarda12(T, t0):
    c = recibidor(T, 18); nav(c, "timido", 540, 700, 1.35, T, "L12"); panque(c, 540, 1230, 1.0, T, plato=False, servilleta=u_(T, WW("L12", "guardo"), .6)); c = view(c, 540, 900, 1.04)
    return rot_(c, "PARA MI PAPÁ", T, WW("L12", "papá") - .05, ROJO_N, CREMA, sz=104)
@esc(WW("L12", "hoy") - .12)
def tarde12(T, t0):
    c = recibidor(T, 22); oscuro(c, .2); nav(c, "triste", 540, 720, 1.7, T, "L12"); return view(c, 540, 780, 1.04 + .06 * u_(T, t0, 1.6))
# ---------------------------------------------------------------- L13 · te jala la manga y, por fin, te dice para qué es
@esc(S("L13") - .12)
def manga13(T, t0):
    c = recibidor(T, 20); d = ImageDraw.Draw(c); tir = 40 * abs(math.sin(T * 8))
    d.line((W + 40, 760, 360 - tir, 900), fill=(190, 96, 130), width=300); d.line((W + 40, 760, 360 - tir, 900), fill=ROSA_M, width=270)              # tu manga
    for col, g in ((PIEL_S, 8), (PIEL, 0)): d.ellipse((150 - tir - g, 800 - g, 360 - tir + g, 1000 + g), fill=col)                                 # su manita
    d.line((-40, 1400, 230 - tir, 960), fill=(150, 30, 40), width=200); d.line((-40, 1400, 230 - tir, 960), fill=SUETER, width=180)
    for col, g in ((PIEL_S, 8), (PIEL, 0)): d.ellipse((230 - tir - 90 - g, 900 - 80 - g, 230 - tir + 90 + g, 900 + 90 + g), fill=col)
    c = view(c, 520, 920, 1.06); return rot_(c, "TE JALA LA MANGA", T, WW("L13", "manga") - .05, ORO, OL, sz=100)
@esc(WW("L13", "por") - .12)
def porfin13(T, t0):
    c = recibidor(T, 22); calido(c, .3); nav(c, "timido", 540, 700, 1.75, T); return view(c, 540, 760, 1.04 + .08 * ease(u_(T, t0, 2)))
# ---------------------------------------------------------------- L14 · «Es para pedirle que deje a mi papá cenar con nosotros en Nochebuena.» (también escrita; el jefe al fondo sin enterarse)
def _panel14(c, T):
    k = u_(T, S("L14") + .45, .3)
    if k > 0:
        d = ImageDraw.Draw(c); d.rounded_rectangle((50, 1190, 1030, 1410), 40, fill=(30, 24, 40, int(215 * k)))
        d.text((540, 1255), "Para que mi papá", font=font(F_HAND, 92), fill=(255, 236, 170, int(255 * k)), anchor="mm"); d.text((540, 1350), "cene con nosotros", font=font(F_HAND, 92), fill=(255, 236, 170, int(255 * k)), anchor="mm")
@esc(S("L14") - .12)
def cara14(T, t0):
    c = recibidor(T, 22); calido(c, .35); nav(c, "timido", 540, 660, 1.6, T, "L14"); c = view(c, 540, 760, 1.04 + .05 * u_(T, t0, 2)); _panel14(c, T); return c
@esc(WW("L14", "cenar") - .12)
def fondo14(T, t0):
    c = recibidor(T, 8); jefe(c, 820, 1300, .42, T, plato=False, mira=1); g = c.filter(ImageFilter.GaussianBlur(5)); c = g
    nav(c, "timido", 380, 760, 1.25, T, "L14"); c = view(c, 540, 900, 1.04); _panel14(c, T); return c
# ---------------------------------------------------------------- L15 · el jefe todavía no sabe nada; Mateo aprieta la nota (ya bien escrita) con las dos manos
@esc(S("L15") - .12)
def nosabe15(T, t0):
    c = recibidor(T, 8); jefe(c, 560, 1560, .62, T, plato=False, mira=1); c = view(c, 560, 1000, 1.04 + .04 * u_(T, t0, 2))
    return rot_(c, "NO SABE NADA", T, WW("L15", "nada") - .05, AZULC, CREMA, sz=104)
@esc(WW("L15", "mateo") - .12)
def aprieta15(T, t0):
    c = recibidor(T, 24); oscuro(c, .2); c.alpha_composite(nota_vista(T, arruga=.5, f_arr=1, f_med=1, rot=-1, temblor=.5)); manitas(c, T, 1, aprieta=1); c = view(c, 540, 1060, 1.02 + .05 * u_(T, t0, 2.4))
    return rot_(c, "CON LAS DOS MANOS", T, WW("L15", "manos") - .05, ROJO_N, CREMA, sz=96)
# ---------------------------------------------------------------- L16 · el dilema + cierre (corte seco)
T_Q = S("L16") - .12; T_O = WW("L16", "o") - .12
def _chips(c, T, voto=False):
    k = pop(T, T_Q + .05, .25)
    if k > 0: rotulo(c, "QUE PIDA ÉL", 556, 385, 70, ROJO_N, CREMA, -3, k=k)
    k = pop(T, T_O, .25)
    if k > 0: rotulo(c, "PIDES TÚ", 556, 500, 70, ORO, OL, 3, k=k)
    if voto:
        k = pop(T, T_O + .5, .25)
        if k > 0: rotulo(c, "VOTA Y COMENTA", 556, 608, 58, VERDE_N, CREMA, -2, k=k)
@esc(T_Q)
def dilema16(T, t0):
    c = recibidor(T, 10); jefe(c, 800, 1560, .5, T, plato=False, mira=-1); nav(c, "timido", 330, 1040, 1.0, T); c = view(c, 540, 1060, 1.04 + .03 * u_(T, t0, 2)); _chips(c, T); return c
@esc(T_O)
def final16(T, t0):
    c = recibidor(T, 20); calido(c, .4); nav(c, "timido", 540, 900, 1.15, T); c = view(c, 540, 1000, 1.04 + .04 * u_(T, t0, 2)); _chips(c, T, voto=True); return c

DIA_T[:] = []
_BARRAS.clear()
CH[:] = [ch for ch in CH if ch[4] != "L14"]      # «Para que mi papá cene con nosotros» va escrito en pantalla

SC.sort(key=lambda x: x[0])

SCENES = [(t, f) for t, f, s_ in SC]; SUAVES = {t for t, f, s_ in SC if s_}
IMPACTS = [.03, WW("L03", "golpe")]
