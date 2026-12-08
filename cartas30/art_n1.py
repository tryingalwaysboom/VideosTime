"""Arte de «La nota en la mochila» (Mateo style): Noa (5 años, coletas, jersey turquesa), mochila, cartera, reloj, fondos nuevos."""
import os, sys, math, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import art_m2 as M
from art_m2 import cel, cel_u, circ, star, svg, sky, face, neck, raster, OL, SK, SKS, SKH, W, H
HAIR, HAIRS, HAIRH = "#3b2a2e", "#241a1e", "#6e5058"
JER, JERS, JERH = "#38b9a8", "#25897c", "#7fe3d3"
def _pelo():
    sh = ['<path d="M222 440 Q198 252 330 208 Q400 180 470 208 Q602 252 578 440 Q562 384 520 350 Q470 370 420 346 Q370 370 320 350 Q272 374 240 424Z"/>',
          circ(178, 560, 58), circ(150, 650, 46), circ(622, 560, 58), circ(650, 650, 46), circ(400, 176, 34)]
    b = cel_u(sh, HAIR, HAIRS, HAIRH, -22, -12, 8)
    b += cel(circ(212, 486, 24), "#e2483b", "#b02c28", None, -4, -4, 5) + cel(circ(588, 486, 24), "#e2483b", "#b02c28", None, -4, -4, 5)
    return b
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
@lru_cache(None)
def noa(expr="neutral", mo=0):
    b = _cuerpo() + f'<g transform="translate(400,700) scale(1.18) translate(-400,-640)">{_cabeza()}{M._cara(expr, mo)}</g>'
    return raster(svg(800, 1000, b))
@lru_cache(None)
def noa_dormida():
    b = cel('<path d="M40 560 Q40 380 400 340 Q760 380 760 560 L760 720 L40 720Z"/>', "#7aa8ee", "#4f7cc8", "#a9c8ff", -40, -10, 8)
    for i in range(5): b += f'<path d="M{110+i*130} 420 Q{150+i*130} 470 {110+i*130} 520" stroke="#a9c8ff" stroke-width="8" fill="none"/>'
    b += f'<g transform="translate(400,270) scale(.78) translate(-400,-420)">{_cabeza()}{M._cara("blink", 0)}</g>'
    return raster(svg(800, 760, b))
@lru_cache(None)
def mochila(w=760, h=900):
    b = cel(f'<path d="M150 190 Q380 120 610 190 L650 800 Q380 850 110 800Z"/>', "#2f5fa8", "#1f4580", "#6c9be0", -30, -10, 9)
    b += f'<path d="M200 210 Q380 170 560 210 Q380 260 200 210Z" fill="#14264a" stroke="{OL}" stroke-width="8"/>'      # boca abierta
    b += cel('<path d="M190 520 Q380 490 570 520 L585 760 Q380 800 175 760Z"/>', "#2a528f", "#1c3a6a", "#5a86c8", -20, -6, 8)
    b += cel('<rect x="232" y="590" width="296" height="38" rx="10"/>', "#ffd23d", "#d6a415", "#fff09a", -6, -4, 6) + cel('<rect x="232" y="650" width="296" height="22" rx="8"/>', "#ffd23d", "#d6a415", None, -4, -3, 5)
    b += cel(circ(380, 130, 52), "none", "none", None, 0, 0, 0) if False else f'<path d="M300 150 Q380 40 460 150" stroke="{OL}" stroke-width="30" fill="none" stroke-linecap="round"/><path d="M300 150 Q380 40 460 150" stroke="#1f4580" stroke-width="16" fill="none" stroke-linecap="round"/>'
    b += cel(circ(610, 760, 30), "#e2483b", "#b02c28", "#ff8a7a", -4, -4, 6) + f'<path d="M610 730 L610 690" stroke="{OL}" stroke-width="8"/>'
    return raster(svg(w, h, b))
@lru_cache(None)
def cartera(w=760, h=520):
    b = cel(f'<rect x="20" y="40" width="{w-40}" height="{h-60}" rx="46"/>', "#8a5a3a", "#63391f", "#b98558", -30, -10, 9)
    b += f'<rect x="70" y="100" width="{w-140}" height="{h-180}" rx="30" fill="#8a2c3a" stroke="{OL}" stroke-width="8"/><path d="M110 {h-150} L{w-110} {h-150}" stroke="#c45a68" stroke-width="8" stroke-dasharray="20 14"/>'
    b += cel(f'<path d="M20 {h-120} Q{w/2} {h-70} {w-20} {h-120} L{w-20} {h-60} Q{w/2} {h-20} 20 {h-60}Z"/>', "#9a6a44", "#6e421f", "#c99a6c", -10, -6, 8)
    b += cel(circ(w/2, h-90, 30), "#ffd23d", "#d6a415", "#fff09a", -4, -4, 6)
    return raster(svg(w, h, b))
@lru_cache(None)
def reloj(h12=3, mn=0, r=260):
    s = 2 * r + 40; c = s / 2; b = cel(circ(c, c, r), "#fffaf0", "#e6dcc0", None, -16, -10, 9) + f'<circle cx="{c}" cy="{c}" r="{r-24}" fill="#fffdf6" stroke="{OL}" stroke-width="5"/>'
    for i in range(12):
        a = i * math.pi / 6; r0 = r - 60 if i % 3 == 0 else r - 46
        b += f'<path d="M{c+r0*math.sin(a):.1f} {c-r0*math.cos(a):.1f} L{c+(r-34)*math.sin(a):.1f} {c-(r-34)*math.cos(a):.1f}" stroke="{OL}" stroke-width="{10 if i%3==0 else 6}" stroke-linecap="round"/>'
    ah = (h12 % 12 + mn / 60) * math.pi / 6; am = mn * math.pi / 30
    b += f'<path d="M{c} {c} L{c+r*.5*math.sin(ah):.1f} {c-r*.5*math.cos(ah):.1f}" stroke="{OL}" stroke-width="16" stroke-linecap="round"/><path d="M{c} {c} L{c+r*.74*math.sin(am):.1f} {c-r*.74*math.cos(am):.1f}" stroke="{OL}" stroke-width="10" stroke-linecap="round"/>'
    b += f'<circle cx="{c}" cy="{c}" r="14" fill="#e2483b" stroke="{OL}" stroke-width="5"/>'
    return raster(svg(int(s), int(s), b))
def _estrellas(n, seed, y1):
    r = random.Random(seed); return "".join(f'<circle cx="{r.randint(20,1060)}" cy="{r.randint(40,y1)}" r="{r.choice([3,4,5,6])}" fill="#fff6c8" opacity=".85"/>' for _ in range(n))
@lru_cache(None)
def cocina():
    d = sky("w", [(0, "#232f5e"), (1, "#40508a")]) + sky("nt", [(0, "#0f1a44"), (1, "#27367a")]) + '<radialGradient id="lz"><stop offset="0" stop-color="#ffcf7a" stop-opacity=".55"/><stop offset="1" stop-color="#ffcf7a" stop-opacity="0"/></radialGradient>'
    b = '<rect width="1080" height="1920" fill="url(#w)"/>' + _estrellas(26, 3, 300)
    b += f'<rect x="100" y="340" width="440" height="560" rx="20" fill="url(#nt)" stroke="{OL}" stroke-width="9"/>' + _estrellas(14, 9, 100).replace('cy="', 'cy="').replace("<circle", "<circle transform='translate(110,350) scale(.4)'")
    b += '<circle cx="400" cy="520" r="66" fill="#fff3c4"/><circle cx="426" cy="504" r="58" fill="#27367a"/>'
    b += f'<path d="M320 340 L320 900 M100 620 L540 620" stroke="{OL}" stroke-width="9"/><rect x="80" y="896" width="480" height="34" rx="8" fill="#e8dcc8" stroke="{OL}" stroke-width="7"/>'
    b += cel('<rect x="700" y="640" width="320" height="26" rx="8"/>', "#b97a44", "#8e5528", "#d9a06c", -10, -4, 7)
    for (x, c1, c2, hh) in ((724, "#e2483b", "#b02c28", 120), (772, "#f2c84b", "#d1a532", 100), (820, "#6cc0cb", "#3b95a2", 130)): b += cel(f'<rect x="{x}" y="{640-hh}" width="42" height="{hh}" rx="5"/>', c1, c2, None, -8, -4, 6)
    b += '<circle cx="850" cy="840" r="400" fill="url(#lz)"/>'
    b += '<rect x="0" y="1480" width="1080" height="440" fill="#5b3f33"/>' + "".join(f'<path d="M0 {y} L1080 {y}" stroke="#46301f" stroke-width="4"/>' for y in range(1560, 1920, 80))
    b += cel('<rect x="60" y="1250" width="960" height="46" rx="12"/>', "#c98a4f", "#9a6330", "#e2ab76", -14, -6, 9) + cel('<rect x="110" y="1296" width="44" height="190" rx="8"/>', "#b97a44", "#8e5528", None, -8, 0, 7) + cel('<rect x="926" y="1296" width="44" height="190" rx="8"/>', "#b97a44", "#8e5528", None, -8, 0, 7)
    return raster(svg(W, H, b, d), 1)
@lru_cache(None)
def alba():
    d = sky("w", [(0, "#f9e2cf"), (1, "#f2cdb0")]) + sky("dw", [(0, "#8fc4f0"), (.6, "#ffcf9b"), (1, "#ff9f7a")])
    b = '<rect width="1080" height="1920" fill="url(#w)"/>'
    r = random.Random(6); b += "".join(f'<circle cx="{r.randint(10,1070)}" cy="{r.randint(60,1180)}" r="{r.randint(4,8)}" fill="#fff3e4" opacity=".6"/>' for _ in range(40))
    b += f'<rect x="560" y="300" width="420" height="520" rx="20" fill="url(#dw)" stroke="{OL}" stroke-width="9"/><path d="M770 300 L770 820 M560 560 L980 560" stroke="{OL}" stroke-width="9"/><circle cx="700" cy="720" r="70" fill="#fff0a8"/>'
    b += '<path d="M560 740 Q680 700 780 746 T980 736 L980 820 L560 820Z" fill="#7dae6c"/>' + f'<rect x="540" y="816" width="460" height="34" rx="8" fill="#fff6e8" stroke="{OL}" stroke-width="7"/>'
    b += cel('<path d="M540 280 Q580 540 552 820 L496 820 Q478 540 496 280Z"/>', "#ff9db6", "#d56d8a", "#ffc4d3", -14, 0, 7) + cel('<path d="M1000 280 Q960 540 988 820 L1044 820 Q1062 540 1044 280Z"/>', "#ff9db6", "#d56d8a", "#ffc4d3", -14, 0, 7)
    b += '<rect x="0" y="1260" width="1080" height="660" fill="#d9a877"/>' + "".join(f'<path d="M0 {y} L1080 {y}" stroke="#b9895a" stroke-width="4"/>' for y in range(1330, 1920, 84))
    b += '<ellipse cx="520" cy="1640" rx="470" ry="170" fill="#ef8fb0" stroke="#c46286" stroke-width="10"/><ellipse cx="520" cy="1640" rx="350" ry="115" fill="none" stroke="#fff0e4" stroke-width="12" stroke-dasharray="26 18"/>'
    b += cel('<rect x="-40" y="900" width="320" height="420" rx="30"/>', "#7aa8ee", "#4f7cc8", "#a9c8ff", -20, -8, 9) + cel('<rect x="-40" y="860" width="260" height="90" rx="40"/>', "#fffaf0", "#e6dcc0", None, -8, -6, 8)
    return raster(svg(W, H, b, d), 1)
# ---------------------------------------------------------------- la nota (letra torcida)
FD = M.FD; _F = {}
def _font(sz):
    if sz not in _F: _F[sz] = ImageFont.truetype(os.path.join(FD, "Andika-Bold.ttf"), sz)
    return _F[sz]
LINES = [("PAPÁ.", 150, 150), ("NO TRABAJES.", 310, 96), ("TE QERO", 470, 136)]
NW, NH = 860, 640
def _layout():
    rn = random.Random(21); out = []
    for li, (txt, y, sz) in enumerate(LINES):
        f = _font(sz); wd = [f.getlength(ch) for ch in txt]; tot = sum(wd); x = (NW - tot - (16 if 'Q' in txt else 0)) / 2 + 4 * li
        for ci, ch in enumerate(txt):
            if ch != " ": out.append(dict(ch=ch, x=x + wd[ci] / 2, y=y + rn.uniform(-12, 12), sz=sz, rot=rn.uniform(-11, 11), sc=rn.uniform(.9, 1.1), li=li, ci=ci))
            x += wd[ci] + (16 if ch == 'Q' else 0)
    return out
GL = _layout()
I_P = 0; I_Q = [i for i, g in enumerate(GL) if g["ch"] == "Q"][0]
@lru_cache(None)
def _hoja():
    im = Image.new("RGBA", (NW, NH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); OLc = (29, 22, 48, 255)
    d.rounded_rectangle((8, 8, NW - 8, NH - 8), 14, fill=(255, 253, 244, 255), outline=OLc, width=8)
    for y in range(70, NH - 30, 58): d.line((20, y, NW - 20, y), fill=(176, 208, 236, 255), width=3)
    for x in range(70, NW - 30, 58): d.line((x, 20, x, NH - 20), fill=(210, 228, 244, 255), width=2)
    d.line((70, 20, 70, NH - 20), fill=(236, 150, 150, 255), width=4)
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
        g = dict(ch="NOA", sz=78); t = Image.new("RGBA", (330, 150), (0, 0, 0, 0)); ImageDraw.Draw(t).text((165, 75), "NOA", font=_font(78), fill=INK, anchor="mm", stroke_width=3, stroke_fill=INK)
        m = Image.new("L", t.size, 0); ImageDraw.Draw(m).rectangle((0, 0, int(t.width * min(1, firma)), t.height), fill=255); from PIL import ImageChops; t.putalpha(ImageChops.multiply(t.getchannel("A"), m))
        im.alpha_composite(t.rotate(5, resample=Image.BICUBIC, expand=True), (NW - 470, 480))
    if heart > 0:
        hx, hy = NW - 100, 560; pts = [(hx + 40 * math.sin(t) ** 3, hy - 40 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in [k / 40 * 2 * math.pi for k in range(int(41 * heart))]]
        if len(pts) > 1: d.line(pts, fill=(232, 70, 104, 255), width=11, joint="curve")
    if tip_out is not None: tip_out.append(tip)
    return im
def _ring(d, cx, cy, rx, ry, p):
    pts = [(cx + rx * math.cos(a) * (1 + .05 * math.sin(a * 3)), cy + ry * math.sin(a) * (1 + .05 * math.cos(a * 2))) for a in [-1.3 + k / 40 * 7.2 for k in range(int(41 * p))]]
    if len(pts) > 1: d.line(pts, fill=(214, 64, 70, 240), width=9, joint="curve")
if __name__ == "__main__":
    os.makedirs("tmp_dn1", exist_ok=True)
    sh = Image.new("RGBA", (2400, 1300), (250, 240, 230, 255))
    for i, e in enumerate(("hope", "sad", "focus", "smile", "laugh")): s = noa(e, 0); sh.alpha_composite(s.resize((s.width // 4, s.height // 4)), (i * 400, 0))
    for i, im in enumerate((noa_dormida(), mochila(), cartera(), reloj(3, 0), reloj(6, 0))): sh.alpha_composite(im.resize((im.width // 4, im.height // 4)), (i * 460, 260))
    sh.alpha_composite(nota(1.0, 1.0, 1.0, 1, 1, 1).resize((600, 446)), (0, 640)); sh.alpha_composite(nota(.4).resize((600, 446)), (620, 640))
    sh.convert("RGB").save("tmp_dn1/sheet_art.jpg", quality=86)
    for n, bg in (("cocina", cocina()), ("alba", alba())): bg.convert("RGB").resize((360, 640)).save(f"tmp_dn1/bg_{n}.jpg")
