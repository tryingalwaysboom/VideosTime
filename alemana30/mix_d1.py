"""Mezcla del Día 1 (DE): voces + SFX sincronizados (siempre por debajo de la voz) + música con ducking → alemana_tag1.mp4"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0]]
import render_d1 as D
SFX = os.path.join(HERE, "..", "descargas", "mateo_sfx"); VOZ = os.path.join(HERE, "voz_d1"); S, E, WI, TOTAL = D.S, D.E, D.WI, D.TOTAL
ev = [("whoosh", max(0, S("F1_gib_her") - .05), .9, .5)]
for lid, off_a, off_b in (("N3_erster", .2, .4), ("L4_p_wie_pony", .1, .4)):   # lápiz solo mientras se escribe (una vez por línea)
    a, b = S(lid) + off_a, E(lid) - off_b
    if b - a > .4: ev.append(("lapiz", a, b - a, .6, True))
cr = [s for s in D.SHOTS if s[2].__qualname__ == "sh_crumple"][0]; ev.append(("rasgar", cr[0] + .12, 1.3, .6))
ev.append(("brillo", WI("N2_zwanzigster", 3) - .05, .8, .45))
ev.append(("timbre", S("M2_christkind") - .02, 1.6, .35))
sp = [s for s in D.SHOTS if s[4] == "N9_kommentiere"][0]; ev.append(("whoosh", sp[0] - .03, 1.0, .5))
ev += [("brillo", WI("N9_kommentiere", 1) - .05, .8, .45), ("brillo", WI("N9_kommentiere", 3) - .05, .8, .45)]
for e in ev: print(f"{e[0]:8s} {e[1]:6.2f} dur {e[2]:.2f}")
ins = []; fl = []; n = 0
for lid, *_ in D.LINEAS:
    ins += ["-i", os.path.join(VOZ, lid + ".wav")]; fl.append(f"[{n}:a]adelay={int(S(lid) * 1000)}|{int(S(lid) * 1000)},volume=1.0[v{n}]"); n += 1
vn = n
for e in ev:
    f, t, du, vol = e[:4]; loop = len(e) > 4
    ins += (["-stream_loop", "-1"] if loop else []) + ["-i", os.path.join(SFX, f + ".mp3")]
    fl.append(f"[{n}:a]atrim=0:{du:.2f},afade=t=out:st={max(0, du - .15):.2f}:d=0.15,aresample=44100,pan=mono|c0=.5*c0+.5*c1,volume={vol * .5},adelay={int(t * 1000)}|{int(t * 1000)}[x{n}]"); n += 1
ins += ["-i", os.path.join(SFX, "musica.mp3")]; mus = n
fl.append("".join(f"[v{i}]" for i in range(vn)) + f"amix=inputs={vn}:normalize=0:duration=longest,apad,atrim=0:{TOTAL},acompressor=threshold=-20dB:ratio=3:attack=5:release=80[voz]")
fl.append("[voz]asplit=2[vo][sc]")
fl.append("".join(f"[x{i}]" for i in range(vn, mus)) + f"amix=inputs={mus - vn}:normalize=0:duration=longest,apad,atrim=0:{TOTAL}[sfx]")
fl.append(f"[{mus}:a]atrim=0:{TOTAL},aresample=44100,pan=mono|c0=.5*c0+.5*c1,volume=.2,afade=t=out:st={TOTAL - 1.5}:d=1.5[m0]")
fl.append("[m0][sc]sidechaincompress=threshold=0.03:ratio=9:attack=20:release=400[m]")
fl.append(f"[vo][sfx][m]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-15:TP=-1.5:LRA=9,atrim=0:{TOTAL}[a]")
out = os.path.join(HERE, "tmp_d1", "audio.m4a")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", ";".join(fl), "-map", "[a]", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", out], check=True)
fin = os.path.join(HERE, "alemana_tag1.mp4"); tmp = fin + ".tmp.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(HERE, "tmp_d1", "video_mudo.mp4"), "-i", out, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy", "-t", str(TOTAL), "-movflags", "+faststart", tmp], check=True)
os.rename(tmp, fin); print("ok", fin)
