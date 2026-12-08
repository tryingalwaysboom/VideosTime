"""Arte de «La carta al cielo» al estilo Mateo: personajes y objetos planos con contorno grueso (cel-shading), fondos ilustrados limpios.
SVG -> PNG con Chromium (cache en layers_m2/). Sprites a 2x (devuelven imagen 2x), fondos a 1x (1080x1920)."""
import os, sys, re, math, random, hashlib, importlib.util
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); LAY = os.path.join(HERE, "layers_m2"); os.makedirs(LAY, exist_ok=True)
sys.path.insert(0, os.path.join(HERE, "..", "club-pov"))
from art2 import cel, svg, sky, eye, face, neck, SK, SKS, SKH, OL   # noqa: E402
_sp = importlib.util.spec_from_file_location("mateo_art", os.path.join(HERE, "..", "mateo-pov", "art.py")); MA = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(MA)
FD = os.path.join(HERE, "..", "mateo-pov", "fonts")
FONT_CSS = (f"@font-face{{font-family:Anton;src:url(file://{FD}/Anton-Regular.ttf)}}@font-face{{font-family:Caveat;font-weight:700;src:url(file://{FD}/Caveat.ttf)}}"
            f"@font-face{{font-family:Andika;font-weight:700;src:url(file://{FD}/Andika-Bold.ttf)}}")
W, H = 1080, 1920
_BR = {}
def raster(s, scale=2):
    """SVG -> PIL RGBA (con cache en disco por hash)."""
    key = hashlib.md5((s + str(scale)).encode()).hexdigest()[:16]; fp = os.path.join(LAY, key + ".png")
    if not os.path.exists(fp):
        from playwright.sync_api import sync_playwright
        w, h = map(int, re.search(r'width="(\d+)" height="(\d+)"', s).groups())
        with sync_playwright() as p:
            br = p.chromium.launch(); pg = br.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
            hp = os.path.join(LAY, "_tmp_%d.html" % os.getpid()); open(hp, "w").write(f"<html><head><style>{FONT_CSS} html,body{{margin:0;background:transparent;overflow:hidden}}</style></head><body>{s}</body></html>")
            pg.goto("file://" + hp); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(150); pg.screenshot(path=fp + ".tmp.png", omit_background=True); pg.close(); br.close(); os.remove(hp)
        os.rename(fp + ".tmp.png", fp)
    im = Image.open(fp).convert("RGBA"); im.info["q"] = scale; return im

# ---------------------------------------------------------------- utilidades de dibujo
_u = [0]
def cel_u(shapes, fill, shade, hi=None, dx=-26, dy=-12, ow=8):
    """Unión de varias formas con un solo contorno grueso y sombreado cel."""
    _u[0] += 1; i = f"u{_u[0]}"
    body = "".join(shapes)
    def paint(col, extra=""): return "".join(re.sub(r"\s*/>$", f' fill="{col}"{extra}/>', s.strip()) for s in shapes)
    out = f'<g stroke="{OL}" stroke-width="{ow*2}" stroke-linejoin="round" fill="{OL}">{body}</g>'
    out += f'<clipPath id="{i}">{body}</clipPath><g clip-path="url(#{i})">{paint(shade)}<g transform="translate({dx},{dy})">{paint(fill)}</g>'
    if hi: out += f'<g transform="translate({dx*2.2},{dy*2.2})" opacity=".5">{paint(hi)}</g><g transform="translate({dx*1.4},{dy*1.4})">{paint(fill)}</g>'
    return out + '</g>'
def circ(x, y, r): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}"/>'
def star(cx, cy, R, r=None, n=5):
    r = r or R * .45; pts = []
    for k in range(n * 2): a = -math.pi / 2 + k * math.pi / n; rr = R if k % 2 == 0 else r; pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}"/>'

# ---------------------------------------------------------------- Emi (4 años): pelo rizado caramelo, jersey mostaza
HAIR, HAIRS, HAIRH = "#b4692b", "#86481a", "#dc9650"
JER, JERS, JERH = "#f2b63e", "#d38f22", "#ffd57a"
def _pelo():
    sh = ['<path d="M222 440 Q198 252 330 208 Q400 180 470 208 Q602 252 578 440 Q562 352 520 320 Q470 346 420 324 Q370 350 320 320 Q272 346 240 404Z"/>']
    for k in range(9):
        a = math.radians(196 + k * 148 / 8); sh.append(circ(400 + 186 * math.cos(a), 318 + 150 * math.sin(a), 46 + (6 if k % 2 else 0)))
    for (x, y, r) in ((226, 360, 38), (574, 360, 38), (300, 318, 40), (360, 330, 34), (440, 326, 34), (504, 318, 40)): sh.append(circ(x, y, r))
    sh.append(circ(402, 168, 36)); sh.append(circ(436, 152, 22))       # remolino rizado arriba
    return cel_u(sh, HAIR, HAIRS, HAIRH, -24, -12, 8)
def _cabeza_emi():
    b = neck(362, 590, 76, 70) + face(400, 430, 165) + _pelo()
    b += '<ellipse cx="290" cy="520" rx="40" ry="24" fill="#f08a7a" opacity="0.45"/><ellipse cx="510" cy="520" rx="40" ry="24" fill="#f08a7a" opacity="0.45"/>'
    b += cel('<path d="M392 440 Q430 486 408 504 Q390 510 376 498 Q378 470 392 440Z"/>', SK, SKS, None, -8, -4, 5)
    return b
OJOS_ABAJO = (f'<ellipse cx="336" cy="436" rx="32" ry="26" fill="#fff" stroke="{OL}" stroke-width="4"/><circle cx="338" cy="446" r="19" fill="#4a3424"/><circle cx="338" cy="446" r="10" fill="{OL}"/>'
              f'<ellipse cx="464" cy="436" rx="32" ry="26" fill="#fff" stroke="{OL}" stroke-width="4"/><circle cx="466" cy="446" r="19" fill="#4a3424"/><circle cx="466" cy="446" r="10" fill="{OL}"/>'
              '<path d="M298 418 L374 422" stroke="#f3c29b" stroke-width="22"/><path d="M426 422 L502 418" stroke="#f3c29b" stroke-width="22"/>')
BOCA_LENGUA = ('<path d="M366 556 Q400 574 434 556" stroke="#1d1630" stroke-width="9" fill="none" stroke-linecap="round"/>'
               '<path d="M408 562 Q436 566 438 590 Q434 610 414 606 Q400 596 408 562Z" fill="#e2707a" stroke="#1d1630" stroke-width="6"/>')
OJOS_SUSTO = (f'<ellipse cx="336" cy="430" rx="38" ry="36" fill="#fff" stroke="{OL}" stroke-width="4"/><circle cx="336" cy="430" r="20" fill="#4a3424"/><circle cx="336" cy="430" r="10" fill="{OL}"/><circle cx="345" cy="420" r="7" fill="#fff"/>'
              f'<ellipse cx="464" cy="430" rx="38" ry="36" fill="#fff" stroke="{OL}" stroke-width="4"/><circle cx="464" cy="430" r="20" fill="#4a3424"/><circle cx="464" cy="430" r="10" fill="{OL}"/><circle cx="473" cy="420" r="7" fill="#fff"/>')
def _cara(expr, mo):
    ce = {"hope": "timido", "sad": "triste", "cry": "triste", "focus": "enojado", "smile": "feliz", "laugh": "feliz", "wow": "feliz", "neutral": "neutral", "blink": "neutral", "angry": "enojado"}[expr]
    if expr == "hope":   oj = MA._ojos("timido")
    elif expr == "sad":  oj = MA._ojos("neutral") + '<path d="M306 456 Q336 472 366 456" stroke="#8fd0ff" stroke-width="10" fill="none" stroke-linecap="round" opacity=".9"/><path d="M434 456 Q464 472 494 456" stroke="#8fd0ff" stroke-width="10" fill="none" stroke-linecap="round" opacity=".9"/>'
    elif expr == "cry":  oj = MA._ojos("neutral") + '<path d="M306 456 Q336 474 366 456" stroke="#8fd0ff" stroke-width="12" fill="none" stroke-linecap="round"/><path d="M434 456 Q464 474 494 456" stroke="#8fd0ff" stroke-width="12" fill="none" stroke-linecap="round"/>'
    elif expr == "focus": oj = OJOS_ABAJO
    elif expr in ("smile", "laugh"): oj = MA._ojos("feliz")
    elif expr == "wow":  oj = OJOS_SUSTO
    elif expr == "blink": oj = ('<path d="M300 440 Q336 462 372 440" stroke="#1d1630" stroke-width="10" fill="none" stroke-linecap="round"/><path d="M428 440 Q464 462 500 440" stroke="#1d1630" stroke-width="10" fill="none" stroke-linecap="round"/>')
    else: oj = MA._ojos("neutral")
    if mo == 1: bo = '<ellipse cx="400" cy="568" rx="26" ry="15" fill="#7a1e2c" stroke="#1d1630" stroke-width="6"/>'
    elif mo == 2: bo = '<path d="M358 548 Q400 558 442 548 Q438 608 400 612 Q362 608 358 548Z" fill="#7a1e2c" stroke="#1d1630" stroke-width="8"/><ellipse cx="400" cy="598" rx="22" ry="10" fill="#e2707a"/>'
    elif expr == "focus": bo = BOCA_LENGUA
    elif expr == "wow": bo = '<ellipse cx="400" cy="574" rx="20" ry="26" fill="#7a1e2c" stroke="#1d1630" stroke-width="7"/>'
    elif expr == "smile": bo = '<path d="M352 546 Q400 596 448 546" stroke="#1d1630" stroke-width="9" fill="none" stroke-linecap="round"/>'
    elif expr == "laugh": bo = MA._boca("feliz")
    elif expr == "cry": bo = '<path d="M356 584 Q400 556 444 584" stroke="#1d1630" stroke-width="9" fill="none" stroke-linecap="round"/>'
    elif expr == "hope": bo = MA._boca("timido")
    elif expr == "sad": bo = MA._boca("triste")
    else: bo = MA._boca("neutral")
    return MA._cejas(ce) + oj + bo
def _cuerpo_emi():
    t = '<path d="M80 1000 L96 880 Q116 764 290 724 Q400 704 510 724 Q684 764 704 880 L720 1000Z"/>'
    b = cel(t, JER, JERS, JERH, -50, -8, 8)
    b += cel('<path d="M300 722 Q400 806 500 722 Q470 700 400 706 Q330 700 300 722Z"/>', "#fff6df", "#e6d7b0", None, -6, -4, 6)
    b += cel(star(400, 930, 78, 34), "#ff8f4a", "#d96a24", "#ffb27d", -8, -6, 6)
    b += f'<path d="M120 900 Q112 960 116 1000 M680 900 Q688 960 684 1000" stroke="{JERS}" stroke-width="9" fill="none"/>'
    return b
@lru_cache(None)
def emi(expr="neutral", mo=0):
    b = _cuerpo_emi() + f'<g transform="translate(400,700) scale(1.18) translate(-400,-640)">{_cabeza_emi()}{_cara(expr, mo)}</g>'
    return raster(svg(800, 1000, b))
EMI_EYES = (75.5, -40.7)           # ojos respecto al centro del sprite (1x)

# ---------------------------------------------------------------- foto de la abuela (marco de madera), abuela nueva: rizos blancos, cárdigan coral
def _abuela_retrato():
    cx = 270; b = ""
    b += cel('<path d="M70 640 Q80 480 270 452 Q460 480 470 640Z"/>', "#e0584f", "#b83c36", "#f58a80", -30, -8, 8)
    b += cel('<path d="M214 454 L270 560 L326 454 Q270 486 214 454Z"/>', "#fff6df", "#e6d7b0", None, -6, -4, 6)
    b += '<g>' + cel(star(270, 585, 20, 9), "#ffd54a", "#e0a82a", None, -3, -3, 4) + '</g>'
    b += neck(236, 392, 68, 76) + face(cx, 318, 106)
    hair = [circ(cx - 118 + k * 40, 220 + 30 * abs(math.sin(k * 1.3)) - (14 if k % 2 else 0), 46) for k in range(7)] + [circ(cx - 120, 300, 42), circ(cx + 120, 300, 42), circ(cx - 124, 360, 30), circ(cx + 124, 360, 30), circ(cx - 70, 250, 42), circ(cx + 70, 250, 42), circ(cx, 236, 50)]
    b += cel_u(hair, "#f3f1f8", "#c5c3d6", "#ffffff", -14, -8, 8)
    b += f'<ellipse cx="{cx-70}" cy="368" rx="30" ry="18" fill="#f08a7a" opacity=".5"/><ellipse cx="{cx+70}" cy="368" rx="30" ry="18" fill="#f08a7a" opacity=".5"/>'
    for sx in (-1, 1):
        x = cx + sx * 50; b += f'<path d="M{x-24} 322 Q{x} 296 {x+24} 322" stroke="#2f1c12" stroke-width="8" fill="none" stroke-linecap="round"/>'
        b += f'<circle cx="{x}" cy="326" r="38" fill="none" stroke="#7a4a3a" stroke-width="7"/>'
    b += '<path d="M252 332 L288 332" stroke="#7a4a3a" stroke-width="7"/>'
    b += cel('<path d="M262 346 Q282 386 262 396 Q248 396 244 384Z"/>', SK, SKS, None, -4, -3, 4)
    b += '<path d="M218 392 Q270 442 322 392" stroke="#1d1630" stroke-width="8" fill="none" stroke-linecap="round"/>'
    for sx in (-1, 1): b += f'<circle cx="{cx+sx*112}" cy="350" r="11" fill="#ffd54a" stroke="{OL}" stroke-width="4"/>'
    return b
@lru_cache(None)
def abuela_foto():
    w, h = 520, 640; b = f'<g transform="translate(20,20)">'
    b += cel(f'<rect x="10" y="10" width="{w}" height="{h}" rx="20"/>', "#c98a4f", "#9a6330", "#e2ab76", -22, -10, 9)
    b += f'<rect x="38" y="38" width="{w-56}" height="{h-56}" rx="10" fill="#d6ecf5" stroke="{OL}" stroke-width="6"/>'
    b += '<defs><clipPath id="pf"><rect x="38" y="38" width="464" height="584" rx="10"/></clipPath></defs><g clip-path="url(#pf)">'
    b += '<rect x="38" y="38" width="464" height="584" fill="#d6ecf5"/><circle cx="440" cy="110" r="46" fill="#fff1b8"/>' + _abuela_retrato() + '</g></g>'
    return raster(svg(w + 40, h + 40, b))

# ---------------------------------------------------------------- sobre para el cielo (correo aéreo)
@lru_cache(None)
def sobre_cielo(w=860, h=560):
    b = cel(f'<rect x="14" y="14" width="{w-40}" height="{h-40}" rx="18"/>', "#fffaf0", "#efe3c8", None, -16, -8, 8)
    for k in range(0, w - 70, 56):   # borde de correo aéreo rojo/azul
        col = "#e2483b" if (k // 56) % 2 == 0 else "#2f7fd0"
        b += f'<path d="M{30+k} 22 L{58+k} 22 L{40+k} 46 L{12+k} 46Z" fill="{col}" opacity=".9"/><path d="M{30+k} {h-28} L{58+k} {h-28} L{40+k} {h-52} L{12+k} {h-52}Z" fill="{col}" opacity=".9"/>'
    cxm = (w - 26) / 2
    b += f'<path d="M24 24 L{cxm} 270 L{w-50} 24" fill="#dbe7fb" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
    b += cel('<rect x="640" y="96" width="140" height="104" rx="6"/>', "#fff", "#e6e6ee", None, -6, -4, 5) + cel(star(710, 148, 34, 15), "#ffd54a", "#e0a82a", None, -3, -3, 4)
    b += f'<text x="{cxm}" y="398" text-anchor="middle" font-family="Anton" font-size="84" fill="#2f4aa8" stroke="{OL}" stroke-width="3" paint-order="stroke" letter-spacing="2">PARA LA ABUELA</text>'
    b += f'<text x="{cxm}" y="470" text-anchor="middle" font-family="Caveat" font-weight="700" font-size="62" fill="#3a3f6a">Dirección: el cielo ☁</text>'
    return raster(svg(w, h, b))

# ---------------------------------------------------------------- objetos
@lru_cache(None)
def lapiz(w=420):
    b = f'<g transform="translate(6,6)">' + cel(f'<rect x="40" y="6" width="{w-120}" height="52" rx="6"/>', "#3fae4a", "#2c8236", "#6fd078", -4, -8, 6)
    b += cel('<rect x="0" y="6" width="56" height="52" rx="10"/>', "#f48fa0", "#d06a7d", None, -4, -6, 6) + cel('<rect x="50" y="6" width="26" height="52"/>', "#cfd3de", "#9da3b5", None, -3, -6, 5)
    b += cel(f'<path d="M{w-82} 6 L{w-12} 32 L{w-82} 58Z"/>', "#f2d6a6", "#d5b078", None, -4, -4, 6) + f'<path d="M{w-30} 25 L{w-12} 32 L{w-30} 39Z" fill="#2c8236"/></g>'
    return raster(svg(w + 20, 76, b))
@lru_cache(None)
def caramelo(w=300, h=160):
    cx, cy = w / 2, h / 2; b = cel(f'<path d="M{cx-100} {cy} L{cx-150} {cy-52} L{cx-146} {cy+52}Z"/>', "#d9f3e4", "#aedfc4", None, -4, -4, 6) + cel(f'<path d="M{cx+100} {cy} L{cx+150} {cy-52} L{cx+146} {cy+52}Z"/>', "#d9f3e4", "#aedfc4", None, 4, -4, 6)
    b += cel(f'<rect x="{cx-112}" y="{cy-56}" width="224" height="112" rx="50"/>', "#5cc49a", "#3b9c78", "#8ae6c0", -16, -10, 7)
    for i in range(-3, 4): b += f'<path d="M{cx+i*30-18} {cy-50} L{cx+i*30+18} {cy+50}" stroke="#effcf5" stroke-width="9" stroke-linecap="round" opacity=".9"/>'
    return raster(svg(w, h, b))
@lru_cache(None)
def globo(w=420, h=720):
    cx = w / 2; b = ""
    pts = [(cx + 10 * math.sin(i / 2.2), 388 + i * 12) for i in range(0, 20)]; d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    b += f'<path d="{d}" stroke="{OL}" stroke-width="10" fill="none" stroke-linecap="round"/><path d="{d}" stroke="#fffaf0" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
    b += cel(f'<path d="M{cx-22} 352 L{cx+22} 352 L{cx} 392Z"/>', "#d63a4e", "#a62a3a", None, -3, -3, 6)
    b += cel(f'<ellipse cx="{cx}" cy="190" rx="150" ry="172"/>', "#ee4a5e", "#bf2c42", "#ff8a98", -34, -16, 8)
    b += f'<path d="M{cx-98} 120 Q{cx-86} 70 {cx-40} 54" stroke="#fff" stroke-width="16" fill="none" stroke-linecap="round" opacity=".75"/>'
    return raster(svg(w, h, b)), (cx + 10 * math.sin(19 / 2.2), 388 + 19 * 12)
@lru_cache(None)
def bolsillo(w=700, h=560):
    b = cel(f'<rect x="10" y="0" width="{w-20}" height="{h}" rx="60"/>', JER, JERS, JERH, -40, -8, 8)
    b += cel(f'<path d="M130 150 L{w-130} 150 L{w-130} {h} L130 {h}Z"/>', "#e7a62e", "#c28418", None, -14, -6, 8)
    b += f'<path d="M150 186 L{w-150} 186" stroke="{JERS}" stroke-width="7" stroke-dasharray="18 12"/>'
    return raster(svg(w, h, b))

# ---------------------------------------------------------------- fondos (1x)
def _bg(s): return raster(svg(W, H, s[0], s[1]), 1)
def _cuarto_svg():
    d = sky("wl", [(0, "#f7dcb8"), (1, "#ecc18f")]) + sky("win", [(0, "#ffd98a"), (.55, "#ffb479"), (1, "#e98a7b")])
    b = '<rect width="1080" height="1920" fill="url(#wl)"/>'
    r = random.Random(4)
    for _ in range(46): b += f'<circle cx="{r.randint(10,1070)}" cy="{r.randint(60,1240)}" r="{r.randint(4,9)}" fill="#fff3da" opacity=".55"/>'
    b += f'<rect x="110" y="330" width="470" height="520" rx="20" fill="url(#win)" stroke="{OL}" stroke-width="9"/>'
    b += '<circle cx="400" cy="640" r="74" fill="#fff4c4"/><path d="M110 700 Q230 660 340 706 T580 696 L580 850 L110 850Z" fill="#7dae6c"/><path d="M110 760 Q260 726 400 764 T580 756 L580 850 L110 850Z" fill="#5f9455"/>'
    b += f'<path d="M345 330 L345 850 M110 590 L580 590" stroke="{OL}" stroke-width="9"/><rect x="88" y="846" width="514" height="36" rx="8" fill="#fff6e8" stroke="{OL}" stroke-width="7"/>'
    b += cel('<path d="M84 308 Q136 560 104 850 L40 850 Q18 560 38 308Z"/>', "#3f9aa6", "#2c7480", "#6cc0cb", -14, 0, 7) + cel('<path d="M606 308 Q554 560 586 850 L650 850 Q672 560 652 308Z"/>', "#3f9aa6", "#2c7480", "#6cc0cb", 14, 0, 7)
    b += f'<rect x="30" y="294" width="632" height="22" rx="10" fill="#a8683a" stroke="{OL}" stroke-width="6"/>'
    # estante de la derecha con juguetes
    b += cel('<rect x="690" y="700" width="340" height="26" rx="8"/>', "#b97a44", "#8e5528", "#d9a06c", -10, -4, 7)
    for (x, c1, c2, hh) in ((716, "#d23f57", "#a42c42", 150), (764, "#2f7fd0", "#1f5fa8", 120), (812, "#4fb06a", "#378a4f", 140)): b += cel(f'<rect x="{x}" y="{700-hh}" width="42" height="{hh}" rx="5"/>', c1, c2, None, -8, -3, 6)
    b += cel('<rect x="880" y="640" width="64" height="60" rx="8"/>', "#f2c84b", "#d1a532", None, -8, -4, 6) + cel('<circle cx="990" cy="660" r="38"/>', "#6a9bf2", "#4a73c4", "#9bbcff", -10, -8, 6)
    b += cel('<rect x="760" y="360" width="240" height="190" rx="10"/>', "#fffdf4", "#ece2c8", None, -10, -4, 7) + '<path d="M800 500 Q850 420 900 470 T970 430" stroke="#e2483b" stroke-width="9" fill="none" stroke-linecap="round"/><circle cx="930" cy="410" r="20" fill="#ffd54a" stroke="#1d1630" stroke-width="4"/>'
    # suelo, zócalo, alfombra, mesita
    b += '<rect x="0" y="1300" width="1080" height="30" fill="#f6f0e3"/><rect x="0" y="1330" width="1080" height="600" fill="#c99a6a"/>'
    for y in range(1330, 1920, 84): b += f'<path d="M0 {y} L1080 {y}" stroke="#ad7f52" stroke-width="4"/>'
    b += '<ellipse cx="400" cy="1700" rx="470" ry="150" fill="#6cc0cb" stroke="#3b95a2" stroke-width="10"/><ellipse cx="400" cy="1700" rx="360" ry="105" fill="none" stroke="#f6efe2" stroke-width="12" stroke-dasharray="40 26"/>'
    b += cel('<rect x="610" y="1238" width="420" height="34" rx="10"/>', "#c98a4f", "#9a6330", "#e2ab76", -12, -6, 8) + cel('<rect x="640" y="1272" width="360" height="40" rx="6"/>', "#b97a44", "#8e5528", None, -8, 0, 7)
    b += cel('<rect x="654" y="1312" width="40" height="190" rx="8"/>', "#b97a44", "#8e5528", None, -8, 0, 7) + cel('<rect x="948" y="1312" width="40" height="190" rx="8"/>', "#b97a44", "#8e5528", None, -8, 0, 7)
    return b, d
@lru_cache(None)
def cuarto(): return _bg(_cuarto_svg())
def cuarto_blur(): return cuarto().filter(ImageFilter.GaussianBlur(5))
@lru_cache(None)
def madera():
    d = sky("wd", [(0, "#c8905a"), (1, "#a8693a")]); b = '<rect width="1080" height="1920" fill="url(#wd)"/>'; r = random.Random(5)
    for y in range(0, 1920, 175):
        b += f'<rect x="0" y="{y}" width="1080" height="175" fill="{["#c8905a","#c28652","#cc9560","#c58a55"][(y//175)%4]}"/><path d="M0 {y} L1080 {y}" stroke="{OL}" stroke-opacity=".55" stroke-width="6"/>'
        for _ in range(6):
            x = r.randint(-40, 1000); yy = y + r.randint(22, 150); b += f'<path d="M{x} {yy} q{r.randint(60,160)} {r.randint(-10,10)} {r.randint(220,420)} {r.randint(-6,6)}" stroke="#8e5528" stroke-opacity=".45" stroke-width="{r.randint(3,6)}" fill="none" stroke-linecap="round"/>'
        k = r.randint(120, 960); b += f'<ellipse cx="{k}" cy="{y+88}" rx="26" ry="12" fill="none" stroke="#8e5528" stroke-opacity=".5" stroke-width="5"/>'
    for x in (270, 810): b += f'<path d="M{x} 0 L{x} 1920" stroke="{OL}" stroke-opacity=".28" stroke-width="5"/>'
    return raster(svg(W, H, b, d), 1)
def _grad(w, h, a, b2):
    top = Image.new("RGB", (1, 2)); top.putpixel((0, 0), a); top.putpixel((0, 1), b2); return top.resize((w, h), Image.BILINEAR)
def _nube(d, x, y, sc, fill=(255, 255, 255), ow=8):
    cs = [(-90, 10, 62), (-24, -22, 82), (62, 8, 68), (120, 24, 46), (-26, 34, 60), (40, 34, 56)]
    for k, col, grow in ((0, (29, 22, 48), ow), (1, fill, 0)):
        for dx, dy, rr in cs: d.ellipse((x + dx * sc - (rr + grow) * sc, y + dy * sc - (rr + grow) * sc, x + dx * sc + (rr + grow) * sc, y + dy * sc + (rr + grow) * sc), fill=col)
        if k == 0: pass
@lru_cache(None)
def _sol():
    s = ""; cx, cy = 100, 100
    for k in range(12):
        a = k * math.pi / 6; s += f'<path d="M{cx+84*math.cos(a):.1f} {cy+84*math.sin(a):.1f} L{cx+118*math.cos(a):.1f} {cy+118*math.sin(a):.1f}" stroke="{OL}" stroke-width="16" stroke-linecap="round"/><path d="M{cx+84*math.cos(a):.1f} {cy+84*math.sin(a):.1f} L{cx+118*math.cos(a):.1f} {cy+118*math.sin(a):.1f}" stroke="#ffd54a" stroke-width="8" stroke-linecap="round"/>'
    s += cel(circ(cx, cy, 64).replace("/>", "/>"), "#ffe27a", "#f2b63e", "#fff2b0", -12, -8, 8)
    return raster(svg(200, 200, s))
def cielo(T=0.0, dy=0.0):
    im = _grad(W, H, (126, 198, 240), (255, 222, 190)).convert("RGBA"); d = ImageDraw.Draw(im)
    for (x, y, sc) in ((140, 1300, 1.25), (800, 1150, 1.5), (420, 1560, 1.05), (930, 760, 1.1), (200, 540, .9)):
        x += 18 * math.sin(T * .3 + x); yy = y + dy * 1.4
        if yy > H + 260 or yy < -260: continue
        _nube(d, x, yy, sc)
    sol = _sol(); im.alpha_composite(sol.resize((200, 200), Image.LANCZOS), (860, int(150 + dy * .5)))
    return im

if __name__ == "__main__":
    # contact sheet de prueba
    items = [emi(e, 0) for e in ("hope", "sad", "cry", "focus", "smile", "laugh")]
    sh = Image.new("RGBA", (6 * 400, 500), (240, 230, 210, 255))
    for i, im in enumerate(items): sh.alpha_composite(im.resize((400, 500), Image.LANCZOS), (i * 400, 0))
    sh.convert("RGB").save(os.path.join(HERE, "tmp_dm1", "sheet_emi.jpg"), quality=88)
    ob = Image.new("RGBA", (6 * 360, 640), (200, 190, 170, 255))
    for i, im in enumerate((abuela_foto(), sobre_cielo(), caramelo(), globo()[0], bolsillo(), lapiz())):
        k = min(340 / im.width, 600 / im.height); ob.alpha_composite(im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS), (i * 360 + 10, 10))
    ob.convert("RGB").save(os.path.join(HERE, "tmp_dm1", "sheet_obj.jpg"), quality=88)
    bs = Image.new("RGB", (4 * 360, 640))
    for i, im in enumerate((cuarto(), madera(), cielo(0, 0), cuarto_blur())): bs.paste(im.convert("RGB").resize((360, 640)), (i * 360, 0))
    bs.save(os.path.join(HERE, "tmp_dm1", "sheet_bg.jpg"), quality=88)
    print("ok")
