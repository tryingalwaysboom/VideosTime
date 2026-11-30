import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

W, H = 1080, 1920
FD = "/home/claude/fonts/"
rng = np.random.default_rng(3)


def fred(size, w=700):
    f = ImageFont.truetype(FD + "Fredoka", size)
    f.set_variation_by_axes([w, 100])
    return f


def mask_ellipse(box, S):
    m = Image.new("L", S, 0)
    ImageDraw.Draw(m).ellipse(box, fill=255)
    return m


def hand_mask(d, x, y, sx, fill):
    d.ellipse((x - 58, y - 40, x + 58, y + 56), fill=fill)
    for k in range(4):
        fx = x - 42 + k * 28
        fy = y - 44 + abs(k - 1.5) * 7
        d.ellipse((fx - 16, fy - 22, fx + 16, fy + 18), fill=fill)
    tx = x + sx * 54
    d.ellipse((tx - 20, y - 6, tx + 20, y + 30), fill=fill)


def hand_details(d, x, y, sx, line, nail, w=3):
    for k in range(3):
        fx = x - 28 + k * 28
        d.line((fx, y - 34, fx, y - 12), fill=line, width=w)
    for k in range(4):
        fx = x - 42 + k * 28
        fy = y - 56 + abs(k - 1.5) * 7
        d.ellipse((fx - 7, fy - 4, fx + 7, fy + 6), fill=nail)
    d.arc((x - 30, y - 6, x + 30, y + 30), 200, 340, fill=line, width=w)


def blanket_details(d, line, light, bow):
    d.arc((330, 900, 620, 1190), 195, 245, fill=line, width=5)
    d.arc((600, 960, 860, 1220), 290, 340, fill=line, width=5)
    d.arc((300, 690, 900, 890), 10, 170, fill=light, width=8)
    for k in range(13):
        a = 15 + k * 12.5
        import math
        cx = 600 + 290 * math.cos(math.radians(a))
        cy = 790 + 92 * math.sin(math.radians(a))
        d.line((cx - 6, cy, cx + 6, cy), fill=line, width=4)
    d.polygon([(600, 905), (545, 875), (545, 935)], fill=bow)
    d.polygon([(600, 905), (655, 875), (655, 935)], fill=bow)
    d.ellipse((585, 890, 615, 920), fill=bow)


def hood_ears(d, fill, inner, outline=None, w=0):
    for cx in (330, 870):
        d.ellipse((cx - 85, 95, cx + 85, 265), fill=fill, outline=outline, width=w)
        d.ellipse((cx - 50, 130, cx + 50, 230), fill=inner)


def face_details(d, line, lash, w=4):
    for sx, (x, y) in zip((-1, 1), GEO["eyes"]):
        d.arc((x - 46, y - 62, x + 46, y - 10), 205, 335, fill=line, width=w + 1)
        for k in range(3):
            bx = x + sx * (30 + k * 9)
            by = y - 40 + k * 8
            d.line((bx, by, bx + sx * 16, by - 12 + k * 3), fill=lash, width=w)
        d.arc((x - 40, y - 108, x + 40, y - 70), 200, 340, fill=(lash[0], lash[1], lash[2], 90), width=w + 2)
    for (ex0, ey0, ex1, ey1), sx in zip(GEO["ears"], (-1, 1)):
        d.arc((ex0 + 18, ey0 + 22, ex1 - 18, ey1 - 22), 90 - sx * 80, 270 - sx * 80, fill=line, width=w)
    for k, (dx, ang) in enumerate([(-22, 200), (0, 230), (22, 260)]):
        d.arc((560 + dx, 165, 640 + dx, 245), ang, ang + 200, fill=(150, 105, 80), width=8)


# ---------- generic baby geometry (in a 1200x1200 canvas) ----------
GEO = dict(
    blanket_body=(220, 560, 980, 1180),
    hood=(250, 120, 950, 820),
    face=(330, 220, 870, 740),
    ears=[(300, 430, 390, 560), (810, 430, 900, 560)],
    eyes=[(470, 450), (730, 450)],
    cheeks=[(420, 560), (780, 560)],
    nose=(600, 545),
    mouth=(600, 615),
    hands=[(490, 760), (710, 760)],
    flap=(300, 700, 900, 880),
)


def baby_kawaii():
    S = (1200, 1200)
    im = Image.new("RGBA", S, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bl, bl2, sk, sk2 = (186, 226, 214), (214, 240, 232), (255, 222, 200), (255, 205, 182)
    d.ellipse(GEO["blanket_body"], fill=bl)
    hood_ears(d, bl, (255, 205, 210))
    d.ellipse(GEO["hood"], fill=bl)
    d.ellipse((290, 160, 910, 780), fill=bl2)
    for e in GEO["ears"]:
        d.ellipse(e, fill=sk2)
    d.ellipse(GEO["face"], fill=sk)
    d.ellipse((380, 240, 820, 520), fill=(255, 232, 214))
    d.ellipse(GEO["flap"], fill=bl2)
    blanket_details(d, (150, 200, 186), (235, 250, 245), (255, 170, 190))
    for sx, (x, y) in zip((1, -1), GEO["hands"]):
        hand_mask(d, x, y, sx, sk)
        hand_details(d, x, y, sx, (240, 180, 160), (255, 236, 228))
    for x, y in GEO["cheeks"]:
        d.ellipse((x - 60, y - 34, x + 60, y + 34), fill=(255, 170, 175))
    for x, y in GEO["eyes"]:
        d.ellipse((x - 42, y - 50, x + 42, y + 50), fill=(70, 50, 70))
        d.ellipse((x - 26, y - 38, x + 2, y - 10), fill=(255, 255, 255))
        d.ellipse((x + 10, y + 12, x + 24, y + 26), fill=(255, 255, 255))
    x, y = GEO["nose"]
    d.ellipse((x - 14, y - 9, x + 14, y + 9), fill=(240, 170, 150))
    x, y = GEO["mouth"]
    d.chord((x - 34, y - 26, x + 34, y + 30), 0, 180, fill=(230, 100, 120))
    d.ellipse((x - 18, y + 6, x + 18, y + 26), fill=(255, 150, 160))
    face_details(d, (235, 175, 160), (70, 50, 70))
    return im.resize((600, 600), Image.LANCZOS)


def wc_layer(mask, color, S, rough=6, edge=0.5, alpha=0.85):
    noise = Image.fromarray((rng.random((S[1] // 4, S[0] // 4)) * 255).astype(np.uint8)).resize(S, Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))
    m = np.asarray(mask.filter(ImageFilter.GaussianBlur(rough)), np.float32) / 255
    n = np.asarray(noise, np.float32) / 255
    m2 = np.clip((m + (n - 0.5) * 0.5 - 0.5) * 6 + 0.5, 0, 1)
    er = np.asarray(Image.fromarray((m2 * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    ring = np.clip(m2 - er, 0, 1)
    tex = 0.97 + 0.12 * (np.asarray(noise.filter(ImageFilter.GaussianBlur(2)), np.float32) / 255 - 0.5)
    c = np.array(color, np.float32)[None, None] * tex[..., None]
    c = c * (1 - edge * 0.25 * ring[..., None])
    a = np.clip(m2 * alpha * (0.85 + 0.3 * ring), 0, 1)
    out = np.dstack([np.clip(c, 0, 255), a * 255]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def baby_watercolor():
    S = (1200, 1200)
    im = Image.new("RGBA", S, (0, 0, 0, 0))
    def E(box):
        return mask_ellipse(box, S)
    def un(*ms):
        r = ms[0]
        for m in ms[1:]:
            r = ImageChops.lighter(r, m)
        return r
    em = Image.new("L", S, 0)
    hood_ears(ImageDraw.Draw(em), 255, 255)
    im.alpha_composite(wc_layer(un(E(GEO["blanket_body"]), E(GEO["hood"]), em), (176, 208, 230), S))
    im2 = Image.new("L", S, 0)
    ImageDraw.Draw(im2).ellipse((280, 130, 380, 230), fill=255)
    ImageDraw.Draw(im2).ellipse((820, 130, 920, 230), fill=255)
    im.alpha_composite(wc_layer(im2, (240, 200, 205), S, rough=4, alpha=0.8))
    im.alpha_composite(wc_layer(E(GEO["flap"]), (205, 226, 240), S, alpha=0.8))
    for e in GEO["ears"]:
        im.alpha_composite(wc_layer(E(e), (246, 200, 175), S))
    im.alpha_composite(wc_layer(E(GEO["face"]), (255, 226, 206), S, alpha=1.0))
    hm = Image.new("L", S, 0)
    hd = ImageDraw.Draw(hm)
    for sx, (x, y) in zip((1, -1), GEO["hands"]):
        hand_mask(hd, x, y, sx, 255)
    im.alpha_composite(wc_layer(hm, (252, 214, 192), S, rough=3, alpha=1.0))
    blush = Image.new("RGBA", S, (0, 0, 0, 0))
    bd = ImageDraw.Draw(blush)
    for x, y in GEO["cheeks"]:
        bd.ellipse((x - 70, y - 40, x + 70, y + 40), fill=(240, 130, 130, 120))
    im.alpha_composite(blush.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(im)
    pen = (110, 80, 70, 230)
    d.arc(GEO["face"], 0, 360, fill=pen, width=5)
    d.arc(GEO["hood"], 195, 345, fill=pen, width=5)
    d.arc(GEO["blanket_body"], 20, 160, fill=pen, width=5)
    d.arc(GEO["flap"], 0, 180, fill=pen, width=4)
    for x, y in GEO["eyes"]:
        d.ellipse((x - 30, y - 36, x + 30, y + 36), fill=(70, 55, 60))
        d.ellipse((x - 18, y - 26, x + 0, y - 8), fill=(255, 255, 255))
        d.arc((x - 40, y - 50, x + 40, y - 10), 200, 340, fill=pen, width=5)
    x, y = GEO["nose"]
    d.arc((x - 16, y - 8, x + 16, y + 14), 20, 160, fill=pen, width=5)
    x, y = GEO["mouth"]
    d.arc((x - 30, y - 22, x + 30, y + 18), 20, 160, fill=(190, 90, 100, 255), width=7)
    blanket_details(d, (120, 140, 165, 200), (230, 240, 250, 200), (232, 150, 150, 230))
    for sx, (x, y) in zip((1, -1), GEO["hands"]):
        hand_details(d, x, y, sx, (170, 120, 105, 220), (255, 236, 228, 230))
    face_details(d, pen, (80, 60, 60))
    return im.resize((600, 600), Image.LANCZOS)


def baby_anime():
    S = (1200, 1200)
    im = Image.new("RGBA", S, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    OL = (55, 35, 55)
    bl, blS, sk, skS = (255, 214, 120), (240, 176, 80), (255, 226, 206), (246, 190, 170)
    d.ellipse(GEO["blanket_body"], fill=bl, outline=OL, width=12)
    hood_ears(d, bl, (255, 190, 170), OL, 12)
    d.ellipse(GEO["hood"], fill=bl, outline=OL, width=12)
    d.chord((250, 120, 950, 820), 20, 160, fill=blS)
    for e in GEO["ears"]:
        d.ellipse(e, fill=sk, outline=OL, width=10)
    d.ellipse(GEO["face"], fill=sk, outline=OL, width=12)
    d.chord((340, 230, 860, 730), 30, 150, fill=skS)
    d.ellipse((350, 245, 850, 700), fill=sk)
    d.ellipse(GEO["flap"], fill=(255, 236, 180), outline=OL, width=10)
    blanket_details(d, OL, (255, 250, 220), (255, 120, 150))
    for sx, (x, y) in zip((1, -1), GEO["hands"]):
        hand_mask(d, x, y, sx, OL)
    for sx, (x, y) in zip((1, -1), GEO["hands"]):
        hm = Image.new("L", S, 0)
        hand_mask(ImageDraw.Draw(hm), x, y, sx, 255)
        hm = hm.filter(ImageFilter.MinFilter(13))
        im.paste(Image.new("RGBA", S, sk + (255,)), (0, 0), hm)
        hand_details(d, x, y, sx, OL, (255, 240, 236), w=5)
    for x, y in GEO["cheeks"]:
        for k in range(3):
            d.line((x - 40 + k * 28, y + 16, x - 24 + k * 28, y - 14), fill=(240, 120, 130), width=7)
    for x, y in GEO["eyes"]:
        d.ellipse((x - 52, y - 66, x + 52, y + 60), fill=OL)
        d.ellipse((x - 42, y - 50, x + 42, y + 50), fill=(90, 150, 230))
        d.chord((x - 42, y - 50, x + 42, y + 50), 0, 180, fill=(140, 200, 255))
        d.ellipse((x - 22, y - 22, x + 22, y + 26), fill=(30, 30, 60))
        d.ellipse((x - 34, y - 44, x - 4, y - 14), fill=(255, 255, 255))
        d.ellipse((x + 12, y + 14, x + 26, y + 28), fill=(255, 255, 255))
        d.line((x + 40, y - 52, x + 66, y - 70), fill=OL, width=9)
    x, y = GEO["nose"]
    d.line((x - 6, y, x + 6, y), fill=OL, width=6)
    x, y = GEO["mouth"]
    d.chord((x - 30, y - 22, x + 30, y + 30), 0, 180, fill=(220, 80, 100), outline=OL, width=7)
    face_details(d, OL, OL, w=5)
    return im.resize((600, 600), Image.LANCZOS)


def bg_kawaii():
    y = np.linspace(0, 1, H)[:, None, None]
    img = np.array([255, 236, 240]) * (1 - y) + np.array([214, 232, 255]) * y
    im = Image.fromarray(np.broadcast_to(img, (H, W, 3)).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    for cx, cy, s in [(160, 720, 1.0), (900, 860, 0.8), (780, 640, 0.6)]:
        for dx, dy, r in [(-60, 0, 55), (0, -30, 70), (65, 0, 55), (0, 20, 60)]:
            d.ellipse((cx + dx * s - r * s, cy + dy * s - r * s, cx + dx * s + r * s, cy + dy * s + r * s), fill=(255, 255, 255))
    for x, yy in [(120, 1060), (960, 1140), (300, 600), (820, 1300), (90, 1400)]:
        d.regular_polygon((x, yy, 22), 5, rotation=18, fill=(255, 214, 120))
    d.rounded_rectangle((180, 1480, 900, 1560), 40, fill=(255, 255, 255, 180))
    return im


def bg_watercolor():
    base = np.full((H, W, 3), (250, 244, 233), np.float32)
    n = rng.random((H // 3, W // 3)).astype(np.float32)
    paper = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H)).filter(ImageFilter.GaussianBlur(1)), np.float32) / 255
    base *= (0.94 + 0.08 * paper)[..., None]
    im = Image.fromarray(base.astype(np.uint8)).convert("RGBA")
    S = (W, H)
    im.alpha_composite(wc_layer(mask_ellipse((-200, 1250, 1300, 2200), S), (232, 200, 170), S, rough=20, alpha=0.6))
    im.alpha_composite(wc_layer(mask_ellipse((60, 560, 420, 900), S), (200, 222, 236), S, rough=12, alpha=0.6))
    im.alpha_composite(wc_layer(mask_ellipse((700, 600, 1000, 860), S), (246, 210, 200), S, rough=12, alpha=0.5))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((80, 580, 400, 880), 30, outline=(120, 95, 80), width=4)
    d.line((240, 580, 240, 880), fill=(120, 95, 80), width=3)
    return im


def bg_anime():
    y = np.linspace(0, 1, H)[:, None, None]
    img = np.array([255, 196, 150]) * (1 - y) + np.array([255, 120, 160]) * y
    im = Image.fromarray(np.broadcast_to(img, (H, W, 3)).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    cx, cy = 540, 1050
    for k in range(24):
        a0 = k * 15
        d.pieslice((cx - 1600, cy - 1600, cx + 1600, cy + 1600), a0, a0 + 7, fill=(255, 255, 255, 40))
    for x, yy, r in [(140, 700, 18), (940, 800, 24), (200, 1300, 14), (880, 1350, 20)]:
        d.regular_polygon((x, yy, r), 4, rotation=45, fill=(255, 255, 255))
    return im


def hud(fr, style):
    d = ImageDraw.Draw(fr)
    f, f2 = fred(26, 600), fred(46, 700)
    vals = [("Edad", "0 días"), ("Dueños", "0"), ("Dinero", "?"), ("Felicidad", "?")]
    if style == "kawaii":
        d.rounded_rectangle((80, 210, 1000, 340), 44, fill=(255, 255, 255, 235))
        tc, lc = (90, 70, 110), (170, 150, 180)
    elif style == "watercolor":
        d.rounded_rectangle((80, 210, 1000, 340), 20, fill=(255, 252, 245, 230), outline=(140, 110, 95), width=4)
        tc, lc = (95, 70, 60), (160, 130, 115)
    else:
        d.rounded_rectangle((80, 210, 1000, 340), 26, fill=(255, 255, 255), outline=(55, 35, 55), width=8)
        tc, lc = (55, 35, 55), (150, 110, 140)
    for i, (l, v) in enumerate(vals):
        x = 110 + i * 230
        d.text((x, 228), l, font=f, fill=lc)
        d.text((x, 262), v, font=f2, fill=tc)


def subtitle(fr, style, words, active):
    d = ImageDraw.Draw(fr)
    f = fred(82, 700)
    ws = [f.getbbox(w)[2] - f.getbbox(w)[0] for w in words]
    x = (W - sum(ws) - 24 * (len(ws) - 1)) / 2
    y = 520
    for i, (w, wd) in enumerate(zip(words, ws)):
        if style == "kawaii":
            if i == active:
                d.rounded_rectangle((x - 14, y - 6, x + wd + 14, y + 104), 30, fill=(255, 150, 190))
                d.text((x, y), w, font=f, fill=(255, 255, 255))
            else:
                d.text((x, y), w, font=f, fill=(255, 255, 255), stroke_width=8, stroke_fill=(200, 140, 180))
        elif style == "watercolor":
            if i == active:
                d.text((x, y), w, font=f, fill=(214, 120, 90))
            else:
                d.text((x, y), w, font=f, fill=(95, 70, 60))
        else:
            if i == active:
                d.rounded_rectangle((x - 14, y - 6, x + wd + 14, y + 104), 16, fill=(255, 230, 60), outline=(55, 35, 55), width=7)
                d.text((x, y), w, font=f, fill=(55, 35, 55))
            else:
                d.text((x, y), w, font=f, fill=(255, 255, 255), stroke_width=10, stroke_fill=(55, 35, 55))
        x += wd + 24


def make(style):
    if style == "kawaii":
        fr, b = bg_kawaii(), baby_kawaii()
    elif style == "watercolor":
        fr, b = bg_watercolor(), baby_watercolor()
    else:
        fr, b = bg_anime(), baby_anime()
    b = b.resize((820, 820), Image.LANCZOS)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((300, 1500, 780, 1580), fill=(80, 40, 60, 70))
    fr.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
    fr.alpha_composite(b, (130, 760))
    hud(fr, style)
    subtitle(fr, style, ["TÚ", "DECIDES", "SU", "VIDA"], 3)
    return fr.convert("RGB")


if __name__ == "__main__":
    for i, s in enumerate(["kawaii", "watercolor", "anime"], 1):
        make(s).save(f"/home/claude/vida/estilo{i}_{s}.jpg", quality=92)
    ims = [Image.open(f"/home/claude/vida/estilo{i}_{s}.jpg").resize((360, 640)) for i, s in enumerate(["kawaii", "watercolor", "anime"], 1)]
    g = Image.new("RGB", (1080, 640))
    for i, im in enumerate(ims):
        g.paste(im, (i * 360, 0))
    g.save("/home/claude/vida/estilos_grid.png")
