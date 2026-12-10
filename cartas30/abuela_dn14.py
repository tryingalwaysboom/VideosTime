# Abuela Pilar tierna (variante del sprite de mateo-pov: cejas suaves, ojos abiertos, sonrisa) -> layers_dn14/
import os, re, sys, inspect
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.join(HERE, "..", "mateo-pov"); sys.path.insert(0, MP)
import art
src = inspect.getsource(art.abuela)
src = re.sub(r"    # cejas levantadas.*?\n    b \+= '<path d=\"M318 300[^\n]*\n", "    b += '<path d=\"M320 304 Q350 292 382 300\" stroke=\"#9a9aa6\" stroke-width=\"11\" fill=\"none\" stroke-linecap=\"round\"/><path d=\"M420 300 Q452 292 484 304\" stroke=\"#9a9aa6\" stroke-width=\"11\" fill=\"none\" stroke-linecap=\"round\"/>'\n", src, flags=re.S)
src = re.sub(r"    b \+= '<path d=\"M326 342[^\n]*\n    b \+= '<path d=\"M428 342[^\n]*\n", "", src)
src = src.replace('<path d="M366 466 Q400 452 434 466" stroke="#9a2a3a" stroke-width="9" fill="none" stroke-linecap="round"/>', '<path d="M364 458 Q400 488 436 458" stroke="#9a2a3a" stroke-width="9" fill="none" stroke-linecap="round"/>')
src = src.replace("def abuela(", "def abuela_t(")
ns = dict(art.__dict__); exec(src, ns)
from playwright.sync_api import sync_playwright
OUT = os.path.join(HERE, "layers_dn14"); os.makedirs(OUT, exist_ok=True)
with sync_playwright() as p:
    br = p.chromium.launch()
    for name, hab in (("abuela_t", False), ("abuela_t_hab", True)):
        s = ns["abuela_t"](hab); w, h = map(int, re.search(r'width="(\d+)" height="(\d+)"', s).groups())
        pg = br.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        hp = os.path.join(OUT, "_t.html"); open(hp, "w").write(f"<html><head><style>html,body{{margin:0;background:transparent;overflow:hidden}}</style></head><body>{s}</body></html>")
        pg.goto("file://" + hp); pg.wait_for_timeout(150); pg.screenshot(path=os.path.join(OUT, name + ".png"), omit_background=True); pg.close(); print("ok", name)
    br.close()
os.remove(os.path.join(OUT, "_t.html"))
