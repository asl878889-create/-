#!/usr/bin/env python3
"""加上抓取日期，並檢查 OP.GG 海克斯名稱是否都能對到 data/mayhem_augments.json。"""
import json, datetime, collections
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data"
ch = json.loads((D / "opgg_champions.json").read_text(encoding="utf-8"))
aug = {a["name"] for a in json.loads((D / "mayhem_augments.json").read_text(encoding="utf-8"))}
ch.pop("_meta", None)
miss = collections.Counter(a["name"] for c in ch.values() for a in c.get("augs", []) if a["name"] not in aug)
errs = {k: (v.get("error") or v.get("build_error")) for k, v in ch.items() if v.get("error") or v.get("build_error")}
ch["_meta"] = {"fetched": datetime.date.today().isoformat(), "source": "OP.GG MCP"}
(D / "opgg_champions.json").write_text(json.dumps(ch, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print("英雄", len(ch) - 1, "錯誤", len(errs), list(errs.items())[:5])
print("對不到的海克斯名稱", len(miss), miss.most_common(15))
