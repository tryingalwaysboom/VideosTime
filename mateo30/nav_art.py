"""Mateo de Navidad: mismas caras, suéter rojo tejido con greca blanca y verde en vez de la bata azul con etiqueta.
Genera layers/nav_<expresión>.png a partir de layers/mateo_<expresión>.png (misma medida y misma cabeza)."""
import os, glob, math
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); LAY = os.path.join(HERE, "layers")
ROJO = (204, 44, 52); VERDE = (36, 122, 84); CREMA = (255, 250, 238); OL = (29, 22, 48)
def navidad(src):
    im = Image.open(src).convert("RGBA"); a = np.array(im).astype(np.int32); r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    azul = (b > r + 25) & (b > g + 8) & (al > 0)
    k = (b / 208.0)                                           # conserva el sombreado de la bata
    a[..., 0] = np.where(azul, np.clip(ROJO[0] * k, 0, 255), r); a[..., 1] = np.where(azul, np.clip(ROJO[1] * k, 0, 255), g); a[..., 2] = np.where(azul, np.clip(ROJO[2] * k, 0, 255), b)
    out = Image.fromarray(a.astype(np.uint8), "RGBA"); cuerpo = Image.fromarray((azul * 255).astype(np.uint8), "L")
    d = ImageDraw.Draw(cuerpo); d.rectangle((500, 1730, 1100, 2100), fill=255)        # la etiqueta también pasa a ser suéter
    for cy in (2300, 2660, 3020, 3380): d.rectangle((720, cy - 80, 880, cy + 80), fill=255)   # y los botones
    cuerpo = Image.composite(cuerpo, Image.new("L", im.size, 0), im.getchannel("A"))
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((0, 1700, 1600, 2130), fill=ROJO + (255,))
    d.rectangle((0, 1760, 1600, 2070), fill=CREMA + (255,)); d.rectangle((0, 1776, 1600, 1800), fill=VERDE + (255,)); d.rectangle((0, 2030, 1600, 2054), fill=VERDE + (255,))
    for i, x in enumerate(range(160, 1500, 130)):               # greca: rombos rojos y puntos verdes
        y = 1915; d.polygon([(x, y - 62), (x + 46, y), (x, y + 62), (x - 46, y)], fill=ROJO + (255,)); d.ellipse((x + 53, y - 12, x + 77, y + 12), fill=VERDE + (255,))
    d.rectangle((700, 2200, 900, 3800), fill=ROJO + (255,))
    # la greca solo dentro de la banda del pecho y de los botones
    banda = Image.new("L", im.size, 0); db = ImageDraw.Draw(banda); db.rectangle((0, 1700, 1600, 2130), fill=255)
    for cy in (2300, 2660, 3020, 3380): db.rectangle((720, cy - 80, 880, cy + 80), fill=255)
    oscuro = (r + g + b < 210) & (al > 0)                                  # los contornos de los brazos se conservan
    fz = np.zeros(al.shape, bool); fz[1730:2100, 500:1100] = True
    for cy in (2300, 2660, 3020, 3380): fz[cy - 80:cy + 80, 720:880] = True
    mm = (np.array(cuerpo) > 0) & (np.array(banda) > 0) & (fz | ~oscuro)
    out.paste(lay, (0, 0), Image.fromarray((mm * 255).astype(np.uint8), "L"))
    o = np.array(out).astype(np.float32); kk = np.clip(np.where(azul & ~fz, k, 1.0), .6, 1.0)[..., None]
    o[..., :3] = np.where(mm[..., None], o[..., :3] * kk, o[..., :3]); out = Image.fromarray(o.astype(np.uint8), "RGBA")
    return out
if __name__ == "__main__":
    for f in sorted(glob.glob(os.path.join(LAY, "mateo_*.png"))):
        navidad(f).save(f.replace("mateo_", "nav_"))
    S = Image.new("RGB", (1200, 800), (30, 40, 80))
    for i, k in enumerate(("feliz", "timido", "enojado")):
        t = Image.open(os.path.join(LAY, f"nav_{k}.png")).crop((200, 300, 1400, 2700)).resize((400, 800)); S.paste(t, (i * 400, 0), t)
    S.save("/tmp/nav.jpg", quality=88)
