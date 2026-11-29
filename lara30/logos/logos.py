import sys, math; sys.path.insert(0, "/home/claude/videostime/lara30"); sys.argv = ['x']
from PIL import Image, ImageDraw, ImageFilter
import lara_art as A
from lara_art import font, F_BAL, F_ANTON
S = 2; N = 1080 * S
def canvas(bg): return Image.new("RGBA", (N, N), bg + (255,))
def sh(im, box, r=0, off=(0, 14), a=70):
    s = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(s); d.rounded_rectangle((box[0]+off[0]*S, box[1]+off[1]*S, box[2]+off[0]*S, box[3]+off[1]*S), r*S, fill=(0, 0, 0, a))
    im.alpha_composite(s.filter(ImageFilter.GaussianBlur(16*S)))
def crayon(w, l, col, dark, rot, c, S_=S):
    cw, ch = int(w*S_), int(l*S_); im = Image.new("RGBA", (cw+40*S_, ch+40*S_), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ox, oy = 20*S_, 20*S_
    d.polygon([(ox+cw/2, oy), (ox+cw*.88, oy+ch*.2), (ox+cw*.12, oy+ch*.2)], fill=dark+(255,))
    d.rounded_rectangle((ox+cw*.12, oy+ch*.18, ox+cw*.88, oy+ch), cw*.08, fill=col+(255,))
    d.rectangle((ox+cw*.12, oy+ch*.4, ox+cw*.88, oy+ch*.47), fill=(255, 238, 214, 255)); d.rectangle((ox+cw*.12, oy+ch*.78, ox+cw*.88, oy+ch*.85), fill=(255, 238, 214, 255))
    d.rectangle((ox+cw*.17, oy+ch*.2, ox+cw*.3, oy+ch), fill=tuple(min(255, v+30) for v in col)+(255,))
    return im.rotate(rot, resample=Image.BICUBIC, expand=True)
def text(im, xy, t, size, fill, anchor="mm", f=F_BAL, stroke=0, sc=(0, 0, 0)):
    ImageDraw.Draw(im).text((xy[0]*S, xy[1]*S), t, font=font(f, size*S), fill=fill, anchor=anchor, stroke_width=stroke*S, stroke_fill=sc)
def paper(im, cx, cy, w, h, rot, lines=True):
    p = Image.new("RGBA", (int(w*S)+80*S, int(h*S)+80*S), (0, 0, 0, 0)); d = ImageDraw.Draw(p); b = (40*S, 40*S, 40*S+int(w*S), 40*S+int(h*S))
    d.rounded_rectangle(b, 26*S, fill=(255, 252, 244, 255))
    if lines:
        y = b[1] + 120*S
        while y < b[3] - 40*S: d.line((b[0]+40*S, y, b[2]-40*S, y), fill=(190, 205, 232, 255), width=4*S); y += 70*S
        d.line((b[0]+110*S, b[1]+10*S, b[0]+110*S, b[3]-10*S), fill=(236, 120, 120, 255), width=4*S)
    p = p.rotate(rot, resample=Image.BICUBIC, expand=True); sh(im, (cx*S-p.width//2+40*S, cy*S-p.height//2+40*S, cx*S+p.width//2-40*S, cy*S+p.height//2-40*S), 26)
    im.alpha_composite(p, (int(cx*S-p.width/2), int(cy*S-p.height/2)))
def stars(im, pts, col):
    d = ImageDraw.Draw(im)
    for x, y, r in pts:
        pl = [(x*S+(r*(1 if i%2==0 else .42))*S*math.sin(i*math.pi/4)*1, y*S-(r*(1 if i%2==0 else .42))*S*math.cos(i*math.pi/4)) for i in range(8)]; d.polygon(pl, fill=col)
def out(im, n):
    im = im.resize((1080, 1080), Image.LANCZOS).convert("RGB"); im.save(f"{n}.png")
    m = Image.new("L", (1080, 1080), 0); ImageDraw.Draw(m).ellipse((0, 0, 1079, 1079), fill=255); v = Image.new("RGB", (1080, 1080), (30, 30, 34)); v.paste(im, (0, 0), m); v.resize((540, 540)).save(f"{n}_circulo.png")

# ── Opção 1: caderno com "Aa" escrito à mão + giz ──
im = canvas((255, 205, 84)); d = ImageDraw.Draw(im)
d.ellipse((-200*S, 640*S, 700*S, 1500*S), fill=(255, 190, 60, 255))
paper(im, 520, 470, 640, 640, -5)
t = Image.new("RGBA", im.size, (0, 0, 0, 0)); A.kid_text(t, (330, 600), "Aa", 300, (214, 48, 49), seed=5, jit=.8, width=26) if False else None
text(im, (520, 470), "Aa", 360, (214, 48, 49), f=F_BAL)
cr = crayon(70, 300, (66, 130, 210), (40, 90, 160), -38, im); im.alpha_composite(cr, (int(655*S), int(470*S)))
text(im, (540, 870), "aprendendo", 104, (70, 40, 26)); text(im, (540, 965), "a escrever", 104, (214, 48, 49))
stars(im, [(170, 190, 26), (900, 230, 20), (880, 700, 16)], (255, 255, 255, 255)); out(im, "logo1_caderno")

# ── Opção 2: "a" gigante em giz vermelho sobre fundo vermelho-escuro, estilo selo ──
im = canvas((196, 38, 46)); d = ImageDraw.Draw(im)
for r, c in ((520, (206, 52, 58)), (440, (214, 66, 70))): d.ellipse(((540-r)*S, (500-r)*S, (540+r)*S, (500+r)*S), fill=c+(255,))
d.ellipse((290*S, 250*S, 790*S, 750*S), fill=(255, 248, 235, 255))
text(im, (540, 520), "a", 600, (196, 38, 46), f=F_BAL)
cr = crayon(62, 250, (250, 200, 60), (210, 150, 30), 35, im); im.alpha_composite(cr, (int(700*S), int(470*S)))
cr = crayon(62, 250, (70, 140, 210), (40, 90, 160), -35, im); im.alpha_composite(cr, (int(160*S), int(470*S)))
text(im, (540, 835), "APRENDENDO A", 74, (255, 232, 190), f=F_ANTON); text(im, (540, 935), "ESCREVER", 120, (255, 255, 255), f=F_ANTON)
stars(im, [(215, 215, 22), (865, 235, 26), (130, 640, 14)], (255, 222, 120, 255)); out(im, "logo2_a_selo")

# ── Opção 3: lápis grande + traço ondulado que forma coração, fundo azul-céu ──
im = canvas((96, 176, 220)); d = ImageDraw.Draw(im)
d.ellipse((-260*S, 700*S, 1340*S, 1500*S), fill=(76, 154, 204, 255))
# traço ondulado em giz branco
pts = [(150+i*14, 600+math.sin(i*.55)*34) for i in range(0, 56)]
d.line([(x*S, y*S) for x, y in pts], fill=(255, 255, 255, 255), width=16*S, joint="curve")
for q in (pts[0], pts[-1]): d.ellipse(((q[0]-8)*S, (q[1]-8)*S, (q[0]+8)*S, (q[1]+8)*S), fill=(255, 255, 255, 255))
# lápis amarelo diagonal
pw, pl_ = 120, 560; pen = Image.new("RGBA", (pw*S+80*S, pl_*S+80*S), (0, 0, 0, 0)); pd = ImageDraw.Draw(pen); ox = 40*S
pd.polygon([(ox+pw*S/2, 40*S), (ox+pw*S*.98, 40*S+150*S), (ox+pw*S*.02, 40*S+150*S)], fill=(240, 206, 160, 255))
pd.polygon([(ox+pw*S/2, 40*S), (ox+pw*S*.64, 40*S+52*S), (ox+pw*S*.36, 40*S+52*S)], fill=(70, 60, 60, 255))
pd.rectangle((ox, 40*S+150*S, ox+pw*S, 40*S+pl_*S-60*S), fill=(255, 205, 40, 255)); pd.rectangle((ox+pw*S*.62, 40*S+150*S, ox+pw*S, 40*S+pl_*S-60*S), fill=(238, 178, 20, 255))
pd.rectangle((ox, 40*S+pl_*S-60*S, ox+pw*S, 40*S+pl_*S-30*S), fill=(190, 200, 214, 255)); pd.rounded_rectangle((ox, 40*S+pl_*S-30*S, ox+pw*S, 40*S+pl_*S+6*S), 14*S, fill=(240, 120, 140, 255))
pen = pen.rotate(40, resample=Image.BICUBIC, expand=True); im.alpha_composite(pen, (int(610*S-pen.width/2), int(330*S-pen.height/2)))
text(im, (540, 800), "aprendendo", 108, (255, 255, 255)); text(im, (540, 920), "a escrever", 128, (255, 224, 90))
stars(im, [(180, 220, 24), (330, 140, 16), (900, 650, 20)], (255, 255, 255, 255)); out(im, "logo3_lapis")
