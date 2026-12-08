"""Arte de «Las notas de Teo»: Teo (5 años, pelo pelirrojo, pijama azul de estrellas), papá (chaleco naranja de reparto), botas con papelitos, entrada de la casa."""
import os, sys, math, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import art_m2 as M
from art_m2 import cel, cel_u, circ, svg, sky, face, neck, raster, OL, SK, SKS, SKH, W, H
HAIR, HAIRS, HAIRH = "#c8631f", "#8f3f10", "#f0985a"
PIJ, PIJS, PIJH = "#4a78d0", "#2f55a0", "#8fb2f0"
CHAL, CHALS, CHALH = "#f28a1e", "#c0620a", "#ffc27a"
INK = (38, 70, 170, 255)

def _torso(c, cs, ch, collar):
    t = '<path d="M80 1000 L96 880 Q116 764 290 724 Q400 704 510 724 Q684 764 704 880 L720 1000Z"/>'
    b = cel(t, c, cs, ch, -50, -8, 8)
    b += cel('<path d="M300 722 Q400 806 500 722 Q470 700 400 706 Q330 700 300 722Z"/>', collar[0], collar[1], None, -6, -4, 6)
    return b
def _head(hair_shapes, hc, hs, hh, freckles=False, bags=False, stubble=False, blush=.45):
    b = neck(362, 590, 76, 70) + face(400, 430, 165) + cel_u(hair_shapes, hc, hs, hh, -22, -12, 8)
    b += f'<ellipse cx="290" cy="520" rx="40" ry="24" fill="#f08a7a" opacity="{blush}"/><ellipse cx="510" cy="520" rx="40" ry="24" fill="#f08a7a" opacity="{blush}"/>'
    if freckles: b += "".join(f'<circle cx="{x}" cy="{y}" r="4" fill="#b9714f" opacity=".75"/>' for x, y in ((330, 505), (352, 520), (374, 506), (426, 506), (448, 520), (470, 505)))
    if bags: b += '<path d="M310 470 Q338 490 366 470 M434 470 Q462 490 490 470" stroke="#9a6a7e" stroke-width="7" fill="none" opacity=".55" stroke-linecap="round"/>'
    if stubble:
        rn = random.Random(4)
        for _ in range(120):
            x = rn.uniform(285, 515); y = rn.uniform(520, 585)
            if ((x - 400) / 120) ** 2 + ((y - 470) / 130) ** 2 < 1.0 and abs(x - 400) < 118: b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="3" fill="#4a3628" opacity=".6"/>'
    b += cel('<path d="M392 440 Q430 486 408 504 Q390 510 376 498 Q378 470 392 440Z"/>', SK, SKS, None, -8, -4, 5)
    return b
def _pack(body, head, expr, mo):
    return raster(svg(800, 1000, body + f'<g transform="translate(400,700) scale(1.18) translate(-400,-640)">{head}{M._cara(expr, mo)}</g>'))

def _star(x, y, r, col):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * .45; pts.append(f"{x + rr * math.cos(a):.0f},{y + rr * math.sin(a):.0f}")
    return f'<polygon points="{" ".join(pts)}" fill="{col}" stroke="#7a5a10" stroke-width="3"/>'

@lru_cache(None)
def teo(expr="neutral", mo=0):
    pelo = ['<path d="M228 440 Q206 262 330 214 Q400 190 470 214 Q594 262 572 440 Q556 350 504 326 Q448 350 400 316 Q352 342 298 326 Q248 352 228 440Z"/>', circ(248, 396, 30), circ(552, 396, 30), circ(330, 214, 36), circ(420, 190, 40), circ(506, 218, 34)]
    body = _torso(PIJ, PIJS, PIJH, ("#ffffff", "#d8e0f0")) + cel('<path d="M270 880 Q400 846 530 880 L542 1000 L258 1000Z"/>', PIJS, "#243f78", None, -8, -4, 7)
    body += _star(250, 800, 30, "#ffd54a") + _star(540, 770, 24, "#ffd54a") + _star(420, 900, 28, "#ffd54a") + _star(610, 900, 22, "#ffd54a") + _star(190, 920, 20, "#ffd54a")
    return _pack(body, _head(pelo, HAIR, HAIRS, HAIRH, freckles=True), expr, mo)

@lru_cache(None)
def papa(expr="neutral", mo=0):
    pelo = ['<path d="M228 450 Q200 270 330 226 Q420 200 500 236 Q604 286 574 450 Q560 380 520 352 Q470 330 420 350 Q330 372 290 372 Q250 380 228 450Z"/>', '<path d="M236 400 L262 520 L282 430Z"/>', '<path d="M564 400 L538 520 L518 430Z"/>']
    body = _torso(CHAL, CHALS, CHALH, ("#8b94a6", "#6a7284"))
    body += '<path d="M118 880 Q330 846 400 850 Q470 846 684 880 M110 940 Q330 906 400 910 Q470 906 696 940" stroke="#eef3f6" stroke-width="22" fill="none" opacity=".95"/>'
    body += '<path d="M400 720 L400 1000" stroke="#c0620a" stroke-width="8" opacity=".8"/>'
    return _pack(body, _head(pelo, "#2a211f", "#14100f", "#5a4a44", bags=True, stubble=True, blush=.3), expr, mo)

def _bgs(s, d=""): return raster(svg(W, H, s, d), 1)
@lru_cache(None)
def entrada():
    d = sky("w", [(0, "#ffecca"), (1, "#f9d49c")]) + sky("dr", [(0, "#a8683c"), (1, "#8a5230")])
    b = '<rect width="1080" height="1920" fill="url(#w)"/>'
    b += cel('<rect x="560" y="200" width="400" height="1300" rx="20"/>', "url(#dr)", "#6b3f22", None, -10, -4, 8)
    b += f'<rect x="610" y="280" width="300" height="360" rx="14" fill="#cfe9f5" stroke="{OL}" stroke-width="9"/><path d="M760 280 L760 640 M610 460 L910 460" stroke="{OL}" stroke-width="7"/><circle cx="640" cy="900" r="22" fill="#ffd36a" stroke="{OL}" stroke-width="6"/>'
    b += cel('<rect x="90" y="560" width="360" height="28" rx="10"/>', "#a96d48", "#7e4a2c", None, -8, -4, 7)
    for i, x in enumerate((140, 260, 380)): b += f'<path d="M{x} 588 L{x} 628" stroke="{OL}" stroke-width="12" stroke-linecap="round"/><circle cx="{x}" cy="640" r="14" fill="#e0524a" stroke="{OL}" stroke-width="6"/>'
    b += cel('<path d="M200 650 Q260 640 300 700 L310 900 L170 900 Z"/>', "#4aa3b8", "#2f7f94", "#9fe0ee", -10, -4, 7)
    b += cel('<rect x="70" y="1280" width="440" height="40" rx="14"/>', "#c88b62", "#a76f45", "#e6ad82", -14, -6, 9) + cel('<rect x="90" y="1320" width="40" height="190" rx="10"/><rect x="450" y="1320" width="40" height="190" rx="10"/>', "#8e5a44", "#6a3d2c", None, -6, 0, 7)
    b += '<rect x="0" y="1500" width="1080" height="420" fill="#d8a070"/>' + "".join(f'<path d="M0 {y} L1080 {y}" stroke="#b9895a" stroke-width="4"/>' for y in range(1570, 1920, 80))
    b += cel('<rect x="240" y="1620" width="600" height="110" rx="26"/>', "#c4413a", "#8e2a26", "#e8736b", -14, -6, 9)
    return _bgs(b, d)
@lru_cache(None)
def entrada_noche():
    base = entrada().convert("RGB"); dark = Image.new("RGB", base.size, (40, 54, 110)); im = ImageChops.multiply(base, dark.point(lambda v: min(255, int(v * 1.9))))
    glow = Image.new("RGBA", base.size, (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    for r, a in ((900, 34), (700, 40), (480, 46), (280, 52)): g.ellipse((60 - r, 1000 - r, 60 + r, 1000 + r), fill=(255, 214, 140, a))
    out = im.convert("RGBA"); out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60))); return out
@lru_cache(None)
def entrada_mañana():
    base = entrada(); glow = Image.new("RGBA", base.size, (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    for r, a in ((700, 30), (460, 36)): g.ellipse((760 - r, 460 - r, 760 + r, 460 + r), fill=(255, 244, 190, a))
    out = base.copy(); out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(50))); return out

# ---------------------------------------------------------------- objetos
_FC = {}
def hand(sz):
    if sz not in _FC: _FC[sz] = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mateo-pov", "fonts", "Caveat.ttf"), sz)
    return _FC[sz]
def papel(texto="", w=380, h=300, tam=68, col=INK, grande=False, rot=0):
    """Papelito doblado con texto (grande = letras de molde de papá)."""
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(24, 24), (w + 8, 36), (w + 20, h + 14), (36, h + 20)], fill=(255, 251, 236, 255), outline=(29, 22, 48, 255)); d.line((24, 24, w + 8, 36), fill=(29, 22, 48, 255), width=7)
    d.polygon([(w - 50, h + 16), (w + 20, h + 14), (w + 14, h - 52)], fill=(236, 226, 196, 255), outline=(29, 22, 48, 255))
    if texto:
        lines = texto.split("\n"); f = hand(tam) if not grande else ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mateo-pov", "fonts", "Caveat.ttf"), tam)
        for i, ln in enumerate(lines):
            y = 40 + h * (i + .75) / (len(lines) + .5)
            d.text((w / 2 + 20, y), ln.upper() if grande else ln, font=f, fill=col, anchor="mm", stroke_width=5 if grande else 2, stroke_fill=col)
    return im.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else im
def bota(papeles=1, desgaste=True):
    im = Image.new("RGBA", (620, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(im); L = (29, 22, 48, 255); oy = 70
    d.polygon([(250, 150 + oy), (450, 150 + oy), (470, 400 + oy), (520, 450 + oy), (530, 530 + oy), (50, 530 + oy), (50, 450 + oy), (110, 400 + oy), (190, 390 + oy), (250, 340 + oy)], fill=(138, 90, 52, 255), outline=L)
    d.ellipse((246, 126 + oy, 454, 182 + oy), fill=(42, 28, 20, 255), outline=L, width=6)
    for k in range(papeles):
        a = (-12 + k * 12) if papeles > 1 else 6; p = papel("", 170, 210, rot=a); im.alpha_composite(p, (270 + k * 14, -8 + k * 10))
    d.arc((246, 126 + oy, 454, 182 + oy), 0, 180, fill=L, width=7)
    d.polygon([(50, 470 + oy), (530, 470 + oy), (540, 560 + oy), (40, 560 + oy)], fill=(52, 38, 30, 255), outline=L)
    d.polygon([(60, 400 + oy), (190, 392 + oy), (250, 340 + oy), (250, 440 + oy), (60, 450 + oy)], fill=(160, 108, 66, 255), outline=L)
    for i in range(4): d.line((258, 220 + oy + i * 40, 330, 200 + oy + i * 40), fill=(238, 226, 200, 255), width=9); d.line((330, 200 + oy + i * 40, 400, 220 + oy + i * 40), fill=(238, 226, 200, 255), width=9)
    if desgaste:
        d.line((60, 520 + oy, 110, 500 + oy, 150, 540 + oy, 200, 500 + oy, 250, 548 + oy), fill=(238, 214, 190, 255), width=7); d.polygon([(420, 500 + oy), (500, 494 + oy), (510, 548 + oy), (430, 552 + oy)], fill=(196, 150, 100, 255))
        d.arc((60, 400 + oy, 140, 470 + oy), 190, 330, fill=(110, 72, 40, 255), width=6)
    return im
def bota_mano(papeles=0):
    return bota(papeles)
def reloj(hora="5:00"):
    im = Image.new("RGBA", (420, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im); L = (29, 22, 48, 255)
    d.ellipse((20, 20, 400, 400), fill=(255, 251, 236, 255), outline=L, width=12); d.ellipse((50, 50, 370, 370), outline=(222, 226, 240, 255), width=4)
    for i in range(12):
        a = i * math.pi / 6; d.line((210 + 150 * math.sin(a), 210 - 150 * math.cos(a), 210 + 172 * math.sin(a), 210 - 172 * math.cos(a)), fill=L, width=8)
    d.line((210, 210, 210 + 76 * math.sin(math.radians(150)), 210 - 76 * math.cos(math.radians(150))), fill=L, width=14); d.line((210, 210, 210, 62), fill=(224, 82, 74, 255), width=10); d.ellipse((196, 196, 224, 224), fill=L)
    return im
@lru_cache(None)
def monton(n=21):
    im = Image.new("RGBA", (800, 700), (0, 0, 0, 0)); rn = random.Random(9)
    for i in range(n):
        p = papel("", 220, 170, rot=rn.randint(-35, 35)); x = 60 + (i % 7) * 90 + rn.randint(-14, 14); y = 60 + (i // 7) * 150 + rn.randint(-10, 10); im.alpha_composite(p, (x, y))
    return im
def candado(): pass

if __name__ == "__main__":
    os.makedirs("tmp_dn5", exist_ok=True); sh = Image.new("RGBA", (2400, 1400), (250, 240, 230, 255))
    for i, e in enumerate(("neutral", "hope", "smile", "wow", "sad")): s = teo(e); sh.alpha_composite(s.resize((s.width // 4, s.height // 4)), (i * 210, 0))
    for i, e in enumerate(("neutral", "smile", "hope")): s = papa(e); sh.alpha_composite(s.resize((s.width // 4, s.height // 4)), (1100 + i * 210, 0))
    sh.alpha_composite(bota(2).resize((300, 310)), (0, 300)); sh.alpha_composite(papel("Papá, hoy me\nporté bien.").resize((300, 250)), (320, 300)); sh.alpha_composite(papel("GRACIAS,\nCAMPEÓN.", grande=True, tam=80, col=(29, 22, 48, 255)).resize((300, 250)), (660, 300))
    sh.alpha_composite(reloj().resize((250, 250)), (1000, 300)); sh.alpha_composite(monton().resize((400, 350)), (1300, 300))
    sh.convert("RGB").save("tmp_dn5/sheet_art.jpg", quality=86)
    for n, bg in (("dia", entrada()), ("noche", entrada_noche()), ("manana", entrada_mañana())): bg.convert("RGB").resize((270, 480)).save(f"tmp_dn5/bg_{n}.jpg")
