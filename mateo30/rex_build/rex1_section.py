
# ================================================================ «¿DÓNDE ESTÁ REX?» · PARTE 1 (26 dic) — el primer cartel SE BUSCA REX, la S volteada, la alcancía
# Rex = el mismo peluche de la serie 1 (capa «dino»). Mateo = su diseño de siempre (capas nav_*), plano de cara y pecho.
VERDE_CR = (46, 150, 66); VERDE_CRD = (30, 104, 44); ROJO_C = (214, 60, 60); ROSA = (246, 150, 172); ROSA_D = (214, 104, 134); ROSA_L = (255, 196, 210)
MONEDA = (250, 196, 64); MONEDA_D = (196, 140, 30); TEE_V = (63, 150, 84)
def rotulo_r(c, txt, T, t, bg_, fg, y=420, sz=100, rot=-3):
    k = pop(T, t, .22)
    if k > 0: rotulo(c, txt, 548, y, sz, bg_, fg, rot, k=k)
    return c

# ---- Mateo de la serie 1 (camiseta verde con el dino): capas r1_mateo_* copiadas de mateo-pov/layers
R1K = {"concentra": "neutral", "susto": "triste", "cansado": "triste"}
def mt(c, kind, hx, hy, s, T, lid=None, blink=True):
    kind = R1K.get(kind, kind); hab = lid is not None and talk(lid, T)
    put(c, f"r1_mateo_{kind}_hab" if hab else f"r1_mateo_{kind}", hx, hy + 498 * s, s)
    if hab: mouth(c, hx, hy + 150 * s, T, True, int(26 * s))
    if blink and kind in ("neutral", "timido", "triste") and (T % 3.7) < .11: parpadeo(c, hx, hy, s)
def dorm1(c, hx, hy, s, T, rot=0.0):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); mt(g, "neutral", hx, hy, s, T, blink=False); dl = ImageDraw.Draw(g)
    for ex in (hx - 77 * s, hx + 75 * s):
        R_ = 46 * s; dl.ellipse((ex - R_, hy - R_, ex + R_, hy + R_), fill=(243, 194, 155, 255)); dl.arc((ex - 34 * s, hy - 26 * s, ex + 34 * s, hy + 22 * s), 20, 160, fill=OL, width=int(9 * s))
    c.alpha_composite(g.rotate(rot, center=(hx, hy + 300 * s), resample=Image.BICUBIC) if rot else g)

# ---- fondos
@lru_cache(4)
def _calido(blur=18):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im); r = random.Random(2612)
    for y in range(H): k = y / H; d.line((0, y, W, y), fill=(int(70 - 34 * k), int(58 - 28 * k), int(92 - 30 * k)))
    for i in range(40):
        x, y, rr = r.randint(-40, W + 40), r.randint(0, H), r.randint(18, 64); col = r.choice(((255, 200, 90), (255, 150, 90), (255, 236, 190), (150, 200, 255)))
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col + (255,))
    return im.filter(ImageFilter.GaussianBlur(blur))
def casa_bg(T, blur=18): return _calido(blur).copy()
@lru_cache(2)
def _cuarto_noche():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    for y in range(H): k = y / H; d.line((0, y, W, y), fill=(int(34 + 20 * k), int(40 + 12 * k), int(86 - 10 * k)))
    d.rectangle((0, 1380, W, H), fill=(92, 70, 60))                                                   # el piso
    d.rectangle((660, 420, 1000, 1380), fill=(255, 214, 140)); d.rectangle((680, 440, 980, 1380), fill=(255, 232, 180))   # la puerta del cuarto, con luz
    d.rectangle((40, 300, 440, 700), fill=(40, 56, 120)); d.rectangle((60, 320, 420, 680), fill=(20, 30, 74))           # la ventana de noche
    for i in range(14): r_ = random.Random(i); x, y = r_.randint(80, 400), r_.randint(340, 660); d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(255, 250, 220))
    return im.filter(ImageFilter.GaussianBlur(3))
def cuarto_noche(T): return _cuarto_noche().copy()
@lru_cache(1)
def _madera():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im); r = random.Random(2601)
    for y in range(H): d.line((0, y, W, y), fill=(156 - y // 42, 106 - y // 60, 70 - y // 84))
    for i in range(46): x = r.randint(0, W); d.line((x, 0, x + r.randint(-40, 40), H), fill=(128, 84, 54), width=r.randint(2, 5))
    return im.filter(ImageFilter.GaussianBlur(4))

# ---- letras de crayola (trazos), coordenadas de lienzo
def _arco(cx, cy, rx, ry, a0, a1, n=26, seed=1, j=1.6):
    r = random.Random(seed); return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)) + r.uniform(-j, j), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)) + r.uniform(-j, j)) for i in range(n + 1)]
def S_pts(cx, base, h, w, seed, mirror=False):
    up = _arco(cx, base - h * .75, w / 2, h / 4, 330, 90, 26, seed); lo = _arco(cx, base - h * .25, w / 2, h / 4, 270, 510, 26, seed + 1)
    pts = up + lo[1:]
    return [(2 * cx - x, y) for x, y in pts] if mirror else pts
def LT(ch, cx, base, h, w, seed):
    if ch in "AE": return LN(ch, cx, base, h, w, seed)
    if ch == "B": x = cx - w / 2; return [_poli([(x, base - h), (x, base)], 8, seed, 1.2), [(x, base - h)] + _arco(x, base - h * .75, w * .9, h / 4, 270, 450, 20, seed + 1)[1:], _arco(x, base - h * .25, w, h / 4, 270, 450, 20, seed + 2)]
    if ch == "U": return [_poli([(cx - w / 2, base - h), (cx - w / 2, base - h * .35)], 6, seed, 1.2)[:-1] + _arco(cx, base - h * .35, w / 2, h * .35, 180, 0, 20, seed + 1) + _poli([(cx + w / 2, base - h * .35), (cx + w / 2, base - h)], 6, seed + 2, 1.2)[1:]]
    if ch == "C": return [_arco(cx, base - h / 2, w / 2, h / 2, 315, 45, 30, seed)]
    if ch == "R": x = cx - w / 2; return [_poli([(x, base - h), (x, base)], 8, seed, 1.2), [(x, base - h)] + _arco(x, base - h * .73, w * .95, h * .27, 270, 450, 20, seed + 1)[1:], _poli([(x + w * .1, base - h * .46), (cx + w / 2, base)], 8, seed + 2, 1.4)]
    if ch == "X": return [_poli([(cx - w / 2, base - h), (cx + w / 2, base)], 9, seed, 1.4), _poli([(cx + w / 2, base - h), (cx - w / 2, base)], 9, seed + 1, 1.4)]
    return []
PAP = (96, 290, 984, 1640)                                                    # el cartel (hoja) en el lienzo
SB_B, SB_H, SB_W = 590, 124, 84; SBX = {"S": 196, "E": 296, "B": 430, "U": 530, "S2": 628, "C": 726, "A": 826}
RX_B, RX_H, RX_W = 880, 220, 160; RXX = (330, 540, 752)
S1_MAL = S_pts(SBX["S"], SB_B, SB_H, SB_W, 3101, True); S1_OK = S_pts(SBX["S"], SB_B, SB_H, SB_W, 3111)
S2_MAL = S_pts(SBX["S2"], SB_B, SB_H, SB_W, 3121, True); S2_OK = S_pts(SBX["S2"], SB_B, SB_H, SB_W, 3131)
RESTO = [st for ch in ("E", "B", "U", "C", "A") for st in LT(ch, SBX[ch], SB_B, SB_H, SB_W, 3200 + ord(ch))] + \
        [st for ch, x in zip("REX", RXX) for st in LT(ch, x, RX_B, RX_H, RX_W, 3300 + ord(ch))]
DX, DY, DS = 560, 1250, .44                                                   # Rex dibujado en el cartel
PICOS = [(568, 760), (688, 740), (808, 720), (928, 760), (1048, 740)]
def pc_big(c, cx, y, pro, contra, k1, k2):
    for txt, yy, col, sg, k in ((pro, y, VERDE_C, "+", k1), (contra, y + 104, ROJO, "–", k2)):
        if k <= 0: continue
        d = ImageDraw.Draw(c); f = font(F_BAL, int(46 * k)); w = d.textlength(txt, font=f) + 104 * k; x0 = cx - w / 2
        d.rounded_rectangle((x0, yy - 44 * k, x0 + w, yy + 44 * k), 20, fill=CREMA + (255,), outline=OL + (255,), width=6)
        d.ellipse((x0 + 10 * k, yy - 33 * k, x0 + 76 * k, yy + 33 * k), fill=col + (255,)); d.text((x0 + 43 * k, yy - 4 * k), sg, font=font(F_BAL, int(60 * k)), fill=CREMA, anchor="mm")
        d.text((x0 + 88 * k, yy), txt, font=f, fill=OL, anchor="lm")
def pico_xy(i, cx=DX, cy=DY, s=DS): x, y = PICOS[i]; return (cx + (x - 800) * s / 2, cy + (y - 860) * s / 2)

@lru_cache(1)
def _hoja():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = random.Random(3001); x0, y0, x1, y1 = PAP
    d.rectangle((x0 + 16, y0 + 22, x1 + 16, y1 + 22), fill=(20, 12, 8, 120)); im = im.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(im)
    d.rectangle(PAP, fill=(253, 249, 236, 255))
    for i in range(900): x, y = r.randint(x0, x1), r.randint(y0, y1); d.point((x, y), fill=(226, 218, 196, 255))
    d.rectangle((x0 + 330, y0 - 30, x0 + 560, y0 + 40), fill=(236, 230, 200, 210))                        # la cinta de arriba
    return im
@lru_cache(1)
def _dino_dibujo():
    """Rex en el cartel: la misma capa «dino» de la serie 1, con grano de crayola."""
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); put(g, "dino", DX, DY, DS)
    a = np.array(g); r = np.random.default_rng(7); n = r.integers(0, 40, a.shape[:2])
    m = a[..., 3] > 0; a[..., :3][m] = np.clip(a[..., :3][m].astype(int) + n[m][:, None] - 20, 0, 255); return Image.fromarray(a, "RGBA")
NB_EBU = len([st for ch in ("E", "B", "U") for st in LT(ch, SBX[ch], SB_B, SB_H, SB_W, 3200 + ord(ch))])
def cartel(T, s1=0.0, s2=0.0, s1_mal=1.0, s2_mal=1.0, rex=1.0, hl=None, tip_mano=False, bg_=True, mal_u1=1.0, resto_k=None):
    """El cartel. s1/s2 = cuánto lleva escrita la S buena (0..1); s*_mal = opacidad de la S volteada; rex = barrido del dibujo."""
    c = _madera().copy() if bg_ else Image.new("RGBA", (W, H), (0, 0, 0, 0)); c.alpha_composite(_hoja())
    tip = None
    if resto_k is None: grafito(c, [(st, 1) for st in RESTO], 15, VERDE_CR)
    else: tip = grafito(c, [(st, clamp(resto_k - i)) for i, st in enumerate(RESTO)], 15, VERDE_CR)
    for mal, a, mu in ((S1_MAL, s1_mal, mal_u1), (S2_MAL, s2_mal, 1.0)):
        if a > 0 and mu > 0:
            t_ = grafito(c, [(mal, mu)], 15, VERDE_CR, alpha=a)
            if mu < 1: tip = t_ or tip
    for ok, u in ((S1_OK, s1), (S2_OK, s2)):
        if u > 0: t_ = grafito(c, [(ok, u)], 16, VERDE_CR); tip = t_ or tip
    if rex > 0:
        dd = _dino_dibujo()
        if rex < 1:
            m = Image.new("L", (W, H), 0); xr = 360 + 440 * rex; ImageDraw.Draw(m).rectangle((0, 0, xr, H), fill=255); dd = dd.copy(); dd.putalpha(ImageChops.multiply(dd.getchannel("A"), m)); tip = tip or (xr, DY + 60 * math.sin(T * 9))
        c.alpha_composite(dd)
    if hl:
        x0, y0, x1, y1, k = hl; d = ImageDraw.Draw(c); d.ellipse((x0, y0, x1, y1), outline=(214, 60, 60, int(255 * k)), width=10)
    if tip_mano and tip: mano_crayon(c, tip, T, .72, TEE_V, col=VERDE_CR, cold=VERDE_CRD)
    return c
from PIL import ImageChops
HL_S1 = (SBX["S"] - 78, SB_B - SB_H - 40, SBX["S"] + 78, SB_B + 34)

# ---- la culebrita que es la S
def culebra(c, cx, base, h, w, T, k=1.0, mirror=False):
    if k <= 0: return
    pts = S_pts(cx, base, h, w, 1, mirror); n = len(pts); d = ImageDraw.Draw(c); wig = 6 * math.sin(T * 8)
    q = [(x + wig * math.sin(i * .5 + T * 6), y) for i, (x, y) in enumerate(pts[:max(2, int(n * k))])]
    d.line(q, fill=(30, 90, 40), width=46, joint="curve"); d.line(q, fill=(110, 200, 90), width=36, joint="curve")
    for i in range(2, len(q) - 1, 4): x, y = q[i]; d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(250, 214, 80))
    if k >= 1:
        hx, hy = q[0]; d.ellipse((hx - 34, hy - 26, hx + 34, hy + 26), fill=(110, 200, 90), outline=(30, 90, 40), width=6)
        for ex in (-12, 12): d.ellipse((hx + ex - 7, hy - 14, hx + ex + 7, hy), fill=CREMA); d.ellipse((hx + ex - 3, hy - 10, hx + ex + 3, hy - 4), fill=OL)
        tl = 16 + 10 * abs(math.sin(T * 14)); d.line((hx + 30, hy + 4, hx + 30 + tl, hy + 8), fill=ROJO_C, width=5)

# ---- el camión de noche
def bus_noche(T, blur=0):
    c = bus(T, blur); c.alpha_composite(Image.new("RGBA", (W, H), (10, 16, 52, 120)))
    d = ImageDraw.Draw(c)
    for i in range(6):                                                         # luces de la calle que pasan por la ventana
        x = (i * 260 - T * 420) % (W + 300) - 150; d.ellipse((x - 40, 260, x + 40, 340), fill=(255, 214, 140, 90))
    return c
def rex_solo(c, x, y, s, T, rot=-8): put(c, "dino", x, y + 3 * math.sin(T * 2.4), s, rot=rot)

# ---- la alcancía de cochinito
def cochinito(c, cx, cy, s, T, sacude=0.0, monedas=0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); q = lambda *v: tuple(cx + a * s if i % 2 == 0 else cy + a * s for i, a in enumerate(v))
    for lx in (-120, -40, 50, 130): d.rounded_rectangle(q(lx - 26, 90, lx + 26, 190), int(18 * s), fill=ROSA_D)
    d.ellipse(q(-230, -170, 230, 170), fill=ROSA_D); d.ellipse(q(-220, -164, 220, 160), fill=ROSA); d.ellipse(q(-150, -140, 60, -40), fill=ROSA_L)
    for ex in (-150, -60): d.polygon([q(ex, -130), q(ex + 30, -220), q(ex + 70, -140)], fill=ROSA_D)
    d.ellipse(q(-300, -50, -190, 60), fill=ROSA_D); d.ellipse(q(-290, -42, -200, 52), fill=ROSA_L)
    for nx in (-262, -228): d.ellipse(q(nx - 9, -6, nx + 9, 12), fill=ROSA_D)
    d.ellipse(q(-178, -66, -150, -38), fill=OL); d.ellipse(q(-172, -62, -162, -52), fill=CREMA)
    d.rounded_rectangle(q(-30, -168, 70, -150), int(8 * s), fill=(150, 60, 90))                               # la ranura
    d.arc(q(200, -40, 270, 30), 200, 520, fill=ROSA_D, width=int(12 * s))                                     # la colita
    for i in range(monedas):
        r = random.Random(i); a = r.uniform(0, 6.28); mx, my = cx + (-40 + 110 * math.cos(a)) * s, cy + (20 + 60 * math.sin(a)) * s
        d.ellipse((mx - 24 * s, my - 24 * s, mx + 24 * s, my + 24 * s), fill=MONEDA, outline=MONEDA_D, width=max(2, int(4 * s)))
    if sacude > 0: lay = lay.rotate(7 * sacude * math.sin(T * 40), center=(cx, cy), resample=Image.BICUBIC)
    c.alpha_composite(lay)
def moneda(c, x, y, r, rot=0):
    d = ImageDraw.Draw(c); d.ellipse((x - r, y - r * abs(math.cos(rot)) - 1, x + r, y + r * abs(math.cos(rot)) + 1), fill=MONEDA, outline=MONEDA_D, width=max(3, int(r * .12)))
def abraza(c, hx, hy, s, T, obj):
    """Mateo abrazando algo contra el pecho: el objeto y sus dos manitas encima."""
    obj(c); d = ImageDraw.Draw(c)
    for sx_ in (-1, 1):
        for col, g in ((PIEL_S, 8), (PIEL, 0)): d.ellipse((hx + sx_ * 190 * s - 66 * s - g, hy + 640 * s - 56 * s - g, hx + sx_ * 190 * s + 66 * s + g, hy + 640 * s + 56 * s + g), fill=col)
def bici(c, cx, cy, s, k=1.0):
    if k <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse((cx - 330 * s, cy - 250 * s, cx + 330 * s, cy + 250 * s), fill=CREMA + (255,), outline=OL + (255,), width=8)
    for bx in (-140, 140): d.ellipse((cx + bx * s - 90 * s, cy - 10 * s, cx + bx * s + 90 * s, cy + 170 * s), outline=OL + (255,), width=int(14 * s))
    d.line((cx - 140 * s, cy + 80 * s, cx - 20 * s, cy - 60 * s, cx + 90 * s, cy - 60 * s, cx + 140 * s, cy + 80 * s), fill=ROJO_C + (255,), width=int(16 * s), joint="curve")
    d.line((cx - 20 * s, cy - 60 * s, cx + 10 * s, cy + 80 * s, cx - 140 * s, cy + 80 * s), fill=ROJO_C + (255,), width=int(16 * s), joint="curve")
    d.line((cx + 90 * s, cy - 60 * s, cx + 80 * s, cy - 120 * s, cx + 130 * s, cy - 130 * s), fill=OL + (255,), width=int(12 * s))
    for i, (bx, by, br) in enumerate(((-230, 300, 30), (-290, 360, 18))): d.ellipse((cx + bx * s - br, cy + by * s - br, cx + bx * s + br, cy + by * s + br), fill=CREMA + (255,), outline=OL + (255,), width=5)
    c.alpha_composite(lay)
def olor(c, x, y, T, t0):
    d = ImageDraw.Draw(c)
    for i in range(3):
        u = ((T - t0) * .7 + i / 3) % 1; yy = y - 260 * u; a = int(230 * math.sin(PI_ * u)); xs = [x + (i - 1) * 70 + 22 * math.sin(yy / 30 + j) for j in range(0, 1)]
        pts = [(x + (i - 1) * 70 + 22 * math.sin((yy - k) / 26), yy - k) for k in range(0, 120, 8)]
        d.line(pts, fill=(255, 236, 170, a), width=9, joint="curve")

# ---- barra de arriba: la serie (desde el segundo 3, nunca en el gancho)
@lru_cache(1)
def _barra_rex():
    K = 3; w, h = 560, 96; im = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im); k = lambda v: tuple(int(x * K) for x in v)
    d.rounded_rectangle(k((0, 0, w, h)), 48 * K, fill=(22, 28, 46, 238), outline=(255, 255, 255, 70), width=2 * K)
    d.ellipse(k((8, 8, 88, 88)), fill=VERDE_CR + (255,)); d.text(k((48, 50)), "1", font=font(F_ANTON, 44 * K), fill=CREMA, anchor="mm")
    d.text(k((112, 49)), "¿DÓNDE ESTÁ REX?", font=font(F_BAL, 40 * K), fill=CREMA, anchor="lm")
    im = im.resize((w, h), Image.LANCZOS); dn = Image.new("RGBA", (W, H), (0, 0, 0, 0)); put(dn, "dino", 540, 960, .07); bb = dn.getbbox(); im.alpha_composite(dn.crop(bb), (w - 66, (h - (bb[3] - bb[1])) // 2))
    return im
T_HUD = 3.0
def draw_hud(c, T):
    if T < T_HUD or T >= T_Q: return
    B = _barra_rex(); y = int(130 - 300 * (1 - ease((T - T_HUD) / .35)))
    if y > -B.height: c.alpha_composite(B, (40, max(0, y)), (0, max(0, -y), B.width, B.height))

# ================================================================ escenas (un plano cada ~2 s)
# ---- L01 · «Tu hijo perdió a su dinosaurio en el camión. Y escribió, él solito, su primer cartel.» — fotograma 0: el cartel lleno
@esc(0)
def gancho1(T, t0):
    c = cartel(T); e = ease(clamp(T / 2.6)); c = view(c, 540, 900 - 40 * e, 1.04 + .08 * e)
    rotulo(c, "SE PERDIÓ SU DINO", 548, 230, 84, ROJO_N, CREMA, -3, k=pop(T, -.3, .2)); return c
@esc(WW("L01", "y") - .12)
def solito1(T, t0):
    u = u_(T, t0 + .05, 1.6); c = cartel(T, mal_u1=max(.02, u_(T, t0 + .05, .45)), s2_mal=0, resto_k=NB_EBU * u_(T, t0 + .55, 1.45), rex=0, tip_mano=True); c = view(c, SBX["S"] + 120, SB_B - 40, 2.1 - .2 * u_(T, t0, 2))
    return rotulo_r(c, "ÉL SOLITO", T, WW("L01", "solito") - .05, ORO, OL, y=420, sz=110)
@esc(WW("L01", "su", 1) - .12)
def primer1(T, t0):
    c = cartel(T, **OK); e = ease(u_(T, t0, 1.2)); c = view(c, 540, 755, 1.45 - .17 * e)
    return rotulo_r(c, "SU PRIMER CARTEL", T, WW("L01", "primer") - .05, VERDE_N, CREMA, y=420, sz=100)
# ---- L02 · «¡Se busca Rex! Mami, ¿así se entiende?»
@esc(S("L02") - .12)
def busca2(T, t0):
    c = casa_bg(T); mt(c, "feliz", 540, 760, 1.22, T, "L02"); ch = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cc = cartel(T, bg_=False)
    paste_rot(c, cc.crop(PAP), 540, 1400, .42, 4 * math.sin(T * 2)); c = view(c, 540, 960, 1.04 + .04 * u_(T, t0, 1.6))
    return rotulo_r(c, "¡SE BUSCA REX!", T, S("L02"), VERDE_N, CREMA, y=420, sz=110)
@esc(WW("L02", "mami") - .12)
def entiende2(T, t0):
    c = casa_bg(T); mt(c, "timido", 540, 760, 1.3, T, "L02"); c = view(c, 540, 860, 1.12 + .04 * u_(T, t0, 1.4))
    return rotulo_r(c, "¿ASÍ SE ENTIENDE?", T, WW("L02", "entiende") - .1, AZULC, CREMA, y=420, sz=96)
# ---- L03 · se quedó dormido de regreso de casa de la abuela; al bajar, Rex se quedó en el asiento
def _dormido(c, T, rex_k=1.0):
    dorm1(c, 430, 860, .95, T, rot=-9)
    if rex_k > 0: rex_solo(c, 470, 1250, .3, T, rot=-6)
    zzz(c, 640, 600, T); c.alpha_composite(_asiento_frente(0))
@esc(S("L03") - .12)
def dormido3(T, t0):
    c = bus_noche(T); _dormido(c, T); c = view(c, 480, 1000, 1.05 + .06 * u_(T, t0, 2.4))
    return rotulo_r(c, "SE QUEDÓ DORMIDO", T, WW("L03", "dormido") - .05, AZULC, CREMA, y=420, sz=96)
@esc(WW("L03", "regreso") - .12)
def abuela3(T, t0):
    c = bus_noche(T, 3); _dormido(c, T); c = view(c, 470, 1220, 1.6 + .08 * u_(T, t0, 2)); return c
@esc(WW("L03", "y") - .12)
def bajar3(T, t0):
    c = bus_noche(T); rex_solo(c, 380, 1300, .36, T, rot=-10); c.alpha_composite(_asiento_frente(0))
    c = view(c, 420, 1180, 1.1 + .1 * ease(u_(T, t0, 2.0))); return rotulo_r(c, "REX SE QUEDÓ SOLO", T, WW("L03", "rex") - .05, ROJO_N, CREMA, y=420, sz=96)
@esc(WW("L03", "quedó", 1) - .12)
def asiento3(T, t0):
    c = bus_noche(T, 2); rex_solo(c, 380, 1300, .36, T, rot=-10); c.alpha_composite(_asiento_frente(0)); return view(c, 400, 1170, 2.0 + .15 * u_(T, t0, 1.6))
# ---- L04 · «¡Rex no sabe andar en camión solito! ¡Se va a asustar!»
@esc(S("L04") - .12)
def llora4(T, t0):
    c = cuarto_noche(T); mt(c, "llora", 540, 780, 1.25, T, "L04"); lagrimas(c, 540, 820, T, 2, 1.0); c = view(c, 540, 860, 1.06 + .05 * u_(T, t0, 1.6))
    return rotulo_r(c, "¡NO SABE ANDAR SOLITO!", T, WW("L04", "solito") - .1, ROJO_N, CREMA, y=420, sz=86)
@esc(WW("L04", "camión") - .12)
def llora4b(T, t0):
    c = cuarto_noche(T); mt(c, "llora", 540, 780, 1.25, T, "L04"); return view(c, 540, 820, 1.55 + .06 * u_(T, t0, 1.2))
@esc(WW("L04", "se") - .12)
def asusta4(T, t0):
    c = bus_noche(T, 6); rex_solo(c, 540, 1150, .62, T, rot=-4 + 3 * math.sin(T * 12)); c = view(c, 540, 1060, 1.04 + .05 * u_(T, t0, 1.4))
    return rotulo_r(c, "¡SE VA A ASUSTAR!", T, WW("L04", "asustar") - .1, ROJO_N, CREMA, y=420, sz=100)
# ---- L05 · «Miras el cartel. La S le salió volteada. Parece un dos.»
@esc(S("L05") - .12)
def miras5(T, t0):
    c = cartel(T); c = view(c, 540, 820, 1.1 + .06 * u_(T, t0, 1.4)); return c
@esc(WW("L05", "la") - .12)
def volteada5(T, t0):
    k = .55 + .45 * math.sin(T * 7); c = cartel(T, hl=(*HL_S1, k)); c = view(c, SBX["S"] + 90, SB_B - 60, 2.3 - .1 * u_(T, t0, 1.6))
    return rotulo_r(c, "LA S VOLTEADA", T, WW("L05", "volteada") - .1, ROJO_N, CREMA, y=420, sz=104)
@esc(WW("L05", "parece") - .12)
def dos5(T, t0):
    c = cartel(T, hl=(*HL_S1, 1)); d = ImageDraw.Draw(c); k = pop(T, WW("L05", "dos") - .08, .25)
    if k > 0: d.text((SBX["S"] + 130, SB_B - SB_H / 2), "2", font=font(F_ANTON, int(190 * k)), fill=(214, 60, 60, 220), anchor="mm")
    c = view(c, SBX["S"] + 70, SB_B - 60, 2.2); return rotulo_r(c, "¿UN DOS?", T, WW("L05", "dos") - .1, ORO, OL, y=420, sz=120)
# ---- L06 · «¿Y si nadie entiende que es Rex?»
@esc(S("L06") - .12)
def nadie6(T, t0):
    c = casa_bg(T, 22); mt(c, "triste", 540, 760, 1.3, T, "L06"); c = view(c, 540, 860, 1.1 + .05 * u_(T, t0, 1.4))
    return rotulo_r(c, "¿Y SI NADIE ENTIENDE?", T, WW("L06", "nadie") - .05, AZULC, CREMA, y=420, sz=88)
# ---- L07 · la S es una culebrita: arriba para atrás… abajo, para adelante (trazo a trazo, con la mano)
_T_CU = WW("L07", "culebrita") - .12; _T_AR = WW("L07", "arriba") - .1; _T_AB = WW("L07", "abajo") - .1
def _s1(T):
    if T < _T_AR: return 0.0
    if T < _T_AB: return .5 * u_(T, _T_AR + .05, max(.5, _T_AB - _T_AR - .15))
    return .5 + .5 * u_(T, _T_AB + .05, max(.5, E("L07") - _T_AB - .2))
def mano_goma(c, tip, T, s=.62, manga=ROJO_N):
    """La mano de Mateo con una goma rosa (misma mano que la de la crayola, sin contornos)."""
    K = 2; n = int(1150 * s); lay = Image.new("RGBA", (n * K, n * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); q = lambda *v: tuple(a * s * K for a in v)
    man2 = tuple(int(v * .78) for v in manga)
    d.line(q(560, 600, 1200, 1240), fill=man2, width=int(292 * s * K)); d.line(q(560, 600, 1200, 1240), fill=manga, width=int(268 * s * K))
    d.line(q(505, 545, 560, 600), fill=(250, 244, 230), width=int(300 * s * K))
    gp = Image.new("RGBA", lay.size, (0, 0, 0, 0)); dg = ImageDraw.Draw(gp)
    dg.rounded_rectangle(q(-10, 60, 330, 220), int(46 * s * K), fill=(214, 110, 130)); dg.rounded_rectangle(q(-4, 64, 324, 204), int(42 * s * K), fill=(246, 152, 172))
    dg.rounded_rectangle(q(20, 80, 200, 118), int(18 * s * K), fill=(252, 196, 208)); dg.rectangle(q(150, 64, 200, 216), fill=(90, 150, 220))
    lay.alpha_composite(gp.rotate(-45, center=q(160, 140), resample=Image.BICUBIC)); d = ImageDraw.Draw(lay)
    d.ellipse(q(250, 262, 632, 644), fill=PIEL_S); d.ellipse(q(260, 270, 620, 630), fill=PIEL)
    for a, b in ((250, 470), (300, 548), (368, 606)): d.ellipse(q(a - 62, b - 62, a + 62, b + 62), fill=PIEL_S); d.ellipse(q(a - 55, b - 58, a + 55, b + 50), fill=PIEL)
    d.line(q(262, 240, 372, 330), fill=PIEL_S, width=int(104 * s * K)); d.ellipse(q(210, 188, 314, 292), fill=PIEL_S)
    d.line(q(262, 240, 372, 330), fill=PIEL, width=int(90 * s * K)); d.ellipse(q(217, 195, 307, 285), fill=PIEL); d.ellipse(q(228, 204, 270, 246), fill=(252, 220, 196))
    d.ellipse(q(300, 330, 440, 452), fill=PIEL_S); d.ellipse(q(306, 336, 434, 446), fill=PIEL)
    lay = lay.resize((n, n), Image.LANCZOS); x, y = int(tip[0] - 60 * s), int(tip[1] - 60 * s); cx, cy = max(0, -x), max(0, -y)
    if cx < lay.width and cy < lay.height: c.alpha_composite(lay.crop((cx, cy, lay.width, lay.height)), (x + cx, y + cy))
@esc(S("L07") - .12)
def borra7(T, t0):
    k = u_(T, t0 + .1, .7); c = cartel(T, s1_mal=1 - k); d = ImageDraw.Draw(c)
    if k < 1: x = SBX["S"] + 36 * math.sin(T * 30); mano_goma(c, (x, SB_B - 70 + 22 * math.cos(T * 23)), T, .62, TEE_V)   # la mano borra con la goma
    return view(c, SBX["S"] + 90, SB_B - 60, 2.2)
@esc(_T_CU)
def culebra7(T, t0):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); c.alpha_composite(_madera()); c.alpha_composite(_hoja()); culebra(c, 540, 1180, 640, 420, T, ease(u_(T, t0, .7)))
    c = view(c, 540, 860, 1.0); return rotulo_r(c, "UNA CULEBRITA", T, WW("L07", "culebrita") - .05, VERDE_N, CREMA, y=420, sz=110)
@esc(_T_AR - .07)
def arriba7(T, t0):
    c = cartel(T, s1=_s1(T), s1_mal=0, tip_mano=True); d = ImageDraw.Draw(c)
    if T < _T_AB: d.text((SBX["S"] - 30, SB_B - SB_H - 70), "←", font=font(DJ, 80), fill=ROJO_C, anchor="mm")
    c = view(c, SBX["S"] + 110, SB_B - 70, 2.2)
    return rotulo_r(c, "ARRIBA, PARA ATRÁS", T, WW("L07", "atrás") - .1, ORO, OL, y=420, sz=92)
@esc(_T_AB - .07)
def abajo7(T, t0):
    c = cartel(T, s1=_s1(T), s1_mal=0, tip_mano=True); d = ImageDraw.Draw(c); d.text((SBX["S"] + 70, SB_B + 50), "→", font=font(DJ, 80), fill=ROJO_C, anchor="mm")
    c = view(c, SBX["S"] + 110, SB_B - 50, 2.2); return rotulo_r(c, "ABAJO, PARA ADELANTE", T, WW("L07", "adelante") - .1, VERDE_N, CREMA, y=420, sz=86)
# ---- L08 · «Sssss... ¡Ya la hice! ¡Ahora sí suena a culebra!» (la otra S la arregla solo)
@esc(S("L08") - .12)
def sss8(T, t0):
    u = u_(T, t0 + .1, max(.6, WW("L08", "ya") - t0 - .3)); c = cartel(T, s1=1, s1_mal=0, s2=u, s2_mal=1 - clamp(u * 3), tip_mano=u < 1)
    c = view(c, SBX["S2"] + 40, SB_B - 60, 2.1); return rotulo_r(c, "SSSSS…", T, S("L08"), VERDE_N, CREMA, y=420, sz=120)
@esc(WW("L08", "ya") - .12)
def hice8(T, t0):
    c = casa_bg(T); mt(c, "feliz", 540, 760, 1.25, T, "L08"); culebra(c, 860, 1480, 300, 190, T, 1); c = view(c, 540, 880, 1.06 + .04 * u_(T, t0, 1.4))
    return rotulo_r(c, "¡YA LA HICE!", T, WW("L08", "hice") - .05, ORO, OL, y=420, sz=116)
@esc(WW("L08", "ahora") - .12)
def suena8(T, t0):
    c = cartel(T, s1=1, s2=1, s1_mal=0, s2_mal=0); culebra(c, 820, 1040, 220, 140, T, 1); c = view(c, 540, 760, 1.25 - .1 * u_(T, t0, 1.4))
    return rotulo_r(c, "¡SUENA A CULEBRA!", T, WW("L08", "culebra") - .1, VERDE_N, CREMA, y=420, sz=96)
# ---- L09 · abajo dibuja a Rex: verde, panzón, con sus cinco picos amarillos (el mismo Rex de la serie 1)
OK = dict(s1=1, s2=1, s1_mal=0, s2_mal=0)
@esc(S("L09") - .12)
def dibuja9(T, t0):
    u = u_(T, t0 + .1, max(.8, WW("L09", "verde") - t0 - .2)); c = cartel(T, rex=u, tip_mano=u < 1, **OK); c = view(c, DX, DY + 60, 2.4)
    return rotulo_r(c, "ABAJO DIBUJA A REX", T, WW("L09", "rex") - .1, VERDE_N, CREMA, y=420, sz=96)
@esc(WW("L09", "verde") - .12)
def panzon9(T, t0):
    c = cartel(T, **OK); c = view(c, DX - 10, DY + 50, 2.3 + .12 * u_(T, t0, 1.2))
    for txt, t, x, col, fg in (("VERDE", WW("L09", "verde"), 330, VERDE_N, CREMA), ("PANZÓN", WW("L09", "panzón"), 760, ORO, OL)):
        k = pop(T, t - .05, .22)
        if k > 0: rotulo(c, txt, x, 420, 92, col, fg, -3 if x < 540 else 3, k=k)
    return c
@esc(WW("L09", "con") - .12)
def picos9(T, t0):
    c = cartel(T, **OK); d = ImageDraw.Draw(c); t1 = WW("L09", "cinco") - .1; n = 0
    for i in range(5):
        k = pop(T, t1 + i * .24, .2)
        if k > 0:
            n = i + 1; x, y = pico_xy(i); r = 14 * k; d.ellipse((x - r, y - r, x + r, y + r), outline=ROJO_C + (255,), width=3)
    if n: d.text((DX - 10, DY - 118), str(n), font=font(F_ANTON, 76), fill=ORO + (255,), anchor="mm", stroke_width=5, stroke_fill=OL)
    c = view(c, DX, DY + 10, 2.6); return rotulo_r(c, "CINCO PICOS AMARILLOS", T, WW("L09", "picos") - .1, ORO, OL, y=420, sz=84)
# ---- L10 · «Y que lo huelan, mami. Rex huele a mí.» (abraza el cartel)
@esc(S("L10") - .12)
def huelan10(T, t0):
    c = casa_bg(T); cc = cartel(T, bg_=False, **OK).crop(PAP)
    abraza(c, 540, 700, 1.15, T, lambda cv: (mt(cv, "timido", 540, 700, 1.15, T, "L10"), paste_rot(cv, cc, 540, 1450, .5, -4)))
    olor(c, 540, 1180, T, t0); c = view(c, 540, 960, 1.06 + .05 * u_(T, t0, 2)); return rotulo_r(c, "QUE LO HUELAN", T, WW("L10", "huelan") - .1, AZULC, CREMA, y=420, sz=100)
@esc(WW("L10", "rex") - .12)
def huele10(T, t0):
    c = casa_bg(T, 24); put(c, "dino", 540, 1020, .62, rot=4 * math.sin(T * 2)); olor(c, 540, 760, T, t0); corazones(c, 540, 820, T, t0 + .2, 4, 31)
    c = view(c, 540, 980, 1.04 + .06 * u_(T, t0, 2)); return rotulo_r(c, "REX HUELE A MÍ", T, WW("L10", "huele") - .1, ROJO_N, CREMA, y=420, sz=104)
# ---- L11 · el cartel ya está; pero se va a su cuarto sin decir nada
@esc(S("L11") - .12)
def listo11(T, t0):
    c = cartel(T, **OK); e = ease(u_(T, t0, 1.2)); c = view(c, 540, 780, 1.14 - .1 * e); return rotulo_r(c, "EL CARTEL YA ESTÁ", T, WW("L11", "está") - .1, VERDE_N, CREMA, y=330, sz=96)
@esc(WW("L11", "pero") - .12)
def seva11(T, t0):
    c = cuarto_noche(T); k = ease(u_(T, t0, 2.4)); mt(c, "triste", 520 + 300 * k, 820 + 30 * k, .78 - .2 * k, T); c = view(c, 620, 960, 1.04 + .04 * u_(T, t0, 2))
    return rotulo_r(c, "SIN DECIR NADA", T, WW("L11", "nada") - .1, AZULC, CREMA, y=420, sz=100)
# ---- L12 · vuelve abrazando su alcancía de cochinito, la que lleva todo el año llenando
def _con_cochi(c, T, kind, lid=None, s=1.15, sacude=0.0, hy=760):
    abraza(c, 540, hy, s, T, lambda cv: (mt(cv, kind, 540, hy, s, T, lid), cochinito(cv, 540, hy + 640 * s, .82 * s, T, sacude)))
@esc(S("L12") - .12)
def vuelve12(T, t0):
    c = casa_bg(T); _con_cochi(c, T, "neutral"); c = view(c, 540, 1000, 1.04 + .05 * u_(T, t0, 1.6))
    return rotulo_r(c, "SU ALCANCÍA", T, WW("L12", "alcancía") - .1, ROSA_D, CREMA, y=420, sz=110)
@esc(WW("L12", "la") - .12)
def anio12(T, t0):
    c = casa_bg(T, 26); cochinito(c, 540, 1060, 1.5, T, sacude=1.0 if (T - t0) % 1.2 < .5 else 0); d = ImageDraw.Draw(c)
    for i in range(4):
        u = ((T - t0) * .9 + i * .25) % 1; moneda(c, 560 + 30 * math.sin(i), 560 + 260 * u, 34, T * 6 + i)
    c = view(c, 540, 980, 1.04); return rotulo_r(c, "TODO EL AÑO", T, WW("L12", "año") - .1, ORO, OL, y=420, sz=110)
# ---- L13 · «Pon que le doy todo esto al que me lo traiga. Todo, mami.»
@esc(S("L13") - .12)
def pon13(T, t0):
    c = casa_bg(T); _con_cochi(c, T, "concentra", "L13", sacude=.5); c = view(c, 540, 960, 1.06 + .04 * u_(T, t0, 1.8))
    return rotulo_r(c, "LE DOY TODO ESTO", T, WW("L13", "todo") - .1, ROJO_N, CREMA, y=420, sz=96)
@esc(WW("L13", "esto") - .12)
def traiga13(T, t0):
    c = casa_bg(T, 24); cochinito(c, 300, 1060, .78, T, sacude=1.0 if (T - t0) % .9 < .4 else 0); rex_solo(c, 790, 1010, .5, T, rot=6)
    d = ImageDraw.Draw(c); a = pop(T, t0 + .1, .25)
    if a > 0:
        for yy, sg in ((900, 1), (1140, -1)):
            x0, x1 = (470, 610) if sg > 0 else (610, 470); d.line((x0, yy, x1, yy), fill=OL, width=16); d.line((x0, yy, x1, yy), fill=CREMA, width=8)
            d.polygon([(x1, yy - 26), (x1 + 34 * sg, yy), (x1, yy + 26)], fill=CREMA, outline=OL, width=5)
    for i in range(3):
        u = ((T - t0) * 1.1 + i / 3) % 1; moneda(c, 470 + 150 * u, 900 - 120 * math.sin(math.pi * u), 26, T * 6 + i)
    c = view(c, 540, 1000, 1.06 + .05 * u_(T, t0, 1.4)); return rotulo_r(c, "AL QUE ME LO TRAIGA", T, WW("L13", "traiga") - .1, VERDE_N, CREMA, y=420, sz=92)
@esc(WW("L13", "traiga") + .15)
def todo13(T, t0):
    c = casa_bg(T, 22); _con_cochi(c, T, "triste", "L13"); c = view(c, 540, 820, 1.4 + .06 * u_(T, t0, 1.2))
    return rotulo_r(c, "TODO, MAMI", T, WW("L13", "todo", 1) - .05, ROSA_D, CREMA, y=420, sz=120)
# ---- L14 · son sus monedas para la bici; y te mira, esperando
@esc(S("L14") - .12)
def bici14(T, t0):
    c = casa_bg(T, 26); cochinito(c, 360, 1240, 1.0, T, monedas=0); bici(c, 680, 760, .9); d = ImageDraw.Draw(c)
    for i, (x, y, r) in enumerate(((470, 1010, 22), (520, 940, 30))): d.ellipse((x - r, y - r, x + r, y + r), fill=CREMA, outline=OL, width=5)
    c = view(c, 540, 1000, 1.04 + .04 * u_(T, t0, 1.6)); return rotulo_r(c, "PARA SU BICI", T, WW("L14", "bici") - .1, ROJO_N, CREMA, y=420, sz=110)
@esc(WW("L14", "y") - .12)
def espera14(T, t0):
    c = casa_bg(T, 24); _con_cochi(c, T, "timido"); c = view(c, 540, 760, 1.5 + .12 * ease(u_(T, t0, 2.4))); return c
# ---- L15 · el dilema (pantalla partida, + / –), corte seco al final
T_Q = S("L15") - .12; T_O = WW("L15", "o") - .12
def _mitad(img, x0):
    m = img.crop((x0, 0, x0 + W // 2, H)); return m
@esc(T_Q)
def dilema15(T, t0):
    izq = casa_bg(T); _con_cochi(izq, T, "triste", s=1.0, sacude=.3)
    der = casa_bg(T, 24); d = ImageDraw.Draw(der); d.rounded_rectangle((300, 1230, 780, 1290), 16, fill=(110, 76, 50)); cochinito(der, 540, 1110, 1.15, T)   # en su repisa
    zi = 1.0 + .07 * ease(u_(T, t0, 4.4)); zd = 1.0 + .07 * ease(u_(T, T_O, 2.4))
    c = Image.new("RGBA", (W, H), (0, 0, 0, 255)); c.alpha_composite(view(izq, 540, 830 - 20 * (zi - 1) / .07, zi).crop((270, 0, 810, H)), (0, 0)); c.alpha_composite(view(der, 540, 1000, zd).crop((270, 0, 810, H)), (W // 2, 0))
    d = ImageDraw.Draw(c); d.line((W // 2, 0, W // 2, H), fill=CREMA, width=10)
    rotulo(c, "¿QUÉ HARÍAS TÚ?", 548, 300, 92, ORO, OL, -2, k=pop(T, t0 + .05, .22))
    for x, letra, l1, l2, t, pro, con, col in ((270, "A", "QUE OFREZCA", "SU ALCANCÍA", t0 + .1, "Lucha por Rex", "Sin su bici", ROJO_N),
                                             (810, "B", "QUE GUARDE", "SU DINERO", T_O, "Cuida su ahorro", "¿Y si no vuelve?", VERDE_N)):
        k = pop(T, t, .25)
        if k <= 0: continue
        d.rounded_rectangle((x - 230 * k, 440 - 20 * k, x + 230 * k, 640 * k + 440 * (1 - k)), 26, fill=CREMA + (255,), outline=OL + (255,), width=6)
        d.ellipse((x - 58 * k, 400 - 58 * k, x + 58 * k, 400 + 58 * k), fill=col, outline=CREMA, width=7); d.text((x, 398), letra, font=font(F_ANTON, int(80 * k)), fill=CREMA, anchor="mm")
        for j, ln in enumerate((l1, l2)): d.text((x, 524 + j * 62), ln, font=font(F_BAL, int(56 * k)), fill=OL, anchor="mm")
        pc_big(c, x, 1420, pro, con, pop(T, t + .3, .2), pop(T, t + .5, .2))
    return c

T_FINAL = 1e9
CH[:] = [ch for ch in CH if ch[4] != "L15"]      # el dilema va escrito en las tarjetas, sin subtítulo encima

# subtítulos: altura por escena para no tapar el cartel, el dibujo ni la boca
CAPY = {"gancho1": 1140, "miras5": 1140, "listo11": 1075, "primer1": 1250, "busca2": 1045, "huelan10": 1045, "suena8": 1250, "solito1": 1110, "borra7": 1169, "volteada5": 1175, "dos5": 1169, "arriba7": 1191, "abajo7": 1147, "sss8": 1185}
CUR_SC = [None]
