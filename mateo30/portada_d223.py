"""Portada Día 12: la azotea con la ropa tendida; Mateo con la sábana de capa y Tomás brincando con su dibujo del perrito; «DÍA 12» y «¿UN PERRITO?»."""
import os
import render_d223 as V
from PIL import ImageDraw
T = 0.45
c = V.azotea(T, 3); V.tendedero(c, T, 560, 1.4, skip=("sab",))
V.capa(c, 360, 900, .8, T, 1, 1.4); V.nav(c, "travieso", 360, 900, .8, T)
V.tomas(c, "feliz", 740, 820, .8, T)
g = V.Image.new("RGBA", (V.W, V.H), (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle((590, 1120, 900, 1370), 16, fill=V.CREMA, outline=V.OL, width=7); V.perrito(g, 745, 1235, .44, T); c.alpha_composite(g.rotate(-8, center=(745, 1245)))
c = V.view(c, 540, 1000, 1.04)
V.rotulo(c, "DÍA 12", 540, 360, 104, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¿UN PERRITO?", 540, 1560, 92, V.ORO, V.OL, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia12.jpg"), quality=93)
