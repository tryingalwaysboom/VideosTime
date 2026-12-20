"""Mezcla de la Parte 1 de la niña: voces, colchón de piano que se aparta, silencio total antes del giro y efectos sincronizados."""
import os, subprocess, sys
import render_nina1 as V
from render_nina1 import TL, TOTAL, S, E, WT, SCENES, TMP, HERE, t_, G1, G2, NOTRANS

SFX = os.path.join(HERE, "..", "descargas", "mateo_sfx"); NS = os.path.join(HERE, "..", "descargas", "nina_sfx")
def sx(n): return os.path.join(SFX, n + ".mp3")
def nx(n): return os.path.join(NS, n + ".wav")
SIL0, SIL1 = E("G13") if False else E("G12") + .15, S("G13") - .42      # silencio total (sin música ni efectos)

def efectos():
    e = []
    tp = t_("G01", "Y") - .1
    for k in range(9): e.append((nx("pagina"), tp + .1 + k * .17, -13))
    e += [(sx("reloj"), S("G03") - .1, -16), (nx("glitch"), G1, -8), (nx("tapestop"), G1 + .05, -10),
          (nx("estatica"), G2, -9), (nx("glitch"), G2 + .05, -9), (sx("risa"), t_("G08", "Y") + .1, -11), (sx("rasgar"), S("G08") + .1, -14),
          (nx("golpe"), S("G10"), -8), (nx("latido"), S("G10") + .1, -9), (nx("latido"), t_("G10", "Quieres"), -11), (sx("reloj"), t_("G10", "Quieres") + .1, -12),
          (sx("lapiz"), t_("G05", "Lo") + .1, -12), (sx("lapiz"), t_("G07", "nota") + .1, -12), (sx("lapiz"), S("G12") + .1, -12),
          (nx("zumbido"), SIL0 + .3, -14), (nx("latido"), S("G13") - .8, -9),
          (nx("golpe"), S("G13") - .4, -7), (nx("estatica"), S("G13") - .4, -9), (nx("glitch"), S("G13") - .4, -11),
          (nx("golpe"), S("G14") - .3, -12), (nx("latido"), t_("G09", "bebé") - .1, -12)]
    for i, (t, fn) in enumerate(SCENES[1:], 1):
        if i not in NOTRANS: e.append((sx("whoosh"), t - .05, -12))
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
    vwav = os.path.join(TMP, "voces0.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(flt), "-map", "[voz]", "-ar", "48000", "-ac", "1", vwav], check=True)
    # glitch de audio: la última palabra de la risa se atasca (tartamudeo) mientras la imagen se congela
    g = G2
    st = [f"[0:a]asplit=4[v0][x1][x2][x3]"]
    outs = ["[v0]"]
    for j, d in enumerate((.12, .26, .40), 1):
        ms = int((g + d) * 1000)
        st.append(f"[x{j}]atrim=start={g:.3f}:end={g + .13:.3f},asetpts=PTS-STARTPTS,acrusher=bits=7:mix=.7,volume={.9 - .12 * j},adelay={ms}|{ms},apad[y{j}]"); outs.append(f"[y{j}]")
    st.append("".join(outs) + f"amix=inputs=4:normalize=0:duration=longest,atrim=0:{TOTAL:.2f}[vv]")
    vwav2 = os.path.join(TMP, "voces.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", vwav, "-filter_complex", ";".join(st), "-map", "[vv]", "-ar", "48000", "-ac", "1", vwav2], check=True)
    mwav = os.path.join(TMP, "musica_duck.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", nx("musica"), "-i", vwav2, "-filter_complex",
                    f"[0:a]aresample=48000,atrim=0:{TOTAL:.2f},loudnorm=I=-27:TP=-8,aresample=48000,aformat=channel_layouts=mono,"
                    f"volume=enable='between(t,{SIL0:.2f},{SIL1:.2f})':volume=0,afade=t=out:st={TOTAL - 2.5:.2f}:d=2.5[m0];"
                    f"[1:a]apad,atrim=0:{TOTAL:.2f}[key];[m0][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[mus]",
                    "-map", "[mus]", "-ar", "48000", "-ac", "1", mwav], check=True)
    ins, flt = ["-i", vwav2, "-i", mwav], [f"[0:a]apad,atrim=0:{TOTAL:.2f}[voz]", f"[1:a]apad,atrim=0:{TOTAL:.2f}[mus]"]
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
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "la_nina_que_escribia_P1.mp4"))
