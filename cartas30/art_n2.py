"""Arte de «El cartel en la puerta»: Hugo (5 años), pasillo, cartel de cartón, cocina, tostada, cama, caja."""
import os, sys, math, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import art_m2 as M
from art_m2 import cel, cel_u, circ, star, svg, sky, face, neck, raster, OL, SK, SKS, SKH, W, H
HAIR, HAIRS, HAIRH = "#4a3022", "#2c1b12", "#7d563c"
JER, JERS, JERH = "#f08a3c", "#c4601e", "#ffb877"
def _pelo():
    sh = ['<path d="M226 430 Q206 252 330 214 Q400 192 470 214 Q594 252 574 430 Q552 360 508 330 Q470 356 420 326 Q372 352 322 332 Q272 360 246 410Z"/>', circ(430, 214, 36), circ(334, 232, 30)]
    return cel_u(sh, HAIR, HAIRS, HAIRH, -22, -12, 8)
def _cabeza():
    b = neck(362, 590, 76, 70) + face(400, 430, 165) + _pelo()
    b += '<ellipse cx="290" cy="520" rx="40" ry="24" fill="#f08a7a" opacity="0.45"/><ellipse cx="510" cy="520" rx="40" ry="24" fill="#f08a7a" opacity="0.45"/>'
    b += cel('<path d="M392 440 Q430 486 408 504 Q390 510 376 498 Q378 470 392 440Z"/>', SK, SKS, None, -8, -4, 5)
    return b
def _cuerpo():
    t = '<path d="M80 1000 L96 880 Q116 764 290 724 Q400 704 510 724 Q684 764 704 880 L720 1000Z"/>'
    b = cel(t, JER, JERS, JERH, -50, -8, 8)
    b += cel('<path d="M300 722 Q400 806 500 722 Q470 700 400 706 Q330 700 300 722Z"/>', "#fff6df", "#e6d7b0", None, -6, -4, 6)
    b += cel(circ(400, 930, 70), "#ffe08a", "#e0b84a", "#fff1b8", -8, -6, 6) + cel(circ(424, 920, 54), JER, JERS, None, -2, -2, 0)
    b += f'<path d="M120 900 Q112 960 116 1000 M680 900 Q688 960 684 1000" stroke="{JERS}" stroke-width="9" fill="none"/>'
    return b
from art_n1 import reloj, mochila
@lru_cache(None)
def hugo(expr="neutral", mo=0):
    b = _cuerpo() + f'<g transform="translate(400,700) scale(1.18) translate(-400,-640)">{_cabeza()}{M._cara(expr, mo)}</g>'
    return raster(svg(800, 1000, b))
@lru_cache(None)
def cama():
    b = cel('<ellipse cx="400" cy="250" rx="300" ry="130"/>', "#fffaf0", "#e6dcc0", None, -20, -8, 9)           # almohada
    b += cel('<path d="M170 250 Q190 120 400 110 Q610 120 630 250 Q560 200 400 200 Q240 200 170 250Z"/>', "#2c2a3a", "#1a1824", "#55516c", -14, -8, 8)  # pelo
    b += cel('<path d="M20 640 Q20 330 400 290 Q780 330 780 640 L780 760 L20 760Z"/>', "#b48cf0", "#8764c4", "#d9c0ff", -40, -10, 8)
    for i in range(5): b += f'<path d="M{110+i*145} 400 Q{150+i*145} 460 {110+i*145} 540" stroke="#d9c0ff" stroke-width="8" fill="none"/>'
    return raster(svg(800, 780, b))
@lru_cache(None)
def mesa():
    b = cel('<rect x="-20" y="120" width="1120" height="520" rx="30"/>', "#f2b2a0", "#c98574", "#ffd2c4", -30, -10, 9)
    for x in range(0, 1100, 110): b += f'<path d="M{x} 140 L{x+55} 640" stroke="#fff0ea" stroke-width="22" opacity=".55"/>'
    b += cel('<ellipse cx="540" cy="190" rx="300" ry="62"/>', "#ffffff", "#d7d7e2", None, -10, -4, 8) + '<ellipse cx="540" cy="186" rx="230" ry="40" fill="#f2f2f8"/>'
    return raster(svg(1080, 660, b))
@lru_cache(None)
def tostada():
    b = cel('<path d="M70 70 Q60 20 130 14 Q200 4 270 14 Q340 20 330 70 Q346 110 310 144 L90 144 Q54 110 70 70Z"/>', "#6b4a2a", "#3a2412", "#8b6236", -10, -6, 8)
    b += '<path d="M110 60 Q200 40 290 60 Q300 100 280 120 L120 120 Q100 100 110 60Z" fill="#2a1b10" opacity=".55"/>'
    return raster(svg(400, 170, b))
@lru_cache(None)
def caja(w=800, h=420):
    b = cel(f'<path d="M20 90 L{w-20} 90 L{w-60} {h-20} L60 {h-20}Z"/>', "#c99256", "#9a6a34", "#e2b27c", -20, -6, 9)
    b += f'<path d="M20 90 Q{w/2} 140 {w-20} 90 L{w-30} 60 Q{w/2} 110 30 60Z" fill="#a9763c" stroke="{OL}" stroke-width="8"/>'
    b += cel('<rect x="330" y="180" width="140" height="44" rx="12"/>', "#efe0bf", "#cdb98c", None, -6, -4, 6)
    return raster(svg(w, h, b))
def _pared(kind):
    if kind == "noche": return [(0, "#232f5e"), (1, "#40508a")], "#3b2f4a", "#2b2540", "#7b5a3c", "#5a3f26", "#161227"
    return [(0, "#fbe6c4"), (1, "#f6d3a3")], "#f0c590", "#e8b878", "#c98a4f", "#9a6330", "#d9a877"
@lru_cache(None)
def pasillo(kind="dia"):
    wall, _, _, door, doors, floor = _pared(kind)
    d = sky("w", wall); b = '<rect width="1080" height="1920" fill="url(#w)"/>'
    r = random.Random(4); b += "".join(f'<circle cx="{r.randint(10,1070)}" cy="{r.randint(60,1300)}" r="{r.randint(3,6)}" fill="#fff6e0" opacity="{.25 if kind=="dia" else .5}"/>' for _ in range(36))
    b += cel('<rect x="250" y="250" width="580" height="1240" rx="26"/>', "#e8dcc8" if kind == "dia" else "#4a4466", "#c9b999" if kind == "dia" else "#2f2a48", None, -16, -6, 9)
    b += cel('<rect x="300" y="300" width="480" height="1190" rx="18"/>', door, doors, "#e2ab76" if kind == "dia" else "#a5784f", -30, -10, 9)
    for (x, y, w, h) in ((340, 350, 400, 420), (340, 830, 400, 560)): b += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{doors}" opacity=".35" stroke="{OL}" stroke-width="6"/><rect x="{x+16}" y="{y+16}" width="{w-32}" height="{h-32}" rx="10" fill="{door}" stroke="{OL}" stroke-width="5"/>'
    b += cel(circ(716, 900, 32), "#ffd23d", "#d6a415", "#fff09a", -6, -6, 6) + f'<rect x="684" y="880" width="68" height="14" rx="7" fill="#d6a415" stroke="{OL}" stroke-width="5"/>'
    b += cel('<rect x="0" y="1490" width="1080" height="430"/>', floor, floor, None, 0, 0, 0) + f'<rect x="0" y="1470" width="1080" height="34" fill="{"#fff6e8" if kind=="dia" else "#6a6090"}" stroke="{OL}" stroke-width="6"/>'
    b += "".join(f'<path d="M0 {y} L1080 {y}" stroke="{"#b9895a" if kind=="dia" else "#0d0a1c"}" stroke-width="4"/>' for y in range(1580, 1920, 90))
    b += cel('<rect x="320" y="1530" width="440" height="110" rx="34"/>', "#ef8fb0", "#c46286", "#ffbad0", -12, -6, 7)
    if kind == "noche": b += '<rect x="250" y="1480" width="580" height="12" fill="#ffcf7a" opacity=".75"/>' + '<rect x="270" y="1490" width="540" height="20" fill="#ffcf7a" opacity=".25"/>'
    else: b += '<circle cx="880" cy="420" r="300" fill="#ffe9b8" opacity=".35"/>'
    b += f'<rect x="900" y="1000" width="140" height="470" rx="30" fill="{"#6dbd7a" if kind=="dia" else "#2f6e5a"}" stroke="{OL}" stroke-width="8"/><circle cx="970" cy="940" r="84" fill="{"#8fd98c" if kind=="dia" else "#3f8f72"}" stroke="{OL}" stroke-width="8"/>'
    return raster(svg(W, H, b, d), 1)
@lru_cache(None)
def cocina_dia():
    d = sky("w", [(0, "#fff0cf"), (1, "#ffdca5")]) + sky("dw", [(0, "#8fd0f4"), (1, "#ffe6a8")])
    b = '<rect width="1080" height="1920" fill="url(#w)"/>' + f'<rect x="130" y="260" width="460" height="560" rx="22" fill="url(#dw)" stroke="{OL}" stroke-width="9"/><path d="M360 260 L360 820 M130 540 L590 540" stroke="{OL}" stroke-width="9"/><circle cx="470" cy="420" r="70" fill="#fff6b0"/>'
    b += f'<rect x="110" y="816" width="500" height="34" rx="8" fill="#e8dcc8" stroke="{OL}" stroke-width="7"/>'
    b += cel('<rect x="680" y="300" width="300" height="360" rx="20"/>', "#fff7e8", "#e2d4b8", None, -10, -4, 8)
    for i, c in enumerate(("#e2483b", "#f2c84b", "#6cc0cb")): b += cel(circ(750 + i * 90, 520, 28), c, c, None, 0, 0, 0)
    b += '<rect x="0" y="1480" width="1080" height="440" fill="#d8a070"/>' + "".join(f'<path d="M0 {y} L1080 {y}" stroke="#b9895a" stroke-width="4"/>' for y in range(1560, 1920, 80))
    return raster(svg(W, H, b, d), 1)
# ---------------------------------------------------------------- la nota (letra torcida)
FD = M.FD; _F = {}
def _font(sz):
    if sz not in _F: _F[sz] = ImageFont.truetype(os.path.join(FD, "Andika-Bold.ttf"), sz)
    return _F[sz]
LINES = [("MAMÁ", 270, 150), ("DURMIENDO", 410, 98), ("SILENCIO", 560, 112)]
NW, NH = 860, 820
def _layout():
    rn = random.Random(21); out = []
    for li, (txt, y, sz) in enumerate(LINES):
        f = _font(sz); wd = [f.getlength(ch) for ch in txt]; tot = sum(wd); x = (NW - tot - 0) / 2 + 4 * li
        for ci, ch in enumerate(txt):
            if ch != " ": out.append(dict(ch=ch, x=x + wd[ci] / 2, y=y + rn.uniform(-12, 12), sz=sz, rot=rn.uniform(-11, 11), sc=rn.uniform(.9, 1.1), li=li, ci=ci))
            x += wd[ci] + 0
    return out
GL = _layout()
I_P = 0; I_Q = [i for i, g in enumerate(GL) if g["li"] == 2][0]
@lru_cache(None)
def _hoja():
    im = Image.new("RGBA", (NW, NH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); OLc = (29, 22, 48, 255)
    d.rounded_rectangle((8, 120, NW - 8, NH - 8), 22, fill=(222, 178, 124, 255), outline=OLc, width=8)
    for y in range(170, NH - 30, 26): d.line((22, y, NW - 22, y), fill=(206, 160, 106, 255), width=3)
    d.rounded_rectangle((8, 120, NW - 8, 150), 22, fill=(236, 196, 142, 255)); d.line((30, 148, NW - 30, 148), fill=(190, 146, 96, 255), width=4)
    for hx in (96, NW - 96):
        d.ellipse((hx - 22, 150 - 22, hx + 22, 150 + 22), fill=(255, 245, 225, 255), outline=OLc, width=6)
    for hx in (96, NW - 96): d.line((hx, 150, NW // 2, 12), fill=(234, 222, 196, 255), width=8)
    d.ellipse((NW // 2 - 14, -2, NW // 2 + 14, 26), fill=(150, 150, 164, 255), outline=OLc, width=5)
    return im
INK = (47, 111, 208, 255)
def _tile(g, flip=False):
    f = _font(g["sz"]); t = Image.new("RGBA", (g["sz"] * 2, g["sz"] * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.text((g["sz"], g["sz"]), g["ch"], font=f, fill=INK, anchor="mm", stroke_width=3, stroke_fill=INK)
    if flip: t = t.transpose(Image.FLIP_LEFT_RIGHT)
    return t
def nota(prog=1.0, fall=0.0, flip=0.0, circ_q=0.0, circ_p=0.0, heart=0.0, firma=0.0, tip_out=None):
    """prog 0..1 revela letra a letra (barrido). fall: la P se cae (0..1); flip: la Q se da la vuelta (0..1, 1 = al revés)."""
    im = _hoja().copy(); n = len(GL); tip = None
    for i, g in enumerate(GL):
        a = prog * n - i
        if a <= 0: continue
        rot = g["rot"]; flp = False
        if i == I_P: rot += 26 * fall
        if i == I_Q:
            wq = 1 - 2 * flip if flip < 1 else -1; flp = True if flip >= .5 else False
        t = _tile(g, flp if i == I_Q else False)
        if i == I_Q and 0 < flip < 1: t = t.resize((max(2, int(t.width * abs(math.cos(flip * math.pi)))), t.height))
        if i == I_Q and flip >= 1: t = _tile(g, True)
        if a < 1: m = Image.new("L", t.size, 0); ImageDraw.Draw(m).rectangle((0, 0, int(t.width * a), t.height), fill=255); al = t.getchannel("A"); from PIL import ImageChops; t.putalpha(ImageChops.multiply(al, m))
        t = t.rotate(-rot, resample=Image.BICUBIC, expand=True); s = g["sc"]; t = t.resize((int(t.width * s), int(t.height * s)), Image.BILINEAR)
        im.alpha_composite(t, (int(g["x"] - t.width / 2), int(g["y"] - t.height / 2 + (14 * fall if i == I_P else 0))))
        if a < 1: tip = (g["x"] - g["sz"] * .5 + g["sz"] * a, g["y"] + g["sz"] * .35)
    d = ImageDraw.Draw(im, "RGBA")
    if circ_q > 0: _ring(d, GL[I_Q]["x"], GL[I_Q]["y"] + 4, 96, 104, circ_q)
    if circ_p > 0: _ring(d, GL[I_P]["x"] + 4, GL[I_P]["y"] + 8, 80, 90, circ_p)
    if firma > 0:
        g = dict(ch="NOA", sz=78); t = Image.new("RGBA", (330, 150), (0, 0, 0, 0)); ImageDraw.Draw(t).text((165, 75), "HUGO", font=_font(78), fill=INK, anchor="mm", stroke_width=3, stroke_fill=INK)
        m = Image.new("L", t.size, 0); ImageDraw.Draw(m).rectangle((0, 0, int(t.width * min(1, firma)), t.height), fill=255); from PIL import ImageChops; t.putalpha(ImageChops.multiply(t.getchannel("A"), m))
        im.alpha_composite(t.rotate(5, resample=Image.BICUBIC, expand=True), (NW - 520, 640))
    if heart > 0:
        hx, hy = NW - 110, 700; pts = [(hx + 40 * math.sin(t) ** 3, hy - 40 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in [k / 40 * 2 * math.pi for k in range(int(41 * heart))]]
        if len(pts) > 1: d.line(pts, fill=(232, 70, 104, 255), width=11, joint="curve")
    if tip_out is not None: tip_out.append(tip)
    return im
def _ring(d, cx, cy, rx, ry, p):
    pts = [(cx + rx * math.cos(a) * (1 + .05 * math.sin(a * 3)), cy + ry * math.sin(a) * (1 + .05 * math.cos(a * 2))) for a in [-1.3 + k / 40 * 7.2 for k in range(int(41 * p))]]
    if len(pts) > 1: d.line(pts, fill=(214, 64, 70, 240), width=9, joint="curve")
if __name__ == "__main__":
    os.makedirs("tmp_dn2", exist_ok=True)
    sh = Image.new("RGBA", (2400, 1500), (250, 240, 230, 255))
    for i, e in enumerate(("neutral", "hope", "smile", "sad", "focus")): s = hugo(e, 0); sh.alpha_composite(s.resize((s.width // 4, s.height // 4)), (i * 300, 0))
    for i, im in enumerate((cama(), tostada(), caja(), reloj(2, 0))): sh.alpha_composite(im.resize((im.width // 4, im.height // 4)), (1550 + i * 200, 0))
    sh.alpha_composite(nota(1.0, 1.0, 1.0, 1, 1, 1, 1).resize((600, 572)), (0, 300)); sh.alpha_composite(nota(.4).resize((600, 572)), (640, 300))
    sh.alpha_composite(mesa().resize((540, 330)), (1300, 300))
    sh.convert("RGB").save("tmp_dn2/sheet_art.jpg", quality=86)
    for n, bg in (("dia", pasillo("dia")), ("noche", pasillo("noche")), ("cocina", cocina_dia())): bg.convert("RGB").resize((360, 640)).save(f"tmp_dn2/bg_{n}.jpg")
