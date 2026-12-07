"""Arte de «La carta al cielo»: Emi (4 años), foto de la abuela, sobre al cielo, cuarto al atardecer, mesa de madera, A, caramelo, globo."""
import math, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter
import art as A, art_c as C
from art import font, F_ANTON, F_AND, F_BAL, W, H, ss, down, _ov, _grad, SKIN, SKIN_S, SKIN_H, BR, OUT
HAIRB = (98, 64, 42); HAIRB2 = (128, 88, 58); TEE = (82, 138, 196); TEE2 = (250, 246, 236)

# ------------------------------------------------------------------ Emi (busto 800x940)
def emi(expr="neutral", mo=0): return _emi(expr, mo)
@lru_cache(64)
def _emi(expr, mo):
    K = 2; Wd, Hd = 800, 940; im = ss(Wd, Hd, K); d = ImageDraw.Draw(im); k = lambda *v: tuple(int(x * K) for x in v)
    R = 222; cx, cy = 400, 410
    d.rounded_rectangle(k(110, 740, 690, 1100), 140 * K, fill=TEE + (255,))
    im = _ov(im, lambda o: [o.rectangle(k(110, 770 + i * 40, 690, 786 + i * 40), fill=TEE2 + (255,)) for i in range(0, 9)]); d = ImageDraw.Draw(im)
    d.rectangle(k(344, 600, 456, 748), fill=SKIN_S + (255,)); d.pieslice(k(296, 700, 504, 820), 0, 180, fill=TEE + (255,)); d.pieslice(k(330, 712, 470, 800), 0, 180, fill=SKIN_S + (255,))
    for sx in (-1, 1): d.ellipse(k(cx + sx * R - 34, cy + 6, cx + sx * R + 34, cy + 88), fill=SKIN + (255,)); d.ellipse(k(cx + sx * R - 16, cy + 26, cx + sx * R + 16, cy + 66), fill=SKIN_S + (255,))
    d.ellipse(k(cx - R, cy - R + 24, cx + R, cy + R + 36), fill=SKIN + (255,))
    im = _ov(im, lambda o: o.ellipse(k(cx - R + 14, cy - R + 40, cx + R - 14, cy + R + 36), fill=SKIN_H + (70,))); d = ImageDraw.Draw(im)
    top = cy - R + 24
    d.pieslice(k(cx - R - 6, top - 34, cx + R + 6, cy + 40), 180, 360, fill=HAIRB + (255,))
    for i, x0 in enumerate((-150, -100, -50, 0, 50, 100, 150)):   # flequillo corto desigual
        d.ellipse(k(cx + x0 - 44, top - 6, cx + x0 + 44, top + 70 + 16 * ((i * 3) % 3)), fill=HAIRB + (255,))
    d.arc(k(cx - 130, top - 4, cx + 60, top + 76), 200, 330, fill=HAIRB2 + (255,), width=8 * K)
    d.polygon([k(cx - 8, top - 30)[:2], k(cx + 22, top - 96)[:2], k(cx + 52, top - 24)[:2]], fill=HAIRB + (255,))   # remolino
    cheek = (246, 132, 120, 170)
    im = _ov(im, lambda o: (o.ellipse(k(cx - 196, cy + 112, cx - 104, cy + 170), fill=cheek), o.ellipse(k(cx + 104, cy + 112, cx + 196, cy + 170), fill=cheek))); d = ImageDraw.Draw(im)
    ey = cy + 62; ex = 96
    brow = {"angry": (14, 0), "sad": (-16, 6), "hope": (-12, 0), "neutral": (0, 0), "smile": (0, -6), "focus": (8, 6), "laugh": (-4, -10), "wow": (-6, -16), "cry": (-18, 8), "blink": (0, 0)}[expr]
    for sx in (-1, 1):
        bx = cx + sx * ex; a, lift = brow; y0 = ey - 76 - lift; yin = y0 + a; yout = y0 - a; xin, xout = bx - sx * 36, bx + sx * 50
        d.line(k(xin, yin, xout, yout), fill=HAIRB + (255,), width=13 * K)
        if expr in ("smile", "laugh", "blink"): d.arc(k(bx - 44, ey - 36, bx + 44, ey + 34), 200, 340, fill=(60, 40, 36, 255), width=13 * K)
        else:
            sz = 1.16 if expr in ("wow", "hope", "cry") else 1.06
            d.ellipse(k(bx - 46, ey - 52 * sz, bx + 46, ey + 50 * sz), fill=(255, 255, 255, 255))
            ox = -sx * 6 if expr in ("hope",) else 0; oy = 10 if expr in ("sad", "cry") else (-4 if expr == "hope" else 2)
            d.ellipse(k(bx - 32 + ox, ey - 34 + oy, bx + 32 + ox, ey + 36 + oy), fill=(82, 52, 34, 255)); d.ellipse(k(bx - 16 + ox, ey - 17 + oy, bx + 16 + ox, ey + 19 + oy), fill=(18, 10, 8, 255))
            d.ellipse(k(bx - 20 + ox, ey - 30 + oy, bx - 4 + ox, ey - 14 + oy), fill=(255, 255, 255, 255)); d.ellipse(k(bx + 6 + ox, ey + 6 + oy, bx + 16 + ox, ey + 16 + oy), fill=(255, 255, 255, 200))
            if expr in ("sad", "cry"): d.ellipse(k(bx - 12, ey + 50, bx + 8, ey + 92), fill=(150, 205, 250, 230))
    d.ellipse(k(cx - 14, cy + 112, cx + 16, cy + 136), fill=(218, 150, 116, 255))
    my = cy + 190; lip = (176, 66, 70, 255)
    if mo == 0:
        if expr in ("smile", "laugh", "hope", "wow"): d.arc(k(cx - 54, my - 40, cx + 54, my + 30), 20, 160, fill=lip, width=9 * K)
        elif expr in ("sad", "cry"): d.arc(k(cx - 40, my - 2, cx + 40, my + 54), 200, 340, fill=lip, width=9 * K)
        else: d.line(k(cx - 32, my, cx + 32, my), fill=lip, width=9 * K)
    else:
        w = 46 if mo == 1 else 60; h = 24 if mo == 1 else 56
        d.ellipse(k(cx - w, my - 14, cx + w, my - 14 + h * 1.1), fill=(112, 26, 40, 255)); d.ellipse(k(cx - w * .55, my - 14 + h * .5, cx + w * .55, my - 14 + h * 1.05), fill=(235, 110, 120, 255))
        if mo == 2: d.rectangle(k(cx - w * .6, my - 12, cx + w * .6, my + 6), fill=(255, 255, 255, 255))
    return down(im)

# ------------------------------------------------------------------ foto de la abuela (marco de madera)
@lru_cache(2)
def abuela_foto(w=520, h=640):
    K = 2; im = ss(w + 40, h + 40, K); d = ImageDraw.Draw(im); k = lambda *v: tuple(int(x * K) for x in v)
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle(k(24, 30, w + 28, h + 30), 18 * K, fill=130); im.paste((20, 10, 6, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(12 * K)))
    d.rounded_rectangle(k(10, 10, w + 10, h + 10), 18 * K, fill=(150, 98, 60, 255)); d.rounded_rectangle(k(24, 24, w - 4, h - 4), 10 * K, fill=(112, 72, 44, 255))
    g = _grad(w - 56, h - 56, (255, 226, 190), (240, 188, 150)).convert("RGBA"); im.alpha_composite(g.resize(((w - 56) * K, (h - 56) * K)), k(32, 32)[:2]); d = ImageDraw.Draw(im)
    cx, cy = (w + 20) / 2, h * .46
    d.rounded_rectangle(k(cx - 190, cy + 150, cx + 190, h + 160), 120 * K, fill=(172, 140, 190, 255))            # cárdigan lila
    d.polygon([k(cx - 60, cy + 150)[:2], k(cx + 60, cy + 150)[:2], k(cx, cy + 250)[:2]], fill=(252, 246, 238, 255))
    d.rectangle(k(cx - 38, cy + 90, cx + 38, cy + 170), fill=(214, 164, 128, 255))
    for sx in (-1, 1): d.ellipse(k(cx + sx * 128 - 22, cy - 16, cx + sx * 128 + 22, cy + 52), fill=(222, 172, 136, 255))
    d.ellipse(k(cx - 8, cy - 214, cx + 8, cy - 214), fill=(0, 0, 0, 0))
    d.ellipse(k(cx - 64, cy - 232, cx + 64, cy - 150), fill=(226, 226, 232, 255)); d.ellipse(k(cx - 48, cy - 244, cx + 48, cy - 172), fill=(238, 238, 244, 255))  # moño
    d.ellipse(k(cx - 132, cy - 150, cx + 132, cy + 120), fill=(226, 176, 140, 255))
    d.pieslice(k(cx - 140, cy - 170, cx + 140, cy + 20), 180, 360, fill=(226, 226, 232, 255))
    for x0 in (-80, -30, 30, 80): d.ellipse(k(cx + x0 - 46, cy - 150, cx + x0 + 46, cy - 70), fill=(226, 226, 232, 255))
    cheek = (240, 140, 130, 150)
    d.ellipse(k(cx - 104, cy + 20, cx - 54, cy + 62), fill=cheek); d.ellipse(k(cx + 54, cy + 20, cx + 104, cy + 62), fill=cheek)
    for sx in (-1, 1):
        bx = cx + sx * 54; d.arc(k(bx - 24, cy - 40, bx + 24, cy + 6), 200, 340, fill=(70, 46, 40, 255), width=7 * K)
        d.ellipse(k(bx - 40, cy - 56, bx + 40, cy + 20), outline=(120, 90, 70, 255), width=5 * K)
    d.line(k(cx - 14, cy - 26, cx + 14, cy - 26), fill=(120, 90, 70, 255), width=5 * K)
    d.arc(k(cx - 52, cy + 22, cx + 52, cy + 82), 20, 160, fill=(176, 70, 76, 255), width=8 * K)
    d.arc(k(cx - 20, cy + 6, cx + 20, cy + 30), 20, 160, fill=(190, 140, 110, 255), width=5 * K)
    ring = Image.new("L", im.size, 255); rd = ImageDraw.Draw(ring); rd.rounded_rectangle(k(24, 24, w - 4, h - 4), 10 * K, fill=0)
    fr = ss(w + 40, h + 40, K); fd = ImageDraw.Draw(fr); fd.rounded_rectangle(k(10, 10, w + 10, h + 10), 18 * K, fill=(150, 98, 60, 255)); fd.rounded_rectangle(k(24, 24, w - 4, h - 4), 10 * K, outline=(112, 72, 44, 255), width=14 * K)
    inner = Image.new("L", im.size, 0); ImageDraw.Draw(inner).rounded_rectangle(k(24, 24, w - 4, h - 4), 10 * K, fill=255)
    out = ss(w + 40, h + 40, K); out.alpha_composite(im); keep = Image.new("RGBA", im.size, (0, 0, 0, 0)); keep.paste(im, (0, 0), inner)
    base = Image.new("RGBA", im.size, (0, 0, 0, 0)); base.alpha_composite(fr); base.alpha_composite(keep)
    return down(base)

# ------------------------------------------------------------------ sobre para el cielo
@lru_cache(4)
def sobre_cielo(w=860, h=560, sellado=1.0):
    K = 2; im = ss(w, h, K); d = ImageDraw.Draw(im); k = lambda *v: tuple(int(x * K) for x in v)
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle(k(14, 20, w - 4, h - 4), 14 * K, fill=120); im.paste((20, 10, 10, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(12)))
    d.rounded_rectangle(k(4, 4, w - 16, h - 16), 14 * K, fill=(246, 244, 252, 255), outline=(176, 190, 224, 255), width=5 * K)
    cxm = (w - 12) / 2
    d.polygon([k(8, 8)[:2], k(cxm, 270)[:2], k(w - 20, 8)[:2]], fill=(224, 230, 250, 255)); d.line([k(8, 8)[:2], k(cxm, 270)[:2], k(w - 20, 8)[:2]], fill=(176, 190, 224, 255), width=5 * K)
    for (x, y, r) in ((cxm - 40, 262, 34), (cxm, 244, 44), (cxm + 44, 262, 32)): d.ellipse(k(x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255), outline=(176, 190, 224, 255), width=3 * K)
    d.text(k(cxm, 386), "PARA LA ABUELA", font=font(F_ANTON, 76 * K), fill=(60, 66, 130, 255), anchor="mm"); d.text(k(cxm, 470), "Dirección: el cielo", font=font(F_AND, 44 * K), fill=(110, 110, 160, 255), anchor="mm")
    for (x, y, r) in ((w - 130, 80, 30), (110, 90, 20), (w - 220, 150, 14)): A.estrella(d, x * K, y * K, r * K, (255, 214, 84, 255))
    return down(im)

# ------------------------------------------------------------------ escenarios
@lru_cache(2)
def cuarto():
    im = _grad(W, H, (74, 54, 92), (236, 150, 96)).convert("RGBA"); d = ImageDraw.Draw(im); r = random.Random(3)
    d.rectangle((0, 280, W, 1260), fill=(196, 150, 120, 255))
    for x in range(0, W, 140): d.line((x, 280, x, 1260), fill=(184, 138, 108, 255), width=3)
    d.rounded_rectangle((250, 330, 830, 930), 26, fill=(236, 214, 186, 255))                       # ventana
    sky = _grad(540, 560, (92, 76, 140), (250, 170, 110)).convert("RGBA"); im.alpha_composite(sky, (270, 350)); d = ImageDraw.Draw(im)
    for i in range(10): x, y = r.randint(290, 790), r.randint(360, 560); d.ellipse((x, y, x + 5, y + 5), fill=(255, 250, 226, 255))
    d.ellipse((600, 700, 760, 860), fill=(255, 220, 150, 120)); d.ellipse((630, 730, 730, 830), fill=(255, 236, 190, 255))
    d.line((540, 350, 540, 910), fill=(236, 214, 186, 255), width=14); d.line((270, 630, 810, 630), fill=(236, 214, 186, 255), width=14)
    d.polygon([(150, 300), (300, 330), (300, 930), (150, 980)], fill=(230, 120, 120, 255)); d.polygon([(930, 300), (780, 330), (780, 930), (930, 980)], fill=(230, 120, 120, 255))   # cortinas
    d.rectangle((0, 1260, W, H), fill=(138, 92, 62, 255))
    for y in range(1260, H, 110): d.line((0, y, W, y), fill=(120, 78, 52, 255), width=4)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((-200, 200, 1280, 1700), fill=(255, 190, 110, 70)); im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120)))
    vg = Image.new("L", (W, H), 0); ImageDraw.Draw(vg).ellipse((-260, 100, 1340, 1800), fill=255); vg = vg.filter(ImageFilter.GaussianBlur(160)); dark = Image.new("RGBA", (W, H), (30, 14, 40, 140)); dark.putalpha(Image.eval(vg, lambda v: 140 - v * 140 // 255)); im.alpha_composite(dark)
    return im
def cuarto_blur(): return cuarto().filter(ImageFilter.GaussianBlur(8))

@lru_cache(2)
def madera():
    im = Image.new("RGBA", (W, H), (176, 120, 78, 255)); d = ImageDraw.Draw(im); r = random.Random(5)
    for y in range(-40, H, 150):
        d.rectangle((0, y, W, y + 150), fill=(170 + r.randint(-10, 10), 114 + r.randint(-8, 8), 74, 255)); d.line((0, y, W, y), fill=(120, 78, 50, 255), width=5)
        for _ in range(7): x = r.randint(0, W); d.line((x, y + 20, x + r.randint(90, 330), y + 22 + r.randint(-6, 6)), fill=(150, 98, 62, 255), width=3)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((-100, 300, 1180, 1620), fill=(255, 214, 140, 90)); im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(100)))
    vg = Image.new("L", (W, H), 0); ImageDraw.Draw(vg).ellipse((-200, 200, 1280, 1720), fill=255); vg = vg.filter(ImageFilter.GaussianBlur(150)); dark = Image.new("RGBA", (W, H), (30, 14, 20, 170)); dark.putalpha(Image.eval(vg, lambda v: 170 - v * 170 // 255)); im.alpha_composite(dark)
    return im

def cielo(T=0.0, dy=0.0):
    im = _grad(W, H, (40, 38, 96), (250, 160, 118)).convert("RGBA"); d = ImageDraw.Draw(im); r = random.Random(9)
    for i in range(70):
        x, y = r.randint(0, W), r.randint(-400, 1300); s = r.uniform(2, 6) * (1 + .4 * math.sin(T * 2 + i)); yy = y + dy * (.5 + (i % 3) * .25)
        if -10 < yy < H: d.ellipse((x - s, yy - s, x + s, yy + s), fill=(255, 250, 226, 255))
    for (x, y, sc) in ((140, 1300, 1.3), (760, 1180, 1.6), (420, 1500, 1.1), (900, 800, 1.2)):
        x += 20 * math.sin(T * .3 + x); y += dy * 1.4
        if y > H + 300: continue
        c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(c)
        for dx, dy, rr in ((-90, 10, 70), (-20, -20, 90), (70, 10, 76), (130, 24, 54)): cd.ellipse((x + dx * sc - rr * sc, y + dy * sc - rr * sc, x + dx * sc + rr * sc, y + dy * sc + rr * sc), fill=(255, 226, 214, 120))
        im.alpha_composite(c.filter(ImageFilter.GaussianBlur(14)))
    return im

# ------------------------------------------------------------------ A, caramelo, globo, bolsillo
def letra_a(d, x, y, h, izq=1.0, der=1.0, puente=1.0, caido=0.0, w=22, col=C.GR, tem=0.0, ox=0, oy=0):
    """A: dos palitos que se juntan arriba (techo) + puente en medio. caido>0: el palito derecho se desploma hacia afuera. Devuelve la punta del lápiz."""
    rnd = random.Random(int(x + y)); j = lambda: rnd.uniform(-tem, tem) * h * .03; hw = h * .38
    apex = (x, y); L = (x - hw, y + h); Rr = (x + hw, y + h)
    tip = None
    if izq > 0: tip = C.trazo(d, [(apex[0] + j(), apex[1] + j()), (L[0] + j(), L[1] + j())], izq, w, col, ox, oy)
    if der > 0:
        if caido > 0:
            top = (x + hw * (.15 + 1.1 * caido), y + h * (.05 + .55 * caido)); bot = (Rr[0] + hw * .15 * caido, Rr[1] - h * .08 * caido)
            tip = C.trazo(d, [top, bot], der, w, col, ox, oy)
        else: tip = C.trazo(d, [(apex[0] + j(), apex[1] + j()), (Rr[0] + j(), Rr[1] + j())], der, w, col, ox, oy)
    if puente > 0:
        yb = y + h * .64; xl = x - hw * .64; xr = x + hw * .64
        if caido > 0: xr = x + hw * .5
        tip = C.trazo(d, [(xl, yb + j()), (xr, yb + j())], puente, w, (214, 86, 60, 255) if col == C.GR else col, ox, oy)
    return tip

@lru_cache(2)
def caramelo(w=300, h=160):
    K = 2; im = ss(w, h, K); d = ImageDraw.Draw(im); k = lambda *v: tuple(int(x * K) for x in v)
    cx, cy = w / 2, h / 2
    d.polygon([k(cx - 100, cy)[:2], k(cx - 150, cy - 52)[:2], k(cx - 150, cy + 52)[:2]], fill=(200, 236, 214, 255)); d.polygon([k(cx + 100, cy)[:2], k(cx + 150, cy - 52)[:2], k(cx + 150, cy + 52)[:2]], fill=(200, 236, 214, 255))
    d.rounded_rectangle(k(cx - 112, cy - 56, cx + 112, cy + 56), 50 * K, fill=(96, 196, 150, 255), outline=(60, 150, 110, 255), width=4 * K)
    for i in range(-3, 4): d.line(k(cx + i * 30 - 20, cy - 50, cx + i * 30 + 20, cy + 50), fill=(236, 252, 244, 255), width=9 * K)
    d.ellipse(k(cx - 90, cy - 46, cx - 40, cy - 26), fill=(255, 255, 255, 120))
    return down(im)

def globo(w=420, h=720, sobre_=True):
    K = 2; im = ss(w, h, K); d = ImageDraw.Draw(im); k = lambda *v: tuple(int(x * K) for x in v)
    cx = w / 2
    d.ellipse(k(cx - 150, 20, cx + 150, 360), fill=(232, 70, 84, 255)); d.polygon([k(cx - 22, 352)[:2], k(cx + 22, 352)[:2], k(cx, 384)[:2]], fill=(206, 52, 68, 255))
    im = _ov(im, lambda o: (o.ellipse(k(cx - 110, 50, cx - 40, 180), fill=(255, 190, 196, 140)),)); d = ImageDraw.Draw(im)
    pts = [(cx + 10 * math.sin(i / 2.2), 384 + i * 12) for i in range(0, 20)]
    for a, b in zip(pts, pts[1:]): d.line(k(a[0], a[1], b[0], b[1]), fill=(250, 244, 230, 255), width=4 * K)
    return down(im), (cx + 10 * math.sin(19 / 2.2), 384 + 19 * 12)

def bolsillo(w=700, h=560):
    K = 2; im = ss(w, h, K); d = ImageDraw.Draw(im); k = lambda *v: tuple(int(x * K) for x in v)
    d.rounded_rectangle(k(0, 0, w, h), 60 * K, fill=TEE + (255,))
    for i in range(0, 10): d.rectangle(k(0, 20 + i * 60, w, 44 + i * 60), fill=TEE2 + (255,))
    d.rounded_rectangle(k(130, 150, w - 130, h + 40), 40 * K, fill=(70, 120, 176, 255), outline=(46, 88, 140, 255), width=6 * K)
    d.line(k(150, 190, w - 150, 190), fill=(46, 88, 140, 255), width=5 * K)
    return down(im)

def mano_emi(tool=None):
    """Manita de niño (más pequeña): reutiliza la mano anatómica de Marta, reducida; el tono de piel cálido."""
    h, T0 = C.mano_marta(); return h, T0
