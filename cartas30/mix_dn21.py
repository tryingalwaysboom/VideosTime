"""Mezcla de «La palabra que no cabía»"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0]]
import render_dn21 as D
SFX = os.path.join(HERE, "..", "descargas", "mateo_sfx"); VOZ = os.path.join(HERE, "voz_dn21"); TMP = os.path.join(HERE, "tmp_dn21"); S, TOTAL = D.S, D.TOTAL
def nm(fn): return getattr(fn, "__name__", None) or fn.func.__name__
def shots(name, **kw):
    r = []
    for a, b, fn, lid in D.SHOTS:
        if nm(fn) == name and all(getattr(fn, "keywords", {}).get(k) == v for k, v in kw.items()): r.append((a, b))
    return r
ev = []
def fnn(fn): return nm(fn)
for a, b, fn, lid in D.SHOTS:
    n = nm(fn)
    if n in ("sc_card_write",): ev.append(("lapiz", a + .3, 1.9, .5, True))
    if n == "sc_card_squish": ev.append(("lapiz", a + .1, .8, .45, True))
    if n == "sc_big_letters": ev.append(("lapiz", a + .3, 1.6, .5, True))
    if n == "sc_redpen": ev.append(("lapiz", a + .3, .8, .45, True))
    if n == "sc_comma": ev.append(("borrar", a + .5, .7, .35, True))
    if n == "sc_dashes": ev.append(("lapiz", a + .15, 1.4, .5, True))
    if n == "sc_cupo": ev.append(("lapiz", a + .1, 1.2, .5, True))
    if n in ("sc_sprout", "sc_gma_hug", "sc_frame", "sc_share"): ev.append(("brillo", a + .4, 1.2, .28))
    if n == "sc_bulb": ev.append(("brillo", a + .2, 1.0, .28))
    if n == "sc_heart_card": ev.append(("piano", a, 3.0, .22))
    if n == "sc_gma_say": ev.append(("piano", a, 3.5, .22))
prev = None
for a, b, fn, lid in D.SHOTS:
    if prev is not None and a > .2: ev.append(("whoosh", a - .03, .35, .14))
    prev = fn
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
out = os.path.join(TMP, "audio.m4a")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", ";".join(fl), "-map", "[a]", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", out], check=True)
lst = os.path.join(TMP, "list.txt"); open(lst, "w").write("file 'part0.mp4'\nfile 'part1.mp4'\n"); mudo = os.path.join(TMP, "video_mudo.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", mudo], check=True)
fin = os.path.join(HERE, "la_palabra_que_no_cabia.mp4"); tmp = fin + ".tmp.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", out, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy", "-t", str(TOTAL), "-movflags", "+faststart", tmp], check=True)
os.rename(tmp, fin); print("ok", fin)
