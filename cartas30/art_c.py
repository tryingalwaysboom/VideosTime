"""Arte de «Cartas para papá»: cocina de noche, Lucía, mano de Marta, papel con la P, teléfono, foto de papá."""
import math, random, inspect
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter
import art as A
from art import font, F_ANTON, F_AND, F_BAL, W, H, ss, down, _ov, _grad, _limb, SKIN, SKIN_S, SKIN_H, BR, OUT, AMAR, ROJO
CRE = (252, 244, 226)

# ------------------------------------------------------------------ Lucía (busto 800x940)
HAIR = (54, 34, 30); HAIR2 = (84, 54, 44); VEST = (250, 190, 64); VEST2 = (222, 150, 40); LAZO = (226, 70, 90)
def lucia(expr="neutral", mo=0): return _lucia(expr, mo)
@lru_cache(64)
def _lucia(expr, mo):
    K = 2; Wd, Hd = 800, 940; im = ss(Wd, Hd, K); d = ImageDraw.Draw(im); k = lambda *v: tuple(int(x * K) for x in v)
    R = 226; cx, cy = 400, 410
    # coletas detrás
    for sx in (-1, 1):
        d.ellipse(k(cx + sx * (R + 36) - 70, cy + 40, cx + sx * (R + 36) + 70, cy + 330), fill=HAIR + (255,)); d.ellipse(k(cx + sx * (R + 36) - 40, cy + 60, cx + sx * (R + 36) + 20, cy + 250), fill=HAIR2 + (255,))
    d.rounded_rectangle(k(90, 740, 710, 1100), 150 * K, fill=VEST + (255,))
    d.polygon([k(300, 740)[:2], k(500, 740)[:2], k(400, 860)[:2]], fill=(255, 250, 240, 255)); d.rectangle(k(342, 600, 458, 745), fill=SKIN_S + (255,)); d.pieslice(k(300, 690, 500, 800), 0, 180, fill=SKIN_S + (255,))
    d.polygon([k(290, 730)[:2], k(400, 880)[:2], k(330, 760)[:2]], fill=(255, 250, 240, 255)); d.polygon([k(510, 730)[:2], k(400, 880)[:2], k(470, 760)[:2]], fill=(255, 250, 240, 255))
    d.ellipse(k(374, 840, 426, 892), fill=LAZO + (255,))
    for sx in (-1, 1): d.ellipse(k(cx + sx * R - 36, cy - 4, cx + sx * R + 36, cy + 78), fill=SKIN + (255,))
    d.ellipse(k(cx - R, cy - R + 24, cx + R, cy + R + 36), fill=SKIN + (255,))
    im = _ov(im, lambda o: o.ellipse(k(cx - R + 14, cy - R + 40, cx + R - 14, cy + R + 36), fill=SKIN_H + (70,))); d = ImageDraw.Draw(im)
    top = cy - R + 24
    d.pieslice(k(cx - R - 8, top - 30, cx + R + 8, cy + 70), 180, 360, fill=HAIR + (255,))
    d.polygon([k(cx - R - 4, cy + 20)[:2], k(cx - R + 6, top + 60)[:2], k(cx - R + 60, cy + 70)[:2]], fill=HAIR + (255,)); d.polygon([k(cx + R + 4, cy + 20)[:2], k(cx + R - 6, top + 60)[:2], k(cx + R - 60, cy + 70)[:2]], fill=HAIR + (255,))
    for i, x0 in enumerate((-150, -90, -30, 30, 90, 150)):   # flequillo
        d.ellipse(k(cx + x0 - 46, top - 8, cx + x0 + 46, top + 96 + 10 * (i % 2)), fill=HAIR + (255,))
    d.arc(k(cx - 120, top - 4, cx + 40, top + 80), 200, 330, fill=HAIR2 + (255,), width=8 * K)
    for sx in (-1, 1):   # lazos
        bx, by = cx + sx * (R + 6), cy + 52
        d.polygon([k(bx, by)[:2], k(bx + sx * 62, by - 38)[:2], k(bx + sx * 62, by + 38)[:2]], fill=LAZO + (255,)); d.polygon([k(bx, by)[:2], k(bx - sx * 6, by - 40)[:2], k(bx - sx * 6, by + 40)[:2]], fill=(240, 100, 120, 255)); d.ellipse(k(bx - 14, by - 14, bx + 14, by + 14), fill=(200, 50, 76, 255))
    cheek = (246, 140, 130, 150)
    im = _ov(im, lambda o: (o.ellipse(k(cx - 196, cy + 112, cx - 104, cy + 168), fill=cheek), o.ellipse(k(cx + 104, cy + 112, cx + 196, cy + 168), fill=cheek))); d = ImageDraw.Draw(im)
    ey = cy + 62; ex = 100
    brow = {"angry": (14, 0), "shout": (10, -8), "sad": (-16, 6), "hope": (-12, 0), "neutral": (0, 0), "smile": (0, -6), "focus": (8, 6), "laugh": (-4, -10), "sneak": (-8, 4), "wow": (-6, -16)}[expr]
    for sx in (-1, 1):
        bx = cx + sx * ex; a, lift = brow; y0 = ey - 74 - lift; yin = y0 + a; yout = y0 - a; xin, xout = bx - sx * 38, bx + sx * 52
        d.line(k(xin, yin, xout, yout), fill=BR + (255,), width=14 * K)
        if expr in ("smile", "laugh"): d.arc(k(bx - 44, ey - 36, bx + 44, ey + 34), 200, 340, fill=(60, 40, 36, 255), width=13 * K)
        else:
            sz = .85 if expr == "angry" else (1.12 if expr == "wow" else 1.0)
            d.ellipse(k(bx - 42, ey - 48 * sz, bx + 42, ey + 46 * sz), fill=(255, 255, 255, 255))
            ox = -sx * 8 if expr in ("hope", "sneak") else 0; oy = 10 if expr in ("sad", "sneak") else (-4 if expr == "hope" else 2)
            d.ellipse(k(bx - 28 + ox, ey - 30 + oy, bx + 28 + ox, ey + 32 + oy), fill=(70, 44, 30, 255)); d.ellipse(k(bx - 14 + ox, ey - 15 + oy, bx + 14 + ox, ey + 17 + oy), fill=(20, 12, 10, 255))
            d.ellipse(k(bx - 16 + ox, ey - 26 + oy, bx - 3 + ox, ey - 13 + oy), fill=(255, 255, 255, 255))
            if expr == "sad": d.ellipse(k(bx - 12, ey + 48, bx + 8, ey + 86), fill=(150, 205, 250, 230))
    d.arc(k(cx - 18, cy + 112, cx + 22, cy + 152), 20, 160, fill=OUT + (255,), width=6 * K)
    my = cy + 192; lip = (170, 60, 70, 255)
    if mo == 0:
        if expr in ("smile", "laugh", "hope", "wow"): d.arc(k(cx - 56, my - 40, cx + 56, my + 30), 20, 160, fill=lip, width=9 * K)
        elif expr in ("sad", "sneak"): d.arc(k(cx - 42, my - 2, cx + 42, my + 54), 200, 340, fill=lip, width=9 * K)
        else: d.line(k(cx - 34, my, cx + 34, my), fill=lip, width=9 * K)
    else:
        w = 50 if mo == 1 else 64; h = 24 if mo == 1 else 58
        d.ellipse(k(cx - w, my - 14, cx + w, my - 14 + h * 1.1), fill=(112, 26, 40, 255)); d.ellipse(k(cx - w * .55, my - 14 + h * .5, cx + w * .55, my - 14 + h * 1.05), fill=(235, 110, 120, 255))
        if mo == 2: d.rectangle(k(cx - w * .6, my - 12, cx + w * .6, my + 6), fill=(255, 255, 255, 255))
    return down(im)

# ------------------------------------------------------------------ mano de Marta (reutiliza el dibujo de la mano de doña Rosa, joven, con lápiz)
def _marta_src():
    s = inspect.getsource(A.mano_rosa.__wrapped__)
    s = s.replace("def mano_rosa(tool=\"tiza\"):", "def _m(tool=\"tiza\"):").replace("(160, 112, 152, 255)", "(88, 120, 150, 255)").replace("(140, 96, 134, 255)", "(70, 98, 128, 255)")
    s = s.replace("(250, 250, 246, 255)", "(246, 196, 60, 255)").replace("(226, 226, 220, 255)", "(60, 52, 50, 255)").replace("(255, 255, 255, 255))", "(255, 226, 120, 255))")
    s = s.replace("d.ellipse((322 * K, 395 * K, 342 * K, 415 * K), fill=(255, 214, 90, 255))   # anillo", "pass")
    s = s.replace("@lru_cache(4)\n", "")
    return s
_ns = dict(vars(A)); exec(_marta_src(), _ns)
@lru_cache(2)
def mano_marta(): return _ns["_m"]("tiza")

# ------------------------------------------------------------------ foto de papá, calendario, nevera, ventana
def papa_foto(w=360, h=440):
    K = 2; im = ss(w, h, K); d = ImageDraw.Draw(im); k = lambda *v: tuple(int(x * K) for x in v)
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle(k(8, 12, w - 2, h - 2), 10 * K, fill=100); im.paste((30, 20, 10, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(7)))
    d.rounded_rectangle(k(2, 2, w - 10, h - 10), 8 * K, fill=(255, 252, 244, 255)); d.rectangle(k(20, 20, w - 28, h - 70), fill=(126, 184, 222, 255))
    d.rectangle(k(20, 20, w - 28, 160), fill=(150, 200, 232, 255)); d.rectangle(k(20, 250, w - 28, h - 70), fill=(150, 118, 84, 255))
    cx = (w - 8) / 2
    d.rounded_rectangle(k(cx - 96, 290, cx + 96, h - 70), 40 * K, fill=(236, 120, 40, 255))
    d.ellipse(k(cx - 66, 130, cx + 66, 290), fill=SKIN + (255,)); d.pieslice(k(cx - 76, 96, cx + 76, 250), 180, 360, fill=(250, 206, 50, 255)); d.rounded_rectangle(k(cx - 90, 170, cx + 90, 192), 8 * K, fill=(250, 206, 50, 255))
    for sx in (-1, 1): d.ellipse(k(cx + sx * 26 - 7, 212, cx + sx * 26 + 7, 228), fill=(40, 26, 22, 255))
    d.arc(k(cx - 34, 226, cx + 34, 272), 20, 160, fill=(150, 56, 60, 255), width=6 * K)
    d.text(k((w - 8) / 2, h - 36), "PAPÁ", font=font(F_AND, 40 * K), fill=(120, 84, 64, 255), anchor="mm")
    return down(im)
def calendario(w=380, h=470, circ=1.0):
    K = 2; im = ss(w, h, K); d = ImageDraw.Draw(im); k = lambda *v: tuple(int(x * K) for x in v)
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle(k(8, 12, w - 2, h - 2), 10 * K, fill=100); im.paste((30, 20, 10, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(7)))
    d.rounded_rectangle(k(2, 2, w - 10, h - 10), 10 * K, fill=(255, 252, 244, 255)); d.rounded_rectangle(k(2, 2, w - 10, 96), 10 * K, fill=(200, 64, 60, 255)); d.rectangle(k(2, 60, w - 10, 96), fill=(200, 64, 60, 255))
    d.text(k((w - 8) / 2, 52), "DICIEMBRE", font=font(F_ANTON, 44 * K), fill=(255, 255, 255, 255), anchor="mm")
    for r in range(5):
        for c in range(7):
            n = r * 7 + c - 1
            if 1 <= n <= 31:
                x = 26 + c * 48; y = 140 + r * 64; d.text(k(x + 16, y), str(n), font=font(F_AND, 26 * K), fill=(120, 100, 96, 255), anchor="mm")
    if circ > 0:
        x, y = 26 + 1 * 48 + 16, 140 + 2 * 64; r = 30 * circ
        d.ellipse(k(x - r, y - r * .9, x + r, y + r * .9), outline=(214, 54, 66, 255), width=6 * K)
    d.text(k((w - 8) / 2, h - 46), "¡CUMPLE DE PAPÁ!", font=font(F_AND, 30 * K), fill=(214, 54, 66, 255), anchor="mm")
    return down(im)
@lru_cache(2)
def cocina():
    im = _grad(W, H, (40, 56, 84), (66, 74, 98)).convert("RGBA"); d = ImageDraw.Draw(im); r = random.Random(7)
    d.rectangle((0, 300, W, 1180), fill=(70, 88, 112, 255))      # pared azul grisácea
    for x in range(0, W, 90): d.line((x, 300, x, 1180), fill=(64, 82, 106, 255), width=3)
    # ventana nocturna
    d.rounded_rectangle((50, 430, 330, 830), 18, fill=(214, 196, 168, 255)); d.rectangle((70, 450, 310, 810), fill=(18, 26, 58, 255)); d.line((190, 450, 190, 810), fill=(214, 196, 168, 255), width=12); d.line((70, 630, 310, 630), fill=(214, 196, 168, 255), width=12)
    for i in range(14): x, y = r.randint(80, 300), r.randint(460, 800); d.ellipse((x, y, x + 5, y + 5), fill=(255, 250, 220, 255))
    d.ellipse((230, 480, 290, 540), fill=(255, 244, 196, 255)); d.ellipse((244, 476, 298, 530), fill=(18, 26, 58, 255))
    # nevera
    d.rounded_rectangle((640, 340, 1040, 1180), 26, fill=(232, 232, 226, 255)); d.rounded_rectangle((640, 340, 1040, 360), 12, fill=(250, 250, 246, 255)); d.line((640, 700, 1040, 700), fill=(190, 190, 184, 255), width=8)
    d.rounded_rectangle((666, 520, 684, 660), 8, fill=(170, 170, 176, 255)); d.rounded_rectangle((666, 740, 684, 900), 8, fill=(170, 170, 176, 255))
    im.alpha_composite(papa_foto(), (690, 430)); 
    for (x, y, c) in ((700, 440, ROJO), (1000, 452, (70, 130, 200)), (1000, 800, AMAR)): d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=c + (255,))
    cal = calendario().resize((260, 322), Image.LANCZOS); im.alpha_composite(cal, (356, 470))
    # suelo y mesa
    d.rectangle((0, 1180, W, H), fill=(96, 72, 64, 255))
    for y in range(1180, H, 120): d.line((0, y, W, y), fill=(80, 58, 50, 255), width=4)
    # mesa con mantel de cuadros
    d.rectangle((0, 1250, W, H), fill=(235, 232, 226, 255))
    for yy in range(1250, H, 80):
        for xx in range(-40, W + 80, 80):
            if ((xx // 80) + (yy // 80)) % 2 == 0: d.rectangle((xx, yy, xx + 80, yy + 80), fill=(206, 70, 64, 255))
    d.rectangle((0, 1250, W, 1276), fill=(180, 52, 50, 255))
    # lámpara colgante y luz cálida
    d.line((540, 0, 540, 250), fill=(30, 24, 20, 255), width=6); d.polygon([(450, 330), (630, 330), (590, 250), (490, 250)], fill=(236, 170, 70, 255)); d.ellipse((500, 316, 580, 350), fill=(255, 244, 190, 255))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow); gd.ellipse((-200, 220, 1280, 1700), fill=(255, 200, 110, 70)); glow = glow.filter(ImageFilter.GaussianBlur(120)); im.alpha_composite(glow)
    vg = Image.new("L", (W, H), 0); ImageDraw.Draw(vg).ellipse((-260, 100, 1340, 1800), fill=255); vg = vg.filter(ImageFilter.GaussianBlur(160)); dark = Image.new("RGBA", (W, H), (10, 12, 30, 150)); dark.putalpha(Image.eval(vg, lambda v: 150 - v * 150 // 255)); im.alpha_composite(dark)
    return im
def cocina_blur(): return cocina().filter(ImageFilter.GaussianBlur(8))

# ------------------------------------------------------------------ mesa de cuadros (planos cerrados) y hoja con la letra
@lru_cache(2)
def mesa():
    im = Image.new("RGBA", (W, H), (235, 232, 226, 255)); d = ImageDraw.Draw(im)
    for yy in range(-40, H, 110):
        for xx in range(-40, W + 110, 110):
            if ((xx // 110) + (yy // 110)) % 2 == 0: d.rectangle((xx, yy, xx + 110, yy + 110), fill=(206, 70, 64, 255))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((-100, 300, 1180, 1620), fill=(255, 214, 140, 80)); im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(100)))
    vg = Image.new("L", (W, H), 0); ImageDraw.Draw(vg).ellipse((-200, 200, 1280, 1720), fill=255); vg = vg.filter(ImageFilter.GaussianBlur(150)); dark = Image.new("RGBA", (W, H), (20, 14, 30, 170)); dark.putalpha(Image.eval(vg, lambda v: 170 - v * 170 // 255)); im.alpha_composite(dark)
    return im
@lru_cache(2)
def hoja():
    w, h = 800, 1060; K = 1; im = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0)); sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rectangle((34, 40, w + 34, h + 40), fill=130); im.paste((20, 10, 10, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im); d.rectangle((20, 20, w + 20, h + 20), fill=(254, 252, 244, 255))
    for y in range(120, h, 70): d.line((20, y + 20, w + 20, y + 20), fill=(172, 198, 226, 255), width=3)
    d.line((120, 20, 120, h + 20), fill=(232, 130, 130, 255), width=3)
    return im
GR = (66, 66, 80, 255)
def trazo(d, pts, prog=1.0, w=16, col=GR, ox=0, oy=0):
    """Polilínea a lápiz hasta el progreso prog (0..1) sobre la longitud total."""
    L = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; tot = sum(L); lim = tot * prog; acc = 0; out = [pts[0]]
    for a, b, l in zip(pts, pts[1:], L):
        if acc + l <= lim: out.append(b); acc += l
        else:
            u = (lim - acc) / l if l else 0; out.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)); break
    q = [(x + ox, y + oy) for x, y in out]
    for a, b in zip(q, q[1:]): d.line((a, b), fill=col, width=w)
    for p in q: d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=col)
    return q[-1]
def letra_p(d, x, y, h, flip=False, palo=1.0, bandera=1.0, w=20, col=GR, tem=0.0, ox=0, oy=0):
    """P de verdad: palo + panza redonda arriba (bandera). flip = panza hacia la izquierda. Devuelve la punta del lápiz."""
    s = -1 if flip else 1; rnd = random.Random(int(x + y)); j = lambda: rnd.uniform(-tem, tem) * h * .03
    ry = h * .27; rx = h * .30; cy = y + ry
    stick = [(x + j(), y + j()), (x + j(), y + h * .5), (x + j(), y + h + j())]
    bowl = [(x, y)] + [(x + s * (rx * math.cos(math.radians(a)) + 0), cy + ry * math.sin(math.radians(a)) + j()) for a in range(-90, 91, 10)] + [(x, y + 2 * ry)]
    bowl = [(x + s * abs(px - x) if False else px, py) for px, py in bowl]
    tip = None
    if palo > 0: tip = trazo(d, stick, palo, w, col, ox, oy)
    if bandera > 0: tip = trazo(d, bowl, bandera, w, col, ox, oy)
    return tip
def bola_papel(seed, r=90):
    rnd = random.Random(seed); im = Image.new("RGBA", (r * 3, r * 3), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = r * 1.5
    pts = [(c + math.cos(a) * r * rnd.uniform(.78, 1.05), c + math.sin(a) * r * rnd.uniform(.78, 1.05)) for a in [i * math.pi / 8 for i in range(16)]]
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).polygon([(x + 8, y + 12) for x, y in pts], fill=110); im.paste((20, 10, 10, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(6)))
    d.polygon(pts, fill=(246, 244, 236, 255))
    for i in range(9):
        a = rnd.uniform(0, 6.28); b = a + rnd.uniform(1, 2.2); d.line((c + math.cos(a) * r * .85, c + math.sin(a) * r * .85, c + math.cos(b) * r * .6, c + math.sin(b) * r * .6), fill=(200, 196, 186, 255), width=4)
    for i in range(5): d.polygon([(c + rnd.uniform(-r * .5, r * .2), c + rnd.uniform(-r * .6, r * .1)) for _ in range(3)], fill=(255, 255, 252, 160))
    d.line((c - r * .3, c - r * .1, c + r * .3, c + r * .15), fill=(170, 170, 190, 255), width=5)
    return im
def lapiz_suelto(w=420):
    K = 2; im = ss(w, 50, K); d = ImageDraw.Draw(im)
    d.rectangle((0, 8 * K, (w - 60) * K, 42 * K), fill=(246, 196, 60, 255)); d.polygon([((w - 60) * K, 8 * K), (w * K, 25 * K), ((w - 60) * K, 42 * K)], fill=(236, 206, 160, 255)); d.polygon([((w - 14) * K, 20 * K), (w * K, 25 * K), ((w - 14) * K, 30 * K)], fill=(60, 52, 50, 255))
    d.rectangle((0, 8 * K, 40 * K, 42 * K), fill=(236, 120, 130, 255)); d.rectangle((40 * K, 8 * K, 56 * K, 42 * K), fill=(190, 190, 196, 255)); d.rectangle((56 * K, 8 * K, (w - 60) * K, 18 * K), fill=(255, 226, 120, 255))
    return down(im)

# ------------------------------------------------------------------ teléfono
def telefono(estado="9dias", lit=1.0, w=520, h=1000):
    K = 2; im = ss(w, h, K); d = ImageDraw.Draw(im); k = lambda *v: tuple(int(x * K) for x in v)
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle(k(14, 20, w - 4, h - 4), 60 * K, fill=130); im.paste((10, 6, 6, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(14)))
    d.rounded_rectangle(k(4, 4, w - 20, h - 20), 60 * K, fill=(30, 30, 36, 255)); on = lit > 0
    scr = (34, 40, 66, 255) if on else (14, 14, 18, 255); d.rounded_rectangle(k(20, 20, w - 36, h - 36), 46 * K, fill=scr)
    if on:
        cx = (w - 16) / 2; d.text(k(cx, 120), "21:47", font=font(F_AND, 84 * K), fill=(255, 255, 255, 255), anchor="mm"); d.text(k(cx, 190), "lunes, 7 de diciembre", font=font(F_AND, 26 * K), fill=(190, 200, 230, 255), anchor="mm")
        d.rounded_rectangle(k(46, 270, w - 62, 700), 34 * K, fill=(56, 64, 98, 255))
        d.ellipse(k(76, 300, 156, 380), fill=(236, 150, 60, 255)); d.text(k(116, 342), "P", font=font(F_ANTON, 50 * K), fill=(255, 255, 255, 255), anchor="mm")
        d.text(k(176, 322), "Papá", font=font(F_AND, 40 * K), fill=(255, 255, 255, 255), anchor="lm"); d.text(k(176, 366), "Última llamada", font=font(F_AND, 26 * K), fill=(170, 182, 220, 255), anchor="lm")
        if estado == "9dias":
            d.text(k(cx, 520), "9", font=font(F_ANTON, 250 * K), fill=(255, 96, 90, 255), anchor="mm"); d.text(k(cx, 650), "DÍAS SIN LLAMAR", font=font(F_ANTON, 40 * K), fill=(255, 255, 255, 255), anchor="mm")
        else:
            d.text(k(cx, 520), "0", font=font(F_ANTON, 250 * K), fill=(255, 220, 120, 255), anchor="mm"); d.text(k(cx, 650), "LLAMADAS NUEVAS", font=font(F_ANTON, 38 * K), fill=(255, 255, 255, 255), anchor="mm")
        d.rounded_rectangle(k(160, h - 110, w - 176, h - 98), 6 * K, fill=(220, 224, 240, 255))
    return down(im)

# ------------------------------------------------------------------ pinza de sello y sobre (HUD)
def sello(ch, s=1.0, w=96):
    K = 2; im = ss(w, w + 8, K); d = ImageDraw.Draw(im)
    for i in range(11):
        for j in range(11):
            pass
    d.rectangle((4 * K, 4 * K, (w - 4) * K, (w + 4) * K), fill=(255, 250, 236, 255))
    for t in range(0, w, 12): d.ellipse(((t) * K, -4 * K, (t + 10) * K, 6 * K), fill=(0, 0, 0, 0))
    d.rectangle((14 * K, 14 * K, (w - 14) * K, (w - 6) * K), fill=A.COLS.get(ch, (206, 62, 58)) + (255,)) if False else d.rectangle((14 * K, 14 * K, (w - 14) * K, (w - 6) * K), fill=(214, 74, 66, 255))
    d.text(((w / 2) * K, (w / 2 + 4) * K), ch, font=font(F_BAL, 64 * K), fill=(255, 250, 238, 255), anchor="mm")
    return down(im)

# ------------------------------------------------------------------ mensaje en el móvil, Don Tito, sobre, porche
def msg_movil(w=560, h=1040):
    K = 2; im = ss(w, h, K); d = ImageDraw.Draw(im); k = lambda *v: tuple(int(x * K) for x in v)
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle(k(14, 20, w - 4, h - 4), 64 * K, fill=130); im.paste((10, 6, 6, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(14)))
    d.rounded_rectangle(k(4, 4, w - 20, h - 20), 64 * K, fill=(30, 30, 36, 255)); d.rounded_rectangle(k(20, 20, w - 36, h - 36), 50 * K, fill=(30, 36, 62, 255))
    cx = (w - 16) / 2; d.text(k(cx, 110), "23:12", font=font(F_AND, 80 * K), fill=(255, 255, 255, 255), anchor="mm")
    d.rounded_rectangle(k(40, 230, w - 56, 760), 36 * K, fill=(255, 255, 255, 245))
    d.ellipse(k(66, 258, 146, 338), fill=(236, 150, 60, 255)); d.text(k(106, 298), "E", font=font(F_ANTON, 52 * K), fill=(255, 255, 255, 255), anchor="mm")
    d.text(k(166, 280), "Esposo", font=font(F_AND, 40 * K), fill=(30, 30, 40, 255), anchor="lm"); d.text(k(166, 326), "ahora", font=font(F_AND, 26 * K), fill=(120, 120, 130, 255), anchor="lm")
    for i, t in enumerate(("No le digas nada", "a Lucía.", "Todavía no.")): d.text(k(66, 430 + i * 92), t, font=font(F_ANTON, 70 * K), fill=(30, 30, 40, 255) if i < 2 else (214, 54, 66, 255), anchor="lm")
    d.ellipse(k(w - 120, 250, w - 76, 294), fill=(236, 70, 70, 255)); d.text(k(w - 98, 272), "1", font=font(F_AND, 30 * K), fill=(255, 255, 255, 255), anchor="mm")
    d.rounded_rectangle(k(160, h - 110, w - 176, h - 98), 6 * K, fill=(220, 224, 240, 255))
    return down(im)
@lru_cache(2)
def tito(mo=0):
    K = 2; Wd, Hd = 800, 940; im = ss(Wd, Hd, K); d = ImageDraw.Draw(im); k = lambda *v: tuple(int(x * K) for x in v)
    cx, cy, R = 400, 410, 220; UNI = (66, 112, 176); AM = (250, 206, 60)
    d.rounded_rectangle(k(70, 740, 730, 1100), 150 * K, fill=UNI + (255,)); d.polygon([k(300, 740)[:2], k(500, 740)[:2], k(400, 860)[:2]], fill=(240, 240, 246, 255)); d.rectangle(k(342, 600, 458, 745), fill=SKIN_S + (255,))
    d.rectangle(k(560, 820, 700, 880), fill=AM + (255,)); d.ellipse(k(cx - R, cy - R + 24, cx + R, cy + R + 36), fill=(214, 160, 120, 255))
    for sx in (-1, 1): d.ellipse(k(cx + sx * R - 34, cy - 4, cx + sx * R + 34, cy + 74), fill=(214, 160, 120, 255))
    d.pieslice(k(cx - R - 10, cy - R - 40, cx + R + 10, cy + 40), 180, 360, fill=UNI + (255,)); d.rounded_rectangle(k(cx - R - 40, cy - 40, cx + R + 40, cy - 6), 14 * K, fill=(46, 84, 140, 255)); d.ellipse(k(cx - 34, cy - R + 20, cx + 34, cy - R + 88), fill=AM + (255,))
    ey = cy + 60
    for sx in (-1, 1):
        bx = cx + sx * 96; d.ellipse(k(bx - 36, ey - 40, bx + 36, ey + 40), fill=(255, 255, 255, 255)); d.ellipse(k(bx - 20, ey - 22, bx + 20, ey + 22), fill=(60, 40, 30, 255)); d.ellipse(k(bx - 8, ey - 10, bx + 8, ey + 10), fill=(15, 10, 8, 255))
        d.line(k(bx - sx * 30, ey - 64, bx + sx * 44, ey - 70), fill=(70, 50, 40, 255), width=14 * K)
    d.ellipse(k(cx - 20, cy + 90, cx + 20, cy + 130), fill=(196, 140, 104, 255))
    d.polygon([k(cx - 110, cy + 150)[:2], k(cx, cy + 128)[:2], k(cx + 110, cy + 150)[:2], k(cx + 80, cy + 188)[:2], k(cx - 80, cy + 188)[:2]], fill=(70, 50, 40, 255))
    my = cy + 214
    if mo == 0: d.arc(k(cx - 50, my - 30, cx + 50, my + 24), 20, 160, fill=(150, 56, 60, 255), width=8 * K)
    else: d.ellipse(k(cx - 40, my - 12, cx + 40, my + 44), fill=(112, 26, 40, 255))
    return down(im)
def sobre(w=860, h=560, abierto=0.0):
    K = 2; im = ss(w, h, K); d = ImageDraw.Draw(im); k = lambda *v: tuple(int(x * K) for x in v)
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle(k(14, 20, w - 4, h - 4), 14 * K, fill=120); im.paste((20, 10, 10, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(12)))
    d.rounded_rectangle(k(4, 4, w - 16, h - 16), 14 * K, fill=(250, 238, 206, 255), outline=(214, 190, 140, 255), width=5 * K)
    d.polygon([k(8, 8)[:2], k((w - 12) / 2, 280)[:2], k(w - 20, 8)[:2]], fill=(240, 222, 182, 255)); d.line([k(8, 8)[:2], k((w - 12) / 2, 280)[:2], k(w - 20, 8)[:2]], fill=(214, 190, 140, 255), width=5 * K)
    d.ellipse(k((w - 12) / 2 - 36, 250, (w - 12) / 2 + 36, 322), fill=(206, 62, 58, 255)); d.text(k((w - 12) / 2, 286), "♥", font=font(F_AND, 44 * K), fill=(255, 220, 220, 255), anchor="mm") if False else None
    d.text(k((w - 12) / 2, 400), "PARA LUCÍA", font=font(F_ANTON, 88 * K), fill=(60, 50, 80, 255), anchor="mm"); d.text(k((w - 12) / 2, 484), "de papá", font=font(F_AND, 52 * K), fill=(140, 90, 70, 255), anchor="mm")
    for x in range(w - 250, w - 70, 12): pass
    d.rectangle(k(w - 210, 40, w - 70, 150), fill=(255, 250, 238, 255), outline=(206, 62, 58, 255), width=4 * K); d.text(k(w - 140, 96), "SELLO", font=font(F_AND, 30 * K), fill=(206, 62, 58, 255), anchor="mm")
    return down(im)
@lru_cache(2)
def porche():
    im = _grad(W, H, (36, 40, 72), (150, 96, 80)).convert("RGBA"); d = ImageDraw.Draw(im)
    d.rectangle((0, 360, W, 1560), fill=(110, 78, 62, 255))
    for x in range(0, W, 120): d.line((x, 360, x, 1560), fill=(98, 68, 54, 255), width=4)
    d.rounded_rectangle((140, 300, 940, 1500), 20, fill=(150, 100, 64, 255)); d.rounded_rectangle((180, 340, 900, 1460), 14, fill=(236, 190, 110, 255))   # puerta abierta con luz
    d.rectangle((0, 1500, W, H), fill=(88, 62, 56, 255)); d.rounded_rectangle((60, 1500, 1020, 1530), 6, fill=(60, 44, 40, 255))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((100, 360, 980, 1500), fill=(255, 200, 110, 90)); im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(80)))
    return im
