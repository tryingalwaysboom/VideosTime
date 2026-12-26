import sys, os, json, math, subprocess
import cairocffi as cairo
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'perro_bano', 'v2'))
import render as R
from render import (cl, sm, eo, pop, ramp, lerp, hx, col, rr, ell, font, tw, text, lgrad, rgrad, ball, soft_shadow, chip, strike, xmark,
                    heart, spark, hearts_up, dog_front, dog_top, human, human_top, wood_floor, plant, frame_pic, dog_body_path, room_top,
                    FL, FB, FD, EL, EB, ED, CL_, CB, CD, NOSE, SKIN, SKIND, HAIR, W, H, FPS, PI)
T = json.load(open(os.path.join(HERE, 'tiempos.json')))
WORDS = json.load(open(os.path.join(HERE, 'subs.json')))
END = T['end']
R.WORDS = WORDS; R.END = END; R.CH = R.chunks()
import numpy as np, cv2
SURF = None
def _arr():
    SURF.flush(); return np.ndarray(shape=(H, W, 4), dtype=np.uint8, buffer=SURF.get_data())
def dof(c, sigma=2.6):
    """desenfoca lo dibujado hasta ahora (fondo) para separar planos"""
    a = _arr(); a[:, :, :3] = cv2.GaussianBlur(np.ascontiguousarray(a[:, :, :3]), (0, 0), sigma); SURF.mark_dirty()
_x = np.arange(256, dtype=np.float32) / 255
_s = _x * _x * (3 - 2 * _x); _c = (0.72 * _x + 0.28 * _s)
LUT = np.stack([np.clip(_c * 0.985, 0, 1), np.clip(_c * 1.0, 0, 1), np.clip(_c * 1.03 + 0.004, 0, 1)], 1)      # B, G, R: curva suave y tono cálido
LUT = (LUT * 255 + 0.5).astype(np.uint8)
def post():
    a = _arr(); rgb = np.ascontiguousarray(a[:, :, :3])
    sm_ = cv2.resize(rgb, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    br = cv2.subtract(sm_, np.full_like(sm_, 226))
    br = cv2.GaussianBlur(br, (0, 0), 9)
    up = cv2.resize(br, (W, H), interpolation=cv2.INTER_LINEAR)
    rgb = cv2.addWeighted(rgb, 1.0, up, 0.6, 0)
    rgb = cv2.merge([cv2.LUT(np.ascontiguousarray(rgb[:, :, i]), LUT[:, i]) for i in range(3)])
    a[:, :, :3] = rgb; SURF.mark_dirty()
_h0, _d0, _c0 = human, dog_front, chip
def chip(c, s_, x, y, size=44, k=1.0, **kw):
    if k < 0.02: return
    _c0(c, s_, x, y, size, k=k, **kw)
def human(c, x, y, s, t, **k):
    c.save(); c.translate(x, y); c.scale(1 + 0.004 * math.sin(t * 2.3 + 1), 1 + 0.009 * math.sin(t * 2.3)); c.rotate(0.008 * math.sin(t * 1.1)); c.translate(-x, -y); _h0(c, x, y, s, t, **k); c.restore()
def dog_front(c, x, y, s, t, **k):
    c.save(); c.translate(x, y); c.scale(1 - 0.006 * math.sin(t * 3.1), 1 + 0.013 * math.sin(t * 3.1)); c.translate(-x, -y); _d0(c, x, y, s, t, **k); c.restore()
def light_shaft(c, t, a=1.0):
    lgrad(c, 745, 500, 300, 1500, [(0, '#FFF6D8', 0.34 * a), (1, '#FFF6D8', 0)])
    c.move_to(DX0, DY0); c.line_to(DX1, DY0); c.line_to(760, 1900); c.line_to(-240, 1900); c.close_path(); c.fill()
    for i in range(22):
        q = (t * 0.06 + i * 0.137) % 1.0; x = 120 + (i * 97) % 720 + math.sin(t * 0.7 + i) * 16; y = 1260 - q * 720 + math.sin(i * 3.1) * 40
        col(c, '#FFFFFF', 0.5 * math.sin(q * PI) * a); c.arc(x, y, 2.2 + (i % 3), 0, 2 * PI); c.fill()

def view(c, cx, cy, z):
    c.translate(540, 960); c.scale(z, z); c.translate(-cx, -cy)
def source_card(c, l1, l2, t, t0, t1, y=1384):
    k = eo(ramp(t, t0, 0.35)) * (1 - eo(ramp(t, t1 - 0.25, 0.25)))
    if k <= 0: return
    w = max(tw(c, l1, 32), tw(c, l2, 27, False)) + 130; h = 104
    x = 56 - (1 - k) * (w + 80)
    col(c, '#000000', 0.2); rr(c, x + 3, y + 9, w, h, 22); c.fill()
    col(c, '#FFFFFF', 0.98); rr(c, x, y, w, h, 22); c.fill()
    lgrad(c, 0, y + 20, 0, y + 84, [(0, '#3A9A85', 1), (1, '#256B5B', 1)]); rr(c, x + 18, y + 20, 64, 64, 14); c.fill()
    col(c, '#FFFFFF'); rr(c, x + 32, y + 34, 16, 36, 3); c.fill(); rr(c, x + 52, y + 34, 16, 36, 3); c.fill()
    text(c, l1, x + 100, y + 46, 32, '#1F2A44', anchor='l'); text(c, l2, x + 100, y + 82, 27, '#5B6478', anchor='l', bold=False)

# ---------- recibidor ----------
DX0, DX1, DY0, DY1 = 560, 930, 420, 1230
def hall(c, door=1.0, dusk=0.0):
    lgrad(c, 0, 0, 0, 1230, [(0, '#FCEBD2', 1), (1, '#F5D4AA', 1)]); c.rectangle(-300, -300, 1680, 1530); c.fill()
    rgrad(c, 320, 760, 100, 900, [(0, '#FFFFFF', 0.32), (1, '#FFFFFF', 0)]); c.rectangle(-300, -300, 1680, 1530); c.fill()
    # zócalo de madera clara a media altura
    col(c, '#FFFFFF', 0.35); c.rectangle(-300, 980, 1680, 8); c.fill()
    # rellano por el hueco
    c.save(); c.rectangle(DX0, DY0, DX1 - DX0, DY1 - DY0); c.clip()
    lgrad(c, 0, DY0, 0, DY1, [(0, '#D5E0EE', 1), (1, '#B4C3D8', 1)]); c.paint()
    rgrad(c, 745, 640, 30, 420, [(0, '#FFFFFF', 0.7), (1, '#FFFFFF', 0)]); c.paint()
    col(c, '#8FA2BD'); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(7)
    for i in range(6):
        x = DX0 + 34 + i * 62; c.move_to(x, 905 - (x - DX0) * 0.38); c.line_to(x, 1160); c.stroke()
    c.set_line_width(14); c.move_to(DX0 - 10, 905); c.line_to(DX1 + 10, 905 - 370 * 0.38); c.stroke()
    lgrad(c, 0, 1150, 0, 1230, [(0, '#93A2B8', 1), (1, '#7C8BA3', 1)]); c.rectangle(DX0, 1150, 370, 80); c.fill()
    c.restore()
    # hoja de la puerta
    cw = (1 - door) * 370
    if cw > 2:
        lgrad(c, DX1 - cw, 0, DX1, 0, [(0, '#D8644A', 1), (1, '#B84A33', 1)]); c.rectangle(DX1 - cw, DY0, cw, DY1 - DY0); c.fill()
        if cw > 200:
            for (py, ph) in ((DY0 + 60, 300), (DY0 + 420, 330)):
                col(c, '#FFFFFF', 0.12); rr(c, DX1 - cw + 50, py, cw - 100, ph, 14); c.fill()
                col(c, '#7A2A1A', 0.3); c.set_line_width(4); rr(c, DX1 - cw + 50, py, cw - 100, ph, 14); c.stroke()
            ball(c, DX1 - cw + 42, 860, 20, 20, '#FFF3A6', '#FFD03A', '#B98A16')
    if door > 0.02:
        lgrad(c, DX1, 0, DX1 + 78 * door, 0, [(0, '#B84A33', 1), (1, '#8E3524', 1)])
        c.move_to(DX1, DY0); c.line_to(DX1 + 78 * door, DY0 - 34 * door); c.line_to(DX1 + 78 * door, DY1 + 60 * door); c.line_to(DX1, DY1); c.close_path(); c.fill()
    # marco
    for (fx, fy, fw, fh) in ((DX0 - 40, DY0 - 40, 40, DY1 - DY0 + 40), (DX1, DY0 - 40, 40, DY1 - DY0 + 40), (DX0 - 40, DY0 - 40, 450, 40)):
        lgrad(c, fx, fy, fx + fw, fy + (0 if fw < fh else fh), [(0, '#FFFFFF', 1), (1, '#E6DCCB', 1)]); c.rectangle(fx, fy, fw, fh); c.fill()
    if door > 0.5:
        lgrad(c, DX0, 0, DX0 + 24, 0, [(0, '#000000', 0.2), (1, '#000000', 0)]); c.rectangle(DX0, DY0, 24, DY1 - DY0); c.fill()
    # suelo
    wood_floor(c, -300, 1380, 1230, 540)
    lgrad(c, 0, 1192, 0, 1230, [(0, '#FFFFFF', 1), (1, '#E6DCCB', 1)]); c.rectangle(-300, 1192, 820, 38); c.fill(); c.rectangle(970, 1192, 420, 38); c.fill()
    # felpudo
    soft_shadow(c, 745, 1300, 250, 46, 0.25)
    lgrad(c, 520, 0, 970, 0, [(0, '#7FCBBF', 1), (1, '#4FA79A', 1)]); c.move_to(560, 1252); c.line_to(930, 1252); c.line_to(980, 1338); c.line_to(510, 1338); c.close_path(); c.fill()
    col(c, '#FFFFFF', 0.5); c.set_line_width(6); c.move_to(574, 1266); c.line_to(916, 1266); c.line_to(952, 1324); c.line_to(538, 1324); c.close_path(); c.stroke()
    # pared izquierda: perchero y cuadro
    lgrad(c, 0, 520, 0, 546, [(0, '#C9905B', 1), (1, '#9B6A3A', 1)]); rr(c, 70, 520, 400, 26, 10); c.fill()
    col(c, '#000000', 0.1); rr(c, 76, 546, 388, 10, 5); c.fill()
    for hx_ in (130, 270, 410): ball(c, hx_, 566, 12, 12, '#FFF3A6', '#FFD03A', '#B98A16')
    lgrad(c, 80, 0, 190, 0, [(0, '#6C8FE0', 1), (1, '#3F60B0', 1)])
    c.move_to(108, 566); c.curve_to(70, 600, 70, 840, 84, 880); c.line_to(178, 880); c.curve_to(192, 840, 190, 600, 152, 566); c.close_path(); c.fill()
    col(c, '#FFFFFF', 0.18); rr(c, 96, 600, 22, 250, 11); c.fill()
    col(c, '#8A93A3'); c.set_line_width(5); c.move_to(410, 572); c.line_to(410, 612); c.stroke()                                  # llaves
    ball(c, 410, 626, 15, 15, '#E8EDF3', '#B9C0CC', '#8A93A3'); col(c, '#F5D4AA'); c.arc(410, 626, 6, 0, 2 * PI); c.fill()
    lgrad(c, 0, 640, 0, 690, [(0, '#FFD84D', 1), (1, '#D9A21B', 1)]); rr(c, 402, 638, 12, 50, 5); c.fill(); rr(c, 412, 664, 12, 8, 3); c.fill()
    lgrad(c, 220, 0, 330, 0, [(0, '#FFB9A0', 1), (1, '#E88767', 1)]); c.move_to(252, 566); c.curve_to(226, 590, 226, 700, 236, 730); c.line_to(304, 730); c.curve_to(314, 700, 314, 590, 288, 566); c.close_path(); c.fill()   # bufanda
    plant(c, 60, 1290, 0.8)
    if dusk > 0:
        col(c, '#2A2250', 0.34 * dusk); c.rectangle(-300, -300, 1680, 2500); c.fill()

def calendar(c, x, y, k, top, big, rot=-0.05):
    if k <= 0.01: return
    c.save(); c.translate(x, y); c.scale(k, k); c.rotate(rot)
    col(c, '#000000', 0.2); rr(c, -124, -100, 260, 230, 30); c.fill()
    lgrad(c, 0, -110, 0, 120, [(0, '#FFFFFF', 1), (1, '#EEF1F6', 1)]); rr(c, -130, -110, 260, 230, 30); c.fill()
    lgrad(c, 0, -110, 0, -40, [(0, '#FF5A4E', 1), (1, '#C9271F', 1)]); rr(c, -130, -110, 260, 74, 30); c.fill(); col(c, '#C9271F'); c.rectangle(-130, -64, 260, 28); c.fill()
    for rx_ in (-70, 70): col(c, '#FFFFFF'); c.arc(rx_, -104, 11, 0, 2 * PI); c.fill(); col(c, '#9AA0AC'); rr(c, rx_ - 5, -132, 10, 36, 5); c.fill()
    text(c, top, 0, -58, 34, '#FFFFFF'); text(c, big, 0, 76, 78 if len(big) < 7 else 62, '#1F2A44'); c.restore()
def clock(c, x, y, r, frac, colr='#1F2A44'):
    col(c, '#000000', 0.18); c.arc(x + 2, y + 6, r, 0, 2 * PI); c.fill()
    lgrad(c, 0, y - r, 0, y + r, [(0, '#FFFFFF', 1), (1, '#E9EDF3', 1)]); c.arc(x, y, r, 0, 2 * PI); c.fill()
    col(c, colr); c.set_line_width(r * 0.13); c.arc(x, y, r * 0.92, 0, 2 * PI); c.stroke()
    if frac > 0:
        col(c, '#FFC629', 0.9); c.move_to(x, y); c.arc(x, y, r * 0.78, -PI / 2, -PI / 2 + 2 * PI * min(frac, 0.999)); c.close_path(); c.fill()
    col(c, colr); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(r * 0.12)
    c.move_to(x, y); c.line_to(x, y - r * 0.6); c.stroke()
    a = -PI / 2 + 2 * PI * frac; c.move_to(x, y); c.line_to(x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.5); c.stroke()
    c.arc(x, y, r * 0.1, 0, 2 * PI); c.fill()

def dog_back(c, x, y, s, t, wag=1.0, tilt=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    soft_shadow(c, 0, 2, 210, 40, 0.42)
    wa = math.sin(t * (13 if wag > 0.6 else 4)) * 0.45 * wag
    c.save(); c.translate(-98, -64); c.scale(-1, 1); c.rotate(-0.55 + wa); c.set_line_cap(cairo.LINE_CAP_ROUND)
    col(c, FD); c.set_line_width(38); c.move_to(0, 0); c.curve_to(40, -20, 70, -70, 60, -122); c.stroke()
    col(c, FB); c.set_line_width(30); c.move_to(-3, -2); c.curve_to(36, -22, 64, -70, 56, -122); c.stroke()
    col(c, CB); c.set_line_width(24); c.move_to(60, -104); c.line_to(57, -124); c.stroke(); c.restore()
    for sx in (-1, 1):
        ball(c, sx * 94, -52, 62, 66, FB, '#C98744', '#96592A', lx=-0.3 * sx - 0.1, ly=-0.5)
        ball(c, sx * 112, -8, 40, 21, CL_, CB, CD)
    lgrad(c, -150, 0, 150, 0, [(0, FL, 1), (0.42, FB, 1), (1, '#A9682F', 1)]); dog_body_path(c); c.fill()
    lgrad(c, 0, -290, 0, 0, [(0, '#5A3214', 0.42), (0.28, '#5A3214', 0.0), (0.7, '#5A3214', 0.0), (1, '#5A3214', 0.34)]); dog_body_path(c); c.fill()
    lgrad(c, -40, 0, 40, 0, [(0, '#5A3214', 0), (0.5, '#5A3214', 0.2), (1, '#5A3214', 0)]); c.rectangle(-40, -280, 80, 260); c.fill()
    lgrad(c, 0, -304, 0, -268, [(0, '#FF5A4E', 1), (1, '#B81F18', 1)]); rr(c, -78, -304, 156, 34, 17); c.fill()
    c.save(); c.translate(0, -300); c.rotate(tilt); c.translate(0, -105)
    for sx in (-1, 1):
        c.save(); c.translate(sx * 110, -42); c.rotate(sx * 0.26 + math.sin(t * 3 + sx) * 0.03)
        ball(c, sx * 8, 64, 48, 96, EL, EB, ED, lx=-0.3, ly=-0.6); c.restore()
    ball(c, 0, 0, 134, 124, '#FAD79C', FB, '#B2702F', lx=-0.34, ly=-0.52)
    c.save(); ell(c, 0, 0, 134, 124); c.clip()
    rgrad(c, 0, 150, 20, 150, [(0, '#5A3214', 0.4), (1, '#5A3214', 0)]); c.rectangle(-140, 20, 280, 110); c.fill(); c.restore()
    col(c, '#FFFFFF', 0.4); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(7); c.arc(0, 0, 122, PI * 1.08, PI * 1.42); c.stroke()
    col(c, FB); c.move_to(-22, -118); c.curve_to(-10, -150, 6, -150, 4, -120); c.curve_to(16, -144, 30, -138, 24, -114); c.close_path(); c.fill()
    c.restore(); c.restore()

def human_crouch(c, x, y, s, t, reach=(-250, -330), a=1.0):
    """agachado mirando a la izquierda; reach = punto (local) donde apoya la mano"""
    sw, swd, je, jed = '#35B3A8', '#1F7F79', '#4A6CB3', '#2F4A85'
    c.save(); c.translate(x, y); c.scale(s, s); c.push_group()
    soft_shadow(c, 0, 2, 200, 36, 0.4)
    for sx in (-70, 44):
        lgrad(c, 0, -40, 0, 4, [(0, '#FFFFFF', 1), (1, '#D5DAE3', 1)]); rr(c, sx - 56, -38, 108, 42, 20); c.fill()
        col(c, '#B9C0CC'); rr(c, sx - 56, -12, 108, 14, 7); c.fill()
    ball(c, 30, -112, 104, 70, '#6A8CD3', je, jed, rot=-0.12)            # pierna trasera
    ball(c, -52, -118, 100, 72, '#6A8CD3', je, jed, rot=0.2)             # rodilla delantera
    c.save(); c.translate(10, -150); c.rotate(-0.16)
    lgrad(c, -112, 0, 112, 0, [(0, sw, 1), (0.5, sw, 1), (1, swd, 1)]); rr(c, -108, -330, 216, 330, 72); c.fill()
    lgrad(c, 0, -330, 0, -270, [(0, '#000000', 0.16), (1, '#000000', 0)]); rr(c, -108, -330, 216, 110, 72); c.fill()
    lgrad(c, 0, -400, 0, -330, [(0, SKIND, 1), (1, SKIN, 1)]); rr(c, -28, -368, 56, 60, 20); c.fill()
    c.save(); c.translate(-10, -440); c.rotate(0.1)
    ball(c, 0, 0, 94, 100, '#FFE2C4', SKIN, SKIND, lx=-0.3, ly=-0.4)
    lgrad(c, -100, 0, 100, 0, [(0, '#6B4433', 1), (1, HAIR, 1)])
    c.move_to(-96, -4); c.curve_to(-108, -124, 108, -124, 96, -4); c.curve_to(70, -64, -40, -72, -96, -4); c.fill()
    col(c, '#2E201A'); ell(c, -44, 8, 9.5, 11.5); c.fill(); ell(c, 18, 8, 9.5, 11.5); c.fill()
    col(c, '#FFFFFF'); c.arc(-47, 4, 3.2, 0, 2 * PI); c.fill(); c.arc(15, 4, 3.2, 0, 2 * PI); c.fill()
    col(c, '#E98F7E', 0.45); ell(c, -62, 36, 17, 11); c.fill(); ell(c, 44, 36, 17, 11); c.fill()
    col(c, '#8A3B32'); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(-34, 40); c.curve_to(-20, 60, -2, 60, 12, 40); c.stroke()
    c.restore(); c.restore()
    # brazo hacia el perro
    shx, shy = -62, -420; rx_, ry_ = reach; ry_ += math.sin(t * 5) * 10
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    col(c, swd); c.set_line_width(64); c.move_to(shx, shy); c.curve_to(shx - 60, shy + 70, rx_ + 80, ry_ - 30, rx_ + 26, ry_ - 6); c.stroke()
    col(c, sw); c.set_line_width(54); c.move_to(shx, shy); c.curve_to(shx - 60, shy + 70, rx_ + 80, ry_ - 30, rx_ + 26, ry_ - 6); c.stroke()
    ball(c, rx_, ry_, 36, 30, '#FFE2C4', SKIN, SKIND, rot=-0.3)
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()

def bubble(c, x, y, k, s, w=300, tail=1):
    if k <= 0.01: return
    c.save(); c.translate(x, y); c.scale(k, k)
    col(c, '#000000', 0.2); rr(c, -w / 2 + 4, -70, w, 150, 54); c.fill()
    col(c, '#FFFFFF'); rr(c, -w / 2, -80, w, 150, 54); c.fill(); c.move_to(tail * 20, 60); c.line_to(tail * 70, 132); c.line_to(tail * 90, 62); c.fill()
    text(c, s, 0, 22, 72, '#1F2A44'); c.restore()

# ---------- ESCENA 1: recibidor ----------
def s_hall(c, t):
    L2, L3, L5 = T['L02'], T['L03'], T['L05']
    if t < L5 - 1:
        k = sm(ramp(t, L2 - 0.15, 0.6)); cx, cy, z = lerp(520, 372, k), lerp(885, 905, k), lerp(1.16 + 0.007 * t, 1.5 + 0.01 * max(0, t - L2), k)
    else:
        cx, cy, z = 430, 915, 1.3 + 0.02 * (t - L5)
    c.save(); view(c, cx, cy, z)
    hall(c, 1.0); dof(c, 2.4); light_shaft(c, t)
    second = t >= L5 - 1
    wild = (1 - sm(ramp(t, L2 - 0.3, 0.5))) if not second else 0.0
    human(c, 745, 1300, 0.78, t, look=-1, wave=(sm(ramp(t, 0.15, 0.3)) * (1 - sm(ramp(t, 2.3, 0.4)))) if not second else 0)
    b = abs(math.sin(t * 9 + 0.9)) * 78 * wild
    tl = math.sin(t * 9 + 0.9) * 0.07 * wild + (0.24 * sm(ramp(t, L5 + 0.15, 0.35)) if second else 0.16 * sm(ramp(t, T['sepa'] - 0.4, 0.4)) * (1 - wild))
    dog_front(c, 330, 1345, 0.95, t, look=(0.9, -0.5), mood=1 if (wild > 0.3 or second) else 0.6, bounce=b, tilt=tl, wag=1, warm=0.3)
    if not second:
        if wild > 0.05:
            c.save(); c.push_group(); hearts_up(c, 330, 800, t, -1.6, n=5, spread=300)
            for i in range(10):
                kk = (t * 0.9 + i * 0.37) % 1.0; ang = i * 2.39; rad = 230 + 90 * ((i * 7) % 5) / 5
                spark(c, 330 + math.cos(ang) * rad, 1000 + math.sin(ang) * rad * 0.8, 22 * math.sin(kk * PI), a=math.sin(kk * PI))
            c.pop_group_to_source(); c.paint_with_alpha(wild); c.restore()
        o1 = 1 - sm(ramp(t, L2 - 0.3, 0.3))
        k1 = pop(ramp(t, T['minutos'] - 0.5, 0.28)) * o1
        if k1 > 0.01:
            c.save(); c.translate(745, 560); c.scale(k1, k1); chip(c, '2 MIN', 36, 0, 54, bg='#1F2A44'); clock(c, -112, 0, 44, 2 / 60 + 0.03); c.restore()
        calendar(c, 250, 572, pop(ramp(t, T['ano'] - 0.35, 0.3)) * o1, 'COMO SI…', '1 AÑO')
        o2 = 1 - sm(ramp(t, L3 - 0.25, 0.2))
        ka = pop(ramp(t, T['exag'] - 0.3, 0.28)) * o2; kb = pop(ramp(t, T['sepa'] - 0.3, 0.28)) * o2
        chip(c, 'EXAGERADO', 250, 610, 46, bg='#FFFFFF', fg='#1F2A44', k=ka)
        if ka > 0.9: strike(c, 'EXAGERADO', 250, 610, 46, ramp(t, T['exag'] + 0.35, 0.25))
        chip(c, 'NO SABE LA HORA', 330, 716, 44, bg='#FFFFFF', fg='#1F2A44', k=kb)
        if kb > 0.9: strike(c, 'NO SABE LA HORA', 330, 716, 44, ramp(t, T['paso'] - 0.2, 0.25))
    else:
        kq = pop(ramp(t, L5 + 0.1, 0.28))
        c.save(); c.translate(530, 730); c.scale(max(kq, 1e-3), max(kq, 1e-3)); c.rotate(0.18 + math.sin(t * 4) * 0.06)
        text(c, '?', 5, 68, 200, '#000000', 0.25); text(c, '?', 0, 62, 200, '#FFD84D'); c.restore()
        k1 = pop(ramp(t, T['dosmin'] - 0.45, 0.28))
        if k1 > 0.01:
            c.save(); c.translate(330, 640); c.scale(k1, k1); chip(c, '2 MIN', 36, 0, 54, bg='#1F2A44'); clock(c, -112, 0, 44, 2 / 60 + 0.03); c.restore()
    c.restore()

# ---------- ESCENA 2: Suecia ----------
INT = (0.30, 1.0, 0.89)      # contacto con el dueño al volver: 0,14 / 0,47 / 0,42 (Rehn y Keeling, 2011)
def s_suecia(c, t):
    t0 = T['L03']; z = 1.0 + 0.004 * (t - t0)
    c.save(); view(c, 540, 930, z)
    lgrad(c, 0, 0, 0, 1920, [(0, '#E6F5F2', 1), (1, '#C5E4DD', 1)]); c.rectangle(-200, -200, 1480, 2400); c.fill()
    rgrad(c, 540, 860, 100, 1000, [(0, '#FFFFFF', 0.5), (1, '#FFFFFF', 0)]); c.rectangle(-200, -200, 1480, 2400); c.fill()
    tg, tt_, tn = T['grabaron'], T['L04'], T['nota']
    oh = 1 - sm(ramp(t, tt_ - 0.2, 0.25)); on = pop(ramp(t, tn - 0.25, 0.3))
    chip(c, 'SUECIA · 2011', 300, 470, 44, bg='#1F2A44', k=pop(ramp(t, T['suecia'] - 0.25, 0.28)) * oh)
    chip(c, '12 perros', 720, 470, 44, bg='#FFD84D', fg='#1F2A44', k=pop(ramp(t, T['doce'] - 0.2, 0.28)) * oh)
    chip(c, 'INTENSIDAD DEL SALUDO', 540, 470, 44, bg='#1F2A44', k=pop(ramp(t, tt_ + 0.05, 0.28)) * (1 - sm(ramp(t, tn - 0.3, 0.25))))
    chip(c, 'SÍ NOTA CUÁNTO FALTASTE', 540, 470, 46, bg='#2E7D6B', k=on)
    labs = (('30 MIN', 'media', 0.125), ('2 H', 'dosh', 0.5), ('4 H', 'cuatro', 1.0))
    hl = (T['intenso_media'], T['tras'])          # cuándo se resalta cada fila en L04
    for i, (lab, key, fr) in enumerate(labs):
        y0 = 528 + i * 268; x, w, h = 250, 650, 204
        kk = pop(ramp(t, t0 - 0.05 + i * 0.1, 0.3))
        if kk <= 0.01: continue
        c.save(); c.translate(540, y0 + h / 2); c.scale(kk, kk); c.translate(-540, -(y0 + h / 2))
        glow = 0.0
        if t > tt_:
            if i == 1: glow = sm(ramp(t, T['tras'] + 0.2, 0.3)) * (1 - sm(ramp(t, T['intenso_media'] - 0.2, 0.3)))
            if i == 0: glow = sm(ramp(t, T['intenso_media'] - 0.1, 0.3)) * (1 - sm(ramp(t, tn - 0.3, 0.3)))
        if glow > 0.01:
            col(c, '#FFC629', 0.95 * glow); rr(c, 44, y0 - 14, 872, h + 68, 34); c.fill()
        kl = pop(ramp(t, T[key] - 0.3, 0.28))
        clock(c, 145, y0 + 84, 62, fr * min(1.0, ramp(t, T[key] - 0.2, 0.7)))
        if kl > 0.01:
            c.save(); c.translate(145, y0 + 190); c.scale(kl, kl); text(c, lab, 0, 14, 42, '#1F2A44'); c.restore()
        else: text(c, '?', 145, y0 + 204, 42, '#9AA7B5')
        room_top(c, x, y0, w, h)
        leave = sm(ramp(t, T['doce'] + 0.45 + i * 0.1, 0.6)); ret = sm(ramp(t, tg + 0.55 + i * 0.12, 0.5)); I = INT[i]
        hx_, hy_ = x + w / 2, y0 + 62
        dx_, dy_ = lerp(x + w * 0.26, x + w / 2 - 4, ret), lerp(y0 + h * 0.64, y0 + 152, ret)
        if leave < 0.99: human_top(c, lerp(x + w * 0.5, hx_, leave), lerp(y0 + h * 0.62, hy_ - 30, leave), 0.72, a=1 - leave)
        if ret > 0.02: human_top(c, hx_, hy_, 0.72 * (0.75 + 0.25 * ret), a=ret)
        jig = (math.sin(t * 15 + i) * 18 * I) if ret > 0.9 else 0
        ang = lerp(0.0, -PI / 2, ret)
        dog_top(c, dx_ + jig, dy_, 0.8, ang, t, wag=(I if ret > 0.9 else (0.5 if leave < 0.5 else 0.0)))
        if leave > 0.95 and ret < 0.05:
            for j in range(2):
                q = (t * 0.5 + j * 0.5) % 1; text(c, 'z', dx_ + 60 + j * 22 + q * 10, dy_ - 34 - q * 26 - j * 14, 28 + j * 8, '#5B6478', a=math.sin(q * PI) * 0.9)
        elif ret > 0.95 and I > 0.5:
            c.save(); c.rectangle(x + 20, y0 + 20, w - 40, h - 40); c.clip()
            for j in range(4):
                q = (t * 0.8 + j * 0.25 + i * 0.4) % 1; heart(c, dx_ - 200 + j * 132 + (40 if j > 1 else -40), y0 + 180 - q * 110, 17 * math.sin(q * PI), a=math.sin(q * PI))
            c.restore()
        kr = pop(ramp(t, tg - 0.2 + i * 0.08, 0.25))
        if kr > 0.01:
            bl = 1.0 if (t * 1.4) % 1 < 0.6 else 0.35
            col(c, '#1F2A44', 0.85 * kr); rr(c, x + w - 142, y0 + 30, 112, 44, 22); c.fill()
            col(c, '#FF3B30', bl * kr); c.arc(x + w - 118, y0 + 52, 10, 0, 2 * PI); c.fill(); text(c, 'REC', x + w - 70, y0 + 63, 28, '#FFFFFF', a=kr)
        kbar = eo(ramp(t, tt_ + 0.15 + i * 0.1, 0.7))
        if kbar > 0.01:
            by = y0 + h + 12
            col(c, '#FFFFFF', 0.9); rr(c, x, by, w, 30, 15); c.fill()
            ww = max(30, w * I * kbar); cc = ('#F5A94A', '#D67A1C') if i == 0 else ('#FF8FB1', '#F0457A')
            lgrad(c, 0, by, 0, by + 30, [(0, cc[0], 1), (1, cc[1], 1)]); rr(c, x, by, ww, 30, 15); c.fill()
            col(c, '#FFFFFF', 0.4); rr(c, x + 8, by + 5, max(8, ww - 16), 8, 4); c.fill()
        c.restore()
    c.restore()

# ---------- ESCENA 3: escáner ----------
def brain(c, x, y, s, lit, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    if lit > 0.02:
        g = lit * (0.85 + 0.15 * math.sin(t * 9))
        rgrad(c, 0, 0, 10, 230, [(0, '#FFE27A', 0.95 * g), (0.35, '#FFC629', 0.5 * g), (1, '#FFC629', 0)]); c.arc(0, 0, 230, 0, 2 * PI); c.fill()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(10):
            a = i * PI / 5 + t * 0.6; r0 = 96; r1 = 130 + 26 * math.sin(t * 7 + i)
            col(c, '#FFD84D', 0.9 * lit); c.set_line_width(7); c.move_to(math.cos(a) * r0, math.sin(a) * r0 * 0.8); c.line_to(math.cos(a) * r1, math.sin(a) * r1 * 0.8); c.stroke()
    col(c, '#000000', 0.18); ell(c, 3, 6, 84, 56); c.fill()
    for sx in (-1, 1):
        ball(c, sx * 36, 0, 46, 52, '#FFD3DC', '#F7A3B5', '#D97790', lx=-0.3, ly=-0.5)
        col(c, '#C8607A', 0.75); c.set_line_width(4); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(sx * 14, -30); c.curve_to(sx * 40, -34, sx * 30, -8, sx * 58, -12); c.stroke()
        c.move_to(sx * 16, 6); c.curve_to(sx * 36, -4, sx * 44, 22, sx * 66, 12); c.stroke()
        c.move_to(sx * 24, 34); c.curve_to(sx * 38, 24, sx * 46, 40, sx * 54, 32); c.stroke()
    col(c, '#C8607A', 0.6); c.set_line_width(4); c.move_to(0, -44); c.line_to(0, 44); c.stroke()
    ball(c, 0, 10, 17, 15, '#FFF6C9', lerp_col('#B98A9A', '#FFC629', lit), lerp_col('#8E6474', '#E09A12', lit))
    c.restore()
def lerp_col(a, b, k):
    A, B = hx(a), hx(b); k = cl(k)
    return '#%02X%02X%02X' % tuple(int(round(255 * lerp(A[i], B[i], k))) for i in range(3))
SAMP = (('OTRO PERRO', 'otro', 0), ('DESCONOCIDO', 'descon', 1), ('SU HUMANO', 'humano', 2))
def s_scan(c, t):
    t0, L7 = T['L06'], T['L07']; te = T['encendio']
    kpush = sm(ramp(t, te - 0.15, 0.45)) * (1 - sm(ramp(t, L7 - 0.25, 0.4)))
    z = lerp(1.0 + 0.004 * (t - t0), 1.14, kpush); cy = lerp(930, 950, kpush)
    c.save(); view(c, 540, cy, z)
    lgrad(c, 0, 0, 0, 1300, [(0, '#1C4A52', 1), (1, '#12343B', 1)]); c.rectangle(-200, -200, 1480, 1500); c.fill()
    rgrad(c, 540, 860, 100, 900, [(0, '#5FD0C4', 0.22), (1, '#5FD0C4', 0)]); c.rectangle(-200, -200, 1480, 1500); c.fill()
    lgrad(c, 0, 1300, 0, 1920, [(0, '#2B5F66', 1), (1, '#173E45', 1)]); c.rectangle(-200, 1300, 1480, 900); c.fill()
    lgrad(c, 0, 1300, 0, 1380, [(0, '#000000', 0.3), (1, '#000000', 0)]); c.rectangle(-200, 1300, 1480, 80); c.fill()
    # máquina
    if t < L7 - 0.2: lit = sm(ramp(t, te - 0.1, 0.35))
    else:
        lit = 0.12
        for (_, key, i) in SAMP:
            if t >= T[key] - 0.1: lit = 1.0 if i == 2 else 0.12
        if t >= T['humano'] - 0.1: lit = sm(ramp(t, T['humano'] - 0.1, 0.3))
    soft_shadow(c, 540, 1300, 470, 60, 0.5)
    lgrad(c, 170, 520, 910, 1280, [(0, '#FFFFFF', 1), (0.5, '#E9EEF3', 1), (1, '#B7C3CF', 1)]); rr(c, 170, 520, 740, 770, 130); c.fill()
    col(c, '#FFFFFF', 0.7); rr(c, 196, 540, 688, 60, 30); c.fill()
    lgrad(c, 0, 640, 0, 1160, [(0, '#C9D3DD', 1), (1, '#F4F7FA', 1)]); c.arc(540, 900, 262, 0, 2 * PI); c.fill()
    rgrad(c, 540, 900, 60, 236, [(0, '#3C5560', 1), (1, '#1B2B33', 1)]); c.arc(540, 900, 236, 0, 2 * PI); c.fill()
    if lit > 0.02: rgrad(c, 540, 880, 40, 236, [(0, '#FFE27A', 0.4 * lit), (1, '#FFE27A', 0)]); c.arc(540, 900, 236, 0, 2 * PI); c.fill()
    for i in range(3):
        on = 1.0 if (t * 2 + i * 0.33) % 1 < 0.5 else 0.35
        col(c, ('#39D98A', '#FFD84D', '#5FB6FF')[i], on); c.arc(250 + i * 40, 570, 10, 0, 2 * PI); c.fill()
    text(c, 'fMRI', 820, 584, 30, '#8A97A6')
    # perro dentro
    c.save(); c.arc(540, 900, 232, 0, 2 * PI); c.clip()
    md = 1 if (lit > 0.6 and t > te) else 0
    dog_front(c, 540, 1352, 1.0, t, look=(0.7, 0.1), mood=md, wag=0.3, tilt=0.03 * math.sin(t * 2), warm=0.4 + 0.6 * lit)
    lgrad(c, 0, 1060, 0, 1136, [(0, '#1B2B33', 0), (1, '#1B2B33', 0.75)]); c.rectangle(300, 1040, 480, 100); c.fill()
    c.restore()
    col(c, '#FFFFFF', 0.35); c.set_line_width(6); c.arc(540, 900, 249, PI * 1.1, PI * 1.45); c.stroke()
    # camilla
    lgrad(c, 0, 1136, 0, 1200, [(0, '#F4F7FA', 1), (1, '#AEBBC8', 1)]); rr(c, 330, 1136, 420, 58, 26); c.fill()
    lgrad(c, 0, 1190, 0, 1290, [(0, '#8C9AA8', 1), (1, '#5E6C7A', 1)]); rr(c, 470, 1190, 140, 104, 16); c.fill()
    # cerebro sobre la cabeza
    kb = pop(ramp(t, T['olor'] - 0.5, 0.3))
    if kb > 0.01: brain(c, 540, 846, 0.62 * kb, lit, t)
    # muestra de olor
    ko = sm(ramp(t, T['olor'] - 0.35, 0.45))
    if ko > 0.01:
        sc = '#FFC629'
        if t >= L7 - 0.2:
            sc = '#AEB7C4'
            if t >= T['humano'] - 0.15: sc = '#FFC629'
        px = lerp(1150, 800, ko); py = 990
        col(c, '#D9E1EA'); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(12); c.move_to(px + 30, py + 10); c.line_to(px + 300, py + 90); c.stroke()
        ball(c, px, py, 38, 34, '#FFFFFF', '#F1F4F8', '#C9D3DD')
        c.set_line_width(7)
        for j in range(3):
            col(c, sc, 0.9 * ko); c.set_dash([10, 16], -t * 60)
            c.move_to(px - 34, py - 10 + j * 12)
            c.curve_to(px - 90, py - 60 + j * 30 + math.sin(t * 3 + j) * 14, 660, 1010 - j * 24 + math.sin(t * 4 + j) * 12, 572, 968 + j * 4); c.stroke()
        c.set_dash([])
    c.restore()
    chip(c, 'ESCÁNER CEREBRAL', 540, 452, 44, bg='#FFFFFF', fg='#1F2A44', k=pop(ramp(t, T['escaner'] - 0.3, 0.28)) * (1 - sm(ramp(t, T['premios'] - 0.75, 0.25))))
    chip(c, 'ZONA DE LOS PREMIOS', 540, 452, 46, bg='#FFC629', fg='#1F2A44', k=pop(ramp(t, T['premios'] - 0.5, 0.28)) * (1 - sm(ramp(t, L7 - 0.25, 0.25))))
    if t > T['humano']:
        hearts_up(c, 540, 690, t, T['humano'] + 0.1, n=5, spread=360)
        chip(c, 'SU HUMANO', 540, 452, 50, bg='#FFC629', fg='#1F2A44', k=pop(ramp(t, T['humano'] + 0.05, 0.28)))
    # tarjetas de muestras (HUD)
    for (lab, key, i) in SAMP:
        kk = pop(ramp(t, T[key] - 0.3, 0.28))
        if kk <= 0.01: continue
        x = 185 + i * 275; y = 1408; win = (i == 2)
        dim = sm(ramp(t, T[key] + 0.45, 0.3)) if not win else 0
        c.save(); c.translate(x, y); c.scale(kk, kk); c.push_group()
        col(c, '#000000', 0.25); rr(c, -121, -56, 250, 130, 30); c.fill()
        if win: lgrad(c, 0, -65, 0, 65, [(0, '#FFE27A', 1), (1, '#FFC629', 1)])
        else: col(c, '#FFFFFF')
        rr(c, -125, -65, 250, 130, 30); c.fill()
        if i == 0:
            ball(c, 0, -22, 26, 24, '#C9CED6', '#9AA0AC', '#7D8390'); ball(c, -24, -30, 9, 16, '#9AA0AC', '#878D99', '#6E7480', rot=0.4); ball(c, 24, -30, 9, 16, '#9AA0AC', '#878D99', '#6E7480', rot=-0.4)
            ball(c, 0, -12, 12, 10, '#FFFFFF', '#E3E6EB', '#C9CED6'); col(c, '#4A4F59'); ell(c, 0, -16, 5, 4); c.fill()
        elif i == 1:
            ball(c, 0, -24, 23, 24, '#C9CED6', '#B4BAC4', '#9AA0AC'); col(c, '#8C929E'); c.move_to(-24, -26); c.curve_to(-26, -56, 26, -56, 24, -26); c.curve_to(16, -42, -10, -42, -24, -26); c.fill()
            text(c, '?', 0, -12, 28, '#5B6478')
        else:
            ball(c, 0, -24, 23, 24, '#FFE2C4', SKIN, SKIND); col(c, HAIR); c.move_to(-24, -26); c.curve_to(-26, -56, 26, -56, 24, -26); c.curve_to(16, -42, -10, -42, -24, -26); c.fill()
            col(c, '#2E201A'); ell(c, -8, -22, 3, 3.6); c.fill(); ell(c, 8, -22, 3, 3.6); c.fill()
        text(c, lab, 0, 44, 28, '#1F2A44')
        c.pop_group_to_source(); c.paint_with_alpha(1 - 0.45 * dim); c.restore()
        if not win: xmark(c, x + 84, y - 44, 20, ramp(t, T[key] + 0.4, 0.25) * (kk > 0.9), lw=10)
    source_card(c, 'Berns, Brooks y Spivak, 2015', 'Behavioural Processes · 12 perros', t, T['L06'] + 1.2, T['L07'] - 0.2, y=1384)

# ---------- ESCENA 4: lo que ve tu perro ----------
def s_pov(c, t):
    t0 = T['L08']; ta, tb = T['abres'], T['vevolver']
    z = 1.0 + 0.007 * (t - t0) + 0.07 * sm(ramp(t, tb - 0.1, 0.6))
    c.save(); view(c, 560, 960, z)
    lgrad(c, 0, 0, 0, 1320, [(0, '#F3DDBD', 1), (1, '#E8C292', 1)]); c.rectangle(-200, -200, 1480, 1520); c.fill()
    X0, X1, Y0, Y1 = 400, 900, 440, 1320
    d = sm(ramp(t, ta - 0.25, 0.5)); gold = sm(ramp(t, tb - 0.05, 0.55))
    c.save(); c.rectangle(X0, Y0, X1 - X0, Y1 - Y0); c.clip()
    lgrad(c, 0, Y0, 0, Y1, [(0, '#D5E0EE', 1), (1, '#B4C3D8', 1)]); c.paint()
    rgrad(c, 650, 900, 40, 520, [(0, '#FFFFFF', 0.8), (1, '#FFFFFF', 0)]); c.paint()
    if gold > 0.01:
        lgrad(c, 0, Y0, 0, Y1, [(0, '#FFF3C4', gold), (1, '#FFDE8A', gold)]); c.paint()
        for i in range(12):
            a = i * PI / 6 + t * 0.25; col(c, '#FFFFFF', 0.33 * gold)
            c.move_to(650, 900); c.line_to(650 + math.cos(a - 0.09) * 900, 900 + math.sin(a - 0.09) * 900); c.line_to(650 + math.cos(a + 0.09) * 900, 900 + math.sin(a + 0.09) * 900); c.close_path(); c.fill()
        rgrad(c, 650, 880, 40, 420, [(0, '#FFFFFF', 0.85 * gold), (1, '#FFFFFF', 0)]); c.paint()
    lgrad(c, 0, 1240, 0, 1320, [(0, '#93A2B8', 1 - gold * 0.6), (1, '#7C8BA3', 1 - gold * 0.6)]); c.rectangle(X0, 1240, 500, 80); c.fill()
    if d > 0.3:
        if gold < 0.99:
            human(c, 650, 1296, 0.72, t, grey=True, a=(1 - gold))
            if gold < 0.5:
                ball(c, 748, 1150, 44, 52, '#8C929E', '#6E7480', '#555B66'); col(c, '#6E7480'); c.move_to(736, 1104); c.line_to(748, 1078); c.line_to(762, 1104); c.fill()
        if gold > 0.01: human(c, 650, 1296, 0.72, t, look=-1, a=gold, wave=0)
    c.restore()
    # hoja
    cw = (1 - d) * 500
    if cw > 2:
        lgrad(c, X0, 0, X0 + cw, 0, [(0, '#B84A33', 1), (1, '#D8644A', 1)]); c.rectangle(X0, Y0, cw, Y1 - Y0); c.fill()
        if cw > 260:
            for (py, ph) in ((Y0 + 70, 320), (Y0 + 460, 350)):
                col(c, '#FFFFFF', 0.12); rr(c, X0 + 60, py, cw - 120, ph, 14); c.fill()
            ball(c, X0 + cw - 50, 900, 22, 22, '#FFF3A6', '#FFD03A', '#B98A16')
    if d > 0.02:
        lgrad(c, X0 - 90 * d, 0, X0, 0, [(0, '#8E3524', 1), (1, '#B84A33', 1)])
        c.move_to(X0, Y0); c.line_to(X0 - 90 * d, Y0 - 36 * d); c.line_to(X0 - 90 * d, Y1 + 70 * d); c.line_to(X0, Y1); c.close_path(); c.fill()
    for (fx, fy, fw, fh) in ((X0 - 44, Y0 - 44, 44, Y1 - Y0 + 44), (X1, Y0 - 44, 44, Y1 - Y0 + 44), (X0 - 44, Y0 - 44, 588, 44)):
        lgrad(c, fx, fy, fx + fw, fy + (0 if fw < fh else fh), [(0, '#FFFFFF', 1), (1, '#E6DCCB', 1)]); c.rectangle(fx, fy, fw, fh); c.fill()
    wood_floor(c, -200, 1280, 1320, 560)
    if d > 0.05:
        lgrad(c, 0, 1320, 0, 1900, [(0, '#FFF0B8' if gold > 0.5 else '#FFFFFF', 0.45 * d), (1, '#FFF0B8', 0)])
        c.move_to(X0, 1320); c.line_to(X1, 1320); c.line_to(1180, 1920); c.line_to(140, 1920); c.close_path(); c.fill()
    frame_pic(c, 120, 640, 170, 210, '#F2A57B')
    dog_back(c, 235, 1600, 1.0, t, wag=0.25 + 0.75 * max(d, gold), tilt=0.06 * math.sin(t * 3) * gold)
    if gold > 0.3:
        for i in range(12):
            kk = (t * 0.8 + i * 0.37) % 1.0; ang = i * 2.39; rad = 250 + 130 * ((i * 7) % 5) / 5
            spark(c, 650 + math.cos(ang) * rad * 0.8, 880 + math.sin(ang) * rad, 24 * math.sin(kk * PI) * gold, a=math.sin(kk * PI))
    ka = pop(ramp(t, T['alguien'] - 0.2, 0.28)) * (1 - sm(ramp(t, tb + 0.25, 0.25)))
    chip(c, 'ALGUIEN QUE BAJÓ LA BASURA', 560, 506, 36, bg='#FFFFFF', fg='#5B6478', k=ka, pad=22)
    if ka > 0.9: strike(c, 'ALGUIEN QUE BAJÓ LA BASURA', 560, 506, 36, ramp(t, tb - 0.25, 0.3))
    chip(c, 'LO MEJOR DE SU DÍA', 560, 506, 50, bg='#FFC629', fg='#1F2A44', k=pop(ramp(t, T['mejor'] - 0.3, 0.3)))
    c.restore()

# ---------- ESCENA 5: agáchate ----------
def ring(c, x, y, r, k, label):
    col(c, '#000000', 0.18); c.arc(x + 2, y + 6, r, 0, 2 * PI); c.fill()
    col(c, '#FFFFFF'); c.arc(x, y, r, 0, 2 * PI); c.fill()
    col(c, '#E6EAF0'); c.set_line_width(16); c.arc(x, y, r - 18, 0, 2 * PI); c.stroke()
    if k > 0.005:
        col(c, '#2E7D6B'); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(x, y, r - 18, -PI / 2, -PI / 2 + 2 * PI * cl(k)); c.stroke()
    text(c, label, x, y + 24, 66, '#1F2A44')
def s_crouch(c, t):
    t0 = T['L09']; tg = T['agachate']; kc = sm(ramp(t, tg - 0.15, 0.4))
    z = lerp(1.16 + 0.006 * (t - t0), 1.3 + 0.012 * max(0, t - tg), kc); cx = lerp(520, 490, kc); cy = lerp(885, 940, kc)
    c.save(); view(c, cx, cy, z)
    hall(c, 0.0); dof(c, 2.4)
    calm = kc
    if kc < 0.99: human(c, 730, 1300, 0.78, t, look=-1, a=1 - kc)
    b = abs(math.sin(t * 9)) * 60 * (1 - calm)
    dog_front(c, 330, 1345, 0.95, t, look=(0.9, -0.5 + 0.4 * calm), mood=1, bounce=b, tilt=math.sin(t * 9) * 0.06 * (1 - calm) + 0.08 * calm, wag=1 - 0.4 * calm, warm=0.3 + 0.5 * calm)
    if kc > 0.01:
        human_crouch(c, 680, 1322, 0.86, t, reach=(-300, -545), a=kc)
        if kc > 0.8: hearts_up(c, 560, 700, t, tg + 0.4, n=3, spread=150)
    o1 = 1 - sm(ramp(t, T['yaya'] - 0.45, 0.25))
    chip(c, 'LA PRÓXIMA VEZ…', 320, 600, 48, bg='#FFFFFF', fg='#1F2A44', k=pop(ramp(t, t0 + 0.2, 0.28)) * o1)
    o2 = 1 - sm(ramp(t, tg - 0.02, 0.18)); kb = pop(ramp(t, T['yaya'] - 0.3, 0.28)) * o2
    bubble(c, 640, 540, kb, '«ya, ya»', w=360, tail=1)
    if kb > 0.5: xmark(c, 640, 536, 62, ramp(t, T['yaya'] + 0.72, 0.22), lw=20)
    kr = pop(ramp(t, T['diez'] - 0.5, 0.3))
    if kr > 0.01:
        k10 = ramp(t, T['diez'] - 0.35, 1.5)
        c.save(); c.translate(300, 640); c.scale(kr, kr); ring(c, 0, 0, 96, k10, str(int(round(k10 * 10)))); c.restore()
        chip(c, 'SEGUNDOS', 300, 772, 36, bg='#2E7D6B', k=kr, pad=20)
    c.restore()

# ---------- ESCENA 6: tú ----------
def tile(c, x, y, k, kind, lab):
    if k <= 0.01: return
    c.save(); c.translate(x, y); c.scale(k, k)
    col(c, '#000000', 0.2); rr(c, -86, -80, 180, 180, 40); c.fill()
    lgrad(c, 0, -90, 0, 90, [(0, '#FFFFFF', 1), (1, '#EEF1F6', 1)]); rr(c, -90, -90, 180, 180, 40); c.fill()
    if kind == 'work':
        lgrad(c, 0, -50, 0, 20, [(0, '#5B6B8C', 1), (1, '#2F3B57', 1)]); rr(c, -52, -50, 104, 70, 10); c.fill()
        col(c, '#8FD3FF'); rr(c, -44, -42, 88, 54, 6); c.fill(); col(c, '#FFFFFF', 0.8); rr(c, -34, -32, 44, 8, 4); c.fill(); rr(c, -34, -16, 62, 8, 4); c.fill()
        lgrad(c, 0, 22, 0, 40, [(0, '#C9D1DE', 1), (1, '#8A93A3', 1)]); rr(c, -66, 22, 132, 16, 8); c.fill()
    elif kind == 'friends':
        for (fx, cc, hc) in ((-30, '#F7CBA4', '#4B2E22'), (30, '#E0A47C', '#C9792B')):
            ball(c, fx, -18, 26, 27, '#FFE2C4', cc, '#C98C62'); col(c, hc); c.move_to(fx - 27, -20); c.curve_to(fx - 30, -54, fx + 30, -54, fx + 27, -20); c.curve_to(fx + 16, -38, fx - 12, -38, fx - 27, -20); c.fill()
            lgrad(c, 0, 12, 0, 48, [(0, '#FF8FB1' if fx > 0 else '#6C8FE0', 1), (1, '#F0457A' if fx > 0 else '#3F60B0', 1)]); rr(c, fx - 30, 12, 60, 36, 16); c.fill()
    else:
        lgrad(c, -34, 0, 34, 0, [(0, '#3B4664', 1), (1, '#1F2A44', 1)]); rr(c, -34, -62, 68, 112, 14); c.fill()
        col(c, '#FFFFFF'); rr(c, -27, -52, 54, 88, 8); c.fill()
        for j, cc in enumerate(('#FF8FB1', '#FFD84D', '#7FCBBF')): col(c, cc); rr(c, -21, -44 + j * 26, 42, 18, 6); c.fill()
        ball(c, 34, -58, 17, 17, '#FF8A80', '#E5352B', '#B81F18'); text(c, '9', 34, -49, 24, '#FFFFFF')
    c.restore()
    chip(c, lab, x, y + 138, 34, bg='#1F2A44', k=k, pad=18)
def s_tu(c, t):
    t0 = T['L10']; z = 1.24 + 0.012 * (t - t0)
    c.save(); view(c, 540, 930, z)
    lgrad(c, 0, 0, 0, 1920, [(0, '#E8ECFB', 1), (1, '#C9D2F2', 1)]); c.rectangle(-200, -200, 1480, 2400); c.fill()
    rgrad(c, 540, 900, 80, 900, [(0, '#FFFFFF', 0.6), (1, '#FFFFFF', 0)]); c.rectangle(-200, -200, 1480, 2400); c.fill()
    lgrad(c, 0, 1300, 0, 1920, [(0, '#B4BFE6', 1), (1, '#98A5D6', 1)]); c.rectangle(-200, 1300, 1480, 900); c.fill()
    lgrad(c, 0, 1300, 0, 1370, [(0, '#3B4680', 0.22), (1, '#3B4680', 0)]); c.rectangle(-200, 1300, 1480, 70); c.fill()
    human(c, 540, 1420, 0.80, t, look=math.sin(t * 2.2) * 0.8)
    tile(c, 245, 700, pop(ramp(t, T['trabajo'] - 0.3, 0.28)), 'work', 'TRABAJO')
    tile(c, 800, 700, pop(ramp(t, T['amigos'] - 0.3, 0.28)), 'friends', 'AMIGOS')
    tile(c, 245, 1050, pop(ramp(t, T['movil'] - 0.3, 0.28)), 'phone', 'PLANES')
    chip(c, 'TÚ', 540, 600, 60, bg='#1F2A44', k=pop(ramp(t, t0 + 0.02, 0.26)))
    c.restore()

# ---------- ESCENA 7: él ----------
def s_el(c, t):
    t0 = T['el']; z = 1.02 + 0.03 * (t - t0)
    c.save(); view(c, 600, 1010, z)
    hall(c, 0.0, dusk=1.0); dof(c, 3.0)
    rgrad(c, 690, 1180, 60, 520, [(0, '#FFE9A8', 0.42), (1, '#FFE9A8', 0)]); c.arc(690, 1180, 520, 0, 2 * PI); c.fill()
    dog_back(c, 690, 1420, 0.95, t, wag=0.3, tilt=0.05 * math.sin(t * 1.6))
    q = ((t - t0) * 0.55) % 1.0
    heart(c, 690 + math.sin(t * 2) * 14, 860 - q * 150, 26 * math.sin(q * PI), a=math.sin(q * PI))
    chip(c, 'ÉL TE TIENE A TI', 600, 560, 52, bg='#FFC629', fg='#1F2A44', k=pop(ramp(t, T['tiene'] - 0.25, 0.3)))
    c.restore()

# ---------- ESCENA 8: cierre ----------
def s_fin(c, t):
    t0 = T['cierre']; z = 1.05 + 0.012 * (t - t0)
    c.save(); view(c, 500, 1000, z)
    hall(c, 0.0); dof(c, 2.4)
    rgrad(c, 480, 1050, 80, 620, [(0, '#FFF3C4', 0.55), (1, '#FFF3C4', 0)]); c.arc(480, 1050, 620, 0, 2 * PI); c.fill()
    dog_front(c, 340, 1345, 0.95, t, look=(0.9, -0.3), mood=1, bounce=abs(math.sin(t * 7)) * 10, tilt=0.1, wag=1, warm=0.8)
    human_crouch(c, 670, 1322, 0.86, t, reach=(-290, -545))
    hearts_up(c, 470, 760, t, t0 - 1.2, n=6, spread=380)
    k = sm(ramp(t, t0 + 0.3, 1.5))
    def pp(kk): return lerp(-80, 760, kk), 1180 - math.sin(kk * PI) * 300 - kk * 520
    col(c, '#FFFFFF', 0.9); c.set_line_width(6); c.set_dash([4, 18]); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(41):
        qq = pp(k * j / 40); c.move_to(*qq) if j == 0 else c.line_to(*qq)
    c.stroke(); c.set_dash([])
    px, py = pp(k); qx, qy = pp(min(1, k + 0.02)); ang = math.atan2(qy - py, qx - px) if k < 0.98 else -0.5
    c.save(); c.translate(px, py); c.rotate(ang); c.scale(1.5, 1.5)
    col(c, '#000000', 0.15); c.move_to(60, 8); c.line_to(-50, 38); c.line_to(-30, 8); c.close_path(); c.fill()
    col(c, '#FFFFFF'); c.move_to(60, 0); c.line_to(-50, -36); c.line_to(-30, 0); c.close_path(); c.fill()
    col(c, '#DCE6F2'); c.move_to(60, 0); c.line_to(-50, 30); c.line_to(-30, 0); c.close_path(); c.fill()
    col(c, '#B9C7DA'); c.move_to(-30, 0); c.line_to(-36, 26); c.line_to(-10, 6); c.close_path(); c.fill(); c.restore()
    chip(c, 'ENVÍASELO', 330, 560, 60, bg='#E5352B', k=pop(ramp(t, t0 + 0.35, 0.28)))
    c.restore()

def scenes():
    return [(0.0, s_hall), (T['L03'] - 0.12, s_suecia), (T['L05'] - 0.08, s_hall), (T['L06'] - 0.1, s_scan), (T['L08'] - 0.12, s_pov),
            (T['L09'] - 0.12, s_crouch), (T['L10'] - 0.1, s_tu), (T['el'] - 0.1, s_el), (T['cierre'] - 0.15, s_fin)]
SC = scenes()
def frame(c, t):
    fn = SC[0][1]; tc = 0.0
    for (t0, f) in SC:
        if t >= t0: fn = f; tc = t0
    p = 1 + (0.055 * (1 - eo((t - tc) / 0.28)) if tc > 0 else 0) + 0.0
    sway_x = math.sin(t * 0.9) * 5 + math.sin(t * 0.37 + 1) * 4; sway_y = math.sin(t * 0.7 + 2) * 4
    c.save(); c.rectangle(0, 0, W, H); c.clip()
    c.translate(540 + sway_x, 960 + sway_y); c.scale(p * 1.012, p * 1.012); c.translate(-540, -960)
    fn(c, t); c.restore()
    post()
    if fn is s_suecia: source_card(c, 'Rehn y Keeling, 2011', 'Applied Animal Behaviour Science', t, T['L03'] + 1.2, T['L05'] - 0.3, y=1398)
    rgrad(c, 540, 960, 640, 1250, [(0, '#000000', 0), (1, '#000000', 0.3)]); c.rectangle(0, 0, W, H); c.fill()
    R.subs(c, t)

def main():
    a = float(sys.argv[1]); b = float(sys.argv[2]); out = sys.argv[3]
    global SURF
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf); SURF = surf
    if out.endswith('.png'):
        frame(c, a); surf.write_to_png(out); return
    tmp = out.replace('.mp4', '.tmp.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '15', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for n in range(round(a * FPS), round(b * FPS)):
        frame(c, n / FPS); surf.flush(); p.stdin.write(surf.get_data())
    p.stdin.close()
    if p.wait() == 0: os.rename(tmp, out)
if __name__ == '__main__': main()
