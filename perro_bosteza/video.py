import sys, os, json, math, subprocess
import cairocffi as cairo
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'perro_bano', 'v2')); sys.path.insert(0, os.path.join(HERE, '..', 'perro_recibe'))
import render as R
import video as V
from render import (cl, sm, eo, pop, ramp, lerp, hx, col, rr, ell, font, tw, text, lgrad, rgrad, ball, soft_shadow, strike, xmark,
                    heart, spark, hearts_up, wood_floor, plant, frame_pic, FL, FB, FD, EL, EB, ED, CL_, CB, CD, SKIN, SKIND, HAIR, W, H, FPS, PI)
from video import chip, view, source_card, human_crouch, dof, post
T = json.load(open(os.path.join(HERE, 'tiempos.json')))
WORDS = json.load(open(os.path.join(HERE, 'subs.json')))
END = T['end']
R.WORDS = WORDS; R.END = END; R.CH = R.chunks()

def yawn(t, t0, d=1.5):
    """0→1→0: abre en 0,35 s, aguanta y cierra"""
    return sm(ramp(t, t0, 0.35)) * (1 - sm(ramp(t, t0 + d - 0.4, 0.4)))

# ---------- personajes con bostezo ----------
def dog(c, x, y, s, t, yk=0.0, look=(0.9, -0.2), mood=0.6, tilt=0.0, wag=0.6, bounce=0.0, warm=0.3):
    tilt = tilt - 0.16 * yk
    c.save(); c.translate(x, y); c.scale(1 - 0.006 * math.sin(t * 3.1), 1 + 0.013 * math.sin(t * 3.1)); c.translate(-x, -y)
    V._d0(c, x, y, s, t, look=look, mood=(0.0 if yk > 0.25 else mood), tilt=tilt, wag=wag, bounce=bounce, warm=warm)
    if yk > 0.02:
        c.save(); c.translate(x, y); c.scale(s, s); c.translate(0, -bounce - 300); c.rotate(tilt); c.translate(0, -105)
        if yk > 0.45:
            lx, ly = look[0] * 9, look[1] * 9
            for sx in (-1, 1):
                ex, ey = sx * 52 + lx, -22 + ly
                if sx < 0: ball(c, ex, ey, 29, 31, '#F8D49A', '#EDB465', '#D99A4E', lx=-0.2, ly=-0.3)
                else: ball(c, ex, ey, 29, 31, EL, EB, EB, lx=-0.2, ly=-0.3)
                col(c, '#2B1810'); c.set_line_width(7.5); c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.move_to(ex - 19, ey + 6); c.curve_to(ex - 8, ey - 8, ex + 8, ey - 8, ex + 19, ey + 6); c.stroke()
        cy = 74 + 44 * yk; rx_ = 30 + 20 * yk; ry_ = 8 + 60 * yk
        ball(c, 0, cy + 6, rx_ + 22, ry_ + 16, '#FFFFFF', CB, '#DDB683', lx=-0.25, ly=-0.6)                  # mandíbula
        lgrad(c, 0, cy - ry_, 0, cy + ry_, [(0, '#3A0F18', 1), (1, '#7A2030', 1)]); ell(c, 0, cy, rx_, ry_); c.fill()
        c.save(); ell(c, 0, cy, rx_, ry_); c.clip()
        ball(c, 0, cy + ry_ * 0.62, rx_ * 0.8, ry_ * 0.55, '#FFB3C0', '#FF7D93', '#D9506C')
        col(c, '#D9506C', 0.7); c.set_line_width(3); c.move_to(0, cy + ry_ * 0.25); c.line_to(0, cy + ry_ * 0.95); c.stroke()
        col(c, '#FFFFFF')
        for sx in (-1, 1): c.move_to(sx * rx_ * 0.72, cy - ry_ * 0.75); c.line_to(sx * rx_ * 0.5, cy - ry_ * 0.25); c.line_to(sx * rx_ * 0.3, cy - ry_ * 0.92); c.close_path(); c.fill()
        c.restore()
        # hocico y trufa encima otra vez
        ball(c, 0, 40, 60, 30, '#FFFFFF', CB, '#DDB683', lx=-0.25, ly=-0.6)
        lgrad(c, 0, 4, 0, 46, [(0, '#5A3A2C', 1), (1, '#24130D', 1)])
        c.move_to(-26, 22); c.curve_to(-26, 4, 26, 4, 26, 22); c.curve_to(24, 46, -24, 46, -26, 22); c.fill()
        col(c, '#FFFFFF', 0.5); ell(c, -8, 15, 9, 4.5); c.fill()
        c.restore()
    c.restore()

def _face_yawn(c, yk, ex0, ex1, mx, my, skin=True):
    if yk < 0.03: return
    if yk > 0.45 and skin:
        for ex in (ex0, ex1):
            ball(c, ex, 8, 15, 16, '#FFE2C4', SKIN, SKIN)
            col(c, '#2E201A'); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(ex - 12, 12); c.curve_to(ex - 5, 2, ex + 5, 2, ex + 12, 12); c.stroke()
    if skin: ball(c, mx, my, 30, 17, SKIN, SKIN, SKIN)
    ry_ = 5 + 30 * yk; rx_ = 15 + 9 * yk; cy = my + 10 * yk
    lgrad(c, 0, cy - ry_, 0, cy + ry_, [(0, '#3A0F18' if skin else '#6E7480', 1), (1, '#7A2030' if skin else '#8C929E', 1)]); ell(c, mx, cy, rx_, ry_); c.fill()
    if skin:
        c.save(); ell(c, mx, cy, rx_, ry_); c.clip(); ball(c, mx, cy + ry_ * 0.7, rx_ * 0.8, ry_ * 0.5, '#FFB3C0', '#FF7D93', '#D9506C')
        col(c, '#FFFFFF'); rr(c, mx - rx_ * 0.6, cy - ry_ - 4, rx_ * 1.2, 10 + 4 * yk, 5); c.fill(); c.restore()
def person(c, x, y, s, t, yk=0.0, look=0.0, grey=False, a=1.0):
    c.save(); c.translate(x, y); c.scale(1, 1 + 0.009 * math.sin(t * 2.3)); c.translate(-x, -y)
    V._h0(c, x, y, s, t, grey=grey, look=look, a=a)
    if yk > 0.03 and a > 0.5:
        c.save(); c.translate(x, y); c.scale(s, s); c.translate(look * 8, -737)
        _face_yawn(c, yk, -32 + look * 9, 32 + look * 9, look * 6, 48, skin=not grey); c.restore()
    c.restore()
def crouch(c, x, y, s, t, yk=0.0, reach=(-150, -210)):
    human_crouch(c, x, y, s, t, reach=reach)
    if yk > 0.03:
        c.save(); c.translate(x, y); c.scale(s, s); c.translate(10, -150); c.rotate(-0.16); c.translate(-10, -440); c.rotate(0.1)
        _face_yawn(c, yk, -44, 18, -11, 46); c.restore()
def zzz(c, x, y, t, k=1.0, colr='#FFFFFF'):
    for j in range(3):
        q = (t * 0.7 + j * 0.33) % 1; text(c, 'o', x + j * 16 + q * 26, y - q * 90 - j * 10, 26 + j * 10, colr, a=math.sin(q * PI) * 0.85 * k)

# ---------- salón ----------
def sala(c, t, dusk=0.0):
    lgrad(c, 0, 0, 0, 1230, [(0, '#E2EFE8', 1), (1, '#C2DCD1', 1)]); c.rectangle(-300, -300, 1680, 1530); c.fill()
    # ventana al atardecer
    col(c, '#000000', 0.12); rr(c, 96, 468, 340, 440, 22); c.fill()
    col(c, '#FFFFFF'); rr(c, 86, 456, 340, 440, 22); c.fill()
    c.save(); rr(c, 104, 474, 304, 404, 12); c.clip()
    lgrad(c, 0, 474, 0, 878, [(0, '#7F8FD9', 1), (0.55, '#F7A77E', 1), (1, '#FFD98A', 1)]); c.paint()
    rgrad(c, 300, 820, 10, 220, [(0, '#FFF6C9', 0.95), (1, '#FFF6C9', 0)]); c.paint()
    col(c, '#5E6FA8', 0.55); c.move_to(104, 878); c.line_to(104, 800); c.line_to(170, 760); c.line_to(170, 820); c.line_to(250, 790); c.line_to(250, 840); c.line_to(330, 770); c.line_to(408, 830); c.line_to(408, 878); c.fill()
    c.restore()
    col(c, '#FFFFFF'); c.rectangle(250, 474, 12, 404); c.fill(); c.rectangle(104, 668, 304, 12); c.fill()
    for (cx0, sgn) in ((70, 1), (442, -1)):
        lgrad(c, cx0 - 40, 0, cx0 + 40, 0, [(0, '#F2B6A0', 1), (1, '#E08E76', 1)])
        c.move_to(cx0 - 34, 440); c.line_to(cx0 + 34, 440); c.curve_to(cx0 + 30, 640, cx0 + 44 * sgn + 10, 800, cx0 + 30, 940); c.line_to(cx0 - 30, 940); c.curve_to(cx0 - 44, 800, cx0 - 30, 640, cx0 - 34, 440); c.fill()
    lgrad(c, 0, 428, 0, 448, [(0, '#C9905B', 1), (1, '#9B6A3A', 1)]); rr(c, 20, 428, 470, 20, 10); c.fill()
    frame_pic(c, 640, 520, 170, 210, '#8FC1B5'); frame_pic(c, 840, 580, 130, 150, '#F2A57B')
    # sofá
    soft_shadow(c, 700, 1236, 520, 50, 0.3)
    lgrad(c, 0, 860, 0, 1200, [(0, '#F3C767', 1), (1, '#D99A2B', 1)]); rr(c, 330, 860, 760, 330, 70); c.fill()
    lgrad(c, 0, 860, 0, 940, [(0, '#FFFFFF', 0.3), (1, '#FFFFFF', 0)]); rr(c, 350, 872, 720, 90, 50); c.fill()
    for ax in (290, 1040): lgrad(c, 0, 980, 0, 1230, [(0, '#EDBB55', 1), (1, '#C98A22', 1)]); rr(c, ax, 980, 110, 250, 50); c.fill()
    lgrad(c, 0, 1060, 0, 1200, [(0, '#F7D27C', 1), (1, '#DFA233', 1)]); rr(c, 380, 1060, 680, 150, 46); c.fill()
    ball(c, 500, 1010, 86, 70, '#A8E0D6', '#5FB8AA', '#3E8F83', rot=-0.2); ball(c, 940, 1016, 80, 66, '#FFC2B0', '#F08A6C', '#C9654A', rot=0.25)
    # suelo y alfombra
    wood_floor(c, -300, 1380, 1230, 540)
    lgrad(c, 0, 1192, 0, 1230, [(0, '#FFFFFF', 1), (1, '#E0E8E3', 1)]); c.rectangle(-300, 1192, 600, 38); c.fill()
    lgrad(c, 0, 1270, 0, 1460, [(0, '#8FD0C4', 0.95), (1, '#5FAE9F', 0.95)]); ell(c, 520, 1370, 520, 100); c.fill()
    col(c, '#FFFFFF', 0.45); c.set_line_width(6); ell(c, 520, 1370, 470, 78); c.stroke()
    plant(c, 1010, 1290, 0.85)
    if dusk > 0: col(c, '#2A2250', 0.3 * dusk); c.rectangle(-300, -300, 1680, 2500); c.fill()
def sun_shaft(c, t):
    lgrad(c, 260, 500, 700, 1500, [(0, '#FFE9B0', 0.36), (1, '#FFE9B0', 0)])
    c.move_to(104, 474); c.line_to(408, 474); c.line_to(1250, 1900); c.line_to(300, 1900); c.close_path(); c.fill()
    for i in range(20):
        q = (t * 0.06 + i * 0.137) % 1.0; x = 200 + (i * 97) % 640 + math.sin(t * 0.7 + i) * 16; y = 1260 - q * 700 + math.sin(i * 3.1) * 40
        col(c, '#FFFFFF', 0.5 * math.sin(q * PI)); c.arc(x, y, 2.2 + (i % 3), 0, 2 * PI); c.fill()
DOGP = (320, 1345, 0.95); HUMP = (700, 1326, 0.86)

# ---------- 1: gancho ----------
def s_gancho(c, t):
    tt, tc, tq = T['tambien'], T['copiando'], T['quiere']
    k = sm(ramp(t, tt - 0.35, 0.55)); k2 = sm(ramp(t, tq - 0.9, 0.6))
    cx = lerp(lerp(545, 390, k), 500, k2); cy = lerp(lerp(900, 935, k), 915, k2); z = lerp(lerp(1.5 + 0.02 * t, 1.78 + 0.015 * max(0, t - tt), k), 1.42 + 0.01 * max(0, t - tq), k2)
    c.save(); view(c, cx, cy, z)
    sala(c, t); dof(c, 2.6); sun_shaft(c, t)
    yh = 1 - sm(ramp(t, T['si'] - 0.45, 0.4))                         # la persona ya bosteza en el fotograma 0
    yd = yawn(t, tt - 0.25, T['copiando'] - tt + 0.15)
    dog(c, *DOGP, t, yk=yd, look=(0.9, -0.35), mood=(1 if t > tc else 0.5), tilt=0.1 * (1 - k), wag=(1 if t > tc else 0.5), warm=0.4)
    crouch(c, *HUMP, t, yk=yh)
    if yh > 0.3: zzz(c, 640, 760, t, yh)
    if yd > 0.3: zzz(c, 250, 790, t, yd)
    o1 = 1 - sm(ramp(t, tc - 0.3, 0.25))
    ks = pop(ramp(t, T['sueno'] - 0.5, 0.26)) * o1
    chip(c, 'SUEÑO', 330, 690, 50, bg='#FFFFFF', fg='#1F2A44', k=ks)
    if ks > 0.9: strike(c, 'SUEÑO', 330, 690, 50, ramp(t, T['sueno'] + 0.05, 0.22))
    o2 = 1 - sm(ramp(t, tq - 0.95, 0.25))
    chip(c, 'TE ESTÁ COPIANDO', 350, 690, 44, bg='#FFC629', fg='#1F2A44', k=pop(ramp(t, tc - 0.3, 0.26)) * o2)
    if t > tq - 0.3:
        hearts_up(c, 510, 800, t, tq - 0.3, n=5, spread=300)
        chip(c, 'CON QUIEN QUIERE', 500, 650, 46, bg='#F0457A', k=pop(ramp(t, tq - 0.45, 0.28)))
    c.restore()

# ---------- 2: Tokio ----------
def s_tokio(c, t):
    t0 = T['L04']; z = 1.0 + 0.006 * (t - t0)
    c.save(); view(c, 540, 930, z)
    lgrad(c, 0, 0, 0, 1920, [(0, '#EAF0FB', 1), (1, '#CFD9F2', 1)]); c.rectangle(-200, -200, 1480, 2400); c.fill()
    rgrad(c, 540, 860, 100, 1000, [(0, '#FFFFFF', 0.55), (1, '#FFFFFF', 0)]); c.rectangle(-200, -200, 1480, 2400); c.fill()
    td, tx = T['dueno'], T['desconocido']
    rows = ((True, 'SU DUEÑO', T['bostezaban'] - 0.1, td, 1.0), (False, 'UN DESCONOCIDO', T['cuando2'] - 0.25, tx, 0.22))
    for i, (own, lab, tin, ty, I) in enumerate(rows):
        y0 = 540 + i * 430; hh = 390
        kk = pop(ramp(t, t0 - 0.05 + i * 0.12, 0.3))
        if kk <= 0.02: continue
        c.save(); c.translate(500, y0 + hh / 2); c.scale(kk, kk); c.translate(-500, -(y0 + hh / 2))
        act = sm(ramp(t, tin, 0.3))
        col(c, '#000000', 0.12); rr(c, 66, y0 + 10, 870, hh, 44); c.fill()
        lgrad(c, 0, y0, 0, y0 + hh, [(0, '#FFFFFF', 1), (1, '#FFF4DC' if own else '#EEF1F6', 1)]); rr(c, 60, y0, 870, hh, 44); c.fill()
        if own and act > 0.01: col(c, '#FFC629', act); c.set_line_width(10); rr(c, 60, y0, 870, hh, 44); c.stroke()
        lgrad(c, 0, y0 + 300, 0, y0 + hh, [(0, '#E8D2A8' if own else '#D5DAE3', 0.9), (1, '#D9BB84' if own else '#BFC6D2', 0.9)]); rr(c, 60, y0 + 300, 870, 90, 44); c.fill(); c.rectangle(60, y0 + 300, 870, 40); c.fill()
        c.save(); rr(c, 60, y0, 870, hh, 44); c.clip()
        yh = yawn(t, tin + 0.1, 1.5) + yawn(t, tin + 2.0, 1.5)
        yd = (yawn(t, tin + 0.75, 1.4) + yawn(t, tin + 2.6, 1.4)) if own else 0.0
        person(c, 220, y0 + 374, 0.42, t, yk=yh, look=1, grey=not own)
        dog(c, 490, y0 + 378, 0.62, t, yk=yd, look=((-0.9, -0.5) if own else (0.9, 0.2)), mood=(0.6 if own else 0.0), wag=(0.6 if own else 0.0), warm=0.2)
        if yh > 0.3: zzz(c, 262, y0 + 86, t, yh, '#7D8AA8')
        if yd > 0.3: zzz(c, 540, y0 + 110, t, yd, '#7D8AA8')
        c.restore()
        chip(c, lab, 60 + 26 + tw(c, lab, 34) / 2 + 20, y0 + 48, 34, bg=('#FFC629' if own else '#9AA0AC'), fg=('#1F2A44' if own else '#FFFFFF'), k=1.0, pad=20)
        # barra de bostezos del perro
        bx, bw, bb, bh = 760, 96, y0 + 340, 250
        col(c, '#1F2A44', 0.08); rr(c, bx, bb - bh, bw, bh, 26); c.fill()
        kb = eo(ramp(t, ty - 0.2, 0.8)); h_ = max(26, bh * I * kb)
        if kb > 0.01:
            cc = ('#FFD84D', '#F0A91E') if own else ('#B9C0CC', '#8A93A3')
            lgrad(c, 0, bb - h_, 0, bb, [(0, cc[0], 1), (1, cc[1], 1)]); rr(c, bx, bb - h_, bw, h_, 26); c.fill()
            col(c, '#FFFFFF', 0.4); rr(c, bx + 10, bb - h_ + 8, 16, max(6, h_ - 16), 8); c.fill()
        text(c, 'BOSTEZOS', bx + bw / 2, y0 + 376, 22, '#5B6478')
        c.restore()
    oh = 1 - sm(ramp(t, T['bostezaban'] - 0.3, 0.25))
    chip(c, 'TOKIO · 2013', 300, 462, 44, bg='#1F2A44', k=pop(ramp(t, T['tokio'] - 0.25, 0.28)) * oh)
    chip(c, '25 perros', 720, 462, 44, bg='#FFD84D', fg='#1F2A44', k=pop(ramp(t, T['veinticinco'] - 0.2, 0.28)) * oh)
    chip(c, '¿QUIÉN LE CONTAGIA MÁS?', 500, 462, 42, bg='#1F2A44', k=pop(ramp(t, T['bostezaban'] - 0.05, 0.28)))
    c.restore()

# ---------- 3: corazón ----------
def s_corazon(c, t):
    t0 = T['L06']; z = 1.04 + 0.012 * (t - t0)
    c.save(); view(c, 540, 960, z)
    lgrad(c, 0, 0, 0, 1920, [(0, '#1C4A52', 1), (1, '#0F2C33', 1)]); c.rectangle(-200, -200, 1480, 2400); c.fill()
    rgrad(c, 540, 1050, 100, 900, [(0, '#5FD0C4', 0.25), (1, '#5FD0C4', 0)]); c.rectangle(-200, -200, 1480, 2400); c.fill()
    # monitor
    col(c, '#000000', 0.3); rr(c, 96, 566, 900, 300, 40); c.fill()
    lgrad(c, 0, 550, 0, 850, [(0, '#0E2126', 1), (1, '#16343B', 1)]); rr(c, 90, 550, 900, 300, 40); c.fill()
    col(c, '#5FD0C4', 0.12); c.set_line_width(2)
    for gx in range(120, 980, 60): c.move_to(gx, 560); c.line_to(gx, 840); c.stroke()
    for gy in range(580, 850, 60): c.move_to(100, gy); c.line_to(980, gy); c.stroke()
    c.save(); rr(c, 90, 550, 900, 300, 40); c.clip()
    per = 1.05; sp = 300.0
    def ecg(u):
        u = u % 1.0
        if u < 0.10: return math.sin(u / 0.10 * PI) * 12
        if 0.18 < u < 0.22: return -(u - 0.18) / 0.04 * 20
        if 0.22 <= u < 0.26: return -20 + (u - 0.22) / 0.04 * 120
        if 0.26 <= u < 0.30: return 100 - (u - 0.26) / 0.04 * 130
        if 0.30 <= u < 0.34: return -30 + (u - 0.30) / 0.04 * 30
        if 0.46 < u < 0.62: return math.sin((u - 0.46) / 0.16 * PI) * 22
        return 0
    head = 110 + ((t - t0) * sp) % 860
    for wdt, al in ((14, 0.25), (6, 1.0)):
        col(c, '#5FF0C8', al); c.set_line_width(wdt); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
        first = True
        for xi in range(110, int(head), 4):
            yy = 720 - ecg((xi - 110) / sp / per)
            c.move_to(xi, yy) if first else c.line_to(xi, yy); first = False
        c.stroke()
    ball(c, head, 720 - ecg((head - 110) / sp / per), 12, 12, '#FFFFFF', '#5FF0C8', '#2FB894')
    c.restore()
    bt = 1 + 0.16 * max(0, math.sin((t - t0) / per * 2 * PI)) ** 6
    heart(c, 180, 640, 34 * bt, color='#FF5C8A')
    dog(c, 540, 1500, 1.12, t, yk=0.0, look=(0.0, -0.5), mood=(1 if t > T['tranquilo'] else 0.2), wag=(0.8 if t > T['tranquilo'] else 0.2), warm=0.3)
    lgrad(c, 0, 1150, 0, 1190, [(0, '#3A4664', 1), (1, '#1F2A44', 1)]); rr(c, 420, 1228, 240, 40, 20); c.fill()
    ball(c, 540, 1248, 22, 22, '#B8FFE9', '#5FF0C8', '#2FB894')
    c.restore()
    kn = pop(ramp(t, t0 + 0.25, 0.26)) * (1 - sm(ramp(t, T['tranquilo'] - 0.3, 0.25)))
    chip(c, '¿NERVIOS?', 540, 452, 50, bg='#FFFFFF', fg='#1F2A44', k=kn)
    if kn > 0.9: strike(c, '¿NERVIOS?', 540, 452, 50, ramp(t, T['midieron'] + 0.25, 0.25))
    chip(c, 'CORAZÓN TRANQUILO', 540, 452, 46, bg='#5FD0C4', fg='#0F2C33', k=pop(ramp(t, T['tranquilo'] - 0.25, 0.28)) * (1 - sm(ramp(t, T['estres'] - 0.5, 0.25))))
    chip(c, 'NO ERA ESTRÉS', 540, 452, 50, bg='#2E7D6B', k=pop(ramp(t, T['estres'] - 0.4, 0.28)))
    source_card(c, 'Romero, Konno y Hasegawa, 2013', 'PLoS ONE · Universidad de Tokio', t, t0 + 0.3, T['cta1'] - 0.2, y=1392)

# ---------- 4: envíaselo ----------
def plane(c, k, p0=(-80, 1180), dx=840, arc=300, rise=520):
    def pp(kk): return lerp(p0[0], p0[0] + dx, kk), p0[1] - math.sin(kk * PI) * arc - kk * rise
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
def s_envia(c, t):
    t0 = T['cta1']; z = 1.2 + 0.02 * (t - t0)
    c.save(); view(c, 510, 930, z)
    sala(c, t); dof(c, 2.6); sun_shaft(c, t)
    dog(c, *DOGP, t, look=(0.9, -0.3), mood=1, wag=1, bounce=abs(math.sin(t * 7)) * 12, warm=0.6)
    crouch(c, *HUMP, t, reach=(-330, -560))
    hearts_up(c, 480, 780, t, t0 - 0.8, n=4, spread=300)
    plane(c, sm(ramp(t, t0 + 0.15, 1.4)), p0=(600, 800), dx=330, arc=90, rise=200)
    chip(c, 'ENVÍASELO', 330, 610, 58, bg='#E5352B', k=pop(ramp(t, t0 + 0.05, 0.26)))
    chip(c, 'A ALGUIEN CON PERRO', 400, 706, 38, bg='#1F2A44', k=pop(ramp(t, T['alguien'] - 0.2, 0.26)))
    c.restore()

# ---------- 5: personas ----------
def s_personas(c, t):
    t0 = T['L08']; z = 1.2 + 0.015 * (t - t0)
    c.save(); view(c, 545, 960, z)
    lgrad(c, 0, 0, 0, 1920, [(0, '#F3E8FB', 1), (1, '#D9CCF2', 1)]); c.rectangle(-200, -200, 1480, 2400); c.fill()
    rgrad(c, 540, 900, 80, 900, [(0, '#FFFFFF', 0.6), (1, '#FFFFFF', 0)]); c.rectangle(-200, -200, 1480, 2400); c.fill()
    lgrad(c, 0, 1340, 0, 1920, [(0, '#C3B4E6', 1), (1, '#A897D6', 1)]); c.rectangle(-200, 1340, 1480, 900); c.fill()
    y1 = yawn(t, t0 + 0.1, 1.7); y2 = yawn(t, T['contagia'] - 0.1, 1.9)
    person(c, 340, 1450, 0.80, t, yk=y1, look=1)
    c.push_group(); person(c, 760, 1450, 0.80, t, yk=y2, look=-1); pat = c.pop_group()
    c.set_source(pat); c.paint()
    c.save(); c.rectangle(590, 946, 340, 284); c.clip(); c.set_operator(cairo.OPERATOR_HSL_HUE); c.set_source_rgb(0.95, 0.45, 0.25); c.mask(pat); c.restore()
    c.save(); c.rectangle(660, 756, 200, 84); c.clip(); c.set_operator(cairo.OPERATOR_HSL_HUE); c.set_source_rgb(0.9, 0.7, 0.2); c.mask(pat); c.restore()
    if y1 > 0.3: zzz(c, 400, 760, t, y1, '#8A78C8')
    if y2 > 0.3: zzz(c, 650, 760, t, y2, '#8A78C8')
    # contagio: arco de puntos
    kc_ = sm(ramp(t, T['contagia'] - 0.5, 0.6))
    if kc_ > 0.01:
        for j in range(9):
            u = j / 8
            if u > kc_: break
            col(c, '#F0457A', 0.9); c.arc(lerp(400, 700, u), 800 - math.sin(u * PI) * 90, 7 + 3 * math.sin(t * 6 + j), 0, 2 * PI); c.fill()
    kh = pop(ramp(t, T['quieren'] - 0.45, 0.3))
    if kh > 0.02: heart(c, 550, 640 + math.sin(t * 3) * 6, 46 * kh * (1 + 0.06 * math.sin(t * 8)))
    c.restore()
    chip(c, 'EN PERSONAS, IGUAL', 540, 452, 44, bg='#1F2A44', k=pop(ramp(t, t0 + 0.05, 0.26)) * (1 - sm(ramp(t, T['quieren'] - 0.7, 0.25))))
    chip(c, 'ENTRE QUIENES SE QUIEREN', 540, 452, 42, bg='#F0457A', k=pop(ramp(t, T['quieren'] - 0.5, 0.28)))

# ---------- 6: estoy contigo ----------
def s_contigo(c, t):
    t0 = T['L09']; te = T['estoy']
    k = sm(ramp(t, T['forma'] - 0.3, 0.6))
    z = lerp(1.62 + 0.012 * (t - t0), 1.4 + 0.012 * max(0, t - te), k); cx = lerp(360, 470, k); cy = lerp(915, 900, k)
    c.save(); view(c, cx, cy, z)
    sala(c, t); dof(c, 2.6); sun_shaft(c, t)
    dog(c, *DOGP, t, look=(lerp(0.0, 0.9, k), -0.4), mood=(1 if t > te - 0.3 else 0.4), tilt=0.12 * (1 - k), wag=(1 if k > 0.5 else 0.4), warm=0.5)
    crouch(c, *HUMP, t, reach=(lerp(-150, -330, k), lerp(-210, -560, k)))
    o1 = 1 - sm(ramp(t, T['forma'] - 0.35, 0.25))
    ka = pop(ramp(t, T['aburrimiento'] - 0.3, 0.26)) * o1; kb = pop(ramp(t, T['cansancio'] - 0.3, 0.26)) * o1
    chip(c, 'ABURRIMIENTO', 330, 640, 42, bg='#FFFFFF', fg='#1F2A44', k=ka)
    if ka > 0.9: strike(c, 'ABURRIMIENTO', 330, 640, 42, ramp(t, T['aburrimiento'] + 0.45, 0.22))
    chip(c, 'CANSANCIO', 330, 736, 42, bg='#FFFFFF', fg='#1F2A44', k=kb)
    if kb > 0.9: strike(c, 'CANSANCIO', 330, 736, 42, ramp(t, T['cansancio'] + 0.4, 0.22))
    kq = pop(ramp(t, te - 0.3, 0.3))
    if kq > 0.02:
        c.save(); c.translate(440, 650); c.scale(kq, kq)
        col(c, '#000000', 0.2); rr(c, -246, -70, 500, 150, 56); c.fill()
        col(c, '#FFFFFF'); rr(c, -250, -80, 500, 150, 56); c.fill(); c.move_to(-150, 60); c.line_to(-170, 136); c.line_to(-90, 64); c.fill()
        text(c, 'estoy contigo', -26, 16, 58, '#1F2A44'); heart(c, 204, -2, 22); c.restore()
        hearts_up(c, 500, 800, t, te, n=4, spread=320)
    c.restore()

# ---------- 7: pruébalo ----------
def s_prueba(c, t):
    t0 = T['L11']; tb, te, tc = T['bosteza2'], T['espera'], T['cuentame']
    k = sm(ramp(t, tc - 0.4, 0.6))
    z = lerp(1.45 + 0.008 * (t - t0), 1.62 + 0.012 * max(0, t - tc), k); cx = lerp(530, 440, k); cy = lerp(905, 925, k)
    c.save(); view(c, cx, cy, z)
    sala(c, t); dof(c, 2.6); sun_shaft(c, t)
    yh = yawn(t, tb - 0.15, te - tb + 0.5)
    yd = sm(ramp(t, tc - 0.45, 0.4))
    dog(c, *DOGP, t, yk=yd, look=(0.9, -0.35), mood=(1 if t > T['devolvio'] + 0.3 else 0.5), wag=(1 if t > tc else 0.4), tilt=0.1 * sm(ramp(t, te - 0.2, 0.3)) * (1 - k), warm=0.4)
    crouch(c, *HUMP, t, yk=yh)
    if yh > 0.3: zzz(c, 640, 760, t, yh)
    if yd > 0.3: zzz(c, 250, 790, t, yd)
    kd = sm(ramp(t, te - 0.1, 0.3)) * (1 - k)
    if kd > 0.02:
        for j in range(3):
            a = 0.3 + 0.7 * (1 if ((t - te) * 2.2) % 3 >= j else 0)
            ball(c, 280 + j * 44, 720, 14, 14, '#FFFFFF', '#FFFFFF', '#D5DAE3'); col(c, '#1F2A44', a * kd); c.arc(280 + j * 44, 720, 9, 0, 2 * PI); c.fill()
    if t > T['devolvio']: hearts_up(c, 500, 800, t, T['devolvio'], n=5, spread=320)
    c.restore()
    steps = (('1 · MÍRALO', T['miralo']), ('2 · BOSTEZA DESPACIO', tb), ('3 · ESPERA…', te))
    for i, (lab, ts) in enumerate(steps):
        tn = steps[i + 1][1] if i < 2 else tc
        chip(c, lab, 540, 452, 46, bg='#1F2A44', k=pop(ramp(t, ts - 0.25, 0.26)) * (1 - sm(ramp(t, tn - 0.3, 0.22))))
    kc_ = pop(ramp(t, T['comentarios'] - 0.35, 0.28))
    if kc_ > 0.02:
        c.save(); c.translate(540, 452); c.scale(kc_, kc_)
        col(c, '#000000', 0.22); rr(c, -296, -44, 600, 104, 52); c.fill()
        lgrad(c, 0, -52, 0, 52, [(0, '#FFD84D', 1), (1, '#FFC21F', 1)]); rr(c, -300, -52, 600, 104, 52); c.fill()
        col(c, '#1F2A44'); rr(c, -272, -30, 76, 54, 20); c.fill(); c.move_to(-250, 20); c.line_to(-258, 42); c.line_to(-226, 22); c.fill()
        col(c, '#FFD84D')
        for j in range(3): c.arc(-252 + j * 18, -3, 5, 0, 2 * PI); c.fill()
        text(c, '¿TE LO DEVOLVIÓ?', 48, 16, 44, '#1F2A44'); c.restore()

def scenes():
    return [(0.0, s_gancho), (T['L04'] - 0.12, s_tokio), (T['L06'] - 0.1, s_corazon), (T['cta1'] - 0.12, s_envia), (T['L08'] - 0.1, s_personas),
            (T['L09'] - 0.1, s_contigo), (T['L11'] - 0.1, s_prueba)]
SC = scenes()
def frame(c, t):
    fn = SC[0][1]; tc = 0.0
    for (t0, f) in SC:
        if t >= t0: fn = f; tc = t0
    p = 1 + (0.055 * (1 - eo((t - tc) / 0.28)) if tc > 0 else 0)
    sx_ = math.sin(t * 0.9) * 5 + math.sin(t * 0.37 + 1) * 4; sy_ = math.sin(t * 0.7 + 2) * 4
    c.save(); c.rectangle(0, 0, W, H); c.clip()
    c.translate(540 + sx_, 960 + sy_); c.scale(p * 1.012, p * 1.012); c.translate(-540, -960)
    fn(c, t); c.restore()
    post()
    if fn is s_tokio: source_card(c, 'Romero, Konno y Hasegawa, 2013', 'PLoS ONE · Universidad de Tokio', t, T['L04'] + 1.0, T['L06'] - 0.2, y=1400)
    rgrad(c, 540, 960, 640, 1250, [(0, '#000000', 0), (1, '#000000', 0.3)]); c.rectangle(0, 0, W, H); c.fill()
    R.subs(c, t)

def main():
    a = float(sys.argv[1]); b = float(sys.argv[2]); out = sys.argv[3]
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf); V.SURF = surf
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
