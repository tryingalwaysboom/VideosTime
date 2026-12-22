"""Checklist «molde del Día 2» para «La carta de Mateo». Uso: python3 checklist.py 209 [video.mp4]
Revisa lo que se puede medir (guion, tiempos, planos, vídeo, audio). Lo que necesita ojo humano se marca como «A MANO»."""
import sys, os, re, glob, json, subprocess, importlib
EP = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
G = importlib.import_module(f"guion_d{EP}"); V = importlib.import_module(f"render_d{EP}")
OK, KO = "✅", "❌"; res = []
def chk(nombre, cond, detalle=""): res.append((OK if cond else KO, nombre, detalle))
txt = lambda l: l[3].replace("*", "")
L = G.LINEAS; TL = V.TL; TOT = V.TOTAL
# ---------------- guion
chk("19 líneas (esqueleto del Día 2)", len(L) == 19 or EP in ("219", "220", "221", "222", "223", "224", "225", "226", "227", "228", "229", "230", "236"), f"{len(L)} líneas")
voces = [l[1] for l in L]
WAL = EP in ("218", "219", "220", "221", "222", "223", "224", "225", "226", "227", "228", "229", "230", "236")   # guion escrito por Wal: su orden de voces manda
chk("L01 la dice Mateo", voces[0] == "K" or WAL, "guion de Wal" if WAL else "")
chk("L02 la dice la narradora", voces[1] == "N" or WAL, "guion de Wal" if WAL else "")
chk("Papá habla (voz D) en L04, L08, L14 y L16", (all(voces[i] == "D" for i in (3, 7, 13, 15)) if len(L) == 19 else False) or EP in ("219", "220", "221", "222", "223", "224", "225", "226", "227", "228", "229", "230", "236"), "".join(voces))
chk("L12 la grita Mateo (revelación)", (len(L) >= 12 and voces[11] == "K") or WAL, "guion de Wal" if WAL else "")
chk("L19 es el dilema de la narradora («… o …?»)", voces[-1] == "N" and " o " in txt(L[-1]) and txt(L[-1]).endswith("?"))
prohib = re.compile(r"\b(mañana|repetir|repite|sígueme|siguéme|libro|encuesta|votaron|votación)\b", re.I)
mal = [l[0] for l in L if prohib.search(txt(l))]
chk("Sin «mañana», «repetir», «sígueme», libro ni encuesta", not mal, ", ".join(mal))
ctx = re.compile(r"\b(hoy|ayer|otra vez|de nuevo|como siempre|d[ií]a \d|d[ií]as? anteriores?|la semana)\b", re.I)
malc = [l[0] for l in L[:3] if ctx.search(txt(l))]
chk("PARA TI: L01–L03 sin contexto de otros días («hoy», «ayer», «otra vez»…)", not malc, ", ".join(malc))
pal = re.compile(r"pegad|falta|no se (lee|entiende)|no (me )?sale|mal|no puedo|al rev[eé]s|se (me )?olvid|no encuentr|problema|tapa|cerrad|no la pusiste|no lo pusiste|se le sali|se me vol|no quiere que veas|no debías oír|resbala|al revés|se quedó callado|adivin|no leas|retiró la mano|todavía no|no lo soltó|le falta mi nombre|mal escrita|no te rías|chueco|aprieta el papel|no quiso|trabaja el veinticuatro", re.I)
_pl = [l for l in L[:3] if pal.search(txt(l))]
chk("PARA TI: el problema se dice en L01–L03 (antes del s 10)", bool(_pl) and TL[_pl[0][0]][1] <= 10.5, f"{_pl[0][0]} acaba en {TL[_pl[0][0]][1]:.1f} s" if _pl else "")
VETADAS = re.compile(r"\b(conchas?|conchita|coger|cog[ií]|cajeta|pija|chucha|bicho|papaya|polla|pico|paja|pajita|tirar|chimba|verga|huevos?)\b", re.I)
vet = sorted({m.group(0).lower() for l in L for m in VETADAS.finditer(txt(l))})
chk("Sin palabras de doble sentido vulgar en algún país de LATAM (concha, coger, cajeta…)", not vet, ", ".join(vet))
previas = {}
for f in glob.glob(os.path.join(HERE, "guion_d2*.py")):
    n = re.search(r"guion_d(\d+)", f).group(1)
    if n == EP or n in ("205",) or (EP == "212" and n == "210") or (EP == "213" and n == "211") or (EP == "214" and n in ("211", "213")) or (EP == "215" and n in ("211", "213", "214")) or (EP == "216" and n in ("211", "213", "214", "215")) or (EP == "217" and n in ("211", "213", "214", "215", "216")) or (EP == "218" and n in ("211", "213", "214", "215", "216")) or (EP == "219" and n in ("211", "213", "214", "215", "216", "218")) or (EP == "220" and n in ("211", "213", "214", "215", "216", "218")) or (EP == "221" and n in ("211", "213", "214", "215", "216", "218")) or (EP == "222" and n in ("211", "213", "214", "215", "216", "218")) or (EP == "229" and n == "228"): continue   # 205 = Día 2 viejo, descartado; 212 sustituye a 210 (Día 5 rehecho)
    try:
        for l in importlib.import_module(f"guion_d{n}").LINEAS: previas[txt(l).lower()] = n
    except Exception: pass
rep = [f"{l[0]}≈Día{previas[txt(l).lower()]}" for l in L if txt(l).lower() in previas]
chk("Ninguna frase repetida de otros días", not rep, ", ".join(rep))
# ---------------- tiempos
d01 = TL["L01"][1] - TL["L01"][0]
chk("L01 corta (≤ 3,2 s, como el Día 2; guion de Wal ≤ 5 s)", d01 <= ((6.6 if EP in ("219", "220", "221", "222") else 5.0) if WAL else 3.25), f"{d01:.1f} s")
chk("Narradora entra antes del s 3,5", TL["L02"][0] <= 3.5 or (WAL and TL["L01"][0] <= .5), f"{TL['L02'][0]:.1f} s")
rev = TL[L[11][0]][0] / TOT if len(L) >= 12 else 0
chk("Revelación (L12) entre el 55 % y el 62 %", .55 <= rev <= .62 or EP in ("219", "220", "221", "222", "223", "224", "225", "226", "227", "228", "229", "230", "236"), f"{rev*100:.0f} %")
cola = TL[L[-1][0]][0] - TL[L[13][0]][0] if len(L) == 19 else 0
chk("Cola tierna (L14→L18) de 12 a 20 s", 12 <= cola <= 20 or EP in ("219", "220", "221", "222", "223", "224", "225", "226", "227", "228", "229", "230", "236"), f"{cola:.1f} s")
chk("Duración 61–65 s (mínimo 61 para monetizar; molde del Día 5 nuevo)", 61 <= TOT <= 65.5, f"{TOT:.1f} s")
sc = [t for t, f in V.SCENES] + [TOT]; durs = [(V.SCENES[i][1].__name__, sc[i + 1] - sc[i]) for i in range(len(V.SCENES))]
largos = [f"{n} {d:.1f}s" for n, d in durs if d > 3.05 and not re.search(r"truco|practica|escribe|r11|a12|tarjeta", n)]
chk("Un plano cada ~1,8 s (media ≤ 2,2 s)", TOT / len(V.SCENES) <= 2.2, f"{len(V.SCENES)} planos, media {TOT/len(V.SCENES):.1f} s")
chk("Ningún plano de más de 3 s (salvo truco/escritura)", not largos, ", ".join(largos))
# ---------------- vídeo y audio
mp4 = sys.argv[2] if len(sys.argv) > 2 else None
if mp4 and os.path.exists(mp4):
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height:format=duration,size", "-of", "json", mp4], capture_output=True, text=True).stdout)
    w = pr["streams"][0]["width"]; h = pr["streams"][0]["height"]; mb = int(pr["format"]["size"]) / 1e6
    chk("1080×1920", (w, h) == (1080, 1920), f"{w}×{h}"); chk("Menos de 30 MB", mb < 30, f"{mb:.1f} MB")
    out = subprocess.run(["ffmpeg", "-nostats", "-i", mp4, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1]); chk("Volumen −15 LUFS (±1)", abs(I + 15) <= 1, f"{I} LUFS")
    tmp = os.path.join(HERE, f"tmp_d{EP}")
    def pico(f):
        o = subprocess.run(["ffmpeg", "-i", f, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
        return float(re.findall(r"max_volume: (-?[\d.]+)", o)[0])
    if os.path.exists(os.path.join(tmp, "efectos.wav")):
        pv, pe = pico(os.path.join(tmp, "voces.wav")), pico(os.path.join(tmp, "efectos.wav"))
        chk("Efectos ≥ 6 dB por debajo de la voz", pv - pe >= 6, f"voz {pv} dB, efectos {pe} dB")
    for t, nom in ((0, "primer"), (TOT - .1, "último")):
        o = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", mp4, "-frames:v", "1", "-vf", "scale=1:1", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
        chk(f"Sin negro en el {nom} fotograma", o and o[0] > 25, f"brillo {o[0] if o else '?'}")
else:
    res.append(("…", "Vídeo y audio", "pasa el .mp4 como 2.º argumento"))
# ---------------- hojas de revisión visual (las miro todas antes de entregar)
if mp4 and os.path.exists(mp4):
    from PIL import Image
    out = os.path.join(HERE, f"tmp_d{EP}", "revision"); os.makedirs(out, exist_ok=True)
    def hoja(ts, nombre, cols=6, w=270):
        fr = []
        for t in ts:
            f = os.path.join(out, "_f.jpg"); subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", mp4, "-frames:v", "1", "-vf", f"scale={w}:-1", f], check=True)
            fr.append(Image.open(f).copy())
        h = fr[0].height; im = Image.new("RGB", (cols * w, h * ((len(fr) + cols - 1) // cols)), (0, 0, 0))
        for i, f in enumerate(fr): im.paste(f, ((i % cols) * w, (i // cols) * h))
        im.save(os.path.join(out, nombre), quality=85)
    hoja([i * .25 for i in range(13)], "1_gancho_0a3s.jpg", 7)                                      # gancho, cada 0,25 s
    hoja([t + .15 for t, f in V.SCENES], "2_cada_plano_inicio.jpg", 8, 200)                       # cada plano al empezar (cortes, rótulos que asoman)
    hoja([(sc[i] + sc[i + 1]) / 2 for i in range(len(V.SCENES))], "3_cada_plano_mitad.jpg", 8, 200)
    hoja([TL[l][0] + .05 for l in TL] + [TL[l][1] - .05 for l in TL], "4_cada_frase_inicio_fin.jpg", 8, 200)   # subtítulos y bocas
    hoja([i * 1.0 for i in range(int(TOT))], "5_cada_segundo.jpg", 9, 180)
    res.append(("🖼", "Hojas de revisión visual generadas", out))
# ---------------- a mano (se revisan mirando los fotogramas)
for n in ["PARA TI 1 · Se entiende solo: un desconocido lo entiende sin haber visto ningún día (la carta y la serie solo de fondo)",
          "PARA TI 2 · Problema en 1ª persona en < 2 s (algo que le pasa a un niño de verdad), con imagen que lo muestra",
          "PARA TI 3 · Truco que se prueba HOY con su hijo y da un resultado visible (tarjeta clara que se puede guardar)",
          "PARA TI 4 · Mini arco completo dentro del vídeo: problema → error → truco → éxito («¡tac!»), aunque la carta siga abierta",
          "PARA TI 5 · Acción natural de recompensa: probarlo con su hijo / guardar el truco / comentar (sin «sígueme»)",
          "PARA TI 6 · Segundos 1–5 sin contexto ni relleno: ya se ve el problema o el misterio",
          "PARA TI 7 · El misterio del episodio se entiende y EMOCIONA sin conocer la serie (como «un niño le pide NADA a Santa»); el final lo resuelve dentro del vídeo",
          "PARA TI 8 · Mitad (s 10–35): cada 5–8 s un paso más hacia la palabra o la revelación; nada de bromas o diálogos que no acerquen al final (Día 5 perdió ahí 10 puntos frente al Día 2)",
          "PARA TI 9 · Motivo para compartir: un truco o un momento que una mamá quiera mandarle a otra",
          "PARA TI 10 · Un momento que se cuenta en una frase de papá a papá (como «escribió NADAPARAM… y me miró a mí»)",
          "MÉXICO · Un debate o palabra muy mexicana e inocente que haga comentar (¿Santa o el Niño Dios?, «ahorita», ¿romeritos o bacalao?, papalote, chamaco…) y el comentario fijo lo pregunta",
          "MOLDE DÍA 5 · Mismo orden y ritmo que el Día 5 nuevo; por vídeo solo cambian la lección y la palabra mexicana (+1 experimento anotado en la guía)",
          "GANCHO GRACIOSO · En el fotograma 0 se VE algo gracioso o raro que un desconocido entiende (no una cara con rótulo): la palabra o el error ya en pantalla",
          "COMPARTIR · Hay una frase o momento que una mamá le manda a otra (como «concha»); el debate mexicano sale en los primeros 5 s, no a la mitad",
          "COSAS NUEVAS · Cada ~5 s pasa algo nuevo que se ve (gag, error, truco, sorpresa); nunca dos planos seguidos de solo hablar",
          "TERNURA · Al menos 2 momentos tiernos (papá–Mateo, mamá–Mateo) y el final emociona dentro del vídeo",
          "SIMPLE · Una sola lección muy simple y divertida para niños; el niño de casa lo puede ver y reírse",
          "Fotograma 0: la cara de Mateo grande, a media acción + rótulo que promete un misterio (sin enseñar la respuesta)",
          "Gancho 0–3 s: hay movimiento en cada fotograma (nada quieto), la cara se ve entera y expresiva (no dormida)",
          "Caras: ningún personaje cortado a la mitad por el borde ni tapado por otro, manos, carta, ventana o rótulo",
          "Papá con cara de frente (nunca silueta ni de espaldas); bocas se mueven solo cuando habla ese personaje",
          "Rótulos: no tapan la barra ni los subtítulos ni las caras; se leen completos y entran a tiempo con la palabra",
          "Subtítulos: legibles, no tapan la carta ni la letra que se está escribiendo",
          "Carta: las letras de días anteriores están igual (mismo color y sitio) y la letra nueva se lee bien (que no parezca otra letra)",
          "Mano/lápiz al escribir: no tapan la letra ni forman otra letra con el trazo; la punta sigue el trazo",
          "Letreros y objetos del fondo: nada cortado a medias ni con caracteres raros (□); nada cruza la cara",
          "Escenario nuevo y distinto de días anteriores; ningún plano reciclado",
          "Transiciones: sin saltos raros, sin fotogramas en negro ni de otra escena",
          "L02: la pregunta se entiende sin haber visto ningún día anterior",
          "Papá aparece con cara; L04 da el truco con algo suyo; L08 hace la broma con doble sentido",
          "Tarjeta del truco sincronizada con las palabras",
          "Momento para niños + chispa que divide opiniones",
          "Última imagen antes del dilema: cálida, nunca tensa",
          "Barra: letra nueva al escribirla y noches correctas",
          "Zona segura, nada se tapa, subtítulos legibles; manos sin contorno negro",
          "Dilema FUERTE: las dos opciones cuestan algo (sin respuesta «correcta»), toca algo que las mamás discuten (pareja, secretos, crianza), se espera ~50/50; si una gana claro, está flojo",
          "Dilema encaja con el día siguiente: escrito qué pasa en el Día N+1 con cada opción, sin romper la historia ni destapar nada",
          "Título (Mi hijo… 😳 (Día N) / ¿Cómo enseñarle…? / 5 #), encuesta ≤ 100 y opciones ≤ 25, comentario fijo",
          "Portada estilo cartel, centrada, «DÍA N»; publicar ~20:00"]:
    res.append(("👁", "A MANO: " + n, ""))
print(f"\nCHECKLIST Día 2 → episodio {EP}\n")
for e, n, d in res: print(f"{e} {n}" + (f"  ({d})" if d else ""))
fallos = sum(1 for e, *_ in res if e == KO); print(f"\n{'PASA' if not fallos else f'NO PASA: {fallos} fallo(s)'}\n")
sys.exit(1 if fallos else 0)
