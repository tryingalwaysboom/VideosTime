"""Portada del Día 1 de «La carta de Mateo»: el dibujo que borra antes de que lo veas. Sin plantilla: cada portada de la serie es distinta."""
import os, math
from PIL import Image, ImageDraw, ImageFilter
import render_d101 as V
W, H = V.W, V.H
c, _ = V.piso(0, (), dibujo=1, borrado=.62); V.goma(c, 0.31, 0)
c = V.view(c, 540, 860, 1.32)
g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).rectangle((0, 1080, W, H), fill=(14, 20, 56, 240)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(40)))
V.nav(c, "susto", 540, 1500, .5, 0)
V.rotulo(c, "DÍA 1", 560, 470, 150, V.ROJO_N, V.CREMA, -4)
d = ImageDraw.Draw(c); f = V.font(V.F_BAL, 88)
d.text((540, 1150), "¿Qué dibujó…", font=f, fill=V.CREMA, anchor="mm", stroke_width=9, stroke_fill=V.OL)
d.text((540, 1252), "y por qué lo borró?", font=f, fill=V.ORO, anchor="mm", stroke_width=9, stroke_fill=V.OL)
V.motas(c, 2.0, 30)
c.convert("RGB").save(os.path.join(V.HERE, "portada_carta_dia1_9x16.jpg"), quality=93)
