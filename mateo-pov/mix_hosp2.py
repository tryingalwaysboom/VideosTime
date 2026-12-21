"""Mezcla de «La lista del hospital» P2: voces, piano que se aparta, monitor del hospital y efectos sincronizados."""
import os, subprocess, sys
import render_hosp2 as V
from render_hosp2 import TL, TOTAL, S, E, WT, SCENES, SUAVES, TMP, HERE, t_

SFX = os.path.join(HERE, "..", "descargas", "mateo_sfx"); NS = os.path.join(HERE, "..", "descargas", "nina_sfx"); HS = os.path.join(HERE, "..", "descargas", "hosp_sfx")
def sx(n): return os.path.join(SFX, n + ".mp3")
def nx(n): return os.path.join(NS, n + ".wav")
BEEP = os.path.join(HS, "beep.wav")

ALARMA = os.path.join(HS, "alarma.wav")
def efectos():
    e = []
    for a, b in ((S("F01") + 2.0, S("F02") - .2), (S("F12") - .2, V.tPitar16 - .5)):   # monitor tranquilo
        t = a + .2
        while t < b: e.append((BEEP, t, -26)); t += 1 / 1.2
    t = V.tPitar16 - .45
    while t < S("F18") - .3: e.append((ALARMA, t, -22 if t < S("F17") else -26)); t += .5
    for t0 in (V.tV4, V.tI4, V.tV4b, V.tE4): e.append((sx("lapiz"), t0 - .3, -16))
    for a in (S("F06") + .2, S("F08") + .05, V.tPal8 - .5, V.tPal8 + .2, V.tE8 - .05): e.append((sx("crayola"), a, -13))
    e += [(sx("rasgar"), V.tNo7 - .2, -14), (nx("pagina"), S("F10") + .3, -20), (nx("pagina"), S("F10") + 1.3, -20), (nx("pagina"), S("F10") + 2.3, -20),
          (sx("reloj"), S("F10") + .1, -26), (sx("brillo"), V.tPerf10 - .1, -12), (sx("brillo"), V.tCray2 - .1, -16),
          (sx("corre"), S("F11") + .1, -22), (nx("latido"), S("F13") - .2, -12), (sx("piano"), V.tVive13, -14),
          (sx("brillo"), V.tMueve14 - .1, -11), (sx("brillo"), V.tEsc15 - .3, -14),
          (sx("corre"), V.tEntran16 - .2, -14), (nx("golpe"), V.tPitar16 - .45, -14), (nx("latido"), S("F17"), -10),
          (nx("latido"), V.tCor18 - .3, -12),
          (sx("brillo"), V.tOpA, -9), (sx("brillo"), V.tOpB, -9)]
    for t, fn in SCENES[1:]:
        if t not in SUAVES: e.append((sx("whoosh"), t - .05, -12))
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
    mwav = os.path.join(TMP, "musica_duck.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", nx("musica"), "-i", vwav, "-filter_complex",
                    f"[0:a]aresample=48000,aloop=loop=-1:size=2e9,atrim=0:{TOTAL:.2f},loudnorm=I=-28:TP=-8,aresample=48000,aformat=channel_layouts=mono[m0];"
                    f"[1:a]apad,atrim=0:{TOTAL:.2f}[key];[m0][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[mus]",
                    "-map", "[mus]", "-ar", "48000", "-ac", "1", mwav], check=True)
    ins, flt = ["-i", vwav, "-i", mwav], [f"[0:a]apad,atrim=0:{TOTAL:.2f}[voz]", f"[1:a]apad,atrim=0:{TOTAL:.2f}[mus]"]
    k = 2; parts = ["[voz]", "[mus]"]
    for j, (p, t, db) in enumerate(efectos()):
        ins += ["-i", p]; ms = max(0, int(t * 1000))
        norm = "" if p in (BEEP, ALARMA) else "loudnorm=I=-25:TP=-6,aresample=48000,"
        flt.append(f"[{k}:a]aresample=48000,{norm}volume={db}dB,adelay={ms}|{ms},apad[s{j}]")
        parts.append(f"[s{j}]"); k += 1
    flt.append("".join(parts) + f"amix=inputs={len(parts)}:normalize=0:duration=longest,alimiter=limit=0.95,apad,atrim=0:{TOTAL:.2f}[mx]")
    wav = os.path.join(TMP, "mezcla.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(flt), "-map", "[mx]", "-ac", "2", wav], check=True)
    lst = os.path.join(TMP, "list.txt")
    with open(lst, "w") as f:
        for i in range(len(SCENES)): f.write(f"file 's{i:02d}.mp4'\n")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", f"{TOTAL}", "-movflags", "+faststart", out], check=True)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "La_lista_del_hospital_P2.mp4"))
