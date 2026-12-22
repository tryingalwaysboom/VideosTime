def mano_marcador(c, tip, T, s=.62, manga=(200, 40, 50), col=(214, 40, 44), cold=(150, 24, 30), rayas=True, piel=None, piel_s=None):
    """La mano de Mateo con el marcador AZUL (entra desde abajo a la derecha). Sin contornos negros."""
    K = 2; n = int(1150 * s); lay = Image.new("RGBA", (n * K, n * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); q = lambda *v: tuple(a * s * K for a in v)
    man2 = tuple(int(v * .78) for v in manga)
    d.line(q(560, 600, 1200, 1240), fill=man2, width=int(292 * s * K)); d.line(q(560, 600, 1200, 1240), fill=manga, width=int(268 * s * K))
    for k_ in range(3 if rayas else 0): d.line(q(600 + 160 * k_, 640 + 160 * k_, 660 + 160 * k_, 700 + 160 * k_), fill=(250, 250, 250), width=int(40 * s * K))   # rayas del suéter
    d.line(q(505, 545, 560, 600), fill=(250, 244, 230), width=int(300 * s * K))
    d.polygon([q(54, 54), q(150, 104), q(104, 150)], fill=cold)
    d.line(q(118, 118, 540, 540), fill=cold, width=int(96 * s * K)); d.line(q(122, 114, 536, 528), fill=col, width=int(74 * s * K)); d.line(q(380, 380, 540, 540), fill=(250, 250, 250), width=int(74 * s * K))
    d.ellipse(q(250, 262, 632, 644), fill=(piel_s or PIEL_S)); d.ellipse(q(260, 270, 620, 630), fill=(piel or PIEL))
    for a, b in ((250, 470), (300, 548), (368, 606)): d.ellipse(q(a - 62, b - 62, a + 62, b + 62), fill=(piel_s or PIEL_S)); d.ellipse(q(a - 55, b - 58, a + 55, b + 50), fill=(piel or PIEL))
    d.line(q(262, 240, 372, 330), fill=(piel_s or PIEL_S), width=int(104 * s * K)); d.ellipse(q(210, 188, 314, 292), fill=(piel_s or PIEL_S))
    d.line(q(262, 240, 372, 330), fill=(piel or PIEL), width=int(90 * s * K)); d.ellipse(q(217, 195, 307, 285), fill=(piel or PIEL)); d.ellipse(q(228, 204, 270, 246), fill=(252, 220, 196))
    lay = lay.resize((n, n), Image.LANCZOS)
    c.alpha_composite(lay, (int(tip[0] - 64 * s + 1.2 * math.sin(T * 31)), int(tip[1] - 64 * s + 1.2 * math.cos(T * 27))))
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

# ================================================================ DÍA 18 (236) — el 4 al revés en el calendario del jefe · escrito con el cerebro v7 de la Fábrica de contenido
NOCHES = 3; DIAS_FALTAN = 18; LETRAS_ON = "NADAPARAMÍ.TRAEAPAPÁ."
ROJO_M, ROJO_MD = (214, 40, 44), (150, 24, 30)          # el marcador rojo del jefe
AZ_G = (60, 130, 230)
VINO = (130, 36, 50)
J_PIEL, J_PIEL_S = (240, 196, 160), (214, 160, 124)
def rot_(c, txt, T, t, bg, fg, y=430, sz=96, r=-3):
    k = pop(T, t, .22)
    if k > 0: rotulo(c, txt, 556, y, sz, bg, fg, r, k=k)
    return c
def _bz(p0, p1, p2, n=12): return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]

# ---- el despacho del jefe (fondo nuevo): madera, librero, ventana con nieve, lámpara
@lru_cache(3)
def _despacho(blur=12):
    im = Image.new("RGBA", (W, H), (46, 74, 66, 255)); d = ImageDraw.Draw(im)
    for x in range(0, W, 120): d.rectangle((x, 0, x + 6, 1250), fill=(38, 62, 56))
    d.rectangle((0, 1250, W, H), fill=(110, 70, 46)); d.rectangle((0, 1250, W, 1290), fill=(84, 52, 34))
    d.rectangle((40, 220, 330, 1250), fill=(96, 60, 40))                                                                  # librero
    r = random.Random(18)
    for y in (300, 520, 740, 960, 1180):
        d.rectangle((40, y, 330, y + 16), fill=(70, 44, 30)); x = 56
        while x < 310: w_ = r.randint(22, 40); d.rectangle((x, y - r.randint(120, 170), x + w_, y), fill=r.choice(((180, 60, 50), (60, 110, 160), (220, 180, 90), (90, 140, 90)))); x += w_ + 6
    d.rectangle((760, 260, 1040, 700), fill=(24, 34, 70)); d.rectangle((760, 470, 1040, 484), fill=(236, 226, 206)); d.rectangle((893, 260, 907, 700), fill=(236, 226, 206))  # ventana
    for i in range(18): x, y = r.randint(770, 1030), r.randint(270, 690); d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(255, 255, 255))
    d.rectangle((700, 1050, 1080, 1110), fill=(120, 76, 50)); d.rectangle((740, 1110, 780, 1250), fill=(100, 62, 40)); d.rectangle((1000, 1110, 1040, 1250), fill=(100, 62, 40))  # escritorio
    d.line((880, 1050, 900, 900), fill=(40, 40, 40), width=10); d.pieslice((830, 860, 980, 960), 180, 360, fill=(230, 180, 60))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((700, 780, 1080, 1160), fill=(255, 210, 120, 120)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(70)))
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
def despacho(T, blur=12): return _despacho(blur).copy()

# ---- el calendario de pared «DICIEMBRE» (papel grande); la casilla del 24 es donde escribe Mateo
CAL = (70, 560, 1010, 1520); COLS, FILAS = 7, 5
def _celda(n):
    """(x0, y0, x1, y1) de la casilla del día n (diciembre empieza en martes)."""
    i = n - 1 + 1; col, fila = i % 7, i // 7
    x0, y0, x1, y1 = CAL; cw = (x1 - x0 - 40) / COLS; ch = (y1 - y0 - 260) / FILAS
    gx, gy = x0 + 20 + col * cw, y0 + 240 + fila * ch
    return gx, gy, gx + cw, gy + ch
C24 = _celda(24)
@lru_cache(1)
def _calendario():
    x0, y0, x1, y1 = CAL; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((x0 + 14, y0 + 22, x1 + 14, y1 + 26), fill=(10, 10, 20, 120)); lay = lay.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(lay)
    d.rectangle((x0, y0, x1, y1), fill=(252, 250, 244)); d.rectangle((x0, y0, x1, y0 + 170), fill=(196, 40, 44))
    for i in range(12): d.ellipse((x0 + 60 + i * 76, y0 - 22, x0 + 84 + i * 76, y0 + 6), fill=(80, 80, 90))                               # espiral
    d.text(((x0 + x1) / 2, y0 + 92), "DICIEMBRE", font=font(F_ANTON, 104), fill=(255, 246, 230), anchor="mm")
    for j, dd in enumerate("LMMJVSD"):
        gx = x0 + 20 + (j + .5) * (x1 - x0 - 40) / 7; d.text((gx, y0 + 208), dd, font=font(PB, 34), fill=(120, 110, 100), anchor="mm")
    for n in range(1, 32):
        a, b, c_, e = _celda(n); d.rectangle((a, b, c_, e), outline=(200, 194, 184), width=3)
        d.text((a + 12, b + 8), str(n), font=font(PB, 30), fill=(150, 140, 130) if n != 25 else (196, 40, 44), anchor="la")
        if n < 22: d.line((a + 20, b + 20, c_ - 20, e - 20), fill=(196, 196, 196), width=4); d.line((c_ - 20, b + 20, a + 20, e - 20), fill=(196, 196, 196), width=4)   # días ya pasados, tachados
    a, b, c_, e = _celda(25); sx, sy = (a + c_) / 2, (b + e) / 2 + 18
    d.polygon([(sx + 34 * math.cos(math.radians(-90 + 36 * i)) * (1 if i % 2 == 0 else .45), sy + 34 * math.sin(math.radians(-90 + 36 * i)) * (1 if i % 2 == 0 else .45)) for i in range(10)], fill=(230, 190, 60))
    return lay
# los trazos del «24» dentro de la casilla del 24 (casilla agrandada en los primeros planos)
_a, _b, _c, _e = C24; CW_, CH_ = _c - _a, _e - _b
def _p(fx, fy): return (_a + fx * CW_, _b + fy * CH_)
DOS = [_bz(_p(.10, .46), _p(.20, .28), _p(.32, .44), 8) + _bz(_p(.32, .44), _p(.32, .60), _p(.09, .90), 8)[1:] + [_p(.35, .90)]]
def _cuatro(cx):
    return [[_p(cx + .04, .34), _p(cx - .10, .70), _p(cx + .12, .70)], [_p(cx + .06, .40), _p(cx + .06, .93)]]
CUATRO_MAL = [[(2 * _p(.52, 0)[0] - x, y) for x, y in s_] for s_ in _cuatro(.52)]          # en espejo: la sillita volteada
TACHE = [[_p(.38, .36), _p(.66, .92)]]
DOS_B = [[(x, y + 0) for x, y in s_] for s_ in DOS]
CUATRO_OK = _cuatro(.82)
CIRCULO = [(_p(.5, .5)[0] + CW_ * .56 * math.cos(a), _p(.5, .5)[1] + CH_ * .56 * math.sin(a)) for a in [-1.9 + 2 * math.pi * 1.06 * i / 40 for i in range(41)]]
def cal_vista(T, dos=1.0, mal=1.0, tache=0.0, ok=0.0, circulo=0.0, guia=0.0, hl=0.0, glow=0.0, mano=None, mal_vis=True, hl_mal=0.0):
    """mano: 'mateo' (marcador rojo, manga roja de rayas) o 'jefe' (manga vino) en la punta del último trazo."""
    lay = _calendario().copy(); d = ImageDraw.Draw(lay)
    if hl: a, b, c_, e = C24; d.rounded_rectangle((a - 8, b - 8, c_ + 8, e + 8), 14, outline=(255, 200, 40, int(255 * hl)), width=12)
    if hl_mal: x_, y_ = _p(.52, .64); d.ellipse((x_ - CW_ * .2, y_ - CH_ * .4, x_ + CW_ * .2, y_ + CH_ * .4), outline=(226, 60, 70, int(255 * hl_mal)), width=6)
    if guia > 0:
        k = (.5 + .5 * math.sin(T * 9)) * clamp(guia)
        for s_ in CUATRO_OK:
            q = parcial(s_, 1);
            for i in range(len(q) - 1): d.line((q[i], q[i + 1]), fill=AZ_G + (int(255 * k),), width=10)
    items = [(s_, dos) for s_ in DOS] + ([(CUATRO_MAL[0], clamp(mal * 2)), (CUATRO_MAL[1], clamp(mal * 2 - 1))] if mal_vis else [])
    if glow > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); plumon(g, [(s_, 1) for s_ in DOS] + [(s_, ok) for s_ in CUATRO_OK], 34, ORO); lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(14)))
    tip = plumon(lay, items, 20, ROJO_M)
    t2 = plumon(lay, [(s_, tache) for s_ in TACHE], 12, (120, 120, 130)) if tache > 0 else None
    t3 = plumon(lay, [(CUATRO_OK[0], clamp(ok * 2)), (CUATRO_OK[1], clamp(ok * 2 - 1))], 20, ROJO_M) if ok > 0 else None
    t4 = plumon(lay, [(CIRCULO, circulo)], 14, ROJO_M) if circulo > 0 else None
    tip = t4 or t3 or t2 or tip
    if mano and tip:
        if mano == "mateo": mano_marcador(lay, tip, T, .5)
        else: mano_marcador(lay, tip, T, .62, manga=VINO, rayas=False, piel=J_PIEL, piel_s=J_PIEL_S)
    if glow > 0: chispas(lay, (C24[0] + C24[2]) / 2, (C24[1] + C24[3]) / 2, T, glow, 8, 200)
    return lay
def cal_esc(T, bg=None, zoom=1.0, foco=None, **kw):
    c = (bg if bg is not None else despacho(T, 16)).copy(); c.alpha_composite(cal_vista(T, **kw))
    fx, fy = foco or ((C24[0] + C24[2]) / 2, (C24[1] + C24[3]) / 2); return view(c, fx, fy, zoom)
def silla(c, x, y, s, rot=180):
    lay = Image.new("RGBA", (int(300 * s), int(340 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); w = max(3, int(8 * s)); q = lambda *v: tuple(a * s for a in v)
    d.rectangle(q(40, 20, 80, 300), fill=(170, 110, 60), outline=OL, width=w); d.rectangle(q(40, 160, 260, 200), fill=(190, 126, 70), outline=OL, width=w)
    d.rectangle(q(220, 200, 260, 320), fill=(170, 110, 60), outline=OL, width=w); d.rectangle(q(40, 200, 80, 320), fill=(170, 110, 60), outline=OL, width=w)
    paste_rot(c, lay, x, y, 1.0, rot)
def telefono(c, T, x, y, s, enviado=0.0):
    """Un chat «Familia» genérico con el vídeo listo para mandar (sin marcas)."""
    d = ImageDraw.Draw(c); w, h = 420 * s, 820 * s
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 60 * s, fill=(24, 24, 30)); d.rounded_rectangle((x - w / 2 + 18 * s, y - h / 2 + 18 * s, x + w / 2 - 18 * s, y + h / 2 - 18 * s), 44 * s, fill=(236, 230, 220))
    d.rounded_rectangle((x - w / 2 + 18 * s, y - h / 2 + 18 * s, x + w / 2 - 18 * s, y - h / 2 + 140 * s), 44 * s, fill=(40, 120, 100)); d.rectangle((x - w / 2 + 18 * s, y - h / 2 + 100 * s, x + w / 2 - 18 * s, y - h / 2 + 140 * s), fill=(40, 120, 100))
    d.ellipse((x - w / 2 + 40 * s, y - h / 2 + 50 * s, x - w / 2 + 110 * s, y - h / 2 + 120 * s), fill=(250, 220, 120)); d.text((x - w / 2 + 130 * s, y - h / 2 + 86 * s), "Familia", font=font(PB, int(40 * s)), fill=(255, 255, 255), anchor="lm")
    by = y + 160 * s - 240 * s * ease(clamp(enviado)); bx = x + 40 * s
    d.rounded_rectangle((bx - 150 * s, by - 160 * s, bx + 150 * s, by + 160 * s), 26 * s, fill=(210, 246, 200))
    cal = _calendario().crop(CAL).resize((int(260 * s), int(260 * s * (CAL[3] - CAL[1]) / (CAL[2] - CAL[0])))); c.alpha_composite(cal, (int(bx - 130 * s), int(by - 140 * s)))
    d.ellipse((bx - 40 * s, by - 40 * s, bx + 40 * s, by + 40 * s), fill=(0, 0, 0, 140)); d.polygon([(bx - 12 * s, by - 22 * s), (bx - 12 * s, by + 22 * s), (bx + 22 * s, by)], fill=(255, 255, 255))
    if enviado > .95:
        for k in (0, 1): d.line((bx + 90 * s + k * 18 * s, by + 140 * s, bx + 100 * s + k * 18 * s, by + 150 * s, bx + 120 * s + k * 18 * s, by + 126 * s), fill=(60, 150, 230), width=max(2, int(6 * s)))
def jefe_habla(c, x, y, s, T, lid, mira=0.0):
    jefe(c, x, y, s, T, plato=False, mira=mira)
    if lid and S(lid) - .05 <= T <= E(lid):
        hx, hy = x, y - 1500 * s + 170 * s + 4 * s * math.sin(T * 2.4); k = abs(math.sin(T * 17))
        ImageDraw.Draw(c).ellipse((hx - 34 * s, hy + 118 * s, hx + 34 * s, hy + 118 * s + 46 * s * k + 8 * s), fill=(110, 40, 40), outline=OL, width=max(2, int(5 * s)))

# ================================================================ tiempos
_TD = WW("L05", "escribe"); _TF5 = E("L05")
# ---------------------------------------------------------------- L01 · le pidió al jefe… y el jefe le dio un marcador (fotograma 0: el calendario y el marcador escribiendo el 2)
@esc(0)
def gancho1(T, t0):
    u = .35 + .65 * u_(T, 0, 1.3); c = cal_esc(T, zoom=2.2 - .25 * ease(clamp(T / 2.6)), dos=u, mal=0, mano="mateo" if u < 1 else None, hl=.6 + .4 * math.sin(T * 6))
    rotulo(c, "EL DÍA 24", 556, 1520, 100, ROJO_N, CREMA, -3, k=pop(T, -.3, .2)); return c
@esc(WW("L01", "jefe") - .12)
def pide1(T, t0):
    c = despacho(T, 8); jefe(c, 760, 2100, .95, T, plato=False, mira=-1); nav(c, "susto", 330, 1180, .8, T); c = view(c, 540, 1000, 1.04 + .04 * u_(T, t0, 1.4))
    return rot_(c, "EL JEFE DE PAPÁ", T, t0 + .1, AZULC, CREMA, sz=100)
@esc(WW("L01", "y") - .12)
def marcador1(T, t0):
    c = despacho(T, 8); e = ease(u_(T, t0, .6)); jefe(c, 700, 1560, .6, T, plato=False, mira=-1); nav(c, "susto", 270, 1190, .72, T)
    d = ImageDraw.Draw(c); mx, my = 470 + 40 * (1 - e), 900                                                                   # el marcador que le tiende
    d.rounded_rectangle((mx - 110, my - 22, mx + 60, my + 22), 14, fill=ROJO_M, outline=OL, width=5); d.rectangle((mx + 30, my - 22, mx + 60, my + 22), fill=(250, 250, 250), outline=OL, width=4)
    c = view(c, 520, 1060, 1.04 + .04 * u_(T, t0, 1.6)); return rot_(c, "UN MARCADOR", T, WW("L01", "marcador") - .05, ROJO_N, CREMA, sz=104)
# ---------------------------------------------------------------- L02 · «¡Por favor, señor! ¡Mi papá siempre trabaja el veinticuatro!»
@esc(S("L02") - .12)
def senor2(T, t0):
    c = despacho(T, 18); nav(c, "susto", 540, 780, 1.4, T, "L02"); c = view(c, 540, 840, 1.04 + .05 * u_(T, t0, 1.4)); return rot_(c, "¡POR FAVOR, SEÑOR!", T, t0 + .1, VERDE_N, CREMA, sz=96)
@esc(WW("L02", "mi") - .12)
def siempre2(T, t0):
    c = cal_esc(T, zoom=1.15 + .2 * ease(u_(T, t0, 2)), dos=1, mal=0, hl=.6 + .4 * math.sin(T * 6)); return rot_(c, "SIEMPRE EL 24", T, WW("L02", "veinticuatro") - .05, ROJO_N, CREMA, sz=104)
# ---------------------------------------------------------------- L03 · CTA de envío (cerebro: antes del s 25, a alguien concreto)
@esc(S("L03") - .12)
def familia3(T, t0):
    c = despacho(T, 24); oscuro(c, .25); telefono(c, T, 540, 980, 1.55, enviado=0); c = view(c, 540, 980, 1.04 + .04 * u_(T, t0, 2))
    return rot_(c, "¿ALGUIEN TRABAJA EL 24?", T, t0 + .1, ORO, OL, sz=72)
@esc(WW("L03", "mándale") - .12)
def manda3(T, t0):
    c = despacho(T, 24); calido(c, .3); telefono(c, T, 540, 1000, 1.75, enviado=u_(T, t0 + .2, .5)); c = view(c, 540, 1000, 1.04)
    return rot_(c, "MÁNDASELO", T, t0 + .1, VERDE_N, CREMA, sz=112)
# ---------------------------------------------------------------- L04 · jefe: «Si de verdad lo quieres, márcalo tú en mi calendario.»
@esc(S("L04") - .12)
def quieres4(T, t0):
    c = despacho(T, 10); jefe_habla(c, 560, 1640, .7, T, "L04", mira=-1); c = view(c, 560, 900, 1.08 + .05 * u_(T, t0, 2)); return rot_(c, "MÁRCALO TÚ", T, WW("L04", "márcalo") - .05, ROJO_N, CREMA, sz=110)
@esc(WW("L04", "en") - .12)
def calendario4(T, t0):
    e = ease(u_(T, t0, 1.2)); c = cal_esc(T, zoom=1.0 + .06 * e, foco=(540, 1040), dos=0, mal=0); return c
# ---------------------------------------------------------------- L05 · busca el cuadrito del 24 y escribe con mucho cuidado (sale el 4 al revés)
@esc(S("L05") - .12)
def busca5(T, t0):
    k = u_(T, t0 + .1, _TD - t0 - .3); fila = [_celda(n) for n in (15, 16, 17, 22, 23, 24)]; i = min(5, int(k * 6)); a, b, c_, e = fila[i]
    c = despacho(T, 16).copy(); c.alpha_composite(cal_vista(T, dos=0, mal=0, hl=1 if i == 5 else 0)); dedo = ((a + c_) / 2, (b + e) / 2 + 20)
    for col, g in ((PIEL_S, 8), (PIEL, 0)):
        dd = ImageDraw.Draw(c); dd.line((dedo[0] + 20, dedo[1] + 20, dedo[0] + 230, dedo[1] + 420), fill=col, width=70 + g); dd.ellipse((dedo[0] - 34 - g / 2, dedo[1] - 34 - g / 2, dedo[0] + 34 + g / 2, dedo[1] + 34 + g / 2), fill=col)
    dd.line((dedo[0] + 230, dedo[1] + 420, dedo[0] + 420, dedo[1] + 900), fill=(200, 40, 50), width=200)
    return view(c, 600, 1180, 1.35)
@esc(_TD - .12)
def escribe5(T, t0):
    u = u_(T, _TD + .05, _TF5 - _TD - .1); c = cal_esc(T, zoom=3.0, dos=clamp(u * 2), mal=clamp(u * 2 - 1), mano="mateo" if u < 1 else None); return c
# ---------------------------------------------------------------- L06 · «¡Listo! ¡Veinticuatro!»
@esc(S("L06") - .12)
def listo6(T, t0):
    c = despacho(T, 18); nav(c, "feliz", 540, 780, 1.4, T, "L06"); c = view(c, 540, 840, 1.06); return rot_(c, "¡LISTO!", T, t0 + .1, VERDE_N, CREMA, sz=120)
# ---------------------------------------------------------------- L07 · el cuatro le salió al revés: parece una silla volteada
@esc(S("L07") - .12)
def reves7(T, t0):
    c = cal_esc(T, zoom=3.0, dos=1, mal=1, hl_mal=.5 + .5 * math.sin(T * 8)); return rot_(c, "¡AL REVÉS!", T, WW("L07", "revés") - .05, ROJO_N, CREMA, sz=116)
@esc(WW("L07", "parece") - .12)
def silla7(T, t0):
    c = cal_esc(T, zoom=2.2, dos=1, mal=1); k = back(u_(T, t0 + .1, .4)); a = 180 + 18 * math.sin(T * 5)
    if k > 0: silla(c, 800, 760, 1.3 * k, a)
    return rot_(c, "UNA SILLA VOLTEADA", T, WW("L07", "silla") - .05, ORO, OL, y=1520, sz=92)
# ---------------------------------------------------------------- L08 · jefe: «Uy… así no lo entiendo, campeón.»
@esc(S("L08") - .12)
def uy8(T, t0):
    c = despacho(T, 12); jefe_habla(c, 560, 1700, .78, T, "L08", mira=.6); c = view(c, 560, 820, 1.08 + .04 * math.sin(T * 2)); return rot_(c, "¿AL REVÉS?", T, t0 + .2, AZULC, CREMA, sz=110)
# ---------------------------------------------------------------- L09 · «¡Mami! ¿Cómo se hace el cuatro?»
@esc(S("L09") - .12)
def mami9(T, t0):
    c = despacho(T, 20); nav(c, "concentra", 540, 720, 1.6, T, "L09"); c = view(c, 540, 780, 1.04 + .06 * u_(T, t0, 1.4)); return rot_(c, "¿CÓMO SE HACE?", T, WW("L09", "cómo") - .05, AZULC, CREMA, sz=104)
# ---------------------------------------------------------------- L10 · un palito que baja, una rayita acostada y un palo largo que la cruza (trazo a trazo) — como una sillita
_T10 = [S("L10"), WW("L10", "una"), WW("L10", "un", 2), WW("L10", "como")]
def _ok10(T):
    a = u_(T, _T10[0] + .1, _T10[1] - _T10[0] - .2); b = u_(T, _T10[2] + .05, _T10[3] - _T10[2] - .2)
    return a * .5 + .0 if a < 1 else .5 + .5 * b          # el 1.er trazo (palito + rayita) y el palo largo
@esc(S("L10") - .12)
def trazo10(T, t0):
    u = _ok10(T); c = cal_esc(T, zoom=3.0, dos=1, mal=1, tache=u_(T, t0, .3), ok=u, guia=1 - u, mano="mateo" if 0 < u < 1 else None); return c
@esc(WW("L10", "una") - .12)
def rayita10(T, t0):
    u = _ok10(T); c = cal_esc(T, zoom=3.4, foco=(_p(.8, 0)[0], _p(0, .62)[1]), dos=1, mal=1, tache=1, ok=u, mano="mateo" if 0 < u < 1 else None)
    return rot_(c, "UNA RAYITA ACOSTADA", T, t0 + .15, ORO, OL, y=1520, sz=90)
@esc(WW("L10", "un", 2) - .12)
def palo10(T, t0):
    u = _ok10(T); c = cal_esc(T, zoom=2.6, foco=(_p(.7, 0)[0], _p(0, .55)[1]), dos=1, mal=1, tache=1, ok=u, mano="mateo" if 0 < u < 1 else None)
    return rot_(c, "UN PALO LARGO", T, t0 + .15, AZULC, CREMA, y=1520, sz=96)
@esc(WW("L10", "como") - .12)
def sillita10(T, t0):
    c = cal_esc(T, zoom=2.6, dos=1, mal=1, tache=1, ok=1); k = back(u_(T, t0 + .1, .4))
    if k > 0: silla(c, 290, 760, 1.3 * k, 8 * math.sin(T * 4))
    return rot_(c, "COMO UNA SILLITA", T, WW("L10", "sillita") - .05, VERDE_N, CREMA, y=1520, sz=96)
# ---------------------------------------------------------------- L11 · el perro del jefe, muy obediente, se sienta (momento para niños)
@esc(S("L11") - .12)
def perroa11(T, t0):
    c = despacho(T, 12); perro(c, 560, 760, 1.0, T, lengua=.5, mira=.5); c = view(c, 560, 900, 1.06 + .04 * u_(T, t0, 1.2)); return rot_(c, "EL PERRO DEL JEFE", T, WW("L11", "perro") - .05, AZULC, CREMA, sz=96)
@esc(WW("L11", "muy") - .12)
def perro11(T, t0):
    c = despacho(T, 10); k = ease(u_(T, WW("L11", "sienta") - .1, .4)); perro(c, 560, 760 + 160 * k, 1.0, T, lengua=.5 + .3 * math.sin(T * 6), mira=-.3)
    if k > .5:
        d = ImageDraw.Draw(c)
        for i in range(3): x = 300 + i * 220; d.line((x, 1500, x + 30 * math.sin(T * 9 + i), 1440), fill=(255, 255, 255), width=10)   # ¡pum! se sienta
    c = view(c, 560, 1000, 1.04 + .04 * k); return rot_(c, "¡SE SIENTA!", T, WW("L11", "sienta") - .05, ORO, OL, sz=116)
# ---------------------------------------------------------------- L12 · «¡No, perrito, tú no! ¡El cuatro!»
@esc(S("L12") - .12)
def perrito12(T, t0):
    c = despacho(T, 16); perro(c, 800, 900, .6, T, lengua=.6, mira=-1); nav(c, "feliz", 400, 820, 1.15, T, "L12"); c = view(c, 560, 900, 1.06); return rot_(c, "¡TÚ NO, PERRITO!", T, t0 + .1, ROJO_N, CREMA, sz=100)
@esc(WW("L12", "el") - .12)
def cuatro12(T, t0):
    c = cal_esc(T, zoom=2.6, dos=1, mal=1, tache=1, ok=1); return rot_(c, "¡EL CUATRO!", T, t0 + .1, VERDE_N, CREMA, y=1520, sz=110)
# ---------------------------------------------------------------- L13 · ahora sí dice 24; el jefe lo mira mucho rato… y lo encierra en un círculo rojo
@esc(S("L13") - .12)
def ahora13(T, t0):
    c = cal_esc(T, zoom=2.2 - .2 * ease(u_(T, t0, 1.6)), dos=1, mal=1, tache=1, ok=1, glow=t0 + .05); return rot_(c, "¡AHORA SÍ: 24!", T, t0 + .1, VERDE_N, CREMA, sz=110)
@esc(WW("L13", "el") - .12)
def mira13(T, t0):
    c = despacho(T, 14); jefe(c, 540, 1860, .9, T, plato=False, mira=-.5); return view(c, 540, 760, 1.06 + .12 * ease(u_(T, t0, 2.4)))
@esc(WW("L13", "y") - .12)
def circulo13(T, t0):
    u = u_(T, t0 + .2, max(.6, E("L13") - t0 - .3)); c = cal_esc(T, zoom=1.8, dos=1, mal=1, tache=1, ok=1, circulo=u, mano="jefe" if u < 1 else None)
    return rot_(c, "CÍRCULO ROJO", T, WW("L13", "círculo") - .05, ROJO_N, CREMA, sz=104)
# ---------------------------------------------------------------- L14 · jefe: «Mañana te doy la respuesta, campeón.»
@esc(S("L14") - .12)
def manana14(T, t0):
    c = despacho(T, 10); jefe_habla(c, 700, 1600, .62, T, "L14", mira=-1); nav(c, "timido", 300, 1180, .75, T); c = view(c, 540, 1060, 1.04); return rot_(c, "DÉJAME PENSARLO", T, WW("L14", "pensarlo") - .05, AZULC, CREMA, sz=100)
# ---------------------------------------------------------------- L15 · «Mami… ¿se lo contamos a papá o es sorpresa?»
@esc(S("L15") - .12)
def secreto15(T, t0):
    c = despacho(T, 22); calido(c, .35); nav(c, "timido", 540, 700, 1.7, T, "L15"); return view(c, 540, 760, 1.04 + .07 * u_(T, t0, 3))
@esc(WW("L15", "o") - .12)
def sorpresa15(T, t0):
    c = cal_esc(T, zoom=1.6, dos=1, mal=1, tache=1, ok=1, circulo=1, glow=t0); return rot_(c, "¿SORPRESA?", T, WW("L15", "sorpresa") - .05, ORO, OL, sz=110)
# ---------------------------------------------------------------- L16 · el dilema + cierre (corte seco)
T_Q = S("L16") - .12; T_O = WW("L16", "o") - .12
def _chips(c, T, voto=False):
    k = pop(T, T_Q + .05, .25)
    if k > 0: rotulo(c, "LE CUENTAS A PAPÁ", 556, 385, 66, ROJO_N, CREMA, -3, k=k)
    k = pop(T, T_O, .25)
    if k > 0: rotulo(c, "LO GUARDAS DE SORPRESA", 556, 500, 62, ORO, OL, 3, k=k)
    if voto:
        k = pop(T, T_O + .5, .25)
        if k > 0: rotulo(c, "VOTA Y COMENTA", 556, 608, 58, VERDE_N, CREMA, -2, k=k)
@esc(T_Q)
def dilema16(T, t0):
    c = despacho(T, 10); cv = cal_vista(T, dos=1, mal=1, tache=1, ok=1, circulo=1).crop((C24[0] - 160, C24[1] - 150, C24[2] + 160, C24[3] + 150))
    paste_rot(c, cv, 760, 1000, 1.2, 4); nav(c, "timido", 330, 1080, .95, T); c = view(c, 540, 1080, 1.04 + .03 * u_(T, t0, 2)); _chips(c, T); return c
@esc(T_O)
def final16(T, t0):
    c = despacho(T, 20); calido(c, .4); nav(c, "timido", 540, 900, 1.15, T); c = view(c, 540, 1000, 1.04 + .04 * u_(T, t0, 2)); _chips(c, T, voto=True); return c

DIA_T[:] = []
_BARRAS.clear()
SC.sort(key=lambda x: x[0])
SCENES = [(t, f) for t, f, s_ in SC]; SUAVES = {t for t, f, s_ in SC if s_}
IMPACTS = [.03, WW("L11", "sienta")]
