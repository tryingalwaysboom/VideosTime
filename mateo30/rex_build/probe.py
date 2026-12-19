import sys, os
os.chdir("/home/claude/videostime/mateo30"); sys.argv = ["render_drex1.py", "noop"]
src = open("render_drex1.py").read(); src = src[:src.index('if __name__ == "__main__":')]
g = {"__name__": "m", "__file__": "render_drex1.py"}; exec(compile(src, "render_drex1.py", "exec"), g)
from PIL import Image, ImageDraw
names = sys.argv_names = os.environ.get("SC", "").split(",")
fr = float(os.environ.get("FR", ".6"))
SC = g["SCENES"]; idx = {f.__name__: i for i, (t, f) in enumerate(SC)}
ims = []
for n in names:
    i = idx[n]; t0 = SC[i][0]; t1 = SC[i + 1][0] if i + 1 < len(SC) else g["TOTAL"]
    T = t0 + fr * (t1 - t0); ims.append((n, T, g["frame"](T)))
w, h = 360, 640; cols = 4; rows = (len(ims) + cols - 1) // cols
sh = Image.new("RGB", (cols * w, rows * (h + 22)), "white"); d = ImageDraw.Draw(sh)
for k, (n, T, im) in enumerate(ims):
    x, y = (k % cols) * w, (k // cols) * (h + 22); sh.paste(im.resize((w, h)), (x, y + 22)); d.text((x + 4, y + 4), f"{n} {T:.2f}", fill="black")
sh.save(os.environ.get("OUT", "/tmp/probe.jpg"), quality=85)
