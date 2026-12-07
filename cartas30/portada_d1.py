import os, sys, math, random; sys.argv = [sys.argv[0]]
import render_d1 as D, art as A
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920   # zona segura 3:4 = y 240..1680; todo el contenido va dentro y centrado
bg = A.patio_blur(False).copy().convert("RGBA"); bg.alpha_composite(Image.new("RGBA", (W, H), (255, 196, 120, 90)))
rays = Image.new("RGBA", (W, H), (0, 0, 0, 0)); rd = ImageDraw.Draw(rays)
for i in range(18):
    a0 = i * math.pi / 9; a1 = a0 + math.pi / 18; rd.polygon([(540, 880), (540 + 1900 * math.cos(a0), 880 + 1900 * math.sin(a0)), (540 + 1900 * math.cos(a1), 880 + 1900 * math.sin(a1))], fill=(255, 238, 190, 46))
bg.alpha_composite(rays.filter(ImageFilter.GaussianBlur(6)))
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((90, 440, 990, 1340), fill=(255, 236, 176, 150)); bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
r = random.Random(4); bo = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(bo)
for i in range(22): x, y, rr = r.uniform(0, W), r.uniform(260, 1660), r.uniform(18, 54); bd.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 250, 220, 50))
bg.alpha_composite(bo.filter(ImageFilter.GaussianBlur(5)))
vg = Image.new("L", (W, H), 0); ImageDraw.Draw(vg).ellipse((-150, 60, W + 150, H - 60), fill=255); vg = vg.filter(ImageFilter.GaussianBlur(150))
dk = Image.new("RGBA", (W, H), (70, 28, 18, 0)); dk.putalpha(vg.point(lambda v: 140 - int(v * 140 / 255))); bg.alpha_composite(dk)
c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
# cuerda del tendedero con etiqueta DÍA 1 colgada en el centro
ry = lambda x: 296 + 22 * math.sin(math.pi * (x - 70) / 940)
d.line([(x, ry(x) + 5) for x in range(70, 1011, 20)], fill=(0, 0, 0, 60), width=9); d.line([(x, ry(x)) for x in range(70, 1011, 20)], fill=(250, 242, 220, 255), width=9)
for x in (70, 1010): d.ellipse((x - 12, ry(x) - 12, x + 12, ry(x) + 12), fill=(150, 100, 60, 255))
tag = Image.new("RGBA", (460, 220), (0, 0, 0, 0)); td = ImageDraw.Draw(tag)
td.rounded_rectangle((18, 26, 446, 206), 40, fill=(0, 0, 0, 80)); td.rounded_rectangle((10, 12, 438, 192), 40, fill=(255, 248, 228, 255), outline=(214, 164, 98, 255), width=9)
td.text((224, 106), "DÍA 1", font=A.font(A.F_ANTON, 128), fill=(176, 62, 40, 255), anchor="mm", stroke_width=2, stroke_fill=(120, 40, 24))
c.alpha_composite(tag, (540 - 230, int(ry(540)) + 20))
for px in (410, 630): c.alpha_composite(A.pinza(), (px - 22, int(ry(px)) - 30))
board = D.pizarra(2.0, 0.0, slide=3.5).crop((40, 326, 1040, 1236)); D.spr(c, board, 540, 905, .74, -3)
_s = .8; _b = A.bust("sad", 0).crop((0, 0, 800, 790)); D.spr(c, _b, 540, 1262 - 470 * _s + 395 * _s, _s)
d.rounded_rectangle((110, 1470, 970, 1650), 46, fill=(0, 0, 0, 90)); d.rounded_rectangle((100, 1458, 960, 1638), 46, fill=(176, 62, 40, 255), outline=(255, 255, 255, 255), width=8)
d.text((530, 1516), "¡SE ME CAYÓ", font=A.font(A.F_ANTON, 82), fill=(255, 255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=(110, 34, 20))
d.text((530, 1598), "MI NOMBRE!", font=A.font(A.F_ANTON, 82), fill=(255, 224, 120, 255), anchor="mm", stroke_width=3, stroke_fill=(110, 34, 20))
D.spr(c, A.chispa(1), 200, 1440, .55, 4)
SC = .82; c2 = c.resize((int(W * SC), int(H * SC)), Image.LANCZOS); bg.alpha_composite(c2, ((W - c2.width) // 2, (H - c2.height) // 2)); bg.convert("RGB").save(os.path.join(D.HERE, "portada_dia1.jpg"), quality=93); print("portada ok")
