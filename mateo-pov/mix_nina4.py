"""Mezcla de la Parte 4 de la niña: voces, caja de música que se aparta, corte total en el «cuelgue» y efectos sincronizados."""
import os, subprocess, sys
import render_nina4 as V
from render_nina4 import TL, TOTAL, S, E, SCENES, TMP, HERE, t_, NOTRANS, FLIP, SCR, GRAY, MIC

SFX = os.path.join(HERE, "..", "descargas", "mateo_sfx"); NS = os.path.join(HERE, "..", "descargas", "nina_sfx"); N2 = os.path.join(HERE, "..", "descargas", "nina2_sfx"); N3 = os.path.join(HERE, "..", "descargas", "nina3_sfx"); N4 = os.path.join(HERE, "..", "descargas", "nina4_sfx")
def sx(n): return os.path.join(SFX, n + ".mp3")
def nx(n): return os.path.join(NS, n + ".wav")
def n2(n): return os.path.join(N2, n + ".wav")
def n3(n): return os.path.join(N3, n + ".wav")
def n4(n): return os.path.join(N4, n + ".wav")

def efectos():
    e = [(n4("spray"), .0, -12), (n2("impacto"), .05, -11), (n3("sello"), t_("G01", "mañana") - .2, -10),
         (n2("puerta"), t_("G01", "puerta") - .1, -12), (nx("golpe"), FLIP, -10), (nx("glitch"), FLIP, -11),
         (n3("rotulador"), t_("G02", "mismo"), -14), (nx("latido"), S("G03"), -13),
         (n4("aviso"), S("G04") + .1, -14), (n4("aviso"), S("G04") + .45, -15), (n4("aviso"), S("G04") + .8, -15), (nx("golpe"), S("G04") + 1.3, -12),
         (nx("glitch"), MIC, -12), (nx("estatica"), t_("G04", "panadería") - .1, -16), (nx("latido"), t_("G04", "panadería"), -12),
         (sx("teclea"), S("G05") + .6, -16), (n4("sobre"), S("G06") + .3, -11), (n4("sobre"), t_("G06", "buzón") - .1, -13),
         (n2("arruga"), S("G07"), -12), (nx("glitch"), SCR, -10), (nx("tapestop"), SCR + .1, -13),
         (sx("brillo"), t_("G09", "estrella") - .1, -12), (n3("sello"), t_("G09", "Las") + .1, -10),
         (sx("lapiz"), t_("G10", "escribe"), -13), (sx("lapiz"), t_("G10", "escribe") + 1.2, -13),
         (nx("golpe"), GRAY, -10), (nx("latido"), GRAY + .2, -11), (nx("golpe"), S("G13") - .3, -12)]
    for i, (t, fn) in enumerate(SCENES[1:], 1):
        if i not in NOTRANS: e.append((sx("whoosh"), t - .05, -13))
    return e

def main(out):
    ins, flt = [], []
    for i, lid in enumerate(TL):
        ins += ["-i", os.path.join(V.R.VOZ, lid + ".wav")]
        ms = int(TL[lid][0] * 1000)
        flt.append(f"[{i}:a]aresample=48000,afade=t=in:d=0.015,adelay={ms}|{ms},apad[a{i}]")
    n = len(TL)
    flt.append("".join(f"[a{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0:duration=longest,atrim=0:{TOTAL:.2f},"
               "acompressor=threshold=-18dB:ratio=3:attack=5:release=120,loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000[voz]")
    vwav = os.path.join(TMP, "voces.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(flt), "-map", "[voz]", "-ar", "48000", "-ac", "1", vwav], check=True)
    mwav = os.path.join(TMP, "musica_duck.wav"); c0, c1 = S("G07") + .9, S("G08") - .2
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", n4("musica"), "-i", vwav, "-i", n2("lluvia"), "-filter_complex",
                    f"[0:a]aresample=48000,atrim=0:{TOTAL:.2f},loudnorm=I=-27:TP=-8,aresample=48000,aformat=channel_layouts=mono,"
                    f"afade=t=out:st={TOTAL - .06:.2f}:d=0.06[m0];"
                    f"[1:a]apad,atrim=0:{TOTAL:.2f}[key];[m0][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[mus];"
                    f"[2:a]aresample=48000,aformat=channel_layouts=mono,loudnorm=I=-34:TP=-9,aresample=48000,atrim=0:{c1 - c0:.2f},afade=t=in:d=0.4,afade=t=out:st={c1 - c0 - .6:.2f}:d=0.6,adelay={int(c0 * 1000)},apad,atrim=0:{TOTAL:.2f},volume=0[ll];"
                    "[mus][ll]amix=inputs=2:normalize=0[mm]",
                    "-map", "[mm]", "-ar", "48000", "-ac", "1", mwav], check=True)
    ins, flt = ["-i", vwav, "-i", mwav], [f"[0:a]apad,atrim=0:{TOTAL:.2f}[voz]", f"[1:a]apad,atrim=0:{TOTAL:.2f}[mus]"]
    k = 2; parts = ["[voz]", "[mus]"]
    for j, (p, t, db) in enumerate(efectos()):
        ins += ["-i", p]; ms = max(0, int(t * 1000))
        flt.append(f"[{k}:a]aresample=48000,loudnorm=I=-25:TP=-6,aresample=48000,volume={db}dB,adelay={ms}|{ms},apad[s{j}]")
        parts.append(f"[s{j}]"); k += 1
    flt.append("".join(parts) + f"amix=inputs={len(parts)}:normalize=0:duration=longest,alimiter=limit=0.95,apad,atrim=0:{TOTAL:.2f}[mx]")
    wav = os.path.join(TMP, "mezcla.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(flt), "-map", "[mx]", "-ac", "2", wav], check=True)
    lst = os.path.join(TMP, "list.txt")
    with open(lst, "w") as f:
        for i in range(len(SCENES)): f.write(f"file 's{i:02d}.mp4'\n")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", f"{TOTAL}", "-movflags", "+faststart", out], check=True)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "la_nina_que_escribia_P4.mp4"))
