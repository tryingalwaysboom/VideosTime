import os, sys, math, random; sys.argv = [sys.argv[0]]
import render_d1 as D, art as A
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920
bg = A.patio_blur(False).copy(); bg.alpha_composite(Image.new("RGBA", (W, H), (255, 190, 110, 70)))
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((60, 380, 1020, 1380), fill=(255, 232, 170, 130)); bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(100)))
vg = Image.new("L", (W, H), 0); ImageDraw.Draw(vg).ellipse((-200, -150, W + 200, H + 150), fill=255); vg = vg.filter(ImageFilter.GaussianBlur(160))
dark = Image.new("RGBA", (W, H), (60, 24, 16, 150)); dark.putalpha(vg.point(lambda v: 150 - int(v * 150 / 255))); bg.alpha_composite(dark)
c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
board = D.pizarra(2.0, 0.0, slide=3.5).crop((40, 326, 1040, 1236)); D.spr(c, board, 540, 585, 1.0, -5)
# cuerda con pinzas arriba, de la que cuelga una cartulina vacía (la letra que se cayó)
D.beto(c, 3.0, 540, 1235, .95, "sad", bob=0)
bx, by = 860, 260
d = ImageDraw.Draw(c); d.ellipse((bx - 150, by - 130, bx + 150, by + 170), fill=(120, 60, 40, 255)); d.ellipse((bx - 136, by - 116, bx + 136, by + 156), fill=A.AMAR + (255,), outline=(255, 246, 226, 255), width=9)
d.text((bx, by + 60), "1", font=A.font(A.F_ANTON, 260), fill=(150, 62, 40, 255), anchor="mm")
d.rounded_rectangle((bx - 96, by - 150, bx + 96, by - 86), 32, fill=(150, 62, 40, 255), outline=(255, 255, 255, 255), width=5); d.text((bx, by - 118), "DÍA", font=A.font(A.F_ANTON, 48), fill=(255, 255, 255, 255), anchor="mm")
d.rounded_rectangle((80, 1500, 1000, 1730), 46, fill=(0, 0, 0, 90)); d.rounded_rectangle((70, 1486, 990, 1716), 46, fill=(176, 62, 40, 255), outline=(255, 255, 255, 255), width=8)
d.text((530, 1558), "¡SE ME CAYÓ", font=A.font(A.F_ANTON, 96), fill=(255, 255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=(110, 34, 20))
d.text((530, 1658), "MI NOMBRE!", font=A.font(A.F_ANTON, 96), fill=(255, 224, 120, 255), anchor="mm", stroke_width=3, stroke_fill=(110, 34, 20))
D.spr(c, A.chispa(0), 880, 1470, .62, -4)
SC = .78; fg = c.resize((int(W * SC), int(H * SC)), Image.LANCZOS); bg.alpha_composite(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
bg.convert("RGB").save(os.path.join(D.HERE, "portada_dia1.jpg"), quality=93); print("portada ok")
