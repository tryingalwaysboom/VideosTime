import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0]]
import render_dn16 as D
from PIL import Image, ImageDraw
c = D.blurred("dayb", D.bg_day, 16); D.glow(c, 540, 760, 520, (255, 226, 170), 100)
D.mat(c, 0.3, "N1_hook", "travieso", 540, 640, .46)
im = D.dresser_img(); tmp = Image.new("RGBA", (D.W, D.H), (0, 0, 0, 0)); D.draw_dresser(tmp, 540, 1030, .55); c.alpha_composite(tmp)
d = ImageDraw.Draw(c)
for i, (t, y) in enumerate([("EL SOBRE", 330), ("DE LA ABUELA", 440)]):
    f = D.font(D.F_POP, 104 if i == 0 else 92); d.text((540, y), t, font=f, fill=(255, 255, 255), anchor="mm", stroke_width=14, stroke_fill=(46, 30, 62))
D.pill(c, 540, 1420, "PARTE 1", (214, 72, 74), 70, 0)
c.convert("RGB").save(os.path.join(HERE, "portada_sobre_abuela.jpg"), quality=92); print("ok")
