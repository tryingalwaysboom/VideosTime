"""La carta de Emi: hoja rayada + letra de niño de 4 años (torcida) que se escribe trazo a trazo. Todo depende solo de T (sin estado)."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import art as A
import art_c as C
from art import font, F_AND, F_ANTON, W, H

SW, SH = 1000, 1340            # hoja (con 30 px de margen para la sombra)
PITCH, BASE0, X0 = 124, 250, 205
GRAF = (52, 52, 66)
TEXT = ["QUERIDA", "ABUELA:", "TE EXTRAÑO", "MUCHO.", "HOY ESCRIBÍ", "MI NOMBRE", "SOLITO", "EMI"]
CH = {"Q": (0, 1), "A": (1, 2), "T": (2, 3), "M": (3, 4), "H": (4, 5), "N": (5, 6), "S": (6, 7), "E": (7, 8)}   # (no se usa)

def _hoja():
    im = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rectangle((46, 52, SW - 18, SH - 12), fill=140)
    im.paste((20, 10, 10, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(im); d.rectangle((30, 30, SW - 30, SH - 30), fill=(254, 252, 244, 255))
    for y in range(158, SH - 60, 62): d.line((30, y, SW - 30, y), fill=(172, 198, 226, 255), width=3)
    d.line((150, 30, 150, SH - 30), fill=(232, 130, 130, 255), width=3)
    for y in (160, 640, 1120): d.ellipse((58, y, 98, y + 40), fill=(60, 44, 40, 255)); d.ellipse((64, y + 5, 92, y + 30), fill=(120, 80, 60, 255))   # agujeros
    rn = np.random.RandomState(2); g = (rn.rand(SH, SW) * 10).astype(np.uint8); noise = Image.fromarray(g, "L"); im2 = Image.new("RGBA", im.size, (120, 100, 80, 0)); im2.putalpha(noise)
    a = im.getchannel("A"); im2.putalpha(Image.fromarray((np.array(noise).astype(np.uint16) * (np.array(a) > 250)).astype(np.uint8), "L")); im.alpha_composite(im2)
    return im
_HOJA = None
def hoja():
    global _HOJA
    if _HOJA is None: _HOJA = _hoja()
    return _HOJA

class G: pass
def _tile(ch, flip=False):
    """Una letra en grafito con grano; devuelve (RGBA, ancho_aprox)."""
    f = font(F_AND, 96); S0 = 220; m = Image.new("L", (S0, S0), 0); d = ImageDraw.Draw(m)
    d.text((S0 // 2, 160), ch, font=f, fill=255, anchor="ms"); d.text((S0 // 2 + 2, 161), ch, font=f, fill=150, anchor="ms")
    d.text((S0 // 2 - 1, 159), ch, font=f, fill=200, anchor="ms")
    if flip: m = m.transpose(Image.FLIP_LEFT_RIGHT)
    bb = m.getbbox() or (80, 80, 140, 160); a = np.array(m).astype(np.float32); rn = np.random.RandomState(ord(ch[0]) + (7 if flip else 0)); a *= (.74 + .26 * rn.rand(*a.shape));
    im = Image.new("RGBA", (S0, S0), GRAF + (0,)); im.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "L")); return im, bb
_TILES = {}
def tile(ch, flip=False):
    k = (ch, flip)
    if k not in _TILES: _TILES[k] = _tile(ch, flip)
    return _TILES[k]

# ------------------------------------------------------------- diseño de las letras (determinista)
GL = []
def _layout():
    rnd = random.Random(21)
    for li, line in enumerate(TEXT):
        slope = rnd.uniform(-.016, .026); x = X0 + rnd.uniform(-6, 22) + (0 if li < 7 else 150)
        for ci, ch in enumerate(line):
            if ch == " ": x += 34 + rnd.uniform(-5, 12); continue
            g = G(); g.ch = ch; g.line = li; g.i = len(GL); sc = rnd.uniform(.84, 1.02)
            g.rot = max(-13, min(13, rnd.gauss(0, 6.5))); g.dy = rnd.uniform(-9, 9) + math.sin(ci * .9 + li) * 5 + slope * (x - X0)
            im, bb = tile(ch); g.ow = bb[2] - bb[0]; g.bw = g.ow * sc; g.sc = sc; g.flip = False
            g.cx = x + g.bw / 2 - ((bb[0] + bb[2]) / 2 - 110) * sc; g.x = x; g.y = BASE0 + li * PITCH + g.dy; g.bh = (bb[3] - bb[1]) * sc
            x += g.bw + 12 + rnd.uniform(-4, 7); GL.append(g)
            g.right = x
_layout()
def idx(line, ch):     # índice de la primera letra ch en la línea
    return next(g.i for g in GL if g.line == line and g.ch == ch)
def line_idx(li): return [g.i for g in GL if g.line == li]
I_R = idx(0, "R"); I_B = idx(1, "B")

# ------------------------------------------------------------- calendario de escritura: bloques (letras, t0, t1)
SCHED = []          # lista de (idxs, t0, t1)
def sched_set(blocks):
    SCHED.clear(); SCHED.extend(blocks); _build()
TS = {}; TE = {}
def _build():
    TS.clear(); TE.clear()
    for ids, t0, t1 in SCHED:
        n = len(ids)
        for k, i in enumerate(ids): TS[i] = t0 + (t1 - t0) * k / n; TE[i] = t0 + (t1 - t0) * (k + 1.35) / n
def prog(i, T):
    if i not in TS: return 0.0
    return max(0.0, min(1.0, (T - TS[i]) / max(.05, TE[i] - TS[i])))

# ------------------------------------------------------------- animaciones de R y B (estado en función de T)
ANIM = {"fall": None, "flip": None, "jig": None}     # tiempos: (t0, t1)
def anim(i, T):
    """(rot_extra, dy_extra, escala_x) para la letra i."""
    rot = dy = 0.0; sx = 1.0
    if i == I_R and ANIM["fall"]:
        a, b = ANIM["fall"]; u = max(0.0, min(1.0, (T - a) / (b - a)))
        if u > 0: e = u * u * (3 - 2 * u); rot = 34 * e; dy = 26 * e + (-10 * math.sin(u * 3.14) if u < 1 else 0)
    if i == I_B and ANIM["flip"]:
        a, b = ANIM["flip"]; u = max(0.0, min(1.0, (T - a) / (b - a)))
        if u > 0: sx = math.cos(u * math.pi); dy = -22 * math.sin(u * math.pi)
    if ANIM["jig"]:
        a, b = ANIM["jig"]
        if a <= T <= b: rot += 3.2 * math.sin(T * 22 + i * 1.7) * (1 - abs((T - (a + b) / 2) / ((b - a) / 2)) ** 2)
    return rot, dy, sx

def _glyph_img(g, T, p):
    rot, dy, sx = anim(g.i, T); flip = g.flip or (g.i == I_B and sx < 0)
    im, bb = tile(g.ch, g.i == I_B and sx < 0) if g.i == I_B else tile(g.ch)
    w = max(1, int(im.width * g.sc * (abs(sx) if g.i == I_B else 1))); h = max(1, int(im.height * g.sc))
    if w < 2: w = 2
    im = im.resize((w, h), Image.BILINEAR)
    if p < 1.0:       # revelado a lápiz (barrido con borde suave y algo diagonal)
        a = np.array(im.getchannel("A")).astype(np.float32); yy, xx = np.mgrid[0:h, 0:w]; bx0 = (bb[0] * g.sc * (abs(sx) if g.i == I_B else 1)); bw = g.ow * g.sc * (abs(sx) if g.i == I_B else 1)
        front = bx0 + (bw + 34) * p; ramp = np.clip((front - (xx + .22 * yy)) / 26.0, 0, 1); im.putalpha(Image.fromarray((a * ramp).astype(np.uint8), "L"))
    r = g.rot + rot
    if abs(r) > .1: im = im.rotate(-r, resample=Image.BILINEAR, expand=True)
    return im, dy

def render_hoja(T, extra=None):
    """Devuelve (hoja RGBA, punta (x,y) en coords de hoja o None, glifo activo)."""
    im = hoja().copy(); tip = None; last = None
    for g in GL:
        p = prog(g.i, T)
        if p <= 0: continue
        gi, ddy = _glyph_img(g, T, p); cy = g.y - 50 * g.sc + ddy
        im.alpha_composite(gi, (int(g.cx - gi.width / 2), int(cy - gi.height / 2)))
        if p < 1.0: last = g
    if last is not None:
        p = prog(last.i, T); fx = last.cx - last.ow * last.sc * .5 + last.ow * last.sc * p * 1.0; fy = last.y - last.bh * (.5 + .38 * math.sin(p * 13 + last.i))
        tip = (fx, fy)
    return im, tip, last

def tip_at(T):
    """Posición de la punta en coords de hoja en el instante T (incluso entre letras)."""
    cand = [g for g in GL if g.i in TS and TS[g.i] <= T]; nxt = [g for g in GL if g.i in TS and TS[g.i] > T]
    if nxt and (TS[nxt[0].i] - T) < .45 and (not cand or nxt[0].line != cand[-1].line or True):
        g = nxt[0]; return (g.cx - g.ow * g.sc * .5, g.y - g.bh * .4)
    if not cand: return None
    g = cand[-1]; p = prog(g.i, T)
    if p < 1.0:
        return (g.cx - g.ow * g.sc * .5 + g.ow * g.sc * p, g.y - g.bh * (.5 + .38 * math.sin(p * 13 + g.i)))
    return (g.cx + g.ow * g.sc * .55, g.y - g.bh * .4)

def glyph_center(i):
    g = GL[i]; return (g.cx, g.y - g.bh * .5)
