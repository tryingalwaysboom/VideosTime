from PIL import Image, ImageDraw
import make_vida_2d as m
W, H = 1080, 1920
fr = m.bg_soft().copy()
def line(segs, cy, size):
    img = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
    dd = ImageDraw.Draw(img)
    f = m.fred(size, 700)
    ws = [f.getbbox(t)[2] - f.getbbox(t)[0] for t, _ in segs]
    gap = 26
    total = sum(ws) + gap * (len(ws) - 1) + sum(36 for _, h in segs if h)
    x = (W - total) / 2
    for (t, h), w in zip(segs, ws):
        bb = f.getbbox(t); y = 130 - (bb[3] - bb[1]) / 2 - bb[1]
        if h:
            dd.rounded_rectangle([x, 130 - size * 0.72, x + w + 36, 130 + size * 0.72], 34, fill=m.YEL)
            dd.text((x + 18 - bb[0], y), t, font=f, fill=m.INK); x += w + 36 + gap
        else:
            dd.text((x - bb[0], y), t, font=f, fill=(255, 255, 255), stroke_width=10, stroke_fill=(120, 70, 100)); x += w + gap
    sp, o = m.shadowed(img, blur=12, off=(0, 10), op=80)
    fr.alpha_composite(sp, (-o, int(cy - 130 - o)))
line([("TÚ DECIDES", False)], 400, 128)
line([("SU", False), ("VIDA", True)], 570, 150)
m.chip(fr, "Si me sigues, eres su dueño", 760, 1, 0, fill=(255, 255, 255, 245), size=52, ic="heart")
b = m.glass_panel(250, 96, r=48, fill=(255, 135, 180, 255))
bd = ImageDraw.Draw(b); f = m.fred(56, 700); bb = f.getbbox("DÍA 1")
bd.text((125 - (bb[2] - bb[0]) / 2 - bb[0], 48 - (bb[3] - bb[1]) / 2 - bb[1]), "DÍA 1", font=f, fill=(255, 255, 255))
m.place(fr, b, 540, 890, 1.0, rot=-4)
m.place(fr, m.baby_s("happy", 940), 540, 1375, 1.0, shadow=False)
fr.convert("RGB").save("portada_ep1_2d.jpg", quality=93)
