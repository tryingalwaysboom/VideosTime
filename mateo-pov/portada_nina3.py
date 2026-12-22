import render_nina3 as V
from PIL import Image, ImageDraw
c = Image.new("RGBA", (V.W, V.H), (24, 20, 36, 255))
V.pagina_corazon(c, 540, 900, 760, 520, -3, ["Yo no fui,", "mamá."], 1.0, 130, True)
V.rotulador(c, 560, 1230, 1.0, -14, False)
d = ImageDraw.Draw(c)
d.rounded_rectangle((250, 380, 830, 540), 40, fill=(232, 70, 110), outline=V.WHITE, width=8)
V.text(d, (540, 462), "PARTE 3", 130, V.WHITE, stroke=0)
V.text(d, (540, 1420), "LA CULPAN", 120, V.WHITE, stroke=10)
V.text(d, (540, 1560), "A ELLA", 140, V.YEL, stroke=10)
c.convert("RGB").save("portada_la_nina_que_escribia_P3.jpg", quality=92)
