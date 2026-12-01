import os, sys, math, random; sys.argv = [sys.argv[0]]
import render_d1 as D, art as A
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920; K = 2
bg = A._grad(W, H, (10, 56, 52), (26, 112, 90)).convert("RGBA"); r = random.Random(8)
bo = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(bo)
for i in range(26):
    x, y, rr = r.uniform(0, W), r.uniform(150, 1750), r.uniform(30, 90); col = [(255, 214, 120), (255, 150, 180), (150, 220, 255), (255, 255, 255)][i % 4]; bd.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col + (46,))
bg.alpha_composite(bo.filter(ImageFilter.GaussianBlur(14)))
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((90, 520, 990, 1420), fill=(255, 224, 140, 90)); bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
# número gigante del día en una insignia dorada
d.ellipse((540 - 200, 270 - 0, 540 + 200, 270 + 400), fill=(8, 44, 40, 255)); d.ellipse((540 - 186, 284, 540 + 186, 656), fill=A.GOLD, outline=(255, 246, 226), width=10)
d.text((540, 480), "1", font=A.font(A.F_ANTON, 330), fill=(22, 96, 76), anchor="mm")
d.rounded_rectangle((420, 262, 660, 340), 38, fill=(22, 96, 76, 255), outline=(255, 255, 255), width=6); d.text((540, 302), "TAG", font=A.font(A.F_ANTON, 56), fill=(255, 255, 255), anchor="mm")
for (x, y, s, col) in ((290, 440, 40, (255, 255, 255)), (800, 540, 32, (255, 140, 170)), (790, 360, 26, (130, 210, 255))):
    pts = []
    for i in range(8):
        a_ = i * math.pi / 4 - math.pi / 2; rr = s if i % 2 == 0 else s * .28; pts.append((x + rr * math.cos(a_), y + rr * math.sin(a_)))
    d.polygon(pts, fill=col)
# Lena asomando detrás del papel
_l = A.bust("lena", "sad", 0); _l = _l.crop((0, 0, _l.width, int(_l.height * .86))); D.spr(c, _l, 540, 1310 - int(_l.height * .07 * .8), .8)
p, _ = A.papier("PONI", seed=1, jit=1.8)
sh = Image.new("RGBA", p.size, (0, 0, 0, 0)); D.spr(c, p, 540, 960, .55, -3)
# signo de interrogación rojo
cx, cy = 800, 740; d = ImageDraw.Draw(c); d.ellipse((cx - 70, cy - 70, cx + 70, cy + 70), fill=A.ROT, outline=(255, 255, 255), width=8); d.text((cx, cy + 6), "?", font=A.font(A.F_ANTON, 112), fill=(255, 255, 255), anchor="mm")
# banner del gancho (dentro de la zona central 3:4)
d.rounded_rectangle((120, 1536, 960, 1650), 44, fill=(22, 96, 76, 255), outline=(255, 255, 255), width=7)
d.text((540, 1594), "NUR EIN P?", font=A.font(A.F_ANTON, 88), fill=(255, 255, 255), anchor="mm")
SC = .78; fg = c.resize((int(W * SC), int(H * SC)), Image.LANCZOS); bg.alpha_composite(fg, ((W - fg.width) // 2, (H - fg.height) // 2)); c = bg
c.convert("RGB").save(os.path.join(D.HERE, "portada_tag1.jpg"), quality=92)
