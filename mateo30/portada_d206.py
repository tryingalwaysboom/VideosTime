"""Portada del Día 2 (cuenta nueva), mismo estilo cartel que la del Día 1: fondo de noche con luces desenfocadas, Mateo en el centro
(en su silla del carro, con la nariz morada) sosteniendo la carta con «NADA», etiqueta «DÍA 2» y título grande en dos líneas.
Mismas posiciones que el Día 1 (zona 3:4: x 90–990, y 300–1620)."""
import os, random
from PIL import Image, ImageDraw, ImageFilter
import render_d206 as V
W, H = V.W, V.H
c = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(c)
for y in range(H): k = y / H; d.line((0, y, W, y), fill=(int(20 + 22 * k), int(14 + 12 * k), int(52 + 26 * k)))
r = random.Random(12)
for i in range(60):                                                   # luces de la ciudad desenfocadas (por la ventana del carro)
    x, y, rr = r.randint(0, W), r.randint(0, H), r.randint(14, 44); col = r.choice((V.ORO, (255, 90, 80), (110, 220, 140), (190, 140, 255)))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((x - rr, y - rr, x + rr, y + rr), fill=col + (110,)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(12)))
g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((120, 560, 960, 1500), fill=(200, 150, 255, 120)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
# la silla del carro detrás de Mateo (respaldo gris y su silla azul)
s = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(s)
ds.rounded_rectangle((40, 360, 1040, 2100), 140, fill=V.ASI + (255,)); ds.rounded_rectangle((40, 360, 1040, 2100), 140, outline=V.ASI_L + (255,), width=8)
for x in (230, 850): ds.line((x, 440, x, 1920), fill=V.ASI_D + (255,), width=10)
ds.rounded_rectangle((250, 400, 830, 2100), 150, fill=(36, 92, 150, 255)); ds.rounded_rectangle((285, 430, 795, 2100), 130, fill=(46, 112, 176, 255))
for i in range(18): V.estrella(s, r.randint(200, 880), r.randint(700, 1550), r.randint(12, 20), (230, 196, 110), r.uniform(0, 1))
c.alpha_composite(s)
V.nav(c, "feliz", 540, 760, 1.0, 0); V.nariz_mor(c, 540, 760, 1.0)
V.calido(c, 1.0)
# la carta con «NADA» (los trazos reales del vídeo), sostenida delante
p, _ = V.regazo(9.0, 1, 1, 1, a2=(1, 1)); car = p.crop((V.CX0 - 10, V.CY0 - 10, V.CX1 + 10, V.CY0 + 420))
gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((220, 950, 860, 1350), fill=(255, 220, 140, 120)); c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(60)))
V.paste_rot(c, car, 540, 1150, .7, -4)
V.motas(c, 1.0, 30)
for x, y, rr in ((230, 1020, 30), (860, 1080, 26), (810, 920, 20)): V.estrella(c, x, y, rr, V.ORO, .2)
d = ImageDraw.Draw(c)
V.rotulo(c, "DÍA 2", 300, 430, 88, V.ROJO_N, V.CREMA, -3)
f = V.font(V.F_BAL, 124)
for txt, y, col in (("¿«NADA»…", 1390, V.ORO), ("A SANTA?", 1510, V.CREMA)):
    d.text((540, y), txt, font=f, fill=col, anchor="mm", stroke_width=14, stroke_fill=V.OL)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia2.jpg"), quality=93)
