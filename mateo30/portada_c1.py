"""Portada del Día 1 de «La carta de Mateo»: el nombre firmado ABAJO en la hoja en blanco (empezó por el final).
Todo dentro de la zona que TikTok enseña en la cuadrícula del perfil (3:4 central: x 90-990, y 300-1620)."""
import os, math
from PIL import Image, ImageDraw, ImageFilter
import render_d101 as V
W, H = V.W, V.H
c, _ = V.piso(0, V.firma(), brillo=.9, raya=1, pista=False)
V.flecha(c, 540, 660, 1000, 1.0)
c = V.view(c, 540, 900, 1.0)
g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).rectangle((0, 1290, W, H), fill=(14, 20, 56, 245)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(30)))
V.chispas(c, 540, 1000, 1.0, 0, 7, 420, 7)
V.rotulo(c, "DÍA 1", 380, 400, 130, V.ROJO_N, V.CREMA, -4)
m = c.copy(); V.nav(m, "travieso", 810, 400, .46, 0)       # Mateo asomado por encima de la hoja (lo de debajo del borde queda tapado)
c.paste(m.crop((0, 0, W, 498)), (0, 0))
d = ImageDraw.Draw(c); f = V.font(V.F_BAL, 82)
d.text((540, 1430), "Su carta a Santa…", font=f, fill=V.CREMA, anchor="mm", stroke_width=9, stroke_fill=V.OL)
d.text((540, 1540), "¡empezó por el final!", font=V.font(V.F_BAL, 90), fill=V.ORO, anchor="mm", stroke_width=9, stroke_fill=V.OL)
V.motas(c, 2.0, 30)
c.convert("RGB").save(os.path.join(V.HERE, "portada_carta_dia1_9x16.jpg"), quality=93)
# guía de recorte 3:4 para revisar
p = c.convert("RGB").crop((0, 240, 1080, 1680)); p.save("/tmp/portada_c1_grid.jpg", quality=80)
