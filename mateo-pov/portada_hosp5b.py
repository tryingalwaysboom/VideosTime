"""Portada de suspense P5: sin revelar el nombre (cartel con ???)."""
import sys, math
sys.argv = ["x", "info"]
import render_hosp5 as V
from PIL import Image, ImageDraw, ImageFilter
W, H = V.W, V.H
c = V.pasillo(0, 1.3, .5).filter(ImageFilter.GaussianBlur(6))
c.alpha_composite(Image.new("RGBA", (W, H), (8, 10, 40, 165)))
gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((140, 520, 940, 1250), fill=(255, 220, 140, 120))
c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(60)))
V.nino(c, "timido", 540, 1030, .82, 0)
V.cartel(c, 540, 700, 92, letras="??????")
d = ImageDraw.Draw(c)
for k in range(3):   # signos de interrogación flotando
    x, y, s = (210, 560, 90), (880, 520, 110), (860, 900, 70)
d.text((180, 560), "?", font=V.font(V.F_BAL, 120), fill=(255, 220, 110), anchor="mm")
d.text((900, 540), "?", font=V.font(V.F_BAL, 140), fill=(255, 220, 110), anchor="mm")
d.rounded_rectangle((300, 300, 780, 420), 30, fill=V.ROJO, outline=V.WHITE, width=8)
d.text((540, 362), "PARTE 5", font=V.font(V.F_BAL, 88), fill=V.WHITE, anchor="mm")
d.rounded_rectangle((110, 1180, 970, 1410), 34, fill=V.WHITE, outline=V.NAVY, width=8)
V.text(d, (540, 1240), "¿QUÉ NOMBRE ELIGIÓ?", 84, V.NAVY)
V.text(d, (540, 1345), "NADIE LO ESPERABA…", 70, V.ROJO)
out = "/mnt/user-data/outputs/La_lista_del_hospital_P5_portada_suspense.jpg"
c.convert("RGB").save(out, quality=92)
c.convert("RGB").crop((0, 240, W, 1680)).resize((270, 360)).save("/tmp/grid5b.jpg")
