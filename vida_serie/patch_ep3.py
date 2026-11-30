L = open("make_vida_f.py").read().split("\n")
p = open("patch_ep2v3.py").read()
head = p[p.index("HEADER = '''")+len("HEADER = '''"):p.index("T = {}")]
head = head.replace("vida_ep2b","vida_ep3b").replace("DUR = 65.0","DUR = 63.0")
tk = open("ep3_T.txt").read()
HEADER = head + tk
v = open("ep2v3_scenes.py").read()
pre = v[:v.index("# ================= EP2 v3")]
mid = v[v.index("def _lin("):v.index("def scene_base(t):")]
consts = v[v.index("STAGE = 0"):v.index("def _lin(")]
cam = v[v.index("_SH = None"):v.index("def hud(")]
new = open("ep3_new.py").read()
n_help = new.split("def scene_base(t):")[0]
n_rest = "def scene_base(t):" + new.split("def scene_base(t):")[1]
bs_start = n_rest.index("def build_shots():"); hud_start = n_rest.index("def hud(fr, t):")
asm = pre + consts + mid + n_help + n_rest[:bs_start] + n_rest[bs_start:hud_start] + cam + n_rest[hud_start:]
out = L[:24] + HEADER.split("\n") + L[115:1099] + asm.split("\n") + L[1309:]
open("make_ep3.py","w").write("\n".join(out))
