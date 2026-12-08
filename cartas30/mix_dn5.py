"""Mezcla de «Las notas de Teo»"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0]]
import render_dn5 as D
SFX = os.path.join(HERE, "..", "descargas", "mateo_sfx"); VOZ = os.path.join(HERE, "voz_dn5"); S, E, WI, WE, TOTAL = D.S, D.E, D.WI, D.WE, D.TOTAL
ev = []
L1, N2, N3, N4, N5, N6, L7, N8, N9, N10 = "L1_hook", "N2_zapatos", "N3_papel", "N4_madrugada", "N5_papa", "N6_manana", "L7_campeon", "N8_palabra", "N9_truco", "N10_share"
ev += [("whoosh", S(L1) - .02, .4, .12), ("brillo", WI(L1, 0) + .05, .6, .18)]
ev += [("mochila", WI(N2, 12) - .02, .4, .22), ("rasgar", WI(N2, 14) - .02, .45, .2)]
ev += [("whoosh", S(N3) + .05, .4, .12), ("brillo", WI(N3, 8) - .03, .5, .18), ("brillo", WI(N3, 16) - .03, .8, .25)]
ev += [("reloj", WI(N4, 3) - .1, 1.8, .22), ("brillo", S(N4) + .1, .5, .12)]
ev += [("mochila", S(N5) + .1, .5, .22), ("brillo", WI(N5, 21) - .02, .6, .2), ("lapiz", WI(N5, 22) - .05, WE(N5, 28) - WI(N5, 22) + .1, .5, True), ("whoosh", WI(N5, 31) - .05, .35, .12)]
ev += [("corre", WI(N6, 2) - .05, 1.5, .2), ("brillo", WE(N6, 11) - .3, .6, .15)]
ev += [("brillo", S(L7) + .05, .8, .28), ("resultado", WI(L7, 2) - .05, 1.2, .2), ("whoosh", S(L7) + .02, .4, .12)]
ev += [("piano", WI(N8, 10) - .05, 1.2, .22)]
A9 = D.span(N9)[0]
ev += [("brillo", A9 + .4 + i * .8, .5, .18) for i in range(3)] + [("brillo", WI(N9, i) - .03, .5, .2) for i in (12, 15, 19)] + [("piano", WI(N9, 12) - .05, 1.0, .2)]
ev += [("brillo", S(N10) + .1, .8, .22)]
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
fl.append("".join(f"[v{i}]" for i in range(vn)) + f"amix=inputs={vn}:normalize=0:duration=longest,apad,atrim=0:{TOTAL},acompressor=threshold=-20dB:ratio=3:attack=5:release=80,aecho=0.8:0.55:38|75:0.16|0.08,atrim=0:{TOTAL}[voz]")
fl.append("[voz]asplit=2[vo][sc]")
fl.append("".join(f"[x{i}]" for i in range(vn, mus)) + f"amix=inputs={mus - vn}:normalize=0:duration=longest,apad,atrim=0:{TOTAL}[sfx]")
fl.append(f"[{mus}:a]atrim=0:{TOTAL},aresample=44100,pan=mono|c0=.5*c0+.5*c1,volume='if(gt(t,{TOTAL - 9}),0.07+0.06*min(1,(t-{TOTAL - 9})/3),0.07)':eval=frame,afade=t=out:st={TOTAL - 1.5}:d=1.5[m0]")
fl.append("[m0][sc]sidechaincompress=threshold=0.03:ratio=9:attack=20:release=400[m]"); fl.append(f"[{mus + 1}:a]lowpass=f=420,volume=0.011,pan=mono|c0=c0,atrim=0:{TOTAL}[rt]")
fl.append(f"[vo][sfx][m][rt]amix=inputs=4:normalize=0:duration=first,loudnorm=I=-15:TP=-3.5:LRA=9,volume=2.2dB,alimiter=limit=0.7:level=disabled,atrim=0:{TOTAL}[a]")
out = os.path.join(HERE, "tmp_dn5", "audio.m4a")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", ";".join(fl), "-map", "[a]", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", out], check=True)
mudo = os.path.join(HERE, "tmp_dn5", "video_mudo.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(HERE, "tmp_dn5", "list.txt"), "-c", "copy", mudo], check=True)
fin = os.path.join(HERE, "las_notas_de_teo.mp4"); tmp = fin + ".tmp.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", out, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy", "-t", str(TOTAL), "-movflags", "+faststart", tmp], check=True)
os.rename(tmp, fin); print("ok", fin)
