import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.argv = [sys.argv[0]]
import render_dn21 as D
def ts(t): t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60; return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"
out = []; n = 1; ids = [l[0] for l in D.LINEAS]
for k, lid in enumerate(ids):
    ws, starts, pages = D.cap_info(lid); a0 = D.ST[lid]; end = D.ST[ids[k + 1]] if k + 1 < len(ids) else D.TOTAL
    for j, p in enumerate(pages):
        s = a0 + starts[p[0][0]]; e = a0 + starts[pages[j + 1][0][0]] if j + 1 < len(pages) else min(end, D.EN[lid] + .3)
        out.append(f"{n}\n{ts(s)} --> {ts(e)}\n{' '.join(x[1] for x in p)}\n"); n += 1
open(os.path.join(HERE, "la_palabra_que_no_cabia.srt"), "w", encoding="utf-8").write("\n".join(out)); print(n - 1)
