import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from sdf_baby import length, sd_ell, sd_sph, smin, smax

EX, EY, EZ, ER = 0.16, 0.285, 0.30, 0.1


def scene(p, mood):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    head = sd_ell(p, (0, 0.27, 0), (0.44, 0.45, 0.42))
    skin = smin(head, sd_sph(p, (0, -0.03, 0.22), 0.13), 0.12)
    for sx in (-1, 1):
        skin = smin(skin, sd_sph(p, (sx * 0.2, 0.07, 0.19), 0.19), 0.14)
        skin = smin(skin, sd_ell(p, (sx * 0.43, 0.2, -0.03), (0.07, 0.1, 0.06)), 0.04)
        if mood == "sleep":
            skin = smin(skin, sd_sph(p, (sx * EX, EY, EZ - 0.035), ER), 0.04)
        else:
            up = 0.085 if mood != "happy" else 0.07
            skin = smin(skin, sd_ell(p, (sx * EX, EY + up, EZ - 0.035), (0.12, 0.045, 0.095)), 0.025)
            lo = 0.088 if mood != "happy" else 0.07
            skin = smin(skin, sd_ell(p, (sx * EX, EY - lo, EZ - 0.04), (0.11, 0.035, 0.09)), 0.025)
    skin = smin(skin, sd_ell(p, (0, 0.2, 0.37), (0.03, 0.06, 0.04)), 0.04)
    skin = smin(skin, sd_sph(p, (0, 0.155, 0.405), 0.042), 0.035)
    for sx in (-1, 1):
        skin = smin(skin, sd_sph(p, (sx * 0.03, 0.142, 0.39), 0.026), 0.02)
        skin = smax(skin, -sd_sph(p, (sx * 0.024, 0.128, 0.418), 0.011), 0.006)
        skin = smin(skin, sd_sph(p, (sx * 0.19, -0.27, 0.33), 0.075), 0.03)
    lips = np.minimum(sd_ell(p, (0, 0.062, 0.36), (0.06, 0.02, 0.035)), sd_ell(p, (0, 0.03, 0.35), (0.05, 0.022, 0.035)))
    if mood == "happy":
        lips = smax(lips, -sd_ell(p, (0, 0.045, 0.375), (0.045, 0.02, 0.03)), 0.008)
    skin = smin(skin, sd_ell(p, (0, 0.05, 0.33), (0.07, 0.04, 0.04)), 0.03)
    eyes = np.full(p.shape[:-1], 1e9)
    if mood != "sleep":
        for sx in (-1, 1):
            eyes = np.minimum(eyes, sd_sph(p, (sx * EX, EY, EZ), ER))
    # beanie
    hat = smax(sd_ell(p, (0, 0.3, -0.01), (0.47, 0.48, 0.45)), -(y - 0.5), 0.02)
    brim = smax(sd_ell(p, (0, 0.5, -0.01), (0.49, 0.07, 0.47)), -sd_ell(p, (0, 0.5, -0.01), (0.4, 0.2, 0.38)), 0.01)
    hat = np.minimum(hat, brim)
    hat = np.minimum(hat, sd_sph(p, (0, 0.84, -0.05), 0.11))
    # swaddle with folds
    body = sd_ell(p, (0, -0.55, -0.1), (0.6, 0.48, 0.42))
    collar = sd_ell(p, (0, -0.16, 0.05), (0.5, 0.12, 0.34))
    wrap = smin(body, collar, 0.1)
    wrap = wrap + 0.012 * np.sin(x * 22 + y * 9) * np.sin(y * 14 - x * 5)
    flap = sd_ell(p, (-0.08, -0.42, 0.25), (0.42, 0.12, 0.12)) + 0.01 * np.sin(x * 30)
    wrap = smin(wrap, flap, 0.05)
    return skin, eyes, lips, hat, wrap


def dist(p, mood):
    s = scene(p, mood)
    d = s[0]
    for q in s[1:]:
        d = np.minimum(d, q)
    return d


def render(mood, N=1000):
    fov = np.tan(np.radians(15))
    xs = np.linspace(-1, 1, N)
    X, Y = np.meshgrid(xs, -xs)
    ro0 = np.array([0, 0.0, 4.2])
    rd = np.stack([X * fov, Y * fov - 0.0, -np.ones_like(X)], -1).reshape(-1, 3)
    rd /= length(rd)[:, None]
    ro = np.broadcast_to(ro0, rd.shape)
    t = np.full(len(rd), 2.5)
    hit = np.zeros(len(rd), bool)
    act = np.ones(len(rd), bool)
    for _ in range(110):
        idx = np.nonzero(act)[0]
        if len(idx) == 0:
            break
        p = ro[idx] + rd[idx] * t[idx, None]
        d = dist(p, mood)
        t[idx] += d * 0.85
        h = d < 0.0007
        hit[idx[h]] = True
        act[idx[h | (t[idx] > 6.5)]] = False
    hi = np.nonzero(hit)[0]
    p = ro[hi] + rd[hi] * t[hi, None]
    e = 0.0012
    n = np.stack([dist(p + np.array([e, 0, 0]), mood) - dist(p - np.array([e, 0, 0]), mood),
                  dist(p + np.array([0, e, 0]), mood) - dist(p - np.array([0, e, 0]), mood),
                  dist(p + np.array([0, 0, e]), mood) - dist(p - np.array([0, 0, e]), mood)], -1)
    n /= length(n)[:, None] + 1e-9
    parts = scene(p, mood)
    mat = np.argmin(np.stack(parts, -1), -1)
    ao = np.ones(len(p))
    for i in range(1, 7):
        hh = 0.018 * i
        ao -= (hh - dist(p + n * hh, mood)) * (1.4 / i)
    ao = np.clip(ao, 0.3, 1)
    # soft shadow from key light
    L1 = np.array([-0.55, 0.6, 0.6]); L1 /= np.linalg.norm(L1)
    sh = np.ones(len(p))
    tt = np.full(len(p), 0.02)
    for _ in range(28):
        q = p + n * 0.003 + L1 * tt[:, None]
        d = dist(q, mood)
        sh = np.minimum(sh, 10 * d / tt)
        tt += np.clip(d, 0.01, 0.08)
    sh = np.clip(sh, 0, 1)
    L2 = np.array([0.75, 0.0, 0.55]); L2 /= np.linalg.norm(L2)
    V = -rd[hi]
    ndl = n @ L1
    fill = np.clip(n @ L2, 0, 1)
    sky = 0.5 + 0.5 * n[:, 1]
    fres = (1 - np.clip(np.sum(n * V, -1), 0, 1)) ** 3
    Hv = L1 + V
    Hv /= length(Hv)[:, None]
    nh = np.clip(np.sum(n * Hv, -1), 0, 1)
    col = np.zeros((len(p), 3))
    key_c = np.array([1.0, 0.93, 0.82])
    fill_c = np.array([0.75, 0.82, 1.0])
    # skin
    m = mat == 0
    base = np.array([0.98, 0.78, 0.66])
    q = p
    bl = sum(np.exp(-(((q[:, 0] - sx * 0.21) ** 2 + ((q[:, 1] - 0.08) * 1.2) ** 2) / 0.012)) for sx in (-1, 1))
    tipn = np.exp(-((q[:, 0]) ** 2 + (q[:, 1] - 0.15) ** 2) / 0.004)
    sk = base * (1 - 0.3 * bl[:, None]) + np.array([0.98, 0.55, 0.52]) * 0.3 * bl[:, None]
    sk = sk * (1 - 0.15 * tipn[:, None]) + np.array([0.98, 0.6, 0.55]) * 0.15 * tipn[:, None]
    wrapd = np.clip((ndl + 0.45) / 1.45, 0, 1) * (0.35 + 0.65 * sh)
    sss = np.array([1.0, 0.42, 0.3])
    diff = wrapd[:, None] * (1 - (1 - wrapd[:, None]) * (1 - sss) * 0.7)
    lit = sk * (diff * key_c * 0.95 + fill[:, None] * fill_c * 0.22 + sky[:, None] * 0.28 * ao[:, None]) + fres[:, None] * np.array([1, 0.9, 0.88]) * 0.18
    lit += (nh ** 30 * 0.1 * sh)[:, None]
    col[m] = lit[m]
    # lips
    m = mat == 2
    lc = np.array([0.93, 0.55, 0.55])
    col[m] = lc * (diff[m] * key_c * 0.95 + fill[m, None] * fill_c * 0.2 + 0.25 * ao[m, None]) + (nh[m] ** 50 * 0.25)[:, None]
    # eyes
    m = mat == 1
    if m.any():
        pe = p[m]
        cx = np.where(pe[:, 0] < 0, -EX, EX)
        v = (pe - np.stack([cx, np.full(len(pe), EY), np.full(len(pe), EZ)], -1)) / ER
        fwd = np.array([0, -0.02, 1.0]); fwd /= np.linalg.norm(fwd)
        ang = np.arccos(np.clip(v @ fwd, -1, 1))
        irisc = np.array([0.30, 0.36, 0.45])
        c = np.ones((len(pe), 3)) * np.array([0.95, 0.94, 0.95])
        rad = ang / 0.78
        streak = 0.85 + 0.15 * np.sin(np.arctan2(v[:, 1], v[:, 0]) * 40)
        ic = irisc * (0.55 + 0.7 * rad[:, None]) * streak[:, None]
        ic = np.where((rad > 0.86)[:, None], irisc * 0.35, ic)
        ir = ang < 0.78
        c[ir] = ic[ir]
        c[ang < 0.33] = np.array([0.03, 0.03, 0.04])
        nn = n[m]
        ec = c * (0.3 + 0.7 * np.clip((nn @ L1 + 0.4) / 1.4, 0, 1))[:, None] * ao[m, None] * (0.5 + 0.5 * sh[m])[:, None]
        sp = nh[m] ** 400 * 2.0 + np.clip(nn @ ((L2 + np.array([0, 0, 1.0])) / np.linalg.norm(L2 + np.array([0, 0, 1.0]))), 0, 1) ** 500 * 0.9
        col[m] = ec + sp[:, None]
    # knit beanie + swaddle
    for mi, cc, f in ((3, np.array([0.93, 0.86, 0.78]), 160), (4, np.array([0.80, 0.86, 0.78]), 200)):
        m = mat == mi
        if not m.any():
            continue
        pk = p[m]
        knit = 0.5 + 0.5 * np.abs(np.sin(pk[:, 0] * f)) * np.abs(np.sin(pk[:, 1] * f * 0.5 + np.abs(np.sin(pk[:, 0] * f)) * 1.2))
        dd = np.clip((ndl[m] + 0.6) / 1.6, 0, 1) * (0.4 + 0.6 * sh[m])
        col[m] = cc * (0.82 + 0.18 * knit)[:, None] * (dd[:, None] * key_c * 0.85 + fill[m, None] * fill_c * 0.18 + 0.33 * ao[m, None]) + fres[m, None] * 0.12
    img = np.zeros((N * N, 4))
    img[hi, :3] = np.clip(col, 0, 1) ** (1 / 1.05)
    img[hi, 3] = 1
    im = Image.fromarray((img.reshape(N, N, 4) * 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    u = N / 1000

    def px(x, y, z=0.35):
        s = (ro0[2] - z) * fov
        return ((x / s + 1) / 2 * (N - 1), (1 - (y / s + 1) / 2) * (N - 1))
    if mood == "sleep":
        for sx in (-1, 1):
            pts = [px(sx * EX + k * 0.085, EY - 0.015 - 0.018 * (1 - k * k)) for k in np.linspace(-1, 1, 12)]
            d.line(pts, fill=(95, 55, 50, 255), width=int(4 * u), joint="curve")
            for k in np.linspace(-0.7, 0.9, 7):
                a = px(sx * EX + k * 0.085, EY - 0.015 - 0.018 * (1 - k * k))
                b = px(sx * EX + k * 0.095 + sx * 0.008, EY - 0.05 - 0.01 * (1 - k * k))
                d.line([a, b], fill=(95, 55, 50, 230), width=int(2 * u))
    else:
        for sx in (-1, 1):
            for k in np.linspace(-0.4, 1.0, 6):
                a = px(sx * EX + sx * k * 0.08, EY + 0.06 + 0.02 * (1 - k * k))
                b = px(sx * EX + sx * (k * 0.09 + 0.02), EY + 0.1 + 0.02 * (1 - k * k))
                d.line([a, b], fill=(60, 35, 30, 220), width=int(2 * u))
    if mood == "worried":
        for sx in (-1, 1):
            a = px(sx * 0.24, EY + 0.15)
            b = px(sx * 0.09, EY + 0.185)
            d.line([a, b], fill=(170, 125, 100, 170), width=int(6 * u))
    return im


_cache = {}


def baby(mood, size):
    if mood not in _cache:
        _cache[mood] = render(mood, 1000)
    return _cache[mood].resize((size, size), Image.LANCZOS)


if __name__ == "__main__":
    import time
    row = Image.new("RGBA", (2000, 500), (238, 230, 220, 255))
    for i, mo in enumerate(["open", "happy", "worried", "sleep"]):
        t0 = time.time()
        row.alpha_composite(render(mo, 500), (i * 500, 0))
        print(mo, round(time.time() - t0, 1))
    row.convert("RGB").save("/home/claude/vida/sdf2_test.png")
