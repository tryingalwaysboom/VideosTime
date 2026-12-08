"""Mezcla de «El número en la mano»"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0]]
import render_dn3 as D
SFX = os.path.join(HERE, "..", "descargas", "mateo_sfx"); VOZ = os.path.join(HERE, "voz_dn3"); S, E, WI, WE, TOTAL = D.S, D.E, D.WI, D.WE, D.TOTAL
ev = []
N4b = "N4b_sonrie"
N1, N2, L3, N4, N5, N7, N8, N10, N11 = "N1_hook", "N2_mano", "L3_borra", "N4_noche", "N5_cuelgas", "N7_vecina", "N8_numero", "N10_concl", "N11_share"
TMPD = os.path.join(HERE, "tmp_dn3"); BEEP, RING, AGUA = [os.path.join(TMPD, f"sfx_{n}.wav") for n in ("beep", "ring", "agua")]
ev += [("brillo", .05, 1.0, .3), ("whoosh", S(N1) - .02, .4, .12)]
_a, _b = WI(N4, 4), WE(N4, 6)
for i in range(9): ev.append((BEEP, _a + (_b - _a) * i / 8, .07, .35))
ev += [(RING, WE(N4, 6) + .05, 1.7, .22), (BEEP, S(N5) + .02, .07, .3), (AGUA, WI(N2, 9) - .05, E(L3) - WI(N2, 9) + .15, .16)]
ev += [("brillo", WI(N7, 1) - .02, 1.0, .3), ("piano", WI(N4b, 5) - .05, 1.0, .2), ("piano", S(N7) + .1, 1.2, .2), ("lapiz", WI(N8, 14) - .1, WE(N8, 17) - WI(N8, 14) + .1, .5, True), ("piano", WI(N10, 4) - .05, 1.0, .22), ("brillo", S(N11) + .1, 1.0, .3)]
for t0_, t1_, fn_, k_, lid_ in D.SHOTS:
    if lid_ in (N1, N2, N4, N4b, N5, N7, N8, N10, N11) and t0_ > D.S(lid_) + .3: ev.append(("whoosh", t0_ - .03, .3, .08))
ev = [(e[0], max(0.0, e[1])) + tuple(e[2:]) for e in ev]
for e in ev: print(f"{e[0]:8s} {e[1]:6.2f} dur {e[2]:.2f}")
ins = []; fl = []; n = 0
for lid, *_ in D.LINEAS:
    ins += ["-i", os.path.join(VOZ, lid + ".wav")]; fl.append(f"[{n}:a]adelay={int(S(lid) * 1000)}|{int(S(lid) * 1000)},volume=1.0[v{n}]"); n += 1
vn = n
for e in ev:
    f, t, du, vol = e[:4]; loop = len(e) > 4
    ins += (["-stream_loop", "-1"] if loop else []) + ["-i", (f if os.path.isabs(f) else os.path.join(SFX, f + ".mp3"))]
    fl.append(f"[{n}:a]atrim=0:{du:.2f},afade=t=out:st={max(0, du - .15):.2f}:d=0.15,aresample=44100,pan=mono|c0=.5*c0+.5*c1,volume={vol * .5},adelay={int(t * 1000)}|{int(t * 1000)}[x{n}]"); n += 1
ins += ["-i", os.path.join(SFX, "musica.mp3")]; mus = n; ins += ["-f", "lavfi", "-t", str(TOTAL), "-i", "anoisesrc=color=brown:amplitude=0.6:sample_rate=44100"]
fl.append("".join(f"[v{i}]" for i in range(vn)) + f"amix=inputs={vn}:normalize=0:duration=longest,apad,atrim=0:{TOTAL},acompressor=threshold=-20dB:ratio=3:attack=5:release=80,aecho=0.8:0.55:38|75:0.16|0.08,atrim=0:{TOTAL}[voz]")
fl.append("[voz]asplit=2[vo][sc]")
fl.append("".join(f"[x{i}]" for i in range(vn, mus)) + f"amix=inputs={mus - vn}:normalize=0:duration=longest,apad,atrim=0:{TOTAL}[sfx]")
fl.append(f"[{mus}:a]atrim=0:{TOTAL},aresample=44100,pan=mono|c0=.5*c0+.5*c1,volume='if(gt(t,{TOTAL - 9}),0.07+0.06*min(1,(t-{TOTAL - 9})/3),0.07)':eval=frame,afade=t=out:st={TOTAL - 1.5}:d=1.5[m0]")
fl.append("[m0][sc]sidechaincompress=threshold=0.03:ratio=9:attack=20:release=400[m]"); fl.append(f"[{mus + 1}:a]lowpass=f=420,volume=0.011,pan=mono|c0=c0,atrim=0:{TOTAL}[rt]")
fl.append(f"[vo][sfx][m][rt]amix=inputs=4:normalize=0:duration=first,loudnorm=I=-15:TP=-3.5:LRA=9,volume=2.2dB,alimiter=limit=0.7:level=disabled,atrim=0:{TOTAL}[a]")
out = os.path.join(HERE, "tmp_dn3", "audio.m4a")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", ";".join(fl), "-map", "[a]", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", out], check=True)
mudo = os.path.join(HERE, "tmp_dn3", "video_mudo.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(HERE, "tmp_dn3", "list.txt"), "-c", "copy", mudo], check=True)
fin = os.path.join(HERE, "el_numero_en_la_mano.mp4"); tmp = fin + ".tmp.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", out, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy", "-t", str(TOTAL), "-movflags", "+faststart", tmp], check=True)
os.rename(tmp, fin); print("ok", fin)
