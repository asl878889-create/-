#!/usr/bin/env python3
"""把 OP.GG 出裝裡出現的裝備（繁中名稱）對到 Data Dragon，下載圖示並轉成 data URI，輸出 data/item_icons.json。"""
import base64, json, urllib.request
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data"
UA = {"User-Agent": "mayhem-advisor/1.0"}
def get(u, raw=False):
    r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
    return r if raw else json.loads(r)
v = get("https://ddragon.leagueoflegends.com/api/versions.json")[0]
items = get(f"https://ddragon.leagueoflegends.com/cdn/{v}/data/zh_TW/item.json")["data"]
by_name = {}
for iid, it in items.items():
    # 同名多筆時取有在商店販售、id 較小者
    if it["name"] not in by_name or (it.get("gold", {}).get("purchasable") and int(iid) < int(by_name[it["name"]])):
        by_name[it["name"]] = iid
ch = json.loads((D / "opgg_champions.json").read_text(encoding="utf-8"))
need = set()
for k, c in ch.items():
    if k == "_meta": continue
    for g in [c.get("starter"), c.get("boots"), c.get("core")] + (c.get("fourth") or []):
        if g: need.update(g["items"])
out, miss = {}, []
for n in sorted(need):
    iid = by_name.get(n)
    if not iid: miss.append(n); continue
    png = get(f"https://ddragon.leagueoflegends.com/cdn/{v}/img/item/{iid}.png", raw=True)
    out[n] = "data:image/png;base64," + base64.b64encode(png).decode()
(D / "item_icons.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(f"版本 {v}：{len(out)} 個圖示，對不到 {len(miss)}：{miss[:20]}")
