"""Portada Día 19 (EP 237): todo dentro de la zona central (la cuadrícula de TikTok recorta arriba, abajo y a los lados)."""
import os
import render_d237 as V
T = 0.4
c = V.sala19(T, 12); V.nav(c, "susto", 540, 830, .82, T)
V.paste_rot(c, V._mini_etq("A"), 540, 1190, .56, -4)
V.caja(c, 540, 1760, .95, T=T)
V.rotulo(c, "DÍA 19", 540, 480, 112, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¿POR QUÉ NO LE CABE?", 540, 1420, 60, V.ORO, V.OL, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia19_de_mateo.jpg"), quality=93)
