import sys, math, random; sys.path.insert(0, "/home/claude/videostime/lara30"); sys.argv = ['x']
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from lara_art import font, F_BAL, F_ANTON
S = 2; N = 1080 * S
def P(v): return int(round(v * S))
def radial(c0, c1, cx=540, cy=470, r=760):
    y, x = np.mgrid[0:N, 0:N]; d = np.clip(np.hypot(x - cx*S, y - cy*S) / (r*S), 0, 1)[..., None]
    a = np.array(c0, float) * (1 - d) + np.array(c1, float) * d; return Image.fromarray(a.astype(np.uint8), "RGB").convert("RGBA")
def vgrad(w, h, ct, cb):
    t = np.linspace(0, 1, h)[:, None, None]; a = np.array(ct, float) * (1 - t) + np.array(cb, float) * t; a = np.repeat(a, w, 1); return Image.fromarray(a.astype(np.uint8), "RGB").convert("RGBA")
def shadow(im, mask, off=(0, 10), blur=14, a=90, col=(0, 0, 0)):
    m = ImageChops.offset(mask, P(off[0]), P(off[1])).filter(ImageFilter.GaussianBlur(P(blur))); l = Image.new("RGBA", im.size, col + (0,)); l.putalpha(m.point(lambda v: int(v * a / 255))); im.alpha_composite(l)
def gtext(im, xy, t, size, ctop, cbot, f=F_BAL, outline=0, ocol=(255, 255, 255), sh=True, anchor="mm", spacing=0):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).text((P(xy[0]), P(xy[1])), t, font=font(f, P(size)), fill=255, anchor=anchor)
    if outline:
        o = m.filter(ImageFilter.MaxFilter(2 * P(outline) + 1)); 
        if sh: shadow(im, o, (0, 9), 10, 110, (60, 20, 10))
        l = Image.new("RGBA", im.size, ocol + (255,)); l.putalpha(o); im.alpha_composite(l)
    elif sh: shadow(im, m, (0, 8), 8, 100, (60, 20, 10))
    bb = m.getbbox(); g = vgrad(bb[2]-bb[0], bb[3]-bb[1], ctop, cbot); full = Image.new("RGBA", im.size, (0, 0, 0, 0)); full.paste(g, (bb[0], bb[1])); full.putalpha(ImageChops.multiply(full.split()[3], m)); im.alpha_composite(full)
def sparkle(im, x, y, r, col=(255, 255, 255, 255)):
    d = ImageDraw.Draw(im); pts = []
    for i in range(8): rr = r * (1 if i % 2 == 0 else .22); a = i * math.pi / 4; pts.append((P(x + rr * math.sin(a)), P(y - rr * math.cos(a))))
    d.polygon(pts, fill=col)
def layer(): return Image.new("RGBA", (N, N), (0, 0, 0, 0))
def place(im, spr, cx, cy, rot, sh_=True):
    s = spr.rotate(rot, resample=Image.BICUBIC, expand=True)
    if sh_: shadow(im, ImageChops.offset(s.split()[3].convert("L").point(lambda v: v), 0, 0).crop((0, 0, s.width, s.height)).resize(s.size) if False else Image.new("L", im.size, 0), blur=1, a=0)
    tmp = layer(); tmp.alpha_composite(s, (P(cx) - s.width // 2, P(cy) - s.height // 2))
    if sh_: shadow(im, tmp.split()[3], (6, 14), 14, 80, (40, 10, 10))
    im.alpha_composite(tmp)
def crayon(w, l, col, dark, light):
    cw, ch = P(w), P(l); im = Image.new("RGBA", (cw + P(30), ch + P(30)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ox = oy = P(15)
    d.polygon([(ox + cw/2, oy), (ox + cw*.9, oy + ch*.22), (ox + cw*.1, oy + ch*.22)], fill=dark + (255,))
    d.polygon([(ox + cw/2, oy), (ox + cw*.9, oy + ch*.22), (ox + cw/2, oy + ch*.22)], fill=tuple(int(v*.82) for v in dark) + (255,))
    d.rounded_rectangle((ox + cw*.1, oy + ch*.2, ox + cw*.9, oy + ch), P(w*.1), fill=col + (255,))
    d.rectangle((ox + cw*.1, oy + ch*.2, ox + cw*.9, oy + ch*.26), fill=dark + (255,))
    for a, b in ((.42, .5), (.8, .88)): d.rectangle((ox + cw*.1, oy + ch*a, ox + cw*.9, oy + ch*b), fill=(255, 244, 226, 255))
    d.rectangle((ox + cw*.18, oy + ch*.28, ox + cw*.3, oy + ch*.96), fill=light + (255,)); d.rectangle((ox + cw*.74, oy + ch*.28, ox + cw*.88, oy + ch*.96), fill=tuple(int(v*.82) for v in col) + (255,))
    return im
def pencil(w, l):
    pw, pl = P(w), P(l); im = Image.new("RGBA", (pw + P(30), pl + P(30)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ox = oy = P(15); tip = P(w*1.25)
    d.polygon([(ox + pw/2, oy), (ox + pw, oy + tip), (ox, oy + tip)], fill=(244, 208, 160, 255)); d.polygon([(ox + pw/2, oy), (ox + pw, oy + tip), (ox + pw*.55, oy + tip)], fill=(226, 184, 132, 255))
    d.polygon([(ox + pw/2, oy), (ox + pw*.68, oy + tip*.34), (ox + pw*.32, oy + tip*.34)], fill=(58, 52, 56, 255))
    by = oy + tip; ey = oy + pl - P(w*.7)
    for a, b, c in ((0, .22, (255, 224, 90)), (.22, .52, (255, 200, 30)), (.52, .78, (245, 170, 12)), (.78, 1, (222, 144, 8))): d.rectangle((ox + pw*a, by, ox + pw*b, ey), fill=c + (255,))
    d.rectangle((ox, ey, ox + pw, ey + P(w*.3)), fill=(196, 204, 216, 255)); d.rectangle((ox, ey, ox + pw, ey + P(w*.08)), fill=(236, 240, 246, 255))
    for k in range(3): d.line((ox, ey + P(w*(.1 + k*.07)), ox + pw, ey + P(w*(.1 + k*.07))), fill=(150, 158, 172, 255), width=P(2))
    d.rounded_rectangle((ox, ey + P(w*.3), ox + pw, oy + pl), P(w*.2), fill=(244, 118, 140, 255)); d.rounded_rectangle((ox, ey + P(w*.3), ox + pw*.4, oy + pl), P(w*.2), fill=(250, 154, 172, 255))
    return im
def finish(im, name):
    # brilho suave no topo + vinheta leve
    g = layer(); ImageDraw.Draw(g).ellipse((P(-200), P(-520), P(1280), P(300)), fill=(255, 255, 255, 38)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(P(40))))
    o = im.resize((1080, 1080), Image.LANCZOS).convert("RGB"); o.save(f"{name}.png")
    m = Image.new("L", (1080, 1080), 0); ImageDraw.Draw(m).ellipse((0, 0, 1079, 1079), fill=255); v = Image.new("RGB", (1080, 1080), (30, 30, 34)); v.paste(o, (0, 0), m); v.resize((540, 540)).save(f"{name}_circulo.png")

# ══ 1 · Caderno espiral com "Aa" ══
im = radial((255, 236, 170), (255, 186, 70), 540, 420, 820)
for x, y, r in ((170, 200, 30), (905, 250, 22), (140, 560, 14)): sparkle(im, x, y, r, (255, 255, 255, 235))
# giz e lápis atrás do caderno
place(im, crayon(70, 340, (66, 130, 214), (36, 86, 160), (110, 170, 240)), 105, 470, -22)
nb = Image.new("RGBA", (P(640), P(640)), (0, 0, 0, 0)); d = ImageDraw.Draw(nb)
d.rounded_rectangle((0, 0, P(640), P(640)), P(34), fill=(255, 252, 244, 255)); d.rounded_rectangle((0, P(560), P(640), P(640)), P(34), fill=(246, 238, 222, 255)); d.rectangle((0, P(560), P(640), P(590)), fill=(246, 238, 222, 255))
for yy in range(150, 600, 62): d.line((P(80), P(yy), P(600), P(yy)), fill=(188, 206, 236, 255), width=P(4))
d.line((P(120), P(14), P(120), P(626)), fill=(238, 124, 124, 255), width=P(4))
for yy in range(70, 600, 80): d.ellipse((P(-14), P(yy), P(26), P(yy+40)), fill=(210, 150, 80, 255)); d.rounded_rectangle((P(-28), P(yy+14), P(52), P(yy+26)), P(6), fill=(120, 120, 134, 255))
place(im, nb, 545, 470, -5)
gtext(im, (545, 450), "Aa", 340, (255, 112, 96), (200, 28, 44), outline=0, sh=True)
place(im, pencil(76, 380), 790, 530, 140)
gtext(im, (540, 850), "aprendendo", 104, (110, 64, 40), (70, 36, 22), sh=False)
gtext(im, (540, 962), "a escrever", 122, (255, 120, 100), (206, 34, 46), outline=9, ocol=(255, 255, 255))
finish(im, "logoB1_caderno")

# ══ 2 · Selo premium (dourado + vermelho) ══
im = radial((232, 66, 70), (140, 18, 34), 540, 440, 760); d = ImageDraw.Draw(im)
for r, c in ((520, (255, 214, 110)), (502, (176, 108, 24)), (494, (255, 232, 150))): d.ellipse((P(540-r), P(540-r), P(540+r), P(540+r)), fill=c + (255,))
d.ellipse((P(540-480), P(540-480), P(540+480), P(540+480)), fill=(190, 28, 44, 255))
rg = radial((236, 70, 72), (160, 22, 38), 540, 400, 560); mk = Image.new("L", im.size, 0); ImageDraw.Draw(mk).ellipse((P(540-478), P(540-478), P(540+478), P(540+478)), fill=255); im.paste(rg, (0, 0), mk)
for k in range(48): a = k * math.tau / 48; d.ellipse((P(540 + 500*math.cos(a) - 5), P(540 + 500*math.sin(a) - 5), P(540 + 500*math.cos(a) + 5), P(540 + 500*math.sin(a) + 5)), fill=(120, 70, 14, 255))
place(im, pencil(62, 330), 540, 330, 0, sh_=False) if False else None
d = ImageDraw.Draw(im); d.ellipse((P(540-235), P(430-235), P(540+235), P(430+235)), fill=(255, 248, 232, 255)); d.ellipse((P(540-235), P(430-235), P(540+235), P(430+235)), outline=(255, 214, 110, 255), width=P(8))
gtext(im, (540, 455), "a", 470, (240, 76, 74), (176, 20, 38), sh=True)
sparkle(im, 420, 270, 22, (255, 200, 80, 255)); sparkle(im, 660, 600, 16, (255, 200, 80, 255))
place(im, crayon(64, 260, (250, 200, 60), (206, 146, 24), (255, 232, 130)), 835, 560, 52)
place(im, crayon(64, 260, (66, 130, 214), (36, 86, 160), (110, 170, 240)), 245, 560, -52)
# faixa
bn = Image.new("RGBA", im.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(bn)
bd.polygon([(P(185), P(785)), (P(250), P(785)), (P(250), P(915)), (P(185), P(915)), (P(212), P(850))], fill=(150, 20, 36, 255)); bd.polygon([(P(895), P(785)), (P(830), P(785)), (P(830), P(915)), (P(895), P(915)), (P(868), P(850))], fill=(150, 20, 36, 255))
bd.rounded_rectangle((P(215), P(758), P(865), P(905)), P(18), fill=(255, 226, 120, 255)); bd.rounded_rectangle((P(215), P(758), P(865), P(820)), P(18), fill=(255, 240, 170, 255)); bd.rectangle((P(215), P(804), P(865), P(820)), fill=(255, 240, 170, 255))
shadow(im, bn.split()[3], (0, 12), 10, 100, (50, 10, 10)); im.alpha_composite(bn)
gtext(im, (540, 800), "aprendendo a", 62, (150, 22, 38), (110, 14, 30), sh=False)
gtext(im, (540, 864), "ESCREVER", 92, (190, 28, 44), (130, 14, 32), f=F_ANTON, sh=False)
finish(im, "logoB2_selo")

# ══ 3 · Lápis a escrever (céu + coração) ══
im = radial((140, 214, 246), (52, 120, 196), 540, 380, 820); d = ImageDraw.Draw(im)
d.ellipse((P(-300), P(690), P(1380), P(1700)), fill=(60, 138, 206, 255)); d.ellipse((P(-300), P(730), P(1380), P(1700)), fill=(46, 112, 186, 255))
for x, y, r in ((170, 210, 26), (330, 130, 16), (905, 330, 22), (120, 520, 14)): sparkle(im, x, y, r)
# nuvens
for cx, cy, s_ in ((880, 150, 1.0), (140, 700, .8)):
    for dx, dy, rr in ((0, 0, 44), (50, 12, 36), (-48, 14, 32), (10, 22, 40)): d.ellipse((P(cx+dx*s_-rr*s_), P(cy+dy*s_-rr*s_), P(cx+dx*s_+rr*s_), P(cy+dy*s_+rr*s_)), fill=(255, 255, 255, 235))
# traço cursivo com laço e coração
pts = [(180 + t * 510, 620 - (math.sin(t * math.pi * 3.2) + .588) * 52) for t in np.linspace(0, 1, 160)]
tr = layer(); ImageDraw.Draw(tr).line([(P(x), P(y)) for x, y in pts], fill=(255, 255, 255, 255), width=P(18), joint="curve")
for q in (pts[0], pts[-1]): ImageDraw.Draw(tr).ellipse((P(q[0]-9), P(q[1]-9), P(q[0]+9), P(q[1]+9)), fill=(255, 255, 255, 255))
shadow(im, tr.split()[3], (0, 8), 6, 70, (10, 40, 90)); im.alpha_composite(tr)
pe = pencil(90, 440); place(im, pe, 831, 451, 140)
gtext(im, (540, 815), "aprendendo", 106, (255, 255, 255), (214, 236, 255), sh=True)
gtext(im, (540, 935), "a escrever", 130, (255, 236, 120), (255, 184, 28), outline=9, ocol=(60, 40, 120) if False else (255, 255, 255))
finish(im, "logoB3_lapis")
