"""Portada Día 21 · final (EP 240): Mateo con la tarjetita «papa» y la silla vacía detrás; todo dentro de la zona central."""
import os
import render_d240 as V
T = 0.4
c = V.comedor(T, 12, sin_tarjeta=True, luz_silla=.7); lay = V.Image.new("RGBA", (V.W, V.H), (0, 0, 0, 0)); V.nav(lay, "timido", 400, 760, .78, T); V.ImageDraw.Draw(lay).rectangle((0, 1300, V.W, V.H), fill=(0, 0, 0, 0)); c.alpha_composite(lay)
V.tarjeta(c, 650, 1150, 520, T, rot=5, hl=3)
V.rotulo(c, "DÍA 21 · FINAL", 540, 480, 96, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¿LLEGA PAPÁ?", 540, 1410, 84, V.ORO, V.OL, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia21_final.jpg"), quality=93)
