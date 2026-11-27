#!/usr/bin/env python3
"""從 OP.GG 網站的海克斯大亂鬥頁面抓「完整」海克斯數據（含評級 0～2，資料介面只給 3～5）。
https://op.gg/zh-tw/lol/modes/aram-mayhem/<英雄>/augments
輸出 data/opgg_web_augs.json {英雄KEY: [{name, tier, perf, pop, desc}]}。每頁間隔 1 秒。
用法: python3 src/fetch_opgg_web.py [英雄KEY ...]"""
import json, re, sys, time, urllib.request, urllib.error
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data"
OUT = D / "opgg_web_augs.json"
UA = {"User-Agent": "Mozilla/5.0 (mayhem-advisor/1.0)", "Accept-Language": "zh-TW"}
PAT = re.compile(r'\{\\"id\\":(\d+),\\"tier\\":(\d+),\\"performance\\":([\d.]+),\\"popular\\":([\d.]+),\\"name\\":\\"((?:[^"\\]|\\\\.)*?)\\"(.*?)\}')
def unesc(x):
    try: return json.loads('"' + x.replace('\\\\', '\\') + '"')
    except Exception: return x
def page(slug):
    url = f"https://op.gg/zh-tw/lol/modes/aram-mayhem/{slug}/augments"
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode("utf-8")
def parse(html):
    out = {}
    for m in PAT.finditer(html):
        name = unesc(m[5]); tip = re.search(r'\\"tooltip\\":\\"((?:[^"\\]|\\\\.)*?)\\"', m[6])
        out[name] = {"name": name, "tier": int(m[2]), "perf": float(m[3]), "pop": float(m[4]),
                     "desc": unesc(tip[1]) if tip else ""}
    return list(out.values())
def slugs(key):
    k = key.lower()
    return list(dict.fromkeys([k, {"monkeyking": "wukong", "nunu": "nunu", "renata": "renata"}.get(k, k)]))
def main():
    ch = json.loads((D / "opgg_champions.json").read_text(encoding="utf-8")); ch.pop("_meta", None)
    only = {a.lower() for a in sys.argv[1:]}
    data = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for i, key in enumerate(sorted(ch)):
        if only and key.lower() not in only: continue
        rows = []
        for sl in slugs(key):
            try:
                rows = parse(page(sl))
                if rows: break
            except urllib.error.HTTPError as e:
                print("  ", sl, e.code)
            time.sleep(1)
        data[key] = rows
        print(f"[{i+1}/{len(ch)}] {ch[key]['name']} {len(rows)}", flush=True)
        time.sleep(1)
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("寫入", OUT)
if __name__ == "__main__":
    main()
