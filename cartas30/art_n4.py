"""Arte de «El cuaderno de Dani»: Dani (5 años, pelo liso, jersey mostaza), la maestra, Lola (señora de la limpieza), aula, pasillo, cuadernos."""
import os, sys, math, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import art_m2 as M
import art_n3 as N3
from art_m2 import cel, cel_u, circ, star, svg, sky, face, neck, raster, OL, SK, SKS, SKH, W, H
HAIR, HAIRS, HAIRH = "#3b2616", "#22140a", "#6d4a30"
MUS, MUSS, MUSH = "#f2b73e", "#c98d1c", "#ffe39a"

def _torso(c, cs, ch, collar):
    t = '<path d="M80 1000 L96 880 Q116 764 290 724 Q400 704 510 724 Q684 764 704 880 L720 1000Z"/>'
    b = cel(t, c, cs, ch, -50, -8, 8)
    b += cel('<path d="M300 722 Q400 806 500 722 Q470 700 400 706 Q330 700 300 722Z"/>', collar[0], collar[1], None, -6, -4, 6)
    return b
def _head(hair_shapes, hc, hs, hh, freckles=False, glasses=False, wrink=False, blush=.45):
    b = neck(362, 590, 76, 70) + face(400, 430, 165) + cel_u(hair_shapes, hc, hs, hh, -22, -12, 8)
    b += f'<ellipse cx="290" cy="520" rx="40" ry="24" fill="#f08a7a" opacity="{blush}"/><ellipse cx="510" cy="520" rx="40" ry="24" fill="#f08a7a" opacity="{blush}"/>'
    if freckles: b += "".join(f'<circle cx="{x}" cy="{y}" r="4" fill="#b9714f" opacity=".7"/>' for x, y in ((344, 510), (372, 522), (428, 522), (456, 510)))
    if wrink: b += '<path d="M296 366 Q330 352 360 366 M440 366 Q470 352 504 366" stroke="#b9714f" stroke-width="5" fill="none" opacity=".6"/><path d="M262 480 Q270 500 280 512 M538 480 Q530 500 520 512" stroke="#b9714f" stroke-width="4" fill="none" opacity=".5"/>'
    b += cel('<path d="M392 440 Q430 486 408 504 Q390 510 376 498 Q378 470 392 440Z"/>', SK, SKS, None, -8, -4, 5)
    return b
def _wrap(body, head, extra=""):
    return f'{body}<g transform="translate(400,700) scale(1.18) translate(-400,-640)">{head}%s{extra}</g>'

@lru_cache(None)
def dani(expr="neutral", mo=0):
    pelo = ['<path d="M230 440 Q210 256 330 216 Q400 192 472 216 Q590 256 570 440 Q558 346 504 320 Q446 346 398 312 Q350 340 298 326 Q246 350 230 440Z"/>', circ(246, 392, 30), circ(554, 392, 30)]
    pelo.append('<path d="M392 214 Q372 160 414 150 Q408 186 436 214Z"/>')                 # remolino
    body = _torso(MUS, MUSS, MUSH, ("#fff7e0", "#e6d7b0")) + cel('<path d="M270 880 Q400 846 530 880 L542 1000 L258 1000Z"/>', MUSS, "#a06f10", None, -8, -4, 7)
    body += '<path d="M240 790 L560 790 M236 850 L564 850" stroke="#fff1c4" stroke-width="12" stroke-linecap="round" opacity=".9"/>'
    h = _head(pelo, HAIR, HAIRS, HAIRH)
    return raster(svg(800, 1000, body + f'<g transform="translate(400,700) scale(1.18) translate(-400,-640)">{h}{M._cara(expr, mo)}</g>'))

@lru_cache(None)
def maestra(expr="smile", mo=0):
    pelo = ['<path d="M224 450 Q200 262 330 214 Q400 192 470 214 Q600 262 576 450 Q552 366 500 336 Q446 372 396 334 Q344 366 300 340 Q250 370 224 450Z"/>', circ(596, 420, 58), circ(606, 500, 44)]   # coleta
    body = _torso("#b53a55", "#8a2640", "#e0708a", ("#ffffff", "#ddd")) + '<circle cx="400" cy="850" r="11" fill="#ffe6a8" stroke="#1d1630" stroke-width="5"/><circle cx="400" cy="920" r="11" fill="#ffe6a8" stroke="#1d1630" stroke-width="5"/>'
    h = _head(pelo, "#241812", "#120a06", "#5a4030", blush=.35) + '<circle cx="246" cy="540" r="11" fill="#ffd36a" stroke="#1d1630" stroke-width="4"/><circle cx="554" cy="540" r="11" fill="#ffd36a" stroke="#1d1630" stroke-width="4"/>'
    return raster(svg(800, 1000, body + f'<g transform="translate(400,700) scale(1.18) translate(-400,-640)">{h}{M._cara(expr, mo)}</g>'))

@lru_cache(None)
def lola(expr="smile", mo=0):
    pelo = ['<path d="M226 440 Q204 262 330 216 Q400 194 470 216 Q596 262 574 440 Q550 370 506 338 Q470 360 420 334 Q372 358 322 338 Q274 366 250 420Z"/>', circ(400, 160, 54), circ(346, 190, 34), circ(454, 190, 34)]
    body = _torso("#5cb5c9", "#3a8ea4", "#9fe0ee", ("#ffffff", "#d6e8ee")) + cel('<path d="M250 860 Q400 830 550 860 L556 1000 L244 1000Z"/>', "#4aa3b8", "#2f7f94", None, -8, -4, 7)
    body += '<circle cx="400" cy="790" r="12" fill="#fff" stroke="#1d1630" stroke-width="5"/><circle cx="400" cy="880" r="12" fill="#fff" stroke="#1d1630" stroke-width="5"/>'
    h = _head(pelo, "#d8d6de", "#aaa7b8", "#ffffff", wrink=True, blush=.38)
    h += '<path d="M300 330 Q340 300 380 312 M420 312 Q460 300 500 330 M262 400 Q250 360 290 336 M538 400 Q550 360 510 336" stroke="#9a97a8" stroke-width="6" fill="none" stroke-linecap="round"/>'
    h += cel('<circle cx="400" cy="214" r="26"/>', "#e0524a", "#a8332d", "#ff9a8e", -6, -4, 5) + '<circle cx="400" cy="214" r="9" fill="#ffe6a8"/>'   # flor
    return raster(svg(800, 1000, body + f'<g transform="translate(400,700) scale(1.18) translate(-400,-640)">{h}{M._cara(expr, mo)}</g>'))

def _bgs(s, d=""): return raster(svg(W, H, s, d), 1)
@lru_cache(None)
def aula():
    d = sky("w", [(0, "#ffefc7"), (1, "#fbd9a0")]) + sky("pz", [(0, "#2f6b4d"), (1, "#25563e")]); b = '<rect width="1080" height="1920" fill="url(#w)"/>'
    b += cel('<rect x="90" y="250" width="900" height="520" rx="16"/>', "url(#pz)", "#1d4a34", None, 0, 0, 0).replace('fill="#', 'fill="#') + f'<rect x="90" y="250" width="900" height="520" rx="16" fill="none" stroke="#8a5a34" stroke-width="22"/>'
    b += '<path d="M180 640 Q300 600 420 650 M560 420 Q640 380 720 430" stroke="#e9f1ea" stroke-width="9" fill="none" stroke-linecap="round" opacity=".75"/><circle cx="780" cy="560" r="40" fill="none" stroke="#e9f1ea" stroke-width="8" opacity=".7"/>'
    b += cel('<rect x="90" y="770" width="900" height="30" rx="10"/>', "#a96d48", "#7e4a2c", None, -8, -4, 7)
    b += cel('<rect x="60" y="1090" width="960" height="70" rx="24"/>', "#c88b62", "#a76f45", "#e6ad82", -14, -6, 9) + cel('<rect x="130" y="1160" width="56" height="340" rx="12"/>', "#8e5a44", "#6a3d2c", None, -6, 0, 7) + cel('<rect x="894" y="1160" width="56" height="340" rx="12"/>', "#8e5a44", "#6a3d2c", None, -6, 0, 7)
    b += cel('<rect x="760" y="1000" width="120" height="90" rx="14"/>', "#e0524a", "#a8332d", "#ff8f86", -10, -4, 7) + cel('<path d="M200 1090 L200 1020 Q240 990 290 1020 L290 1090Z"/>', "#7bc4e8", "#4d98c0", None, -8, -2, 6)
    b += '<rect x="0" y="1500" width="1080" height="420" fill="#d8a070"/>' + "".join(f'<path d="M0 {y} L1080 {y}" stroke="#b9895a" stroke-width="4"/>' for y in range(1570, 1920, 80))
    return _bgs(b, d)
@lru_cache(None)
def pasillo():
    d = sky("w", [(0, "#d8ecf6"), (1, "#f3f8fb")]); b = '<rect width="1080" height="1920" fill="url(#w)"/>'
    cols = ["#e0524a", "#4aa3b8", "#f2b73e", "#7bc47c", "#a98be0"]
    for i in range(6):
        x = 30 + i * 170; b += cel(f'<rect x="{x}" y="300" width="150" height="860" rx="14"/>', cols[i % 5], "#00000022", "#ffffff55", -10, -4, 8) + f'<rect x="{x+22}" y="380" width="106" height="14" rx="7" fill="#1d1630" opacity=".5"/><circle cx="{x+110}" cy="760" r="9" fill="#1d1630" opacity=".55"/>'
    b += '<rect x="0" y="1160" width="1080" height="760" fill="#cdd8e0"/>' + "".join(f'<path d="M0 {y} L1080 {y}" stroke="#aebbc6" stroke-width="4"/>' for y in range(1250, 1920, 100))
    b += "".join(f'<path d="M{x} 1160 L{x + (x-540)*1.1} 1920" stroke="#aebbc6" stroke-width="4"/>' for x in range(0, 1100, 180))
    b += cel('<ellipse cx="540" cy="1600" rx="320" ry="40"/>', "#bdd6e8", "#9ab8cf", None, 0, 0, 0)
    return _bgs(b, d)
@lru_cache(None)
def cubo_fregona():
    im = Image.new("RGBA", (400, 800), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line((250, 40, 200, 560), fill=(29, 22, 48, 255), width=34); d.line((250, 40, 200, 560), fill=(196, 150, 100, 255), width=20)
    d.polygon([(130, 560), (290, 560), (310, 700), (110, 700)], fill=(240, 240, 240, 255), outline=(29, 22, 48, 255)); d.rectangle((120, 700, 300, 730), fill=(220, 220, 230, 255), outline=(29, 22, 48, 255), width=6)
    d.rounded_rectangle((60, 560, 340, 780), 22, fill=(224, 82, 74, 255), outline=(29, 22, 48, 255), width=8); d.ellipse((60, 540, 340, 600), fill=(150, 200, 230, 255), outline=(29, 22, 48, 255), width=8)
    return im
@lru_cache(None)
def caramelo(s=1.0):
    im = Image.new("RGBA", (400, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(30, 70), (110, 120), (30, 170)], fill=(245, 120, 150, 255), outline=(29, 22, 48, 255)); d.polygon([(370, 70), (290, 120), (370, 170)], fill=(245, 120, 150, 255), outline=(29, 22, 48, 255))
    d.ellipse((100, 40, 300, 200), fill=(255, 196, 70, 255), outline=(29, 22, 48, 255), width=8); d.arc((124, 62, 276, 178), 200, 300, fill=(255, 245, 190, 255), width=10)
    for x in (150, 200, 250): d.line((x - 20, 70, x + 20, 170), fill=(232, 72, 59, 255), width=12)
    return im

# ---------------------------------------------------------------- cuadernos
_FC = {}
def hand(sz):
    if sz not in _FC: _FC[sz] = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mateo-pov", "fonts", "Caveat.ttf"), sz)
    return _FC[sz]
def _hoja():
    im = Image.new("RGBA", (860, 1100), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, 852, 1092), 20, fill=(255, 253, 244, 255), outline=(29, 22, 48, 255), width=8)
    for y in range(120, 1060, 90): d.line((24, y, 836, y), fill=(176, 208, 236, 255), width=3)
    d.line((90, 20, 90, 1080), fill=(236, 150, 150, 255), width=4); return im, d
def _word(im, txt, x, y, size, col, rot, shaky=0, rn=None):
    f = hand(size); tmp = Image.new("RGBA", (int(len(txt) * size * .75) + 40, int(size * 1.5)), (0, 0, 0, 0)); d = ImageDraw.Draw(tmp); xx = 10
    for ch in txt:
        dy = (rn.randint(-shaky, shaky) if rn else 0); d.text((xx, size * .75 + dy), ch, font=f, fill=col, anchor="lm", stroke_width=3, stroke_fill=col); xx += d.textlength(ch, font=f) + (rn.randint(-2, 3) if rn else 0)
    tmp = tmp.rotate(rot, resample=Image.BICUBIC, expand=True); im.alpha_composite(tmp, (int(x - tmp.width / 2), int(y - tmp.height / 2)))
INK = (38, 70, 170, 255); INK2 = (96, 50, 140, 255)
@lru_cache(None)
def hoja_lolas(prog=1.0):
    im, d = _hoja(); rn = random.Random(7); n = 0
    for r in range(10):
        for c in range(2):
            if (r * 2 + c) / 20 <= prog: _word(im, "Lola", 250 + c * 340 + rn.randint(-14, 14), 175 + r * 90 + rn.randint(-6, 6), 92, INK, rn.randint(-6, 6), 5, rn)
    return im
@lru_cache(None)
def hoja_nada(prog=1.0):
    im, d = _hoja(); rn = random.Random(3)
    for r in range(4):
        for c in range(2): _word(im, "Lola", 250 + c * 340, 175 + r * 90, 92, (38, 70, 170, 120), rn.randint(-5, 5), 4, rn)
    if prog > 0: _word(im, "De nada,", 470, 620, 135, INK2, -4, 9, random.Random(11)) if prog > .01 else None
    if prog > .55: _word(im, "Dani.", 400, 800, 135, INK2, 3, 9, random.Random(12))
    return im
@lru_cache(None)
def hoja_nombres(prog=1.0):
    im, d = _hoja(); rn = random.Random(5)
    items = [("Lola", 220, INK), ("mamá", 440, (210, 60, 80, 255)), ("abuela", 660, (40, 140, 90, 255)), ("Dani", 880, (255, 140, 40, 255))]
    for i, (t, y, col) in enumerate(items):
        if i / 4 <= prog: _word(im, t, 430, y, 160, col, rn.randint(-4, 4), 6, rn)
    return im
@lru_cache(None)
def cubierta():
    im = Image.new("RGBA", (860, 1100), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, 852, 1092), 26, fill=(224, 82, 74, 255), outline=(29, 22, 48, 255), width=8)
    d.rounded_rectangle((90, 90, 770, 330), 22, fill=(255, 250, 232, 255), outline=(29, 22, 48, 255), width=6); _word(im, "Dani", 430, 210, 170, INK, -3, 6, random.Random(2))
    d.ellipse((330, 520, 530, 720), fill=(255, 220, 120, 255), outline=(29, 22, 48, 255), width=7)
    for x in (60,):
        for y in range(120, 1000, 110): d.rounded_rectangle((x - 30, y, x + 20, y + 40), 14, fill=(250, 250, 250, 255), outline=(29, 22, 48, 255), width=5)
    return im

if __name__ == "__main__":
    os.makedirs("tmp_dn4", exist_ok=True); sh = Image.new("RGBA", (2400, 1300), (250, 240, 230, 255))
    for i, e in enumerate(("neutral", "hope", "smile", "sad")): s = dani(e); sh.alpha_composite(s.resize((s.width // 4, s.height // 4)), (i * 250, 0))
    for i, e in enumerate(("smile", "wow")): s = maestra(e); sh.alpha_composite(s.resize((s.width // 4, s.height // 4)), (1000 + i * 250, 0))
    for i, e in enumerate(("smile", "wow")): s = lola(e); sh.alpha_composite(s.resize((s.width // 4, s.height // 4)), (1500 + i * 250, 0))
    for i, im in enumerate((hoja_lolas(), hoja_nada(), hoja_nombres(), cubierta())): sh.alpha_composite(im.resize((im.width // 4, im.height // 4)), (i * 230, 300))
    sh.alpha_composite(cubo_fregona().resize((200, 400)), (1100, 300)); sh.alpha_composite(caramelo().resize((200, 120)), (1350, 300))
    sh.convert("RGB").save("tmp_dn4/sheet_art.jpg", quality=86)
    for n, bg in (("aula", aula()), ("pasillo", pasillo())): bg.convert("RGB").resize((270, 480)).save(f"tmp_dn4/bg_{n}.jpg")
