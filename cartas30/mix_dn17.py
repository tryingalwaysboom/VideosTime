"""Mezcla de «Mateo oyó a Papá Noel»"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0]]
import render_dn17 as D
SFX = os.path.join(HERE, "..", "descargas", "mateo_sfx"); VOZ = os.path.join(HERE, "voz_dn17"); S, E, WI, WE, TOTAL = D.S, D.E, D.WI, D.WE, D.TOTAL
ev = []
def lap(a, b):
    if b - a > .1: ev.append(("lapiz", a, b - a + .1, .5, True))
lap(WI("K5_d", 7) - .05, WE("K5_d", 10)); lap(WI("K5_d", 13) - .05, WE("K5_d", 16) - .1)
for t0_, t1_, fn_, k_, lid_ in D.SHOTS:
    if fn_ is D.sc_escribe: lap(t0_ + .1, t1_)
    if fn_ is D.sc_escribe_macro: lap(t0_, t1_)
lap(WI("K11_panza", 2) - .25, WE("K11_panza", 2)); lap(WI("K11_panza", 6) - .25, WE("K11_panza", 6))
ev.append(("lapiz", WI("N8_guantes", 0) + .6, 2.4, .3, True)) if False else None
prev = None
for t0_, t1_, fn_, k_, lid_ in D.SHOTS:
    if prev is not None and fn_ is not prev and t0_ > .2: ev.append(("whoosh", t0_ - .03, .35, .14))
    prev = fn_
_idea = next(t0 for t0, t1, fn, k, lid in D.SHOTS if fn is D.sc_idea)
ev += [("brillo", _idea + .15, 1.2, .4), ("brillo", WE("K5_d", 16) - .15, 1.2, .35), ("brillo", WE("K11_panza", 6) - .05, 1.3, .4)]
_fin = next(t0 for t0, t1, fn, k, lid in D.SHOTS if fn is D.sc_cierre_final)
ev += [("brillo", _fin + .15, 1.4, .4), ("piano", WI("N12_cierre", 13) - .05, 1.0, .22)]
ev += [("reloj", .1, 1.0, .35), ("timbre", WI("K1_galletas", 0) + 1.5, 1.2, .12), ("risa", WI("K7_escuela", 0) + .05, 1.0, .05)] if False else [("reloj", .1, 1.0, .3)]
_cama = next(t0 for t0, t1, fn, k, lid in D.SHOTS if fn is D.sc_cama)
ev += [("camara", _cama + .0, .8, .0)] if False else []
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
out = os.path.join(HERE, "tmp_dn17", "audio.m4a")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", ";".join(fl), "-map", "[a]", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", out], check=True)
mudo = os.path.join(HERE, "tmp_dn17", "video_mudo.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(HERE, "tmp_dn17", "list.txt"), "-c", "copy", mudo], check=True)
fin = os.path.join(HERE, "mateo_oyo_a_papa_noel.mp4"); tmp = fin + ".tmp.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", out, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy", "-t", str(TOTAL), "-movflags", "+faststart", tmp], check=True)
os.rename(tmp, fin); print("ok", fin)
