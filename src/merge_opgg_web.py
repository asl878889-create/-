#!/usr/bin/env python3
"""用網站抓到的完整海克斯數據（opgg_web_augs.json）取代 opgg_champions.json 裡每個英雄的 augs，
並把網站說明（含數字）併入 opgg_aug_desc.json。之後請重跑 build_augments.py 與 fetch_aug_icons.py。"""
import json
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data"
ch = json.loads((D / "opgg_champions.json").read_text(encoding="utf-8"))
web = json.loads((D / "opgg_web_augs.json").read_text(encoding="utf-8"))
desc = json.loads((D / "opgg_aug_desc.json").read_text(encoding="utf-8"))
n_rep = 0
for key, rows in web.items():
    if key in ch and rows:
        ch[key]["augs"] = [{"name": r["name"], "tier": r["tier"], "perf": r["perf"], "pop": r["pop"]} for r in rows]
        n_rep += 1
    for r in rows:
        d = r.get("desc", "")
        old = desc.get(r["name"], "")
        if d and (not old or d.count("?") < old.count("?")): desc[r["name"]] = d
(D / "opgg_champions.json").write_text(json.dumps(ch, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
(D / "opgg_aug_desc.json").write_text(json.dumps(desc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print("取代", n_rep, "位英雄的海克斯；說明共", len(desc))
