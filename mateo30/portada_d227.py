"""Portada Día 15: la carta grande con «A PAPA» y una papa sonriente al lado; Mateo con el mandil de papá asomado abajo; «DÍA 15» y «¿PAPA O PAPÁ?»."""
import os
import render_d227 as V
T = 0.4
c = V.carta15(T, hl=(*V.HL_ULT[:4], .7)); V.papa_tuber(c, 860, V.SUELO_Y - 230, 1.0, T)
bg = V._mesa().copy(); sm = c.crop((80, 520, 1010, 1340)); sm = sm.resize((int(sm.width * .9), int(sm.height * .9))); bg.alpha_composite(sm, ((V.W - sm.width) // 2, 560)); c = bg
V.rotulo(c, "DÍA 15", 540, 360, 104, V.ROJO_N, V.CREMA, -3)
V.rotulo(c, "¿PAPA O PAPÁ?", 540, 1560, 92, V.ORO, V.OL, 2)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_dia15.jpg"), quality=93)
