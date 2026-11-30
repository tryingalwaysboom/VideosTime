import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from bebes6b import cap as capf, head, darker
from styles2d import fred, bg_kawaii

Q = 2
SK = (255, 220, 198); SK_D = (240, 186, 160); LINE = (226, 160, 136); PINK = (255, 196, 196)


def _cap(d, p0, p1, w, fill):
    d.line((p0[0] * Q, p0[1] * Q, p1[0] * Q, p1[1] * Q), fill=fill, width=int(w * Q))
    for x, y in (p0, p1):
        r = w / 2
        d.ellipse(((x - r) * Q, (y - r) * Q, (x + r) * Q, (y + r) * Q), fill=fill)


def _tip(x, y, ang, L):
    a = math.radians(ang)
    return (x + L * math.sin(a), y - L * math.cos(a))


def _shade(h, dx=14, dy=6):
    a = np.asarray(h.split()[3]).astype(np.int16)
    sh = np.clip(a - np.roll(np.roll(a, -dx * Q, axis=1), -dy * Q, axis=0), 0, 255)
    s = Image.new("RGBA", h.size, SK_D + (0,))
    bl = np.asarray(Image.fromarray(sh.astype(np.uint8)).filter(ImageFilter.GaussianBlur(3 * Q))).astype(np.int16)
    s.putalpha(Image.fromarray((np.minimum(bl, a) * 0.8).astype(np.uint8)))
    h.alpha_composite(s)


def hand(pose="open"):
    S = 400
    h = Image.new("RGBA", (S * Q, S * Q), (0, 0, 0, 0))
    d = ImageDraw.Draw(h)
    wx, wy = 200, 330
    lines = []
    if pose == "open":
        d.rounded_rectangle(((wx - 82) * Q, (wy - 150) * Q, (wx + 82) * Q, (wy + 6) * Q), 66 * Q, fill=SK)
        xs, Ls, angs = [-60, -20, 20, 58], [62, 78, 72, 56], [-10, -3, 4, 12]
        tips = []
        for x, L, a in zip(xs, Ls, angs):
            p0 = (wx + x, wy - 120)
            p1 = _tip(*p0, a, L)
            _cap(d, p0, p1, 44, SK)
            tips.append((p0, p1))
        for (a0, a1), (b0, b1) in zip(tips[:-1], tips[1:]):
            m0 = ((a0[0] + b0[0]) / 2, (a0[1] + b0[1]) / 2 - 6)
            mt = ((a1[0] + b1[0]) / 2, (a1[1] + b1[1]) / 2 + 14)
            lines.append((m0, mt))
        th0 = (wx - 78, wy - 40)
        th1 = _tip(*th0, -55, 62)
        _cap(d, th0, th1, 48, SK)
        lines.append(((wx - 66, wy - 22), (wx - 48, wy - 84)))
        nails = [p1 for _, p1 in tips] + [th1]
    else:
        d.rounded_rectangle(((wx - 88) * Q, (wy - 160) * Q, (wx + 88) * Q, (wy + 6) * Q), 74 * Q, fill=SK)
        for i, x in enumerate((-60, -20, 20, 60)):
            d.ellipse(((wx + x - 27) * Q, (wy - 182) * Q, (wx + x + 27) * Q, (wy - 128) * Q), fill=SK)
            if i < 3:
                lines.append(((wx + x + 20, wy - 172), (wx + x + 20, wy - 120)))
        _cap(d, (wx - 86, wy - 60), (wx - 10, wy - 150), 50, SK)
        nails = []
    _shade(h)
    d = ImageDraw.Draw(h)
    for p0, p1 in lines:
        d.line((p0[0] * Q, p0[1] * Q, p1[0] * Q, p1[1] * Q), fill=LINE, width=4 * Q)
    for x, y in nails:
        d.ellipse(((x - 9) * Q, (y - 12) * Q, (x + 9) * Q, (y + 4) * Q), fill=(255, 236, 230))
    if pose != "open":
        d.line(((wx - 72) * Q, (wy - 74) * Q, (wx - 16) * Q, (wy - 140) * Q), fill=SK_D, width=8 * Q)
    for k in range(2):
        d.arc(((wx - 50) * Q, (wy - 20 + k * 14) * Q, (wx + 50) * Q, (wy + 20 + k * 14) * Q), 20, 160, fill=LINE, width=3 * Q)
    return h.resize((S, S), Image.LANCZOS), (wx, wy)


def chaikin(pts, n=4):
    for _ in range(n):
        out = []
        for i in range(len(pts)):
            p, q = pts[i], pts[(i + 1) % len(pts)]
            out += [(0.75 * p[0] + 0.25 * q[0], 0.75 * p[1] + 0.25 * q[1]), (0.25 * p[0] + 0.75 * q[0], 0.25 * p[1] + 0.75 * q[1])]
        pts = out
    return pts


def foot():
    S = 400
    h = Image.new("RGBA", (S * Q, S * Q), (0, 0, 0, 0))
    d = ImageDraw.Draw(h)
    cx, cy = 200, 210
    outline = [(-62, -100), (-80, -50), (-70, 0), (-44, 50), (-50, 110), (-30, 150), (20, 156), (52, 120), (56, 60), (68, 0), (82, -50), (70, -96), (10, -112)]
    pts = chaikin([(cx + x, cy + y) for x, y in outline])
    d.polygon([(x * Q, y * Q) for x, y in pts], fill=SK)
    toes = [(-46, -112, 31, 33), (-8, -126, 22, 24), (22, -122, 20, 22), (48, -110, 18, 19), (68, -92, 15, 16)]
    for x, y, rx, ry in toes:
        d.ellipse(((cx + x - rx) * Q, (cy + y - ry) * Q, (cx + x + rx) * Q, (cy + y + ry) * Q), fill=SK)
    _shade(h, 12, -5)
    alpha = h.split()[3]
    pad = Image.new("RGBA", h.size, (0, 0, 0, 0))
    pd = ImageDraw.Draw(pad)
    def E(x, y, rx, ry, c):
        pd.ellipse(((x - rx) * Q, (y - ry) * Q, (x + rx) * Q, (y + ry) * Q), fill=c)
    E(cx, cy - 52, 58, 32, PINK + (110,))
    E(cx + 2, cy + 112, 36, 28, PINK + (110,))
    for x, y, rx, ry in toes:
        E(cx + x, cy + y - 2, rx * 0.62, ry * 0.58, PINK + (100,))
    pb = pad.filter(ImageFilter.GaussianBlur(3 * Q))
    pa = np.minimum(np.asarray(pb.split()[3]), np.asarray(alpha))
    pb.putalpha(Image.fromarray(pa.astype(np.uint8)))
    h.alpha_composite(pb)
    d = ImageDraw.Draw(h)
    d.arc(((cx - 70) * Q, (cy - 112) * Q, (cx + 76) * Q, (cy - 70) * Q), 200, 340, fill=LINE, width=3 * Q)
    d.arc(((cx - 36) * Q, (cy + 18) * Q, (cx + 30) * Q, (cy + 50) * Q), 210, 320, fill=LINE, width=3 * Q)
    for x, y, rx, ry in toes:
        d.ellipse(((cx + x - rx * 0.32) * Q, (cy + y - ry * 0.85) * Q, (cx + x + rx * 0.32) * Q, (cy + y - ry * 0.4) * Q), fill=(255, 240, 236))
    return h.resize((S, S), Image.LANCZOS), (cx, cy + 150)


def legs_layer(part="all"):
    S = 1200
    h = Image.new("RGBA", (S * Q, S * Q), (0, 0, 0, 0))
    d = ImageDraw.Draw(h)

    def E(x, y, rx, ry, fill=SK, dd=None):
        (dd or d).ellipse(((x - rx) * Q, (y - ry) * Q, (x + rx) * Q, (y + ry) * Q), fill=fill)
    OUT = [(-60, -66), (-66, -16), (-60, 40), (-46, 92), (-28, 128), (2, 140), (30, 128), (40, 92), (34, 50), (38, 8), (54, -30), (66, -70), (44, -96), (0, -98)]
    TOES = [(42, -112, 31), (4, -112, 20), (-26, -102, 17), (-50, -88, 15), (-67, -68, 12)]
    HI = (255, 236, 224, 255)
    feet = []
    for side in (-1, 1):
        hip = (600 + side * 115, 930)
        ank = (600 + side * 235, 1060)
        if part == "thighs":
            _cap(d, hip, ank, 128, SK)
            E(600 + side * 115, 945, 92, 78)
            continue
        fx, fy = 600 + side * 250, 1050
        m = -side
        ang = math.radians(12 * side)
        def tr(x, y, sx=0.92, sy=0.86):
            x, y = m * x * sx, y * sy
            return (fx + x * math.cos(ang) - y * math.sin(ang), fy + x * math.sin(ang) + y * math.cos(ang))
        pts = chaikin([tr(x, y) for x, y in OUT])
        d.polygon([(x * Q, y * Q) for x, y in pts], fill=SK)
        toes = [tr(x * 0.92, y + 8) + (r * 1.22,) for x, y, r in TOES]
        for tx, ty, r in toes:
            E(tx, ty, r, r * 1.08)
        feet.append((side, m, fx, fy, toes, tr))
    _shade(h, 10, -5)
    alpha = np.asarray(h.split()[3])
    pad = Image.new("RGBA", h.size, (255, 232, 220, 0))
    pd = ImageDraw.Draw(pad)
    for side, m, fx, fy, toes, tr in feet:
        bx, by = tr(6, -45); E(bx, by, 40, 26, (255, 232, 220, 255), pd)
        hx, hy = tr(0, 92); E(hx, hy, 26, 20, (255, 232, 220, 255), pd)
        for tx, ty, r in toes:
            E(tx - r * 0.1, ty - r * 0.25, r * 0.5, r * 0.45, (255, 232, 220, 255), pd)
    pb = pad.filter(ImageFilter.GaussianBlur(1.2 * Q))
    pa = np.minimum(np.asarray(pb.split()[3]), alpha)
    pb.putalpha(Image.fromarray(pa.astype(np.uint8)))
    h.alpha_composite(pb)
    d = ImageDraw.Draw(h)
    for side, m, fx, fy, toes, tr in feet:
        for k in range(len(toes) - 1):
            a, b = toes[k], toes[k + 1]
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 14
            d.line([(mx * Q, (my - 6) * Q), (mx * Q, (my + 10) * Q)], fill=LINE, width=2 * Q)

    return h.resize((S, S), Image.LANCZOS)


def put(im, sprite, anchor, at, ang=0, scale=1.0, mirror=False, shadow=False):
    sp, (ax, ay) = sprite
    if shadow:
        a = sp.split()[3].filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(6))
        shd = Image.new("RGBA", sp.size, (200, 130, 110, 0))
        shd.putalpha(a.point(lambda v: v * 0.45))
        base = Image.new("RGBA", sp.size, (0, 0, 0, 0))
        base.alpha_composite(shd, (0, 0))
        base.alpha_composite(sp)
        sp = base
    if mirror:
        sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
        ax = sp.width - ax
    if scale != 1:
        sp = sp.resize((int(sp.width * scale), int(sp.height * scale)), Image.LANCZOS)
        ax, ay = ax * scale, ay * scale
    big = Image.new("RGBA", (sp.width * 2, sp.height * 2), (0, 0, 0, 0))
    ox, oy = int(sp.width - ax), int(sp.height - ay)
    big.alpha_composite(sp, (ox, oy))
    big = big.rotate(ang, center=(sp.width, sp.height), resample=Image.BICUBIC)
    im.alpha_composite(big, (int(at[0] - sp.width), int(at[1] - sp.height)))


def bebe1(mood="laugh", eyes="big"):
    im = Image.new("RGBA", (1200, 1200), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    body, bodyD = (255, 196, 120), (245, 176, 96)
    # legs
    im.alpha_composite(legs_layer("thighs"))
    d = ImageDraw.Draw(im)
    # body + diaper
    d.ellipse((395, 630, 805, 1010), fill=body)
    d.chord((395, 630, 805, 1010), 300, 420, fill=bodyD)
    d.ellipse((425, 860, 775, 1020), fill=(255, 255, 255))
    d.chord((425, 860, 775, 1020), 20, 160, fill=(236, 240, 248))
    d.rounded_rectangle((440, 900, 500, 940), 12, fill=(160, 210, 255))
    d.rounded_rectangle((700, 900, 760, 940), 12, fill=(160, 210, 255))
    for x in (540, 600, 660):
        d.ellipse((x - 15, 755, x + 15, 785), fill=(255, 244, 220))
    im.alpha_composite(legs_layer("feet"))
    d = ImageDraw.Draw(im)
    d.arc((470, 640, 730, 720), 20, 160, fill=bodyD, width=10)
    # left arm down holding nothing
    capf(d, (440, 730), (345, 820), 52, body)
    d.ellipse((310, 790, 380, 860), fill=(255, 230, 190))
    put(im, hand("open"), None, (336, 835), ang=125, scale=0.58, mirror=True, shadow=True)
    d = ImageDraw.Draw(im)
    # right arm up with rattle
    capf(d, (760, 720), (875, 640), 52, body)
    d.ellipse((850, 600, 920, 670), fill=(255, 230, 190))
    d.line((905, 560, 975, 380), fill=(130, 190, 255), width=20)
    d.ellipse((925, 270, 1065, 410), fill=(255, 140, 180))
    d.ellipse((960, 305, 1030, 375), fill=(255, 220, 235))
    for a in range(0, 360, 60):
        x, y = 995 + 62 * math.cos(math.radians(a)), 340 + 62 * math.sin(math.radians(a))
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(255, 255, 255))
    put(im, hand("grip"), None, (890, 625), ang=-25, scale=0.62, shadow=True)
    d = ImageDraw.Draw(im)
    head(d, 600, 410, 270, SK, eyes=eyes, mouth=mood)
    for dx, ang in [(-24, 200), (0, 230), (24, 260)]:
        d.arc((560 + dx, 120, 640 + dx, 200), ang, ang + 200, fill=(150, 105, 80), width=10)
    return im


if __name__ == "__main__":
    bg = bg_kawaii().crop((0, 420, 1080, 1620)).resize((1200, 1200)).convert("RGBA")
    b = bebe1()
    bg.alpha_composite(b)
    bg.convert("RGB").save("/home/claude/vida/bebe1_detalle.jpg", quality=93)
    z = bg.crop((250, 520, 1100, 1200))
    z.convert("RGB").save("/home/claude/vida/bebe1_zoom.jpg", quality=90)
