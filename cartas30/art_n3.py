"""Arte de «El número en la mano»: Leo (6 años, rizos, sudadera verde), mano con número, móvil, doña Carmen, fachada, baño, salón."""
import os, sys, math, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import art_m2 as M
from art_m2 import cel, cel_u, circ, star, svg, sky, face, neck, raster, OL, SK, SKS, SKH, W, H
HAIR, HAIRS, HAIRH = "#2a1c16", "#150d0a", "#5a3d30"
JER, JERS, JERH = "#4fb86a", "#2f8a49", "#9be4ae"
DSK, DSKS = "#c98c63", "#a96d48"          # contorno de piel (no negro)
def _pelo():
    sh = ['<path d="M226 430 Q206 252 330 214 Q400 192 470 214 Q594 252 574 430 Q552 360 508 330 Q470 356 420 326 Q372 352 322 332 Q272 360 246 410Z"/>']
    for k in range(9):
        a = math.radians(196 + k * 148 / 8); sh.append(circ(400 + 178 * math.cos(a), 316 + 146 * math.sin(a), 44 + (7 if k % 2 else 0)))
    for (x, y, r) in ((232, 352, 36), (568, 352, 36), (300, 316, 38), (500, 316, 38)): sh.append(circ(x, y, r))
    return cel_u(sh, HAIR, HAIRS, HAIRH, -22, -12, 8)
def _cabeza():
    b = neck(362, 590, 76, 70) + face(400, 430, 165) + _pelo()
    b += '<ellipse cx="290" cy="520" rx="40" ry="24" fill="#f08a7a" opacity="0.45"/><ellipse cx="510" cy="520" rx="40" ry="24" fill="#f08a7a" opacity="0.45"/>'
    for (x, y) in ((340, 506), (366, 520), (434, 520), (460, 506), (352, 534), (448, 534)): b += f'<circle cx="{x}" cy="{y}" r="4.5" fill="#b9714f" opacity=".75"/>'
    b += cel('<path d="M392 440 Q430 486 408 504 Q390 510 376 498 Q378 470 392 440Z"/>', SK, SKS, None, -8, -4, 5)
    return b
def _cuerpo():
    t = '<path d="M80 1000 L96 880 Q116 764 290 724 Q400 704 510 724 Q684 764 704 880 L720 1000Z"/>'
    b = cel(t, JER, JERS, JERH, -50, -8, 8)
    b += cel('<path d="M300 722 Q400 806 500 722 Q470 700 400 706 Q330 700 300 722Z"/>', "#e8f6ea", "#bcd9c2", None, -6, -4, 6)
    b += cel('<path d="M250 900 Q400 860 550 900 L560 1000 L240 1000Z"/>', JERS, "#1f6a36", None, -8, -4, 7)             # bolsillo canguro
    b += f'<path d="M370 740 L366 850 M430 740 L434 850" stroke="#e8f6ea" stroke-width="9" stroke-linecap="round"/>'
    return b
@lru_cache(None)
def leo(expr="neutral", mo=0):
    b = _cuerpo() + f'<g transform="translate(400,700) scale(1.18) translate(-400,-640)">{_cabeza()}{M._cara(expr, mo)}</g>'
    return raster(svg(800, 1000, b))
# ---------------------------------------------------------------- mano (dorso, derecha, pulgar a la izquierda) — estructura anatómica
HAND = dict(wrist=((140, 560), (272, 560)), palm=[(140, 560), (272, 560), (304, 400), (292, 350), (150, 336), (122, 420)],
            fingers={"indice": ((158, 346), (150, 190), 40), "medio": ((205, 338), (207, 150), 42), "anular": ((250, 342), (262, 178), 40), "menique": ((290, 362), (312, 262), 34)},
            pulgar=[((128, 490), (74, 424), 46), ((74, 424), (88, 346), 42)])
def _hand_svg():
    D, Sd = "#e9b88f", "#cf9468"
    def line(p, q, w, c): return f'<path d="M{p[0]} {p[1]} L{q[0]} {q[1]}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'
    pal = " ".join(f"{x},{y}" for x, y in HAND["palm"])
    out = f'<polygon points="{pal}" fill="{DSKS}" stroke="{DSKS}" stroke-width="22" stroke-linejoin="round"/>'
    for k, (a, b, w) in HAND["fingers"].items(): out += line(a, b, w + 12, DSKS)
    for a, b, w in HAND["pulgar"]: out += line(a, b, w + 12, DSKS)
    out += f'<polygon points="{pal}" fill="{D}" stroke="{D}" stroke-width="14" stroke-linejoin="round"/>'
    for k, (a, b, w) in HAND["fingers"].items(): out += line(a, b, w, D)
    for a, b, w in HAND["pulgar"]: out += line(a, b, w, D)
    out += f'<path d="M146 560 Q130 440 128 424" stroke="{Sd}" stroke-width="16" fill="none" opacity=".35" stroke-linecap="round"/><path d="M262 556 Q292 440 300 380" stroke="{Sd}" stroke-width="14" fill="none" opacity=".3" stroke-linecap="round"/>'
    for k, (a, b, w) in HAND["fingers"].items():
        t = (b[0] + (a[0] - b[0]) * .04, b[1] + (a[1] - b[1]) * .05); out += f'<ellipse cx="{t[0]:.0f}" cy="{t[1] + 14:.0f}" rx="{w * .3:.0f}" ry="{w * .36:.0f}" fill="#f6d6bd" opacity=".9"/>'
        m = (a[0] + (b[0] - a[0]) * .42, a[1] + (b[1] - a[1]) * .42); out += f'<path d="M{m[0] - w * .3:.0f} {m[1]:.0f} Q{m[0]:.0f} {m[1] - 6:.0f} {m[0] + w * .3:.0f} {m[1]:.0f}" stroke="{Sd}" stroke-width="3.5" fill="none" opacity=".5"/>'
    out += f'<path d="M150 338 Q205 322 292 352" stroke="{Sd}" stroke-width="5" fill="none" opacity=".45"/><rect x="128" y="560" width="156" height="40" fill="{D}" stroke="{DSKS}" stroke-width="0"/>'
    return out
@lru_cache(None)
def mano_base():
    return raster(svg(420, 620, _hand_svg()), 2)
_FC = {}
def _caveat(sz):
    if sz not in _FC: _FC[sz] = ImageFont.truetype(os.path.join(M.FD, "Caveat.ttf"), sz)
    return _FC[sz]
NUM = ("612", "345", "678"); INK = (38, 70, 170, 255)
def mano(prog=1.0, tip_out=None):
    """mano con el número en el dorso; prog 0..1 escribe dígito a dígito (devuelve imagen 420x620 a 2x). tip_out recibe la punta del rotulador."""
    im = mano_base().copy(); d = ImageDraw.Draw(im); n = sum(len(s) for s in NUM); done = prog * n; k = 0; tip = None
    for li, s in enumerate(NUM):
        f = _caveat(150); y = (372 + li * 62) * 2
        for ci, ch in enumerate(s):
            if done <= k: break
            a = min(1, done - k); x = (176 + ci * 34 + (li % 2) * 4) * 2
            t = Image.new("RGBA", (200, 220), (0, 0, 0, 0)); ImageDraw.Draw(t).text((100, 110), ch, font=f, fill=INK, anchor="mm", stroke_width=4, stroke_fill=INK)
            if a < 1: m = Image.new("L", t.size, 0); ImageDraw.Draw(m).rectangle((0, 0, int(200 * a), 220), fill=255); t.putalpha(Image.composite(t.getchannel("A"), Image.new("L", t.size, 0), m)); tip = (x - 100 + 200 * a, y + 40)
            t = t.rotate(-6 + 4 * (ci % 2), resample=Image.BICUBIC); im.alpha_composite(t, (int(x - 100), int(y - 110)))
            k += 1
    if tip_out is not None: tip_out.append(tip)
    return im
# ---------------------------------------------------------------- móvil
@lru_cache(None)
def movil_base(w=420, h=860):
    b = cel(f'<rect x="20" y="20" width="{w-40}" height="{h-40}" rx="56"/>', "#2b2f3d", "#161923", "#4a5066", -10, -8, 9)
    b += f'<rect x="46" y="60" width="{w-92}" height="{h-120}" rx="34" fill="#0f1424"/><rect x="{w/2-50}" y="72" width="100" height="18" rx="9" fill="#2b2f3d"/>'
    return raster(svg(w, h, b), 2)
def movil(modo="marcar", digits=0, T=0.0, nombre="", ring=0.0):
    im = movil_base().copy(); d = ImageDraw.Draw(im); w, h = im.size; sc = 2
    F = lambda s: ImageFont.truetype(os.path.join(M.FD, "Anton-Regular.ttf"), int(s * sc))
    if modo == "marcar":
        txt = "612345678"[:digits]; txt = " ".join([txt[:3], txt[3:6], txt[6:]]).strip()
        d.text((w / 2, 190 * sc // 2 + 20), txt, font=F(44), fill=(255, 255, 255, 255), anchor="mm")
        for i in range(12):
            r, c = divmod(i, 3); cx = (210 - 86 + c * 86) * sc / 1.0 / 1; cy = (300 + r * 92) * sc / 1.0 / 1
            cx = w / 2 + (c - 1) * 150; cy = 400 + r * 150
            col = (62, 70, 100, 255)
            d.ellipse((cx - 56, cy - 56, cx + 56, cy + 56), fill=col); d.text((cx, cy), "123456789*0#"[i], font=F(38), fill=(235, 240, 255, 255), anchor="mm")
        d.ellipse((w / 2 - 62, 400 + 4 * 150 - 62 + 4, w / 2 + 62, 400 + 4 * 150 + 62 + 4), fill=(58, 190, 96, 255))
    else:
        d.text((w / 2, 190), nombre or "Llamando…", font=F(44), fill=(255, 255, 255, 255), anchor="mm")
        d.ellipse((w / 2 - 110, 520 - 110, w / 2 + 110, 520 + 110), fill=(62, 70, 100, 255)); d.text((w / 2, 520), "?", font=F(120), fill=(255, 214, 84, 255), anchor="mm")
        for i in range(3):
            rr = 130 + 70 * ((T * 1.4 + i / 3) % 1.0); a = int(190 * (1 - ((T * 1.4 + i / 3) % 1.0))) if ring else 0
            d.ellipse((w / 2 - rr, 520 - rr, w / 2 + rr, 520 + rr), outline=(120, 200, 255, a), width=8)
        d.ellipse((w / 2 - 62, 1380 - 62, w / 2 + 62, 1380 + 62), fill=(232, 72, 72, 255)); d.text((w / 2, 1380), "✕", font=F(46), fill=(255, 255, 255, 255), anchor="mm") if False else None
    im.info["q"] = 2; return im
@lru_cache(None)
def telefono_fijo(w=440, h=520):
    b = cel(f'<rect x="30" y="250" width="{w-60}" height="230" rx="46"/>', "#f2ece0", "#cfc5ae", "#fffaf0", -12, -6, 9)
    b += cel(f'<path d="M40 190 Q{w/2} 80 {w-40} 190 L{w-40} 250 Q{w/2} 190 40 250Z"/>', "#e8483b", "#b02c28", "#ff8a7a", -8, -6, 9)
    b += "".join(cel(circ(100 + c * 80, 330 + r * 62, 22), "#fff", "#ddd", None, -2, -2, 5) for r in range(2) for c in range(4))
    return raster(svg(w, h, b), 2)
# ---------------------------------------------------------------- doña Carmen
HAIR2, HAIR2S = "#eceaf0", "#bdb9c8"
@lru_cache(None)
def carmen(expr="smile", mo=0):
    b = cel('<path d="M80 1000 L96 880 Q116 764 290 724 Q400 704 510 724 Q684 764 704 880 L720 1000Z"/>', "#b48cf0", "#8764c4", "#d9c0ff", -50, -8, 8)
    b += cel('<path d="M300 722 Q400 806 500 722 Q470 700 400 706 Q330 700 300 722Z"/>', "#fff6df", "#e6d7b0", None, -6, -4, 6)
    for y in (800, 860, 920): b += f'<circle cx="400" cy="{y}" r="11" fill="#fff1c8" stroke="{OL}" stroke-width="5"/>'
    pelo = ['<path d="M226 440 Q204 262 330 216 Q400 194 470 216 Q596 262 574 440 Q550 370 506 338 Q470 360 420 334 Q372 358 322 338 Q274 366 250 420Z"/>', circ(400, 160, 52), circ(346, 190, 34), circ(454, 190, 34)]
    cab = neck(362, 590, 76, 70) + face(400, 430, 165) + cel_u(pelo, HAIR2, HAIR2S, "#ffffff", -20, -10, 8)
    cab += '<ellipse cx="290" cy="520" rx="38" ry="22" fill="#f08a7a" opacity="0.38"/><ellipse cx="510" cy="520" rx="38" ry="22" fill="#f08a7a" opacity="0.38"/>'
    cab += f'<path d="M296 360 Q330 346 360 360 M440 360 Q470 346 504 360" stroke="#b9714f" stroke-width="5" fill="none" opacity=".6"/>'
    cab += cel('<path d="M392 440 Q430 486 408 504 Q390 510 376 498 Q378 470 392 440Z"/>', SK, SKS, None, -8, -4, 5)
    g = f'<circle cx="336" cy="438" r="46" fill="#cde7f7" fill-opacity=".35" stroke="#4a3b30" stroke-width="9"/><circle cx="464" cy="438" r="46" fill="#cde7f7" fill-opacity=".35" stroke="#4a3b30" stroke-width="9"/><path d="M382 436 Q400 424 418 436" stroke="#4a3b30" stroke-width="8" fill="none"/>'
    return raster(svg(800, 1000, b + f'<g transform="translate(400,700) scale(1.18) translate(-400,-640)">{cab}{M._cara(expr, mo)}{g}</g>'))
# ---------------------------------------------------------------- fondos
def _bgs(s, d=""): return raster(svg(W, H, s, d), 1)
@lru_cache(None)
def fachada(noche=False):
    top, bot = ("#1c2552", "#4a5a9a") if noche else ("#a8d8f6", "#fff0cf")
    d = sky("sk", [(0, top), (1, bot)]); b = '<rect width="1080" height="1920" fill="url(#sk)"/>'
    rn = random.Random(5)
    if noche: b += "".join(f'<circle cx="{rn.randint(10,1070)}" cy="{rn.randint(20,420)}" r="{rn.choice([3,4,5])}" fill="#fff6c8"/>' for _ in range(30)) + '<circle cx="880" cy="190" r="62" fill="#fff3c4"/>'
    b += cel('<rect x="130" y="330" width="820" height="1360" rx="12"/>', "#e0a98a", "#b57c5e", "#f2c9ae", -26, -8, 10)
    b += cel('<rect x="100" y="300" width="880" height="56" rx="10"/>', "#8e5a44", "#6a3d2c", None, -8, -4, 8)
    for r in range(5):
        for c in range(3):
            x = 200 + c * 250; y = 400 + r * 224; lit = (r == 1 and c == 1) or (noche and (r + c) % 3 == 0)
            b += f'<rect x="{x}" y="{y}" width="170" height="150" rx="10" fill="{"#ffd98a" if lit else ("#2a3560" if noche else "#9fcdf0")}" stroke="{OL}" stroke-width="8"/><path d="M{x+85} {y} L{x+85} {y+150} M{x} {y+75} L{x+170} {y+75}" stroke="{OL}" stroke-width="6"/><rect x="{x-14}" y="{y+150}" width="198" height="20" rx="6" fill="#c9926f" stroke="{OL}" stroke-width="6"/>'
    b += cel('<rect x="430" y="1480" width="220" height="210" rx="16"/>', "#6e4a35", "#4a2f20", "#96704f", -12, -6, 9) + f'<circle cx="620" cy="1590" r="12" fill="#ffd23d" stroke="{OL}" stroke-width="5"/>'
    b += '<rect x="0" y="1690" width="1080" height="230" fill="#7f8a96"/>' + "".join(f'<path d="M0 {y} L1080 {y}" stroke="#66717d" stroke-width="5"/>' for y in (1760, 1840))
    return _bgs(b, d)
@lru_cache(None)
def bano():
    d = sky("w", [(0, "#d7f0f4"), (1, "#bfe3ea")]); b = '<rect width="1080" height="1920" fill="url(#w)"/>'
    for y in range(0, 1300, 120):
        for x in range(0, 1080, 120): b += f'<rect x="{x}" y="{y}" width="120" height="120" fill="none" stroke="#a9d3dc" stroke-width="4"/>'
    b += cel('<rect x="640" y="260" width="320" height="400" rx="26"/>', "#f3fbff", "#b8d6e0", "#ffffff", -14, -8, 9) + '<rect x="670" y="290" width="260" height="340" rx="14" fill="#cfeaf6" stroke="#6aa0b4" stroke-width="6"/>'
    b += cel('<rect x="80" y="1100" width="920" height="60" rx="22"/>', "#ffffff", "#cfd8dc", None, -10, -4, 9) + cel('<path d="M200 1100 Q540 1230 880 1100 L840 1000 L240 1000Z"/>', "#f4fbff", "#c4dbe6", "#ffffff", -16, -6, 9)
    b += cel('<rect x="500" y="860" width="40" height="150" rx="14"/>', "#c8d2da", "#9aa7b2", None, -6, -2, 7) + cel('<path d="M470 860 Q520 800 580 860 L580 880 L470 880Z"/>', "#c8d2da", "#9aa7b2", None, -6, -2, 7)
    b += cel('<rect x="0" y="1260" width="1080" height="660"/>', "#e9d9b8", "#cdb98a", None, 0, 0, 0) + "".join(f'<path d="M0 {y} L1080 {y}" stroke="#cdb98a" stroke-width="4"/>' for y in range(1340, 1920, 90))
    return _bgs(b, d)
@lru_cache(None)
def salon_noche():
    d = sky("w", [(0, "#232f5e"), (1, "#3c4a88")]); b = '<rect width="1080" height="1920" fill="url(#w)"/>'
    rn = random.Random(2); b += "".join(f'<circle cx="{rn.randint(10,1070)}" cy="{rn.randint(40,700)}" r="{rn.choice([3,4,5])}" fill="#fff6c8" opacity=".8"/>' for _ in range(24))
    b += f'<rect x="120" y="260" width="420" height="560" rx="20" fill="#16204a" stroke="{OL}" stroke-width="9"/><path d="M330 260 L330 820 M120 540 L540 540" stroke="{OL}" stroke-width="9"/><circle cx="420" cy="440" r="56" fill="#fff3c4"/><circle cx="440" cy="426" r="48" fill="#16204a"/>'
    b += cel('<rect x="560" y="1060" width="460" height="300" rx="60"/>', "#d77a8a", "#a8505f", "#f0a0ae", -24, -8, 10) + cel('<rect x="520" y="1280" width="540" height="140" rx="46"/>', "#c4687a", "#964050", None, -12, -6, 9)
    b += cel('<rect x="170" y="1230" width="26" height="240" rx="8"/>', "#8e5a44", "#6a3d2c", None, -6, 0, 7) + cel('<path d="M120 1240 L250 1240 L226 1130 L144 1130Z"/>', "#ffe08a", "#e0b84a", "#fff1b8", -6, -4, 8) + '<circle cx="185" cy="1180" r="300" fill="#ffd98a" opacity=".12"/>'
    b += '<rect x="0" y="1470" width="1080" height="450" fill="#3a2b4a"/>' + "".join(f'<path d="M0 {y} L1080 {y}" stroke="#2b1f38" stroke-width="4"/>' for y in range(1550, 1920, 80))
    return _bgs(b, d)
@lru_cache(None)
def comedor_carmen():
    d = sky("w", [(0, "#ffe6c4"), (1, "#f8cf9c")]); b = '<rect width="1080" height="1920" fill="url(#w)"/>'
    b += f'<rect x="590" y="240" width="380" height="520" rx="20" fill="#ffe9a8" stroke="{OL}" stroke-width="9"/><path d="M780 240 L780 760 M590 500 L970 500" stroke="{OL}" stroke-width="9"/>'
    b += cel('<rect x="90" y="300" width="330" height="240" rx="14"/>', "#fff7e8", "#e2d4b8", None, -8, -4, 8) + '<circle cx="255" cy="420" r="86" fill="#fff" stroke="#4a3b30" stroke-width="8"/><path d="M255 420 L255 368 M255 420 L296 436" stroke="#4a3b30" stroke-width="9" stroke-linecap="round"/>'
    b += cel('<rect x="60" y="1180" width="960" height="60" rx="20"/>', "#a96d48", "#7e4a2c", "#c88b62", -14, -6, 9) + cel('<rect x="130" y="1240" width="50" height="320" rx="10"/>', "#8e5a44", "#6a3d2c", None, -8, 0, 7) + cel('<rect x="900" y="1240" width="50" height="320" rx="10"/>', "#8e5a44", "#6a3d2c", None, -8, 0, 7)
    b += '<ellipse cx="540" cy="1170" rx="230" ry="26" fill="#fff6e8" stroke="#d6c4a0" stroke-width="6"/>'
    b += '<rect x="0" y="1560" width="1080" height="360" fill="#c99a6c"/>' + "".join(f'<path d="M0 {y} L1080 {y}" stroke="#a97c50" stroke-width="4"/>' for y in range(1640, 1920, 80))
    return _bgs(b, d)
@lru_cache(None)
def salon_dia():
    d = sky("w", [(0, "#ffeccb"), (1, "#fbd9a6")]) + sky("dw", [(0, "#8fd0f4"), (1, "#ffe6a8")]); b = '<rect width="1080" height="1920" fill="url(#w)"/>'
    b += f'<rect x="120" y="260" width="420" height="560" rx="20" fill="url(#dw)" stroke="{OL}" stroke-width="9"/><path d="M330 260 L330 820 M120 540 L540 540" stroke="{OL}" stroke-width="9"/><circle cx="420" cy="420" r="60" fill="#fff6b0"/>'
    b += cel('<rect x="560" y="1060" width="460" height="300" rx="60"/>', "#6cc0cb", "#3b95a2", "#a6e6ee", -24, -8, 10) + cel('<rect x="520" y="1280" width="540" height="140" rx="46"/>', "#58aab6", "#2e8290", None, -12, -6, 9)
    b += cel('<rect x="640" y="300" width="300" height="220" rx="12"/>', "#fff7e8", "#e2d4b8", None, -8, -4, 8) + '<circle cx="740" cy="410" r="40" fill="#ef8fb0"/><circle cx="840" cy="410" r="40" fill="#f2c84b"/>'
    b += '<rect x="0" y="1470" width="1080" height="450" fill="#d8a070"/>' + "".join(f'<path d="M0 {y} L1080 {y}" stroke="#b9895a" stroke-width="4"/>' for y in range(1550, 1920, 80))
    return _bgs(b, d)
if __name__ == "__main__":
    os.makedirs("tmp_dn3", exist_ok=True)
    sh = Image.new("RGBA", (2400, 1300), (250, 240, 230, 255))
    for i, e in enumerate(("neutral", "hope", "smile", "wow")): s = leo(e, 0); sh.alpha_composite(s.resize((s.width // 4, s.height // 4)), (i * 300, 0))
    s = carmen("smile"); sh.alpha_composite(s.resize((s.width // 4, s.height // 4)), (1200, 0))
    m = mano(1.0); sh.alpha_composite(m.resize((m.width // 2, m.height // 2)), (1500, 0))
    mv = movil("marcar", 9); sh.alpha_composite(mv.resize((mv.width // 3, mv.height // 3)), (1900, 0))
    t = telefono_fijo(); sh.alpha_composite(t.resize((t.width // 4, t.height // 4)), (1500, 640))
    mm = mano(0.5); sh.alpha_composite(mm.resize((mm.width // 3, mm.height // 3)), (1700, 640))
    sh.convert("RGB").save("tmp_dn3/sheet_art.jpg", quality=86)
    for n, bg in (("fachada", fachada()), ("bano", bano()), ("salon", salon_noche()), ("carmen", comedor_carmen())): bg.convert("RGB").resize((270, 480)).save(f"tmp_dn3/bg_{n}.jpg")
