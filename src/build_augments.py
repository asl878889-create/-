#!/usr/bin/env python3
"""合併海克斯資料 → data/mayhem_augments.json
- 顏色：CommunityDragon（大亂鬥 KIWI 清單），沒有的標 unknown
- 說明：優先用 OP.GG（含實際數字）；其次用遊戲設定檔還原的數字（kiwi_desc.json）；最後才用遊戲原文
- 標籤：src/tag_augments.py 關鍵字判斷，再套用 data/tag_overrides.json"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from tag_augments import tag
D = Path(__file__).resolve().parent.parent / "data"
raw = json.loads((D / "cdragon_augments.json").read_text(encoding="utf-8"))
op = json.loads((D / "opgg_aug_desc.json").read_text(encoding="utf-8"))
kv = json.loads((D / "kiwi_desc.json").read_text(encoding="utf-8"))
gp = json.loads((D / "kiwi_groups.json").read_text(encoding="utf-8"))
ov = {k: v for k, v in json.loads((D / "tag_overrides.json").read_text(encoding="utf-8")).items() if not k.startswith("_")}
def clean(s):
    s = re.sub(r"<br\s*/?>", " ", s); s = re.sub(r"<[^>]+>", "", s); s = re.sub(r"%i:[^%]+%", "", s)
    return re.sub(r"\s+", " ", s).strip()
def fix_q(s):
    """處理剩下的「?」：技能名稱改寫成「指定技能」，其他數字直接拿掉。"""
    s = s.replace("「?」", "「指定技能」").replace("「」", "「指定技能」")
    s = s.replace("?的", "指定技能的"); s = re.sub(r"強化\?", "強化指定技能", s); s = re.sub(r"以\?命中", "以指定技能命中", s)
    s = s.replace("?", "")
    s = re.sub(r"\s*\(\+0% [^)]*\)", "", s)
    return re.sub(r"\s+", " ", s).strip()

def strip_x(s):
    s = re.sub(r"X%", "一定比例的", s); s = re.sub(r"X秒", "幾秒", s)
    s = re.sub(r"\(?X\)?\s?", "", s)
    s = re.sub(r"(傷害量|總傷害量|擊飛敵軍數|撞牆次數|額外命中目標)：\s*", "", s)
    s = re.sub(r"\s+", " ", s).strip(" ，。：")
    return s + "。" if len(re.sub(r"[^\u4e00-\u9fff]", "", s)) >= 4 else ""
out = {}
for a in raw:
    n = a["name"].strip()
    if not n: continue
    cands = [c for c in (clean(op[n]) if n in op else "", kv.get(n, "")) if c]
    if cands:
        best = min(cands, key=lambda c: c.count("?"))   # 缺漏少的優先；同分時 OP.GG 在前
        desc, num = fix_q(best), "?" not in best
    elif a["desc"]: desc, num = strip_x(a["desc"]), False
    else: desc, num = "", False
    out[n] = {"name": n, "tier": a["tier"], "desc": desc, "exact": num}
for n, d in op.items():
    if n not in out: out[n] = {"name": n, "tier": "unknown", "desc": clean(d), "exact": True}
for a in out.values():
    a["tags"] = ov[a["name"]] if a["name"] in ov else tag(a["desc"])
    if a["name"] in gp: a["groups"] = gp[a["name"]]
(D / "mayhem_augments.json").write_text(json.dumps(list(out.values()), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(len(out), "個；有實際數字", sum(a["exact"] for a in out.values()), "；無標籤", sum(not a["tags"] for a in out.values()))
