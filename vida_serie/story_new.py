# ================= STORY: Luna / seguidores = padrinos =================
FOLLOWERS = 257
S = "LUNA"
LC = (150, 110, 230)

T = {}
T["luna"] = at("luna", 1)
T["no"] = at("no")
T["padrino"] = at("padrino", 1)
T["tiene2"] = at("tiene", 2)
T["n257"] = at("257")
T["cada"] = at("cada")
T["sigue"] = at("sigue")
T["padrino2"] = at("padrino", 2)
T["madrina"] = at("madrina")
T["y_entre"] = at("y", after=9.0) - 0.05
T["vida"] = at("vida")
T["hasta"] = at("hasta")
T["final"] = at("final")
T["siguenos"] = at("siguenos")
T["padrino3"] = at("padrino", 3)
T["luna2"] = at("luna", 2)
T["espera"] = at("espera")
DUR = round(WORDS[-1]["fin"] + 0.04 + 0.1, 2)


def count_now(t):
    a = T["n257"] - 0.1
    u = min(1.0, max(0.0, (t - a) / 1.1))
    return int(round(FOLLOWERS * (1 - (1 - u) ** 3)))


def big_counter(fr, t, t0):
    n = count_now(t)
    p = glass_panel(760, 330, r=70, fill=(255, 255, 255, 245))
    d = ImageDraw.Draw(p)
    d.rounded_rectangle((14, 14, 746, 316), 58, outline=(255, 150, 190, 255), width=10)
    d.text((380, 78), "PADRINOS", font=fred(58, 700), fill=(150, 110, 130), anchor="mm")
    d.text((380, 210), str(n), font=fred(170, 700), fill=INK, anchor="mm")
    k = pop(t, t0, 0.4) * (1 + (0.06 * math.sin((t - t0) * 9) if n < FOLLOWERS else 0.02 * math.sin(t * 6)))
    place(fr, p, 540, 1150, k, rot=sway(t, 2, 2.4))


def person_icon(col, size=150):
    Q = 2
    im = Image.new("RGBA", (size * Q, size * Q), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = size * Q
    d.ellipse((0, 0, s, s), fill=col + (255,))
    d.ellipse((s * .33, s * .17, s * .67, s * .51), fill=(255, 255, 255, 255))
    d.chord((s * .18, s * .52, s * .82, s * 1.06), 180, 360, fill=(255, 255, 255, 255))
    return im.resize((size, size), Image.LANCZOS)


def equal_card(t, t0):
    p = glass_panel(900, 300, r=60, fill=(255, 255, 255, 245))
    d = ImageDraw.Draw(p)
    d.rounded_rectangle((12, 12, 888, 288), 50, outline=(255, 170, 200, 255), width=8)
    p.alpha_composite(person_icon((120, 170, 255), 130), (70, 40))
    d.text((135, 232), "SEGUIDOR", font=fred(40, 700), fill=INK, anchor="mm")
    d.text((450, 112), "=", font=fred(130, 700), fill=(255, 130, 170), anchor="mm")
    hp = heart3d(130)
    p.alpha_composite(hp.resize((130, int(130 * hp.height / hp.width)), Image.LANCZOS), (700, 40))
    d.text((765, 232), "PADRINO", font=fred(40, 700), fill=INK, anchor="mm")
    k = pop(t, t0, 0.4) * (1 + 0.025 * math.sin((t - t0) * 7))
    place(fr_holder[0], p, 520, 1160, k * 0.86, rot=sway(t, 1.5, 2.6))


fr_holder = [None]


def follow_btn(fr, t, t0):
    k = eb((t - t0) / 0.35)
    if k <= 0:
        return
    w, h = 640, 170
    p = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 85, fill=(254, 44, 85, 255))
    d.rounded_rectangle((8, 8, w - 9, 60), 30, fill=(255, 255, 255, 40))
    d.text((w / 2, h / 2 + 2), "+ Seguir", font=fred(84, 700), fill=(255, 255, 255), anchor="mm")
    puls = 1 + 0.06 * max(0.0, math.sin((t - t0) * 7))
    place(fr, p, 520, 1180, k * puls * 0.92)
    # dedo que toca
    if t >= t0 + 0.4:
        u = (t - t0 - 0.4) % 1.2
        dy = -26 * math.sin(min(1, u / 0.3) * math.pi) if u < 0.3 else 0
        hand = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
        hd = ImageDraw.Draw(hand)
        hd.ellipse((40, 70, 170, 200), fill=(255, 214, 190, 255))
        hd.rounded_rectangle((70, 0, 116, 120), 23, fill=(255, 214, 190, 255))
        hd.ellipse((76, 6, 110, 40), fill=(255, 236, 226, 255))
        place(fr, hand, 700, 1330 + dy, 0.8, rot=-18)
        if u < 0.45:
            rings(fr, t, t - u + 0.15, 640, 1200)


def scene_base(t):
    # 1. Ella es Luna
    if t < T["no"] - 0.05:
        fr = compose3(t, "happy", "up", S, 540, 0.7, sway(t, 4, 2.4), abs(math.sin(t * 5)) * 12, 0, 2.0, mob=1.6, light="pink", la=min(1, 0.4 + t * 2), hl=1.0, sign_col=LC)
        place(fr, stk("Ella es Luna", 66, (255, 212, 80)), 540, 680, pop(t, 0.05, 0.35), rot=-4)
        confetti(fr, t, 0.1, 1.4, 40, 5)
        return fr
    # 2. y no tiene un padrino
    if t < T["tiene2"] - 0.05:
        fr = compose3(t, "worried", "down", S, 540, 0.7, sway(t, 3, 1.6), 0, 0, 1.3, light="moon", la=0.8, sign_col=LC)
        chip(fr, "¿Un padrino?", 680, t, T["padrino"] - 0.1, size=60)
        return fr
    # 3. Tiene 257
    if t < T["cada"] - 0.05:
        fr = compose3(t, "sparkle", "clap", S, 540, 0.7, sway(t, 3, 2.4), abs(math.sin(t * 6)) * 12, 0, 2.6, mob=2.0, light="pink", la=.9, hl=1.0, sign_col=LC)
        fr = dim(fr, 0.22, 8)
        big_counter(fr, t, T["tiene2"] - 0.05)
        place(fr, stk("¡Tiene muchos!", 62, (255, 212, 80)), 540, 900, pop(t, T["tiene2"], 0.35), rot=-5)
        if t >= T["n257"] + 1.0:
            confetti(fr, t, T["n257"] + 1.0, 1.4, 50, 9)
            hearts_float(fr, t, T["n257"] + 0.9, 10, 13, 2.4, 540, 1300, 380)
        return fr
    # 4. Cada persona que sigue la cuenta es su padrino o su madrina
    if t < T["y_entre"]:
        fr = compose3(t, "smile", "wave", S, 540, 0.7, sway(t, 3, 2.2), 0, 0, 1.8, light="warm", la=.6, sign_col=LC)
        fr = dim(fr, 0.25, 9)
        fr_holder[0] = fr
        if t < T["madrina"] - 0.1:
            equal_card(t, T["cada"] - 0.05)
            if t >= T["sigue"] - 0.05:
                chip(fr, "Si sigues la cuenta...", 900, t, T["sigue"] - 0.05, size=52)
        else:
            tint_split(fr)
            for kind, cx, col, txt, t0 in ((0, 290, (120, 170, 255), "PADRINO", T["madrina"] - 0.1), (1, 790, (255, 150, 190), "MADRINA", T["madrina"] + 0.05)):
                p = glass_panel(400, 360, r=56, fill=(255, 255, 255, 245))
                d = ImageDraw.Draw(p)
                d.rounded_rectangle((12, 12, 388, 348), 46, outline=col + (255,), width=9)
                p.alpha_composite(person_icon(col, 170), (115, 40))
                d.text((200, 290), txt, font=fred(56, 700), fill=INK, anchor="mm")
                place(fr, p, cx - 20 * kind + 10, 1150, pop(t, t0, 0.4) * 0.88, rot=sway(t, 2.5, 3.0, kind + 1))
            chip(fr, "Tú eres uno", 900, t, T["madrina"] + 0.3, size=56)
        return fr
    # 5. entre todos decidimos su vida
    if t < T["hasta"] - 0.05:
        fr = compose3(t, "open", "up", S, 540, 0.7, sway(t, 3, 2.0), 0, 0, 1.6, light="moon", la=.7, sign_col=LC)
        fr = dim(fr, 0.22, 8)
        place(fr, life_panel(min(10.0, (t - T["y_entre"]) / 1.5 * 10)), 520, 1160, pop(t, T["y_entre"], 0.4) * 0.86)
        chip(fr, "Decidimos entre todos", 880, t, T["y_entre"] + 0.1, size=54)
        return fr
    # 6. hasta el final
    if t < T["siguenos"] - 0.05:
        fr = compose3(t, "sleep", "hug", S, 540, 0.7 + 0.05 * min(1, (t - T["hasta"]) / 1.3), 0, 0, 0, 1.0, light="warm", la=.9, mob=0.5, sign_col=LC)
        fr = dim(fr, 0.15, 6)
        u = min(1.0, (t - T["hasta"]) / 0.9)
        place(fr, life_panel(10 + 30 * eo(u)), 520, 1160, 0.86)
        hearts_float(fr, t, T["final"], 8, 21, 2.2, 540, 1300, 330)
        return fr
    # 7. Síguenos y sé su padrino
    if t < T["luna2"] - 0.05:
        fr = compose3(t, "happy", "wave", S, 540, 0.7, sway(t, 4, 2.4), abs(math.sin(t * 5)) * 10, 0, 2.2, light="pink", la=.8, hl=1.0, sign_col=LC)
        fr = dim(fr, 0.2, 8)
        follow_btn(fr, t, T["siguenos"] - 0.05)
        chip(fr, "Sé su padrino", 900, t, T["padrino3"] - 0.1, size=60)
        return fr
    # 8. Luna te espera
    fr = compose3(t, "sparkle", "up", S, 540, 0.72, sway(t, 4, 2.4), abs(math.sin(t * 5)) * 10, 0, 2.0, light="pink", la=.9, hl=1.0, sign_col=LC)
    follow_btn(fr, t, T["luna2"] - 0.2)
    hearts_float(fr, t, T["luna2"], 10, 33, 2.0, 540, 1100, 340)
    return fr


def bounds():
    ks = ["no", "tiene2", "cada", "y_entre", "hasta", "siguenos", "luna2"]
    return sorted(set(T[k] - 0.05 for k in ks))


def build_shots():
    B = [0.0] + bounds() + [DUR]
    PAT = [(1.0, 1.3, (.5, .5), (.5, .47)), (1.45, 1.12, (.44, .47), (.5, .47)), (1.1, 1.5, (.5, .5), (.5, .45)), (1.4, 1.1, (.56, .46), (.5, .5))]
    SAFE = [(T["tiene2"] - 0.05, T["cada"] - 0.05, 1.04), (T["cada"] - 0.05, T["y_entre"], 1.03), (T["y_entre"] - 0.05, T["siguenos"] - 0.05, 1.04),
            (T["siguenos"] - 0.05, DUR, 1.04)]
    out, i = [], 0
    for a, b in zip(B[:-1], B[1:]):
        n = max(1, int(math.ceil((b - a) / 2.0)))
        for j in range(n):
            s0 = a + (b - a) * j / n
            s1 = a + (b - a) * (j + 1) / n
            z0, z1, c0, c1 = PAT[i % len(PAT)]
            i += 1
            for (x0, x1, zm) in SAFE:
                if x0 <= s0 < x1:
                    z0, z1 = 1.0, zm
                    c0, c1 = (.5, .5), (.5, .5 + 0.02 * (j % 2))
            out.append((s0, s1, z0, z1, c0, c1))
    out.append((DUR, 999, 1.0, 1.0, (.5, .5), (.5, .5)))
    return out


def hud(fr, t):
    n = str(count_now(t)) if t >= T["n257"] - 0.1 else ("0" if t >= T["padrino"] - 0.1 else "?")
    items = [("BEBÉ", "LUNA"), ("PADRINOS", n)]
    ws = [270, 330]
    x = 540 - (sum(ws) + 20) / 2
    for (lab, val), w in zip(items, ws):
        p = glass_panel(w, 112, r=20, fill=(255, 246, 232, 240))
        d = ImageDraw.Draw(p)
        hi = lab == "PADRINOS" and T["n257"] - 0.1 <= t < T["n257"] + 1.4
        d.rounded_rectangle((2, 2, w - 3, 109), 18, outline=(255, 130, 170, 255) if hi else (176, 120, 80, 255), width=6 if hi else 4)
        d.text((16, 12), lab, font=fred(24, 700), fill=(150, 110, 130))
        d.text((16, 100), val, font=fred(52, 700), fill=INK, anchor="ls")
        fr.alpha_composite(p, (int(x), 150))
        x += w + 20
    txt = "Seguidor = Padrino"
    f = fred(34, 700)
    bb = f.getbbox(txt)
    w = bb[2] - bb[0] + 70
    p = glass_panel(w, 54, r=27, fill=(255, 246, 232, 240))
    ImageDraw.Draw(p).text((w // 2, 27), txt, font=f, fill=INK, anchor="mm")
    fr.alpha_composite(p, (int(540 - w / 2), 270))


def make_audio(path):
    import wave
    sr = 44100
    n = int(DUR * sr)
    mus = np.zeros(n, np.float32)

    def bell(m, t0, amp, dur=1.6):
        f = 440 * 2 ** ((m - 69) / 12)
        i0 = int(t0 * sr)
        L = min(int(dur * sr), n - i0)
        if i0 >= n or L <= 0:
            return
        x = np.arange(L) / sr
        env = np.exp(-x * 3.2) * np.minimum(1, x * 300)
        w = np.sin(2 * np.pi * f * x) + 0.28 * np.sin(2 * np.pi * 3 * f * x) * np.exp(-x * 7)
        mus[i0:i0 + L] += (w * env * amp).astype(np.float32)

    chords = [[72, 76, 79, 84], [69, 72, 76, 81], [65, 69, 72, 77], [67, 71, 74, 79]]
    tt, step = 0.0, 0
    beat = PAL["beat"]
    while tt < DUR:
        ch = chords[(step // 8) % 4]
        bell(ch[[0, 1, 2, 3, 2, 1, 2, 1][step % 8]] + PAL["oct"], tt, 0.17)
        if step % 8 == 0:
            bell(ch[0] - 24 + PAL["oct"], tt, 0.14, 2.4)
        tt += beat
        step += 1
    sfx = np.zeros(n, np.float32)

    def add(t0, arr, amp=1.0):
        i0 = int(t0 * sr)
        if i0 < 0 or i0 >= n:
            return
        L = min(len(arr), n - i0)
        sfx[i0:i0 + L] += arr[:L] * amp

    def tone(f0, f1, dur, env=14):
        x = np.arange(int(dur * sr)) / sr
        f = f0 + (f1 - f0) * x / dur
        ph = 2 * np.pi * np.cumsum(f) / sr
        return (np.sin(ph) * np.exp(-x * env) * np.minimum(1, x * 400)).astype(np.float32)

    for k in ["luna", "tiene2", "cada", "madrina", "y_entre", "siguenos", "luna2"]:
        add(T[k] - 0.05, tone(520, 940, 0.13, 22), 0.4)
    for k in ["luna", "final", "espera"]:
        for i, f in enumerate((1318, 1568, 1976, 2637)):
            add(T[k] + i * 0.06, tone(f, f, 0.4, 9), 0.2)
    for j in range(12):  # contador subiendo
        add(T["n257"] - 0.1 + j * 0.09, tone(900 + 50 * j, 940 + 50 * j, 0.05, 25), 0.18)
    for i, f in enumerate((1318, 1568, 1976, 2637)):
        add(T["n257"] + 1.0 + i * 0.06, tone(f, f, 0.4, 9), 0.24)
    add(T["padrino"], tone(520, 300, 0.3, 7), 0.3)
    for k in ("siguenos", "padrino3"):
        add(T[k] + 0.4, tone(1200, 1500, 0.08, 20), 0.3)
    for name, arr in (("mus.wav", mus), ("sfx.wav", sfx)):
        a = np.clip(arr, -1, 1)
        with wave.open(OUT + name, "w") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
            wf.writeframes((a * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", VD + "voz.mp3", "-ar", str(sr), "-ac", "1", OUT + "voz_edit.wav"], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", OUT + "voz_edit.wav", "-i", OUT + "mus.wav", "-i", OUT + "sfx.wav",
                    "-filter_complex",
                    "[0:a]volume=1.0[v];[1:a]aecho=0.8:0.6:70|140:0.25|0.15,volume=0.2,lowpass=f=7000[m];[2:a]volume=0.4[s];"
                    f"[v][m][s]amix=inputs=3:normalize=0:duration=longest,atrim=0:{DUR},volume=6dB,alimiter=limit=0.93,aformat=channel_layouts=stereo[a]",
                    "-map", "[a]", "-c:a", "aac", "-b:a", "160k", path], check=True)
