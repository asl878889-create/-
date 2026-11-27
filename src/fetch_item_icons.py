#!/usr/bin/env python3
"""把 OP.GG 出裝裡出現的裝備（繁中名稱）對到 Data Dragon：下載圖示（data URI）並依官方屬性標籤
轉成與海克斯相同的標籤，輸出 data/items.json  {名稱: {icon, tags}}。"""
import base64, json, re, urllib.request
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data"
UA = {"User-Agent": "mayhem-advisor/1.0"}
MAP = {"SpellDamage": "ap", "Damage": "ad", "AbilityHaste": "cdr", "CooldownReduction": "cdr", "AttackSpeed": "as",
       "OnHit": "onhit", "CriticalStrike": "crit", "Health": "hp", "Armor": "resist", "SpellBlock": "resist",
       "MagicResist": "resist", "LifeSteal": "life", "SpellVamp": "life", "ArmorPenetration": "pen",
       "MagicPenetration": "pen", "NonbootsMovement": "mobi", "Mana": "mana", "ManaRegen": "mana", "Slow": "ctrl"}
def get(u, raw=False):
    r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
    return r if raw else json.loads(r)
v = get("https://ddragon.leagueoflegends.com/api/versions.json")[0]
items = get(f"https://ddragon.leagueoflegends.com/cdn/{v}/data/zh_TW/item.json")["data"]
by_name = {}
for iid, it in items.items():
    if it["name"] not in by_name or (it.get("gold", {}).get("purchasable") and int(iid) < int(by_name[it["name"]])):
        by_name[it["name"]] = iid
ch = json.loads((D / "opgg_champions.json").read_text(encoding="utf-8"))
need = set()
for k, c in ch.items():
    if k == "_meta": continue
    for g in [c.get("starter"), c.get("boots"), c.get("core")] + (c.get("fourth") or []) + (c.get("fifth") or []) + (c.get("sixth") or []):
        if g: need.update(g["items"])
out, miss = {}, []
for n in sorted(need):
    iid = by_name.get(n)
    if not iid: miss.append(n); continue
    it = items[iid]
    tags = sorted({MAP[t] for t in it.get("tags", []) if t in MAP})
    desc = it.get("description", "")
    if re.search(r"燃燒|灼燒", desc): tags.append("dot")
    if re.search(r"治療與護盾|治療和護盾", desc): tags.append("heal")
    png = get(f"https://ddragon.leagueoflegends.com/cdn/{v}/img/item/{iid}.png", raw=True)
    out[n] = {"icon": "data:image/png;base64," + base64.b64encode(png).decode(), "tags": tags}
(D / "items.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(f"版本 {v}：{len(out)} 件裝備，對不到 {len(miss)}：{miss[:20]}")
