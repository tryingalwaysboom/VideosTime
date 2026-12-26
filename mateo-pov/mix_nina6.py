"""Mezcla de la Parte 6 de la niña: voces rápidas, pulso de suspense que se aparta bajo la voz y efectos sincronizados con lo que pasa en pantalla."""
import os, subprocess, sys
import render_nina6 as V
from render_nina6 import TL, TOTAL, S, E, SCENES, TMP, HERE, t_, NOTRANS, SHOUT, TEAR, NOSIG, MIC

SFX = os.path.join(HERE, "..", "descargas", "mateo_sfx"); NS = os.path.join(HERE, "..", "descargas", "nina_sfx"); N2 = os.path.join(HERE, "..", "descargas", "nina2_sfx"); N3 = os.path.join(HERE, "..", "descargas", "nina3_sfx"); N6 = os.path.join(HERE, "..", "descargas", "nina6_sfx")
def sx(n): return os.path.join(SFX, n + ".mp3")
def nx(n): return os.path.join(NS, n + ".wav")
def n2(n): return os.path.join(N2, n + ".wav")
def n3(n): return os.path.join(N3, n + ".wav")
def n6(n): return os.path.join(N6, n + ".wav")

def efectos():
    e = [(nx("zumbido"), .0, -18), (n2("impacto"), t_("G01", "Hoy") - .05, -11), (nx("latido"), t_("G01", "defender") - .1, -12),
         (sx("teclea"), S("G02") + .2, -16), (sx("teclea"), S("G02") + 1.0, -16), (n6("notis"), S("G03") - .05, -15),
         (n6("patio"), t_("G03", "mañana") - .1, -20), (n3("sello"), S("G04") + .3, -11),
         (n6("patio"), t_("G04", "hija") - .1, -22), (nx("golpe"), TEAR, -10), (nx("glitch"), TEAR + .02, -12),
         (nx("glitch"), MIC, -14), (sx("teclea"), S("G06") + .3, -17),
         (n2("pasos"), t_("G07", "Cruza") - .05, -14), (nx("latido"), t_("G07", "delante") - .1, -11),
         (nx("golpe"), SHOUT, -8), (nx("glitch"), SHOUT + .02, -12), (sx("brillo"), S("G09") + .2, -16),
         (sx("teclea"), S("G10") + .3, -17), (nx("latido"), S("G11"), -15),
         (n6("tono"), t_("G13", "madre") - .1, -18), (nx("estatica"), NOSIG, -12), (nx("glitch"), NOSIG + .02, -13),
         (nx("golpe"), S("G15") - .25, -12)]
    for i, (t, fn) in enumerate(SCENES[1:], 1):
        if i not in NOTRANS: e.append((sx("whoosh"), t - .05, -14))
    return e

def main(out):
    G08E = E("G08") + .4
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
    mwav = os.path.join(TMP, "musica_duck.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", n6("musica"), "-i", vwav, "-filter_complex",
                    f"[0:a]aresample=48000,atrim=0:{TOTAL:.2f},loudnorm=I=-27:TP=-8,aresample=48000,aformat=channel_layouts=mono,"
                    f"volume='if(between(t,{SHOUT - .05:.2f},{G08E:.2f}),0,1)':eval=frame,afade=t=out:st={TOTAL - .06:.2f}:d=0.06[m0];"
                    f"[1:a]apad,atrim=0:{TOTAL:.2f}[key];[m0][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[mm]",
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
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "la_nina_que_escribia_P6.mp4"))
