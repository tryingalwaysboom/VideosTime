"""Arte 100% nuevo de «La escuelita de doña Rosa»: Beto, la mano de doña Rosa, Chispa, pizarra de gis, tendedero y patio. Todo en código (PIL), sin contornos negros en la piel."""
import os, math, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, "..", "mateo-pov", "fonts")
F_ANTON = os.path.join(FD, "Anton-Regular.ttf"); F_AND = os.path.join(FD, "Andika-Bold.ttf"); F_BAL = os.path.join(FD, "Baloo2-ExtraBold.ttf")
@lru_cache(None)
def font(p, s): return ImageFont.truetype(p, max(1, int(s)))
W, H = 1080, 1920
SKIN = (226, 172, 132); SKIN_S = (200, 142, 106); SKIN_H = (242, 196, 160)
ROSA = (236, 196, 166); ROSA_S = (208, 160, 130); ROSA_H = (250, 220, 194)
OUT = (120, 70, 54); BR = (58, 40, 34)
CREMA = (252, 240, 214); TERRA = (196, 104, 70); AZUL = (66, 118, 176); AMAR = (250, 196, 70); ROJO = (206, 62, 58); VERDE = (86, 150, 96)
def ss(w, h, k=2): return Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
def down(im, k=2): return im.resize((im.width // k, im.height // k), Image.LANCZOS)
def _limb(d, pts, w, col, K):
    for a, b in zip(pts, pts[1:]): d.line([(a[0] * K, a[1] * K), (b[0] * K, b[1] * K)], fill=col, width=int(w * K))
    for p in pts: d.ellipse((p[0] * K - w * K / 2, p[1] * K - w * K / 2, p[0] * K + w * K / 2, p[1] * K + w * K / 2), fill=col)
def _ov(im, fn):
    o = Image.new('RGBA', im.size, (0, 0, 0, 0)); fn(ImageDraw.Draw(o)); m = im.getchannel('A'); o.putalpha(Image.composite(o.getchannel('A'), Image.new('L', im.size, 0), m)); return Image.alpha_composite(im, o)
def _grad(w, h, c0, c1):
    g = Image.linear_gradient("L").resize((w, h)); return Image.composite(Image.new("RGB", (w, h), c1), Image.new("RGB", (w, h), c0), g)
def estrella(d, cx, cy, r, fill, n=5):
    pts = []
    for i in range(n * 2):
        a = -math.pi / 2 + i * math.pi / n; rr = r if i % 2 == 0 else r * .45; pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)

# ------------------------------------------------------------------ Beto (busto 800x940)
def bust(expr="neutral", mo=0): return _bust(expr, mo)
@lru_cache(64)
def _bust(expr, mo):
    K = 2; Wd, Hd = 800, 940; im = ss(Wd, Hd, K); d = ImageDraw.Draw(im); k = lambda *v: tuple(int(x * K) for x in v)
    R = 232; cx, cy = 400, 400; cl, cl2 = AZUL, (46, 90, 140); hair, hair2 = (66, 44, 36), (96, 66, 52)
    d.rounded_rectangle(k(90, 740, 710, 1100), 150 * K, fill=cl + (255,))
    for y in (800, 860, 920): d.rectangle(k(116, y, 684, y + 22), fill=(236, 230, 214, 255))
    d.rectangle(k(342, 600, 458, 745), fill=SKIN_S + (255,)); d.pieslice(k(300, 690, 500, 800), 0, 180, fill=SKIN_S + (255,))
    d.arc(k(290, 690, 510, 820), 0, 180, fill=cl2 + (255,), width=18 * K)
    d.rounded_rectangle(k(520, 840, 640, 940), 18 * K, fill=(238, 170, 70, 255))   # parche
    for sx in (-1, 1): d.ellipse(k(cx + sx * R - 40, cy - 6, cx + sx * R + 40, cy + 82), fill=SKIN + (255,))
    d.ellipse(k(cx - R, cy - R + 24, cx + R, cy + R + 36), fill=SKIN + (255,))
    im = _ov(im, lambda o: o.ellipse(k(cx - R + 14, cy - R + 40, cx + R - 14, cy + R + 36), fill=SKIN_H + (70,))); d = ImageDraw.Draw(im)
    top = cy - R + 24
    d.pieslice(k(cx - R - 6, top - 22, cx + R + 6, cy + 60), 180, 360, fill=hair + (255,))
    for i, x0 in enumerate((-170, -90, -10, 70, 150)):
        d.polygon([k(cx + x0 - 40, top + 28)[:2], k(cx + x0 + 8 * (i - 2), top - 34 - 12 * (i % 2))[:2], k(cx + x0 + 44, top + 30)[:2]], fill=hair2 + (255,))
    d.pieslice(k(cx - 150, top + 6, cx + 70, cy - 70), 200, 340, fill=hair + (255,))
    cheek = (246, 140, 130, 150)
    im = _ov(im, lambda o: (o.ellipse(k(cx - 196, cy + 112, cx - 104, cy + 168), fill=cheek), o.ellipse(k(cx + 104, cy + 112, cx + 196, cy + 168), fill=cheek))); d = ImageDraw.Draw(im)
    for sx in (-1, 1):
        for dx, dy in ((0, 0), (34, 12), (-28, 22), (14, 38)): d.ellipse(k(cx + sx * 132 + dx - 4, cy + 100 + dy, cx + sx * 132 + dx + 4, cy + 108 + dy), fill=(184, 118, 86, 255))
    ey = cy + 62; ex = 100
    brow = {"angry": (14, 0), "shout": (10, -8), "sad": (-16, 6), "hope": (-12, 0), "neutral": (0, 0), "smile": (0, -6), "focus": (8, 6), "laugh": (-4, -10), "sneak": (-8, 4), "wow": (-6, -16)}[expr]
    for sx in (-1, 1):
        bx = cx + sx * ex; a, lift = brow; y0 = ey - 74 - lift; yin = y0 + a; yout = y0 - a; xin, xout = bx - sx * 38, bx + sx * 52
        d.line(k(xin, yin, xout, yout), fill=BR + (255,), width=16 * K)
        if expr in ("smile", "laugh"): d.arc(k(bx - 44, ey - 36, bx + 44, ey + 34), 200, 340, fill=(60, 40, 36, 255), width=13 * K)
        else:
            sz = .85 if expr == "angry" else (1.12 if expr == "wow" else 1.0)
            d.ellipse(k(bx - 42, ey - 48 * sz, bx + 42, ey + 46 * sz), fill=(255, 255, 255, 255))
            ox = -sx * 8 if expr in ("hope", "sneak") else 0; oy = 10 if expr in ("sad", "sneak") else (-4 if expr == "hope" else 2)
            d.ellipse(k(bx - 28 + ox, ey - 30 + oy, bx + 28 + ox, ey + 32 + oy), fill=(92, 56, 36, 255)); d.ellipse(k(bx - 14 + ox, ey - 15 + oy, bx + 14 + ox, ey + 17 + oy), fill=(20, 12, 10, 255))
            d.ellipse(k(bx - 16 + ox, ey - 26 + oy, bx - 3 + ox, ey - 13 + oy), fill=(255, 255, 255, 255))
            if expr == "sad": d.ellipse(k(bx - 12, ey + 48, bx + 8, ey + 86), fill=(150, 205, 250, 230))
    d.arc(k(cx - 18, cy + 112, cx + 22, cy + 152), 20, 160, fill=OUT + (255,), width=6 * K)
    my = cy + 192; lip = (156, 54, 62, 255)
    if mo == 0:
        if expr in ("smile", "laugh", "hope", "wow"): d.arc(k(cx - 62, my - 40, cx + 62, my + 30), 20, 160, fill=lip, width=9 * K)
        elif expr in ("sad", "sneak"): d.arc(k(cx - 46, my - 2, cx + 46, my + 54), 200, 340, fill=lip, width=9 * K)
        else: d.line(k(cx - 38, my, cx + 38, my), fill=lip, width=9 * K)
    else:
        w = 56 if mo == 1 else 70; h = 26 if mo == 1 else 64
        d.ellipse(k(cx - w, my - 14, cx + w, my - 14 + h * 1.1), fill=(112, 26, 40, 255)); d.ellipse(k(cx - w * .55, my - 14 + h * .5, cx + w * .55, my - 14 + h * 1.05), fill=(235, 110, 120, 255))
        if mo == 2:
            d.rectangle(k(cx - w * .7, my - 12, cx - w * .08, my + 6), fill=(255, 255, 255, 255)); d.rectangle(k(cx + w * .12, my - 12, cx + w * .7, my + 6), fill=(255, 255, 255, 255))
    if expr == "focus": d.ellipse(k(cx + 8, my - 2, cx + 68, my + 50), fill=(235, 100, 115, 255))
    return down(im)

# ------------------------------------------------------------------ mano de doña Rosa (anciana, 2 capas, sin contornos negros)
@lru_cache(4)
def mano_rosa(tool="tiza"):
    """(imagen, (tip_x, tip_y)): mano derecha de abuela con rebeca malva; la punta de la tiza/pinza queda en tip."""
    K = 2; w, h = 560, 780; im = ss(w, h, K); d = ImageDraw.Draw(im); tip = (70, 50); dv = (.36, .93)
    sk, sh, hi = ROSA, ROSA_S, ROSA_H
    P = lambda s, o=0: (tip[0] + dv[0] * s + o * dv[1], tip[1] + dv[1] * s - o * dv[0])
    poly = lambda pts, col: d.polygon([(p[0] * K, p[1] * K) for p in pts], fill=col)
    if tool == "tiza":
        poly([P(0, -11), P(0, 11), P(340, 15), P(340, -15)], (250, 250, 246, 255)); poly([P(0, -11), P(0, 11), P(14, 9), P(14, -9)], (226, 226, 220, 255)); poly([P(0, -11), P(340, -15), P(340, -5), P(0, -4)], (255, 255, 255, 255))
    else:   # pinza de madera
        poly([P(0, -17), P(0, 17), P(150, 20), P(150, -20)], (214, 164, 98, 255)); poly([P(0, -3), P(0, 3), P(70, 3), P(70, -3)], (140, 96, 52, 255)); poly([P(0, -17), P(150, -20), P(150, -9), P(0, -8)], (236, 196, 134, 255))
        d.ellipse(((P(96)[0] - 13) * K, (P(96)[1] - 13) * K, (P(96)[0] + 13) * K, (P(96)[1] + 13) * K), fill=(170, 170, 178, 255))
    # manga de rebeca + puño blanco
    poly([(380, 600), (560, 520), (560, 780), (330, 780)], (160, 112, 152, 255)); poly([(380, 600), (560, 520), (560, 566), (392, 648)], (246, 238, 226, 255))
    for i in range(5): d.line([(((420 + i * 28)) * K, (700 + i * 10) * K), ((440 + i * 28) * K, (780) * K)], fill=(140, 96, 134, 255), width=3 * K)
    _limb(d, [(330, 560), (420, 660)], 128, sk + (255,), K)
    for pts, wd in (([(330, 420), (292, 482), (236, 472)], 34), ([(360, 450), (334, 514), (284, 510)], 30)): _limb(d, pts, wd, sh + (255,), K)
    _limb(d, [(300, 390), (232, 332), (152, 302)], 38, sh + (255,), K)
    poly([(250, 520), (400, 560), (410, 420), (340, 340), (270, 340), (225, 430)], sk + (255,))
    im = _ov(im, lambda o: (o.ellipse((235 * K, 440 * K, 330 * K, 560 * K), fill=hi + (150,)), [o.line([(a * K, b * K), (c_ * K, e * K)], fill=sh + (170,), width=2 * K) for (a, b, c_, e) in ((300, 470, 372, 480), (290, 500, 380, 506), (320, 440, 380, 452))])); d = ImageDraw.Draw(im)
    _limb(d, [(250, 500), (172, 422), (114, 312)], 42, sh + (255,), K); _limb(d, [(250, 500), (172, 422), (114, 312)], 36, sk + (255,), K)
    _limb(d, [(310, 360), (262, 272), (172, 192)], 38, sh + (255,), K); _limb(d, [(310, 360), (262, 272), (172, 192)], 32, sk + (255,), K)
    for p in ((172, 192), (114, 312)): d.ellipse(((p[0] - 11) * K, (p[1] - 13) * K, (p[0] + 11) * K, (p[1] + 8) * K), fill=hi + (255,))
    d.ellipse((322 * K, 395 * K, 342 * K, 415 * K), fill=(255, 214, 90, 255))   # anillo
    return down(im), tip

# mano de niño tapando algo (dorso, dedos hacia abajo-izquierda), sin contorno negro
@lru_cache(2)
def mano_beto():
    K = 2; w, h = 420, 480; im = ss(w, h, K); d = ImageDraw.Draw(im); sk, sh, hi = SKIN, SKIN_S, SKIN_H
    for col, off in ((sh, 6), (sk, 0)):
        d.rounded_rectangle(((100) * K, (30 + off) * K, (300) * K, (230 + off) * K), 70 * K, fill=col + (255,))
        for x0, ln in ((120, 150), (172, 185), (226, 170), (274, 128)):
            _limb(d, [(x0, 210 + off), (x0 - 6, 210 + off + ln * .55), (x0 - 12, 210 + off + ln)], 48 if x0 in (172, 226) else 42, col + (255,), K)
        _limb(d, [(288, 150 + off), (340, 220 + off), (350, 290 + off)], 46, col + (255,), K)
    im = _ov(im, lambda o: (o.ellipse((126 * K, 56 * K, 250 * K, 150 * K), fill=hi + (110,)), [o.arc((x0 * K, 188 * K, (x0 + 40) * K, 228 * K), 200, 340, fill=sh + (190,), width=3 * K) for x0 in (136, 186, 238, 284)]))
    return down(im)

# ------------------------------------------------------------------ Chispa (gallina)
@lru_cache(8)
def chispa(step=0):
    K = 2; w, h = 400, 380; im = ss(w, h, K); d = ImageDraw.Draw(im); k = lambda *v: tuple(int(x * K) for x in v)
    cu, cs = (226, 128, 64, 255), (176, 82, 42, 255); leg = (238, 188, 60, 255)
    sw = (-1) ** step * 14
    for dx in (0, 1):
        x = 190 + dx * 34 + (sw if dx == 0 else -sw); d.line(k(x * 1 - 2 * (1 - dx) + dx * 0 + 4, 262, x, 338), fill=leg, width=9 * K)
        for t in (-18, 0, 18): d.line(k(x, 338, x + t + 14, 350), fill=leg, width=7 * K)
    for i, (a, c) in enumerate(((-.55, cs), (-.3, cu), (-.05, cs), (.2, cu))):
        d.polygon([k(98, 210)[:2], k(30 + i * 8, 90 + i * 26)[:2], k(76 + i * 6, 70 + i * 28)[:2], k(130, 200)[:2]], fill=c)
    d.ellipse(k(80, 146, 296, 300), fill=cu); d.ellipse(k(96, 160, 280, 292), fill=(240, 150, 84, 255))
    d.ellipse(k(110, 190, 220, 278), fill=cs); d.arc(k(124, 206, 214, 270), 20, 160, fill=(150, 66, 34, 255), width=4 * K)
    d.ellipse(k(236, 86, 336, 190), fill=cu)
    for cx_ in (254, 274, 294): d.ellipse(k(cx_ - 15, 62, cx_ + 15, 98), fill=(214, 38, 52, 255))
    d.polygon([k(326, 120)[:2], k(372, 134)[:2], k(328, 152)[:2]], fill=(248, 198, 60, 255)); d.ellipse(k(316, 150, 340, 184), fill=(214, 38, 52, 255))
    d.ellipse(k(290, 108, 316, 134), fill=(255, 255, 255, 255)); d.ellipse(k(298, 114, 312, 130), fill=(20, 14, 12, 255)); d.ellipse(k(302, 116, 308, 122), fill=(255, 255, 255, 255))
    return down(im)
def pluma(rot=0):
    im = ss(40, 120, 2); d = ImageDraw.Draw(im); d.ellipse((6, 6, 70, 230), fill=(236, 140, 76, 255)); d.line((38, 6, 38, 236), fill=(190, 100, 50, 255), width=4)
    return down(im).rotate(rot, expand=True, resample=Image.BILINEAR)

# ------------------------------------------------------------------ gis
GL = {
    "B": [[(0, 1), (0, 0)], [(0, 0), (.6, 0), (.84, .1), (.84, .3), (.6, .46), (0, .46)], [(0, .46), (.68, .46), (.94, .6), (.94, .84), (.68, 1), (0, 1)]],
    "E": [[(.86, 0), (0, 0), (0, 1), (.86, 1)], [(0, .5), (.62, .5)]],
    "T": [[(0, 0), (.92, 0)], [(.46, 0), (.46, 1)]],
    "O": [[(.5 + .5 * math.cos(t / 14 * 6.283 - 1.57), .5 + .5 * math.sin(t / 14 * 6.283 - 1.57)) for t in range(15)]],
}
def _densify(pts, step=.02):
    out = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step)); out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return out + [pts[-1]]
@lru_cache(None)
def _noise(w, h): return Image.effect_noise((w, h), 70).point(lambda v: 255 if v > 112 else 165)
@lru_cache(32)
def letra_gis(ch, h=300, seed=1, prog=1.0, col=(250, 250, 244)):
    """Letra de gis trazo a trazo (prog 0..1). Devuelve (RGBA, centro)."""
    r = random.Random(seed); w = int(h * .66) + 70; im = Image.new("RGBA", (w, h + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im); pts_all = []
    for st in GL[ch]:
        pts = []
        for u, v in _densify(st): pts.append((35 + u * h * .66 + r.uniform(-2.4, 2.4), 35 + v * h + r.uniform(-2.4, 2.4)))
        pts_all += pts
    lim = len(pts_all) * prog
    for i, p in enumerate(pts_all):
        if i > lim: break
        for q in (13, 9): d.ellipse((p[0] - q / 2, p[1] - q / 2, p[0] + q / 2, p[1] + q / 2), fill=col + (205 if q == 13 else 245,))
    a = im.getchannel("A"); a = Image.composite(a, a.point(lambda v: v * 6 // 10), _noise(*im.size)); im.putalpha(a); return im
def tiza_dust(c, x, y, T, n=7):
    d = ImageDraw.Draw(c); r = random.Random(int(T * 30))
    for i in range(n): a = r.uniform(0, 6.28); rr = r.uniform(6, 30); d.ellipse((x + rr * math.cos(a) - 3, y + rr * math.sin(a) + 8 - 3, x + rr * math.cos(a) + 3, y + rr * math.sin(a) + 8 + 3), fill=(255, 255, 255, int(r.uniform(90, 200))))

# ------------------------------------------------------------------ fondos
@lru_cache(2)
def pared_pizarra():
    """Fondo del primer plano de la pizarra: pared encalada, pizarra negra con marco de madera y repisa."""
    im = _grad(W, H, (236, 214, 182), (222, 190, 154)).convert("RGBA"); d = ImageDraw.Draw(im); r = random.Random(2)
    for i in range(90): x, y = r.randint(0, W), r.randint(0, H); d.ellipse((x, y, x + r.randint(20, 90), y + r.randint(8, 30)), fill=(210, 180, 146, 40))
    d.rectangle((0, 1380, W, H), fill=(186, 112, 78)); 
    for y in range(1380, H, 96): d.line((0, y, W, y), fill=(160, 92, 62), width=4)
    for x in range(0, W, 180): d.line((x + (y // 96 % 2) * 90, 1380, x, H), fill=(160, 92, 62), width=3)
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle((60, 360, 1030, 1260), 22, fill=110); sh = sh.filter(ImageFilter.GaussianBlur(22)); im.paste((50, 30, 20), (0, 0), sh)
    d.rounded_rectangle((44, 330, 1036, 1230), 22, fill=(170, 112, 64, 255)); d.rounded_rectangle((44, 330, 1036, 350), 10, fill=(204, 148, 92, 255))
    d.rounded_rectangle((84, 372, 996, 1186), 12, fill=(36, 40, 42, 255))
    sm = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sm)
    for i in range(14): x, y = r.randint(120, 880), r.randint(400, 1100); sd.ellipse((x, y, x + r.randint(120, 300), y + r.randint(60, 140)), fill=(120, 126, 128, 34))
    im.alpha_composite(sm.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(im); d.rounded_rectangle((30, 1226, 1050, 1262), 10, fill=(150, 98, 54, 255)); d.rectangle((30, 1226, 1050, 1236), fill=(206, 150, 96, 255))
    for x, c in ((140, (250, 250, 244)), (172, (250, 220, 120)), (700, (250, 250, 244))): d.rounded_rectangle((x, 1212, x + 52, 1230), 6, fill=c + (255,))
    return im

@lru_cache(2)
def patio(atardecer=False):
    im = _grad(W, H, (150, 202, 236), (254, 232, 196)).convert("RGBA"); d = ImageDraw.Draw(im); r = random.Random(3)
    d.rectangle((0, 380, W, 1330), fill=(238, 198, 150, 255))
    for i in range(120): x, y = r.randint(0, W), r.randint(380, 1330); d.ellipse((x, y, x + r.randint(20, 80), y + r.randint(10, 30)), fill=(226, 184, 138, 70))
    for x in range(0, W + 60, 70): d.polygon([(x, 380), (x + 70, 380), (x + 60, 340), (x + 10, 340)], fill=(188, 96, 62, 255))   # tejas
    d.rectangle((0, 380, W, 396), fill=(160, 78, 50, 255))
    d.rectangle((700, 640, 1010, 1330), fill=(120, 78, 50, 255)); d.rectangle((722, 664, 988, 1330), fill=(150, 100, 64, 255))   # puerta
    for x in (760, 855, 940): d.line((x, 664, x, 1330), fill=(128, 84, 54, 255), width=5)
    d.ellipse((930, 1020, 956, 1046), fill=(244, 206, 96, 255))
    d.rectangle((110, 520, 360, 760), fill=(250, 244, 230, 255)); d.rectangle((126, 536, 344, 744), fill=(160, 204, 226, 255)); d.line((235, 536, 235, 744), fill=(250, 244, 230, 255), width=10)   # ventana
    d.rectangle((96, 760, 374, 784), fill=(190, 120, 84, 255))
    d.rectangle((0, 1330, W, H), fill=(200, 126, 86, 255))
    for y in range(1330, H, 110): d.line((0, y, W, y), fill=(170, 100, 68, 255), width=4)
    for i, x in enumerate(range(0, W + 140, 140)):
        for y in range(1330, H, 110): d.line((x + (y // 110 % 2) * 70, y, x + (y // 110 % 2) * 70, y + 110), fill=(170, 100, 68, 255), width=3)
    # tendedero: dos postes y cuerda con ropa
    d.rectangle((30, 560, 56, 1340), fill=(120, 84, 56, 255)); d.rectangle((1030, 560, 1056, 1340), fill=(120, 84, 56, 255))
    pts = [(56 + (1030 - 56) * u / 40, 600 + 26 * math.sin(math.pi * u / 40)) for u in range(41)]; d.line(pts, fill=(236, 230, 210, 255), width=6)
    def ropa(x, w_, h_, col, kind=0):
        y = 600 + 26 * math.sin(math.pi * (x - 56) / (1030 - 56)) + 4
        if kind == 0: d.rectangle((x, y, x + w_, y + h_), fill=col + (255,)); d.rectangle((x, y + h_ - 12, x + w_, y + h_), fill=tuple(max(0, c - 22) for c in col) + (255,))
        elif kind == 1:
            d.polygon([(x, y), (x + w_, y), (x + w_ + 30, y + 60), (x + w_ - 12, y + 72), (x + w_ - 12, y + h_), (x + 12, y + h_), (x + 12, y + 72), (x - 30, y + 60)], fill=col + (255,))
        else:
            d.rounded_rectangle((x, y, x + w_, y + h_), 14, fill=col + (255,)); d.rounded_rectangle((x + w_ + 16, y, x + w_ * 2 + 16, y + h_), 14, fill=col + (255,))
        for xx in (x + 10, x + w_ - 24): d.rounded_rectangle((xx, y - 14, xx + 14, y + 26), 4, fill=(214, 164, 98, 255))
    ropa(120, 250, 420, (250, 250, 246), 0); ropa(430, 120, 190, (236, 120, 98), 1); ropa(610, 100, 150, (96, 146, 196), 1); ropa(790, 40, 70, (250, 210, 90), 2); ropa(920, 90, 120, (126, 180, 120), 0)
    # tiestos
    for x, c in ((120, (224, 130, 92)), (330, (200, 100, 70)), (980, (224, 130, 92))):
        d.polygon([(x - 54, 1250), (x + 54, 1250), (x + 40, 1340), (x - 40, 1340)], fill=c + (255,)); d.rectangle((x - 60, 1238, x + 60, 1258), fill=tuple(max(0, v - 20) for v in c) + (255,))
        for a in range(7): ang = -2.6 + a * .45; d.ellipse((x + 70 * math.cos(ang) - 26, 1210 + 70 * math.sin(ang) - 26, x + 70 * math.cos(ang) + 26, 1210 + 70 * math.sin(ang) + 26), fill=(78 + a * 6, 150, 88, 255))
        for a in range(3): d.ellipse((x - 36 + a * 34, 1150 - (a % 2) * 18, x - 6 + a * 34, 1180 - (a % 2) * 18), fill=(236, 70, 90, 255))
    if atardecer:
        o = Image.new("RGBA", (W, H), (255, 140, 70, 70)); im = Image.alpha_composite(im, o); o2 = _grad(W, H, (92, 60, 130), (255, 170, 110)).convert("RGBA"); o2.putalpha(70); im = Image.alpha_composite(im, o2)
    return im
@lru_cache(2)
def patio_blur(atardecer=False): return patio(atardecer).filter(ImageFilter.GaussianBlur(9))

# ------------------------------------------------------------------ objetos
COLS = {"B": (206, 62, 58), "E": (246, 190, 60), "T": (70, 128, 190), "O": (86, 160, 98)}
@lru_cache(16)
def carta(ch, w=300, h=380):
    """Cartulina colgada con una letra grande."""
    K = 2; im = ss(w, h, K); d = ImageDraw.Draw(im); k = lambda *v: tuple(int(x * K) for x in v)
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle(k(8, 14, w - 2, h - 2), 18 * K, fill=90); im.paste((40, 20, 10, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(8)))
    d.rounded_rectangle(k(4, 8, w - 10, h - 10), 16 * K, fill=COLS[ch] + (255,)); d.rounded_rectangle(k(18, 22, w - 24, h - 24), 10 * K, fill=(255, 250, 238, 255))
    d.text(k((w - 6) / 2, h / 2 + 4), ch, font=font(F_BAL, 250 * K), fill=COLS[ch] + (255,), anchor="mm")
    return down(im)
@lru_cache(2)
def pinza(w=44, h=100):
    K = 2; im = ss(w, h, K); d = ImageDraw.Draw(im); k = lambda *v: tuple(int(x * K) for x in v)
    d.rounded_rectangle(k(6, 0, w - 6, h), 10 * K, fill=(214, 164, 98, 255)); d.rectangle(k(w / 2 - 2, 8, w / 2 + 2, h - 26), fill=(130, 88, 48, 255)); d.ellipse(k(w / 2 - 7, h * .44, w / 2 + 7, h * .44 + 14), fill=(170, 170, 178, 255))
    d.rounded_rectangle(k(6, 0, w - 6, 16), 6 * K, fill=(236, 196, 134, 255))
    return down(im)
@lru_cache(2)
def bolsa():
    K = 2; w, h = 360, 420; im = ss(w, h, K); d = ImageDraw.Draw(im); k = lambda *v: tuple(int(x * K) for x in v)
    d.arc(k(110, 0, 250, 120), 180, 360, fill=(236, 236, 240, 255), width=12 * K); d.arc(k(90, 0, 270, 140), 190, 350, fill=(236, 236, 240, 255), width=10 * K)
    d.polygon([k(40, 90)[:2], k(320, 90)[:2], k(350, 400)[:2], k(10, 400)[:2]], fill=(244, 244, 250, 255)); d.polygon([k(40, 90)[:2], k(120, 90)[:2], k(80, 400)[:2], k(10, 400)[:2]], fill=(222, 224, 236, 255))
    d.rectangle(k(30, 190, 330, 250), fill=(214, 52, 56, 255)); d.text(k(180, 222), "SÚPER", font=font(F_ANTON, 44 * K), fill=(255, 255, 255, 255), anchor="mm")
    d.ellipse(k(210, 120, 290, 180), fill=(232, 190, 90, 255))   # pan asomando
    return down(im)
@lru_cache(2)
def torso_bolsillo():
    """Pecho y bolsillo de Beto con un papel doblado asomando (la nota de su mamá)."""
    K = 2; w, h = 900, 640; im = ss(w, h, K); d = ImageDraw.Draw(im); k = lambda *v: tuple(int(x * K) for x in v)
    d.rounded_rectangle(k(0, 0, w, h + 200), 100 * K, fill=AZUL + (255,))
    for y in (40, 150, 260, 370, 480, 590): d.rectangle(k(0, y, w, y + 44), fill=(236, 230, 214, 255))
    d.rounded_rectangle(k(300, 300, 640, 600), 22 * K, fill=(238, 170, 70, 255)); d.line(k(300, 330, 640, 330), fill=(200, 134, 40, 255), width=5 * K)
    for x in (300, 640): d.line(k(x, 330, x, 600), fill=(200, 134, 40, 255), width=4 * K)
    # papel doblado
    d.polygon([k(380, 330)[:2], k(430, 190)[:2], k(560, 214)[:2], k(560, 330)[:2]], fill=(250, 238, 196, 255)); d.polygon([k(430, 190)[:2], k(560, 214)[:2], k(540, 248)[:2], k(446, 232)[:2]], fill=(236, 216, 160, 255))
    for i in range(4): d.line(k(450 + i * 4, 252 + i * 16, 540 + i * 2, 262 + i * 16), fill=(170, 150, 120, 255), width=3 * K)
    d.line(k(500, 226, 506, 330), fill=(214, 192, 140, 255), width=3 * K)
    return down(im)
