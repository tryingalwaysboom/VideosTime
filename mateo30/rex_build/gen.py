import sys, shutil
B = "/mnt/project-files/mateo-rex/donde-esta-rex/build/"
M = "/home/claude/videostime/mateo30/"
head = open(B + "head.py").read(); sec = open(B + "rex1_section.py").read(); t = open(M + "render_d228.py").read()
head = head.replace('fin = T >= T_FINAL; cy, cx, maxw = (1110, 478, 800) if fin else (1372, 540, 900)',
                    'fin = T >= T_FINAL; cy, cx, maxw = (1110, 478, 800) if fin else (CAPY.get(CUR_SC[0], 1372), 540, 900)')
tail = t[t.index("SC.sort(key=lambda x: x[0])"):].replace('IMPACTS = [.03, WW("L08", "vienes") + .05]', 'IMPACTS = [.03, WW("L05", "volteada") + .05]')
tail = tail.replace("    draw_hud(c, T); draw_caption(c, T)", "    CUR_SC[0] = SCENES[idx - 1][1].__name__ if idx > 0 and (T - t0) / TW < .5 and t0 not in SUAVES else fn.__name__; draw_hud(c, T); draw_caption(c, T)")
assert "CUR_SC[0] = " in tail and "CAPY.get" in head
open(M + "render_drex1.py", "w").write(head + "\n" + sec + "\n" + tail)
