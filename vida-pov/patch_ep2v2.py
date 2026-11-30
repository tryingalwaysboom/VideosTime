L = open("make_vida_f.py").read().split("\n")
HEADER = '''VD = "/home/claude/videostime/descargas/vida_ep2b/"
OUT = "/home/claude/vida/"
RAW = json.load(open(VD + "voz.json"))
RAW_DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VD + "voz.mp3"],
                               capture_output=True, text=True).stdout)
GAP = 0.5
SEGS = [(0.0, RAW_DUR)]
SEG_OUT = [0.0]
OFF = 0.0
VOICE_END = RAW_DUR
DUR = 65.0


def remap(t):
    return t


WORDS = []
for w in RAW:
    nw = dict(w)
    nw["inicio"] = max(0.0, w["inicio"] - 0.1)
    nw["fin"] = w["fin"] - 0.04
    if nw["fin"] < nw["inicio"] + 0.08:
        nw["fin"] = nw["inicio"] + 0.08
    WORDS.append(nw)


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if c.isalnum() and unicodedata.category(c) != "Mn")


def at(word, nth=1, after=0.0):
    n = 0
    for w in WORDS:
        if w["inicio"] >= after and norm(w["p"]) == norm(word):
            n += 1
            if n == nth:
                return w["inicio"]
    raise KeyError(word)


T = {}
T["nina"] = at("nina")
T["vos1"] = at("vosotros")
T["nombre1"] = at("nombre")
T["encontre"] = at("encontre")
T["vosotros"] = at("vosotros", after=5)
T["dia"] = at("dia")
T["anoche1"] = at("anoche")
T["lloraba"] = at("lloraba")
T["cante"] = at("cante")
T["cayo"] = at("cayo")
T["miro"] = at("miro")
T["rio"] = at("rio")
T["primera"] = at("primera")
T["ahi"] = at("ahi")
T["llamando"] = at("llamando")
T["reconoce"] = at("reconoce")
T["nombre2"] = at("nombre", after=30)
T["tengo"] = at("tengo")
T["luna1"] = at("luna", 1)
T["alma1"] = at("alma", 1)
T["raro"] = at("raro")
T["luna2"] = at("luna", 2)
T["alma2"] = at("alma", 2)
T["signif"] = at("significa")
T["anoche2"] = at("anoche", 2)
T["pecho"] = at("pecho")
T["pierde"] = at("pierde")
T["equiv"] = at("equivocarme")
T["este"] = at("este", after=55)
T["colegio"] = at("colegio")
T["boda"] = at("boda")
T["ultimo"] = at("ultimo", after=59)
T["tu"] = at("tu", after=60.5)
T["decides"] = at("decides")
T["coment"] = at("comenta")
T["luna3"] = at("luna", 3)
T["alma3"] = at("alma", 3)
'''
NEW = open("ep2v2_scenes.py").read()
out = L[:24] + HEADER.split("\n") + L[115:1099] + NEW.split("\n") + L[1309:]
open("make_ep2v2.py", "w").write("\n".join(out))
