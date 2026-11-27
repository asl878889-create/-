# 海克斯大亂鬥助手

選好英雄後，依「想玩的流派」推薦海克斯與出裝。
- 資料：`data/<champion>.json`（流派 → 海克斯／出裝優先順序）
- 計畫：透過 Riot Live Client API (https://127.0.0.1:2999) 自動讀取英雄與已購裝備

## 用法
```bash
python3 src/advisor.py                      # 對局中：自動讀取你的英雄
python3 src/advisor.py --champion Ahri      # 手動指定
python3 src/advisor.py --champion Teemo --style shroom_field
```
- 任何英雄都能用：有 `data/<英雄>.json` 就用專屬資料，否則依 Data Dragon 職業標籤套用 `data/archetypes.json` 通用模板。
- 英雄清單／職業從 Riot Data Dragon 取得並快取 7 天。
- 通用模板與標示「未驗證」的內容尚未在遊戲內驗證，歡迎自行修正。

## 海克斯資料
- `python3 src/fetch_augments.py`：從 CommunityDragon 重新抓大亂鬥（KIWI）海克斯的繁中名稱、顏色、效果文字，輸出 `data/mayhem_augments.json`。改版後執行一次即可。
- `src/tag_augments.py`：依效果文字關鍵字自動標籤（大絕加速、技能加速、魔攻⋯⋯），規則可自行調整。
- `artifact/index.html`：逐輪選擇工具頁面，讀取同目錄的 `augments.json`。

## OP.GG 數據（英雄專屬推薦）
- `python3 src/fetch_opgg.py`：透過 OP.GG 官方 MCP 介面抓全部英雄的大亂鬥海克斯表現與 ARAM 出裝 → `data/opgg_champions.json`（約 3 分鐘）
- `python3 src/check_opgg.py`：加上抓取日期並檢查海克斯名稱對應
- `python3 src/fetch_item_icons.py`：從 Data Dragon 下載出裝用到的裝備圖示 → `data/item_icons.json`
- `data/notes.json`：英雄特殊玩法備註（手動維護）

## 海克斯說明與圖示（重建順序）
1. `python3 src/fetch_augments.py` → `data/cdragon_augments.json`（清單、顏色、原文）
2. `python3 src/fetch_opgg_aug_desc.py` → `data/opgg_aug_desc.json`（OP.GG 說明，含數字）
3. `python3 src/fetch_kiwi_values.py` → `data/kiwi_desc.json`（從遊戲設定檔還原數字）
4. `python3 src/build_augments.py` → `data/mayhem_augments.json`（合併；標籤錯誤寫進 `data/tag_overrides.json`）
5. `python3 src/fetch_aug_icons.py` → `data/aug_icons.json`（點選用的海克斯圖示）

## 桌面版發佈更新

桌面版會從公開儲存庫 `asl878889-create/mayhem-helper-updates` 自動更新：

```bash
cd desktop && node build.js && node publish_update.js ../../mayhem-helper-updates "版本" "說明"
```

然後在 mayhem-helper-updates 提交並推送到 main。
