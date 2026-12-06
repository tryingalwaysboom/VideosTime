"""Portada del Día 3 (episodio 208), estilo cartel del Día 1/2: el baño con vapor y espuma, Mateo con barba de espuma
sosteniendo la carta con «NADA P» (trazos reales del vídeo), la abuela asomándose sorprendida, etiqueta «DÍA 3» y título en dos líneas.
Todo dentro de la zona 3:4 (x 90–990, y 300–1620)."""
import os
from PIL import Image, ImageDraw, ImageFilter
import render_d208 as V
W, H = V.W, V.H
c = V._pared3(18).copy(); V.oscuro(c, .28)
g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((140, 520, 980, 1480), fill=(255, 220, 160, 130)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
V.abuela(c, "sorpresa", 250, 640, .44, 0)
V.nav(c, "feliz", 640, 720, .95, 0); V.barba(c, 0, 640, 720, .95, 1)
V.calido(c, .8)
p = V.hoja3(1.0, (1, 1)); car = p.crop((V.CX0 - 10, V.CY0 - 10, V.CX1 + 10, V.CY0 + 380))
gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((200, 960, 880, 1340), fill=(255, 220, 140, 140)); c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(60)))
V.paste_rot(c, car, 560, 1140, .72, -4)
V.espuma(c, 0, (60, 1240, 1020, 1330), 26, 909, 24, 54)
V.motas(c, 1.0, 26)
V.rotulo(c, "DÍA 3", 300, 430, 88, V.ROJO_N, V.CREMA, -3)
d = ImageDraw.Draw(c); f = V.font(V.F_BAL, 124)
for txt, y, col in (("«NADA P…»", 1400, V.ORO), ("¿QUÉ PIDE?", 1520, V.CREMA)):
    d.text((540, y), txt, font=f, fill=col, anchor="mm", stroke_width=14, stroke_fill=V.OL)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia3.jpg"), quality=93)
