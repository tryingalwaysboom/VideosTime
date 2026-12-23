"""Portada Día 20 v2 (EP 239): Mateo con el letrero «dienvenibo»; todo dentro de la zona central."""
import os
import render_d239 as V
T = 0.4
c = V.entrada(T, 12); lay = V.Image.new("RGBA", (V.W, V.H), (0, 0, 0, 0)); V.nav(lay, "susto", 540, 800, .8, T); V.ImageDraw.Draw(lay).rectangle((0, 1340, V.W, V.H), fill=(0, 0, 0, 0)); c.alpha_composite(lay)
V.banner(c, T, V.MAL, 150, 1090, 70, 8, 26, hl={0: 1, 8: 1}, luz=.8)
V.rotulo(c, "DÍA 20", 540, 480, 112, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¿QUÉ LE ESCRIBIÓ?", 540, 1410, 64, V.ORO, V.OL, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia20_bienvenido.jpg"), quality=93)
