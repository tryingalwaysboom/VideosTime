import math
from PIL import Image, ImageDraw, ImageFilter
from styles2d import GEO, hand_mask, hand_details, fred, bg_kawaii

SK, SK2 = (255, 222, 200), (255, 205, 182)


def face(d, eyes="dots", mouth="smile", pacifier=False, lash=(70, 50, 70)):
    for x, y in GEO["cheeks"]:
        d.ellipse((x - 60, y - 34, x + 60, y + 34), fill=(255, 170, 175))
    for sx, (x, y) in zip((-1, 1), GEO["eyes"]):
        if eyes == "dots":
            d.ellipse((x - 42, y - 50, x + 42, y + 50), fill=(70, 50, 70))
            d.ellipse((x - 26, y - 38, x + 2, y - 10), fill=(255, 255, 255))
            d.ellipse((x + 10, y + 12, x + 24, y + 26), fill=(255, 255, 255))
        elif eyes == "sparkle":
            d.ellipse((x - 48, y - 56, x + 48, y + 56), fill=(60, 40, 70))
            d.ellipse((x - 38, y - 44, x + 38, y + 46), fill=(130, 90, 150))
            d.chord((x - 38, y - 44, x + 38, y + 46), 20, 160, fill=(190, 150, 220))
            d.ellipse((x - 20, y - 20, x + 20, y + 22), fill=(40, 25, 50))
            d.ellipse((x - 32, y - 40, x - 2, y - 10), fill=(255, 255, 255))
            d.regular_polygon((x + 18, y + 18, 10), 4, rotation=45, fill=(255, 255, 255))
        else:
            d.arc((x - 40, y - 30, x + 40, y + 20), 200, 340, fill=lash, width=11)
        if eyes != "closed":
            for k in range(3):
                bx = x + sx * (34 + k * 9)
                by = y - 40 + k * 9
                d.line((bx, by, bx + sx * 16, by - 12 + k * 3), fill=lash, width=5)
    x, y = GEO["nose"]
    d.ellipse((x - 14, y - 9, x + 14, y + 9), fill=(240, 170, 150))
    x, y = GEO["mouth"]
    if pacifier:
        d.ellipse((x - 60, y - 22, x + 60, y + 50), fill=(255, 190, 210))
        d.ellipse((x - 26, y - 4, x + 26, y + 30), fill=(255, 235, 240))
        d.arc((x - 30, y + 20, x + 30, y + 80), 20, 160, fill=(255, 160, 190), width=10)
    elif mouth == "smile":
        d.chord((x - 34, y - 26, x + 34, y + 30), 0, 180, fill=(230, 100, 120))
        d.ellipse((x - 18, y + 6, x + 18, y + 26), fill=(255, 150, 160))
    else:
        d.ellipse((x - 10, y - 6, x + 10, y + 12), fill=(230, 120, 130))


def ears(d):
    for e in GEO["ears"]:
        d.ellipse(e, fill=SK2)


def headbase(d):
    d.ellipse(GEO["face"], fill=SK)
    d.ellipse((380, 240, 820, 520), fill=(255, 232, 214))


def hands(d):
    for sx, (x, y) in zip((1, -1), GEO["hands"]):
        hand_mask(d, x, y, sx, SK)
        hand_details(d, x, y, sx, (240, 180, 160), (255, 236, 228))


def curl(d, col=(150, 105, 80)):
    for dx, ang in [(-22, 200), (0, 230), (22, 260)]:
        d.arc((560 + dx, 165, 640 + dx, 245), ang, ang + 200, fill=col, width=9)


def swaddle(d, c1, c2, trim=None, bow=None, stripes=None):
    d.ellipse(GEO["blanket_body"], fill=c1)
    if stripes:
        for k in range(5):
            y = 900 + k * 60
            d.chord((220, 560, 980, 1180), 0, 180, fill=None)
        mask = Image.new("L", (1200, 1200), 0)
        ImageDraw.Draw(mask).ellipse(GEO["blanket_body"], fill=255)
        st = Image.new("RGBA", (1200, 1200), (0, 0, 0, 0))
        sd = ImageDraw.Draw(st)
        for k in range(8):
            sd.rectangle((0, 860 + k * 70, 1200, 860 + k * 70 + 30), fill=stripes)
        d._image.paste(st, (0, 0), Image.composite(st.split()[3], Image.new("L", (1200, 1200), 0), mask))
    d.ellipse(GEO["flap"], fill=c2)
    if trim:
        for k in range(13):
            a = 15 + k * 12.5
            cx = 600 + 290 * math.cos(math.radians(a))
            cy = 790 + 92 * math.sin(math.radians(a))
            d.line((cx - 6, cy, cx + 6, cy), fill=trim, width=4)
    if bow:
        d.polygon([(600, 905), (545, 875), (545, 935)], fill=bow)
        d.polygon([(600, 905), (655, 875), (655, 935)], fill=bow)
        d.ellipse((585, 890, 615, 920), fill=bow)


def v_osito():
    im = Image.new("RGBA", (1200, 1200)); d = ImageDraw.Draw(im)
    c1, c2 = (186, 226, 214), (214, 240, 232)
    swaddle(d, c1, c2)
    for cx in (330, 870):
        d.ellipse((cx - 85, 95, cx + 85, 265), fill=c1); d.ellipse((cx - 50, 130, cx + 50, 230), fill=(255, 205, 210))
    d.ellipse(GEO["hood"], fill=c1); d.ellipse((290, 160, 910, 780), fill=c2)
    ears(d); headbase(d); swaddle_front(d, c2, (150, 200, 186), (255, 170, 190)); hands(d); face(d); curl(d)
    return im


def swaddle_front(d, c2, trim, bow):
    d.ellipse(GEO["flap"], fill=c2)
    for k in range(13):
        a = 15 + k * 12.5
        cx = 600 + 290 * math.cos(math.radians(a)); cy = 790 + 92 * math.sin(math.radians(a))
        d.line((cx - 6, cy, cx + 6, cy), fill=trim, width=4)
    if bow:
        d.polygon([(600, 905), (545, 875), (545, 935)], fill=bow)
        d.polygon([(600, 905), (655, 875), (655, 935)], fill=bow)
        d.ellipse((585, 890, 615, 920), fill=bow)


def v_conejito():
    im = Image.new("RGBA", (1200, 1200)); d = ImageDraw.Draw(im)
    c1, c2 = (255, 205, 220), (255, 228, 236)
    swaddle(d, c1, c2)
    for cx, rot in ((420, -12), (780, 12)):
        e = Image.new("RGBA", (220, 520)); ed = ImageDraw.Draw(e)
        ed.ellipse((10, 10, 210, 380), fill=c1); ed.ellipse((60, 50, 160, 320), fill=(255, 245, 248))
        e = e.rotate(rot, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(e, (int(cx - e.width / 2), -40))
    d.ellipse(GEO["hood"], fill=c1); d.ellipse((290, 160, 910, 780), fill=c2)
    ears(d); headbase(d); swaddle_front(d, c2, (230, 160, 185), (255, 255, 255)); hands(d); face(d, eyes="sparkle"); curl(d)
    return im


def v_pollito():
    im = Image.new("RGBA", (1200, 1200)); d = ImageDraw.Draw(im)
    c1, c2 = (255, 222, 110), (255, 238, 170)
    swaddle(d, c1, c2)
    for dx, h in ((-40, 90), (0, 130), (40, 90)):
        d.ellipse((600 + dx - 30, 120 - h + 40, 600 + dx + 30, 160), fill=(255, 205, 80))
    d.ellipse(GEO["hood"], fill=c1); d.ellipse((290, 160, 910, 780), fill=c2)
    d.polygon([(560, 150), (640, 150), (600, 200)], fill=(255, 150, 60))
    for sx in (-1, 1):
        d.ellipse((600 + sx * 330 - 70, 820, 600 + sx * 330 + 70, 1000), fill=(255, 205, 80))
    ears(d); headbase(d); swaddle_front(d, c2, (230, 180, 70), None); hands(d); face(d, mouth="o")
    return im


def v_gorrito():
    im = Image.new("RGBA", (1200, 1200)); d = ImageDraw.Draw(im)
    c1, c2 = (200, 215, 245), (230, 236, 252)
    swaddle(d, c1, c2, stripes=(255, 255, 255, 140))
    ears(d)
    d.ellipse((320, 200, 880, 760), fill=SK)
    d.ellipse((380, 250, 820, 520), fill=(255, 232, 214))
    d.chord((300, 120, 900, 700), 180, 360, fill=(250, 180, 160))
    d.rounded_rectangle((300, 370, 900, 450), 40, fill=(255, 210, 190))
    for x in range(330, 880, 40):
        d.line((x, 380, x, 440), fill=(240, 175, 155), width=6)
    for x in range(360, 860, 70):
        d.arc((x - 30, 200, x + 30, 380), 180, 360, fill=(240, 160, 140), width=5)
    d.ellipse((540, 50, 660, 170), fill=(255, 245, 240))
    for k in range(10):
        a = k * 36
        d.line((600, 110, 600 + 55 * math.cos(math.radians(a)), 110 + 55 * math.sin(math.radians(a))), fill=(245, 225, 220), width=5)
    swaddle_front(d, c2, (160, 175, 220), (255, 180, 160)); hands(d)
    GEO2 = dict(GEO)
    face(d)
    return im


def v_dino():
    im = Image.new("RGBA", (1200, 1200)); d = ImageDraw.Draw(im)
    c1, c2 = (150, 210, 140), (195, 235, 185)
    swaddle(d, c1, c2)
    for k, (x, y) in enumerate([(380, 170), (470, 110), (600, 85), (730, 110), (820, 170)]):
        d.polygon([(x - 45, y + 55), (x, y - 40), (x + 45, y + 55)], fill=(255, 190, 90))
    d.ellipse(GEO["hood"], fill=c1); d.ellipse((290, 160, 910, 780), fill=c2)
    for x, y in [(330, 640), (870, 640), (300, 450), (900, 450)]:
        d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=(120, 185, 110))
    ears(d); headbase(d); swaddle_front(d, c2, (110, 170, 100), None); hands(d); face(d, pacifier=True); curl(d)
    return im


def v_nube():
    im = Image.new("RGBA", (1200, 1200)); d = ImageDraw.Draw(im)
    for cx, cy, r in [(330, 960, 200), (600, 900, 260), (870, 960, 200), (470, 1040, 180), (730, 1040, 180)]:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255))
    d.ellipse((330, 700, 870, 1100), fill=(255, 214, 226))
    d.chord((330, 700, 870, 1100), 0, 180, fill=(255, 196, 212))
    for x in (480, 720):
        d.ellipse((x - 10, 820, x + 10, 840), fill=(255, 255, 255))
    ears(d)
    d.ellipse((330, 180, 870, 740), fill=SK); d.ellipse((380, 220, 820, 500), fill=(255, 232, 214))
    for dx in (-80, -40, 0, 40, 80):
        d.arc((560 + dx, 150, 640 + dx, 250), 200, 400, fill=(150, 105, 80), width=9)
    d.ellipse((700, 200, 800, 280), fill=(255, 150, 190))
    d.ellipse((740, 220, 780, 260), fill=(255, 210, 225))
    for cx, cy, r in [(250, 1080, 160), (950, 1080, 160), (600, 1120, 220)]:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255))
    hands(d); face(d, eyes="closed", mouth="o")
    return im


VARS = [("1 Osito menta", v_osito), ("2 Conejito rosa", v_conejito), ("3 Pollito", v_pollito),
        ("4 Gorrito de lana", v_gorrito), ("5 Dinosaurio", v_dino), ("6 Dormido en nube", v_nube)]

if __name__ == "__main__":
    bg = bg_kawaii()
    g = Image.new("RGB", (1080, 1620), (255, 255, 255))
    for i, (name, fn) in enumerate(VARS):
        tile = bg.crop((0, 500, 1080, 1580)).resize((540, 540)).convert("RGBA")
        b = fn().resize((430, 430), Image.LANCZOS)
        tile.alpha_composite(b, (55, 30))
        dd = ImageDraw.Draw(tile)
        f = fred(34, 700)
        bb = f.getbbox(name)
        dd.rounded_rectangle((270 - (bb[2] - bb[0]) / 2 - 18, 470, 270 + (bb[2] - bb[0]) / 2 + 18, 525), 26, fill=(255, 255, 255))
        dd.text((270 - (bb[2] - bb[0]) / 2 - bb[0], 478), name, font=f, fill=(90, 70, 110))
        g.paste(tile.convert("RGB"), ((i % 2) * 540, (i // 2) * 540))
    g.save("/home/claude/vida/bebes_kawaii_6.jpg", quality=92)
