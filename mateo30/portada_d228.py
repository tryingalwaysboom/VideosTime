"""Portada Día 16: la carta «NADA PARA MÍ. TRAE A PAPÁ.» con la nota «¿VIENES?» encima, en marcador verde; «DÍA 16» y «¿VIENE PAPÁ?»."""
import os
import render_d228 as V
T = 0.4
c = V.mesa16(T, arruga=1, v_mal=0, v_ok=1, qa=1, qc=1)
c = V.view(c, 540, 900, 1.0)
V.rotulo(c, "DÍA 16", 540, 300, 104, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¿PAPÁ VIENE O NO?", 540, 1500, 88, V.ORO, V.OL, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia16.jpg"), quality=93)
