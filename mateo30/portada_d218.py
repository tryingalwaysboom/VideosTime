"""Portada Día 8: la posada de noche, papel picado y piñata, papá en la puerta, Mateo con la carta y una estrella dorada; «DÍA 8». Todo en x 90–990, y 300–1620."""
import os
from PIL import Image, ImageDraw
import render_d218 as V
c = V.posada(1.0, 0); V.puerta_luz(c, 120, 520)
V.papa_g(c, 300, 840, .78, 0, None, "feliz", -6)
V.nav(c, "feliz", 740, 880, .66, 0)
V.carta_sost(c, 740, 880, .9, 0, mi="MÍ", yc=1140)
g = Image.new("RGBA", (V.W, V.H), (0, 0, 0, 0)); V.estrella(g, 890, 1268, 40, V.ORO, 12); c.alpha_composite(g)
V.calido(c, .6); V.motas(c, 1.0, 26)
V.rotulo(c, "DÍA 8", 760, 430, 88, V.ROJO_N, V.CREMA, -3)
d = ImageDraw.Draw(c)
for txt, y, sz, col in (("¿QUIÉN PUSO", 1470, 92, V.ORO), ("LA ESTRELLA?", 1585, 100, V.CREMA)):
    d.text((540, y), txt, font=V.font(V.F_BAL, sz), fill=col, anchor="mm", stroke_width=14, stroke_fill=V.OL)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia8.jpg"), quality=93)
