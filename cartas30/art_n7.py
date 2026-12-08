"""Arte de «La Ñ de Mateo»: mesa con ventana, sobre y cartas, intentos de la Ñ, sombrerito, Ñ que saluda."""
import os, sys, math, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import art_m2 as M
from art_m2 import cel, circ, svg, sky, raster, OL, W, H
HERE = os.path.dirname(os.path.abspath(__file__))
INK = (38, 70, 170, 255); L = (29, 22, 48, 255); HAT = (226, 72, 74, 255); HATD = (170, 44, 50, 255)
def hand(sz): return ImageFont.truetype(os.path.join(HERE, "..", "mateo-pov", "fonts", "Caveat.ttf"), sz)

def _bgs(s, d=""): return raster(svg(W, H, s, d), 1)
@lru_cache(None)
def mesa():
    d = sky("w", [(0, "#d8ecff"), (1, "#fff3d6")]) + sky("pa", [(0, "#f2dcb4"), (1, "#e6c48e")]) + sky("m", [(0, "#c98f5a"), (1, "#a56d3c")])
    b = '<rect width="1080" height="1920" fill="url(#pa)"/>'
    b += cel('<rect x="560" y="150" width="400" height="520" rx="16"/>', "url(#w)", "#8fb4d8", None, -8, -4, 8)
    b += f'<path d="M760 150 L760 670 M560 410 L960 410" stroke="{OL}" stroke-width="10"/>' + circ(850, 260, 46).replace("<circle", '<circle fill="#fff7c4" opacity=".9"')
    b += cel('<path d="M100 330 L330 330 L330 520 L100 520Z"/>', "#e9f3ff", "#b9cde6", None, -6, -4, 6) + f'<path d="M130 400 Q215 360 300 400 M130 460 Q215 420 300 460" stroke="#7aa0d0" stroke-width="7" fill="none"/>'
    b += cel('<rect x="0" y="1200" width="1080" height="720"/>', "url(#m)", "#7e4a28", "#d9a874", -20, -8, 9)
    for y in (1290, 1410, 1560, 1730): b += f'<path d="M0 {y} L1080 {y}" stroke="#8a5530" stroke-width="5" opacity=".5"/>'
    b += cel('<rect x="130" y="1120" width="120" height="80" rx="14"/>', "#e0524a", "#a8322c", "#f28a80", -6, -4, 6) + f'<path d="M190 1120 L190 1070" stroke="{OL}" stroke-width="10"/>' + circ(190, 1056, 18).replace("<circle", '<circle fill="#ffd36a"')
    return _bgs(b, d)
@lru_cache(None)
def calle():
    d = sky("c", [(0, "#a8d8f5"), (1, "#fdebc8")]) + sky("p", [(0, "#8fcf9a"), (1, "#5aa86e")])
    b = '<rect width="1080" height="1920" fill="url(#c)"/>' + circ(200, 280, 100).replace("<circle", '<circle fill="#fff1b5"')
    for i, (x, y, w) in enumerate(((120, 520, 120), (420, 420, 140), (760, 560, 110))): b += f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="44" fill="#fff" opacity=".85"/>'
    b += '<rect x="0" y="1100" width="1080" height="820" fill="url(#p)"/><path d="M0 1500 Q540 1380 1080 1500 L1080 1920 L0 1920Z" fill="#c9a977"/>'
    b += cel('<rect x="700" y="760" width="60" height="520"/>', "#8a5a34", "#5e3a1e", None, -8, -4, 7)
    b += cel('<rect x="600" y="620" width="260" height="190" rx="40"/>', "#3f7fd0", "#2c5ea6", "#6da4ec", -10, -6, 8) + f'<rect x="640" y="690" width="180" height="22" rx="10" fill="#14284c" stroke="{OL}" stroke-width="5"/>'
    b += '<rect x="660" y="722" width="140" height="60" fill="none"/>'
    return _bgs(b, d)

def hat(sz=200, col=HAT, shade=HATD):
    """Sombrerito: cúpula roja con ala. Punto de apoyo del ala: centro inferior (sz/2, sz*.78)."""
    s = svg(sz, sz, cel(f'<path d="M{sz*.18:.0f} {sz*.72:.0f} Q{sz*.2:.0f} {sz*.18:.0f} {sz*.5:.0f} {sz*.18:.0f} Q{sz*.8:.0f} {sz*.18:.0f} {sz*.82:.0f} {sz*.72:.0f}Z"/>', "#e2484a", "#a8322c", "#f28a80", -6, -4, 6)
              + cel(f'<rect x="{sz*.06:.0f}" y="{sz*.68:.0f}" width="{sz*.88:.0f}" height="{sz*.14:.0f}" rx="{sz*.07:.0f}"/>', "#e2484a", "#a8322c", None, -4, -3, 6) + f'<rect x="{sz*.3:.0f}" y="{sz*.58:.0f}" width="{sz*.4:.0f}" height="{sz*.07:.0f}" rx="6" fill="#ffd36a"/>')
    return raster(s, 1)

def _n_pts(x, y, w, h): return [(x, y + h), (x, y), (x + w, y + h), (x + w, y)]
def papel(w=760, h=720, rot=0):
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(24, 24), (w + 10, 30), (w + 18, h + 14), (30, h + 20)], fill=(255, 251, 236, 255), outline=L)
    for y in range(150, h, 90): d.line((70, y, w - 30, y), fill=(210, 222, 240, 255), width=4)
    return im.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else im
def enie(kind="bien", w=760, h=720, wave=0.0):
    """Hoja con la N y el sombrerito. kind: olas | mosquito | chueco | bien | n (sin sombrero)."""
    im = papel(w, h); d = ImageDraw.Draw(im); x0, y0, nw, nh = 190, 300, 340, 330
    d.line(_n_pts(x0, y0, nw, nh), fill=INK, width=34, joint="curve")
    for p in _n_pts(x0, y0, nw, nh): d.ellipse((p[0] - 17, p[1] - 17, p[0] + 17, p[1] + 17), fill=INK)
    cx = x0 + nw / 2
    if kind == "olas":
        for i in range(3):
            pts = [(x0 + 30 + k * 18, y0 - 60 - i * 46 + 18 * math.sin(k * .9 + i)) for k in range(16)]; d.line(pts, fill=INK, width=14, joint="curve")
    elif kind == "mosquito":
        mx, my = cx, y0 - 90; d.ellipse((mx - 34, my - 22, mx + 34, my + 22), fill=(60, 60, 70, 255), outline=L, width=5)
        d.ellipse((mx - 70, my - 58, mx - 8, my - 6), fill=(200, 225, 250, 200), outline=L, width=4); d.ellipse((mx + 8, my - 58, mx + 70, my - 6), fill=(200, 225, 250, 200), outline=L, width=4)
        for k in (-1, 1): d.line((mx + k * 24, my + 18, mx + k * 40, my + 52), fill=L, width=5)
        d.line((mx + 30, my + 4, mx + 66, my + 14), fill=L, width=5)
    elif kind == "chueco":
        h_ = hat(190).rotate(-28 + 6 * wave, resample=Image.BICUBIC, expand=True); im.alpha_composite(h_, (int(cx - h_.width / 2 - 30), int(y0 - 150)))
    elif kind == "bien":
        h_ = hat(190).rotate(wave, resample=Image.BICUBIC, expand=True); im.alpha_composite(h_, (int(cx - h_.width / 2), int(y0 - 140)))
    return im

def enie_saluda(t, sz=420):
    """Ñ con brazos: el sombrerito se levanta y baja para saludar (t en segundos)."""
    im = Image.new("RGBA", (sz, int(sz * 1.15)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x0, y0, nw, nh = sz * .24, sz * .42, sz * .46, sz * .5
    pts = _n_pts(x0, y0, nw, nh); d.line(pts, fill=INK, width=int(sz * .09), joint="curve")
    for p in pts: d.ellipse((p[0] - sz * .045, p[1] - sz * .045, p[0] + sz * .045, p[1] + sz * .045), fill=INK)
    for p, e in ((pts[1], (-.16, -.12)), (pts[3], (.16, -.2 - .1 * math.sin(t * 9))) ): d.line((p[0], p[1] + sz * .12, p[0] + e[0] * sz, p[1] + e[1] * sz + sz * .12), fill=INK, width=int(sz * .05))
    ang = 20 * math.sin(t * 6); hh = hat(int(sz * .5)).rotate(ang, resample=Image.BICUBIC, expand=True)
    lift = 10 * abs(math.sin(t * 6)) * 3; im.alpha_composite(hh, (int(x0 + nw / 2 - hh.width / 2), int(y0 - hh.height * .72 - lift)))
    ex, ey = x0 + nw * .26, y0 + nh * .3
    for k in (0, 1): ox = ex + k * nw * .22; d.ellipse((ox - 8, ey - 8, ox + 8, ey + 8), fill=(255, 255, 255, 255), outline=L, width=3); d.ellipse((ox - 3, ey - 3, ox + 3, ey + 3), fill=L)
    d.arc((ex - 4, ey + 16, ex + nw * .22 + 4, ey + 42), 20, 160, fill=L, width=4)
    return im

def sobre(letras="", gorro=False, w=860, h=560, ñ_hat=True):
    """Sobre con la dirección escrita letra a letra (letras = texto ya visible) y gorrito opcional en la esquina."""
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(20, 30), (w + 20, 24), (w + 28, h + 20), (28, h + 26)], fill=(250, 236, 205, 255), outline=L)
    d.line((24, 28, w // 2 + 20, h // 2 + 10, w + 22, 24), fill=L, width=5)
    d.rectangle((w - 170, 56, w - 40, 190), fill=(226, 72, 74, 255), outline=L, width=5); d.text((w - 105, 123), "★", font=hand(80), fill=(255, 241, 181, 255), anchor="mm")
    d.text((90, 340), "Para mi abuela", font=hand(52), fill=INK, anchor="lm")
    d.text((90, 430), letras, font=hand(110), fill=INK, anchor="lm", stroke_width=2, stroke_fill=INK)
    if gorro: hh = hat(120); im.alpha_composite(hh, (50, 40))
    return im

def tarjeta_abuela(w=720, h=520):
    im = papel(w, h); d = ImageDraw.Draw(im); d.text((w / 2 + 20, h / 2 - 10), "Ñuñoa", font=hand(210), fill=INK, anchor="mm", stroke_width=3, stroke_fill=INK)
    return im
def carta_con_gorrito(w=420, h=320, rot=0):
    im = papel(w, h, 0); d = ImageDraw.Draw(im); hh = hat(110); im.alpha_composite(hh, (30, 24))
    for y in (150, 210, 270): d.line((70, y, w - 40, y), fill=(120, 140, 190, 255), width=6)
    return im.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else im

if __name__ == "__main__":
    os.makedirs("tmp_dn7", exist_ok=True); sh = Image.new("RGBA", (2400, 1200), (250, 240, 230, 255)); x = 0
    for k in ("olas", "mosquito", "chueco", "bien"): e = enie(k); sh.alpha_composite(e.resize((300, 290)), (x, 0)); x += 300
    sh.alpha_composite(enie_saluda(0.4).resize((300, 345)), (1220, 0)); sh.alpha_composite(sobre("ÑUÑOA", True).resize((430, 300)), (1540, 0)); sh.alpha_composite(carta_con_gorrito().resize((300, 230)), (2000, 0))
    sh.alpha_composite(mesa().resize((270, 480)), (0, 400)); sh.alpha_composite(calle().resize((270, 480)), (300, 400)); sh.alpha_composite(tarjeta_abuela().resize((360, 260)), (620, 400))
    sh.convert("RGB").save("tmp_dn7/sheet_art.jpg", quality=86)
