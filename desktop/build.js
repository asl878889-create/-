// 打包 Windows 版：複製網頁與資料 → electron packager → 用 resedit 換 exe 圖示 → 壓成 zip
const fs = require("fs");
const path = require("path");
const { execSync } = require("child_process");

const ROOT = path.resolve(__dirname, "..");
const APP = path.join(__dirname, "app");
const DATA = path.join(ROOT, "data");

fs.rmSync(APP, { recursive: true, force: true });
fs.mkdirSync(APP);
const html = fs.readFileSync(path.join(ROOT, "artifact", "index.html"), "utf8");
fs.writeFileSync(path.join(APP, "index.html"), '<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n' + html);
const map = {
  "champions.json": "opgg_champions.json",
  "augments.json": "mayhem_augments.json",
  "notes.json": "notes.json",
  "items.json": "items.json",
  "aug_icons.json": "aug_icons.json",
  "combos.json": "combos.json",
};
for (const [dst, src] of Object.entries(map)) fs.copyFileSync(path.join(DATA, src), path.join(APP, dst));
fs.copyFileSync(path.join(ROOT, "artifact", "icons", "icon-512.png"), path.join(__dirname, "icon.png"));

(async () => {
  const { packager } = require("@electron/packager");
  const out = path.join(__dirname, "dist");
  fs.rmSync(out, { recursive: true, force: true });
  const [dir] = await packager({
    dir: __dirname,
    out,
    name: "MayhemHelper",
    executableName: "大亂鬥助手",
    platform: "win32",
    arch: "x64",
    electronVersion: "33.2.1",
    asar: false, // tesseract 的 worker 與 wasm 需要實體檔案
    overwrite: true,
    ignore: [/^\/dist/, /^\/build\.js$/, /^\/publish_update\.js$/, /^\/\.gitignore$/, /chi_tra\/4\.0\.0\//, /^\/node_modules\/(electron|@electron|resedit|playwright)/],
    win32metadata: { ProductName: "大亂鬥助手", FileDescription: "大亂鬥助手" },
  });

  // 換 exe 圖示與版本資訊（純 JS，不需要 wine）
  const ResEdit = require("resedit");
  const exe = path.join(dir, "大亂鬥助手.exe");
  const pe = ResEdit.NtExecutable.from(fs.readFileSync(exe), { ignoreCert: true });
  const res = ResEdit.NtExecutableResource.from(pe);
  const ico = ResEdit.Data.IconFile.from(fs.readFileSync(path.join(ROOT, "artifact", "icons", "大亂鬥助手.ico")));
  const groups = ResEdit.Resource.IconGroupEntry.fromEntries(res.entries);
  const ids = groups.length ? groups.map((g) => g.id) : [1];
  for (const id of ids) {
    ResEdit.Resource.IconGroupEntry.replaceIconsForResource(res.entries, id, groups.length ? groups.find((g) => g.id === id).lang : 1033, ico.icons.map((i) => i.data));
  }
  const vi = ResEdit.Resource.VersionInfo.fromEntries(res.entries)[0];
  if (vi) {
    vi.setStringValues({ lang: 1033, codepage: 1200 }, { ProductName: "大亂鬥助手", FileDescription: "大亂鬥助手", OriginalFilename: "大亂鬥助手.exe" });
    vi.outputToResourceEntries(res.entries);
  }
  res.outputResource(pe);
  fs.writeFileSync(exe, Buffer.from(pe.generate()));

  fs.writeFileSync(path.join(dir, "使用說明.txt"), fs.readFileSync(path.join(__dirname, "使用說明.txt"), "utf8").replace(/\n/g, "\r\n"));
  const zip = path.join(out, "大亂鬥助手-Windows.zip");
  execSync(`cd "${out}" && zip -qr -9 "${zip}" "${path.basename(dir)}"`);
  console.log("done", zip, (fs.statSync(zip).size / 1e6).toFixed(1) + " MB");
})().catch((e) => { console.error(e); process.exit(1); });
