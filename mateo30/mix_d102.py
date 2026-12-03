"""Mezcla del Día 2 de «La carta de Mateo» (camión, boleto y plumón verde): voces en su sitio, efectos sincronizados con la imagen (siempre por debajo de la voz) y música
de fondo que se aparta sola cuando alguien habla. Une las escenas de tmp_d20/ y saca el vídeo final."""
import os, subprocess, sys
import render_d102 as V
from render_d102 import TL, TOTAL, S, E, WI, SCENES, SUAVES, TMP, HERE
SFX = os.path.join(HERE, "..", "descargas", "mateo_sfx")
def sx(n): return os.path.join(SFX, n + ".mp3")

def gate(nombre, tramos, out):
    expr = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in tramos)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", sx(nombre), "-t", f"{TOTAL:.2f}", "-af",
                    f"aresample=48000,loudnorm=I=-24:TP=-6,aresample=48000,asetpts=N/SR/TB,volume='min(1,{expr})':eval=frame,lowpass=f=9000", "-ac", "1", out], check=True)
    return out

def efectos():
    g = lambda n, tr: gate(n, tr, os.path.join(TMP, n + "_gate.wav")); st = {f.__name__: t for t, f in SCENES}
    # el plumón sobre el papel: solo mientras se dibuja un trazo (la «И» del gancho, la N del objetivo, los dos intentos, los tres pasos guiados y la «NA» de la carta)
    pl = [(0, V.T_REV1 - .1), (st["tres2"] + .3, V.T_SI3 - .25), (st["orden2"] + .2, st["orden2"] + 1.4), (st["intento1_2"] + .3, V.T_SEG7 - .5), (V.T_SEG7 + .2, V.T_COMO7 - .1),
          (V.T_P1 + .7, V.T_P2 - .2), (V.T_P2 + .6, V.E("L09")), (V.S("L10") + .55, V.T_YA10 - .15), (V.T_ESC12 + .2, V.T_TAPA12 - .15)]
    e = [(g("lapiz", pl), 0, -9), (g("corre", [(st["camion2"], st["voltea2"])]), 0, -22),
         (sx("rasgar"), V.T_REV1, -14), (sx("brillo"), st["tres2"] + .1, -12), (sx("brillo"), V.T_EST4 + .1, -10), (sx("risa"), st["corral2"] + .05, -20),
         (sx("teclea"), V.T_SEG7 - .45, -12), (sx("resultado"), V.T_YA10 + .05, -10), (sx("mochila"), V.T_TAPA12 + .05, -12), (sx("brillo"), V.T_Y12 + .1, -10),
         (sx("timbre"), st["senora2"] + .05, -20), (sx("brillo"), V.T_TRES15 + .05, -12), (sx("teclea"), V.T_Q16 + .05, -11), (sx("teclea"), V.T_O16, -11)]
    for t, fn in SCENES[1:]:
        if t not in SUAVES: e.append((sx("whoosh"), t - .05, -16))
    return e

def main(out):
    ins, flt = [], []
    for i, lid in enumerate(TL):
        ins += ["-i", os.path.join(V.R.VOZ, lid + ".wav")]; ms = max(0, int(TL[lid][0] * 1000))
        flt.append(f"[{i}:a]aresample=48000,afade=t=in:d=0.012,adelay={ms}|{ms},apad[a{i}]")
    n = len(TL)
    flt.append("".join(f"[a{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0:duration=longest,atrim=0:{TOTAL:.2f},"
               "acompressor=threshold=-18dB:ratio=3:attack=5:release=120,loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000[voz]")
    vwav = os.path.join(TMP, "voces.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(flt), "-map", "[voz]", "-ar", "48000", "-ac", "1", vwav], check=True)
    mwav = os.path.join(TMP, "musica_duck.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", sx("musica"), "-i", vwav, "-filter_complex",
                    f"[0:a]aresample=48000,atrim=0:{TOTAL:.2f},loudnorm=I=-28:TP=-8,aresample=48000,aformat=channel_layouts=mono[m0];"
                    f"[1:a]apad,atrim=0:{TOTAL:.2f}[key];[m0][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350,volume=0[mus]",
                    "-map", "[mus]", "-ar", "48000", "-ac", "1", mwav], check=True)
    ins, flt = ["-i", vwav, "-i", mwav], [f"[0:a]apad,atrim=0:{TOTAL:.2f}[voz]", f"[1:a]apad,atrim=0:{TOTAL:.2f}[mus]"]
    parts = ["[voz]", "[mus]"]
    for j, (p, t, db) in enumerate(efectos()):
        ins += ["-i", p]; ms = max(0, int(t * 1000))
        norm = "" if p.endswith("_gate.wav") else "loudnorm=I=-25:TP=-6,aresample=48000,"
        flt.append(f"[{j + 2}:a]aresample=48000,{norm}volume={db}dB,adelay={ms}|{ms},apad[s{j}]"); parts.append(f"[s{j}]")
    flt.append("".join(parts) + f"amix=inputs={len(parts)}:normalize=0:duration=longest,alimiter=limit=0.95,apad,atrim=0:{TOTAL:.2f}[mx]")
    fx = "".join(parts[2:]) + f"amix=inputs={len(parts) - 2}:normalize=0:duration=longest,apad,atrim=0:{TOTAL:.2f}[fx]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(flt[2:-1] + [fx]), "-map", "[fx]", "-ac", "1", os.path.join(TMP, "efectos.wav")], check=True)
    wav = os.path.join(TMP, "mezcla.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(flt), "-map", "[mx]", "-ac", "2", wav], check=True)
    lst = os.path.join(TMP, "list.txt")
    with open(lst, "w") as f:
        for i in range(len(SCENES)): f.write(f"file 's{i:02d}.mp4'\n")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-maxrate", "3150k", "-bufsize", "6300k", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "128k", "-t", f"{TOTAL:.2f}", "-movflags", "+faststart", out], check=True)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "carta_mateo_dia2.mp4"))
