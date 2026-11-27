#!/usr/bin/env python3
"""從遊戲設定檔 (CommunityDragon kiwi.bin.json) 還原大亂鬥海克斯說明的實際數字。
輸出 data/kiwi_desc.json {名稱: 說明}。build_augments.py 在 OP.GG 沒有說明時使用。"""
import json, re, urllib.request
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data"
B = "https://raw.communitydragon.org/latest"
UA = {"User-Agent": "mayhem-advisor/1.0"}
get = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=180))
kiwi = get(f"{B}/game/maps/modespecificdata/kiwi.bin.json")
st = {k.lower(): v for k, v in get(f"{B}/game/zh_tw/data/menu/en_us/lol.stringtable.json")["entries"].items()}
names = {a["id"]: a["name"].strip() for a in json.loads((D / "cdragon_augments.json").read_text(encoding="utf-8"))}

def fmt(x):
    x = round(x, 1)
    return str(int(x)) if x == int(x) else str(x)

STAT = {0: "魔攻", 2: "物攻", 1: "護甲", 4: "生命", 12: "最大生命", 5: "魔防"}

def calc(name, calcs, dv, depth=0):
    """把 GameCalculation 算成文字：常數直接算，隨等級變化寫成「a～b」，屬性加成寫成「(+x% 魔攻)」。"""
    c = calcs.get(name)
    if not c or depth > 3: return None
    if c.get("__type") == "GameCalculationModified":
        base = calc(c.get("mModifiedGameCalculation"), calcs, dv, depth + 1)
        mul = (c.get("mMultiplier") or {}).get("mNumber", 1)
        if base and re.fullmatch(r"[\d.]+", base): return fmt(float(base) * mul)
        return base
    num, rng, extra = 0.0, None, []
    for p in c.get("mFormulaParts", []):
        t = p.get("__type")
        if t == "NumberCalculationPart": num += p.get("mNumber", 0)
        elif t == "NamedDataValueCalculationPart": num += dv.get(p.get("mDataValue", "").lower(), 0)
        elif t == "ByCharLevelInterpolationCalculationPart": rng = (p.get("mStartValue", 0), p.get("mEndValue", 0))
        elif t == "StatByNamedDataValueCalculationPart":
            r = dv.get(p.get("mDataValue", "").lower())
            if r is not None: extra.append(f"(+{fmt(r * 100)}% {STAT.get(p.get('mStat', 0), '屬性')})")
        elif t == "StatByCoefficientCalculationPart":
            extra.append(f"(+{fmt(p.get('mCoefficient', 0) * 100)}% {STAT.get(p.get('mStat', 0), '屬性')})")
        else: return None
    pct = 100 if c.get("mDisplayAsPercent") else 1
    if rng: head = f"{fmt((rng[0] + num) * pct)}～{fmt((rng[1] + num) * pct)}"
    elif num or not extra: head = fmt(num * pct)
    else: head = ""
    return (head + " " + " ".join(extra)).strip()

def resolve(text, dv, calcs):
    def rep(m):
        expr = m.group(1)
        mm = re.fullmatch(r"([A-Za-z0-9_{}]+)(?:\*([\d.]+))?", expr)
        if mm:
            key, mul = mm.group(1), float(mm.group(2) or 1)
            if key.lower() in dv: return fmt(dv[key.lower()] * mul)
            for ck in calcs:
                if ck.lower() == key.lower():
                    v = calc(ck, calcs, dv)
                    if v is not None:
                        return fmt(float(v) * mul) if re.fullmatch(r"[\d.]+", v) else v
        return "?"
    text = re.sub(r"@([^@]+)@", rep, text)
    text = re.sub(r"<br\s*/?>", " ", text); text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"%i:[^%]+%", "", text); text = re.sub(r"\{\{[^}]+\}\}", "", text)
    # 拿掉對局中才更新的計數欄位，例如「傷害量：?」
    text = re.sub(r"\s*[^\s。，]{1,10}：\s*\?", "", text)
    return re.sub(r"\s+", " ", text).strip()

out = {}
for k, a in kiwi.items():
    if not isinstance(a, dict) or a.get("__type") != "AugmentData": continue
    n = names.get(a.get("AugmentNameId"))
    if not n: continue
    spell = (kiwi.get(a.get("RootSpell"), {}) or {}).get("mSpell", {})
    dv = {d["name"].lower(): d["values"][0] for d in spell.get("DataValues", []) if d.get("values")}
    calcs = spell.get("mSpellCalculations", {}) or {}
    for key in (a.get("AugmentTooltipTra"), a.get("DescriptionTra")):
        t = st.get((key or "").lower())
        if t:
            out[n] = resolve(t, dv, calcs); break
# 遊戲內分組（AugmentData.mAugmentTags 位元），推定對應「組合加成」
groups = {}
for k, a in kiwi.items():
    if isinstance(a, dict) and a.get("__type") == "AugmentData" and a.get("mAugmentTags"):
        n = names.get(a.get("AugmentNameId"))
        if n: groups[n] = [1 << b for b in range(16) if a["mAugmentTags"] >> b & 1]
(D / "kiwi_groups.json").write_text(json.dumps(groups, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
(D / "kiwi_desc.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(len(out), "個；仍有未解數字", sum("?" in v for v in out.values()))
