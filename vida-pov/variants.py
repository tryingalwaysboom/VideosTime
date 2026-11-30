import sys, math, subprocess
import numpy as np
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter
import make_vida_2d as M

W, H, FPS = M.W, M.H, M.FPS
V = sys.argv[1]
rng = np.random.default_rng(7)


def padded(sp, pad):
    o = Image.new("RGBA", (sp.width + 2 * pad, sp.height + 2 * pad), (0, 0, 0, 0))
    o.alpha_composite(sp, (pad, pad))
    return o


def outline(sp, col, r=4):
    sp = padded(sp, r + 2)
    m = sp.split()[3].filter(ImageFilter.MaxFilter(2 * r + 1))
    b = Image.new("RGBA", sp.size, col + (0,))
    b.putalpha(m)
    b.alpha_composite(sp)
    return b


def glowed(sp, col, r=28, k=0.7):
    sp = padded(sp, r * 2)
    a = sp.split()[3].filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(r))
    g = Image.new("RGBA", sp.size, col + (0,))
    g.putalpha(a.point(lambda v: int(v * k)))
    g.alpha_composite(sp)
    return g


def wrap(name, fn):
    orig = getattr(M, name)
    @lru_cache(None)
    def w(*a):
        return fn(orig(*a))
    setattr(M, name, w)


def blobs(im, items, blur=60):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for x, y, rx, ry, c in items:
        d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=c)
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur)))


post = lambda fr, t: fr

if V == "B":  # cuento acuarela / papel
    M.YEL = (244, 196, 96)
    PAPER = (251, 244, 230)
    grain = np.asarray(Image.fromarray((rng.random((H // 2, W // 2)) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1)), np.float32) / 255
    fib = np.asarray(Image.fromarray((rng.random((H // 12, W // 12)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    tex = (0.97 + 0.035 * grain + 0.015 * fib)[..., None]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = (1 - 0.16 * 0.7 * np.clip(np.sqrt(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H / 2) / (H * .7)) ** 2), 0, 1) ** 2)[..., None]
    def post(fr, t):
        a = np.asarray(fr, np.float32) * tex * vig
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    @lru_cache(None)
    def bg_soft(c1=0, c2=0):
        im = Image.new("RGBA", (W, H), PAPER + (255,))
        blobs(im, [(150, 520, 300, 220, (168, 205, 190, 100)), (930, 880, 280, 260, (245, 190, 170, 100)), (200, 1400, 330, 240, (190, 205, 235, 100)),
                   (900, 1500, 260, 200, (250, 220, 150, 100)), (560, 300, 380, 150, (245, 200, 190, 90))])
        d = ImageDraw.Draw(im, "RGBA")
        for x, y in [(120, 780), (950, 650), (880, 1180), (200, 1100), (540, 1190), (980, 1450), (90, 1600)]:
            d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(205, 150, 120, 160))
            d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(255, 245, 230, 220))
        return im
    @lru_cache(None)
    def bg_nursery(night=False):
        im = Image.new("RGBA", (W, H), (PAPER if not night else (70, 84, 118)) + (255,))
        if night:
            blobs(im, [(850, 450, 260, 260, (255, 224, 160, 120)), (200, 1100, 300, 260, (110, 130, 180, 150))])
        else:
            blobs(im, [(200, 700, 320, 240, (255, 214, 180, 150)), (900, 900, 280, 240, (190, 215, 235, 140))])
        d = ImageDraw.Draw(im, "RGBA")
        fl = (206, 160, 118) if not night else (56, 62, 96)
        d.rectangle((0, 1400, W, H), fill=fl)
        for x in range(-100, W + 200, 180):
            d.line((x, 1400, x - 100, H), fill=(0, 0, 0, 40), width=4)
        d.ellipse((150, 1440, 930, 1660), fill=(232, 150, 140) if not night else (120, 100, 140))
        d.ellipse((200, 1470, 880, 1630), outline=(255, 235, 220, 200), width=5)
        if night:
            d.ellipse((790, 340, 960, 510), fill=(255, 238, 190)); d.ellipse((840, 320, 1000, 480), fill=(70, 84, 118))
            for sx, sy in [(160, 820), (300, 700), (880, 900), (100, 1100)]:
                d.ellipse((sx - 8, sy - 8, sx + 8, sy + 8), fill=(255, 238, 190))
        wood = (214, 176, 130, 255); ol = (150, 108, 80, 255)
        d.rounded_rectangle((110, 780, 970, 806), 13, fill=wood, outline=ol, width=3)
        for x in range(150, 960, 86):
            d.rounded_rectangle((x - 12, 780, x + 12, 1500), 12, fill=wood, outline=ol, width=3)
        return im
    M.bg_soft, M.bg_nursery = bg_soft, bg_nursery
    for n in ("onesie", "bassinet_front"):
        wrap(n, lambda s: outline(s, (140, 98, 80), 4))
    wrap("heart3d", lambda s: outline(s, (150, 70, 70), 3))
    fp = M.glass_panel
    M.glass_panel = lambda w, h, r=36, fill=(255, 255, 255, 235): fp(w, h, r, (255, 250, 238, 242) if tuple(fill[:3]) == (255, 255, 255) else fill)
elif V == "C":  # noche cósmica con brillo
    M.YEL = (255, 222, 110)
    @lru_cache(None)
    def bg_soft(c1=0, c2=0):
        y = np.linspace(0, 1, H)[:, None, None]
        img = np.array([26, 22, 70]) * (1 - y) + np.array([92, 52, 128]) * y
        im = Image.fromarray(np.broadcast_to(img, (H, W, 3)).astype(np.uint8)).convert("RGBA")
        blobs(im, [(200, 700, 300, 260, (255, 120, 200, 110)), (900, 1100, 300, 300, (90, 200, 255, 100)), (500, 1500, 420, 240, (255, 170, 120, 90))], 90)
        return im
    @lru_cache(None)
    def bg_nursery(night=False):
        im = bg_soft().copy()
        d = ImageDraw.Draw(im, "RGBA")
        d.rectangle((0, 1400, W, H), fill=(38, 28, 84, 255))
        d.ellipse((150, 1440, 930, 1660), fill=(120, 80, 170, 255))
        d.ellipse((780, 340, 960, 510), fill=(255, 244, 205)); d.ellipse((830, 320, 1000, 480), fill=(58, 40, 108))
        bc = (205, 190, 255, 235)
        d.rounded_rectangle((110, 780, 970, 806), 13, fill=bc)
        for x in range(150, 960, 86):
            d.rounded_rectangle((x - 12, 780, x + 12, 1500), 12, fill=bc)
        return im
    M.bg_soft, M.bg_nursery = bg_soft, bg_nursery
    wrap("onesie", lambda s: glowed(s, (255, 255, 255), 14, 0.35))
    wrap("bassinet_front", lambda s: glowed(s, (200, 170, 255), 20, 0.5))
    wrap("heart3d", lambda s: glowed(s, (255, 110, 170), 12, 0.6))
    stars = [(rng.random() * W, rng.random() * H, rng.random() * 6.28, 3 + rng.random() * 5) for _ in range(70)]
    def post(fr, t):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for x, y, ph, r in stars:
            a = int(255 * (0.35 + 0.65 * abs(math.sin(t * 1.6 + ph))))
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 250, 225, a))
            d.line((x - r * 2.2, y, x + r * 2.2, y), fill=(255, 250, 225, a // 2), width=2)
            d.line((x, y - r * 2.2, x, y + r * 2.2), fill=(255, 250, 225, a // 2), width=2)
        f = fr.convert("RGBA")
        f.alpha_composite(lay)
        return f.convert("RGB")


def subs2(fr, t):
    g = None
    for grp in M.GROUPS:
        if M.WORDS[grp[0]]["inicio"] - 0.05 <= t <= M.WORDS[grp[-1]]["fin"] + 0.25:
            g = grp
    if g is None:
        return
    toks = [M.WORDS[i]["p"].strip(" .,;:…") for i in g]
    if V == "C":
        toks = [x.upper() for x in toks]
    size = 84 if V == "C" else 80
    f = M.fred(size, 700 if V == "C" else 600)
    gap = 26
    bw = lambda x: f.getbbox(x)[2] - f.getbbox(x)[0]
    widths = [bw(x) for x in toks]
    total = sum(widths) + gap * (len(toks) - 1)
    sc = min(1.0, 880 / max(1, total))
    if sc < 1:
        f = M.fred(int(size * sc), 700 if V == "C" else 600)
        widths = [bw(x) for x in toks]
        total = sum(widths) + gap * (len(toks) - 1)
    act = max([j for j in range(len(g)) if M.WORDS[g[j]]["inicio"] - 0.03 <= t] or [-1])
    lay = Image.new("RGBA", (W, 220), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x = (W - total) / 2
    glow = Image.new("RGBA", (W, 220), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    if V == "B":
        d.rounded_rectangle((x - 34, 40, x + total + 34, 180), 70, fill=(255, 250, 238, 235), outline=(150, 108, 80), width=4)
    for i, (tok, wd) in enumerate(zip(toks, widths)):
        bb = f.getbbox(tok)
        y = 110 - (bb[3] - bb[1]) / 2 - bb[1]
        on = i == act
        if V == "B":
            if on:
                d.rounded_rectangle((x - 12, 58, x + wd + 12, 162), 40, fill=(214, 120, 100))
            d.text((x - bb[0], y), tok, font=f, fill=(255, 248, 236) if on else (92, 64, 52))
        else:
            col = (255, 224, 120) if on else (255, 255, 255)
            gd.text((x - bb[0], y), tok, font=f, fill=(255, 120, 210, 255) if on else (150, 120, 255, 255), stroke_width=6, stroke_fill=(255, 120, 210, 255) if on else (150, 120, 255, 255))
            d.text((x - bb[0], y), tok, font=f, fill=col)
            if on:
                d.rounded_rectangle((x, 168, x + wd, 176), 4, fill=(120, 230, 255))
        x += wd + gap
    if V == "C":
        gl = glow.filter(ImageFilter.GaussianBlur(14))
        gl.alpha_composite(lay)
        lay = gl
        sp, o = M.shadowed(lay, blur=6, off=(0, 0), op=0)
        fr.alpha_composite(sp, (-o, 420 - o))
    else:
        sp, o = M.shadowed(lay, blur=10, off=(0, 8), op=60)
        fr.alpha_composite(sp, (-o, 420 - o))

M.subs = subs2

out = sys.argv[2]
M.make_audio(f"/home/claude/vida/audio_{V}.m4a")
p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-i", f"/home/claude/vida/audio_{V}.m4a", "-map", "0:v", "-map", "1:a", "-c:a", "copy", "-c:v", "libx264", "-crf", "21",
                      "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
if len(sys.argv) > 3:
    for ts in sys.argv[3:]:
        post(M.frame_at(float(ts)), float(ts)).save(f"/home/claude/vida/v{V}_{ts}.png")
    p.stdin.close(); p.kill(); sys.exit(0)
for i in range(int(M.DUR * FPS)):
    t = i / FPS
    p.stdin.write(post(M.frame_at(t), t).tobytes())
p.stdin.close()
sys.exit(p.wait())
