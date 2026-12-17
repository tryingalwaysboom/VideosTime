"""Portada Día 13: el comedor de la abuela; ella lee la carta con la lupa y Mateo, con la nariz de plastilina dorada, enseña su P; «DÍA 13» y «¿TRAE A PAN?»."""
import os
import render_d224 as V
T = 0.4
c = V.comedor(T, 3); V.abuela(c, "sorpresa", 330, 820, .85, T); V.carta_mesa(c, 360, 1220, .38, 6); V.lupa(c, 400, 1160, .75)
V.nav(c, "feliz", 760, 860, .85, T); V.nariz_oro(c, 760, 860, .85, T); V.p_plasti(c, 900, 1260, .75, T)
c = V.view(c, 540, 1000, 1.04)
V.rotulo(c, "DÍA 13", 540, 360, 104, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¿TRAE A PAN?", 540, 1560, 92, V.ORO, V.OL, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia13.jpg"), quality=93)
