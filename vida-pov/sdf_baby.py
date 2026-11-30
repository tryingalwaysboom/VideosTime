import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def length(v):
    return np.sqrt(np.sum(v * v, axis=-1))


def sd_ell(p, c, r):
    q = (p - np.array(c)) / np.array(r)
    k0 = length(q)
    k1 = length(q / np.array(r))
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)


def sd_sph(p, c, r):
    return length(p - np.array(c)) - r


def sd_torus_z(p, c, R, r, sx=1.0):
    q = p - np.array(c)
    a = np.sqrt((q[..., 0] / sx) ** 2 + q[..., 1] ** 2) - R
    return np.sqrt(a * a + q[..., 2] ** 2) - r


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


EYE_Y, EYE_X, EYE_Z, EYE_R = 0.30, 0.165, 0.315, 0.118


def scene(p, mood):
    # skin
    head = sd_ell(p, (0, 0.28, 0), (0.47, 0.45, 0.43))
    jaw = sd_ell(p, (0, 0.06, 0.1), (0.27, 0.23, 0.3))
    skin = smin(head, jaw, 0.12)
    for sx in (-1, 1):
        skin = smin(skin, sd_sph(p, (sx * 0.21, 0.07, 0.19), 0.2), 0.12)
        skin = smin(skin, sd_ell(p, (sx * 0.455, 0.22, -0.02), (0.07, 0.1, 0.06)), 0.05)
        if mood == "sleep":
            skin = smin(skin, sd_sph(p, (sx * EYE_X, EYE_Y, EYE_Z - 0.045), EYE_R), 0.05)
        else:
            lid_y = EYE_Y + (0.115 if mood != "happy" else 0.1)
            skin = smin(skin, sd_ell(p, (sx * EYE_X, lid_y, EYE_Z - 0.06), (0.12, 0.04, 0.09)), 0.02)
            if mood == "happy":
                skin = smin(skin, sd_ell(p, (sx * EYE_X, EYE_Y - 0.115, EYE_Z - 0.03), (0.12, 0.04, 0.1)), 0.03)
    skin = smin(skin, sd_ell(p, (0, 0.165, 0.415), (0.042, 0.032, 0.04)), 0.04)
    for sx in (-1, 1):
        skin = smin(skin, sd_sph(p, (sx * 0.17, -0.33, 0.37), 0.085), 0.02)
    # eyes
    eyes = np.full(p.shape[:-1], 1e9)
    if mood != "sleep":
        for sx in (-1, 1):
            eyes = np.minimum(eyes, sd_sph(p, (sx * EYE_X, EYE_Y, EYE_Z), EYE_R))
    # blanket
    body = sd_ell(p, (0, -0.5, -0.05), (0.55, 0.5, 0.45))
    hood = sd_ell(p, (0, 0.3, -0.14), (0.6, 0.6, 0.42))
    rim = sd_torus_z(p, (0, 0.27, 0.13), 0.5, 0.075, sx=1.0)
    blanket = smin(smin(body, hood, 0.15), rim, 0.08)
    flap = sd_ell(p, (0, -0.36, 0.32), (0.4, 0.1, 0.12))
    blanket = smin(blanket, flap, 0.05)
    # hair curl
    hair = np.minimum(sd_ell(p, (0.0, 0.73, 0.06), (0.05, 0.075, 0.05)), sd_ell(p, (-0.05, 0.70, 0.1), (0.04, 0.05, 0.04)))
    hair = np.minimum(hair, sd_ell(p, (0.055, 0.705, 0.09), (0.035, 0.045, 0.04)))
    return skin, eyes, blanket, hair


def dist(p, mood):
    s, e, b, h = scene(p, mood)
    return np.minimum(np.minimum(s, e), np.minimum(b, h))


def render(mood, N=900):
    xs = np.linspace(-1, 1, N)
    X, Y = np.meshgrid(xs, -xs)
    ro = np.stack([X * 0.95, Y * 0.95 + 0.0, np.full_like(X, 3.0)], -1).reshape(-1, 3)
    rd = np.array([0, 0, -1.0])
    t = np.zeros(len(ro))
    hit = np.zeros(len(ro), bool)
    act = np.ones(len(ro), bool)
    for _ in range(90):
        idx = np.nonzero(act)[0]
        if len(idx) == 0:
            break
        p = ro[idx] + rd * t[idx, None]
        d = dist(p, mood)
        t[idx] += d * 0.9
        h = d < 0.0008
        hit[idx[h]] = True
        far = t[idx] > 6
        act[idx[h | far]] = False
    P = ro + rd * t[:, None]
    hi = np.nonzero(hit)[0]
    p = P[hi]
    e = 0.0015
    n = np.stack([dist(p + np.array([e, 0, 0]), mood) - dist(p - np.array([e, 0, 0]), mood),
                  dist(p + np.array([0, e, 0]), mood) - dist(p - np.array([0, e, 0]), mood),
                  dist(p + np.array([0, 0, e]), mood) - dist(p - np.array([0, 0, e]), mood)], -1)
    n /= length(n)[:, None] + 1e-9
    s, ey, b, hr = scene(p, mood)
    mat = np.argmin(np.stack([s, ey, b, hr], -1), -1)
    # AO
    ao = np.ones(len(p))
    for i in range(1, 6):
        hh = 0.02 * i
        ao -= (hh - dist(p + n * hh, mood)) * (1.6 / i)
    ao = np.clip(ao, 0.35, 1)
    L1 = np.array([-0.5, 0.55, 0.68]); L1 /= np.linalg.norm(L1)
    L2 = np.array([0.7, 0.1, 0.5]); L2 /= np.linalg.norm(L2)
    V = np.array([0, 0, 1.0])
    ndl = n @ L1
    ndl2 = np.clip(n @ L2, 0, 1)
    fres = (1 - np.clip(n @ V, 0, 1)) ** 3
    col = np.zeros((len(p), 3))
    # skin
    skin_c = np.array([1.0, 0.80, 0.68])
    q = p
    blush = np.zeros(len(p))
    for sx in (-1, 1):
        dd = (q[:, 0] - sx * 0.22) ** 2 + ((q[:, 1] - 0.1) * 1.3) ** 2
        blush += np.exp(-dd / 0.009)
    sk = skin_c * (1 - 0.35 * blush[:, None]) + np.array([1.0, 0.55, 0.55]) * 0.35 * blush[:, None]
    nose = np.exp(-((q[:, 0]) ** 2 + (q[:, 1] - 0.165) ** 2) / 0.003)
    sk = sk * (1 - 0.2 * nose[:, None]) + np.array([1.0, 0.62, 0.58]) * 0.2 * nose[:, None]
    hairtint = np.clip((q[:, 1] - 0.55) / 0.15, 0, 1) * np.clip(n[:, 1], 0, 1)
    sk = sk * (1 - 0.35 * hairtint[:, None]) + np.array([0.62, 0.42, 0.3]) * 0.35 * hairtint[:, None]
    mouthcav = (mood == "happy") & (np.abs(q[:, 0]) < 0.075) & (q[:, 1] < 0.07) & (q[:, 1] > -0.01) & (q[:, 2] < 0.405)
    wrap = np.clip((ndl + 0.5) / 1.5, 0, 1)
    sss = np.array([1.0, 0.45, 0.35])
    diff = wrap[:, None] * (1 - (1 - wrap[:, None]) * (1 - sss) * 0.6)
    lit = sk * (0.42 * ao[:, None] + 0.75 * diff + 0.18 * ndl2[:, None]) + fres[:, None] * np.array([1.0, 0.85, 0.85]) * 0.25
    spec = np.clip(n @ ((L1 + V) / np.linalg.norm(L1 + V)), 0, 1) ** 40 * 0.12
    lit += spec[:, None]
    if mood == "happy":
        lit[mouthcav] = np.array([0.55, 0.18, 0.22]) * (0.6 + 0.4 * ao[mouthcav, None])
    m0 = mat == 0
    col[m0] = lit[m0]
    # eyes
    m1 = mat == 1
    if m1.any():
        pe = p[m1]
        cx = np.where(pe[:, 0] < 0, -EYE_X, EYE_X)
        v = (pe - np.stack([cx, np.full(len(pe), EYE_Y), np.full(len(pe), EYE_Z)], -1)) / EYE_R
        fwd = np.array([0, -0.05, 1.0]); fwd /= np.linalg.norm(fwd)
        ang = np.arccos(np.clip(v @ fwd, -1, 1))
        iris_c = np.array([0.42, 0.26, 0.14])
        c = np.ones((len(pe), 3)) * np.array([0.97, 0.96, 0.98])
        ir = ang < 0.72
        rad = ang / 0.72
        ic = iris_c * (0.6 + 0.6 * rad[:, None]) * 1.0
        ic = np.where((rad > 0.85)[:, None], iris_c * 0.45, ic)
        c[ir] = ic[ir]
        c[ang < 0.34] = np.array([0.05, 0.03, 0.04])
        nn = n[m1]
        ec = c * (0.35 + 0.65 * np.clip((nn @ L1 + 0.3) / 1.3, 0, 1))[:, None] * ao[m1, None]
        hv = (L1 + V) / np.linalg.norm(L1 + V)
        sp = np.clip(nn @ hv, 0, 1) ** 220 * 1.6 + np.clip(nn @ ((L2 + V) / np.linalg.norm(L2 + V)), 0, 1) ** 300 * 0.8
        col[m1] = ec + sp[:, None]
    # blanket (soft knit mint)
    m2 = mat == 2
    bc = np.array([0.80, 0.93, 0.89])
    knit = 0.012 * np.sin(p[m2][:, 0] * 260) * np.sin(p[m2][:, 1] * 260)
    dif2 = np.clip((ndl[m2] + 0.6) / 1.6, 0, 1)
    col[m2] = bc * (0.45 * ao[m2, None] + 0.6 * dif2[:, None] + 0.1 * ndl2[m2, None]) * (1 + knit[:, None]) + fres[m2, None] * 0.18
    m3 = mat == 3
    hc = np.array([0.45, 0.28, 0.18])
    col[m3] = hc * (0.4 + 0.7 * np.clip((ndl[m3] + 0.3) / 1.3, 0, 1))[:, None] + (np.clip(n[m3] @ ((L1 + V) / np.linalg.norm(L1 + V)), 0, 1) ** 30 * 0.25)[:, None]
    img = np.zeros((N * N, 4))
    img[hi, :3] = np.clip(col, 0, 1)
    img[hi, 3] = 1
    im = Image.fromarray((img.reshape(N, N, 4) * 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)

    def px(x, y):
        return ((x / 0.95 + 1) / 2 * (N - 1), (1 - (y / 0.95 + 1) / 2) * (N - 1))
    u = N / 900
    if mood == "sleep":
        for sx in (-1, 1):
            x0, y0 = px(sx * EYE_X - 0.09, EYE_Y + 0.02)
            x1, y1 = px(sx * EYE_X + 0.09, EYE_Y - 0.06)
            d.arc([x0, y0, x1, y1], 20, 160, fill=(110, 60, 55, 255), width=int(5 * u))
            for k in (-0.05, 0, 0.05):
                a, bq = px(sx * EYE_X + k, EYE_Y - 0.035)
                c2, d2 = px(sx * EYE_X + k * 1.3, EYE_Y - 0.065)
                d.line([a, bq, c2, d2], fill=(110, 60, 55, 255), width=int(3 * u))
    if mood != "sleep":
        for sx in (-1, 1):
            for k, (dx, dy) in enumerate([(0.105, 0.075), (0.12, 0.045)]):
                a, bq = px(sx * (EYE_X + dx * 0.9), EYE_Y + dy)
                c2, d2 = px(sx * (EYE_X + dx * 0.9 + 0.035), EYE_Y + dy + 0.03)
                d.line([a, bq, c2, d2], fill=(60, 35, 30, 255), width=int(4 * u))
    if mood in ("open", "worried"):
        x0, y0 = px(-0.045, 0.06)
        x1, y1 = px(0.045, 0.0)
        if mood == "open":
            d.arc([x0, y0, x1, y1], 25, 155, fill=(185, 90, 95, 255), width=int(6 * u))
        else:
            x0, y0 = px(-0.04, 0.03)
            x1, y1 = px(0.04, -0.03)
            d.arc([x0, y0, x1, y1], 205, 335, fill=(170, 80, 90, 255), width=int(6 * u))
    if mood == "worried":
        for sx in (-1, 1):
            a, bq = px(sx * 0.23, EYE_Y + 0.155)
            c2, d2 = px(sx * 0.09, EYE_Y + 0.19)
            d.line([a, bq, c2, d2], fill=(160, 115, 90, 220), width=int(7 * u))
        a, bq = px(0.33, 0.52)
        d.ellipse([a - 14 * u, bq - 10 * u, a + 14 * u, bq + 24 * u], fill=(150, 205, 255, 230))
        d.polygon([(a - 12 * u, bq), (a + 12 * u, bq), (a, bq - 26 * u)], fill=(150, 205, 255, 230))
    if mood == "happy":
        x0, y0 = px(-0.075, 0.085)
        x1, y1 = px(0.075, -0.045)
        d.chord([x0, y0, x1, y1], 0, 180, fill=(150, 55, 70, 255))
        a0, b0 = px(-0.04, -0.005)
        a1, b1 = px(0.04, -0.04)
        d.ellipse([a0, b0, a1, b1], fill=(240, 120, 130, 255))
    if mood == "sleep":
        x0, y0 = px(-0.02, 0.045)
        x1, y1 = px(0.02, 0.005)
        d.ellipse([x0, y0, x1, y1], fill=(200, 110, 115, 255))
    return im


def baby(mood, size):
    key = (mood,)
    if key not in _cache:
        _cache[key] = render(mood, 1000)
    return _cache[key].resize((size, size), Image.LANCZOS)


_cache = {}

if __name__ == "__main__":
    import time
    row = Image.new("RGBA", (2000, 500), (255, 228, 215, 255))
    for i, m in enumerate(["open", "happy", "worried", "sleep"]):
        t0 = time.time()
        b = render(m, 500)
        print(m, round(time.time() - t0, 1))
        row.alpha_composite(b, (i * 500, 0))
    row.convert("RGB").save("/home/claude/vida/sdf_test.png")
