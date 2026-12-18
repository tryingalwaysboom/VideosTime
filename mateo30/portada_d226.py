"""Portada Día 14 (rehecho): la plaza al atardecer; Mateo agarrado al globo rojo con la carta colgando, que lo levanta; «DÍA 14» y «¡NO LO SOLTÓ!»."""
import os
import render_d226 as V
T = 0.3
c = V.plaza(T, 3); V.globo(c, 760, 600, 1.0, T, brillo=.5); P = V.hilo(c, (760, 790), (700, 1300), T, 1, 10, 6); V.carta_colgada(c, P[4][0], P[4][1], .24, T, amp=0)
V.nav(c, "feliz", 440, 1140, .8, T); V.chispas(c, 600, 430, T, T - .5, 6, 260)
c = V.view(c, 540, 1000, 1.04)
V.rotulo(c, "DÍA 14", 540, 360, 104, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¡NO LO SOLTÓ!", 540, 1560, 92, V.ORO, V.OL, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia14_globo.jpg"), quality=93)
