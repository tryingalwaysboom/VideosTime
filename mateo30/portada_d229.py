"""Portada Día 16 (rehecho): la nota azul «VIENES» sin signos y los deditos de Mateo tapándolos, la carta detrás; «DÍA 16» y «¿POR QUÉ SIN SIGNOS?»."""
import os
import render_d229 as V
T = 0.4
c = V.nota_vista(T, lap_a=1, lap_c=1, dedos=1)
V.rotulo(c, "DÍA 16", 540, 1460, 104, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¿POR QUÉ SIN SIGNOS?", 540, 1610, 80, V.AZ_M, V.CREMA, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia16_signos.jpg"), quality=93)
