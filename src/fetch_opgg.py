#!/usr/bin/env python3
"""透過 OP.GG 官方 MCP 介面 (https://mcp-api.op.gg/mcp) 抓所有英雄的大亂鬥海克斯表現與 ARAM 出裝。
輸出 data/opgg_champions.json。用法: python3 src/fetch_opgg.py [英雄KEY ...]"""
import json, re, sys, time, urllib.request
from pathlib import Path

URL = "https://mcp-api.op.gg/mcp"
APP = "mayhem-advisor/1.0"
OUT = Path(__file__).resolve().parent.parent / "data" / "opgg_champions.json"
STR = r'"((?:[^"\\]|\\.)*)"'
H = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream", "User-Agent": APP}

class MCP:
    def __init__(self):
        self.sid = None; self.n = 0
        r = self._post({"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {
            "protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "mayhem-advisor", "version": "1.0"}}}, raw=True)
        self.sid = r.headers.get("mcp-session-id")
        self._post({"jsonrpc": "2.0", "method": "notifications/initialized"})
    def _post(self, body, raw=False):
        h = dict(H)
        if self.sid: h["mcp-session-id"] = self.sid
        req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers=h, method="POST")
        r = urllib.request.urlopen(req, timeout=90)
        if raw: return r
        txt = r.read().decode("utf-8")
        if txt.startswith("event:") or txt.startswith("data:"):
            txt = "\n".join(l[5:] for l in txt.splitlines() if l.startswith("data:"))
        return json.loads(txt) if txt.strip() else None
    def call(self, name, args):
        self.n += 1
        args = dict(args, client_app=APP)
        d = self._post({"jsonrpc": "2.0", "id": self.n, "method": "tools/call", "params": {"name": name, "arguments": args}})
        if "error" in d: raise RuntimeError(d["error"]["message"])
        return d["result"]["content"][0]["text"]

def s(x): return json.loads('"' + x + '"')

def champions(m):
    """英雄清單與數字 ID 來自 Riot 官方 Data Dragon（繁中）。"""
    def get(u):
        return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": APP}), timeout=60))
    v = get("https://ddragon.leagueoflegends.com/api/versions.json")[0]
    d = get(f"https://ddragon.leagueoflegends.com/cdn/{v}/data/zh_TW/champion.json")["data"]
    return [{"id": int(c["key"]), "key": k, "name": c["name"], "tags": c["tags"]} for k, c in d.items()]

def augments(m, cid):
    t = m.call("lol_list_aram_augments", {"champion_id": cid, "lang": "zh_TW",
               "desired_output_fields": ["data.augments[].{id,name,tier,performance,popular}"]})
    return [{"name": s(n), "perf": float(p), "pop": float(q)}
            for n, p, q in re.findall(r'Augment\(\d+,' + STR + r',\d+,([\d.]+),([\d.]+)\)', t)]

def build(m, key):
    t = m.call("lol_get_champion_analysis", {"game_mode": "aram", "position": "mid", "champion": key, "lang": "zh_TW",
               "desired_output_fields": ["data.summary.average_stats.{play,win_rate}",
                                         "data.core_items.{ids_names[],pick_rate,play,win}",
                                         "data.boots.{ids_names[],pick_rate,play,win}",
                                         "data.starter_items.{ids_names[],pick_rate,play,win}",
                                         "data.fourth_items[].{ids_names[],pick_rate,play,win}",
                                         "data.fifth_items[].{ids_names[],pick_rate,play,win}",
                                         "data.sixth_items[].{ids_names[],pick_rate,play,win}"]})
    st = re.search(r'AverageStats\((\d+),([\d.]+)\)', t)
    G = r'CoreItems\((\[[^\]]*\]),(\d+),(\d+),[\d.]+\)'
    grp = lambda x: {"items": json.loads(x[0]), "play": int(x[1]), "win": int(x[2])}
    out = {"games": int(st[1]) if st else 0, "wr": float(st[2]) if st else None}
    # 輸出順序：core, boots, starter（單一），之後依序是 fourth/fifth/sixth 三個 [...] 清單
    head = re.split(r',\[', t, maxsplit=1)
    singles = re.findall(G, head[0])
    for k, g in zip(["core", "boots", "starter"], singles): out[k] = grp(g)
    lists = re.findall(r'\[((?:CoreItems\([^()]*\),?)+)\]', t)
    for k, l in zip(["fourth", "fifth", "sixth"], lists): out[k] = [grp(g) for g in re.findall(G, l)]
    return out

def main():
    m = MCP()
    champs = champions(m)
    only = {k.upper() for k in sys.argv[1:]}
    data = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() and only else {}
    for i, c in enumerate(champs):
        if only and c["key"].upper() not in only: continue
        entry = {"id": c["id"], "key": c["key"], "name": c["name"], "tags": c["tags"]}
        try:
            entry["augs"] = augments(m, c["id"]); time.sleep(0.4)
        except Exception as e:
            entry["error"] = "augments: " + str(e)[:150]
        snake = re.sub(r"(?<=[a-z])(?=[A-Z])", "_", c["key"]).upper()
        for key in dict.fromkeys([snake, c["key"].upper()]):
            try:
                entry.update(build(m, key)); time.sleep(0.4); break
            except Exception as e:
                entry["build_error"] = f"{key}: " + str(e)[:150]
        if "core" in entry: entry.pop("build_error", None)
        data[c["key"]] = entry
        print(f"[{i+1}/{len(champs)}] {c['name']} 海克斯 {len(entry.get('augs', []))} 場數 {entry.get('games')} {entry.get('error','')}", flush=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("寫入", OUT, len(data), "位英雄")

if __name__ == "__main__":
    main()
