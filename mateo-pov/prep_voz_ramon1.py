"""Prepara las voces de la Parte 1: recorta silencios, ajusta ritmo por personaje, sube el tono de Mateo (voz de niño)
y guarda voz/*.wav + offsets.json. Copia los JSON de whisper cuando ya existan."""
import os, json, re, shutil, subprocess, sys
import importlib
EP = sys.argv[2] if len(sys.argv) > 2 else "1"
LINEAS = importlib.import_module("guion_ramon1").LINEAS

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "descargas", sys.argv[1] if len(sys.argv) > 1 else "mateo_ep1")
DST = os.path.join(HERE, "voz_ramon1"); os.makedirs(DST, exist_ok=True)
TEMPO = {"N": 1.07, "T": 1.0, "R": 1.0, "M": 1.04}
PITCH = {"T": 1.14}

def lead_silence(f):
    out = subprocess.run(["ffmpeg", "-i", f, "-af", "silencedetect=n=-40dB:d=0.02", "-t", "1.5", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = re.search(r"silence_start: (-?[\d.]+).*?silence_end: ([\d.]+)", out, re.S)
    return float(m.group(2)) if m and float(m.group(1)) <= 0.01 else 0.0

offs = {}
for lid, v, *_ in LINEAS:
    nd = os.path.join(HERE, "..", "descargas", "ramon_p1c"); SRCL = nd if os.path.exists(os.path.join(nd, lid + ".mp3")) else SRC
    src = os.path.join(SRCL, lid + ".mp3")
    off = max(0.0, lead_silence(src) - .03); tp = TEMPO[v]; pt = PITCH.get(v)
    pf = f"asetrate={int(44100 * pt)},aresample=44100,atempo={1 / pt:.4f}," if pt else ""
    eq = ("highpass=f=90,equalizer=f=280:t=q:w=1:g=-3," if v in "RN" and lid in ("F08","F13") else "highpass=f=90,equalizer=f=280:t=q:w=1:g=-3.5,equalizer=f=3000:t=q:w=1:g=4,equalizer=f=6200:t=q:w=1.2:g=3,highshelf=f=9000:g=2.5,")
    af = (f"aresample=44100,atrim=start={off:.3f},asetpts=PTS-STARTPTS," + pf +
          eq + f"areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo={tp}")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af", af, "-ar", "44100", "-ac", "1", os.path.join(DST, lid + ".wav")], check=True)
    offs[lid] = {"off": off, "tempo": tp}
    j = os.path.join(SRCL, lid + ".json")
    if os.path.exists(j): shutil.copy(j, os.path.join(DST, lid + ".json"))
json.dump(offs, open(os.path.join(DST, "offsets.json"), "w"))
print("ok", len(offs))
