
# ================================================================ DÍA 16 REHECHO (229) — «VIENES» sin signos: «si pregunto, me puedes decir que no». Cocina de noche, lonchera, debajo de la mesa.
NOCHES = 5; DIAS_FALTAN = 16; LETRAS_ON = "NADAPARAMÍ.TRAEAPAPÁ."
AZ_M, AZ_MD = (34, 84, 206), (20, 50, 140)          # el marcador azul de Mateo
GRIS_L = (118, 120, 134)                            # tu lápiz
ROSA_M = (226, 120, 160)                            # tu manga
NOTA_A, NOTA_AD = (176, 226, 246), (130, 190, 220)  # la nota: un papelito adhesivo azul cielo
def rot_(c, txt, T, t, bg, fg, y=430, sz=96, r=-3):
    k = pop(T, t, .22)
    if k > 0: rotulo(c, txt, 556, y, sz, bg, fg, r, k=k)
    return c

# ---- fondos nuevos: el mantel de cuadros, la cocina de noche, debajo de la mesa
@lru_cache(1)
def _mantel():
    im = Image.new("RGBA", (W, H), (246, 246, 250, 255)); d = ImageDraw.Draw(im); P_ = 120
    for i in range(0, W + P_, P_): d.rectangle((i, 0, i + P_ // 2, H), fill=(150, 186, 236, 255))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
    for j in range(0, H + P_, P_): do.rectangle((0, j, W, j + P_ // 2), fill=(70, 120, 210, 110))
    im.alpha_composite(ov); im = im.filter(ImageFilter.GaussianBlur(5)); calido(im, .35); return im
@lru_cache(3)
def _cocina(blur=12):
    im = Image.new("RGBA", (W, H), (40, 46, 70, 255)); d = ImageDraw.Draw(im)
    for y in range(700, 1380, 70):
        for x in range(-35 * ((y // 70) % 2), W, 70): d.rectangle((x + 3, y + 3, x + 67, y + 67), fill=(170, 196, 214))          # azulejos
    d.rectangle((0, 160, W, 690), fill=(132, 84, 58))
    for x in (30, 380, 730): d.rectangle((x, 190, x + 320, 660), fill=(160, 108, 74)); d.ellipse((x + 290, 400, x + 310, 420), fill=(230, 200, 120))  # alacenas
    d.rectangle((640, 760, 1000, 1150), fill=(24, 30, 70)); d.ellipse((860, 800, 950, 890), fill=(250, 240, 200))                        # ventana con luna
    for x, y in ((700, 820), (760, 1000), (900, 1060), (680, 1100)): d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(255, 255, 255))
    d.rectangle((640, 945, 1000, 960), fill=(236, 232, 220)); d.rectangle((812, 760, 828, 1150), fill=(236, 232, 220))
    d.rectangle((0, 1380, W, 1460), fill=(220, 210, 190)); d.rectangle((0, 1460, W, H), fill=(120, 80, 56))                             # encimera
    d.ellipse((160, 1250, 330, 1390), fill=(200, 60, 60)); d.rectangle((300, 1290, 350, 1310), fill=(200, 60, 60))                      # la tetera roja
    d.line((540, 0, 540, 220), fill=(30, 30, 40), width=6); d.pieslice((440, 180, 640, 320), 180, 360, fill=(240, 200, 90))             # lámpara
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((240, 120, 840, 700), fill=(255, 210, 120, 120)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(80)))
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
def cocina(T, blur=12): c = _cocina(blur).copy(); return c
@lru_cache(1)
def _bajo_mesa():
    im = Image.new("RGBA", (W, H), (26, 24, 40, 255)); d = ImageDraw.Draw(im)
    for y in range(1240, H, 90):
        for x in range(-45 * ((y // 90) % 2), W, 90): d.rectangle((x + 2, y + 2, x + 88, y + 88), fill=(64, 58, 80) if (x // 90 + y // 90) % 2 else (54, 50, 70))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).rectangle((0, 900, W, 1300), fill=(255, 200, 120, 90)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
    for x in (60, 1000): d.rectangle((x - 30, 180, x + 30, 1500), fill=(96, 62, 44))                                                     # patas de la mesa
    return im
def bajo_mesa(T, mantel=True):
    c = _bajo_mesa().copy(); d = ImageDraw.Draw(c)
    if mantel:                                                                                                                       # el borde del mantel que cuelga
        ola = [(x, 300 + 14 * math.sin(x / 70 + T * 1.5)) for x in range(0, W + 20, 20)]
        d.polygon([(0, 0), (W, 0)] + ola[::-1], fill=(246, 246, 250))
        for i in range(0, W, 120): d.rectangle((i, 0, i + 60, 300), fill=(150, 186, 236))
        d.line(ola, fill=(70, 120, 210), width=10)
    return c

# ---- la carta (completa, con tilde) y la nota azul encima
P2 = [[(x + 212, y) for x, y in s] for s in P3]
A_NEW = LN("A", 478, SUELO_Y, GH, 96, 7042)
A2 = [[(x + 212, y) for x, y in s] for s in A_NEW]
A_NADA = LN("A", 750, 738, 150, 118, 7501)
A2X = 690; TILDE = _poli([(A2X - 18, SUELO_Y - GH - 22), (A2X + 34, SUELO_Y - GH - 68)], 6, 7502, .8)
@lru_cache(1)
def _carta_ok():
    c = carta13(0, messy=0, at=3).crop((0, 0, W, H)); L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grafito(L, [(s_, 1) for s_ in P3 + A_NEW + P2 + A2 + [TILDE]], 22, ROJO_L); grafito(L, [(s_, 1) for s_ in A_NADA], 20, (47, 70, 137)); c.alpha_composite(L)
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle((96, 548, 986, 1316), fill=255); c.putalpha(ImageChops.multiply(c.getchannel("A"), m))
    return c.crop((96, 548, 986, 1316))                                  # 890 × 768
CARTA_POS = (540, 560, .78, -7)                                          # detrás de la nota, asomando por arriba
NB, NH = 1205, 230
NXX = {"¿": 120, "V": 238, "I": 352, "E": 438, "N": 566, "E2": 700, "S": 822, "?": 948}
def _bz(p0, p1, p2, n=12): return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]
_v = NXX["V"]
V_ = [_poli([(_v - 62, NB - NH), (_v - 4, NB)], 9, 2901, 1.6), _poli([(_v - 4, NB), (_v + 60, NB - NH + 6)], 9, 2902, 1.6)]
I_ = [_poli([(NXX["I"], NB - NH + 4), (NXX["I"] + 3, NB)], 9, 2903, 1.4)]
E1 = LN("E", NXX["E"], NB, NH, 90, 2904); E2 = LN("E", NXX["E2"], NB, NH, 90, 2914)
N_ = Nn(NXX["N"], NB, NH, 104, 2908)
_s = NXX["S"]
S_ = [_bz((_s + 46, NB - NH + 30), (_s - 80, NB - NH - 40), (_s - 36, NB - NH / 2 + 4)) + _bz((_s - 36, NB - NH / 2 + 4), (_s + 96, NB - NH / 2 + 40), (_s + 26, NB - 2))[1:] + _bz((_s + 26, NB - 2), (_s - 30, NB + 8), (_s - 52, NB - 30), 6)[1:]]
VIENES = V_ + I_ + E1 + N_ + E2 + S_
def _abre(cx):    # ¿ : el punto arriba y el gancho hacia abajo
    g = [(cx + 2, NB - NH + 92)] + _bz((cx + 2, NB - NH + 118), (cx - 74, NB - 46), (cx - 22, NB - 2), 10) + _bz((cx - 22, NB - 2), (cx + 34, NB + 16), (cx + 46, NB - 50), 8)[1:]
    return [g, _oval(cx + 2, NB - NH + 34, 12, 12, 16, int(cx))]
def _cierra(cx):  # ? : el gancho y el punto abajo
    g = _bz((cx - 46, NB - NH + 52), (cx - 34, NB - NH - 16), (cx + 22, NB - NH + 2), 8) + _bz((cx + 22, NB - NH + 2), (cx + 74, NB - NH + 46), (cx - 2, NB - 84), 10)[1:] + [(cx - 2, NB - 58)]
    return [g, _oval(cx - 2, NB - 16, 12, 12, 16, int(cx) + 1)]
QA, QC = _abre(NXX["¿"]), _cierra(NXX["?"])
NOTA_BOX = (40, 880, 1040, 1300)
@lru_cache(1)
def _nota_papel():
    x0, y0, x1, y1 = NOTA_BOX; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((x0 + 14, y0 + 22, x1 + 14, y1 + 26), fill=(20, 20, 50, 110)); lay = lay.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(lay)
    d.rectangle((x0, y0, x1, y1), fill=NOTA_A); d.rectangle((x0, y0, x1, y0 + 70), fill=(160, 214, 238))                       # la franja pegajosa
    d.polygon([(x1 - 90, y1), (x1, y1 - 70), (x1, y1)], fill=NOTA_AD)                                                            # esquinita doblada
    return lay
def _signo_items(qa, qc, lapiz=True):
    return [(QA[0], clamp(qa * 1.25)), (QA[1], clamp(qa * 5 - 4))], [(QC[0], clamp(qc * 1.25)), (QC[1], clamp(qc * 5 - 4))]
def nota_vista(T, carta=True, glow=0.0, hl=None, lap_a=0.0, lap_c=0.0, mar_a=0.0, mar_c=0.0, mano=None, dedos=0.0, temblor=0.0, goma=0.0):
    """Mantel + carta detrás + nota «VIENES». lap_*: tus signos a lápiz (0..1); mar_*: los de Mateo con marcador; mano: 'lap_a','lap_c','mar_a','mar_c'."""
    c = _mantel().copy()
    if carta: cx, cy, s, r = CARTA_POS; paste_rot(c, _carta_ok(), cx, cy, s, r)
    lay = _nota_papel().copy()
    a_l, c_l = _signo_items(lap_a, lap_c); a_m, c_m = _signo_items(mar_a, mar_c)
    tip = None
    if lap_a > 0 or lap_c > 0: tip = grafito(lay, (a_l if lap_a > 0 else []) + (c_l if lap_c > 0 else []), 12, GRIS_L, .9) or tip
    items = [(s_, 1) for s_ in VIENES] + (a_m if mar_a > 0 else []) + (c_m if mar_c > 0 else [])
    if hl: x0, x1, k = hl; ImageDraw.Draw(lay).rounded_rectangle((x0, NB - NH - 40, x1, NB + 34), 30, fill=(255, 236, 120, int(150 * k)))
    if glow > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); plumon(g, items, 46, ORO); lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)))
    t2 = plumon(lay, items, 30, AZ_M); tip = tip if mano and mano.startswith("lap") else (t2 or tip)
    if temblor: lay = lay.rotate(temblor * math.sin(T * 40), center=(540, 1090), resample=Image.BICUBIC)
    lay = lay.rotate(2.0, center=(540, 1090), resample=Image.BICUBIC); c.alpha_composite(lay)
    if glow > 0: chispas(c, 540, 1080, T, glow, 9, 460)
    if mano:
        if tip is None: tip = {"lap_a": QA[0][-1], "lap_c": QC[1][0], "mar_a": QA[0][-1], "mar_c": QC[1][0]}[mano]
        if mano.startswith("lap"): mano_crayon(c, tip, T, .66, manga=ROSA_M, col=(200, 200, 206), cold=GRIS_L)
        else: mano_marcador(c, tip, T, .62)
    if dedos > 0: yemas(c, T, dedos)
    if goma > 0: goma_(c, 560 + 260 * math.sin(T * 9), NB - 120, T, goma)
    return c
def mano_marcador(c, tip, T, s=.62, manga=(200, 40, 50)):
    """La mano de Mateo con el marcador AZUL (entra desde abajo a la derecha). Sin contornos negros."""
    K = 2; n = int(1150 * s); lay = Image.new("RGBA", (n * K, n * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); q = lambda *v: tuple(a * s * K for a in v)
    man2 = tuple(int(v * .78) for v in manga)
    d.line(q(560, 600, 1200, 1240), fill=man2, width=int(292 * s * K)); d.line(q(560, 600, 1200, 1240), fill=manga, width=int(268 * s * K))
    for k_ in range(3): d.line(q(600 + 160 * k_, 640 + 160 * k_, 660 + 160 * k_, 700 + 160 * k_), fill=(250, 250, 250), width=int(40 * s * K))   # rayas del suéter
    d.line(q(505, 545, 560, 600), fill=(250, 244, 230), width=int(300 * s * K))
    d.polygon([q(54, 54), q(150, 104), q(104, 150)], fill=AZ_MD)
    d.line(q(118, 118, 540, 540), fill=AZ_MD, width=int(96 * s * K)); d.line(q(122, 114, 536, 528), fill=AZ_M, width=int(74 * s * K)); d.line(q(380, 380, 540, 540), fill=(250, 250, 250), width=int(74 * s * K))
    d.ellipse(q(250, 262, 632, 644), fill=PIEL_S); d.ellipse(q(260, 270, 620, 630), fill=PIEL)
    for a, b in ((250, 470), (300, 548), (368, 606)): d.ellipse(q(a - 62, b - 62, a + 62, b + 62), fill=PIEL_S); d.ellipse(q(a - 55, b - 58, a + 55, b + 50), fill=PIEL)
    d.line(q(262, 240, 372, 330), fill=PIEL_S, width=int(104 * s * K)); d.ellipse(q(210, 188, 314, 292), fill=PIEL_S)
    d.line(q(262, 240, 372, 330), fill=PIEL, width=int(90 * s * K)); d.ellipse(q(217, 195, 307, 285), fill=PIEL); d.ellipse(q(228, 204, 270, 246), fill=(252, 220, 196))
    lay = lay.resize((n, n), Image.LANCZOS)
    c.alpha_composite(lay, (int(tip[0] - 64 * s + 1.2 * math.sin(T * 31)), int(tip[1] - 64 * s + 1.2 * math.cos(T * 27))))
def yemas(c, T, k=1.0):
    """Las dos manitas de Mateo: el puño abajo y el dedo índice estirado tapando cada signo. Sin contorno negro."""
    d = ImageDraw.Draw(c); e = ease(clamp(k))
    for sx_, x in ((-1, NXX["¿"] - 22), (1, NXX["?"] + 22)):
        dy = 760 * (1 - e) + 3 * math.sin(T * 30 + x); top = NB - NH - 26 + dy; fy = NB + 150 + dy
        d.line((x - sx_ * 30, fy + 60, x - sx_ * 160, fy + 700), fill=(150, 30, 40), width=230); d.line((x - sx_ * 30, fy + 60, x - sx_ * 160, fy + 700), fill=(200, 40, 50), width=206)
        for col, g in ((PIEL_S, 8), (PIEL, 0)):
            for k_, (ox, oy) in enumerate(((-sx_ * -48, 24), (sx_ * -48 * -1 * -1, 0))):                                       # índice y medio, juntitos
                pass
            d.rounded_rectangle((x - 80 - g, top + 26 - g, x - 2 + g, fy), 40, fill=col); d.rounded_rectangle((x + 2 - g, top - g, x + 80 + g, fy), 40, fill=col)
            d.ellipse((x - 130 - g - sx_ * 40, fy - 110 - g, x + 130 + g - sx_ * 40, fy + 120 + g), fill=col)            # el puño
            d.ellipse((x - sx_ * 80 - 44 - g, fy - 150 - g, x - sx_ * 80 + 44 + g, fy - 40 + g), fill=col)               # el pulgar
        for ox, oy in ((-41, 26), (41, 0)): d.ellipse((x + ox - 24, top + oy + 12, x + ox + 24, top + oy + 60), fill=(252, 222, 204))
        d.line((x, top + 60, x, fy - 60), fill=PIEL_S, width=6)
        for j in range(3): d.arc((x - sx_ * 40 - 110 + 70 * j, fy - 40, x - sx_ * 40 - 50 + 70 * j, fy + 40), 200, 340, fill=PIEL_S, width=5)
def goma_(c, x, y, T, k=1.0):
    d = ImageDraw.Draw(c); s = back(clamp(k)); a = 12 * math.sin(T * 18)
    pts = [(-110, -60), (110, -60), (110, 60), (-110, 60)]; ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    P_ = [(x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s) for px, py in pts]; d.polygon(P_, fill=(244, 150, 170)); d.polygon(P_[:2] + [((P_[1][0] + P_[2][0]) / 2, (P_[1][1] + P_[2][1]) / 2), ((P_[0][0] + P_[3][0]) / 2, (P_[0][1] + P_[3][1]) / 2)], fill=(70, 120, 210))
def lonchera(c, x, y, s, T, nota=True, abre=0.0):
    d = ImageDraw.Draw(c); w, h = 330 * s, 230 * s
    d.rounded_rectangle((x - w + 10, y - h + 26, x + w + 10, y + h + 26), 40 * s, fill=(10, 10, 30, 120))
    d.arc((x - 150 * s, y - h - 120 * s, x + 150 * s, y - h + 80 * s), 180, 360, fill=(40, 40, 60), width=int(34 * s))
    d.rounded_rectangle((x - w, y - h, x + w, y + h), 40 * s, fill=(230, 96, 64)); d.rectangle((x - w, y - h + 70 * s, x + w, y - h + 100 * s), fill=(190, 70, 46))
    for sx_ in (-1, 1): d.rounded_rectangle((x + sx_ * 200 * s - 30 * s, y - h + 60 * s, x + sx_ * 200 * s + 30 * s, y - h + 130 * s), 10 * s, fill=(240, 220, 120))
    if abre > 0: d.polygon([(x - w, y - h), (x + w, y - h), (x + w - 40 * s, y - h - 220 * s * abre), (x - w + 40 * s, y - h - 220 * s * abre)], fill=(240, 120, 86))
    if nota:
        nm = _nota_mini(); paste_rot(c, nm, x, y + 40 * s, .5 * s, 3)
        for sx_ in (-1, 1): d.rectangle((x + sx_ * 230 * s - 40 * s, y - 90 * s, x + sx_ * 230 * s + 40 * s, y - 40 * s), fill=(255, 255, 255, 150))   # cinta
@lru_cache(2)
def _nota_mini(signos=False):
    lay = _nota_papel().copy(); items = [(s_, 1) for s_ in VIENES] + ([(s_, 1) for s_ in QA + QC] if signos else []); plumon(lay, items, 30, AZ_M)
    return lay.crop((NOTA_BOX[0] - 10, NOTA_BOX[1] - 10, NOTA_BOX[2] + 30, NOTA_BOX[3] + 40))
def papa_lay(T, lid=None, expr="feliz", s=1.0, cx=540, cy=900, rot=0.0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); papa_cara(lay, cx, cy, s, T, lid, expr)
    if rot: lay = lay.rotate(rot, center=(cx, cy + 300 * s), resample=Image.BICUBIC)
    return lay
def marcador_alto(c, x, y, T, s=1.0):
    """El marcador azul levantado como prueba (mano sin contorno)."""
    d = ImageDraw.Draw(c); yy = y + 10 * math.sin(T * 7)
    d.line((x + 40 * s, yy + 60 * s, x + 150 * s, yy + 460 * s), fill=(160, 30, 40), width=int(120 * s)); d.line((x + 40 * s, yy + 60 * s, x + 150 * s, yy + 460 * s), fill=(200, 40, 50), width=int(104 * s))
    d.rounded_rectangle((x - 26 * s, yy - 230 * s, x + 26 * s, yy + 10 * s), 14 * s, fill=AZ_M); d.polygon([(x - 18 * s, yy - 230 * s), (x + 18 * s, yy - 230 * s), (x, yy - 280 * s)], fill=AZ_MD)
    d.rectangle((x - 26 * s, yy - 120 * s, x + 26 * s, yy - 60 * s), fill=(250, 250, 250))
    for col, g in ((PIEL_S, 8), (PIEL, 0)): d.ellipse((x - (80 + g) * s, yy - (40 + g) * s, x + (80 + g) * s, yy + (90 + g) * s), fill=col)
    d.ellipse((x - 50 * s, yy - 30 * s, x - 10 * s, yy + 4 * s), fill=(252, 222, 204))

# ================================================================ tiempos
HL_W = (NXX["V"] - 90, NXX["S"] + 80)
# ---------------------------------------------------------------- L01 · no quiso ponerle signos a esta nota; su razón te dejó muda
@esc(0)
def gancho1(T, t0):
    k = .4 + .6 * u_(T, 0, .5); c = nota_vista(T, lap_a=k, mano="lap_a", dedos=u_(T, 1.0, .35)); e = ease(clamp(T / 2.6)); c = view(c, 520, 1080, 1.04 + .08 * e)
    rotulo(c, "SIN SIGNOS", 556, 430, 110, ROJO_N, CREMA, -3, k=pop(T, -.3, .2)); return c
@esc(WW("L01", "esta") - .12)
def nota1(T, t0):
    c = nota_vista(T, lap_a=1, dedos=1); e = ease(u_(T, t0, 1.4)); c = view(c, 540, 900 - 60 * e, 1.0 + .06 * e); return rot_(c, "PARA SU PAPÁ", T, WW("L01", "papá") - .05, AZULC, CREMA, sz=100)
@esc(WW("L01", "y") - .12)
def razon1(T, t0):
    c = cocina(T); nav(c, "enojado", 540, 780, 1.35, T); c = view(c, 540, 880, 1.04 + .05 * u_(T, t0, 2)); return rot_(c, "SU RAZÓN…", T, WW("L01", "razón") - .05, AZULC, CREMA, sz=110)
# ---------------------------------------------------------------- L02 · «¡Así, mami! ¡VIENES y ya! ¡Sin ganchitos!»
@esc(S("L02") - .12)
def asi2(T, t0):
    c = nota_vista(T, hl=(*HL_W, .6 + .4 * math.sin(T * 6))); c = view(c, 540, 1090, 1.15 - .06 * u_(T, t0, 1.6)); return rot_(c, "¡VIENES Y YA!", T, WW("L02", "vienes") - .05, AZ_M, CREMA, sz=112)
@esc(WW("L02", "sin") - .12)
def gancho2(T, t0):
    c = cocina(T); nav(c, "susto", 540, 800, 1.25, T, "L02"); c = view(c, 540, 880, 1.06); return rot_(c, "¡SIN GANCHITOS!", T, t0 + .1, ROJO_N, CREMA, sz=104)
# ---------------------------------------------------------------- L03 · sin signos no es pregunta; así le estás diciendo que viene
@esc(S("L03") - .12)
def nopreg3(T, t0):
    c = nota_vista(T); d = ImageDraw.Draw(c); k = .5 + .5 * math.sin(T * 8)
    for x in (NXX["¿"], NXX["?"]): d.rounded_rectangle((x - 54, NB - NH - 20, x + 54, NB + 30), 16, outline=(226, 60, 70, int(255 * k)), width=9)
    c = view(c, 540, 1090, 1.1); return rot_(c, "NO ES PREGUNTA", T, WW("L03", "pregunta") - .05, ROJO_N, CREMA, sz=100)
@esc(WW("L03", "así") - .12)
def orden3(T, t0):
    c = nota_vista(T, hl=(*HL_W, 1)); d = ImageDraw.Draw(c); e = ease(u_(T, t0 + .3, .4))
    if e > 0: d.ellipse((NXX["S"] + 70, NB - 30, NXX["S"] + 70 + 34 * e, NB + 4 * e), fill=AZ_M)                       # un punto: así suena a orden
    c = view(c, 600, 1060, 1.5 - .1 * u_(T, t0, 2)); return rot_(c, "VIENES.", T, WW("L03", "viene") - .05, AZ_M, CREMA, sz=120)
# ---------------------------------------------------------------- L04 · «¡Pues eso! ¡Que viene! ¡Ándale, bórralos!»
@esc(S("L04") - .12)
def eso4(T, t0):
    c = cocina(T); nav(c, "feliz", 540, 800, 1.25, T, "L04"); c = view(c, 540, 880, 1.06 + .04 * u_(T, t0, 1.4)); return rot_(c, "¡QUE VIENE!", T, WW("L04", "que") - .05, VERDE_N, CREMA, sz=112)
@esc(WW("L04", "ándale") - .12)
def borra4(T, t0):
    c = nota_vista(T, lap_a=1, lap_c=1, goma=u_(T, t0, .3)); c = view(c, 540, 1090, 1.12); return rot_(c, "¡BÓRRALOS!", T, WW("L04", "bórralos") - .05, ROJO_N, CREMA, sz=112)
# ---------------------------------------------------------------- L05 · dibujas uno al principio y otro al final (a lápiz); él los tapa con los dedos
_TA5 = S("L05"); _TC5 = WW("L05", "otro"); _TD5 = WW("L05", "él")
@esc(_TA5 - .12)
def pone5(T, t0):
    u = u_(T, _TA5 + .05, _TC5 - _TA5 - .25); c = nota_vista(T, lap_a=u, mano="lap_a" if u < 1 else None); return view(c, NXX["¿"] + 120, NB - 100, 2.2)
@esc(_TC5 - .12)
def pone5b(T, t0):
    u = u_(T, _TC5, _TD5 - _TC5 - .25); c = nota_vista(T, lap_a=1, lap_c=u, mano="lap_c" if u < 1 else None); return view(c, NXX["?"] - 120, NB - 100, 2.2)
@esc(_TD5 - .12)
def tapa5(T, t0):
    c = nota_vista(T, lap_a=1, lap_c=1, dedos=u_(T, t0, .35), temblor=.4); c = view(c, 540, 1100, 1.06); return rot_(c, "LOS TAPA", T, WW("L05", "tapa") - .05, ROJO_N, CREMA, sz=110)
# ---------------------------------------------------------------- L06 · «¡No! ¡Con ganchitos parece que tiene dudas!»
@esc(S("L06") - .12)
def no6(T, t0):
    c = cocina(T, 18); nav(c, "enojado", 540, 700, 1.7, T, "L06"); return view(c, 540, 760, 1.04 + .06 * u_(T, t0, 1))
@esc(WW("L06", "con") - .12)
def dudas6(T, t0):
    c = nota_vista(T, lap_a=1, lap_c=1, dedos=1, temblor=.4); d = ImageDraw.Draw(c)
    for i, (x, y) in enumerate(((330, 780), (560, 730), (780, 790))):
        k = pop(T, t0 + .2 + .15 * i, .25)
        if k > 0: d.text((x, y), "?", font=font(F_HAND, int(120 * k)), fill=(120, 120, 140), anchor="mm")
    c = view(c, 540, 1040, 1.06); return rot_(c, "¿TIENE DUDAS?", T, WW("L06", "dudas") - .05, AZULC, CREMA, sz=104)
# ---------------------------------------------------------------- L07 · «¿Y si ese día no puede?», le preguntas (la carta asoma: TRAE A PAPÁ)
@esc(S("L07") - .12)
def nopuede7(T, t0):
    c = nota_vista(T, lap_a=1, lap_c=1, dedos=1); e = ease(u_(T, t0, 2.2)); c = view(c, 540, 650 + 40 * e, 1.6 - .1 * e)
    return rot_(c, "¿Y SI NO PUEDE?", T, t0 + .15, AZULC, CREMA, sz=96)
# ---------------------------------------------------------------- L08 · «¡Sí puede! ¡Ya lo escribí con marcador! ¡El marcador no se borra!» (el marcador, como prueba)
@esc(S("L08") - .12)
def sipuede8(T, t0):
    c = cocina(T); nav(c, "feliz", 470, 820, 1.15, T, "L08"); marcador_alto(c, 830, 760, T, 1.0); c = view(c, 560, 900, 1.04 + .04 * u_(T, t0, 1.4))
    return rot_(c, "¡SÍ PUEDE!", T, t0 + .1, VERDE_N, CREMA, sz=120)
@esc(WW("L08", "ya") - .12)
def prueba8(T, t0):
    c = cocina(T, 16); calido(c, .3); marcador_alto(c, 540, 1050, T, 2.0); chispas(c, 540, 650, T, t0 + .2, 8, 300); c = view(c, 540, 900, 1.04 + .05 * u_(T, t0, 1.4))
    return rot_(c, "CON MARCADOR", T, WW("L08", "marcador") - .05, AZ_M, CREMA, sz=104)
@esc(WW("L08", "el") - .12)
def noborra8(T, t0):
    c = nota_vista(T, lap_a=1, lap_c=1, goma=1); c = view(c, 540, 1090, 1.12); return rot_(c, "¡NO SE BORRA!", T, WW("L08", "borra") - .05, ORO, OL, sz=112)
# ---------------------------------------------------------------- L09 · pega la nota en la lonchera de su papá y se esconde bajo la mesa
@esc(S("L09") - .12)
def pega9(T, t0):
    c = cocina(T, 6); e = ease(u_(T, t0 + .1, .6)); lonchera(c, 540, 1060, 1.2, T, nota=e > .02); c = view(c, 540, 1000, 1.06 + .04 * e)
    return rot_(c, "EN LA LONCHERA", T, WW("L09", "lonchera") - .05, ROJO_N, CREMA, sz=100)
@esc(WW("L09", "y") - .12)
def esconde9(T, t0):
    c = bajo_mesa(T); e = ease(u_(T, t0, .5)); nav(c, "feliz", 540, 1020 + 500 * (1 - e), 1.25, T); oscuro(c, .25); return view(c, 540, 1000, 1.04)
# ---------------------------------------------------------------- L10 · «¡Shhh! ¡Quiero verle la cara cuando la lea!»
@esc(S("L10") - .12)
def shh10(T, t0):
    c = bajo_mesa(T); nav(c, "susto", 540, 900, 1.35, T, "L10"); d = ImageDraw.Draw(c)
    if True:
        for col, g in ((PIEL_S, 8), (PIEL, 0)): d.rounded_rectangle((520 - g, 1010 - g, 572 + g, 1290 + g), 26, fill=col); d.ellipse((450 - g, 1180 - g, 640 + g, 1380 + g), fill=col)
    oscuro(c, .2); c = view(c, 540, 960, 1.06); return rot_(c, "¡SHHH!", T, t0 + .1, AZULC, CREMA, sz=120)
@esc(WW("L10", "quiero") - .12)
def asoma10(T, t0):
    c = bajo_mesa(T, False); nav(c, "feliz", 540, 760, 1.6, T, "L10"); oscuro(c, .3); d = ImageDraw.Draw(c)
    ola = [(x, 470 + 16 * math.sin(x / 70 + T * 1.5)) for x in range(0, W + 20, 20)]; d.polygon([(0, 0), (W, 0)] + ola[::-1], fill=(246, 246, 250))   # se asoma bajo el mantel
    for i in range(0, W, 120): d.rectangle((i, 0, i + 60, 450), fill=(150, 186, 236))
    d.line(ola, fill=(70, 120, 210), width=10); c = view(c, 540, 900, 1.04 + .04 * u_(T, t0, 1.5)); return rot_(c, "QUIERO VERLE LA CARA", T, WW("L10", "cara") - .05, ORO, OL, y=360, sz=86)
# ---------------------------------------------------------------- L11 · suenan las llaves; papá abre la lonchera y encuentra la nota
@esc(S("L11") - .12)
def llaves11(T, t0):
    c = bajo_mesa(T); d = ImageDraw.Draw(c); x = 760 - 120 * u_(T, t0, 2)
    for sx_ in (-1, 1): d.rounded_rectangle((x + sx_ * 70 - 45, 700, x + sx_ * 70 + 45, 1330), 20, fill=(40, 50, 80)); d.rounded_rectangle((x + sx_ * 70 - 60, 1300, x + sx_ * 70 + 70, 1370), 24, fill=(30, 24, 20))
    kx, ky = x + 170, 1000 + 20 * math.sin(T * 14)                                                                                    # las llaves
    d.ellipse((kx - 40, ky - 40, kx + 40, ky + 40), outline=(220, 200, 120), width=10)
    for i in range(3): a = .6 + .5 * i + .3 * math.sin(T * 16 + i); d.line((kx, ky + 30, kx + 90 * math.cos(a), ky + 30 + 120 * math.sin(a)), fill=(210, 210, 220), width=14)
    nav(c, "susto", 240, 1180, .8, T); oscuro(c, .15); c = view(c, 540, 1000, 1.04); return rot_(c, "SUENAN LAS LLAVES", T, WW("L11", "llaves") - .05, ORO, OL, sz=96)
@esc(WW("L11", "su", 1) - .12)
def abre11(T, t0):
    c = cocina(T, 8); c.alpha_composite(papa_lay(T, None, "feliz", .95, 540, 520)); lonchera(c, 540, 1110, .9, T); c = view(c, 540, 980, 1.04)
    return rot_(c, "ENCUENTRA LA NOTA", T, WW("L11", "nota") - .05, AZULC, CREMA, y=1500, sz=88)
# ---------------------------------------------------------------- L12 · papá: «Vienes». ¿A dónde vengo, campeón?
@esc(S("L12") - .12)
def lee12(T, t0):
    c = cocina(T, 14); c.alpha_composite(papa_lay(T, "L12", "sorpresa", 1.35, 540, 720)); paste_rot(c, _nota_mini(), 540, 1180, .42, -4); c = view(c, 540, 960, 1.04 + .04 * u_(T, t0, 2)); return c
# ---------------------------------------------------------------- L13 · «A la cena de Nochebuena. Y no es pregunta, papá.» (sale de debajo de la mesa)
@esc(S("L13") - .12)
def sale13(T, t0):
    c = cocina(T); e = ease(u_(T, t0, .5)); nav(c, "feliz", 540, 820 + 300 * (1 - e), 1.2, T, "L13"); c = view(c, 540, 900, 1.05)
    return rot_(c, "NOCHEBUENA", T, WW("L13", "nochebuena") - .05, ROJO_N, CREMA, sz=112)
@esc(WW("L13", "y") - .12)
def nopreg13(T, t0):
    c = cocina(T, 18); nav(c, "enojado", 540, 700, 1.7, T, "L13"); return view(c, 540, 760, 1.04 + .05 * u_(T, t0, 1.5))
# ---------------------------------------------------------------- L14 · papá: «¿Y por qué no me lo preguntas?»
@esc(S("L14") - .12)
def porque14(T, t0):
    c = cocina(T, 14); c.alpha_composite(papa_lay(T, "L14", "feliz", 1.4, 540, 720)); return view(c, 540, 900, 1.06 + .04 * u_(T, t0, 1.6))
# ---------------------------------------------------------------- L15 · «Porque si pregunto, me puedes decir que no.» (también escrita)
@esc(S("L15") - .12)
def sino15(T, t0):
    c = cocina(T, 18); calido(c, .3); nav(c, "timido", 540, 700, 1.45, T, "L15"); c = view(c, 540, 780, 1.06 + .06 * u_(T, t0, 2.4)); k = u_(T, S("L15"), .3)
    if k > 0:
        d = ImageDraw.Draw(c); d.rounded_rectangle((60, 1180, 1020, 1400), 40, fill=(30, 24, 40, int(215 * k)))
        d.text((540, 1245), "Si pregunto,", font=font(F_HAND, 92), fill=(255, 236, 170, int(255 * k)), anchor="mm"); d.text((540, 1340), "me puedes decir que no.", font=font(F_HAND, 92), fill=(255, 236, 170, int(255 * k)), anchor="mm")
    return c
# ---------------------------------------------------------------- L16 · papá se agacha; tarda en hablar (+ 1 s de silencio)
@esc(S("L16") - .12)
def agacha16(T, t0):
    c = cocina(T); e = ease(u_(T, t0 + .1, 1.0)); c.alpha_composite(papa_lay(T, None, "feliz", .82, 760, 360 + 380 * e)); nav(c, "timido", 300, 780, .95, T)
    return view(c, 540, 960, 1.04)
@esc(WW("L16", "tarda") - .12)
def tarda16(T, t0):
    c = cocina(T, 18); c.alpha_composite(papa_lay(T, None, "cansado", 1.55, 540, 740)); return view(c, 540, 800, 1.04 + .1 * ease(u_(T, t0, 2.2)))
# ---------------------------------------------------------------- L17 · papá: «Lo intento, hijo. Primero tengo que pedírselo a mi jefe.»
@esc(S("L17") - .12)
def intento17(T, t0):
    c = cocina(T); c.alpha_composite(papa_lay(T, "L17", "feliz", .82, 760, 740)); nav(c, "timido", 300, 780, .95, T); c = view(c, 560, 940, 1.1)
    return rot_(c, "LO INTENTO", T, WW("L17", "intento") - .05, ORO, OL, sz=110)
@esc(WW("L17", "primero") - .12)
def jefe17(T, t0):
    c = cocina(T, 16); c.alpha_composite(papa_lay(T, "L17", "cansado", 1.45, 540, 740)); c = view(c, 540, 860, 1.05)
    return rot_(c, "PRIMERO, SU JEFE", T, WW("L17", "jefe") - .05, AZULC, CREMA, sz=100)
# ---------------------------------------------------------------- L18 · Mateo toma el marcador y, despacito, le pone los dos signos (trazo a trazo) → ¿VIENES?
_TA18 = WW("L18", "despacito"); _TC18 = WW("L18", "pone")
@esc(S("L18") - .12)
def toma18(T, t0):
    c = cocina(T, 18); nav(c, "timido", 540, 760, 1.4, T); marcador_alto(c, 820, 1180 - 120 * ease(u_(T, t0, .5)), T, 1.1); return view(c, 540, 860, 1.04)
@esc(_TA18 - .12)
def abre18(T, t0):
    u = u_(T, _TA18 + .05, _TC18 - _TA18 - .2); c = nota_vista(T, mar_a=u, mano="mar_a" if u < 1 else None); return view(c, NXX["¿"] + 110, NB - 100, 2.1)
@esc(_TC18 - .12)
def cierra18(T, t0):
    u = u_(T, _TC18, max(.6, E("L18") - _TC18 - .6)); g = WW("L18", "signos") + .1
    c = nota_vista(T, carta=False, mar_a=1, mar_c=u, mano="mar_c" if u < 1 else None, glow=g if T >= g else 0)
    e = ease(u_(T, g, .4)); z = 2.1 - 1.0 * e; cx_ = NXX["?"] - 110 + (540 - NXX["?"] + 110) * e; cy_ = NB - 100 + (1090 - NB + 100) * e
    return view(c, cx_, cy_, z)
# ---------------------------------------------------------------- L19 · el dilema + cierre (corte seco)
T_Q = S("L19") - .12; T_O = WW("L19", "o") - .12
def _chips(c, T, voto=False):
    k = pop(T, T_Q + .05, .25)
    if k > 0: rotulo(c, "LE EXIGES QUE VENGA", 556, 385, 64, ROJO_N, CREMA, -3, k=k)
    k = pop(T, T_O, .25)
    if k > 0: rotulo(c, "LE DEJAS INTENTARLO", 556, 500, 64, ORO, OL, 3, k=k)
    if voto:
        k = pop(T, T_O + .5, .25)
        if k > 0: rotulo(c, "VOTA Y COMENTA", 556, 608, 58, VERDE_N, CREMA, -2, k=k)
@esc(T_Q)
def dilema19(T, t0):
    c = cocina(T, 8); lonchera(c, 540, 1060, 1.2, T, nota=False); paste_rot(c, _nota_mini(True), 540, 1100, .6, 3); c = view(c, 540, 1050, 1.04 + .03 * u_(T, t0, 2)); _chips(c, T); return c
@esc(T_O)
def final19(T, t0):
    c = cocina(T, 16); calido(c, .4); nav(c, "timido", 540, 900, 1.15, T); c = view(c, 540, 1000, 1.04 + .04 * u_(T, t0, 2)); _chips(c, T, voto=True); return c

DIA_T[:] = []
_BARRAS.clear()
CH[:] = [ch for ch in CH if ch[4] != "L15"]      # «Si pregunto, me puedes decir que no» va escrito en pantalla

SC.sort(key=lambda x: x[0])

SCENES = [(t, f) for t, f, s_ in SC]; SUAVES = {t for t, f, s_ in SC if s_}
IMPACTS = [.03, WW("L18", "signos") + .1]
