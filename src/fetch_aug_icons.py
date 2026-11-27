#!/usr/bin/env python3
"""下載所有海克斯圖示（CommunityDragon），輸出 data/aug_icons.json {名稱: data URI}。"""
import base64, json, urllib.request
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data"
B = "https://raw.communitydragon.org/latest/plugins/rcp-be-lol-game-data/global"
UA = {"User-Agent": "mayhem-advisor/1.0"}
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
meta = json.loads(get(f"{B}/zh_tw/v1/cherry-augments.json"))
by_name = {}
for m in meta:
    if m.get("augmentSmallIconPath"): by_name.setdefault(m["nameTRA"].strip(), m["augmentSmallIconPath"])
want = [a["name"] for a in json.loads((D / "mayhem_augments.json").read_text(encoding="utf-8"))]
out, miss = {}, []
for n in want:
    p = by_name.get(n)
    if not p: miss.append(n); continue
    url = f"{B}/default/" + p.replace("/lol-game-data/assets/", "").lower()
    try: out[n] = "data:image/png;base64," + base64.b64encode(get(url)).decode()
    except Exception: miss.append(n)
(D / "aug_icons.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(len(out), "個圖示；缺", len(miss), miss[:20])
