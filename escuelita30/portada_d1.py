import os, sys, math, random; sys.argv = [sys.argv[0]]
import render_d1 as D, art as A
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920
bg = A.patio_blur(False).copy(); bg.alpha_composite(Image.new("RGBA", (W, H), (255, 200, 120, 60)))
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((90, 480, 990, 1380), fill=(255, 230, 160, 110)); bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
board = D.pizarra(2.0, 0.0, slide=3.0).crop((40, 326, 1040, 1236)); sh = Image.new("RGBA", board.size, (0, 0, 0, 0))
D.spr(c, board, 540, 690, .92, -4)
D.beto(c, 3.0, 540, 1190, .98, "sad", bob=0)
# insignia del día
bx, by = 830, 230
d.ellipse((bx - 140, by - 120, bx + 140, by + 160), fill=(120, 60, 40, 255)); d.ellipse((bx - 128, by - 108, bx + 128, by + 148), fill=A.AMAR + (255,), outline=(255, 246, 226, 255), width=8)
d.text((bx, by + 56), "1", font=A.font(A.F_ANTON, 240), fill=(150, 62, 40, 255), anchor="mm")
d.rounded_rectangle((bx - 90, by - 140, bx + 90, by - 80), 30, fill=(150, 62, 40, 255), outline=(255, 255, 255, 255), width=5); d.text((bx, by - 110), "DÍA", font=A.font(A.F_ANTON, 44), fill=(255, 255, 255, 255), anchor="mm")
d.rounded_rectangle((100, 1470, 980, 1690), 44, fill=(176, 62, 40, 255), outline=(255, 255, 255, 255), width=7)
d.text((540, 1540), "SE ME CAYÓ", font=A.font(A.F_ANTON, 80), fill=(255, 255, 255, 255), anchor="mm"); d.text((540, 1630), "MI NOMBRE", font=A.font(A.F_ANTON, 80), fill=(255, 224, 120, 255), anchor="mm")
SC = .78; fg = c.resize((int(W * SC), int(H * SC)), Image.LANCZOS); bg.alpha_composite(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
bg.convert("RGB").save(os.path.join(D.HERE, "portada_dia1.jpg"), quality=92); print("portada ok")
