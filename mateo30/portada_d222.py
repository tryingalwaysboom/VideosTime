"""Portada Día 11: el correo, Mateo de puntillas ante el mostrador altísimo con su sobre; «DÍA 11» y «¿DÓNDE VIVE SANTA?»."""
import os
import render_d222 as V
from PIL import ImageDraw
c = V.correo(0.3); ImageDraw.Draw(c).rectangle((280, 150, 800, 310), fill=V.PARED); V.cartero_cara(c, 540, 610, .55, 0.3, "serio")
from PIL import ImageDraw
d = ImageDraw.Draw(c); d.rectangle((0, 740, V.W, 790), fill=V.MOST_L, outline=V.OL, width=8)
V.nav(c, "susto", 520, 1060, .9, 0.3)
g = V.Image.new("RGBA", (V.W, V.H), (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle((660, 680, 860, 810), 14, fill=(246, 236, 212), outline=V.OL, width=6); c.alpha_composite(g.rotate(12, center=(760, 745)))
c = V.view(c, 540, 960, 1.04)
V.rotulo(c, "DÍA 11", 540, 340, 100, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¿DÓNDE VIVE SANTA?", 540, 1540, 84, V.ORO, V.OL, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia11.jpg"), quality=93)
