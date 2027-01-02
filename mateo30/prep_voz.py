"""Prepara las voces de la Parte 1: recorta silencios, ajusta ritmo por personaje, sube el tono de Mateo (voz de niño)
y guarda voz/*.wav + offsets.json. Copia los JSON de whisper cuando ya existan."""
import os, json, re, shutil, subprocess, sys
import importlib
EP = sys.argv[2] if len(sys.argv) > 2 else "1"
LINEAS = importlib.import_module("guion_d" + EP).LINEAS

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "descargas", sys.argv[1] if len(sys.argv) > 1 else "mateo_ep1")
DST = os.path.join(HERE, "voz_d" + EP); os.makedirs(DST, exist_ok=True)
TEMPO = {"N": 1.08, "K": 1.0, "T": 1.04, "P": 1.0, "B": 1.0, "A": 1.0, "D": 1.0, "C": 1.0, "Q": 1.0}
PITCH = {"K": 1.13, "P": 1.28, "B": 1.25}
if EP == "2": TEMPO.update(N=1.12, K=1.06)
if EP in ("3", "4", "5", "6", "8"): TEMPO.update(N=1.04, K=1.0)
if EP == "7": TEMPO.update(N=.96, K=1.0)
if EP == "9": TEMPO.update(N=1.0, K=1.0)
if EP == "10": TEMPO.update(N=1.04, K=1.0)
if EP in ("11", "12", "13", "14", "15", "16", "17", "19"): TEMPO.update(N=1.03, K=1.0)
if EP == "18": TEMPO.update(N=1.0, K=1.0)
if EP in ("20", "101"): TEMPO.update(N=.98 if EP == "20" else 1.07, K=1.0)      # día 20: sin recortes y un pelo más pausada, para llegar a 62 s sin relleno
if EP == "102": TEMPO.update(N=1.15, K=1.0)
if EP in ("103", "201", "202", "203", "204", "205", "206", "207", "208", "209", "210", "211", "212", "213", "214", "215", "216", "217", "218", "219", "220", "221", "222", "223", "224", "225", "226", "227", "228", "229", "230", "231", "232", "233", "234", "235", "236", "237", "238", "239", "240", "241", "242", "243", "244", "245", "246", "247", "248", "249", "250", "251", "252", "253", "254", "255", "256", "257", "258", "259", "260"): TEMPO.update(N=1.07, K=1.0)      # día 3: guion ya sin relleno; ritmo del Día 1      # La carta, día 2: guion largo; un pelo más ágil para quedar en 62–68 s
#   # día 7: narradora a su velocidad natural   # Mateo: más agudo sin cambiar la velocidad

def lead_silence(f):
    out = subprocess.run(["ffmpeg", "-i", f, "-af", "silencedetect=n=-40dB:d=0.02", "-t", "1.5", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = re.search(r"silence_start: (-?[\d.]+).*?silence_end: ([\d.]+)", out, re.S)
    return float(m.group(2)) if m and float(m.group(1)) <= 0.01 else 0.0

offs = {}
CUTS = {"L01": [(1.80, 2.05), (2.48, 2.60)]} if EP == "4" else ({"L01": [(2.82, 3.8)]} if EP == "9" else {})   # día 9: fuera la pausa larga antes de «te lo dijo tu esposo»
if EP in ("11", "12", "13", "14", "15", "16", "17", "19", "101", "21", "102", "103", "201", "202", "203", "204", "205", "206", "207", "208", "209", "210", "211", "212", "213", "214", "215", "216", "217", "218", "219", "220", "221", "222", "223", "224", "225", "226", "227", "228", "229", "230", "231", "232", "233", "234", "235", "236", "237", "238", "239", "240", "241", "242", "243", "244", "245", "246", "247", "248", "249", "250", "251", "252", "253", "254", "255", "256", "257", "258", "259", "260"):      # día 11: fluido, sin pausas — se recortan los silencios de dentro de cada frase a unos 0,3 s
    import glob as _g
    for _f in _g.glob(os.path.join(SRC, "*.json")):
        _w = json.load(open(_f)); _c = [(round(_w[i]["fin"] + (.07 if EP == "221" else .12 if EP in ("101", "102", "103", "201", "202", "203", "204", "205", "206", "207", "208", "209", "210", "211", "212", "213", "214", "215", "216", "217", "218", "219", "220", "221", "222", "223", "224", "225", "226", "227", "228", "229", "230", "231", "232", "233", "234", "235", "236", "237", "238", "239", "240", "241", "242", "243", "244", "245", "246", "247", "248", "249", "250", "251", "252", "253", "254", "255", "256", "257", "258", "259", "260") else .15), 2), round(_w[i + 1]["inicio"] - (.07 if EP == "221" else .12 if EP in ("101", "102", "103", "201", "202", "203", "204", "205", "206", "207", "208", "209", "210", "211", "212", "213", "214", "215", "216", "217", "218", "219", "220", "221", "222", "223", "224", "225", "226", "227", "228", "229", "230", "231", "232", "233", "234", "235", "236", "237", "238", "239", "240", "241", "242", "243", "244", "245", "246", "247", "248", "249", "250", "251", "252", "253", "254", "255", "256", "257", "258", "259", "260") else .15), 2)) for i in range(len(_w) - 1) if _w[i + 1]["inicio"] - _w[i]["fin"] > (.34 if EP in ("101", "102", "103", "201", "202", "203", "204", "205", "206", "207", "208", "209", "210", "211", "212", "213", "214", "215", "216", "217", "218", "219", "220", "221", "222", "223", "224", "225", "226", "227", "228", "229", "230", "231", "232", "233", "234", "235", "236", "237", "238", "239", "240", "241", "242", "243", "244", "245", "246", "247", "248", "249", "250", "251", "252", "253", "254", "255", "256", "257", "258", "259", "260") else .42)]
        if _c: CUTS[os.path.basename(_f)[:-5]] = _c
if EP == "101": CUTS.setdefault("L04", []).append((2.68, 3.13))
if EP == "rex1":      # «¿Dónde está Rex?» Parte 1: fluido, pausas internas a ~0,25 s
    import glob as _g
    for _f in _g.glob(os.path.join(SRC, "*.json")):
        _w = json.load(open(_f)); _c = [(round(_w[i]["fin"] + .12, 2), round(_w[i + 1]["inicio"] - .12, 2)) for i in range(len(_w) - 1) if _w[i + 1]["inicio"] - _w[i]["fin"] > .36]
        if _c: CUTS[os.path.basename(_f)[:-5]] = _c
    TEMPO.update(N=1.08, K=1.02)      # La carta, día 1: fuera la pausa de 0,78 s entre «Navidad.» y «Y la hoja…»
#      # pausas dentro del gancho: fuera, para que dure menos
if EP in ("211", "212", "213", "214", "215", "216", "217", "218", "219"): TEMPO.update(N=1.15, K=1.08, D=1.09)
if EP == "220": TEMPO.update(N=1.2, K=1.12)
if EP == "221": TEMPO.update(N=1.26, K=1.17)
if EP == "222": TEMPO.update(N=1.2, K=1.12, C=1.06)
if EP == "223": TEMPO.update(N=1.24, K=1.15, P=1.1)
if EP == "224": TEMPO.update(N=1.24, K=1.15, A=1.13)
if EP == "225": TEMPO.update(N=1.17, K=1.1)
if EP == "226": TEMPO.update(N=1.17, K=1.1)
if EP in ("230", "231", "232", "233", "234", "235", "236", "237", "238", "239", "240", "241", "242", "243", "244", "245", "246", "247", "248", "249", "250", "251", "252", "253", "254", "255", "256", "257", "258", "259", "260"): TEMPO.update(N=1.06, K=1.02)       # día 17: POR FAVOR
if EP == "229": TEMPO.update(N=1.21, K=1.11, D=1.03)       # día 16 rehecho: sin signos
if EP == "228": TEMPO.update(N=1.18, K=1.09, D=1.02)       # día 16: ¿VIENES?
if EP == "227": TEMPO.update(N=1.08, K=1.03)       # día 15: la tilde de PAPÁ       # día 14 rehecho: la plaza de los globos       # día 14: la fila del buzón       # día 13: abuela con voz propia      # día 12: 20 líneas cortas, para quedar en 61–65 s      # día 11: guion tal cual, para quedar en 61–65 s      # día 10: guion largo, para quedar en 61–65 s      # día 9: guion largo, para quedar en 61–65 s      # día 6: guion largo, más ágil para quedar en 61–70 s
TEMPO_L = {"L01": 1.10} if EP == "4" else ({"L01": 1.06} if EP == "210" else ({"L01": 1.27} if EP == "223" else ({"L01": 1.48} if EP in ("230", "231", "232", "233", "234", "235", "236", "237", "238", "239", "240", "241", "242", "243", "244", "245", "246", "247", "248", "249", "250", "251", "252", "253", "254", "255", "256", "257", "258", "259", "260") else ({"L01": 1.32} if EP in ("224", "225", "226", "227", "228", "229") else {}))))
if EP == "232": TEMPO.update(N=1.17, K=1.10); TEMPO_L = {"L01": 1.27}
if EP == "233": TEMPO.update(N=1.04, K=1.0, D=1.0); TEMPO_L = {"L01": 1.12}
if EP == "234": TEMPO.update(N=1.12, K=1.05, D=1.05); TEMPO_L = {"L01": 1.2, "L05": 1.16}
if EP == "235": TEMPO.update(N=1.1, K=1.03, D=1.03); TEMPO_L = {"L01": 1.15}
if EP == "236": TEMPO.update(N=1.0, K=1.0, C=1.0); TEMPO_L = {"L01": 1.52}       # día 18 con el cerebro de la Fábrica
if EP == "237": TEMPO.update(N=1.18, K=1.08, D=1.0); TEMPO_L = {"L01": 1.22}       # día 19: DE MATEO en la etiqueta
if EP == "238": TEMPO.update(N=1.05, K=1.0, D=1.0); TEMPO_L = {"L01": 1.2}       # día 20: LUGAR DE PAPÁ, letras al piso
if EP == "239": TEMPO.update(N=1.27, K=1.12, D=1.0); TEMPO_L = {"L01": 1.3, "L11": 1.36, "L03": 1.32}       # día 20 v2: bienvenido con b y d
if EP == "244": TEMPO.update(N=1.20, K=1.10, D=1.07); TEMPO_L = {"L01": 1.30}       # Maestro Mateo, día 3: firme aquí
if EP == "245": TEMPO.update(N=1.28, K=1.16, D=1.07); TEMPO_L = {"L01": 1.30}       # Maestro Mateo, día 3 rehecho: el balón
if EP == "246": TEMPO.update(N=1.31, K=1.18, D=1.07); TEMPO_L = {"L01": 1.30}       # Maestro Mateo, día 4: el vaso
if EP == "247": TEMPO.update(N=1.28, K=1.16, D=1.07); TEMPO_L = {"L01": 1.30}       # Maestro Mateo, día 4 rehecho: la patineta
if EP == "248": TEMPO.update(N=1.28, K=1.16, D=1.07); TEMPO_L = {"L01": 1.30}       # Maestro Mateo, día 4 (v3): el papalote
if EP == "249": TEMPO.update(N=1.28, K=1.16, D=1.07); TEMPO_L = {"L01": 1.30}       # Maestro Mateo, día 4 (tras el estudio del día 3): el sobre
if EP == "250": TEMPO.update(N=1.31, K=1.18, D=1.07); TEMPO_L = {"L01": 1.30}       # Maestro Mateo, día 4 (El diente, guion original)
if EP == "251": TEMPO.update(N=1.255, K=1.14, D=1.07); TEMPO_L = {"L01": 1.30}       # Maestro Mateo, día 5 (El globo)
if EP == "252": TEMPO.update(N=1.31, K=1.18, D=1.07); TEMPO_L = {"L01": 1.38}       # Maestro Mateo, día 5 rehecho (La lonchera)
if EP == "253": TEMPO.update(N=1.335, K=1.2, D=1.07); TEMPO_L = {"L01": 1.38}       # Maestro Mateo, día 6 (El permiso)
if EP == "254": TEMPO.update(N=1.31, K=1.18, D=1.07); TEMPO_L = {"L01": 1.42}       # Maestro Mateo, día 6 rehecho (La cinta)
if EP == "255": TEMPO.update(N=1.31, K=1.18, D=1.07); TEMPO_L = {"L01": 1.4}       # Maestro Mateo, día 7 (El carrito)
if EP == "256": TEMPO.update(N=1.285, K=1.16, D=1.07); TEMPO_L = {"L01": 1.4}       # Maestro Mateo, día 7 rehecho (El trompo)
if EP == "257": TEMPO.update(N=1.365, K=1.215, D=1.07); TEMPO_L = {"L01": 1.42}       # Maestro Mateo, día 8 (El vidrio)
if EP == "258": TEMPO.update(N=1.25, K=1.14, D=1.05); TEMPO_L = {"L01": 1.38}       # Maestro Mateo, día 8 rehecho (Las flores)
if EP == "259": TEMPO.update(N=1.24, K=1.135, D=1.05); TEMPO_L = {"L01": 1.38}       # Maestro Mateo, día 9 (El paquete)
if EP == "260": TEMPO.update(N=1.23, K=1.12, D=1.06); TEMPO_L = {"L01": 1.30}       # Maestro Mateo, día 9 rehecho (La cubeta): mismas velocidades que el balón
if EP == "243": TEMPO.update(N=1.14, K=1.05, D=1.02); TEMPO_L = {"L01": 1.28}       # Maestro Mateo, día 2 nuevo: la hoja dormida
if EP == "242": TEMPO.update(N=1.24, K=1.12, D=1.10); TEMPO_L = {"L01": 1.30}       # Maestro Mateo, día 2: el secreto
if EP == "241": TEMPO.update(N=1.20, K=1.10, D=1.07); TEMPO_L = {"L01": 1.26}       # Maestro Mateo, día 1: el puño
if EP == "240": TEMPO.update(N=1.15, K=1.08, D=1.0); TEMPO_L = {"L01": 1.26, "L03": 1.24}       # día 21 (final): papa sin su rayita
#       # día 18 rehecho (servilleta)
if EP == "hviral": TEMPO.update(N=1.14, K=1.06)      # CTA viral de la lista del hospital: ritmo rápido
if EP == "hviral3": TEMPO.update(N=1.1, K=1.05)      # CTA directo «¿Fue mi palabra?»
if EP == "hviral4": TEMPO.update(N=1.05, K=1.0)      # CTA viral Día 20
if EP == "hviral5": TEMPO.update(N=1.06, K=1.0)      # CTA Día 20 nuevo
if EP == "hviral6": TEMPO.update(N=1.05, K=1.0)      # teaser Día 20
if EP == "hviral7": TEMPO.update(N=1.0, K=1.0)      # teaser Parte 5
if EP == "hviral8": TEMPO.update(N=1.05, K=1.0)      # teaser Maestro Mateo
if EP == "hviral9": TEMPO.update(N=1.06, K=1.0)      # CTA libro de Mateo
if EP == "hviral10": TEMPO.update(N=1.08, K=1.0)      # CTA Maestro Mateo día 3
if EP == "hviral11": TEMPO.update(N=1.08, K=1.0)      # CTA Maestro Mateo día 3 (la pregunta)
if EP == "hviral12": TEMPO.update(N=1.08, K=1.0)      # CTA hospital parte 8
if EP == "hviral13": TEMPO.update(N=1.1, K=1.04)      # CTA Maestro Mateo día 4
if EP == "hviral14": TEMPO.update(N=1.12, K=1.05)      # CTA Maestro Mateo día 4 (chiquito)
if EP == "hviral15": TEMPO.update(N=1.12, K=1.06)      # CTA Mateo Pregunta (chicle)
if EP == "hviral16": TEMPO.update(N=1.1, K=1.05)      # CTA Maestro Mateo día 4 (corazón)
if EP == "hviral17": TEMPO.update(N=1.12, K=1.05)      # CTA Maestro Mateo día 4 (se le cayó la cara)
if EP == "hviral18": TEMPO.update(N=1.12, K=1.05)      # CTA Maestro Mateo día 5 (nudo en la lengua)
if EP == "hviral19": TEMPO.update(N=1.12, K=1.08)      # CTA Mateo Pregunta gases (de piedra)
if EP == "hviral20": TEMPO.update(N=1.18, K=1.05)      # CTA Mateo Pregunta alberca (fui yo)
if EP == "hviral21": TEMPO.update(N=1.2, K=1.05)      # CTA Maestro Mateo día 6 (el fuerte)
if EP == "hviral22": TEMPO.update(N=1.2, K=1.05)      # CTA Maestro Mateo día 6 rehecho (interrogatorio)
if EP == "hviral23": TEMPO.update(N=1.26, K=1.1)      # CTA corto Mateo Pregunta estornudo
if EP == "hviral24": TEMPO.update(N=1.28, K=1.18)      # CTA corto Mateo Pregunta cotonete
if EP == "hviral25": TEMPO.update(N=1.25, K=1.13)      # CTA corto Maestro Mateo día 7 (el secreto lo infla)
if EP == "hviral26": TEMPO.update(N=1.31, K=1.17)      # CTA corto Mateo Pregunta rayo
if EP == "hviral27": TEMPO.update(N=1.26, K=1.14)      # CTA corto Maestro Mateo día 8 (papi se derrite)
if EP == "hviral28": TEMPO.update(N=1.22, K=1.12)      # CTA corto Mateo Pregunta mar (la sopa)
if EP == "hviral29": TEMPO.update(N=1.28, K=1.16)      # CTA corto Mateo Pregunta calambre (resorte)
#       # día 18       # día 17 rehecho con el estudio
FIN = {"L11": 3.95, "L13": 4.0} if EP == "222" else ({"L17": 2.80} if EP == "4" else ({"L06": 2.42} if EP == "5" else ({"L02": 1.78} if EP == "18" else {})))   # día 5: la frase de Bruno la dice Bruno (L06B)      # el cierre acaba en "…o celebrar." (fuera "tu comentario puede salir…")
for lid, v, *_ in LINEAS:
    src = os.path.join(SRC, lid + ".mp3")
    off = max(0.0, lead_silence(src) - .03); tp = TEMPO_L.get(lid, TEMPO[v]); pt = PITCH.get(v); cuts = CUTS.get(lid, [])
    if EP == "12" and lid == "L04": off = 3.40   # día 12: el audio lo dice la maestra (M04); la narradora arranca en «Y Mateo…»
    if EP == "101" and lid == "L09": off = 0.78   # La carta, día 1: fuera el soplido de antes de «El truco…»
    if EP == "10" and lid == "L04": off = 2.80   # día 10: empieza en «Y papá mira…» (el resultado de la votación va en rótulo)
    if EP == "2" and lid == "H09": off = 1.80   # se corta "No es una doble u": Mateo aún no conoce las letras
    pf = f"asetrate={int(44100 * pt)},aresample=44100,atempo={1 / pt:.4f}," if pt else ""
    sel = ("aselect='not(" + "+".join(f"between(t,{a},{b})" for a, b in cuts) + ")',asetpts=N/SR/TB,") if cuts else ""
    fin = f"atrim=end={FIN[lid]},afade=t=out:st={FIN[lid] - .08:.3f}:d=0.08," if lid in FIN else ""
    af = (f"aresample=44100," + fin + sel + f"atrim=start={off:.3f},asetpts=PTS-STARTPTS," + pf +
          f"areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo={tp}")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af", af, "-ar", "44100", "-ac", "1", os.path.join(DST, lid + ".wav")], check=True)
    offs[lid] = {"off": off, "tempo": tp}
    j = os.path.join(SRC, lid + ".json")
    if os.path.exists(j):
        ws = json.load(open(j, encoding="utf-8"))
        for w in ws:
            q = sum(b - a for a, b in cuts if b <= w["inicio"] + .05); w["inicio"] = round(w["inicio"] - q, 3); w["fin"] = round(w["fin"] - sum(b - a for a, b in cuts if b <= w["fin"] + .05), 3)
        ws = [w for w in ws if w["inicio"] >= off - .02 and (lid not in FIN or w["inicio"] < FIN[lid])]
        json.dump(ws, open(os.path.join(DST, lid + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
if EP == "12":      # día 12: «Segundo:» y «Tercero:» arrancan con la voz; el audio de la maestra suena por el altavoz del móvil
    for _l, (_a, _b) in (("L09", (.02, .9)), ("L10", (.02, .55))):
        _f = os.path.join(DST, _l + ".json"); _w = json.load(open(_f)); _w[0]["inicio"], _w[0]["fin"] = _a, _b; json.dump(_w, open(_f, "w"), ensure_ascii=False)
    _m = os.path.join(DST, "M04.wav")
    if os.path.exists(_m):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", _m, "-af", "highpass=f=420,lowpass=f=3300,acompressor=threshold=-22dB:ratio=5:makeup=4,acrusher=bits=11:mix=0.25,aecho=0.8:0.5:14:0.22", "-ar", "44100", "-ac", "1", _m + ".tmp.wav"], check=True); os.replace(_m + ".tmp.wav", _m)
if EP == "18":      # día 18: la mamá de Bruno suena por el altavoz del teléfono
    _m = os.path.join(DST, "M02.wav")
    if os.path.exists(_m):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", _m, "-af", "highpass=f=380,lowpass=f=3400,acompressor=threshold=-22dB:ratio=4:makeup=4,aecho=0.8:0.4:12:0.18,volume=3.5dB", "-ar", "44100", "-ac", "1", _m + ".tmp.wav"], check=True); os.replace(_m + ".tmp.wav", _m)
if EP == "222":      # día 11: el señor del correo (Alcar) — el susurro sube un poco para que se entienda
    for _l, _db in (("L11B", 1.5), ("L13B", 4.0)):
        _m = os.path.join(DST, _l + ".wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", _m, "-af", f"volume={_db}dB", "-ar", "44100", "-ac", "1", _m + ".tmp.wav"], check=True); os.replace(_m + ".tmp.wav", _m)
json.dump(offs, open(os.path.join(DST, "offsets.json"), "w"))
print("ok", len(offs))
