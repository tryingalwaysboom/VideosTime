"""Mezcla de «El pato con tres alitas»"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0]]
import render_dn11 as D
SFX = os.path.join(HERE, "..", "descargas", "mateo_sfx"); VOZ = os.path.join(HERE, "voz_dn11"); S, E, WI, WE, TOTAL = D.S, D.E, D.WI, D.WE, D.TOTAL
SA, SB = -10, -9
ev = []
def dib(a, b): return ("lapiz", a - .05, max(.4, b - a + .15), .5, True)
ev += [("whoosh", S("K1_pato") - .02, .4, .12), ("brillo", WI("K1_pato", 5) - .05, .5, .12), ("risa", WI("K2_alitas", 13) - .05, .8, .06)]
ev += [("borrar", WI("K3_pulpo", 0) - .05, 1.6, .35), ("brillo", WI("K3_pulpo", 9) - .05, .5, .12)]
ev += [("brillo", WI("K4_secreto", 5) - .05, .6, .12), dib(WI("K5_palito", 0), WE("K5_palito", 2)), dib(WI("K5_palito", 7), WE("K5_palito", 8))]
ev += [dib(WI("K6_pancitas", 1), WE("K6_pancitas", 2)), dib(WI("K6_pancitas", 5), WE("K6_pancitas", 7)), ("timbre", WI("K6_pancitas", 3) - .02, .4, .1), ("timbre", WI("K6_pancitas", 8) - .02, .4, .1)]
ev += [("brillo", S("K7_truco") + .05, .6, .12), ("risa", S("K8_mira") + .9, .8, .06), ("brillo", WI("K8_mira", 7) - .05, .7, .16), ("resultado", WI("K8_mira", 7) - .05, 1.2, .12)]
ev += [crayola_ev for crayola_ev in [("crayola", WI("K9_amigo", 6) - .05, WE("K9_amigo", 10) - WI("K9_amigo", 6), .35, True)]]
ev += [("piano", S("K9_amigo") - .05, 2.5, .12), ("brillo", WI("K9_amigo", 13) - .05, .6, .12)]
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
out = os.path.join(HERE, "tmp_dn11", "audio.m4a")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", ";".join(fl), "-map", "[a]", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", out], check=True)
mudo = os.path.join(HERE, "tmp_dn11", "video_mudo.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(HERE, "tmp_dn11", "list.txt"), "-c", "copy", mudo], check=True)
fin = os.path.join(HERE, "pato.mp4"); tmp = fin + ".tmp.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", out, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy", "-t", str(TOTAL), "-movflags", "+faststart", tmp], check=True)
os.rename(tmp, fin); print("ok", fin)
