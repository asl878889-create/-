#!/usr/bin/env python3
"""依效果文字的關鍵字替海克斯加標籤（繁中客戶端用語）。用法: python3 src/tag_augments.py data/mayhem_augments.json"""
import json, re, sys
KW = {
 "ap":    r"魔攻|法術強度|適性之力|適性傷害",
 "ad":    r"物攻|攻擊力|適性之力|適性傷害",
 "as":    r"攻速|攻擊速度",
 "crit":  r"暴擊",
 "onhit": r"普攻|攻擊特效|命中特效",
 "cdr":   r"(?<!召喚師)(?<!道具)(?<!大絕)(?<!雪球獲得X)技能加速|技能急速|(?<!道具)技能的?冷卻時間|縮短冷卻時間",
 "hp":    r"(增加|獲得|提升).{0,8}(最大|額外)?生命(?!的)",
 "resist":r"(增加|獲得|提升).{0,10}(護甲|魔防|魔抗|物防|雙抗)",
 "heal":  r"治療|護盾|回復.{0,4}生命",
 "trap":  r"召喚物|陷阱|蘑菇|守衛",
 "dot":   r"燃燒|中毒|每秒造成|持續造成",
 "pen":   r"穿透|破甲|法穿|物理致命|防禦削弱|削弱.{0,8}(防禦|護甲|物防|魔防)",
 "mobi":  r"跑速|移動速度|衝刺|位移",
 "life":  r"吸血|全能吸血",
 "ulthaste": r"大絕加速|大絕技能加速|重置其冷卻|返還.*大絕.*冷卻",
 "noult": r"無法使用大絕",
 "ult":   r"大絕|終極技",
 "mana":  r"魔力|法力",
 "ctrl":  r"暈眩|緩速|控場|擊飛|禁錮|恐懼|魅惑",
}
def tag(desc):
    return [k for k, p in KW.items() if re.search(p, desc or "")]
if __name__ == "__main__":
    f = sys.argv[1]
    data = json.load(open(f, encoding="utf-8"))
    for a in data:
        a["tags"] = tag(a["desc"])
    json.dump(data, open(f, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    from collections import Counter
    c = Counter(t for a in data for t in a["tags"])
    print(len(data), "untagged:", sum(1 for a in data if not a["tags"]), dict(c.most_common()))
