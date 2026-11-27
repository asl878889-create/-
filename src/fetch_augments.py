#!/usr/bin/env python3
"""從 CommunityDragon 抓海克斯大亂鬥 (KIWI) 海克斯：繁中名稱、顏色、效果文字，輸出 data/cdragon_augments.json（再由 build_augments.py 合併）。
用法: python3 src/fetch_augments.py   （約下載 33MB 字串表）"""
import json, re, sys, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from tag_augments import tag

BASE = "https://raw.communitydragon.org/latest"
GD = f"{BASE}/plugins/rcp-be-lol-game-data/global/zh_tw/v1"
OUT = Path(__file__).resolve().parent.parent / "data" / "cdragon_augments.json"
RARITY = {"kSilver": "silver", "kGold": "gold", "kPrismatic": "prism"}

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "mayhem-advisor/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)

def clean(s):
    s = re.sub(r"<br\s*/?>", " ", s); s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"%i:[^%]+%", "", s); s = re.sub(r"@[^@]+@", "X", s); s = re.sub(r"\{\{[^}]+\}\}", "", s)
    return re.sub(r"\s+", " ", s).strip()

def main():
    lists = {l["modeName"]: [p.split("/")[-1] for p in l["augmentList"]] for l in get(f"{GD}/augment-lists.json")}
    meta = {a["augmentNameId"]: a for a in get(f"{GD}/cherry-augments.json")}
    st = get(f"{BASE}/game/zh_tw/data/menu/en_us/lol.stringtable.json")["entries"]
    def find(x):
        # 大亂鬥自己的說明優先；沒有時沿用競技場 (cherry) 的說明，數值可能不同
        for pre, src in (("kiwi_", "kiwi"), ("kiwi_aram_", "kiwi"), ("kiwi_augment_", "kiwi"), ("cherry_", "cherry")):
            for suf in ("tooltip", "tooltipsummary", "summary"):
                v = st.get(f"{pre}{x}_{suf}")
                if v and clean(v):
                    return clean(v), src
        return "", ""
    out = []
    for i in lists["KIWI"]:
        m = meta[i]
        desc, src = find(re.sub(r"^aram_", "", i.lower()))
        out.append({"id": i, "name": m["nameTRA"], "tier": RARITY[m["rarity"]], "desc": desc, "src": src, "tags": tag(desc)})
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(out)} 個海克斯 → {OUT}；無說明 {sum(not a['desc'] for a in out)} 個")

if __name__ == "__main__":
    main()
