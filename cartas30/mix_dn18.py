"""Mezcla de «El garabato que casi tiro a la basura»"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0]]
import render_dn18 as D
SFX = os.path.join(HERE, "..", "descargas", "mateo_sfx"); VOZ = os.path.join(HERE, "voz_dn18"); S, E, WI, WE, TOTAL = D.S, D.E, D.WI, D.WE, D.TOTAL
ev = []
def lap(a, b):
    if b - a > .1: ev.append(("lapiz", a, b - a + .1, .5, True))
def rng(fn):
    sh = [(t0, t1) for t0, t1, f, k, lid in D.SHOTS if f is fn]; return sh[0][0], sh[-1][1]
a, b = rng(D.sc_hook_m); lap(a + .05, b - .2)
a, b = rng(D.sc_bola); lap(a, b - .3)
a, b = rng(D.sc_circulos); lap(a + .1, b - .3)
a, b = rng(D.sc_circulo_m); lap(a, b - .4)
a, b = rng(D.sc_lapiz); lap(a + .2, b - .3)
prev = None
for t0_, t1_, fn_, k_, lid_ in D.SHOTS:
    if prev is not None and fn_ is not prev and t0_ > .2: ev.append(("whoosh", t0_ - .03, .35, .14))
    prev = fn_
for i in (9, 11, 13, 16): ev.append(("whoosh", D.WI("N9_caja", i) - .05, .35, .10))
ev += [("brillo", rng(D.sc_m_grande)[0] + .25, 1.2, .35), ("brillo", rng(D.sc_circulo_m)[1] - .9, 1.2, .3), ("brillo", D.WE("N9_caja", 16) - .1, 1.3, .35)]
ev += [("reloj", rng(D.sc_prisa)[0] + .1, 1.0, .25), ("piano", rng(D.sc_tampoco)[0] + .05, 1.0, .22), ("brillo", rng(D.sc_pregunta_f)[0] + .1, 1.4, .3)]
ev += [("reloj", .1, 1.0, .0)] if False else []
for e in ev: print(f"{e[0]:8s} {e[1]:6.2f} dur {e[2]:.2f}")
ins = []; fl = []; n = 0
for lid, *_ in D.LINEAS:
    ins += ["-i", os.path.join(VOZ, lid + ".wav")]; fl.append(f"[{n}:a]adelay={int(S(lid) * 1000)}|{int(S(lid) * 1000)},volume=1.0[v{n}]"); n += 1
vn = n
for e in ev:
    f, t, du, vol = e[:4]; loop = len(e) > 4
    ins += (["-stream_loop", "-1"] if loop else []) + ["-i", os.path.join(SFX, f + ".mp3")]
    fl.append(f"[{n}:a]atrim=0:{du:.2f},afade=t=out:st={max(0, du - .15):.2f}:d=0.15,aresample=44100,pan=mono|c0=.5*c0+.5*c1,volume={vol * .5},adelay={int(t * 1000)}|{int(t * 1000)}[x{n}]"); n += 1
ins += ["-i", os.path.join(SFX, "musica.mp3")]; mus = n; ins += ["-f", "lavfi", "-t", str(TOTAL), "-i", "anoisesrc=color=brown:amplitude=0.6:sample_rate=44100"]
fl.append("".join(f"[v{i}]" for i in range(vn)) + f"amix=inputs={vn}:normalize=0:duration=longest,apad,atrim=0:{TOTAL},acompressor=threshold=-20dB:ratio=3:attack=5:release=80,aecho=0.8:0.55:38|75:0.16|0.08,atrim=0:{TOTAL}[voz]")
fl.append("[voz]asplit=2[vo][sc]")
fl.append("".join(f"[x{i}]" for i in range(vn, mus)) + f"amix=inputs={mus - vn}:normalize=0:duration=longest,apad,atrim=0:{TOTAL}[sfx]")
fl.append(f"[{mus}:a]atrim=0:{TOTAL},aresample=44100,pan=mono|c0=.5*c0+.5*c1,volume='if(gt(t,{TOTAL - 9}),0.07+0.06*min(1,(t-{TOTAL - 9})/3),0.07)':eval=frame,afade=t=out:st={TOTAL - 1.5}:d=1.5[m0]")
fl.append("[m0][sc]sidechaincompress=threshold=0.03:ratio=9:attack=20:release=400[m]"); fl.append(f"[{mus + 1}:a]lowpass=f=420,volume=0.011,pan=mono|c0=c0,atrim=0:{TOTAL}[rt]")
fl.append(f"[vo][sfx][m][rt]amix=inputs=4:normalize=0:duration=first,loudnorm=I=-15:TP=-3.5:LRA=9,volume=2.2dB,alimiter=limit=0.7:level=disabled,atrim=0:{TOTAL}[a]")
out = os.path.join(HERE, "tmp_dn18", "audio.m4a")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", ";".join(fl), "-map", "[a]", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", out], check=True)
mudo = os.path.join(HERE, "tmp_dn18", "video_mudo.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(HERE, "tmp_dn18", "list.txt"), "-c", "copy", mudo], check=True)
fin = os.path.join(HERE, "garabato_que_casi_tiro.mp4"); tmp = fin + ".tmp.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", out, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy", "-t", str(TOTAL), "-movflags", "+faststart", tmp], check=True)
os.rename(tmp, fin); print("ok", fin)
