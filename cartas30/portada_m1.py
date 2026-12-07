import os, sys, math; sys.argv = [sys.argv[0]]
import art as A, art_c as C, art_m1 as M
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920
bg = M.cuarto_blur().copy().convert("RGBA"); bg.alpha_composite(Image.new("RGBA", (W, H), (60, 20, 70, 70)))
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((90, 520, 990, 1420), fill=(255, 214, 150, 140)); bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
def spr(im, cx, cy, s=1.0, rot=0):
    if s != 1: im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
# titular
d.rounded_rectangle((70, 300, 1010, 560), 40, fill=(0, 0, 0, 90)); d.rounded_rectangle((60, 290, 1000, 550), 40, fill=(46, 22, 54, 245), outline=(255, 214, 120, 255), width=8)
d.text((530, 378), "SU ABUELA YA NO ESTÁ…", font=A.font(A.F_ANTON, 88), fill=(255, 255, 255, 255), anchor="mm")
d.text((530, 482), "y él le escribe una carta", font=A.font(A.F_AND, 56), fill=(255, 214, 120, 255), anchor="mm")
spr(M.abuela_foto().resize((330, 406)), 810, 900, 1.0, 6)
spr(M.emi("cry", 0), 320, 900, .6, -4)
spr(M.sobre_cielo(), 540, 1400, .66, -4)
SC = .82; c2 = c.resize((int(W * SC), int(H * SC)), Image.LANCZOS); bg.alpha_composite(c2, ((W - c2.width) // 2, (H - c2.height) // 2)); bg.convert("RGB").save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "portada_carta_al_cielo.jpg"), quality=93); print("ok")
