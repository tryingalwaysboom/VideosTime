import render_nina2 as V
from PIL import Image, ImageDraw
c = V.madera(0, (70, 40, 34)); V.tinte(c, (20, 4, 10), 80)
for i, (x, y, r) in enumerate(((330, 900, -14), (750, 900, 12), (540, 960, -2))):
    V.nota_no(c, x, y, 470, 340, r, i + 2, 1.0, 64)
d = ImageDraw.Draw(c)
d.rounded_rectangle((250, 400, 830, 560), 40, fill=V.ROJO, outline=V.WHITE, width=8)
V.text(d, (540, 482), "PARTE 2", 130, V.WHITE, stroke=0)
V.text(d, (540, 1330), "20 NOTAS.", 118, V.WHITE, stroke=10)
V.text(d, (540, 1490), "20 “NO”.", 128, V.YEL, stroke=10)
c.convert("RGB").save("portada_la_nina_que_escribia_P2.jpg", quality=92)
