"""Arte de «La tarea a las 9 de la noche»: cocina de noche/mañana, mamá (busto con 6 emociones), cuaderno con M's, reloj, goma, estallido de grito."""
import os, math, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter
from art import W, H, font, F_ANTON
import art_n8 as AN
INK = (29, 22, 48, 255)
SKIN = (226, 170, 130, 255); SKIN_S = (200, 142, 106, 255); SKIN_H = (242, 196, 160, 255)
HAIR = (62, 38, 32, 255); HAIR2 = (96, 62, 50, 255)
MOST = (226, 162, 52, 255); MOST_D = (190, 128, 30, 255); CREAM = (250, 240, 220, 255)
def _ss(w, h, fn, k=2):
    im = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); fn(d, k); return im.resize((w, h), Image.LANCZOS)
def _grad(w, h, c0, c1):
    g = Image.linear_gradient("L").resize((w, h)); return Image.composite(Image.new("RGB", (w, h), c1), Image.new("RGB", (w, h), c0), g).convert("RGBA")

# ------------------------------------------------------------------ cocina
@lru_cache(None)
def cocina(noche=True, lampara=True):
    if noche: im = _grad(W, 1280, (20, 24, 58), (44, 46, 92))
    else: im = _grad(W, 1280, (255, 226, 160), (255, 244, 214))
    im = im.crop((0, 0, W, 1280)); full = Image.new("RGBA", (W, H), (0, 0, 0, 255)); full.paste(im, (0, 0)); d = ImageDraw.Draw(full, "RGBA")
    tile = (255, 255, 255, 14) if noche else (200, 150, 90, 26)
    for y in range(760, 1250, 70):
        d.line((0, y, W, y), fill=tile, width=3)
        for x in range((y // 70 % 2) * 60, W, 120): d.line((x, y, x, y + 70), fill=tile, width=3)
    # ventana
    wx0, wy0, wx1, wy1 = 70, 330, 400, 700
    d.rounded_rectangle((wx0 - 22, wy0 - 22, wx1 + 22, wy1 + 22), 16, fill=(236, 226, 206, 255) if not noche else (170, 160, 150, 255))
    sky = (12, 14, 40, 255) if noche else (150, 210, 250, 255); d.rectangle((wx0, wy0, wx1, wy1), fill=sky)
    if noche:
        rr = random.Random(4)
        for _ in range(14): x, y = rr.randint(wx0 + 14, wx1 - 14), rr.randint(wy0 + 14, wy1 - 14); d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(255, 250, 220, 220))
        d.ellipse((250, 400, 340, 490), fill=(255, 240, 190, 255)); d.ellipse((276, 392, 360, 480), fill=sky)
    else:
        d.ellipse((220, 380, 320, 480), fill=(255, 226, 110, 255)); d.rounded_rectangle((120, 520, 260, 560), 20, fill=(255, 255, 255, 230)); d.rounded_rectangle((200, 490, 340, 535), 20, fill=(255, 255, 255, 230))
        d.rectangle((wx0, 650, wx1, wy1), fill=(120, 190, 120, 255))
    d.rectangle((wx0 + (wx1 - wx0) // 2 - 7, wy0, wx0 + (wx1 - wx0) // 2 + 7, wy1), fill=(236, 226, 206, 255) if not noche else (170, 160, 150, 255)); d.rectangle((wx0, (wy0 + wy1) // 2 - 7, wx1, (wy0 + wy1) // 2 + 7), fill=(236, 226, 206, 255) if not noche else (170, 160, 150, 255))
    # nevera
    fc = (226, 232, 240, 255) if not noche else (120, 128, 156, 255)
    d.rounded_rectangle((770, 430, 1040, 1262), 24, fill=fc, outline=INK, width=6); d.line((770, 760, 1040, 760), fill=INK, width=6)
    d.rounded_rectangle((986, 500, 1004, 700), 9, fill=INK); d.rounded_rectangle((986, 800, 1004, 960), 9, fill=INK)
    for i, (x, y, col) in enumerate(((820, 520, (226, 72, 74)), (900, 560, (80, 160, 220)), (830, 620, (250, 200, 50)))):
        d.rectangle((x, y, x + 70, y + 84), fill=(255, 252, 240, 255), outline=INK, width=4); d.ellipse((x + 20, y + 18, x + 50, y + 48), fill=col)
    # estante con planta
    d.rounded_rectangle((90, 880, 400, 902), 8, fill=(150, 100, 64, 255)); d.rounded_rectangle((150, 820, 214, 882), 10, fill=(196, 104, 70, 255))
    for a in (-35, 0, 35): d.polygon([(182, 826), (182 + 46 * math.sin(math.radians(a)) - 12, 826 - 70 * math.cos(math.radians(a))), (182 + 46 * math.sin(math.radians(a)) + 12, 826 - 70 * math.cos(math.radians(a)))], fill=(86, 160, 100, 255))
    # mesa
    d.rectangle((0, 1262, W, H), fill=(150, 94, 58, 255)); d.rectangle((0, 1262, W, 1280), fill=(112, 68, 40, 255))
    for x in range(0, W, 180): d.line((x, 1280, x + 40, H), fill=(128, 78, 48, 120), width=4)
    d.polygon([(0, 1330), (W, 1330), (W + 20, H), (-20, H)], fill=(222, 112, 98, 255) if noche else (240, 150, 120, 255))
    for gx in range(-2, 14): d.polygon([(gx * 90, 1330), (gx * 90 + 22, 1330), (gx * 90 + 22 - (gx - 6) * 9, H), (gx * 90 - (gx - 6) * 9, H)], fill=(255, 214, 200, 46))
    for gy in range(1360, H, 110): d.rectangle((0, gy, W, gy + 20), fill=(255, 214, 200, 40))
    if lampara:
        d.line((540, 0, 540, 220), fill=INK, width=6); d.polygon([(420, 340), (660, 340), (610, 220), (470, 220)], fill=MOST, outline=INK); d.rectangle((420, 336, 660, 350), fill=MOST_D)
        d.ellipse((500, 336, 580, 380), fill=(255, 244, 190, 255))
    if noche and lampara:
        o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(o); od.polygon([(500, 360), (580, 360), (960, 1330), (120, 1330)], fill=(255, 214, 120, 46))
        o = o.filter(ImageFilter.GaussianBlur(34)); full.alpha_composite(o)
        import numpy as np
        yy, xx = np.mgrid[0:H // 8, 0:W // 8]; g = np.clip(1 - np.sqrt(((xx * 8 - 540) / 760.0) ** 2 + ((yy * 8 - 1500) / 520.0) ** 2), 0, 1) ** 1.5
        gl = np.zeros((H // 8, W // 8, 4), dtype=np.uint8); gl[..., 0] = 255; gl[..., 1] = 206; gl[..., 2] = 120; gl[..., 3] = (g * 92).astype(np.uint8)
        full.alpha_composite(Image.fromarray(gl, "RGBA").resize((W, H), Image.BILINEAR))
    return full
def reloj(c, x, y, r, hh, mm, sombra=True):
    d = ImageDraw.Draw(c, "RGBA"); d.ellipse((x - r - 8, y - r - 8, x + r + 8, y + r + 8), fill=INK); d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 252, 240, 255))
    for i in range(12):
        a = math.radians(i * 30 - 90); d.line((x + math.cos(a) * r * .82, y + math.sin(a) * r * .82, x + math.cos(a) * r * .94, y + math.sin(a) * r * .94), fill=INK, width=max(3, int(r / 14)))
    am = math.radians(mm * 6 - 90); ah = math.radians((hh % 12) * 30 + mm * .5 - 90)
    d.line((x, y, x + math.cos(ah) * r * .5, y + math.sin(ah) * r * .5), fill=INK, width=max(5, int(r / 8))); d.line((x, y, x + math.cos(am) * r * .78, y + math.sin(am) * r * .78), fill=(226, 72, 74, 255), width=max(4, int(r / 11)))
    d.ellipse((x - r / 12, y - r / 12, x + r / 12, y + r / 12), fill=INK)

# ------------------------------------------------------------------ mamá (busto 800x940, cabeza en (400,380))
@lru_cache(64)
def mama(mood="calma", mo=0):
    cw, ch = 800, 940; cx, cy, R = 400, 380, 205
    def f(d, k):
        kk = lambda *v: tuple(int(x * k) for x in v)
        d.rounded_rectangle(kk(70, 700, 730, 1120), 150 * k, fill=MOST); d.rounded_rectangle(kk(70, 700, 730, 1120), 150 * k, outline=INK, width=6 * k)
        d.polygon([kk(300, 700)[:2], kk(500, 700)[:2], kk(400, 840)[:2]], fill=CREAM); d.line(kk(300, 700, 400, 840), fill=INK, width=5 * k); d.line(kk(500, 700, 400, 840), fill=INK, width=5 * k)
        d.line(kk(400, 840, 400, 940), fill=MOST_D, width=6 * k)
        d.rounded_rectangle(kk(520, 800, 640, 880), 10 * k, fill=(255, 255, 255, 255), outline=INK, width=4 * k); d.rectangle(kk(534, 812, 580, 836), fill=(226, 72, 74, 255)); d.line(kk(534, 856, 626, 856), fill=(170, 170, 190, 255), width=5 * k)
        d.line(kk(560, 700, 580, 800), fill=(226, 72, 74, 255), width=5 * k)
        d.rectangle(kk(346, 560, 454, 730), fill=SKIN_S)
        d.ellipse(kk(cx - 150, cy - R - 20, cx + 150, cy + 60), fill=HAIR)                       # pelo de atrás
        d.ellipse(kk(cx + 70, cy - R - 100, cx + 210, cy - R + 40), fill=HAIR); d.arc(kk(cx + 86, cy - R - 86, cx + 194, cy - R + 26), 200, 300, fill=HAIR2, width=7 * k)  # moño
        for sx in (-1, 1): d.ellipse(kk(cx + sx * R - 36, cy - 8, cx + sx * R + 36, cy + 80), fill=SKIN, outline=SKIN_S, width=3 * k)
        d.ellipse(kk(cx - R, cy - R + 20, cx + R, cy + R + 20), fill=SKIN)
        top = cy - R + 20
        d.pieslice(kk(cx - R - 8, top - 24, cx + R + 8, cy + 40), 180, 360, fill=HAIR)
        d.polygon([kk(cx - R + 4, top + 100)[:2], kk(cx - 20, top - 6)[:2], kk(cx + 40, top + 30)[:2], kk(cx + 120, top + 88)[:2], kk(cx + 30, top + 40)[:2], kk(cx - 100, top + 96)[:2]], fill=HAIR)
        d.arc(kk(cx - 170, top - 14, cx + 150, top + 200), 205, 280, fill=HAIR2, width=8 * k)
        for sx, dy in ((-1, 0), (1, 10)): d.line(kk(cx + sx * (R - 8), top + 100, cx + sx * (R - 34), top + 230 + dy), fill=HAIR, width=14 * k)
        cheek = (240, 130, 120, 110); o = Image.new("RGBA", (cw * k, ch * k), (0, 0, 0, 0)); od = ImageDraw.Draw(o)
        od.ellipse(kk(cx - 170, cy + 100, cx - 90, cy + 156), fill=cheek); od.ellipse(kk(cx + 90, cy + 100, cx + 170, cy + 156), fill=cheek); d.bitmap((0, 0), o.split()[3].point(lambda v: 255 if v else 0), fill=None) if False else None
        im_ = d._image; im_.alpha_composite(o)
        ey = cy + 40; ex = 88; brow = {"calma": (0, 0), "cansada": (-10, -2), "grita": (22, 6), "pena": (-20, 4), "llora": (-22, 2), "sonrie": (-4, -6)}[mood]
        for sx in (-1, 1):
            bx = cx + sx * ex; a, lift = brow; y0 = ey - 70 - lift; xin, xout = bx - sx * 40, bx + sx * 52
            d.line(kk(xin, y0 + a, xout, y0 - a), fill=HAIR, width=15 * k)
            if mood in ("cansada",):
                d.ellipse(kk(bx - 40, ey - 36, bx + 40, ey + 36), fill=(255, 255, 255, 255), outline=INK, width=4 * k); d.ellipse(kk(bx - 18, ey - 10, bx + 18, ey + 30), fill=INK)
                d.pieslice(kk(bx - 44, ey - 42, bx + 44, ey + 40), 180, 360, fill=SKIN); d.arc(kk(bx - 42, ey - 42, bx + 42, ey + 40), 190, 350, fill=INK, width=6 * k); d.line(kk(bx - 42, ey - 2, bx + 42, ey - 2), fill=INK, width=6 * k)
                d.arc(kk(bx - 44, ey + 28, bx + 44, ey + 66), 20, 160, fill=(150, 100, 140, 255), width=8 * k)
            elif mood == "grita":
                d.ellipse(kk(bx - 40, ey - 40, bx + 40, ey + 40), fill=(255, 255, 255, 255), outline=INK, width=5 * k); d.ellipse(kk(bx - 14, ey - 14, bx + 14, ey + 18), fill=INK)
            elif mood == "sonrie":
                d.arc(kk(bx - 40, ey - 30, bx + 40, ey + 36), 200, 340, fill=INK, width=9 * k)
            else:
                d.ellipse(kk(bx - 38, ey - 38, bx + 38, ey + 38), fill=(255, 255, 255, 255), outline=INK, width=5 * k); d.ellipse(kk(bx - 17, ey - 14, bx + 17, ey + 24), fill=INK); d.ellipse(kk(bx - 6, ey - 8, bx + 6, ey + 4), fill=(255, 255, 255, 255))
                if mood in ("pena", "llora"): d.arc(kk(bx - 36, ey - 34, bx + 36, ey + 34), 200, 340, fill=(180, 120, 130, 255), width=5 * k)
        my = cy + 150
        if mood == "calma": d.arc(kk(cx - 50, my - 20, cx + 50, my + 30), 20, 160, fill=INK, width=8 * k)
        elif mood == "cansada": d.line(kk(cx - 38, my + 6, cx + 38, my + 8), fill=INK, width=8 * k)
        elif mood == "sonrie": d.pieslice(kk(cx - 60, my - 30, cx + 60, my + 50), 0, 180, fill=(120, 30, 46, 255), outline=INK, width=6 * k)
        elif mood == "grita":
            m = (30, 56, 80)[min(2, mo)]; d.ellipse(kk(cx - 54, my - 16, cx + 54, my + m), fill=(120, 30, 46, 255), outline=INK, width=7 * k)
            d.ellipse(kk(cx - 28, my + m * .5, cx + 28, my + m - 4), fill=(225, 100, 110, 255))
        else:
            d.arc(kk(cx - 44, my - 4, cx + 44, my + 50), 200, 340, fill=INK, width=8 * k)
    return _ss(cw, ch, f)
def mama_manos_pecho():
    def f(d, k):
        kk = lambda *v: tuple(int(x * k) for x in v)
        d.rounded_rectangle(kk(250, 60, 560, 220), 70 * k, fill=MOST, outline=INK, width=6 * k)
        d.ellipse(kk(300, 0, 420, 130), fill=SKIN, outline=SKIN_S, width=4 * k); d.ellipse(kk(380, 20, 500, 150), fill=SKIN, outline=SKIN_S, width=4 * k)
        for x in (320, 360, 400): d.line(kk(x, 20, x + 6, 70), fill=SKIN_S, width=3 * k)
    return _ss(800, 240, f)

# ------------------------------------------------------------------ cuaderno con M's
M_ROWS = [(260, 1.0, -4), (480, 1.0, 5), (700, 1.0, -7), (920, 1.0, 3)]
def cuaderno_m(w=900, h=1100, filas=4, gris=0.0, ultima_chueca=True, borrando=None, num_frente=None):
    """Cuaderno con filas de M's manuscritas. gris 0..1 = cuánto papel borrado (manchas). borrando: (fila, u) para animar goma."""
    im = AN.cuaderno(w, h).copy(); f = AN.hand(210); sp = (h - 200) / max(1, filas)
    rr = random.Random(5)
    if gris > 0:
        sm = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sd = ImageDraw.Draw(sm)
        for _ in range(int(26 * gris)): x, y, r = rr.randint(120, w - 90), rr.randint(150, h - 90), rr.randint(60, 150); sd.ellipse((x - r, y - r // 2, x + r, y + r // 2), fill=(110, 110, 120, int(38 * gris + 10)))
        sm = sm.filter(ImageFilter.GaussianBlur(26)); im.alpha_composite(sm)
    for i in range(filas):
        y = 190 + i * sp + sp * .5; ang = (-1) ** i * (3 + i * 2.5); tx = 140 + rr.randint(-10, 10)
        for j in range(3 if i < filas - 1 or not ultima_chueca else 1):
            t = Image.new("RGBA", (260, 260), (0, 0, 0, 0)); ImageDraw.Draw(t).text((130, 150), "M", font=f, fill=(60, 80, 150, 255 if i == filas - 1 and j == 0 else 190), anchor="mm")
            t = t.rotate(ang + j * 3, resample=Image.BICUBIC); im.alpha_composite(t, (int(tx + j * 230 - 130 + 60), int(y - 130)))
    return im
@lru_cache(None)
def goma(sz=240):
    def f(d, k):
        s = sz * k; d.polygon([(s * .14, s * .62), (s * .5, s * .22), (s * .9, s * .52), (s * .54, s * .92)], fill=(250, 150, 170, 255), outline=INK, width=int(6 * k))
        d.polygon([(s * .5, s * .22), (s * .9, s * .52), (s * .78, s * .62), (s * .38, s * .32)], fill=(255, 255, 255, 255), outline=INK, width=int(6 * k))
    return _ss(sz, sz, f)
def estallido(n=16, r0=300, r1=470, col=(226, 72, 74, 255)):
    sz = int(r1 * 2 + 20); im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im); pts = []
    for i in range(n * 2): a = i * math.pi / n; r = r1 if i % 2 == 0 else r0; pts.append((sz / 2 + r * math.cos(a), sz / 2 + r * math.sin(a)))
    d.polygon(pts, fill=col, outline=INK); return im
def estrella_med(sz=300):
    def f(d, k):
        s = sz * k; cx = cy = s / 2; pts = []
        for i in range(10): a = -math.pi / 2 + i * math.pi / 5; r = s * .46 if i % 2 == 0 else s * .2; pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        d.polygon(pts, fill=(255, 214, 84, 255), outline=INK); d.line(pts + [pts[0]], fill=INK, width=int(7 * k))
    return _ss(sz, sz, f)
def corazon(c, x, y, s, col=(236, 90, 120, 255), alpha=255):
    d = ImageDraw.Draw(c, "RGBA"); pts = [(x + s * math.sin(t) ** 3, y - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in [j / 30 * 2 * math.pi for j in range(31)]]
    d.polygon(pts, fill=col[:3] + (alpha,))
if __name__ == "__main__":
    sh = Image.new("RGB", (2400, 1500), (60, 60, 80))
    for i, m in enumerate(("calma", "cansada", "grita", "pena", "llora", "sonrie")): x = (i % 3) * 800; y = (i // 3) * 940; im = mama(m, 2 if m == "grita" else 0); sh.paste(im, (x, y), im)
    sh.resize((1600, 1000)).save("tmp_dn9/sheet_mama.jpg", quality=88)
    cc = cocina(True).convert("RGB"); cc.resize((540, 960)).save("tmp_dn9/sheet_cocina.jpg"); cocina(False).convert("RGB").resize((540, 960)).save("tmp_dn9/sheet_cocina_d.jpg")
    cn = cuaderno_m(900, 1100, 4, .8); cn.save("tmp_dn9/sheet_cuad.png"); print("ok")
