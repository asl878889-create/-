#!/usr/bin/env python3
"""從 OP.GG 抓海克斯說明（含實際數字），依序查英雄直到 opgg_champions.json 出現過的海克斯都有說明。
輸出 data/opgg_aug_desc.json {名稱: 說明}"""
import json, re, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from fetch_opgg import MCP, STR, s
D = Path(__file__).resolve().parent.parent / "data"
ch = json.loads((D / "opgg_champions.json").read_text(encoding="utf-8")); ch.pop("_meta", None)
need = {a["name"] for c in ch.values() for a in c.get("augs", [])}
order = sorted(ch.values(), key=lambda c: -len(c.get("augs", [])))
m = MCP(); out = {}
for c in order:
    if need <= out.keys(): break
    t = m.call("lol_list_aram_augments", {"champion_id": c["id"], "lang": "zh_TW",
               "desired_output_fields": ["data.augments[].{name,desc}"]})
    for n, d in re.findall(r'Augment\(' + STR + ',' + STR + r'\)', t):
        out.setdefault(s(n), s(d))
    print(c["name"], len(out), "/", len(need), flush=True); time.sleep(0.4)
(D / "opgg_aug_desc.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print("缺:", sorted(need - out.keys()))
