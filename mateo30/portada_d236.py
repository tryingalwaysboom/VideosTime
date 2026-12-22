"""Portada Día 18: el calendario del jefe con el «24» y el 4 al revés; «DÍA 18» y «¿QUÉ ESTÁ MAL?»."""
import os
import render_d236 as V
T = 0.4
c = V.despacho(T, 14); x0, y0, x1, y1 = V.CAL
cal = V.cal_vista(T, dos=1, mal=1, hl_mal=1).crop((x0 - 30, y0 - 40, x1 + 40, y1 + 40)); cal = cal.resize((int(cal.width * .85), int(cal.height * .85)))
c.alpha_composite(cal, ((V.W - cal.width) // 2, 1010 - cal.height // 2))
V.rotulo(c, "DÍA 18", 540, 470, 104, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¿QUÉ ESTÁ MAL?", 540, 1530, 92, V.ORO, V.OL, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia18.jpg"), quality=93)
