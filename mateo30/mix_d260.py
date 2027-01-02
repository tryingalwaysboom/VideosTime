"""Mezcla del Día 3 (208, la abuela). Antes: mezcla del Día 2 (cuenta nueva) — antes: Día 3 de «La carta de Mateo» (piso de la sala, nacimiento, crayón dorado): voces en su sitio, efectos sincronizados con la imagen (siempre por debajo de la voz) y música
de fondo que se aparta sola cuando alguien habla. Une las escenas de tmp_d20/ y saca el vídeo final."""
import os, subprocess, sys
import render_d260 as V
from render_d260 import TL, TOTAL, S, E, WI, SCENES, SUAVES, TMP, HERE
SFX = os.path.join(HERE, "..", "descargas", "mateo_sfx")
def sx(n): return os.path.join(SFX, n + ".mp3")

def gate(nombre, tramos, out, src=None, I=-24):
    expr = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in tramos)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", src or sx(nombre), "-t", f"{TOTAL:.2f}", "-af",
                    f"aresample=48000,loudnorm=I={I}:TP=-6,aresample=48000,asetpts=N/SR/TB,volume='min(1,{expr})':eval=frame,lowpass=f=9000", "-ac", "1", out], check=True)
    return out

def efectos():
    st = {f.__name__: t for t, f in SCENES}
    pum = os.path.join(TMP, "pum.wav")
    e = [(pum, V.T_COMO1 + .1, -20), (pum, st["mira1"] + .1, -21), (sx("whoosh"), st["ponle2"] + .1, -19), (pum, st["igualita2"] + .5, -20), (sx("brillo"), st["plumon3"] + .5, -19),
         (sx("brillo"), st["solo3"] + .3, -20), (pum, st["secreto3"] + .2, -20), (sx("whoosh"), V.T_LIS4 - .1, -19), (pum, st["no5"] + .05, -19), (pum, st["tambien5"] + .5, -20),
         (pum, st["ultima6"] + .1, -21), (sx("whoosh"), st["sube6"] + .2, -19), (pum, V.T_UVE7 - .12, -18), (pum, st["apellido7"] + .1, -20), (sx("brillo"), st["enseno8"] + .1, -18),
         (sx("whoosh"), V.T_DA8, -19), (pum, st["yaviene9"] + .2, -20), (pum, V.T_PICO9 + .05, -19), (sx("whoosh"), st["fondo10"] + .1, -19), (sx("brillo"), V.T_Y11, -17), (sx("whoosh"), V.T_VUELA, -19),
         (sx("brillo"), V.T_CAE, -15), (sx("brillo"), st["suhijo11"] + .1, -19), (pum, st["rojo12"] + .1, -20), (pum, st["esperaba13"] + .5, -20), (pum, V.T_MI14 - .15, -20), (sx("resultado"), st["dilema15"] + .05, -16)]
    for t, fn in SCENES[1:]:
        if t not in SUAVES: e.append((sx("whoosh"), t - .05, -17))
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
        norm = "" if p.endswith("_gate.wav") else ("aresample=48000," if p.endswith(("goma.wav", "pum.wav")) else "loudnorm=I=-25:TP=-6,aresample=48000,")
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
                    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-maxrate", "2950k", "-bufsize", "5900k", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "128k", "-t", f"{TOTAL:.2f}", "-movflags", "+faststart", out], check=True)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "maestro_mateo_dia9_cubeta.mp4"))
