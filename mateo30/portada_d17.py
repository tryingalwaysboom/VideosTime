"""Portada del Día 17: su nombre roto en cuatro pedazos."""
import os, random
from portada_d2 import *
def rota_p(c):
    cx, cy = 742, 640; OLc = (29, 22, 48, 255); VD = (63, 174, 74, 255)
    for dx, dy, rot, pts in ((-120, 10, 12, [[(-70, 110), (-68, -110), (0, 10), (68, -110), (70, 110)]]), (40, -90, -8, [[(-64, 110), (0, -110), (64, 110)], [(-36, 30), (36, 30)]]),
                             (150, 60, 16, [[(-70, -108), (70, -108)], [(0, -108), (0, 110)]]), (-10, 150, -14, [[(-56, -110), (-56, 110)], [(-56, -110), (60, -110)], [(-56, 0), (48, 0)], [(-56, 110), (60, 110)]])):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x, y = cx + dx, cy + dy
        d.polygon([(x - 112, y - 146), (x + 104, y - 152), (x + 116, y + 140), (x - 104, y + 150)], fill=(252, 251, 246, 255), outline=OLc); d.line([(x - 112, y - 146), (x + 104, y - 152), (x + 116, y + 140), (x - 104, y + 150), (x - 112, y - 146)], fill=OLc, width=8)
        for st in pts:
            q = [(x + a_, y + b_) for a_, b_ in st]; d.line(q, fill=VD, width=24, joint="curve")
            for p_ in q: d.ellipse((p_[0] - 12, p_[1] - 12, p_[0] + 12, p_[1] + 12), fill=VD)
        c.alpha_composite(lay.rotate(rot, center=(x, y), resample=Image.BICUBIC))
base(17, rota_p, "enojado", "Se burlaron de él…", "¡y rompió sus hojas!").convert("RGB").save(os.path.join(HERE, "portada_mateo_dia17_9x16.jpg"), quality=93)
