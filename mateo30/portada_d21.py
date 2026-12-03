"""Portada del Día 21 (FINAL): distinta a las demás — fondo dorado con confeti, cinta «CAPÍTULO FINAL»,
Mateo y Bruno juntos bajo los dos nombres. Todo dentro de la zona 3:4 (x 90-990, y 300-1620)."""
import os, random, math
from portada_d2 import *
import render_d21 as V21
ORO = (247, 190, 60); ORO_O = (214, 140, 30); VINO = (150, 36, 52)
c = Image.new("RGBA", (W, H), ORO + (255,)); d = ImageDraw.Draw(c)
# rayos desde el centro
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); cx, cy = 540, 880
for i in range(0, 24, 2):
    a0, a1 = 2 * math.pi * i / 24, 2 * math.pi * (i + 1) / 24
    dl.polygon([(cx, cy), (cx + 2400 * math.cos(a0), cy + 2400 * math.sin(a0)), (cx + 2400 * math.cos(a1), cy + 2400 * math.sin(a1))], fill=(255, 226, 130, 150))
c.alpha_composite(lay)
# confeti
rnd = random.Random(21); COLS = [(226, 72, 59), (52, 110, 200), (40, 150, 140), (126, 87, 194), (255, 255, 255), (214, 72, 140)]
for _ in range(120):
    x, y = rnd.randint(40, 1040), rnd.randint(40, 1880); w, h = rnd.randint(16, 30), rnd.randint(34, 60)
    if (60 < x < 1000 and 470 < y < 1330) or 280 < y < 480: continue
    t = Image.new("RGBA", (w, h), rnd.choice(COLS) + (255,)).rotate(rnd.randint(0, 180), expand=True, resample=Image.BICUBIC); c.alpha_composite(t, (x, y))
d = ImageDraw.Draw(c)
# cinta CAPÍTULO FINAL
d.polygon([(100, 330), (60, 400), (100, 470), (170, 470), (170, 330)], fill=(110, 24, 38)); d.polygon([(980, 330), (1020, 400), (980, 470), (910, 470), (910, 330)], fill=(110, 24, 38))
d.rounded_rectangle((130, 310, 950, 450), 18, fill=VINO, outline=OL, width=8)
d.text((540, 378), "CAPÍTULO FINAL", font=font(F_BAL, 92), fill=CREMA, anchor="mm", stroke_width=6, stroke_fill=OL)
d.text((540, 535), "DÍA 21", font=font(F_ANTON, 120), fill=CREMA, anchor="mm", stroke_width=10, stroke_fill=OL)
# los dos nombres, uno junto al otro
V21.paste_rot(c, V21._tarj_mini("MATEO"), 320, 720, .52, -5); V21.paste_rot(c, V21._tarj_mini("BRUNO"), 760, 720, .52, 4)
# Mateo y Bruno juntos
V21.bruno21(c, "rie", 745, 1040, .62, 0); mateo(c, "feliz", 330, 1085, .72, 0, blink=False)
d = ImageDraw.Draw(c); d.rectangle((0, 1330, W, H), fill=VINO); d.line((0, 1330, W, 1330), fill=OL, width=9)
d.text((540, 1420), "Le enseñó a escribir", font=font(F_BAL, 88), fill=CREMA, anchor="mm", stroke_width=7, stroke_fill=OL)
d.text((540, 1535), "¡al que se burlaba de él!", font=font(F_BAL, 84), fill=AMA, anchor="mm", stroke_width=8, stroke_fill=OL)
c.convert("RGB").save(os.path.join(HERE, "portada_mateo_dia21_9x16.jpg"), quality=93)
