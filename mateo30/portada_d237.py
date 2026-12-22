"""Portada Día 19 (EP 237): la etiqueta con «DE MA» que no cabe, Mateo y «DÍA 19» / «¿POR QUÉ NO LE CABE?». Centrado y reducido para la cuadrícula."""
import os
import render_d237 as V
T = 0.4
c = V.sala19(T, 12); V.nav(c, "susto", 540, 800, 1.3, T)
V.paste_rot(c, V._mini_etq("A"), 540, 1330, .7, -4)
V.rotulo(c, "DÍA 19", 540, 215, 124, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¿POR QUÉ NO LE CABE?", 540, 1600, 76, V.ORO, V.OL, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia19_de_mateo.jpg"), quality=93)
