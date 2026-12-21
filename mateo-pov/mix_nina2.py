"""Mezcla de la Parte 2 de la niña: voces, caja de música que se aparta, corte total en el «cuelgue» y efectos sincronizados."""
import os, subprocess, sys
import render_nina2 as V
from render_nina2 import TL, TOTAL, S, E, SCENES, TMP, HERE, t_, NOTRANS, LAG0, LAG1, INV, ROLL, HIJ, MIC

SFX = os.path.join(HERE, "..", "descargas", "mateo_sfx"); NS = os.path.join(HERE, "..", "descargas", "nina_sfx"); N2 = os.path.join(HERE, "..", "descargas", "nina2_sfx")
def sx(n): return os.path.join(SFX, n + ".mp3")
def nx(n): return os.path.join(NS, n + ".wav")
def n2(n): return os.path.join(N2, n + ".wav")

def efectos():
    e = [(n2("puerta"), .05, -12), (n2("arruga"), .3, -12), (n2("arruga"), .55, -14),
         (nx("glitch"), MIC, -13),
         (nx("pagina"), t_("G01", "veinte") - .05, -14), (nx("pagina"), t_("G01", "veinte") + .3, -15),
         (nx("golpe"), INV, -8), (nx("glitch"), INV, -10), (sx("lapiz"), t_("G02", "Escrito"), -13),
         (sx("resultado"), S("G04") + .5, -14), (n2("pasos"), t_("G04", "fuiste"), -15), (n2("arruga"), t_("G04", "notas"), -12),
         (n2("puerta"), S("G07") - .05, -10), (n2("pasos"), S("G07") + .05, -12), (sx("risa"), t_("G07", "misma"), -16),
         (n2("lag"), LAG0, -12),
         (n2("impacto"), S("G09") - .05, -9), (nx("estatica"), ROLL, -9), (nx("golpe"), ROLL, -8), (nx("latido"), ROLL + .4, -10),
         (nx("glitch"), HIJ, -10), (nx("tapestop"), HIJ + .2, -12),
         (sx("lapiz"), t_("G11", "Escribe"), -13), (nx("latido"), t_("G12", "odiar"), -12),
         (nx("golpe"), t_("G13", "prueba") - .05, -9), (nx("golpe"), S("G14") - .3, -12)]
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
    mwav = os.path.join(TMP, "musica_duck.wav"); c0, c1 = S("G11") - .15, S("G14") - .3
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", n2("musica"), "-i", vwav, "-i", n2("lluvia"), "-filter_complex",
                    f"[0:a]aresample=48000,atrim=0:{TOTAL:.2f},loudnorm=I=-27:TP=-8,aresample=48000,aformat=channel_layouts=mono,"
                    f"volume=enable='between(t,{LAG0:.2f},{LAG1 + .1:.2f})':volume=0,afade=t=out:st={TOTAL - 3.0:.2f}:d=3.0[m0];"
                    f"[1:a]apad,atrim=0:{TOTAL:.2f}[key];[m0][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[mus];"
                    f"[2:a]aresample=48000,aformat=channel_layouts=mono,loudnorm=I=-34:TP=-9,aresample=48000,atrim=0:{c1 - c0:.2f},afade=t=in:d=0.4,afade=t=out:st={c1 - c0 - .6:.2f}:d=0.6,adelay={int(c0 * 1000)},apad,atrim=0:{TOTAL:.2f}[ll];"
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
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "la_nina_que_escribia_P2.mp4"))
