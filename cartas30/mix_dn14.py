"""Mezcla de «El sobre de la abuela» P1"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0]]
import render_dn14 as D
SFX = os.path.join(HERE, "..", "descargas", "mateo_sfx"); VOZ = os.path.join(HERE, "voz_dn14"); S, E, WI, WE, TOTAL = D.S, D.E, D.WI, D.WE, D.TOTAL
SA, SB = -10, -9
ev = []
def dib(a, b): return ("lapiz", a - .05, max(.4, b - a + .15), .5, True)
ev += [("whoosh", S("N1_hook") - .02, .4, .12), ("lapiz", WI("N1_hook", 7) - .05, max(.6, WI("N1_hook", 12) - WI("N1_hook", 7)), .35, True), ("rasgar", WI("N1_hook", 12) - .05, .5, .15)]
ev += [("brillo", WI("M2_pregunta", 8) - .05, .5, .08), ("piano", S("A3_cama") + .3, 4.0, .12)]
ev += [("rasgar", WI("N4_sobre", 8) - .05, .5, .15), ("brillo", WI("N4_sobre", 13) - .05, .5, .1)]
ev += [("brillo", S("A6_noches") + .2, .6, .1), ("mochila", WI("N7_cajon", 15) - .05, .7, .16)]
ev += [("mochila", WI("N8_puntillas", 14) - .05, .6, .12), ("brillo", WI("M9_investigar", 4) - .05, .5, .1)]
ev += [("mochila", WI("N10_tira", 3) - .05, .5, .16), ("mochila", WI("N10_tira", 9) - .05, .5, .16), ("brillo", WI("N10_tira", 11) - .05, .6, .12)]
ev += [("brillo", WI("N11_letra", 6) - .05, .5, .1), ("brillo", WI("M12_comoyo", 3) - .05, .5, .1)]
ev += [("mochila", WI("N13_pasos", 8) - .05, .5, .16), ("mochila", WI("N13_pasos", 10) - .05, .5, .2), ("brillo", S("A14_noabras") + .02, .8, .14)]
for t0_, t1_, fn_, k_, lid_ in D.SHOTS:
    if t0_ > D.S(lid_) + .3: ev.append(("whoosh", t0_ - .03, .3, .06))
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
fl.append(f"[{mus}:a]atrim=0:{TOTAL},aresample=44100,pan=mono|c0=.5*c0+.5*c1,volume='if(between(t,{SA},{SB}),0.07*(1-0.93*min(1,max(0,min((t-{SA})/.4,({SB}-t)/.8)))),if(gt(t,{TOTAL - 9}),0.07+0.06*min(1,(t-{TOTAL - 9})/3),0.07))':eval=frame,afade=t=out:st={TOTAL - 1.5}:d=1.5[m0]")
fl.append("[m0][sc]sidechaincompress=threshold=0.03:ratio=9:attack=20:release=400[m]"); fl.append(f"[{mus + 1}:a]lowpass=f=420,volume=0.011,pan=mono|c0=c0,atrim=0:{TOTAL}[rt]")
fl.append(f"[vo][sfx][m][rt]amix=inputs=4:normalize=0:duration=first,loudnorm=I=-15:TP=-3.5:LRA=9,volume=1.2dB,alimiter=limit=0.62:level=disabled,atrim=0:{TOTAL}[a]")
out = os.path.join(HERE, "tmp_dn14", "audio.m4a")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", ";".join(fl), "-map", "[a]", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", out], check=True)
mudo = os.path.join(HERE, "tmp_dn14", "video_mudo.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(HERE, "tmp_dn14", "list.txt"), "-c", "copy", mudo], check=True)
fin = os.path.join(HERE, "sobre_abuela_p1.mp4"); tmp = fin + ".tmp.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", out, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy", "-t", str(TOTAL), "-movflags", "+faststart", tmp], check=True)
os.rename(tmp, fin); print("ok", fin)
