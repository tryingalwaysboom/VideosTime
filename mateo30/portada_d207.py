"""Portada del CTA «La casa nueva de Mateo» (para @escribirconpinti), mismo estilo cartel que las del Día 1 y Día 2:
noche con luces desenfocadas, Mateo en su cuarto nuevo con cajas, sosteniendo el letrero de cartón «@mateo.escribe»,
etiqueta «CASA NUEVA» y título en dos líneas. Todo dentro de la zona 3:4 (x 90–990, y 300–1620)."""
import os, random
from PIL import Image, ImageDraw, ImageFilter
import render_d207 as V
W, H = V.W, V.H
c = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(c)
for y in range(H): k = y / H; d.line((0, y, W, y), fill=(int(24 + 20 * k), int(16 + 14 * k), int(50 + 24 * k)))
r = random.Random(21)
for i in range(60):
    x, y, rr = r.randint(0, W), r.randint(0, H), r.randint(14, 44); col = r.choice((V.ORO, (255, 90, 80), (110, 220, 140), (255, 190, 120)))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((x - rr, y - rr, x + rr, y + rr), fill=col + (110,)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(12)))
# el cuarto nuevo (cajas y ventana con nieve) recortado como cartel
cu = V._cuarto().copy(); V.nevada(cu, 2.0); V.lampara(cu, .8)
m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle((40, 330, 1040, 2100), 60, fill=255)
c.paste(cu, (0, 0), m)
g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((140, 560, 940, 1460), fill=(255, 210, 140, 110)); c.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
V.nav(c, "feliz", 540, 760, 1.0, 0)
V.calido(c, .8)
cv = V.carton(0, 0, (1, 1, 1), 1)
gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((200, 960, 880, 1330), fill=(255, 220, 140, 120)); c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(60)))
V.paste_rot(c, cv, 540, 1110, .78, -4)
for sg in (-1, 1):                                                                                     # sus manos sujetando el cartón
    ex, ey = 540 + sg * 368, 1235; ImageDraw.Draw(c).ellipse((ex - 58, ey - 52, ex + 58, ey + 52), fill=V.PIEL_S); ImageDraw.Draw(c).ellipse((ex - 52, ey - 46, ex + 52, ey + 46), fill=V.PIEL)
V.motas(c, 1.0, 30)
for x, y, rr in ((210, 1010, 28), (870, 1060, 24), (830, 900, 18)): V.estrella(c, x, y, rr, V.ORO, .2)
d = ImageDraw.Draw(c)
V.rotulo(c, "CASA NUEVA", 330, 430, 76, V.ROJO_N, V.CREMA, -3)
f = V.font(V.F_BAL, 124)
for txt, y, col in (("¡ME MUDÉ!", 1390, V.ORO), ("¿VIENES?", 1510, V.CREMA)):
    d.text((540, y), txt, font=f, fill=col, anchor="mm", stroke_width=14, stroke_fill=V.OL)
c.convert("RGB").save(os.path.join(V.HERE, "portada_mateo_casa_nueva.jpg"), quality=93)
