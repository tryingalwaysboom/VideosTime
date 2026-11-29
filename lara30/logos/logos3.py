import math, random
src = open("/home/claude/videostime/lara30/logos/logos2.py").read(); exec(src[:src.index("# ══ 1")])   # reutiliza helpers (P, radial, gtext, pencil, crayon, shadow, sparkle, place...)
import lara_art as LA
FD = LA.FD; F_HAND = LA.F_HAND; F_ORB = FD + "/Orbitron.ttf"
F_ARCH = "/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"; F_POP = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"; F_POPB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
rng = np.random.default_rng(7)
def solid(c): return Image.new("RGBA", (N, N), c + (255,))
def grain(im, amt=14):
    n = rng.normal(0, amt, (N, N, 1)); a = np.array(im.convert("RGB"), float) + n; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
def out3(im, name):
    o = im.resize((1080, 1080), Image.LANCZOS).convert("RGB"); o.save(f"{name}.png")
    m = Image.new("L", (1080, 1080), 0); ImageDraw.Draw(m).ellipse((0, 0, 1079, 1079), fill=255); v = Image.new("RGB", (1080, 1080), (30, 30, 34)); v.paste(o, (0, 0), m); v.resize((540, 540)).save(f"{name}_circulo.png")
def spaced(im, xy, t, size, fill, f=F_POP, sp=10, anchor="m"):
    ft = font(f, P(size)); ws = [ft.getlength(c) for c in t]; tot = sum(ws) + P(sp) * (len(t) - 1); x = P(xy[0]) - tot / 2 if anchor == "m" else P(xy[0]); d = ImageDraw.Draw(im)
    for c, w in zip(t, ws): d.text((x, P(xy[1])), c, font=ft, fill=fill, anchor="lm"); x += w + P(sp)
def ctext(im, c, r, t, size, f, fill, center=0, bottom=False, sp=0):
    ft = font(f, P(size)); ws = [ft.getlength(ch) + P(sp) for ch in t]; tot = sum(ws); span = tot / P(r); a = -span / 2; 
    for ch, w in zip(t, ws):
        mid = a + w / P(r) / 2; a += w / P(r); g = Image.new("RGBA", (P(size * 2), P(size * 2)), (0, 0, 0, 0)); ImageDraw.Draw(g).text((P(size), P(size)), ch, font=ft, fill=fill, anchor="mm")
        if not bottom: th = center + mid; pos = (P(c[0]) + P(r) * math.sin(th), P(c[1]) - P(r) * math.cos(th)); rot = -math.degrees(th)
        else: ph = center + mid; pos = (P(c[0]) + P(r) * math.sin(ph), P(c[1]) + P(r) * math.cos(ph)); rot = math.degrees(ph)
        g = g.rotate(rot, resample=Image.BICUBIC); im.alpha_composite(g, (int(pos[0] - g.width / 2), int(pos[1] - g.height / 2)))

# ═══ 1 · MINIMALISTA GEOMÉTRICO — "a" feito de círculo + lápis ═══
im = solid((18, 78, 84)); d = ImageDraw.Draw(im)
d.ellipse((P(540-470), P(470-470), P(540+470), P(470+470)), fill=(24, 94, 100, 255))
cx, cy, R = 500, 440, 150
d.ellipse((P(cx-R), P(cy-R), P(cx+R), P(cy+R)), outline=(250, 244, 228, 255), width=P(58))
sx = cx + R + 29 - 29; d.rectangle((P(sx+R*0.0+0), P(cy-R), P(sx+58), P(cy+R+70)), fill=(250, 244, 228, 255)) if False else None
d.rectangle((P(cx+R-29), P(cy-R-8), P(cx+R+29), P(cy+R+10)), fill=(250, 244, 228, 255))
# ponta de lápis a sair da haste do "a"
d.polygon([(P(cx+R-29), P(cy+R+10)), (P(cx+R+29), P(cy+R+10)), (P(cx+R), P(cy+R+110))], fill=(244, 196, 120, 255)); d.polygon([(P(cx+R-9), P(cy+R+84)), (P(cx+R+9), P(cy+R+84)), (P(cx+R), P(cy+R+110))], fill=(40, 40, 46, 255))
d.ellipse((P(cx+R-14-210), P(cy-R-60), P(cx+R+14-210+40), P(cy-R-60+40)), fill=(255, 112, 92, 255)) if False else None
d.ellipse((P(740), P(236), P(780), P(276)), fill=(255, 112, 92, 255))
spaced(im, (540, 800), "APRENDENDO", 54, (250, 244, 228, 255), F_POPB, 16); spaced(im, (540, 872), "A ESCREVER", 54, (255, 190, 120, 255), F_POPB, 16)
d.line((P(430), P(738), P(650), P(738)), fill=(255, 112, 92, 255), width=P(5)); out3(im, "logoC1_minimal")

# ═══ 2 · CALIGRAFIA ELEGANTE sobre papel creme ═══
im = grain(solid((250, 241, 222)), 7); d = ImageDraw.Draw(im)
for y in range(150, 1000, 68): d.line((P(0), P(y), P(1080), P(y)), fill=(206, 214, 228, 255), width=P(3))
d.line((P(150), P(0), P(150), P(1080)), fill=(236, 150, 150, 255), width=P(4))
tx = layer(); td = ImageDraw.Draw(tx)
td.text((P(520), P(385)), "aprendendo", font=font(F_HAND, P(190)), fill=(28, 52, 110, 255), anchor="mm")
td.text((P(520), P(600)), "a escrever", font=font(F_HAND, P(215)), fill=(190, 34, 48, 255), anchor="mm")
tx = tx.rotate(-4, resample=Image.BICUBIC, center=(P(540), P(500))); shadow(im, tx.split()[3], (3, 5), 4, 60, (30, 20, 20)); im.alpha_composite(tx)
sw = layer(); sd = ImageDraw.Draw(sw); pts = [(250 + t * 600, 770 + math.sin(t * math.pi * 1.2) * 26 - t * 40) for t in np.linspace(0, 1, 120)]
for i, (x, y) in enumerate(pts): w = 4 + 22 * math.sin(min(1, i / 119) * math.pi) ** .8; sd.ellipse((P(x - w / 2), P(y - w / 2), P(x + w / 2), P(y + w / 2)), fill=(190, 34, 48, 255))
im.alpha_composite(sw)
for x, y, r in ((860, 735, 10), (885, 760, 6), (232, 790, 7), (900, 700, 4)): d.ellipse((P(x-r), P(y-r), P(x+r), P(y+r)), fill=(190, 34, 48, 255))
place(im, pencil(46, 250), 840, 830, 48, sh_=True); out3(im, "logoC2_caligrafia")

# ═══ 3 · SELO VINTAGE (carimbo azul-marinho + mostarda) ═══
im = solid((20, 36, 82)); d = ImageDraw.Draw(im)
for r, c in ((520, (232, 176, 52)), (506, (20, 36, 82)), (474, (232, 176, 52)), (466, (20, 36, 82))): d.ellipse((P(540-r), P(540-r), P(540+r), P(540+r)), fill=c + (255,))
d.ellipse((P(540-300), P(540-300), P(540+300), P(540+300)), fill=(246, 234, 206, 255)); d.ellipse((P(540-286), P(540-286), P(540+286), P(540+286)), outline=(20, 36, 82, 255), width=P(5))
ctext(im, (540, 540), 392, "APRENDENDO A ESCREVER", 66, F_ARCH, (246, 214, 110, 255), 0, False, 6)
ctext(im, (540, 540), 392, "LETRA POR LETRA", 56, F_ARCH, (246, 214, 110, 255), 0, True, 8)
# lápis plano no centro
pen = layer(); pd_ = ImageDraw.Draw(pen); cxp, cyp = 540, 540
def poly(pts, c): pd_.polygon([(P(cxp + x), P(cyp + y)) for x, y in pts], fill=c + (255,))
poly([(-180, 40), (-120, 0), (-120, 80)], (232, 190, 130)); poly([(-180, 40), (-150, 22), (-150, 58)], (40, 40, 46))
poly([(-120, 0), (150, 0), (150, 80), (-120, 80)], (232, 176, 52)); poly([(-120, 40), (150, 40), (150, 80), (-120, 80)], (206, 146, 24))
poly([(150, 0), (176, 0), (176, 80), (150, 80)], (190, 196, 210)); poly([(176, 0), (230, 0), (230, 80), (176, 80)], (222, 92, 100))
for lx in (158, 168): pd_.line((P(cxp + lx), P(cyp), P(cxp + lx), P(cyp + 80)), fill=(120, 126, 140, 255), width=P(3))
pen = pen.rotate(30, resample=Image.BICUBIC, center=(P(540), P(540))); im.alpha_composite(pen)
d = ImageDraw.Draw(im); d.text((P(540), P(690)), "desde 2026", font=font(F_POPB, P(34)), fill=(20, 36, 82, 255), anchor="mm") if False else None
im = grain(im, 8); out3(im, "logoC3_vintage")

# ═══ 4 · NEON em fundo escuro ═══
im = radial((54, 20, 92), (14, 8, 34), 540, 460, 760); gl = layer(); gd = ImageDraw.Draw(gl)
def neon_line(pts, col, w=14): gd.line([(P(x), P(y)) for x, y in pts], fill=col + (255,), width=P(w), joint="curve"); [gd.ellipse((P(q[0]-w/2), P(q[1]-w/2), P(q[0]+w/2), P(q[1]+w/2)), fill=col + (255,)) for q in (pts[0], pts[-1])]
# lápis neon (contorno)
ang = math.radians(-35); ux, uy = math.cos(ang), math.sin(ang); nx, ny = -uy, ux
def pt(s, o): return (540 + ux * s + nx * o, 400 + uy * s + ny * o)
body = [pt(-170, -52), pt(150, -52), pt(150, 52), pt(-170, 52), pt(-170, -52)]; neon_line(body, (255, 80, 190)); neon_line([pt(-170, -52), pt(-300, 0), pt(-170, 52)], (255, 80, 190)); neon_line([pt(-300, 0), pt(-262, -14)], (80, 230, 255), 12); neon_line([pt(-300, 0), pt(-262, 14)], (80, 230, 255), 12)
neon_line([pt(150, -52), pt(150, 52)], (255, 80, 190)); neon_line([pt(200, -52), pt(200, 52)], (255, 80, 190)); neon_line([pt(150, -52), pt(200, -52), pt(200, 52), pt(150, 52)], (255, 80, 190)); neon_line([pt(-170, 0), pt(150, 0)], (255, 80, 190), 8)
# traço neon que "escreve"
wv = [(160 + t * 420, 660 + math.sin(t * math.pi * 4) * 26) for t in np.linspace(0, 1, 140)]; neon_line(wv, (80, 230, 255), 12)
for rad, a in ((46, 150), (22, 190), (9, 255)):
    g2 = gl.filter(ImageFilter.GaussianBlur(P(rad))); g2.putalpha(g2.split()[3].point(lambda v, a=a: min(255, int(v * a / 120)))); im.alpha_composite(g2)
core = gl.copy(); core = core.filter(ImageFilter.MinFilter(P(5) | 1)); cr_ = Image.new("RGBA", im.size, (255, 255, 255, 255)); cr_.putalpha(core.split()[3].point(lambda v: int(v * .9))); im.alpha_composite(cr_)
nl = layer(); nd = ImageDraw.Draw(nl)
for txt, y, sz, col in (("aprendendo", 820, 118, (255, 120, 210)), ("a escrever", 930, 130, (100, 236, 255))):
    t_ = layer(); ImageDraw.Draw(t_).text((P(540), P(y)), txt, font=font(F_BAL, P(sz)), fill=col + (255,), anchor="mm")
    for rad, a in ((30, 130), (12, 170)): g2 = t_.filter(ImageFilter.GaussianBlur(P(rad))); g2.putalpha(g2.split()[3].point(lambda v, a=a: min(255, int(v * a / 120)))); im.alpha_composite(g2)
    im.alpha_composite(t_); w_ = layer(); ImageDraw.Draw(w_).text((P(540), P(y)), txt, font=font(F_BAL, P(sz)), fill=(255, 255, 255, 120), anchor="mm"); im.alpha_composite(w_.filter(ImageFilter.GaussianBlur(P(1.5))))
for x, y, r in ((190, 200, 22), (880, 250, 26), (130, 520, 12), (940, 560, 14)): sparkle(im, x, y, r, (255, 255, 255, 255))
out3(im, "logoC4_neon")

# ═══ 5 · BLOCOS DE ALFABETO 3D (brinquedo de madeira, cores pastel) ═══
im = radial((255, 242, 224), (255, 214, 200), 540, 400, 820); d = ImageDraw.Draw(im)
for x, y, r, c in ((150, 190, 60, (255, 207, 120)), (940, 240, 44, (160, 214, 240)), (110, 640, 36, (255, 170, 170)), (960, 640, 50, (190, 230, 190))): d.ellipse((P(x-r), P(y-r), P(x+r), P(y+r)), fill=c + (150,))
d.rectangle((0, P(760), P(1080), P(1080)), fill=(236, 190, 140, 255)); d.rectangle((0, P(760), P(1080), P(772)), fill=(214, 164, 112, 255))
def cube(letter, s, fc, tc, sc, lc, rot, cx, cy):
    L = layer(); ld = ImageDraw.Draw(L); h = s * .28
    ld.polygon([(P(0), P(h)), (P(h*.9), P(0)), (P(s+h*.9), P(0)), (P(s), P(h))], fill=tc + (255,))
    ld.polygon([(P(s), P(h)), (P(s+h*.9), P(0)), (P(s+h*.9), P(s)), (P(s), P(s+h))], fill=sc + (255,))
    ld.rounded_rectangle((P(0), P(h), P(s), P(s+h)), P(14), fill=fc + (255,)); ld.rounded_rectangle((P(10), P(h+10), P(s-10), P(s+h-10)), P(10), outline=tuple(min(255, v+22) for v in fc) + (255,), width=P(5))
    ld.text((P(s/2), P(h+s/2)), letter, font=font(F_ARCH, P(s*.62)), fill=lc + (255,), anchor="mm")
    bb = L.getbbox(); L = L.crop(bb).rotate(rot, resample=Image.BICUBIC, expand=True); tmp = layer(); tmp.alpha_composite(L, (P(cx) - L.width // 2, P(cy) - L.height // 2)); shadow(im, tmp.split()[3], (8, 16), 12, 90, (90, 50, 20)); im.alpha_composite(tmp)
cube("A", 236, (232, 70, 70), (246, 112, 108), (176, 40, 52), (255, 246, 230), -8, 355, 595)
cube("B", 236, (64, 140, 222), (112, 178, 246), (38, 98, 170), (255, 246, 230), 6, 690, 600)
cube("C", 236, (255, 196, 44), (255, 222, 110), (214, 150, 16), (160, 40, 44), -3, 520, 360)
gtext(im, (540, 858), "aprendendo", 92, (130, 74, 44), (96, 52, 30), sh=False); gtext(im, (540, 960), "a escrever", 104, (232, 70, 70), (190, 36, 52), outline=7, ocol=(255, 255, 255))
out3(im, "logoC5_blocos")

# ═══ 6 · QUADRO DE GIZ com moldura de madeira ═══
im = solid((156, 108, 64)); d = ImageDraw.Draw(im)
for k in range(0, 1080, 26): d.line((P(0), P(k), P(1080), P(k + 8)), fill=(142, 96, 56, 255), width=P(2))
d.ellipse((P(540-480), P(540-480), P(540+480), P(540+480)), fill=(120, 80, 44, 255)); bd = radial((58, 92, 80), (28, 52, 46), 540, 480, 520); mk = Image.new("L", im.size, 0); ImageDraw.Draw(mk).ellipse((P(540-452), P(540-452), P(540+452), P(540+452)), fill=255); im.paste(bd, (0, 0), mk)
sm = layer(); ImageDraw.Draw(sm).ellipse((P(200), P(260), P(860), P(760)), fill=(255, 255, 255, 22)); im.alpha_composite(sm.filter(ImageFilter.GaussianBlur(P(70))))
ch = Image.new("L", im.size, 0); cd = ImageDraw.Draw(ch)
cd.text((P(540), P(330)), "a", font=font(F_HAND, P(420)), fill=255, anchor="mm")
cd.text((P(540), P(600)), "aprendendo", font=font(F_HAND, P(150)), fill=255, anchor="mm"); cd.text((P(540), P(745)), "a escrever", font=font(F_HAND, P(168)), fill=255, anchor="mm")
cd.line([(P(300), P(840)), (P(400), P(824)), (P(540), P(840)), (P(690), P(822)), (P(780), P(836))], fill=255, width=P(8), joint="curve")
for x, y, r in ((200, 300, 22), (860, 330, 26), (240, 480, 14), (830, 500, 12)):
    for i in range(8): a_ = i * math.pi / 4; cd.line((P(x), P(y), P(x + r * math.cos(a_)), P(y + r * math.sin(a_))), fill=255, width=P(5))
cd.rectangle((0, 0, 0, 0), fill=0)
nz = (rng.random((N, N)) > .2).astype(np.uint8) * 255; nzi = Image.fromarray(nz, "L").filter(ImageFilter.GaussianBlur(.8)); a = ImageChops.multiply(ch.filter(ImageFilter.GaussianBlur(1.0)), nzi)
dust = ch.filter(ImageFilter.GaussianBlur(P(10))).point(lambda v: int(v * .18)); chalk = Image.new("RGBA", im.size, (246, 246, 240, 255)); chalk.putalpha(a); dl = Image.new("RGBA", im.size, (246, 246, 240, 255)); dl.putalpha(dust)
im.alpha_composite(dl); im.alpha_composite(chalk)
# giz amarelo a desenhar abaixo
place(im, crayon(48, 180, (250, 214, 90), (214, 164, 40), (255, 236, 150)), 850, 560, 62, sh_=True) if False else None
im = grain(im, 6); out3(im, "logoC6_quadro")
