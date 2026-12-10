import json
M = {"A3_cama": ("curios", "sea,", "curiosea,"), "N4_sobre": ("de", "prisa", "deprisa"), "N10_tira": ("se", "ve.", "cede.")}
for lid, (a, b, n) in M.items():
    p = f"voz_dn14/{lid}.json"; j = json.load(open(p)); ws = j["words"] if isinstance(j, dict) else j
    for i in range(len(ws) - 1):
        if ws[i]["p"] == a and ws[i + 1]["p"] == b and not (lid == "N10_tira" and i < 8):
            ws[i] = {"p": n, "inicio": ws[i]["inicio"], "fin": ws[i + 1]["fin"]}; del ws[i + 1]; break
    json.dump(j, open(p, "w"), ensure_ascii=False)
    print(lid, len(ws))
