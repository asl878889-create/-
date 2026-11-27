// 產生自動更新用的檔案：node publish_update.js <更新儲存庫路徑> [版本] [說明]
// 先跑 node build.js，再用這支把 resources/app（不含 node_modules）複製到更新儲存庫並寫 manifest.json
const fs = require("fs");
const path = require("path");
const crypto = require("crypto");

const [, , repo, version, notes] = process.argv;
if (!repo) { console.error("用法：node publish_update.js <更新儲存庫路徑> [版本] [說明]"); process.exit(1); }
const SRC = path.join(__dirname, "dist", "MayhemHelper-win32-x64", "resources", "app");
const OUT = path.join(repo, "files");
fs.rmSync(OUT, { recursive: true, force: true });

const files = {};
(function walk(dir, rel) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const r = rel ? rel + "/" + e.name : e.name;
    if (r === "node_modules") continue;
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walk(p, r);
    else {
      const buf = fs.readFileSync(p);
      files[r] = crypto.createHash("sha256").update(buf).digest("hex");
      fs.mkdirSync(path.join(OUT, path.dirname(r)), { recursive: true });
      fs.writeFileSync(path.join(OUT, r), buf);
    }
  }
})(SRC, "");

const man = { version: version || fs.readFileSync(path.join(__dirname, "version.txt"), "utf8").trim(), notes: notes || "", files };
fs.writeFileSync(path.join(repo, "manifest.json"), JSON.stringify(man, null, 1));
console.log("manifest", man.version, Object.keys(files).length, "files");
