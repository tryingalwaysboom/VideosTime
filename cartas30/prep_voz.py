"""Cartas: recorta silencios, ritmo/tono por personaje (niños = voz de adulto subida de tono, como en Mateo); voz_dN/*.wav, offsets.json y json de palabras."""
import os, json, re, subprocess, sys, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
EP = sys.argv[1] if len(sys.argv) > 1 else "1"
LINEAS = importlib.import_module("guion_d" + EP).LINEAS
SRC = os.path.join(HERE, "..", "descargas", "cartas30", f"d{EP}")
DST = os.path.join(HERE, "voz_d" + EP); os.makedirs(DST, exist_ok=True)
TEMPO = {"N": 1.0, "L": 1.0, "K": 1.0}
if EP == "n6": TEMPO["N"] = 1.10; TEMPO["K"] = 1.0
if EP == "n7": TEMPO["N"] = 1.08; TEMPO["K"] = 1.0
if EP == "n8": TEMPO["N"] = 1.0; TEMPO["K"] = 1.0
if EP == "n9": TEMPO["N"] = 1.0; TEMPO["K"] = 1.0
if EP in ("n10", "n11"): TEMPO["N"] = 1.0; TEMPO["K"] = 1.0
if EP == "n12": TEMPO["N"] = 1.13; TEMPO["K"] = 1.05
if EP == "n13": TEMPO["N"] = 1.1; TEMPO["K"] = 1.05
if EP in ("n14", "n15"): TEMPO["A"] = 1.0; TEMPO["N"] = 1.0; TEMPO["K"] = 1.05
if EP == "n17": TEMPO["N"] = 1.1; TEMPO["K"] = 1.05
if EP == "n18": TEMPO["N"] = 1.0
if EP == "n19": TEMPO["N"] = 1.0
if EP == "n20": TEMPO["N"] = 1.0
if EP == "n21": TEMPO["N"] = 1.0
for _k in "ATRM": TEMPO.setdefault(_k, 1.0)
PITCH = {"L": 1.1, "K": 1.13}

def lead(f):
    o = subprocess.run(["ffmpeg", "-i", f, "-af", "silencedetect=n=-40dB:d=0.02", "-t", "1.5", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.search(r"silence_start: (-?[\d.]+).*?silence_end: ([\d.]+)", o, re.S)
    return float(m.group(2)) if m and float(m.group(1)) <= 0.01 else 0.0

offs = {}
for lid, v, *_ in LINEAS:
    src = os.path.join(SRC, lid + ".mp3"); off = max(0.0, lead(src) - .03); tp = TEMPO[v]; pt = PITCH.get(v)
    pf = f"asetrate={int(44100*pt)},aresample=44100,atempo={1/pt:.4f}," if pt else ""
    af = ("aresample=44100," + f"atrim=start={off:.3f},asetpts=PTS-STARTPTS," + pf +
          f"areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo={tp}")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af", af, "-ar", "44100", "-ac", "1", os.path.join(DST, lid + ".wav")], check=True)
    offs[lid] = {"off": off, "tempo": tp}
    j = os.path.join(SRC, lid + ".json")
    if os.path.exists(j):
        ws = [w for w in json.load(open(j, encoding="utf-8")) if w["fin"] > off + .03]
        json.dump(ws, open(os.path.join(DST, lid + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
json.dump(offs, open(os.path.join(DST, "offsets.json"), "w"))
print("ok", len(offs))
