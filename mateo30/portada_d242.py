"""Portada «Maestro Mateo» · Día 2: pizarrón verde con marco de madera, sello azul, Mateo de maestro al frente y el error del día tachado."""
import sys, os, math, random; sys.argv = [sys.argv[0], "info"]
import render_d242 as V
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920; HERE = os.path.dirname(os.path.abspath(__file__))
def main(out):
    c = Image.new("RGBA", (W, H), (150, 100, 60, 255)); d = ImageDraw.Draw(c); r = random.Random(3)
    for y in range(0, H, 46): d.line((0, y, W, y + r.randint(-6, 6)), fill=(132, 86, 50), width=5)
    d.rounded_rectangle((44, 44, W - 44, H - 44), 40, fill=(38, 96, 74), outline=(96, 60, 34), width=14)
    sm = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sm)
    for i in range(26): x, y = r.randint(80, 1000), r.randint(80, 1840); ds.ellipse((x - 160, y - 50, x + 160, y + 50), fill=(255, 255, 255, 14))
    c.alpha_composite(sm.filter(ImageFilter.GaussianBlur(40)))
    fondo = c; c = Image.new("RGBA", (W, H), (0, 0, 0, 0))                      # el contenido va en su capa: luego se reduce y se centra para que la cuadrícula de TikTok no lo recorte
    d = ImageDraw.Draw(c); d.text((540, 330), "MAESTRO MATEO", font=V.font(V.F_ANTON, 124), fill=(255, 250, 236), anchor="mm"); d.line((200, 410, 880, 410), fill=(255, 226, 130), width=8)
    # tiza: luna y estrellas (la noche de la azotea)
    d.arc((120, 470, 300, 650), 60, 300, fill=(255, 250, 236), width=9)
    for x, y, r_ in ((360, 500, 16), (150, 720, 12), (420, 640, 10), (930, 520, 14), (880, 900, 11)): V._estr(d, x, y, r_, (255, 244, 200))
    # el error del día (a la izquierda esta vez): la hoja rota por apretar, con la cruz roja de Mateo
    V.hoja(c, 380, 790, .5, -6, u=.55, grueso=True, rota=1, olas=False); d = ImageDraw.Draw(c)
    for a_, b_ in (((190, 600), (570, 980)), ((570, 600), (190, 980))): d.line((a_, b_), fill=(255, 250, 236), width=46); d.line((a_, b_), fill=(226, 44, 60), width=30)
    # sello azul del día (a la derecha)
    d.ellipse((690, 520, 990, 820), fill=(44, 110, 220), outline=(255, 250, 236), width=12); d.text((840, 616), "DÍA", font=V.font(V.PB, 64), fill=(255, 250, 236), anchor="mm"); d.text((840, 716), "2", font=V.font(V.F_ANTON, 150), fill=(255, 226, 130), anchor="mm")
    # Mateo, el maestro, al frente: hoy con el dedo de «shhh» no, con cara de sorpresa y la regla al otro lado
    lay = Image.new("RGBA", (700, 120), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); dl.rounded_rectangle((4, 20, 696, 100), 10, fill=(250, 206, 90), outline=V.OL, width=7)
    for i in range(14): dl.line((40 + i * 46, 20, 40 + i * 46, 52 if i % 2 else 66), fill=V.OL, width=5)
    V.paste_rot(c, lay, 230, 1090, 1.0, -64); V.nav(c, "susto", 560, 1230, 1.25, .4)
    V.rotulo(c, "¿QUÉ LE CONFESÓ PAPÁ?", 540, 1650, 66, V.CREMA, V.OL, 3)
    c = c.crop((0, 0, W, 1760)); bb = c.getbbox(); c = c.crop(bb); k = min(800 / c.width, 1040 / c.height); c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS)
    fondo.alpha_composite(c, ((W - c.width) // 2, (H - c.height) // 2)); c = fondo
    c.convert("RGB").save(out, quality=93)
if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != "info" else os.path.join(HERE, "portada_maestro_mateo_dia2.jpg"))
