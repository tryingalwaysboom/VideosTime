import math
from PIL import Image, ImageDraw
from styles2d import fred, bg_kawaii

def cap(d, a, b, r, fill):
    (x1, y1), (x2, y2) = a, b
    ang = math.atan2(y2 - y1, x2 - x1) + math.pi / 2
    ox, oy = math.cos(ang) * r, math.sin(ang) * r
    d.polygon([(x1 + ox, y1 + oy), (x2 + ox, y2 + oy), (x2 - ox, y2 - oy), (x1 - ox, y1 - oy)], fill=fill)
    d.ellipse((x1 - r, y1 - r, x1 + r, y1 + r), fill=fill)
    d.ellipse((x2 - r, y2 - r, x2 + r, y2 + r), fill=fill)

def darker(c, k=0.9):
    return tuple(int(v * k) for v in c[:3])

def hand(d, x, y, sk, r=48):
    d.ellipse((x - r, y - r * 0.9, x + r, y + r * 0.9), fill=sk)
    for k in range(3):
        fx = x - r * 0.55 + k * r * 0.55
        d.ellipse((fx - r * 0.3, y - r * 1.15, fx + r * 0.3, y - r * 0.45), fill=sk)
    d.line((x - r * 0.3, y - r * 0.2, x - r * 0.3, y + r * 0.1), fill=darker(sk, 0.88), width=4)
    d.line((x + r * 0.25, y - r * 0.2, x + r * 0.25, y + r * 0.1), fill=darker(sk, 0.88), width=4)

def foot(d, x, y, sk, r=60):
    d.ellipse((x - r, y - r * 0.7, x + r, y + r * 0.7), fill=sk)
    for k in range(5):
        tx = x - r * 0.75 + k * r * 0.37
        d.ellipse((tx - r * 0.17, y - r * 0.85, tx + r * 0.17, y - r * 0.5), fill=sk)

def head(d, cx, cy, R, sk, eyes="big", eyecol=(70, 50, 70), mouth="smile", blush=(255, 160, 165), shape=(1.0, 0.95)):
    sx, sy = shape
    d.ellipse((cx - R * 1.05 * sx, cy - R * 0.1, cx - R * 0.8 * sx, cy + R * 0.35), fill=darker(sk, 0.95))
    d.ellipse((cx + R * 0.8 * sx, cy - R * 0.1, cx + R * 1.05 * sx, cy + R * 0.35), fill=darker(sk, 0.95))
    d.ellipse((cx - R * sx, cy - R * sy, cx + R * sx, cy + R * sy), fill=sk)
    hl = tuple(min(255, v + 14) for v in sk)
    d.ellipse((cx - R * 0.7, cy - R * 0.85, cx + R * 0.6, cy - R * 0.2), fill=hl)
    ey = cy + R * 0.12
    for s in (-1, 1):
        ex = cx + s * R * 0.42
        if eyes == "big":
            d.ellipse((ex - R * .17, ey - R * .21, ex + R * .17, ey + R * .21), fill=eyecol)
            d.ellipse((ex - R * .11, ey - R * .16, ex - R * .0, ey - R * .05), fill=(255, 255, 255))
            d.ellipse((ex + R * .04, ey + R * .05, ex + R * .1, ey + R * .11), fill=(255, 255, 255))
        elif eyes == "happy":
            d.arc((ex - R * .16, ey - R * .14, ex + R * .16, ey + R * .14), 200, 340, fill=eyecol, width=int(R * .06))
        elif eyes == "sparkle":
            d.ellipse((ex - R * .19, ey - R * .23, ex + R * .19, ey + R * .23), fill=(40, 30, 50))
            d.ellipse((ex - R * .15, ey - R * .19, ex + R * .15, ey + R * .19), fill=eyecol)
            d.chord((ex - R * .15, ey - R * .19, ex + R * .15, ey + R * .19), 10, 170, fill=tuple(min(255, v + 70) for v in eyecol))
            d.ellipse((ex - R * .07, ey - R * .07, ex + R * .07, ey + R * .08), fill=(30, 20, 40))
            d.ellipse((ex - R * .13, ey - R * .17, ex - R * .02, ey - R * .06), fill=(255, 255, 255))
        elif eyes == "sleep":
            d.arc((ex - R * .16, ey - R * .1, ex + R * .16, ey + R * .12), 20, 160, fill=eyecol, width=int(R * .06))
        elif eyes == "dots":
            d.ellipse((ex - R * .07, ey - R * .08, ex + R * .07, ey + R * .08), fill=eyecol)
            d.ellipse((ex - R * .04, ey - R * .06, ex - R * .0, ey - R * .02), fill=(255, 255, 255))
        d.ellipse((ex - R * .22 + s * R * .02, ey + R * .22, ex + R * .22 + s * R * .02, ey + R * .38), fill=blush)
    my = cy + R * 0.48
    if mouth == "smile":
        d.chord((cx - R * .13, my - R * .1, cx + R * .13, my + R * .12), 0, 180, fill=(220, 90, 110))
        d.ellipse((cx - R * .07, my + R * .02, cx + R * .07, my + R * .1), fill=(255, 150, 160))
    elif mouth == "o":
        d.ellipse((cx - R * .05, my - R * .04, cx + R * .05, my + R * .07), fill=(210, 100, 115))
    elif mouth == "cat":
        d.arc((cx - R * .12, my - R * .06, cx, my + R * .06), 0, 180, fill=(170, 90, 90), width=int(R * .03))
        d.arc((cx, my - R * .06, cx + R * .12, my + R * .06), 0, 180, fill=(170, 90, 90), width=int(R * .03))
    elif mouth == "laugh":
        d.chord((cx - R * .17, my - R * .14, cx + R * .17, my + R * .18), 0, 180, fill=(200, 70, 95))
        d.ellipse((cx - R * .09, my + R * .04, cx + R * .09, my + R * .15), fill=(255, 140, 155))
    d.ellipse((cx - R * .04, cy + R * .3, cx + R * .04, cy + R * .36), fill=darker(sk, 0.85))
    return ey

SKINS = [(255, 224, 205), (241, 196, 160), (214, 160, 120), (150, 100, 70), (255, 214, 190), (230, 180, 140)]

def b1_body_sonajero():
    im = Image.new("RGBA", (1200, 1200)); d = ImageDraw.Draw(im); sk = SKINS[0]
    body = (255, 196, 120)
    cap(d, (470, 900), (380, 1010), 62, sk); cap(d, (730, 900), (820, 1010), 62, sk)
    foot(d, 360, 1040, sk); foot(d, 840, 1040, sk)
    d.ellipse((400, 640, 800, 1000), fill=body)
    d.ellipse((430, 860, 770, 1010), fill=(255, 255, 255))
    for x in (520, 600, 680):
        d.ellipse((x - 14, 760, x + 14, 788), fill=(255, 240, 210))
    cap(d, (440, 720), (330, 830), 50, body); hand(d, 320, 850, sk)
    cap(d, (760, 720), (880, 640), 50, body); hand(d, 900, 610, sk)
    d.line((900, 560, 950, 420), fill=(130, 190, 255), width=18)
    d.ellipse((900, 310, 1030, 440), fill=(255, 140, 180)); d.ellipse((935, 345, 995, 405), fill=(255, 220, 235))
    head(d, 600, 420, 270, sk, eyes="big", mouth="laugh")
    d.arc((560, 130, 640, 210), 200, 520, fill=(150, 105, 80), width=12)
    return im

def b2_pelo_negro_pijama():
    im = Image.new("RGBA", (1200, 1200)); d = ImageDraw.Draw(im); sk = SKINS[2]
    pj = (120, 130, 220)
    cap(d, (520, 900), (500, 1080), 60, pj); cap(d, (680, 900), (700, 1080), 60, pj)
    foot(d, 490, 1110, (90, 100, 190), 62); foot(d, 710, 1110, (90, 100, 190), 62)
    d.rounded_rectangle((420, 640, 780, 960), 150, fill=pj)
    for x, y in [(500, 720), (690, 760), (560, 870), (650, 920), (470, 900)]:
        d.regular_polygon((x, y, 18), 5, rotation=18, fill=(255, 230, 120))
    cap(d, (440, 700), (300, 540), 52, pj); hand(d, 285, 505, sk)
    cap(d, (760, 700), (900, 540), 52, pj); hand(d, 915, 505, sk)
    head(d, 600, 430, 260, sk, eyes="sparkle", eyecol=(80, 60, 40), mouth="smile")
    for k in range(9):
        a = math.radians(200 + k * 17)
        x, y = 600 + 250 * math.cos(a), 430 + 230 * math.sin(a)
        d.ellipse((x - 70, y - 60, x + 70, y + 60), fill=(45, 35, 40))
    d.chord((340, 160, 860, 560), 190, 350, fill=(45, 35, 40))
    return im

def b3_rubia_coletita():
    im = Image.new("RGBA", (1200, 1200)); d = ImageDraw.Draw(im); sk = SKINS[4]
    dress = (255, 160, 190)
    cap(d, (520, 960), (520, 1080), 52, sk); cap(d, (680, 960), (680, 1080), 52, sk)
    for x in (520, 680):
        d.ellipse((x - 70, 1060, x + 70, 1140), fill=(255, 255, 255)); d.ellipse((x - 70, 1080, x + 70, 1140), fill=(255, 120, 160))
    d.polygon([(470, 640), (730, 640), (840, 990), (360, 990)], fill=dress)
    for x in range(380, 840, 46):
        d.ellipse((x - 26, 965, x + 26, 1015), fill=(255, 255, 255))
    d.ellipse((560, 720, 640, 800), fill=(255, 255, 255)); d.ellipse((580, 740, 620, 780), fill=(255, 200, 220))
    cap(d, (470, 690), (400, 860), 45, dress); hand(d, 395, 885, sk, 44)
    cap(d, (730, 690), (800, 860), 45, dress); hand(d, 805, 885, sk, 44)
    head(d, 600, 420, 255, sk, eyes="big", eyecol=(60, 120, 200), mouth="cat")
    d.chord((350, 170, 850, 560), 185, 355, fill=(255, 214, 110))
    d.ellipse((560, 70, 660, 180), fill=(255, 214, 110))
    d.ellipse((575, 150, 645, 200), fill=(255, 120, 160))
    for dx in (-140, -60, 30, 110):
        d.arc((560 + dx, 190, 640 + dx, 290), 200, 360, fill=(240, 180, 70), width=8)
    return im

def b4_rizos_pelirrojo_osito():
    im = Image.new("RGBA", (1200, 1200)); d = ImageDraw.Draw(im); sk = SKINS[1]
    shirt = (140, 205, 170)
    cap(d, (480, 960), (380, 1040), 60, (90, 120, 200)); cap(d, (720, 960), (820, 1040), 60, (90, 120, 200))
    foot(d, 350, 1060, sk); foot(d, 850, 1060, sk)
    d.ellipse((410, 650, 790, 1010), fill=shirt)
    d.rectangle((410, 870, 790, 1010), fill=(90, 120, 200))
    d.ellipse((410, 650, 790, 1010), outline=None)
    tb = (200, 150, 100)
    d.ellipse((470, 720, 730, 960), fill=tb); d.ellipse((520, 660, 680, 800), fill=tb)
    d.ellipse((500, 640, 560, 700), fill=tb); d.ellipse((640, 640, 700, 700), fill=tb)
    d.ellipse((565, 720, 585, 740), fill=(40, 30, 30)); d.ellipse((615, 720, 635, 740), fill=(40, 30, 30))
    d.ellipse((575, 745, 625, 785), fill=(240, 210, 170)); d.ellipse((590, 748, 610, 762), fill=(40, 30, 30))
    cap(d, (430, 730), (500, 850), 48, shirt); hand(d, 510, 860, sk, 44)
    cap(d, (770, 730), (700, 850), 48, shirt); hand(d, 690, 860, sk, 44)
    head(d, 600, 410, 260, sk, eyes="happy", eyecol=(80, 50, 40), mouth="smile")
    for k in range(12):
        a = math.radians(190 + k * 14)
        x, y = 600 + 240 * math.cos(a), 410 + 225 * math.sin(a)
        d.ellipse((x - 48, y - 48, x + 48, y + 48), fill=(225, 110, 60))
        d.arc((x - 30, y - 30, x + 30, y + 30), 200, 340, fill=(250, 150, 90), width=8)
    return im

def b5_pinta_dark_peto():
    im = Image.new("RGBA", (1200, 1200)); d = ImageDraw.Draw(im); sk = SKINS[3]
    denim = (90, 140, 210)
    cap(d, (520, 950), (510, 1080), 58, denim); cap(d, (680, 950), (690, 1080), 58, denim)
    for x in (500, 700):
        d.rounded_rectangle((x - 70, 1060, x + 70, 1130), 34, fill=(255, 255, 255)); d.rounded_rectangle((x - 70, 1100, x + 70, 1130), 14, fill=(240, 90, 90))
    d.rounded_rectangle((420, 640, 780, 1000), 120, fill=(255, 210, 80))
    d.rounded_rectangle((450, 760, 750, 1000), 70, fill=denim)
    d.rectangle((470, 690, 500, 780), fill=denim); d.rectangle((700, 690, 730, 780), fill=denim)
    d.ellipse((470, 760, 500, 790), fill=(255, 220, 120)); d.ellipse((700, 760, 730, 790), fill=(255, 220, 120))
    d.rounded_rectangle((540, 830, 660, 910), 16, fill=(70, 115, 185))
    cap(d, (440, 700), (330, 610), 50, (255, 210, 80)); hand(d, 310, 585, sk)
    cap(d, (760, 700), (850, 830), 50, (255, 210, 80)); hand(d, 860, 855, sk)
    head(d, 600, 420, 262, sk, eyes="big", eyecol=(40, 25, 20), mouth="laugh", blush=(230, 120, 120))
    for k in range(16):
        a = math.radians(195 + k * 9.5)
        x, y = 600 + 228 * math.cos(a), 420 + 215 * math.sin(a)
        d.ellipse((x - 30, y - 30, x + 30, y + 30), fill=(30, 20, 20))
    d.ellipse((330, 120, 870, 330), fill=(240, 90, 90)); d.rectangle((330, 225, 870, 330), fill=None)
    d.chord((320, 110, 880, 420), 180, 360, fill=(240, 90, 90))
    d.ellipse((560, 100, 640, 160), fill=(255, 255, 255))
    d.rounded_rectangle((560, 290, 900, 330), 20, fill=(210, 70, 70))
    return im

def b6_banera_patito():
    im = Image.new("RGBA", (1200, 1200)); d = ImageDraw.Draw(im); sk = SKINS[5]
    head(d, 600, 520, 250, sk, eyes="sparkle", eyecol=(60, 140, 120), mouth="o")
    d.arc((560, 250, 640, 330), 200, 520, fill=(120, 80, 60), width=12)
    for x, y, r in [(400, 290, 70), (480, 240, 85), (580, 215, 90), (690, 235, 85), (790, 290, 70)]:
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255))
    hand(d, 380, 790, sk, 52); hand(d, 820, 790, sk, 52)
    d.rounded_rectangle((150, 820, 1050, 1150), 120, fill=(150, 210, 245))
    d.rounded_rectangle((150, 820, 1050, 900), 40, fill=(190, 230, 255))
    for x, y, r in [(220, 830, 70), (330, 800, 90), (460, 820, 70), (760, 810, 80), (880, 830, 70), (980, 815, 60)]:
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255))
    for x, y, r in [(230, 700, 22), (980, 690, 28), (900, 600, 16), (280, 620, 14)]:
        d.ellipse((x - r, y - r, x + r, y + r), outline=(170, 215, 245), width=5)
    d.ellipse((620, 720, 760, 830), fill=(255, 214, 60)); d.ellipse((690, 650, 790, 750), fill=(255, 214, 60))
    d.polygon([(785, 690), (840, 705), (785, 720)], fill=(255, 140, 40)); d.ellipse((735, 680, 755, 700), fill=(40, 30, 30))
    d.rectangle((230, 1150, 290, 1190), fill=(120, 170, 210)); d.rectangle((910, 1150, 970, 1190), fill=(120, 170, 210))
    return im

VARS = [("1 Body y sonajero", b1_body_sonajero), ("2 Pijama de estrellas", b2_pelo_negro_pijama),
        ("3 Coletita y vestido", b3_rubia_coletita), ("4 Rizos y osito", b4_rizos_pelirrojo_osito),
        ("5 Peto y gorra", b5_pinta_dark_peto), ("6 En la bañera", b6_banera_patito)]

if __name__ == "__main__":
    bg = bg_kawaii()
    g = Image.new("RGB", (1080, 1620), (255, 255, 255))
    for i, (name, fn) in enumerate(VARS):
        tile = bg.crop((0, 500, 1080, 1580)).resize((540, 540)).convert("RGBA")
        b = fn().resize((440, 440), Image.LANCZOS)
        tile.alpha_composite(b, (50, 22))
        dd = ImageDraw.Draw(tile); f = fred(34, 700); bb = f.getbbox(name)
        dd.rounded_rectangle((270 - (bb[2] - bb[0]) / 2 - 18, 474, 270 + (bb[2] - bb[0]) / 2 + 18, 528), 26, fill=(255, 255, 255))
        dd.text((270 - (bb[2] - bb[0]) / 2 - bb[0], 481), name, font=f, fill=(90, 70, 110))
        g.paste(tile.convert("RGB"), ((i % 2) * 540, (i // 2) * 540))
    g.save("/home/claude/vida/bebes_6_estilos.jpg", quality=92)
