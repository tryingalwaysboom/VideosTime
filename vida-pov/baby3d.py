import numpy as np
from PIL import Image, ImageDraw, ImageFilter

L = np.array([-0.45, -0.65, 0.62]); L = L / np.linalg.norm(L)
V = np.array([0, 0, 1.0])
Hh = L + V; Hh = Hh / np.linalg.norm(Hh)


def render(prims, size, ss=2):
    S = size * ss
    k = S / 1000.0
    zb = np.full((S, S), -1e9, np.float32)
    col = np.zeros((S, S, 3), np.float32)
    alpha = np.zeros((S, S), np.float32)
    for p in prims:
        cx, cy, cz = [v * k for v in p["c"]]
        rx, ry, rz = [v * k for v in p["r"]]
        x0, x1 = int(max(0, cx - rx)), int(min(S, cx + rx + 1))
        y0, y1 = int(max(0, cy - ry)), int(min(S, cy + ry + 1))
        if x0 >= x1 or y0 >= y1:
            continue
        Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        nx, ny = (X - cx) / rx, (Y - cy) / ry
        d = 1 - nx * nx - ny * ny
        m = d > 0
        if "ymin" in p:
            m &= Y >= p["ymin"] * k
        if "ymax" in p:
            m &= Y <= p["ymax"] * k
        sd = np.sqrt(np.clip(d, 0, 1))
        z = cz + rz * sd
        upd = m & (z > zb[y0:y1, x0:x1])
        if not upd.any():
            continue
        n = np.stack([nx / rx, ny / ry, sd / rz], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
        ndl = n @ L
        wrap = np.clip((ndl + 0.45) / 1.45, 0, 1)
        spec = np.clip(n @ Hh, 0, 1) ** p.get("shin", 30) * p.get("spec", 0.25)
        rim = (1 - np.clip(n[..., 2], 0, 1)) ** 3 * 0.25
        base = np.array(p["col"], np.float32) / 255
        shadow_tint = np.array(p.get("sss", (0.75, 0.62, 0.78)), np.float32)
        lit = base * (0.5 + 0.6 * wrap)[..., None]
        lit = lit * (shadow_tint + (1 - shadow_tint) * wrap[..., None])
        lit = lit + spec[..., None] + rim[..., None] * np.array([1.0, 0.95, 1.0])
        sub = zb[y0:y1, x0:x1]
        sub[upd] = z[upd]
        c = col[y0:y1, x0:x1]
        c[upd] = lit[upd]
        alpha[y0:y1, x0:x1][upd] = 1
    img = np.concatenate([np.clip(col, 0, 1) * 255, alpha[..., None] * 255], -1).astype(np.uint8)
    im = Image.fromarray(img, "RGBA").resize((size, size), Image.LANCZOS)
    return im


SKIN = (250, 205, 178)
BL = (196, 234, 218)
BL2 = (232, 248, 240)
HAIR = (120, 78, 52)


def baby(mood, size=1000):
    P = []
    # hood + swaddle
    P.append(dict(c=(500, 405, -150), r=(285, 285, 150), col=BL, spec=0.06))
    P.append(dict(c=(500, 395, -60), r=(262, 262, 120), col=BL2, spec=0.06, ymax=300))
    P.append(dict(c=(500, 800, -40), r=(300, 240, 210), col=BL, spec=0.06))
    P.append(dict(c=(500, 745, 110), r=(215, 70, 80), col=BL2, spec=0.08))
    P.append(dict(c=(500, 775, 178), r=(34, 30, 26), col=(255, 190, 120), spec=0.5, shin=50))
    # hands
    P.append(dict(c=(388, 690, 168), r=(56, 50, 50), col=SKIN, spec=0.15, sss=(0.95, 0.6, 0.55)))
    P.append(dict(c=(612, 690, 168), r=(56, 50, 50), col=SKIN, spec=0.15, sss=(0.95, 0.6, 0.55)))
    # head
    P.append(dict(c=(500, 410, 0), r=(225, 210, 205), col=SKIN, spec=0.18, shin=18, sss=(0.95, 0.6, 0.55)))
    P.append(dict(c=(278, 430, -40), r=(42, 58, 30), col=SKIN, sss=(0.95, 0.6, 0.55)))
    P.append(dict(c=(722, 430, -40), r=(42, 58, 30), col=SKIN, sss=(0.95, 0.6, 0.55)))
    P.append(dict(c=(385, 505, 110), r=(78, 62, 100), col=SKIN, spec=0.12, sss=(0.95, 0.6, 0.55)))
    P.append(dict(c=(615, 505, 110), r=(78, 62, 100), col=SKIN, spec=0.12, sss=(0.95, 0.6, 0.55)))
    P.append(dict(c=(500, 478, 196), r=(26, 20, 30), col=SKIN, spec=0.3, sss=(0.95, 0.6, 0.55)))
    # hair tuft
    P.append(dict(c=(500, 205, 40), r=(34, 46, 40), col=HAIR, spec=0.35, shin=40))
    P.append(dict(c=(470, 220, 60), r=(26, 32, 30), col=HAIR, spec=0.35, shin=40))
    P.append(dict(c=(532, 222, 55), r=(24, 28, 30), col=HAIR, spec=0.35, shin=40))
    if mood in ("open", "happy", "worried"):
        for ex in (418, 582):
            P.append(dict(c=(ex, 415, 162), r=(56, 68, 48), col=(40, 28, 36), spec=0.9, shin=60))
    im = render(P, size)
    d = ImageDraw.Draw(im)
    s = size / 1000
    # blush
    blush = Image.new("RGBA", im.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(blush)
    for bx in (370, 630):
        bd.ellipse([(bx - 62) * s, 478 * s, (bx + 62) * s, 548 * s], fill=(255, 120, 140, 110))
    blush = blush.filter(ImageFilter.GaussianBlur(16 * s))
    im.alpha_composite(Image.composite(blush, Image.new("RGBA", im.size, (0, 0, 0, 0)), im.split()[3]))
    d = ImageDraw.Draw(im)
    if mood in ("open", "happy", "worried"):
        for ex in (418, 582):
            d.ellipse([(ex - 30) * s, 368 * s, (ex + 4) * s, 404 * s], fill=(255, 255, 255))
            d.ellipse([(ex + 12) * s, 422 * s, (ex + 26) * s, 436 * s], fill=(255, 255, 255, 220))
    else:
        for ex in (418, 582):
            d.arc([(ex - 48) * s, 380 * s, (ex + 48) * s, 440 * s], 15, 165, fill=(90, 50, 50), width=int(9 * s))
            for k in (-30, 0, 30):
                d.line([(ex + k) * s, 438 * s, (ex + k * 1.25) * s, 452 * s], fill=(90, 50, 50), width=int(5 * s))
    mc = (150, 60, 70)
    if mood == "happy":
        d.chord([455 * s, 515 * s, 545 * s, 585 * s], 0, 180, fill=(190, 70, 85))
        d.ellipse([478 * s, 552 * s, 522 * s, 580 * s], fill=(255, 140, 150))
    elif mood == "worried":
        d.arc([470 * s, 540 * s, 530 * s, 572 * s], 200, 340, fill=mc, width=int(8 * s))
        d.line([360 * s, 338 * s, 440 * s, 318 * s], fill=HAIR, width=int(10 * s))
        d.line([640 * s, 338 * s, 560 * s, 318 * s], fill=HAIR, width=int(10 * s))
        d.ellipse([690 * s, 300 * s, 730 * s, 355 * s], fill=(140, 200, 255, 230))
        d.polygon([(694 * s, 318 * s), (726 * s, 318 * s), (710 * s, 275 * s)], fill=(140, 200, 255, 230))
        d.ellipse([700 * s, 318 * s, 712 * s, 332 * s], fill=(255, 255, 255, 230))
    elif mood == "sleep":
        d.ellipse([488 * s, 540 * s, 512 * s, 562 * s], fill=(200, 100, 110))
    else:
        d.arc([470 * s, 520 * s, 530 * s, 565 * s], 20, 160, fill=mc, width=int(8 * s))
    return im


if __name__ == "__main__":
    row = Image.new("RGBA", (2000, 500), (255, 240, 230, 255))
    for i, m in enumerate(["open", "happy", "worried", "sleep"]):
        b = baby(m, 500)
        row.alpha_composite(b, (i * 500, 0))
    row.convert("RGB").save("/home/claude/vida/baby_test.png")
