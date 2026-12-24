"""Portada Día 21 · final (EP 240): Mateo con su carta «Nada para mí. Trae a papá.» y la silla de papá vacía detrás; todo dentro de la zona central."""
import os
import render_d240 as V
T = 0.4
c = V.comedor(T, 12, sin_tarjeta=True, luz_silla=.9); V.oscuro(c, .12)
lay = V.Image.new("RGBA", (V.W, V.H), (0, 0, 0, 0)); V.nav(lay, "timido", 360, 770, .8, T); V.ImageDraw.Draw(lay).rectangle((0, 1320, V.W, V.H), fill=(0, 0, 0, 0)); c.alpha_composite(lay)
V.carta(c, 740, 1020, .5, 0, rot=7, hl=2)
V.rotulo(c, "FINAL · DÍA 21", 540, 470, 96, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¿SANTA LEYÓ SU CARTA?", 540, 1410, 66, V.ORO, V.OL, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia21_final.jpg"), quality=93)
