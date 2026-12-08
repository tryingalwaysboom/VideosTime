"""Mezcla de «La B y la D»"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0]]
import render_dn8 as D
SFX = os.path.join(HERE, "..", "descargas", "mateo_sfx"); VOZ = os.path.join(HERE, "voz_dn8"); S, E, WI, WE, TOTAL = D.S, D.E, D.WI, D.WE, D.TOTAL
ev = []
L1, N2, L3, N4, L5, N6, L7, N8, L9, N10, N11 = "L1_hook", "N2_problema", "L3_cual", "N4_moneda", "L5_volado", "N6_truco", "L7_palito", "N8_dado", "L9_bote", "N10_bote", "N11_share"
def dib(a, b): return ("lapiz", a - .05, max(.4, b - a + .15), .5, True)
ev += [("whoosh", S(L1) - .02, .4, .12), ("timbre", WI(L1, 5) - .05, .5, .1), ("whoosh", S(N2) + .05, .4, .12)]
ev += [("whoosh", WI(N2, 4) - .05, .3, .1), ("brillo", WI(N2, 11) - .03, .5, .14), ("whoosh", WI(N2, 12) - .05, .3, .1)]
ev += [("whoosh", S(L3) + .02, .3, .1)]
ev += [("whoosh", WI(N4, 6) - .1, .5, .12), ("whoosh", WI(N4, 8) - .1, .4, .1), ("whoosh", WI(N4, 10) - .1, .4, .1), ("whoosh", WI(N4, 12) - .1, .4, .1), ("timbre", WI(N4, 13) - .02, .5, .12)]
ev += [("rugido", S(L5) + .02, .5, .1)]
ev += [("brillo", S(N6) + .1, .8, .2), dib(WI(N6, 10), WE(N6, 15)), dib(WI(N6, 16), WE(N6, 21))]
ev += [("brillo", WI(L7, 7) - .05, .8, .2)]
ev += [dib(WI(N8, 4), WE(N8, 7)), ("brillo", WI(N8, 9) - .03, .7, .2)]
ev += [("brillo", S(L9) + .05, .8, .2), ("risa", S(L9) + .3, 1.0, .1)]
ev += [dib(WI(N10, 5), WE(N10, 8)), ("brillo", WI(N10, 10) - .03, .6, .18)]
ev += [("whoosh", S(N11) + .02, .3, .1), ("piano", WI(N11, 9) - .05, 1.5, .14)]
for t0_, t1_, fn_, k_, lid_ in D.SHOTS:
    if t0_ > D.S(lid_) + .3: ev.append(("whoosh", t0_ - .03, .3, .08))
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
fl.append("".join(f"[v{i}]" for i in range(vn)) + f"amix=inputs={vn}:normalize=0:duration=longest,apad,atrim=0:{TOTAL},acompressor=threshold=-20dB:ratio=3:attack=5:release=80,atrim=0:{TOTAL}[voz]")
fl.append("[voz]asplit=2[vo][sc]")
fl.append("".join(f"[x{i}]" for i in range(vn, mus)) + f"amix=inputs={mus - vn}:normalize=0:duration=longest,apad,atrim=0:{TOTAL}[sfx]")
fl.append(f"[{mus}:a]atrim=0:{TOTAL},aresample=44100,pan=mono|c0=.5*c0+.5*c1,volume='if(gt(t,{TOTAL - 9}),0.07+0.06*min(1,(t-{TOTAL - 9})/3),0.07)':eval=frame,afade=t=out:st={TOTAL - 1.5}:d=1.5[m0]")
fl.append("[m0][sc]sidechaincompress=threshold=0.03:ratio=9:attack=20:release=400[m]"); fl.append(f"[{mus + 1}:a]lowpass=f=420,volume=0.011,pan=mono|c0=c0,atrim=0:{TOTAL}[rt]")
fl.append(f"[vo][sfx][m][rt]amix=inputs=4:normalize=0:duration=first,loudnorm=I=-15:TP=-3.5:LRA=9,volume=2.2dB,alimiter=limit=0.7:level=disabled,atrim=0:{TOTAL}[a]")
out = os.path.join(HERE, "tmp_dn8", "audio.m4a")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", ";".join(fl), "-map", "[a]", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", out], check=True)
mudo = os.path.join(HERE, "tmp_dn8", "video_mudo.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(HERE, "tmp_dn8", "list.txt"), "-c", "copy", mudo], check=True)
fin = os.path.join(HERE, "la_b_y_la_d.mp4"); tmp = fin + ".tmp.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", out, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy", "-t", str(TOTAL), "-movflags", "+faststart", tmp], check=True)
os.rename(tmp, fin); print("ok", fin)
