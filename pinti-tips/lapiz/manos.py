import math, importlib.util, os
from functools import lru_cache
from PIL import Image
import art as A
_s = importlib.util.spec_from_file_location("zart", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "zurdo", "art.py"))
Z = importlib.util.module_from_spec(_s); _s.loader.exec_module(Z)
T = (600, 900); U = (-0.48, -0.88); N = (0.88, -0.48)
def P(k, a=0, b=0): return (T[0] + U[0] * k + N[0] * a + N[1] * 0 + 0 * b, T[1] + U[1] * k + N[1] * a)
def _base():
    im = A.canvas(800, 1000); d = A.ImageDraw.Draw(im)
    A.cap(d, P(40), P(800), 30, A.AMA, A.OL, 7); A.cap(d, P(770), P(830), 31, A.ROSA, A.OL, 7)
    A.poly(d, [P(60, -26), P(60, 26), (T[0], T[1] + 22)], (236, 200, 150), A.OL, 7); A.poly(d, [P(14, -9), P(14, 9), (T[0] + 4, T[1] + 26)], A.OL, A.OL, 3)
    return im, d
@lru_cache(None)
def mano(tipo):
    if tipo == "tres": return Z.pencil_hand(120)
    im, d = _base(); SK = A.SKIN
    if tipo == "puno":
        F = P(470, -10)
        A.cap(d, (F[0] - 70, F[1] - 80), (F[0] + 40, F[1] + 60), 150, SK, A.OL, 8)
        for j in range(4):
            c = P(380 + j * 62); A.cap(d, (c[0] - 120, c[1] + 40), (c[0] + 70, c[1] - 30), 42, SK, A.OL, 7)
        A.cap(d, (F[0] - 120, F[1] + 120), (F[0] + 20, F[1] + 40), 46, SK, A.OL, 7)
    else:  # cuatro dedos: palma arriba y cuatro dedos enrollados cerca de la punta
        F = P(720, -10)
        A.cap(d, (F[0] - 60, F[1] - 70), (F[0] + 30, F[1] + 40), 125, SK, A.OL, 8)
        A.cap(d, P(640, 40), P(420, 40), 70, SK, A.OL, 8)
        for j in range(4):
            c = P(300 + j * 62); A.cap(d, (c[0] - 105, c[1] + 38), (c[0] + 60, c[1] - 24), 34, SK, A.OL, 7)
        A.cap(d, P(480, 150), P(290, 30), 36, SK, A.OL, 7)
    return A.fin(im).copy()
if __name__ == "__main__":
    c = Image.new("RGBA", (2400, 1000), (255, 255, 255, 255))
    for i, t in enumerate(("puno", "cuatro", "tres")): c.alpha_composite(mano(t), (i * 800, 0))
    c.resize((1200, 500)).save("/tmp/manos.png")
