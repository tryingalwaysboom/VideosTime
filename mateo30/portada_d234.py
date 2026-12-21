"""Portada Día 18 rehecho (EP 234): Mateo travieso detrás de la lonchera de papá con la servilleta asomando; «DÍA 18» y «¿QUÉ ESCONDIÓ?». Centrado y reducido para la cuadrícula."""
import os
import render_d234 as V
T = 0.4
c = V.cocN(T, 9); V.nav(c, "travieso", 540, 700, .95, T); V.mesa_frente(c, 1400); V.lonch(c, 540, 1270, .8, ab=.25, serv=.95, amax=40)
V.rotulo(c, "DÍA 18", 540, 300, 132, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¿QUÉ ESCONDIÓ?", 540, 1540, 92, V.ORO, V.OL, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia18_servilleta.jpg"), quality=93)
