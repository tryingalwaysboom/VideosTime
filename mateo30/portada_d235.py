"""Portada Día 18, tercera versión (EP 235): la ventana empañada por fuera con TEESPERO pegado y Mateo asomado; «DÍA 18» y «¿QUÉ LE ESCRIBIÓ?». Centrado y reducido para la cuadrícula."""
import os
import render_d235 as V
T = 0.4
c = V.ventana(T, "fuera", vaho=1, grupos=[(V.PEG, 1, 1.0)], mateo="concentra", ms=.66, nieva=False)
c = V.view(c, 540, 960, 1.0)
V.rotulo(c, "DÍA 18", 540, 230, 132, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¿QUÉ LE ESCRIBIÓ?", 540, 1560, 88, V.ORO, V.OL, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia18_ventana.jpg"), quality=93)
