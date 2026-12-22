// 把 vocab-quiz 儲存庫的 A、B 級題庫（詞性、同字族、例句）同步到 vocab-a.html、vocab-b.html。
// 用法（在 gsat-english-site 資料夾內執行）：
//   node tools/sync-ab-from-quiz.js check <vocab-quiz 資料夾>   只比對，列出會改幾處；同字族逐字列出
//   node tools/sync-ab-from-quiz.js apply <vocab-quiz 資料夾>   寫入兩個頁面
// 只改 RAW_WORDS 裡每個字的詞性（第 3 欄）、同字族（第 6 欄）與例句（第 15 欄）；排名、考頻、週次等欄位不動。
// 同字族取自題庫「解析」裡的「同字族：…。」（由母檔同字族欄產生）。頁面原有的級別標記如 (4)＊ 會保留；
// 題庫新增的同字族沒有級別資料，只寫入單字，並在輸出標「沒有級別標記」提醒補上。
// 單字清單必須與 data/A.json、data/B.json 一致，否則會中止。
const fs = require('fs');
const mode = process.argv[2];
const QUIZ = process.argv[3];
if (!['check', 'apply'].includes(mode) || !QUIZ) { console.log(process.argv[1], '← 請看檔案開頭的用法'); process.exit(1); }
const path = require('path');
const SITE = path.resolve(__dirname, '..');
const strip = s => (s || '').replace(/\*\*/g, '');
const MARK = 'const RAW_WORDS = ';
const splitFam = s => (s || '').split('、').map(x => x.trim()).filter(Boolean);
const bareFam = s => s.replace(/\(\d+\)|＊/g, '').trim();
// 從解析取出同字族；有「同字族」字樣卻認不出格式時回傳 null，避免誤把整欄清空。
function quizFamily(explanation) {
  const e = explanation || '';
  if (!e.includes('同字族')) return [];
  const m = e.match(/同字族：([^。]+)。/);
  return m ? splitFam(m[1]) : null;
}
let total = { pos: 0, fam: 0, ex: 0, cleared: 0 };

for (const L of ['A', 'B']) {
  const f = path.join(SITE, `vocab-${L.toLowerCase()}.html`);
  const h = fs.readFileSync(f, 'utf8');
  const i = h.indexOf(MARK) + MARK.length;
  const j = h.indexOf('];', i) + 1;
  const slice = h.slice(i, j);
  const old = JSON.parse(slice);
  console.log(`${L}: 無損往返 ${JSON.stringify(old) === slice}`);

  const nw = JSON.parse(fs.readFileSync(path.join(QUIZ, 'data', `${L}.json`), 'utf8'));
  const nm = new Map(nw.map(x => [strip(x.word).toLowerCase(), x]));
  let pos = 0, fam = 0, ex = 0, cleared = 0;
  for (const r of old) {
    const n = nm.get(r[1].toLowerCase());
    if (!n) { console.log(`${L}: 題庫裡找不到 ${r[1]}，已中止`); process.exit(1); }
    if (r[2] !== n.pos) { r[2] = n.pos; pos++; }
    const wantFam = quizFamily(n.explanation);
    if (!wantFam) { console.log(`${L}: ${r[1]} 的解析裡認不出同字族格式，已中止`); process.exit(1); }
    const have = splitFam(r[5]), haveBare = have.map(bareFam);
    const removed = have.filter((x, k) => !wantFam.includes(haveBare[k]));
    const added = wantFam.filter(x => !haveBare.includes(x));
    if (removed.length || added.length) {
      r[5] = [...have.filter(x => !removed.includes(x)), ...added].join('、');
      fam++;
      console.log(`  ${L} ${r[1]}：` + [removed.length && `刪 ${removed.join('、')}`, added.length && `加 ${added.join('、')}（沒有級別標記）`].filter(Boolean).join('；') + ` → ${r[5] || '（空白）'}`);
    }
    const want = strip(n.example);
    if ((r[14] || '') !== want) { if (!want) cleared++; r[14] = want; ex++; }
  }
  console.log(`${L}: 詞性 ${pos}、同字族 ${fam}、例句 ${ex}（其中清空 ${cleared}）`);
  total.pos += pos; total.fam += fam; total.ex += ex; total.cleared += cleared;
  if (mode === 'apply') fs.writeFileSync(f, h.slice(0, i) + JSON.stringify(old) + h.slice(j));
}
console.log(mode, JSON.stringify(total));
