import json, sys, re, os
HERE = os.path.dirname(os.path.abspath(__file__)); WK = sys.argv[1]; TEMPO = float(sys.argv[2]); END = float(sys.argv[3])
w = json.load(open(os.path.join(HERE, '..', 'descargas', 'perro_bosteza', 'voz.json')))
tm = [(x['inicio'], x['fin']) for x in w]; ws = [x['p'] for x in w]
i = ws.index('a'); del ws[i]; del tm[i]
i = ws.index('Ni'); tm[i:i + 2] = [(tm[i][0], tm[i + 1][1])]; ws[i:i + 2] = ['Midieron']
SCRIPT = """Bosteza delante de tu perro. Si él también bosteza… no tiene sueño. Te está copiando. Y lo hace, sobre todo, con quien quiere. En Tokio lo probaron con veinticinco perros: bostezaban mucho más cuando bostezaba su dueño que cuando lo hacía un desconocido. ¿Y si eran nervios? Midieron su corazón: tranquilo. No era estrés. Envíaselo a alguien con perro, para que lo pruebe. En las personas pasa igual: el bostezo se contagia más entre quienes se quieren. Así que no es aburrimiento, ni cansancio. Es su forma de decirte: estoy contigo. Pruébalo hoy: míralo, bosteza despacio… y espera. Y cuéntame en comentarios si te lo devolvió."""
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
T = dict(si=at('si'), tambien=at('también'), sueno=at('sueño'), copiando=at('copiando'), quiere=at('quiere'), L04=at('en'), tokio=at('tokio'), veinticinco=at('veinticinco'),
         bostezaban=at('bostezaban'), cuando2=at('cuando', 2), dueno=at('dueño'), desconocido=at('desconocido'), L06=at('y', 2), midieron=at('midieron'), tranquilo=at('tranquilo'),
         estres=at('estrés'), cta1=at('envíaselo'), alguien=at('alguien'), L08=at('en', 2), contagia=at('contagia'), quieren=at('quieren'), L09=at('así'),
         aburrimiento=at('aburrimiento'), cansancio=at('cansancio'), forma=at('forma'), estoy=at('estoy'), L11=at('pruébalo'), miralo=at('míralo'), bosteza2=at('bosteza', 3),
         espera=at('espera'), cuentame=at('cuéntame'), comentarios=at('comentarios'), devolvio=at('devolvió'), voz_fin=subs[-1]['fin'], end=END)
json.dump(subs, open(os.path.join(HERE, 'subs.json'), 'w'), ensure_ascii=False); json.dump(T, open(os.path.join(HERE, 'tiempos.json'), 'w'), indent=0)
print({k: round(v, 2) for k, v in T.items()})
print('palabras en 3 s:', sum(1 for s in subs if s['inicio'] < 3.0), 'pps', round(len(subs) / T['voz_fin'], 2))
