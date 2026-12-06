"""Mezcla del Día 1: voces + SFX sincronizados (siempre por debajo de la voz) + música con ducking → escuelita_dia1.mp4"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0]]
import render_d1 as D
SFX = os.path.join(HERE, "..", "descargas", "mateo_sfx"); VOZ = os.path.join(HERE, "voz_d1"); S, E, WI, WE, TOTAL = D.S, D.E, D.WI, D.WE, D.TOTAL
ev = []
a, b = WI("N4_gis", 1), WE("N4_gis", 4); ev.append(("lapiz", a, b - a, .55, True))                     # gis rayando la pizarra
ev.append(("whoosh", WI("N4_gis", 9) - .05, .7, .35))                                                 # las letras se paran
ev.append(("whoosh", WI("N5_chispa", 13), .5, .22))                                                    # la pluma cae
ev.append(("rasgar", D.S("N6_papel") + .35, .5, .22))                                                  # papel doblado
ev.append(("whoosh", WI("N6_papel", 10) - .3, .5, .3))                                                 # la mano lo tapa
for ch in "BETO": ev.append(("teclea", D.PIN_T[ch] - .02, .16, .55))                                    # clic de pinza por letra
ev.append(("brillo", WI("B4_colgado", 1) - .05, .8, .4))
sc = [s for s in D.SHOTS if s[2].__name__ == "sh_corre"][0]; ev.append(("corre", sc[0] + .1, min(2.4, sc[1] - sc[0]), .4))
dl = [s for s in D.SHOTS if s[2].__name__ == "sh_dilema"][0]; ev.append(("whoosh", dl[0] - .03, 1.0, .4))
ev += [("brillo", WI("N9_dilema", 16) - .05, .8, .4), ("brillo", WI("N9_dilema", 18) - .05, .8, .4)]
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
fin = os.path.join(HERE, "escuelita_dia1.mp4"); tmp = fin + ".tmp.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(HERE, "tmp_d1", "video_mudo.mp4"), "-i", out, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy", "-t", str(TOTAL), "-movflags", "+faststart", tmp], check=True)
os.rename(tmp, fin); print("ok", fin)
