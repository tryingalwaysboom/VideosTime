"""Arte de «Mateo y el señor Ramón»: panadería (fachada, interior, ventana), señor Ramón (panadero sordo), pan y letras que se dibujan en el aire."""
import os, sys, math, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import art_m2 as M
from art_m2 import cel, cel_u, circ, svg, sky, face, neck, raster, OL, SK, SKS, SKH, W, H
HAIR_G, HAIR_GS, HAIR_GH = "#d9d9de", "#a8a8b4", "#f4f4f8"
CHEF, CHEFS, CHEFH = "#f6f1e6", "#d6cdb8", "#ffffff"
MARRON = "#8a5a34"
HERE = os.path.dirname(os.path.abspath(__file__))
def hand(sz): return ImageFont.truetype(os.path.join(HERE, "..", "mateo-pov", "fonts", "Caveat.ttf"), sz)

# ---------------------------------------------------------------- señor Ramón
@lru_cache(None)
def ramon(expr="neutral", mo=0):
    pelo = [circ(246, 452, 30), circ(554, 452, 30), circ(262, 416, 24), circ(538, 416, 24)]
    gorro = ['<path d="M250 292 Q246 216 330 196 Q360 150 420 170 Q470 150 500 196 Q560 220 552 292 Q400 330 250 292Z"/>']
    t = '<path d="M80 1000 L96 880 Q116 764 290 724 Q400 704 510 724 Q684 764 704 880 L720 1000Z"/>'
    body = cel(t, "#7a8fa8", "#566a84", "#a3b6cc", -50, -8, 8)
    body += cel('<path d="M250 780 Q400 740 550 780 L580 1000 L220 1000Z"/>', CHEF, CHEFS, CHEFH, -20, -6, 8)
    body += cel('<path d="M300 722 Q400 806 500 722 Q470 700 400 706 Q330 700 300 722Z"/>', "#ffffff", "#d8dce8", None, -6, -4, 6)
    for i, (x, y, r) in enumerate(((300, 860, 18), (480, 900, 14), (380, 960, 20), (560, 850, 12), (260, 940, 12))): body += f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff" opacity=".85"/>'
    head = neck(362, 590, 76, 70) + face(400, 430, 165) + cel_u(pelo, HAIR_G, HAIR_GS, HAIR_GH, -14, -8, 7)
    head += '<ellipse cx="290" cy="520" rx="40" ry="24" fill="#f08a7a" opacity=".5"/><ellipse cx="510" cy="520" rx="40" ry="24" fill="#f08a7a" opacity=".5"/>'
    head += cel('<path d="M392 440 Q430 486 408 504 Q390 510 376 498 Q378 470 392 440Z"/>', SK, SKS, None, -8, -4, 5)
    head += cel_u(gorro, CHEF, CHEFS, CHEFH, -16, -10, 8)
    cejas = '<path d="M300 400 Q336 380 372 398 M428 398 Q464 380 500 400" stroke="#b9b9c4" stroke-width="14" fill="none" stroke-linecap="round"/>'
    bigote = cel('<path d="M330 530 Q366 506 400 524 Q434 506 470 530 Q452 552 400 540 Q348 552 330 530Z"/>', HAIR_G, HAIR_GS, HAIR_GH, -6, -4, 5)
    cara = M._cara(expr, mo)
    b = body + f'<g transform="translate(400,700) scale(1.18) translate(-400,-640)">{head}{cara}{bigote}</g>'
    return raster(svg(800, 1000, b))

# ---------------------------------------------------------------- fondos
def _bgs(s, d=""): return raster(svg(W, H, s, d), 1)
def _pan_grande(x, y, s=1.0, rot=0):
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})">' + cel('<path d="M-110 30 Q-130 -50 -50 -70 Q0 -90 50 -70 Q130 -50 110 30 Q90 60 0 60 Q-90 60 -110 30Z"/>', "#d99a50", "#a86a28", "#f0c07a", -10, -6, 7)
            + '<path d="M-60 -40 L-30 10 M-10 -50 L20 10 M40 -40 L66 10" stroke="#a86a28" stroke-width="9" stroke-linecap="round"/></g>')
def _baguette(x, y, rot=-20, s=1.0):
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({s})">' + cel('<rect x="-170" y="-30" width="340" height="60" rx="30"/>', "#d99a50", "#a86a28", "#f0c07a", -6, -4, 6) + '<path d="M-110 -26 L-90 26 M-40 -28 L-20 28 M30 -28 L50 28 M100 -26 L120 26" stroke="#a86a28" stroke-width="7" stroke-linecap="round"/></g>'
@lru_cache(None)
def interior():
    d = sky("w", [(0, "#ffe9bf"), (1, "#f8c986")]) + sky("m", [(0, "#b27a4a"), (1, "#8a5a34")])
    b = '<rect width="1080" height="1920" fill="url(#w)"/>'
    for y in range(0, 1100, 110): b += f'<path d="M0 {y} L1080 {y}" stroke="#e9b878" stroke-width="3" opacity=".6"/>'
    for sy in (330, 640, 950):
        b += cel(f'<rect x="60" y="{sy}" width="960" height="26" rx="8"/>', "url(#m)", "#6b3f22", None, -8, -4, 7)
        for i in range(5): b += _pan_grande(170 + i * 190, sy - 54, .55, (i * 17) % 20 - 10)
    b += _baguette(260, 190, -20, .8) + _baguette(800, 215, 14, .8)
    b += cel('<rect x="0" y="1180" width="1080" height="150" rx="10"/>', "#c8895a", "#9a6238", "#e8ad7e", -14, -6, 9)
    b += cel('<rect x="0" y="1330" width="1080" height="600"/>', "#a8693c", "#7e4a28", None, -10, -4, 8)
    for x in range(60, 1080, 180): b += f'<path d="M{x} 1340 L{x} 1920" stroke="#7e4a28" stroke-width="5" opacity=".6"/>'
    b += cel('<rect x="760" y="1060" width="240" height="130" rx="14"/>', "#e9eef4", "#b7c2d0", "#ffffff", -8, -4, 6)
    b += '<path d="M790 1100 Q880 1070 970 1100" stroke="#8a6a46" stroke-width="7" fill="none"/>' + f'<text x="880" y="1150" text-anchor="middle" font-family="Anton" font-size="38" fill="#7a5230">PAN</text>'
    return _bgs(b, d)
@lru_cache(None)
def calle():
    d = sky("c", [(0, "#9fd2f2"), (1, "#fbe3b8")]) + sky("p", [(0, "#e7a65c"), (1, "#c97f3a")]) + sky("a", [(0, "#e2483b"), (1, "#b52f27")])
    b = '<rect width="1080" height="1920" fill="url(#c)"/>' + circ(880, 260, 110).replace("<circle", '<circle fill="#fff1b5" opacity=".9"')
    b += cel('<rect x="-20" y="420" width="1120" height="1100"/>', "url(#p)", "#9a5f2a", "#f3c585", -22, -10, 9)
    b += cel('<rect x="90" y="760" width="900" height="560" rx="18"/>', "#fff1d0", "#c9a977", None, -8, -4, 7)
    b += f'<rect x="130" y="800" width="520" height="440" rx="14" fill="#ffe7a6" stroke="{OL}" stroke-width="9"/>'
    for i in range(3): b += _pan_grande(260 + i * 150, 1070, .5, (i * 13) % 14 - 7)
    b += _baguette(420, 910, -18, .55)
    b += cel('<rect x="700" y="800" width="250" height="440" rx="14"/>', "#7a4a2a", "#563219", "#a06a42", -10, -4, 7) + f'<circle cx="730" cy="1030" r="16" fill="#ffd36a" stroke="{OL}" stroke-width="5"/>'
    b += f'<rect x="720" y="830" width="210" height="150" rx="10" fill="#cfe9f5" stroke="{OL}" stroke-width="7"/>'
    b += cel('<path d="M60 660 L1020 660 L1060 780 L20 780Z"/>', "url(#a)", "#7e1f1a", "#f07a6c", -10, -6, 8)
    for i in range(8): b += f'<path d="M{60 + i * 120} 660 L{40 + i * 128} 780" stroke="#fff6e8" stroke-width="30" opacity=".92"/>'
    b += cel('<rect x="260" y="540" width="560" height="120" rx="24"/>', "#fff6e8", "#d9c8a4", None, -8, -4, 7) + '<text x="540" y="625" text-anchor="middle" font-family="Anton" font-size="90" fill="#b52f27" letter-spacing="6">PANADERÍA</text>'
    b += '<rect x="0" y="1520" width="1080" height="400" fill="#b9b0a4"/>' + "".join(f'<path d="M0 {y} L1080 {y}" stroke="#9a9186" stroke-width="5"/>' for y in (1600, 1700, 1810))
    return _bgs(b, d)
@lru_cache(None)
def ventana():
    """Marco de ventana visto desde afuera (para el plano de mamá asomada)."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rectangle((0, 0, W, 170), fill=(104, 62, 34, 255)); dd.rectangle((0, H - 300, W, H), fill=(104, 62, 34, 255)); dd.rectangle((0, 0, 110, H), fill=(104, 62, 34, 255)); dd.rectangle((W - 110, 0, W, H), fill=(104, 62, 34, 255))
    dd.rectangle((W // 2 - 14, 0, W // 2 + 14, H), fill=(120, 74, 42, 255))
    dd.rectangle((0, 170, W, 190), fill=(60, 34, 18, 255)); dd.rectangle((0, H - 320, W, H - 300), fill=(60, 34, 18, 255))
    glass = Image.new("RGBA", (W, H), (255, 255, 255, 0)); g = ImageDraw.Draw(glass); g.polygon([(180, 190), (420, 190), (260, 1500), (100, 1500)], fill=(255, 255, 255, 38)); g.polygon([(600, 190), (680, 190), (540, 1500), (480, 1500)], fill=(255, 255, 255, 28))
    im.alpha_composite(glass); return im

# ---------------------------------------------------------------- objetos
def pan_img(kind="pan", w=320):
    s = svg(400, 260, _pan_grande(200, 130, 1.45, 0) if kind == "pan" else _baguette(200, 130, -10, 1.1))
    im = raster(s, 1); return im.resize((w, int(im.height * w / im.width)), Image.BILINEAR)
def bolsa_pan():
    b = cel('<path d="M70 70 L330 70 L350 330 L50 330Z"/>', "#f1dcb0", "#cfb27a", "#fff3d2", -10, -6, 7) + _baguette(200, 66, -14, .7) + f'<text x="200" y="240" text-anchor="middle" font-family="Anton" font-size="62" fill="#b52f27">PAN</text>'
    return raster(svg(400, 360, b), 1)
def mano_punto():
    """Puño con el índice extendido hacia arriba; la punta del dedo queda en (160, 24) del sprite de 320x400."""
    b = cel('<rect x="130" y="24" width="60" height="230" rx="30"/>', SK, SKS, SKH, -8, -4, 6)
    b += cel('<rect x="70" y="200" width="190" height="170" rx="62"/>', SK, SKS, SKH, -8, -4, 6)
    b += cel('<ellipse cx="86" cy="270" rx="34" ry="52" transform="rotate(-24 86 270)"/>', SK, SKS, SKH, -6, -4, 6)
    b += '<path d="M150 214 Q196 224 232 214 M142 258 Q192 270 240 258 M150 300 Q196 312 232 300" stroke="#b9714f" stroke-width="6" fill="none" stroke-linecap="round" opacity=".7"/>'
    return raster(svg(320, 400, b), 1)
mano_oreja = mano_nino = mano_punto

# ---------------------------------------------------------------- letras en el aire (trazos 0..1, y hacia abajo)
LET = {
 "P": [[(0, 1), (0, 0), (.62, 0), (.82, .2), (.62, .46), (0, .46)]],
 "A": [[(0, 1), (.4, 0), (.8, 1)], [(.14, .66), (.66, .66)]],
 "N": [[(0, 1), (0, 0), (.72, 1), (.72, 0)]],
 "M": [[(0, 1), (0, .35), (.12, .08), (.28, .08), (.5, .55), (.72, .08), (.88, .08), (1, .35), (1, 1)]],
 "M_mal": [[(0, 1), (0, .3), (.1, .06), (.24, .3), (.34, .06), (.46, .3), (.56, .06), (.7, .3), (.8, .8), (.9, .6), (1, .85), (.92, 1)]],
 "V": [[(0, 0), (.4, 1), (.8, 0)]],
 "E": [[(.7, 0), (0, 0), (0, .5), (.5, .5), (0, .5), (0, 1), (.7, 1)]],
 "@": [[(.9, .55), (.9, .3), (.6, .02), (.2, .1), (.02, .5), (.2, .92), (.62, .96), (.9, .8)], [(.7, .5), (.5, .3), (.3, .5), (.5, .72), (.7, .5), (.7, .75)]],
}
def _poly_len(pts):
    return [math.dist(a, b) for a, b in zip(pts, pts[1:])]
def trazo(c, letra, x, y, w, h, prog, col=(255, 226, 120), grosor=26, glow=True, alpha=1.0):
    """Dibuja `letra` (clave de LET) en la caja (x,y,w,h) con el avance prog 0..1; con brillo."""
    strokes = LET[letra]; tot = sum(sum(_poly_len(s)) for s in strokes); run = prog * tot
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer); last = None
    for s in strokes:
        pts = [(x + px * w, y + py * h) for px, py in s]
        for a, b in zip(pts, pts[1:]):
            L = math.dist(a, b)
            if run <= 0: break
            k = min(1.0, run / (L / math.hypot(w, h) * 1.0)) if False else min(1.0, run / (L / (1.0)) ) if False else None
        # recorrer con longitudes normalizadas
    run = prog * tot; last = None
    for s in strokes:
        pts = [(x + px * w, y + py * h) for px, py in s]; seg = _poly_len(s)
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            if run <= 0: break
            k = min(1.0, run / seg[i]) if seg[i] > 0 else 1.0; e = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
            d.line((a, e), fill=col + (int(255 * alpha),), width=grosor); d.ellipse((a[0] - grosor / 2, a[1] - grosor / 2, a[0] + grosor / 2, a[1] + grosor / 2), fill=col + (int(255 * alpha),))
            d.ellipse((e[0] - grosor / 2, e[1] - grosor / 2, e[0] + grosor / 2, e[1] + grosor / 2), fill=col + (int(255 * alpha),)); run -= seg[i]; last = e
    if glow:
        g = layer.filter(ImageFilter.GaussianBlur(grosor * .9)); g2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g2.alpha_composite(g); g2.alpha_composite(g)
        c.alpha_composite(g2)
    c.alpha_composite(layer); return last

if __name__ == "__main__":
    os.makedirs("tmp_dn6", exist_ok=True); sh = Image.new("RGBA", (2400, 1200), (250, 240, 230, 255))
    for i, e in enumerate(("neutral", "smile", "laugh", "wow")): s = ramon(e); sh.alpha_composite(s.resize((s.width // 3, s.height // 3)), (i * 270, 0))
    sh.alpha_composite(bolsa_pan().resize((260, 234)), (1100, 0)); sh.alpha_composite(pan_img().resize((300, 200)), (1400, 0)); sh.alpha_composite(mano_oreja().resize((200, 238)), (1750, 0))
    for i, (nm, bg) in enumerate((("int", interior()), ("calle", calle()))): sh.alpha_composite(bg.resize((270, 480)), (i * 290, 400))
    sh.convert("RGB").save("tmp_dn6/sheet_art.jpg", quality=86)
    t = calle().copy(); trazo(t, "P", 300, 800, 200, 280, .8); trazo(t, "M", 560, 800, 300, 280, 1.0); t.convert("RGB").resize((540, 960)).save("tmp_dn6/t_test.jpg")
