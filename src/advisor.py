#!/usr/bin/env python3
"""海克斯大亂鬥助手：讀取 Live Client API 的英雄，列出流派推薦。
用法:
  python3 src/advisor.py              # 自動讀取遊戲中的英雄
  python3 src/advisor.py --champion Teemo [--style shroom_field]
"""
import argparse, json, re, ssl, sys, time, urllib.request
from pathlib import Path

API = "https://127.0.0.1:2999/liveclientdata/allgamedata"
DATA = Path(__file__).resolve().parent.parent / "data"
CACHE = Path.home() / ".cache" / "mayhem-advisor" / "champion_zh_TW.json"
DDRAGON = "https://ddragon.leagueoflegends.com"


def _get(url):
    with urllib.request.urlopen(url, timeout=8) as r:
        return json.load(r)


def champion_index(refresh=False):
    """Riot 官方 Data Dragon：英雄 id -> {name, tags}。快取 7 天，離線時用舊快取。"""
    if CACHE.exists() and not refresh and time.time() - CACHE.stat().st_mtime < 7 * 86400:
        return json.loads(CACHE.read_text(encoding="utf-8"))
    try:
        v = _get(f"{DDRAGON}/api/versions.json")[0]
        raw = _get(f"{DDRAGON}/cdn/{v}/data/zh_TW/champion.json")["data"]
        idx = {k: {"name": c["name"], "tags": c["tags"]} for k, c in raw.items()}
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_text(json.dumps(idx, ensure_ascii=False), encoding="utf-8")
        return idx
    except Exception:
        return json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}


def fetch_live():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False          # Riot 本機自簽憑證，僅限 localhost
    ctx.verify_mode = ssl.CERT_NONE
    with urllib.request.urlopen(API, timeout=3, context=ctx) as r:
        return json.load(r)


def my_champion(game):
    me = game["activePlayer"]
    me_id = me.get("riotId") or me.get("summonerName")
    for p in game["allPlayers"]:
        if (p.get("riotId") or p.get("summonerName")) == me_id:
            raw = p.get("rawChampionName", "")      # game_character_displayname_Teemo
            m = re.search(r"displayname_(.+)$", raw)
            items = [i["displayName"] for i in p.get("items", [])]
            return (m.group(1) if m else p["championName"]), items, me.get("currentGold")
    raise RuntimeError("找不到自己的英雄")


def show(champ, style, items=None, gold=None):
    f = DATA / f"{champ.lower()}.json"
    if not f.exists():
        return show_generic(champ, style, items, gold)
    d = json.loads(f.read_text(encoding="utf-8"))
    print(f"== {d['name_zh']} ({d['champion']}) ==")
    if items is not None:
        print(f"目前裝備: {', '.join(items) or '無'}　金錢: {gold:.0f}")
    print(f"註: {d['data_note']}\n")
    for s in d["playstyles"]:
        if style and s["id"] != style:
            continue
        print(f"■ {s['name_zh']}  [{s['id']}]  {'已驗證' if s['verified'] else '⚠ 未驗證'}")
        print(f"  目標: {s['goal']}")
        for a in s.get("augments_sourced", []):
            print(f"  海克斯: {a['en']}{'/' + a['zh'] if a['zh'] else ''} — {a['why']}")
        for a in s.get("augments_style", []):
            print(f"  海克斯(推測): {a['hint']}")
        have = set(items or [])
        for i in s.get("items_sourced", []):
            print(f"  裝備: {i}{'  ✔已有' if i in have else ''}")
        for i in s.get("items_style", []):
            print(f"  裝備提示: {i}")
        print()


def show_generic(champ, style, items=None, gold=None):
    info = champion_index().get(champ)
    if not info:
        sys.exit(f"找不到 {champ} 的職業資料（Data Dragon 無法連線且無快取）。")
    arche = json.loads((DATA / "archetypes.json").read_text(encoding="utf-8"))
    print(f"== {info['name']} ({champ}) ==  職業: {'/'.join(info['tags'])}")
    if items is not None:
        print(f"目前裝備: {', '.join(items) or '無'}　金錢: {gold:.0f}")
    print("此英雄尚無專屬資料，以下為職業通用建議（⚠ 未驗證）\n")
    for tag in info["tags"]:
        a = arche.get(tag)
        if not a:
            continue
        for s in a["playstyles"]:
            if style and s["id"] != style:
                continue
            print(f"■ [{a['name_zh']}] {s['name_zh']}  [{s['id']}]\n  目標: {s['goal']}")
            print(f"  海克斯方向: {'、'.join(s['augment_hints'])}")
            print(f"  出裝方向: {'、'.join(s['item_hints'])}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--champion")
    ap.add_argument("--style")
    a = ap.parse_args()
    if a.champion:
        return show(a.champion, a.style)
    try:
        champ, items, gold = my_champion(fetch_live())
    except Exception as e:
        sys.exit(f"無法連到遊戲 ({e})。請在對局中執行，或用 --champion Teemo。")
    show(champ, a.style, items, gold)


if __name__ == "__main__":
    main()
