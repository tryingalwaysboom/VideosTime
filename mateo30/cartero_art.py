"""El señor del correo (Día 11): mismo estilo plano que papá, mamá y Mateo.
Gorra azul de correos con escudo dorado, bigote canoso, lentes redondos, camisa azul y corbata amarilla."""
import math
from PIL import Image, ImageDraw
C_PIEL, C_PIEL_S, C_OL = (222, 170, 128), (196, 140, 100), (29, 22, 48)
C_PELO, C_AZUL, C_AZUL_D, C_ORO, C_CAMISA = (200, 200, 206), (40, 70, 150), (28, 50, 110), (236, 186, 58), (120, 160, 220)
def cartero_cara(c, cx, cy, s, T=0.0, expr="feliz"):
    """expr: feliz, risa, serio (callado), ternura (ojos brillantes), habla."""
    K = 2; n = int(900 * s); lay = Image.new("RGBA", (n * K, int(n * 1.25) * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = n * K / 2, n * K * .42; q = lambda *v: tuple((ox if i % 2 == 0 else oy) + a * s * K for i, a in enumerate(v)); w = lambda v: max(1, int(v * s * K))
    # cuerpo: camisa celeste, chaleco azul, corbata amarilla
    d.rounded_rectangle(q(-360, 200, 360, 760), w(170), fill=C_AZUL, outline=C_OL, width=w(7))
    d.polygon([q(-110, 190), q(0, 330), q(110, 190)], fill=C_CAMISA, outline=C_OL, width=w(6))
    d.polygon([q(-26, 230), q(26, 230), q(40, 420), q(0, 470), q(-40, 420)], fill=C_ORO, outline=C_OL, width=w(6))
    d.rounded_rectangle(q(150, 330, 270, 400), w(14), fill=C_ORO, outline=C_OL, width=w(5))          # placa
    d.rectangle(q(-46, 120, 46, 205), fill=C_PIEL_S); d.line(q(-46, 120, -46, 200), fill=C_OL, width=w(6)); d.line(q(46, 120, 46, 200), fill=C_OL, width=w(6))
    # orejas, cabeza (más ancha), pelo canoso a los lados
    for sg in (-1, 1): d.ellipse(q(sg * 168 - 34, -30, sg * 168 + 34, 50), fill=C_PIEL, outline=C_OL, width=w(6))
    d.rounded_rectangle(q(-168, -170, 168, 190), w(150), fill=C_PIEL, outline=C_OL, width=w(7))
    for sg in (-1, 1): d.chord(q(sg * 168 - 48, -110, sg * 168 + 30 * sg + 20 * -sg, 40), 90 if sg > 0 else 270, 270 if sg > 0 else 90, fill=C_PELO)
    # gorra de correos
    d.chord(q(-182, -250, 182, -40), 180, 360, fill=C_AZUL, outline=C_OL, width=w(7)); d.rounded_rectangle(q(-188, -150, 188, -108), w(12), fill=C_AZUL_D, outline=C_OL, width=w(6))
    d.polygon([q(-150, -112), q(150, -112), q(200, -74), q(-200, -74)], fill=C_AZUL_D, outline=C_OL, width=w(6))              # visera
    d.ellipse(q(-30, -200, 30, -140), fill=C_ORO, outline=C_OL, width=w(5)); d.polygon([q(-14, -170), q(0, -186), q(14, -170), q(0, -154)], fill=C_AZUL_D)
    # cejas canosas
    for sg in (-1, 1):
        if expr == "serio": d.line(q(sg * 100, -30, sg * 36, -26), fill=C_PELO, width=w(16))
        else: d.arc(q(sg * 68 - 44, -42, sg * 68 + 44, -8), 200, 340, fill=C_PELO, width=w(16))
    # ojos tras lentes redondos
    for sg in (-1, 1):
        ex = sg * 68
        if expr == "risa": d.arc(q(ex - 26, -8, ex + 26, 30), 200, 340, fill=C_OL, width=w(9))
        else:
            d.ellipse(q(ex - 22, -10, ex + 22, 34), fill=(255, 253, 244), outline=C_OL, width=w(5)); d.ellipse(q(ex - 11, 0, ex + 11, 24), fill=(60, 40, 30))
            d.ellipse(q(ex + 1, 2, ex + 7, 10), fill=(255, 255, 255))
            if expr == "ternura": d.arc(q(ex - 22, -10, ex + 22, 34), 20, 160, fill=(150, 200, 255), width=w(7))
        d.ellipse(q(ex - 44, -28, ex + 44, 54), outline=C_OL, width=w(7))
    d.line(q(-24, 10, 24, 10), fill=C_OL, width=w(7))
    # nariz grande, bigote canoso, boca
    d.ellipse(q(-30, 30, 30, 98), fill=C_PIEL_S, outline=C_OL, width=w(6))
    if expr in ("risa", "habla"):
        a = .8 if expr == "risa" else .3 + .7 * abs(math.sin(T * 14)); d.chord(q(-50, 112, 50, 140 + 40 * a), 0, 180, fill=(120, 30, 44), outline=C_OL, width=w(6))
    elif expr == "serio": d.line(q(-34, 140, 34, 140), fill=C_OL, width=w(8))
    else: d.arc(q(-44, 104, 44, 150), 25, 155, fill=C_OL, width=w(8))
    for sg in (-1, 1): d.chord(q(sg * 4 - (90 if sg < 0 else 0), 84, sg * 4 + (90 if sg > 0 else 0), 140), 180, 360, fill=C_PELO, outline=C_OL, width=w(5))
    for sg in (-1, 1): d.ellipse(q(sg * 110 - 28, 70, sg * 110 + 28, 104), fill=(240, 140, 130))
    lay = lay.resize((n, int(n * 1.25)), Image.LANCZOS); c.alpha_composite(lay, (int(cx - n / 2), int(cy - n * .42)))
if __name__ == "__main__":
    tiles = []
    for e in ("feliz", "risa", "serio", "ternura", "habla"):
        c = Image.new("RGBA", (1080, 1500), (240, 236, 226, 255)); cartero_cara(c, 540, 600, 1.2, .3, e); tiles.append(c.resize((360, 500)))
    sh = Image.new("RGB", (360 * 5, 500)); [sh.paste(t, (i * 360, 0)) for i, t in enumerate(tiles)]; sh.save("/tmp/t6/cartero.jpg")
