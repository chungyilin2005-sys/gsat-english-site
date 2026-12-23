// 把 vocab-a.html 的 RAW_WORDS 寫成 vocab-a-list.html（A 級 244 字總表）裡的靜態表格。
// 總表的單字直接寫在 HTML 裡、不靠 JavaScript 產生，搜尋引擎才讀得到；所以資料改了要重跑這支程式。
// 用法（在 gsat-english-site 資料夾內執行）：
//   node tools/build-a-list.js check   只比對總表和 vocab-a.html 是否一致，不一致時結束碼為 1
//   node tools/build-a-list.js apply   重寫總表
// 只改 <!-- LIST:START --> 和 <!-- LIST:END --> 之間（週次連結與表格），頁面其他部分不動。
// 順序：母檔 → vocab-quiz → tools/sync-ab-from-quiz.js apply → 本程式 apply。
const fs = require('fs');
const path = require('path');
const mode = process.argv[2];
if (!['check', 'apply'].includes(mode)) { console.log('用法：node tools/build-a-list.js check|apply'); process.exit(1); }
const SITE = path.resolve(__dirname, '..');
const OUT = path.join(SITE, 'vocab-a-list.html');
const MARK = 'const RAW_WORDS = ';
const START = '<!-- LIST:START -->', END = '<!-- LIST:END -->';

const src = fs.readFileSync(path.join(SITE, 'vocab-a.html'), 'utf8');
const i = src.indexOf(MARK) + MARK.length;
const words = JSON.parse(src.slice(i, src.indexOf('];', i) + 1));
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

const weeks = [...new Set(words.map(r => r[15]))];
const row = ([rank, word, pos, level, zh, family, recent, early, ast, correct, distractor, total, score, sources, sentence]) =>
  `<tr><td>${rank}</td><th scope="row" lang="en">${esc(word)}</th><td>${esc(pos)}</td><td>${level}</td>` +
  `<td><b>${esc(zh)}</b>${family ? `<small>同字族：${esc(family)}</small>` : ''}</td>` +
  `<td>${esc(sentence)}<small>出處：${esc(sources)}</small></td>` +
  [recent, early, ast, correct, distractor, total, score].map(n => `<td>${n}</td>`).join('') + '</tr>';

const html = `
<nav class="weeks" aria-label="跳到週次">${weeks.map(w => `<a href="#week-${w}">第 ${w} 週</a>`).join('')}</nav>
<table>
<caption>學測英文 A 級必背 ${words.length} 字，依考頻積分由高到低</caption>
<thead><tr><th scope="col">排名</th><th scope="col">單字</th><th scope="col">詞性</th><th scope="col">級別</th><th scope="col">中文</th><th scope="col">歷屆例句</th><th scope="col">近5年<wbr>學測</th><th scope="col">前5年<wbr>學測</th><th scope="col">指考<wbr>場次</th><th scope="col">正解<wbr>次數</th><th scope="col">干擾<wbr>選項</th><th scope="col">總出現</th><th scope="col">積分</th></tr></thead>
${weeks.map(w => {
    const list = words.filter(r => r[15] === w);
    return `<tbody id="week-${w}">\n<tr class="wk"><th colspan="13" scope="rowgroup">第 ${w} 週（${list.length} 字）</th></tr>\n${list.map(row).join('\n')}\n</tbody>`;
  }).join('\n')}
</table>
`;

const page = fs.readFileSync(OUT, 'utf8').replace(/\r\n/g, '\n');
const a = page.indexOf(START), b = page.indexOf(END);
if (a < 0 || b < a) { console.log('vocab-a-list.html 裡找不到 LIST 標記，已中止'); process.exit(1); }
const next = page.slice(0, a + START.length) + html + page.slice(b);
const same = next === page;
if (mode === 'apply' && !same) fs.writeFileSync(OUT, next);
console.log(`${words.length} 字、${weeks.length} 週：` + (same ? '總表和 vocab-a.html 一致' : mode === 'apply' ? '已重寫總表' : '總表和 vocab-a.html 不一致，請執行 apply'));
if (mode === 'check' && !same) process.exit(1);
