"""Mamá (la que habla en primera persona en la serie): mismo estilo plano que papá y Mateo.
Jersey verde con cuello crema (el de las manos de mamá), pelo castaño largo con ondas, aros dorados."""
import math
from PIL import Image, ImageDraw
M_PIEL, M_PIEL_S, M_OL = (243, 194, 155), (216, 153, 111), (29, 22, 48)
M_PELO, M_PELO_D, M_PELO_L = (92, 52, 32), (62, 34, 20), (128, 78, 48)
M_JER, M_JER_D, M_CREMA, M_ORO, M_LAB = (36, 112, 92), (24, 82, 66), (250, 244, 228), (232, 182, 60), (200, 84, 96)
EXPRS = ("feliz", "risa", "sorpresa", "ternura", "preocupada", "guino", "habla")
def mama_cara(c, cx, cy, s, T=0.0, expr="feliz"):
    K = 2; n = int(900 * s); lay = Image.new("RGBA", (n * K, int(n * 1.25) * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = n * K / 2, n * K * .42; q = lambda *v: tuple((ox if i % 2 == 0 else oy) + a * s * K for i, a in enumerate(v)); w = lambda v: max(1, int(v * s * K))
    # pelo de atrás: melena larga con ondas hasta los hombros
    back = []
    for i in range(0, 181, 6):                                                   # copete redondo
        t = math.radians(180 + i); back.append((205 * math.cos(t), -40 + 235 * math.sin(t)))
    for j in range(0, 21):                                                       # lado derecho con ondas
        y = -40 + j * 19; back.append((205 + 26 * math.sin(j * .9) + 30 * (j / 20), y))
    back += [(214, 360), (150, 330), (-150, 330), (-214, 360)]
    for j in range(20, -1, -1):                                                  # lado izquierdo con ondas
        y = -40 + j * 19; back.append((-205 - 26 * math.sin(j * .9 + 1) - 30 * (j / 20), y))
    back = [q(x, y) for x, y in back]
    d.polygon(back, fill=M_PELO_D, outline=M_OL, width=w(7))
    # cuerpo: jersey verde con cuello crema redondo
    d.rounded_rectangle(q(-340, 200, 340, 760), w(170), fill=M_JER, outline=M_OL, width=w(7))
    for x in (-250, -170, 170, 250): d.line(q(x, 420, x, 760), fill=M_JER_D, width=w(10))
    d.chord(q(-120, 130, 120, 300), 0, 180, fill=M_CREMA, outline=M_OL, width=w(6))
    d.rectangle(q(-50, 110, 50, 205), fill=M_PIEL_S); d.line(q(-50, 110, -50, 200), fill=M_OL, width=w(6)); d.line(q(50, 110, 50, 200), fill=M_OL, width=w(6))
    # mechones delanteros sobre los hombros
    for sg in (-1, 1):
        d.polygon([q(sg * 150, 40), q(sg * 205, 120), q(sg * 230, 240), q(sg * 205, 330), q(sg * 160, 360), q(sg * 172, 250), q(sg * 140, 150)], fill=M_PELO, outline=M_OL, width=w(6))
        d.line(q(sg * 180, 140, sg * 196, 300), fill=M_PELO_L, width=w(8))
    # orejas con aros dorados y cabeza (más fina que la de papá)
    for sg in (-1, 1):
        d.ellipse(q(sg * 150 - 30, -36, sg * 150 + 30, 44), fill=M_PIEL, outline=M_OL, width=w(6))
        d.ellipse(q(sg * 154 - 22, 34, sg * 154 + 22, 86), outline=M_ORO, width=w(7))
    d.rounded_rectangle(q(-150, -190, 150, 186), w(150), fill=M_PIEL, outline=M_OL, width=w(7))
    # flequillo con raya al lado y ondas
    fr = [q(-158, -20), q(-166, -120), q(-120, -200), q(-40, -236), q(50, -232), q(130, -196), q(166, -120), q(160, -30), q(130, -110), q(80, -150),
          q(30, -136), q(-20, -170), q(-70, -130), q(-120, -100)]
    d.polygon(fr, fill=M_PELO, outline=M_OL, width=w(7))
    for a_, b_ in (((-110, -180), (-60, -140)), ((10, -214), (60, -160)), ((90, -200), (140, -140))): d.line(q(*a_, *b_), fill=M_PELO_L, width=w(8))
    # cejas finas
    sube = 16 if expr == "sorpresa" else 0; pre = expr == "preocupada"
    for sg in (-1, 1):
        if pre: d.line(q(sg * 92, -90, sg * 28, -102 - 10), fill=M_PELO_D, width=w(12))
        else: d.arc(q(sg * 60 - 40, -108 - sube, sg * 60 + 40, -76 - sube), 200, 340, fill=M_PELO_D, width=w(12))
    # ojos
    for sg in (-1, 1):
        ex = sg * 58
        if expr == "risa" or (expr == "guino" and sg == 1):
            d.arc(q(ex - 30, -50, ex + 30, 4), 200, 340, fill=M_OL, width=w(9)); continue
        r = 32 if expr == "sorpresa" else 28
        d.ellipse(q(ex - r, -58, ex + r, 2), fill=(255, 253, 244), outline=M_OL, width=w(6))
        d.ellipse(q(ex - 16, -44, ex + 16, -8), fill=(86, 54, 32)); d.ellipse(q(ex - 8, -36, ex + 8, -20), fill=(20, 14, 20)); d.ellipse(q(ex + 2, -40, ex + 10, -32), fill=(255, 255, 255))
        for k in (-1, 0, 1): d.line(q(ex + sg * (20 + 8 * k), -54 - 4 * (1 - abs(k)), ex + sg * (30 + 10 * k), -70 - 4 * (1 - abs(k))), fill=M_OL, width=w(5))  # pestañas
    if expr == "ternura":
        for sg in (-1, 1): ex = sg * 58; d.arc(q(ex - 30, -58, ex + 30, 2), 20, 160, fill=(150, 200, 255), width=w(8))
        ty = 16 + 50 * ((T * .5) % 1); d.ellipse(q(-58 - 11, ty, -58 + 11, ty + 26), fill=(170, 220, 255))
    # nariz y mejillas
    d.arc(q(-18, 2, 18, 46), 20, 160, fill=M_OL, width=w(5)); d.ellipse(q(-14, 22, 14, 44), fill=M_PIEL_S)
    for sg in (-1, 1): d.ellipse(q(sg * 92 - 32, 30, sg * 92 + 32, 66), fill=(244, 150, 140))
    # boca
    if expr in ("risa", "habla"):
        a = .7 if expr == "risa" else .35 + .65 * abs(math.sin(T * 15))
        d.chord(q(-50, 70, 50, 100 + 50 * a), 0, 180, fill=(122, 30, 44), outline=M_OL, width=w(6)); d.chord(q(-40, 72, 40, 94), 0, 180, fill=(255, 253, 244))
    elif expr == "sorpresa": d.ellipse(q(-18, 78, 18, 124), fill=(122, 30, 44), outline=M_OL, width=w(6))
    elif expr == "preocupada": d.arc(q(-36, 96, 36, 130), 200, 340, fill=M_LAB, width=w(9))
    else: d.arc(q(-46, 60, 46, 118), 25, 155, fill=M_LAB, width=w(10))
    lay = lay.resize((n, int(n * 1.25)), Image.LANCZOS)
    c.alpha_composite(lay, (int(cx - n / 2), int(cy - n * .42)))
if __name__ == "__main__":
    import os
    from PIL import ImageFont
    out = "/tmp/fotos_personajes"; os.makedirs(out, exist_ok=True)
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48); f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
    tiles = []
    for e in EXPRS:
        c = Image.new("RGBA", (1080, 1500), (0, 0, 0, 0)); mama_cara(c, 540, 600, 1.4, .3, e); im = c.crop(c.getbbox()); tiles.append((e, im))
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255)); bg.alpha_composite(im); bg.convert("RGB").save(f"{out}/mama_{e}.png")
    tw, th, cols = 420, 560, 4; rows = (len(tiles) + cols - 1) // cols
    sh = Image.new("RGB", (tw * cols, th * rows + 90), (246, 240, 228)); d = ImageDraw.Draw(sh); d.text((sh.width // 2, 45), "MAMÁ · expresiones", font=F, fill=(40, 30, 30), anchor="mm")
    for i, (nm, im) in enumerate(tiles):
        t = im.copy(); t.thumbnail((tw - 30, th - 80)); x = (i % cols) * tw; y = 90 + (i // cols) * th
        sh.paste(t, (x + (tw - t.width) // 2, y + 10), t); d.text((x + tw // 2, y + th - 35), nm.replace("guino", "guiño"), font=f, fill=(120, 40, 40), anchor="mm")
    sh.save(f"{out}/mama_expresiones.jpg", quality=92)
