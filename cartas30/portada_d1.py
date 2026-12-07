import os, sys, math, random; sys.argv = [sys.argv[0]]
import render_d1 as D, art as A, art_c as C
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920   # zona segura 3:4 = y 240..1680; contenido centrado y reducido
bg = C.cocina_blur().copy().convert("RGBA"); bg.alpha_composite(Image.new("RGBA", (W, H), (255, 190, 110, 60)))
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((90, 420, 990, 1320), fill=(255, 226, 160, 150)); bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
rays = Image.new("RGBA", (W, H), (0, 0, 0, 0)); rd = ImageDraw.Draw(rays)
for i in range(18):
    a0 = i * math.pi / 9; a1 = a0 + math.pi / 18; rd.polygon([(540, 860), (540 + 1900 * math.cos(a0), 860 + 1900 * math.sin(a0)), (540 + 1900 * math.cos(a1), 860 + 1900 * math.sin(a1))], fill=(255, 238, 190, 36))
bg.alpha_composite(rays.filter(ImageFilter.GaussianBlur(6)))
c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
# etiqueta DÍA 1 (sobre)
tag = Image.new("RGBA", (500, 230), (0, 0, 0, 0)); td = ImageDraw.Draw(tag)
td.rounded_rectangle((18, 26, 478, 214), 30, fill=(0, 0, 0, 80)); td.rounded_rectangle((10, 12, 470, 200), 30, fill=(255, 248, 228, 255), outline=(214, 176, 130, 255), width=8)
td.polygon([(18, 20), (240, 118), (462, 20)], fill=(240, 226, 196, 255)); td.line([(18, 20), (240, 118), (462, 20)], fill=(214, 176, 130, 255), width=5)
td.text((240, 142), "DÍA 1", font=A.font(A.F_ANTON, 118), fill=(176, 62, 52, 255), anchor="mm")
c.alpha_composite(tag, (540 - 250, 290))
# hoja con la P al revés tachada
hj = C.hoja().copy(); hl = Image.new("RGBA", hj.size, (0, 0, 0, 0)); hd = ImageDraw.Draw(hl)
C.letra_p(hd, 560, 190, 640, flip=True, w=26); C.trazo(hd, [(180, 170), (520, 860)], 1.0, 26, (214, 60, 66, 255)); C.trazo(hd, [(520, 170), (180, 860)], 1.0, 26, (214, 60, 66, 255)); hj.alpha_composite(hl)
D.spr(c, hj, 540, 830, .5, -4)
for sd, x, y, rot in ((1, 230, 700, 10), (2, 860, 760, -20), (3, 850, 1000, 25)): D.spr(c, C.bola_papel(sd), x, y, .7, rot)
_s = .5; _b = C.lucia("sad", 0).crop((0, 0, 800, 720)); D.spr(c, _b, 540, 1284, _s)
d.rounded_rectangle((110, 1496, 970, 1666), 46, fill=(0, 0, 0, 90)); d.rounded_rectangle((100, 1486, 960, 1656), 46, fill=(176, 62, 40, 255), outline=(255, 255, 255, 255), width=8)
d.text((530, 1536), "SU PAPÁ LLEVA", font=A.font(A.F_ANTON, 70), fill=(255, 255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=(110, 34, 20))
d.text((530, 1614), "9 DÍAS SIN LLAMAR", font=A.font(A.F_ANTON, 70), fill=(255, 224, 120, 255), anchor="mm", stroke_width=3, stroke_fill=(110, 34, 20))
SC = .82; c2 = c.resize((int(W * SC), int(H * SC)), Image.LANCZOS); bg.alpha_composite(c2, ((W - c2.width) // 2, (H - c2.height) // 2)); bg.convert("RGB").save(os.path.join(D.HERE, "portada_dia1.jpg"), quality=93); print("portada ok")
