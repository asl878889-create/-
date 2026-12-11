// 把 @master/ui 的 standalone.css 精簡成 index.html 用到的部分，嵌回 <style id="mui">。
// 用法：mkdir /tmp/mui && cd /tmp/mui && npm i @master/ui@2.4.0 purgecss && node <repo>/tools/build-mui.mjs <repo>/index.html
import { PurgeCSS } from 'purgecss';
import fs from 'node:fs';
const file = process.argv[2];
const html = fs.readFileSync(file, 'utf8');
const [res] = await new PurgeCSS().purge({
  content: [{ raw: html.replace(/<style id="mui">[\s\S]*?<\/style>/, ''), extension: 'html' }],
  css: ['node_modules/@master/ui/dist/standalone.css'],
  keyframes: false, variables: false, fontFace: false,
  safelist: { standard: [/^select/, /^btn/, /^badge/, /^card/, /^input/, /^field/] },
});
const css = res.css.replace(/\/\*[\s\S]*?\*\//g, (m) => (m.startsWith('/*!') ? m : '')).replace(/\n\s*\n/g, '\n');
fs.writeFileSync(file, html.replace(/<style id="mui">[\s\S]*?<\/style>/, () => `<style id="mui">${css}</style>`));
console.log('mui css bytes', css.length);
