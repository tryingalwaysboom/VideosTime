"""Mezcla de «Mateo y el señor Ramón»"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0]]
import render_dn6 as D
SFX = os.path.join(HERE, "..", "descargas", "mateo_sfx"); VOZ = os.path.join(HERE, "voz_dn6"); S, E, WI, WE, TOTAL = D.S, D.E, D.WI, D.WE, D.TOTAL
ev = []
L1, N2, N3, N4, L5, N6, L7, N8, N9, L10, N11 = "L1_hook", "N2_panaderia", "N3_aire", "N4_oreja", "L5_montanitas", "N6_intento", "L7_casa", "N8_ven", "N9_truco", "L10_pan", "N11_share"
def dib(a, b): return ("lapiz", a - .05, max(.4, b - a + .15), .5, True)
ev += [("whoosh", S(L1) - .02, .4, .12), ("brillo", WI(L1, 7) - .05, .6, .18), ("whoosh", S(N2) + .05, .4, .12), ("brillo", WI(N2, 12) - .03, .5, .14)]
ev += [dib(WI(N3, 7), WE(N3, 8)), dib(WI(N3, 11), WE(N3, 12)), dib(WI(N3, 13), WE(N3, 14)), ("brillo", WI(N3, 21) - .05, .6, .16)]
ev += [("brillo", WI(N4, 13) - .03, .7, .22), ("whoosh", WI(N4, 4) - .05, .3, .1)]
ev += [dib(WI(L5, 9), WE(L5, 12)), ("brillo", WE(L5, 12), .8, .2)]
ev += [dib(WI(N6, 3), WE(N6, 8)), ("borrar", WE(N6, 8) + .2, .7, .22), dib(WI(N6, 10), WE(N6, 11)), ("brillo", WE(N6, 11), .8, .22), ("risa", WI(N6, 16) - .05, 1.4, .15)]
ev += [dib(WI(L7, 5), WE(L7, 7)), ("brillo", WI(L7, 8) - .02, .6, .2), ("brillo", WI(L7, 10) - .05, .8, .2)]
ev += [dib(WI(N8, 11), WE(N8, 17)), ("piano", WE(N8, 17) - .05, 1.2, .22)]
ev += [dib(WI(N9, 9), WE(N9, 9)), dib(WI(N9, 10), WE(N9, 12)), dib(WI(N9, 13), WE(N9, 16)), ("brillo", WI(N9, 22) - .05, .6, .18)]
ev += [("brillo", S(L10) + .05, .8, .22), ("brillo", S(N11) + .1, .8, .2)]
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
out = os.path.join(HERE, "tmp_dn6", "audio.m4a")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", ";".join(fl), "-map", "[a]", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", out], check=True)
mudo = os.path.join(HERE, "tmp_dn6", "video_mudo.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(HERE, "tmp_dn6", "list.txt"), "-c", "copy", mudo], check=True)
fin = os.path.join(HERE, "mateo_y_el_senor_ramon.mp4"); tmp = fin + ".tmp.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", out, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy", "-t", str(TOTAL), "-movflags", "+faststart", tmp], check=True)
os.rename(tmp, fin); print("ok", fin)
