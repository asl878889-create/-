# 打卡紀錄

單檔 PWA（`index.html`），資料存 localStorage，設定頁可改時薪／加給／班表，可匯出匯入 JSON。規格見 `SPEC.md`。

介面：`@master/ui` 2.4.0（MIT, Aoyue Design LLC.）精簡後嵌在 `<style id="mui">`。
改了 class 後重建：`mkdir /tmp/mui && cd /tmp/mui && npm i @master/ui@2.4.0 purgecss && cp <repo>/tools/build-mui.mjs . && node build-mui.mjs <repo>/index.html`
