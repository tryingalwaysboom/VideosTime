"""Arte 100% nuevo de la serie alemana (Lena, Finn, Mama, Oma): personajes, mano, fondos y objetos dibujados en código con PIL."""
import os, math, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, "..", "mateo-pov", "fonts")
F_ANTON = os.path.join(FD, "Anton-Regular.ttf"); F_AND = os.path.join(FD, "Andika-Bold.ttf"); F_BAL = os.path.join(FD, "Baloo2-ExtraBold.ttf")
@lru_cache(None)
def font(p, s): return ImageFont.truetype(p, max(1, int(s)))
W, H = 1080, 1920
SK = {"lena": (252, 214, 186), "finn": (246, 204, 172), "mama": (240, 198, 166), "oma": (244, 208, 182)}
SKS = {"lena": (228, 170, 140), "finn": (222, 164, 128), "mama": (218, 160, 128), "oma": (222, 170, 144)}
OUT = (112, 66, 56); BR = (84, 52, 44)
GRUEN = (22, 96, 76); GOLD = (255, 208, 80); ROT = (200, 40, 52); WEISS = (255, 255, 255); NACHT = (24, 38, 84)
def ss(w, h, k=2): return Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
def down(im, k=2): return im.resize((im.width // k, im.height // k), Image.LANCZOS)
def stern(d, cx, cy, r, fill, n=5):
    pts = []
    for i in range(n * 2):
        a = -math.pi / 2 + i * math.pi / n; rr = r if i % 2 == 0 else r * .45; pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)

# ------------------------------------------------------------------ personajes (busto 800x940)
def bust(kind, expr="neutral", mo=0): return _bust(kind, expr, mo)
CFG = {   # kind: (R, ropa, ropa2, pelo, pelo2, iris)
    "lena": (228, (250, 188, 62), (216, 142, 40), (246, 204, 104), (255, 226, 148), (70, 140, 210)),
    "finn": (240, (70, 156, 108), (46, 118, 80), (206, 96, 42), (232, 134, 66), (92, 120, 60)),
    "mama": (214, (178, 54, 76), (140, 36, 58), (78, 48, 38), (104, 68, 52), (86, 56, 40)),
    "oma": (226, (160, 128, 196), (124, 96, 164), (216, 216, 226), (240, 240, 246), (96, 128, 160)),
}
@lru_cache(256)
def _bust(kind, expr, mo):
    K = 2; Wd, Hd = 800, 940; im = ss(Wd, Hd, K); d = ImageDraw.Draw(im); k = lambda *v: tuple(int(x * K) for x in v)
    R, cl, cl2, hair, hair2, iris = CFG[kind]; skin, skin_s = SK[kind], SKS[kind]; cx, cy = 400, 400
    # cuerpo + cuello
    d.rounded_rectangle(k(90, 740, 710, 1100), 150 * K, fill=cl + (255,))
    d.rectangle(k(342, 600, 458, 745), fill=skin_s + (255,))
    d.pieslice(k(300, 690, 500, 800), 0, 180, fill=skin_s + (255,))
    if kind == "lena": d.arc(k(290, 690, 510, 820), 0, 180, fill=(255, 255, 255, 255), width=18 * K)
    if kind == "finn":
        d.arc(k(290, 690, 510, 820), 0, 180, fill=cl2 + (255,), width=16 * K)
        for y in (860, 910): d.rectangle(k(120, y, 680, y + 18), fill=(250, 240, 200, 255))
    if kind == "mama":   # bufanda
        d.rounded_rectangle(k(250, 700, 550, 800), 50 * K, fill=(240, 220, 190, 255)); d.line(k(310, 710, 300, 790), fill=(210, 180, 150, 255), width=8 * K)
    if kind == "oma":
        d.arc(k(290, 690, 510, 820), 0, 180, fill=(255, 255, 255, 255), width=14 * K)
        for yy in (820, 860, 900): d.ellipse(k(380, yy, 404, yy + 24), fill=(255, 235, 150, 255))
    # pelo trasero
    if kind == "mama":
        for sx in (-1, 1): d.rounded_rectangle(k(cx + sx * (R - 20) - 70, cy - 80, cx + sx * (R - 20) + 70, cy + 430), 70 * K, fill=hair + (255,))
    if kind == "oma":
        d.ellipse(k(cx - 78, cy - R - 110, cx + 78, cy - R + 40), fill=hair + (255,), outline=(180, 180, 194, 255), width=5 * K)   # moño
    if kind == "lena":
        for sx in (-1, 1):
            px = cx + sx * 150; d.ellipse(k(px - 62, cy - R - 60, px + 62, cy - R + 64), fill=hair + (255,), outline=(214, 166, 70, 255), width=5 * K)
    # orejas
    for sx in (-1, 1): d.ellipse(k(cx + sx * R - 38, cy - 10, cx + sx * R + 38, cy + 76), fill=skin + (255,), outline=OUT + (255,), width=5 * K)
    if kind == "mama":
        for sx in (-1, 1): d.ellipse(k(cx + sx * (R + 6) - 12, cy + 80, cx + sx * (R + 6) + 12, cy + 108), fill=GOLD + (255,))
    # cabeza
    d.ellipse(k(cx - R, cy - R + 20, cx + R, cy + R + 36), fill=skin + (255,), outline=OUT + (255,), width=6 * K)
    top = cy - R + 20
    # pelo frontal
    if kind == "lena":
        d.pieslice(k(cx - R - 8, top - 18, cx + R + 8, cy + 120), 180, 360, fill=hair + (255,), outline=(214, 166, 70, 255), width=5 * K)
        for sx in (-1, 1): d.ellipse(k(cx + sx * 150 - 38, top - 24, cx + sx * 150 + 38, top + 24), fill=ROT + (255,))      # lazos
        stern(d, cx + 130, top + 70, 30, GOLD + (255,)); d.pieslice(k(cx - 180, top + 20, cx + 40, cy - 40), 180, 360, fill=hair2 + (255,))
    elif kind == "finn":
        d.pieslice(k(cx - R - 4, top - 14, cx + R + 4, cy + 70), 180, 360, fill=hair + (255,), outline=(150, 66, 28, 255), width=5 * K)
        for i, x0 in enumerate((-150, -70, 10, 90, 150)):
            d.polygon([k(cx + x0 - 34, top + 24)[:2], k(cx + x0 + 6 * (i - 2), top - 74 - 14 * (i % 2))[:2], k(cx + x0 + 38, top + 26)[:2]], fill=hair2 + (255,))
    elif kind == "mama":
        d.pieslice(k(cx - R - 10, top - 24, cx + R + 10, cy + 110), 180, 360, fill=hair + (255,), outline=(52, 30, 24, 255), width=5 * K)
        d.pieslice(k(cx - 40, top + 10, cx + 230, cy - 30), 180, 360, fill=hair2 + (255,))
    else:
        d.pieslice(k(cx - R - 6, top - 16, cx + R + 6, cy + 40), 180, 360, fill=hair + (255,), outline=(176, 176, 190, 255), width=5 * K)
        d.pieslice(k(cx - 130, top + 24, cx + 170, cy - 60), 180, 360, fill=hair2 + (255,))
    # mejillas
    cheek = (255, 150, 150, 170 if kind != "oma" else 210)
    d.ellipse(k(cx - 190, cy + 105, cx - 100, cy + 160), fill=cheek); d.ellipse(k(cx + 100, cy + 105, cx + 190, cy + 160), fill=cheek)
    if kind == "finn":
        for sx in (-1, 1):
            for dx, dy in ((0, 0), (36, 14), (-30, 22), (20, 40), (-8, -6)): d.ellipse(k(cx + sx * 140 + dx - 5, cy + 112 + dy, cx + sx * 140 + dx + 5, cy + 122 + dy), fill=(190, 100, 70, 255))
    # cejas y ojos
    ey = cy + 62; ex = 100
    brow = {"angry": (14, 0), "shout": (10, -8), "sad": (-16, 6), "hope": (-10, 0), "neutral": (0, 0), "smile": (0, -6), "focus": (8, 6), "laugh": (-4, -10), "sneak": (10, 0)}[expr]
    for sx in (-1, 1):
        bx = cx + sx * ex; a, lift = brow; y0 = ey - 74 - lift; yin = y0 + a; yout = y0 - a; xin, xout = bx - sx * 38, bx + sx * 52
        d.line(k(xin, yin, xout, yout), fill=(BR if kind != "oma" else (170, 170, 180)) + (255,), width=15 * K)
        if expr in ("smile", "laugh"): d.arc(k(bx - 44, ey - 36, bx + 44, ey + 34), 200, 340, fill=(60, 40, 40, 255), width=13 * K)
        elif expr == "focus": d.line(k(bx - 38, ey, bx + 38, ey + 2), fill=(60, 40, 40, 255), width=14 * K)
        else:
            sz = 1.0 if expr != "angry" else .85
            d.ellipse(k(bx - 40, ey - 46 * sz, bx + 40, ey + 44 * sz), fill=(255, 255, 255, 255), outline=(60, 40, 40, 255), width=4 * K)
            ox = -sx * 6 if expr == "hope" else (sx * 8 if expr == "sneak" else 0); oy = 8 if expr == "sad" else (-4 if expr == "hope" else 2)
            d.ellipse(k(bx - 26 + ox, ey - 28 + oy, bx + 26 + ox, ey + 30 + oy), fill=iris + (255,)); d.ellipse(k(bx - 13 + ox, ey - 14 + oy, bx + 13 + ox, ey + 16 + oy), fill=(22, 14, 12, 255))
            d.ellipse(k(bx - 15 + ox, ey - 24 + oy, bx - 3 + ox, ey - 12 + oy), fill=(255, 255, 255, 255))
            if expr == "sad": d.ellipse(k(bx - 12, ey + 46, bx + 8, ey + 84), fill=(150, 205, 250, 230))
            if kind == "mama": d.line(k(bx + sx * 36, ey - 42, bx + sx * 56, ey - 54), fill=(40, 28, 26, 255), width=6 * K)
    if kind == "oma":   # gafas redondas
        for sx in (-1, 1): d.ellipse(k(cx + sx * ex - 62, ey - 62, cx + sx * ex + 62, ey + 62), outline=(214, 170, 70, 255), width=8 * K)
        d.line(k(cx - 38, ey, cx + 38, ey), fill=(214, 170, 70, 255), width=8 * K)
    # nariz
    d.arc(k(cx - 18, cy + 110, cx + 22, cy + 150), 20, 160, fill=OUT + (255,), width=6 * K)
    # boca
    my = cy + 190; lip = (170, 44, 70, 255) if kind == "mama" else (150, 50, 60, 255)
    if mo == 0:
        if expr in ("smile", "laugh", "hope", "sneak"): d.arc(k(cx - 62, my - 40, cx + 62, my + 30), 20, 160, fill=lip, width=9 * K)
        elif expr == "sad": d.arc(k(cx - 50, my - 6, cx + 50, my + 56), 200, 340, fill=lip, width=9 * K)
        else: d.line(k(cx - 38, my, cx + 38, my), fill=lip, width=9 * K)
    else:
        w = 56 if mo == 1 else 70; h = 26 if mo == 1 else 64
        d.ellipse(k(cx - w, my - 14, cx + w, my - 14 + h * 1.1), fill=(112, 26, 40, 255), outline=(90, 20, 30, 255), width=5 * K)
        d.ellipse(k(cx - w * .55, my - 14 + h * .5, cx + w * .55, my - 14 + h * 1.05), fill=(235, 110, 120, 255))
        if mo == 2 and expr in ("shout", "laugh", "angry"): d.rectangle(k(cx - w * .7, my - 12, cx + w * .7, my + 6), fill=(255, 255, 255, 255))
    if expr == "focus": d.ellipse(k(cx + 8, my - 2, cx + 68, my + 50), fill=(235, 100, 115, 255), outline=lip, width=4 * K)
    return down(im)

# ------------------------------------------------------------------ mano de niña con lápiz (anatómica, sin contornos negros, 2 capas)
def _limb(d, pts, w, col, K):
    for a, b in zip(pts, pts[1:]): d.line([(a[0] * K, a[1] * K), (b[0] * K, b[1] * K)], fill=col, width=int(w * K))
    for p in pts: d.ellipse((p[0] * K - w * K / 2, p[1] * K - w * K / 2, p[0] * K + w * K / 2, p[1] * K + w * K / 2), fill=col)
@lru_cache(2)
def hand_write(tool=0):
    """(imagen, (tip_x, tip_y)): mano derecha de niña escribiendo; la punta del lápiz queda en tip. Muñeca abajo-derecha con manga amarilla."""
    K = 2; w, h = 560, 780; im = ss(w, h, K); d = ImageDraw.Draw(im); tip = (70, 50); dv = (.36, .93)
    sk, sh, hi = SK["lena"], (232, 176, 146), (255, 228, 204)
    P = lambda s, o=0: (tip[0] + dv[0] * s + o * dv[1], tip[1] + dv[1] * s - o * dv[0])
    # lápiz verde
    base = P(430)
    d.polygon([(P(0)[0] * K, P(0)[1] * K), (P(70, -17)[0] * K, P(70, -17)[1] * K), (P(70, 17)[0] * K, P(70, 17)[1] * K)], fill=(238, 206, 160, 255))
    d.polygon([(P(0)[0] * K, P(0)[1] * K), (P(24, -6)[0] * K, P(24, -6)[1] * K), (P(24, 6)[0] * K, P(24, 6)[1] * K)], fill=(50, 50, 56, 255))
    d.polygon([(P(70, -17)[0] * K, P(70, -17)[1] * K), (P(70, 17)[0] * K, P(70, 17)[1] * K), (P(430, 17)[0] * K, P(430, 17)[1] * K), (P(430, -17)[0] * K, P(430, -17)[1] * K)], fill=(44, 156, 96, 255))
    d.polygon([(P(70, -17)[0] * K, P(70, -17)[1] * K), (P(70, -5)[0] * K, P(70, -5)[1] * K), (P(430, -5)[0] * K, P(430, -5)[1] * K), (P(430, -17)[0] * K, P(430, -17)[1] * K)], fill=(88, 192, 134, 255))
    d.polygon([(P(430, -17)[0] * K, P(430, -17)[1] * K), (P(430, 17)[0] * K, P(430, 17)[1] * K), (P(470, 17)[0] * K, P(470, 17)[1] * K), (P(470, -17)[0] * K, P(470, -17)[1] * K)], fill=(240, 130, 150, 255))
    # manga + antebrazo (salen abajo-derecha)
    d.polygon([(380 * K, 600 * K), (560 * K, 520 * K), (560 * K, 780 * K), (330 * K, 780 * K)], fill=(250, 188, 62, 255))
    d.polygon([(380 * K, 600 * K), (560 * K, 520 * K), (560 * K, 560 * K), (390 * K, 640 * K)], fill=(255, 255, 255, 255))
    _limb(d, [(330, 560), (420, 660)], 130, sk + (255,), K)
    # dedos de apoyo (detrás): anular y meñique curvados bajo el lápiz
    for pts, wd in (([(330, 420), (290, 480), (232, 470)], 36), ([(360, 450), (330, 515), (278, 510)], 32)):
        _limb(d, pts, wd, sh + (255,), K)
    # medio: apoya el lápiz por debajo (el más largo)
    _limb(d, [(300, 390), (230, 330), (150, 300)], 40, sh + (255,), K)
    # palma: pentágono irregular con eminencia tenar
    d.polygon([(x * K, y * K) for x, y in [(250, 520), (400, 560), (410, 420), (340, 340), (270, 340), (225, 430)]], fill=sk + (255,))
    d.ellipse((235 * K, 440 * K, 330 * K, 560 * K), fill=hi + (160,))
    # pulgar: nace bajo cerca de la muñeca, ~40° hacia fuera, 2 falanges, punta en el lápiz
    _limb(d, [(250, 500), (170, 420), (112, 310)], 44, sh + (255,), K); _limb(d, [(250, 500), (170, 420), (112, 310)], 38, sk + (255,), K)
    # índice encima del lápiz
    _limb(d, [(310, 360), (260, 270), (170, 190)], 40, sh + (255,), K); _limb(d, [(310, 360), (260, 270), (170, 190)], 34, sk + (255,), K)
    for p in ((170, 190), (112, 310)): d.ellipse(((p[0] - 12) * K, (p[1] - 14) * K, (p[0] + 12) * K, (p[1] + 8) * K), fill=(255, 220, 206, 255))
    d.arc((240 * K, 305 * K, 300 * K, 340 * K), 200, 330, fill=sh + (255,), width=3 * K)
    return down(im), tip

# ------------------------------------------------------------------ fondos
def _grad(w, h, c0, c1):
    g = Image.linear_gradient("L").resize((w, h)); return Image.composite(Image.new("RGB", (w, h), c1), Image.new("RGB", (w, h), c0), g)
def _shadow(im, box, rad=18, alpha=70, off=(0, 10)):
    s = Image.new("L", im.size, 0); ImageDraw.Draw(s).rounded_rectangle((box[0] + off[0], box[1] + off[1], box[2] + off[0], box[3] + off[1]), 20, fill=alpha)
    s = s.filter(ImageFilter.GaussianBlur(rad)); im.paste((20, 10, 20), (0, 0), s)
def _lichter(d, x0, x1, y, amp, n=18, seed=3):
    r = random.Random(seed); pts = [(x0 + (x1 - x0) * i / (n - 1), y + amp * math.sin(i * 1.3)) for i in range(n)]
    d.line(pts, fill=(60, 90, 60), width=5)
    for i, p in enumerate(pts): c = [(255, 80, 80), (255, 214, 90), (120, 220, 255), (150, 255, 150)][i % 4]; d.ellipse((p[0] - 12, p[1] - 4, p[0] + 12, p[1] + 26), fill=c)
def _baum(d, x, y, s=1.0):
    for i, (w, h) in enumerate(((190, 230), (260, 250), (330, 270), (400, 290))):
        yy = y + sum(a[1] * .62 for a in ((0, 0), (0, 230), (0, 250), (0, 270))[:i + 1]) * s * 0 + i * 190 * s
        d.polygon([(x, yy - h * s * .6), (x - w * s / 2, yy + h * s * .5), (x + w * s / 2, yy + h * s * .5)], fill=(24, 108, 70)); d.polygon([(x, yy - h * s * .6), (x - w * s / 2 * .5, yy + h * s * .0), (x, yy + h * s * .1)], fill=(36, 132, 86))
    d.rectangle((x - 36 * s, y + 3 * 190 * s + 130 * s, x + 36 * s, y + 3 * 190 * s + 220 * s), fill=(110, 70, 44)); stern(d, x, y - 150 * s, 52 * s, GOLD)
    r = random.Random(5)
    for i in range(16):
        yy = y + r.uniform(-60, 3 * 190 * s + 80 * s); half = max(30, (yy - (y - 150 * s)) * .33)
        ox = x + r.uniform(-half, half); d.ellipse((ox - 17, yy - 17, ox + 17, yy + 17), fill=[(220, 50, 56), (255, 214, 90), (90, 170, 255)][i % 3])
@lru_cache(4)
def bg_stube(abend=True):
    im = _grad(W, H, (246, 226, 198), (232, 200, 166)); d = ImageDraw.Draw(im)
    for x in range(0, W, 90): d.rectangle((x, 0, x + 26, 1250), fill=(240, 216, 186))
    d.rectangle((0, 1000, W, 1250), fill=(196, 140, 102)); d.rectangle((0, 1000, W, 1016), fill=(228, 196, 160))
    d.rectangle((0, 1250, W, H), fill=(150, 102, 68))
    for y in range(1250, H, 110): d.line((0, y, W, y), fill=(130, 88, 58), width=4)
    # ventana con nieve (izquierda)
    d.rounded_rectangle((50, 250, 440, 820), 24, fill=(240, 230, 214)); d.rectangle((72, 272, 418, 798), fill=NACHT)
    for i in range(40): r = random.Random(i); x, y = 90 + r.random() * 310, 290 + r.random() * 490; d.ellipse((x, y, x + 8, y + 8), fill=(255, 255, 255))
    d.rectangle((72, 740, 418, 798), fill=(236, 244, 255)); d.line((245, 272, 245, 798), fill=(240, 230, 214), width=14); d.line((72, 520, 418, 520), fill=(240, 230, 214), width=14)
    d.rectangle((40, 820, 450, 850), fill=(222, 186, 150))
    # árbol, guirnalda, regalos
    _baum(d, 800, 420, 1.0); _lichter(d, 0, W, 215, 18)
    for i, (x, c) in enumerate(((600, ROT), (700, (60, 130, 220)), (940, GOLD))):
        d.rectangle((x - 70, 1180, x + 70, 1280), fill=c); d.rectangle((x - 9, 1180, x + 9, 1280), fill=WEISS); d.rectangle((x - 70, 1220, x + 70, 1236), fill=WEISS)
    if abend:
        o = Image.new("RGBA", (W, H), (60, 30, 20, 40)); im = Image.alpha_composite(im.convert("RGBA"), o).convert("RGB")
    return im
@lru_cache(2)
def bg_fenster():
    im = _grad(W, H, (22, 34, 78), (52, 74, 130)); d = ImageDraw.Draw(im)
    for i in range(160): r = random.Random(i); rr = r.uniform(3, 9); x, y = r.random() * W, r.random() * 1100; d.ellipse((x, y, x + rr, y + rr), fill=(255, 255, 255))
    d.rectangle((0, 0, 60, H), fill=(238, 226, 208)); d.rectangle((W - 60, 0, W, H), fill=(238, 226, 208)); d.rectangle((0, 0, W, 60), fill=(238, 226, 208)); d.line((W // 2, 60, W // 2, 1180), fill=(238, 226, 208), width=22)
    d.rectangle((0, 1180, W, 1260), fill=(246, 238, 226)); d.rectangle((0, 1260, W, H), fill=(204, 164, 126))
    d.polygon([(0, 1100), (260, 1000), (520, 1080), (800, 990), (W, 1090), (W, 1180), (0, 1180)], fill=(236, 244, 255))
    for i, x in enumerate((140, 260, 860, 940)): d.ellipse((x - 26, 1150 - 24, x + 26, 1200), fill=[ROT, GOLD, (120, 220, 255), ROT][i])
    return im

# ------------------------------------------------------------------ objetos
def kritzel(pts_fn): pass
GL = {   # glifos en caja 0..1 (x derecha, y abajo); cada glifo = lista de trazos
    "P": [[(0, 1), (0, 0)], [(0, 0), (.62, 0), (.88, .12), (.88, .36), (.62, .5), (0, .5)]],
    "O": [[(.5 + .5 * math.cos(t / 12 * 6.283 - 1.57), .5 + .5 * math.sin(t / 12 * 6.283 - 1.57)) for t in range(13)]],
    "N": [[(0, 1), (0, 0), (.85, 1), (.85, 0)]],
    "I": [[(.5, 0), (.5, 1)]],
    "Y": [[(0, 0), (.45, .5)], [(.9, 0), (.45, .5), (.45, 1)]],
}
def _densify(pts, step=12):
    out = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return out + [pts[-1]]
def kid_text(im, x0, base, text, h, gap, col=(44, 156, 96), seed=0, jit=1.0, prog=None, width=22, wscale=.66):
    """Escribe 'text' trazo a trazo; prog (0..1) = fracción del recorrido total. Devuelve la posición de la punta."""
    r = random.Random(seed); d = ImageDraw.Draw(im); strokes = []; x = x0
    for ch in text:
        for st in GL[ch]:
            tilt = r.uniform(-.06, .06) * jit; pts = []
            for (u, v) in _densify([(px, py) for px, py in st], .018):
                pts.append((x + u * h * wscale + r.uniform(-4, 4) * jit + tilt * (1 - v) * h, base - h + v * h + r.uniform(-4, 4) * jit))
            strokes.append(pts)
        x += h * wscale + gap
    total = sum(len(s) for s in strokes); lim = total if prog is None else prog * total; n = 0; last = (x0, base)
    for s in strokes:
        for i, p in enumerate(s):
            if n + i > lim: return last
            d.ellipse((p[0] - width / 2, p[1] - width / 2, p[0] + width / 2, p[1] + width / 2), fill=col + (255,)); last = p
        n += len(s)
    return last
def papier(texto="", prog=None, w=980, h=1100, seed=1, stern_=True, jit=1.0, big=False):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new("L", (w, h), 0); ImageDraw.Draw(sh).rounded_rectangle((26, 40, w - 6, h - 4), 20, fill=90); sh = sh.filter(ImageFilter.GaussianBlur(14)); im.paste((30, 20, 10), (0, 0), sh)
    d.rounded_rectangle((10, 10, w - 24, h - 30), 16, fill=(255, 250, 238), outline=(232, 214, 186), width=6)
    d.rectangle((10, 10, w - 24, 170), fill=(214, 236, 226)); d.text((w // 2 - 7, 92), "WUNSCHZETTEL", font=font(F_BAL, 84), fill=(22, 96, 76), anchor="mm")
    stern(d, 100, 92, 40, GOLD); stern(d, w - 130, 92, 40, GOLD)
    for y in range(300, h - 80, 150): d.line((70, y, w - 90, y), fill=(190, 214, 232), width=4)
    tip = (150, 600)
    if texto:
        if big: tip = kid_text(im, 280, 780, texto, 520, 50, seed=seed, jit=jit, prog=prog, width=34)
        else: tip = kid_text(im, 110, 640, texto, 250, 34, seed=seed, jit=jit, prog=prog)
    return im, tip
def adventskalender(T, t_hi):
    im = Image.new("RGBA", (900, 1040), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 900, 1040), 40, fill=(34, 110, 84), outline=(255, 214, 120), width=10)
    d.text((450, 74), "ADVENT", font=font(F_ANTON, 80), fill=(255, 226, 150), anchor="mm")
    r = random.Random(4); nums = list(range(1, 25)); r.shuffle(nums)
    for i, n in enumerate(nums):
        rr, cc = divmod(i, 4); x = 40 + cc * 214; y = 140 + rr * 148; hit = n == 20
        u = min(1, max(0, (T - t_hi) / .3)) if hit else 0; col = (214, 54, 62) if not hit else (255, 208, 80)
        s = 1 + .18 * math.sin(u * 3.14) if hit else 1
        d.rounded_rectangle((x + 106 - 90 * s, y + 66 - 56 * s, x + 106 + 90 * s, y + 66 + 56 * s), 16, fill=col, outline=(255, 255, 255), width=4)
        d.text((x + 106, y + 68), str(n), font=font(F_ANTON, 64 * s), fill=(255, 255, 255) if not hit else (150, 30, 30), anchor="mm")
    return im
def brief(w=520, h=380, geschlossen=True):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w, h), 18, fill=(255, 250, 238), outline=(220, 196, 160), width=6)
    d.polygon([(0, 0), (w, 0), (w // 2, h * .58)], fill=(240, 226, 200), outline=(220, 196, 160)); stern(d, w // 2, h * .52, 40, ROT); return im
def herz(T):
    im = Image.new("RGBA", (220, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im); col = (236, 70, 120, 255)
    d.ellipse((10, 10, 120, 120), fill=col); d.ellipse((100, 10, 210, 120), fill=col); d.polygon([(14, 80), (206, 80), (110, 190)], fill=col)
    s = (1 + .08 * math.sin(T * 9)) * .8; return im.resize((int(220 * s), int(200 * s)), Image.BILINEAR)
