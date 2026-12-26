import json, sys, re, os
HERE = os.path.dirname(os.path.abspath(__file__)); WK = sys.argv[1]; TEMPO = float(sys.argv[2]); END = float(sys.argv[3])
w = json.load(open(os.path.join(HERE, '..', 'descargas', 'perro_recibe', 'voz.json')))
tm = [(x['inicio'], x['fin']) for x in w]; ws = [x['p'] for x in w]
i = ws.index('tras'); tm[i] = (23.72, 23.96); tm[i + 1:i + 1] = [(23.98, 24.22), (24.24, 24.52)]; ws[i + 1:i + 1] = ['media', 'hora.']
i = ws.index('Devolver'); tm[i:i + 1] = [(47.9, 48.04), (48.05, 48.38)]; ws[i:i + 1] = ['Ve', 'volver']
SCRIPT = """Bajas a tirar la basura, tardas dos minutos… y al volver, tu perro te recibe como si llevaras un año fuera. No es exagerado. Y tampoco es que no sepa cuánto tiempo pasó. En Suecia lo probaron: dejaron a doce perros solos en casa media hora, dos horas o cuatro, y grabaron cada reencuentro. Tras dos horas, el saludo era mucho más intenso que tras media hora. Tu perro sí nota cuánto faltaste. ¿Y entonces por qué tanta fiesta por dos minutos? Porque en otro experimento, con perros dentro de un escáner, hubo un olor que encendió la zona del cerebro que anticipa los premios. No fue el de otro perro, ni el de un desconocido. Fue el de su humano. Por eso, cuando abres la puerta, él no ve a alguien que bajó la basura. Ve volver lo mejor de su día. Así que la próxima vez, no le digas «ya, ya». Agáchate y salúdalo con calma: son diez segundos. Tú tienes trabajo, amigos y un móvil lleno de planes. Él te tiene a ti. Envíaselo a quien su perro recibe mejor que su propia familia."""
tok = SCRIPT.split()
assert len(tok) == len(ws), (len(tok), len(ws))
cuts = json.load(open(os.path.join(WK, 'cuts.json')))['cuts']
def mp(t):
    off = 0.0
    for a, b in cuts:
        if t >= b: off += b - a
        elif t > a: off += t - a
    return (t - off) / TEMPO
subs = [{'p': p, 'inicio': round(mp(a), 3), 'fin': round(mp(b), 3)} for p, (a, b) in zip(tok, tm)]
def at(word, n=1):
    k = 0
    for s in subs:
        if re.sub(r'[^\wáéíóúñü]', '', s['p'].lower()) == word:
            k += 1
            if k == n: return s['inicio']
    raise KeyError(word)
T = dict(minutos=at('minutos'), ano=at('año'), L02=at('no'), exag=at('exagerado'), sepa=at('sepa'), paso=at('pasó'), L03=at('en'), suecia=at('suecia'), doce=at('doce'),
         media=at('media'), dosh=at('dos', 2), cuatro=at('cuatro'), grabaron=at('grabaron'), L04=at('tras'), tras=at('tras'), intenso_media=at('tras', 2), nota=at('nota'),
         L05=at('y', 4), dosmin=at('dos', 4), L06=at('porque'), escaner=at('escáner'), olor=at('olor'), encendio=at('encendió'), premios=at('premios'),
         L07=at('no', 3), otro=at('otro', 2), descon=at('desconocido'), humano=at('humano'), L08=at('por', 3), abres=at('abres'), alguien=at('alguien'),
         vevolver=at('ve', 2), mejor=at('mejor'), L09=at('así'), yaya=at('ya'), agachate=at('agáchate'), diez=at('diez'), L10=at('tú'), trabajo=at('trabajo'),
         amigos=at('amigos'), movil=at('móvil'), el=at('él', 2), tiene=at('tiene'), cierre=at('envíaselo'), voz_fin=subs[-1]['fin'], end=END)
json.dump(subs, open(os.path.join(HERE, 'subs.json'), 'w'), ensure_ascii=False); json.dump(T, open(os.path.join(HERE, 'tiempos.json'), 'w'), indent=0)
print({k: round(v, 2) for k, v in T.items()})
print('palabras en 3 s:', sum(1 for s in subs if s['inicio'] < 3.0), 'pps', round(len(subs) / T['voz_fin'], 2))
