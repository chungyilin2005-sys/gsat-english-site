#!/usr/bin/env python3
"""用 Excel 母檔「C級題庫_母檔.xlsx」產生 C 級 807 字總表（三個靜態 HTML 頁）。

用法（在 gsat-english-site 資料夾內執行；只用 Python 內建模組，不需安裝套件）：
    python tools/build-c-list.py "C:\\cowork\\gsat-source\\2_題庫母檔\\C級題庫_母檔.xlsx"
加上 --check 只比對、不寫檔；不一致時結束碼為 1。

總表的單字直接寫在 HTML 裡、不靠 JavaScript 產生，搜尋引擎才讀得到；所以資料改了要重跑。
輸出 vocab-c-list.html、vocab-c-list-2.html、-3，整頁都由本程式的 TEMPLATE 產生；
要改版面、說明或常見問題，改這支程式再重跑，不要直接改那三頁。

資料全部來自母檔；讀檔和分週直接用 tools/sync-c-data.py 的函式，週次才會和 vocab-c.html 相同。
vocab-c.html 和母檔不同時會提醒，請先跑 sync-c-data.py。
"""
import html
import importlib.util
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # 引用 sync-c-data.py 時不要留下 __pycache__
SITE = Path(__file__).resolve().parent.parent
BASE = 'https://nouploadweb.com/gsat-english-site/'
# 每頁的檔名與起訖週次（週次和 vocab-c.html 的週計畫相同，每頁約 270 字）
PAGES = [('vocab-c-list.html', 1, 7), ('vocab-c-list-2.html', 8, 14), ('vocab-c-list-3.html', 15, 21)]

# 常見問題：head 的 ld+json 和頁面上的文字都由這裡產生
FAQ = [
    ('C 級的字沒考過，需要背嗎？',
     '先把 A、B 級背熟。C 級是歷屆學測和指考還沒考過的補強字，有餘力再用來擴大字彙範圍。'),
    ('單字是照什麼順序排的？',
     '先排建議優先度「高」的字，再排「中」和「低」；優先度相同時，照日常使用頻率由高到低。週次和 C 級互動版的週計畫相同。'),
    ('日常頻率（Zipf）是什麼？',
     '表示這個字在日常英文裡有多常見，數字越大越常見。它不是考試出現的次數。'),
    ('級別是什麼？「表外」是什麼意思？',
     '級別是大考中心《高中英文參考詞彙表》的級別。「表外」表示這個字不在詞彙表裡，是編者補充的，目前只有 geopolitical 一個字。'),
    ('例句是考古題嗎？',
     '不是。C 級沒有歷屆例句，所以例句都是自編的，並附上中譯，句尾會標「自編例句」。'),
    ('總表可以列印嗎？',
     '可以，直接用瀏覽器的列印功能，紙張選 A4，三頁要分開印。為了省紙，印出來只有單字、詞性、級別、中文、同字族、日常頻率和優先度，不印例句和中譯。想印成對折字卡或自我測驗單，請到 C 級互動版的「列印字卡」分頁。'),
    ('沒有網路可以用嗎？',
     '可以。連網打開過本站任何一頁之後，三頁總表都會存在瀏覽器裡，沒網路也能查。'),
]

TEMPLATE = '''<!DOCTYPE html>
<!-- 本頁由 tools/build-c-list.py 產生，請不要手動修改 -->
<html lang="zh-Hant-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1526421072279786" crossorigin="anonymous"></script>
<title>@@TITLE@@</title>
<meta name="description" content="@@DESC@@">
<link rel="canonical" href="@@URL@@">
<meta property="og:type" content="website">
<meta property="og:site_name" content="NoUploadWeb">
<meta property="og:title" content="@@TITLE@@">
<meta property="og:description" content="@@DESC@@">
<meta property="og:url" content="@@URL@@">
<meta property="og:locale" content="zh_TW">
<meta property="og:image" content="https://nouploadweb.com/gsat-english-site/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="學測英文單字表與列印字卡：考頻、例句、週計畫，可印成對折字卡">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="@@TITLE@@">
<meta name="twitter:description" content="@@DESC@@">
<meta name="twitter:image" content="https://nouploadweb.com/gsat-english-site/og-image.png">
<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#1C2433">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<link rel="apple-touch-icon" href="icon-192.png">
<link rel="icon" type="image/png" sizes="192x192" href="icon-192.png">
<meta name="apple-mobile-web-app-title" content="C級總表">
<style>
:root{
  --paper:#F6F7F9; --sheet:#FFFFFF; --ink:#1C2433; --muted:#5B6474; --line:#D9DDE3; --blue:#2563EB; --blue-soft:#DBEAFE;
  color-scheme:light; box-sizing:border-box;
  padding-top:env(safe-area-inset-top,0px); padding-bottom:env(safe-area-inset-bottom,0px);
}
@media screen and (prefers-color-scheme:dark){:root{
  --paper:#15181D; --sheet:#1D2128; --ink:#E7EAF0; --muted:#A0A8B6; --line:#343A44; --blue:#7AA7FF; --blue-soft:#1E2A44; color-scheme:dark;}}
*,*::before,*::after{box-sizing:inherit}
html,body{margin:0}
body{background:var(--paper);color:var(--ink);font-family:"Noto Sans TC","Microsoft JhengHei","PingFang TC",sans-serif;line-height:1.6}
.wrap{max-width:1280px;margin:0 auto;padding:2.5rem 1rem 1rem}
.intro{max-width:46rem}
.intro h1{font-size:clamp(1.6rem,5vw,2.2rem);line-height:1.3;margin:0 0 .6rem}
.intro p{margin:0 0 .6rem;color:var(--muted)}
a{color:var(--blue)}
.weeks{display:flex;flex-wrap:wrap;gap:8px;margin:1.25rem 0}
.weeks a{padding:6px 12px;border:1px solid var(--line);border-radius:999px;background:var(--sheet);font-size:.9rem;text-decoration:none}
.weeks a:hover{border-color:var(--blue)}
.pages{margin:1.25rem 0 0}
.pages a[aria-current]{background:var(--blue-soft);border-color:var(--blue);font-weight:700}
/* 總表 */
table{width:100%;border-collapse:collapse;background:var(--sheet);font-size:.875rem}
caption{text-align:left;padding:0 0 8px;color:var(--muted);font-size:.9rem}
th,td{padding:8px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
thead th{position:sticky;top:0;background:var(--blue-soft);font-size:.8rem;vertical-align:bottom}
tbody{scroll-margin-top:3.5rem}
tbody th[scope="row"]{font-size:1rem}
td b{font-size:.95rem}
td small{display:block;margin-top:2px;color:var(--muted);font-size:.75rem;line-height:1.5}
td:nth-child(3){font-style:italic;color:var(--muted)}
td:nth-child(5){min-width:9em}
td:nth-child(n+7),thead th:nth-child(n+7){text-align:center;padding-left:4px;padding-right:4px}
thead th:nth-child(n+7){min-width:3.7em;word-break:keep-all}
thead th:nth-child(1),thead th:nth-child(4){white-space:nowrap}
.wk th{background:var(--paper);font-size:1rem;padding:18px 8px 6px;color:var(--blue)}
/* 手機：每個字排成一張卡，不用左右滑；只在螢幕上套用，列印仍是表格 */
@media screen and (max-width:899px){
  table,caption,tbody{display:block}
  table{background:none}
  thead{display:none}
  tbody{scroll-margin-top:0}
  tr.wk,.wk th{display:block}
  tbody tr:not(.wk){display:grid;grid-template-columns:repeat(7,1fr);column-gap:4px;margin-bottom:10px;padding:12px;background:var(--sheet);border:1px solid var(--line);border-radius:10px}
  .wk th{border:0;padding:14px 0 8px}
  tbody tr:not(.wk)>*{border:0;padding:0;grid-column:1/-1}
  tbody td:nth-child(1),tbody th[scope="row"],tbody td:nth-child(3),tbody td:nth-child(4){grid-row:1}
  tbody tr:not(.wk)>td:nth-child(1){grid-column:1;color:var(--muted)}
  tbody tr:not(.wk)>td:nth-child(1)::before{content:"#"}
  tbody tr:not(.wk)>th{grid-column:2/5;font-size:1.15rem;line-height:1.3}
  tbody tr:not(.wk)>td:nth-child(3){grid-column:5/7}
  tbody tr:not(.wk)>td:nth-child(4){grid-column:7;text-align:right;white-space:nowrap}
  tbody td:nth-child(4):not(.off)::before{content:"L"}
  tbody tr:not(.wk)>td:nth-child(5){margin:4px 0}
  tbody tr:not(.wk)>td:nth-child(6){margin-bottom:8px}
  tbody tr:not(.wk)>td:nth-child(7){grid-column:1/5;text-align:left;padding:0;font-weight:700}
  tbody tr:not(.wk)>td:nth-child(8){grid-column:5/8;text-align:right;padding:0;font-weight:700}
  tbody td:nth-child(n+7)::before{font-size:.75rem;font-weight:400;color:var(--muted)}
  tbody td:nth-child(7)::before{content:"日常頻率 "}
  tbody td:nth-child(8)::before{content:"優先度 "}
}
/* 窄手機：recommendation 這類長字，字級縮小並允許斷行，才不會壓到詞性 */
@media screen and (max-width:430px){
  tbody tr:not(.wk)>th{font-size:1rem;overflow-wrap:anywhere}
  tbody tr:not(.wk)>td:nth-child(3){overflow-wrap:anywhere}
}
  /* 說明區、廣告空位、頁尾（比照購物清單） */
  .info, .ad-slot, .site-foot { max-width:760px; margin-left:auto; margin-right:auto; }
  .info, .site-foot { padding:24px 16px 0; font-size:15px; line-height:1.75; }
  .info { margin-top:40px; border-top:1px solid var(--line); }
  .info h2 { font-size:20px; line-height:1.4; margin:0 0 10px; }
  .info h3 { font-size:16px; margin:14px 0 4px; }
  .info section { margin-bottom:28px; }
  .info ol { padding-left:1.4em; margin:0; }
  .info li { margin-bottom:6px; }
  .info p { margin:0 0 8px; color:var(--muted); }
  .ad-slot { margin-top:32px; }
  /* 沒放廣告時整塊不顯示，不會留空白 */
  .ad-slot:empty { display:none; }
  /* 放了廣告程式碼才預留高度，載入時畫面不會跳動 */
  .ad-slot:not(:empty) { min-height:280px; }
  /* Google 沒有廣告可放（unfilled）時收起來，不留大空白 */
  .ad-slot:has(ins.adsbygoogle[data-ad-status="unfilled"]) { display:none; }
  .site-foot { margin-top:32px; border-top:1px solid var(--line); font-size:14px; color:var(--muted); }
  .site-foot h2 { font-size:16px; margin:0 0 6px; }
  .site-foot p { margin:0 0 8px; }
  .site-foot button { margin:4px 0 10px; padding:9px 18px; border:1px solid currentColor; border-radius:8px; background:none; color:inherit; font:inherit; font-weight:700; cursor:pointer; }
  /* 列印時不印說明、廣告和頁尾 */
  @media print { .info, .ad-slot, .site-foot, .site-links, #nuw-footer, ins.adsbygoogle { display:none !important; } }
  /* 總表列印：A4 直式，不印例句與出處以節省紙張，表頭每頁重複 */
  @media print {
    @page { size:A4 portrait; margin:10mm; }
    body { background:#fff; }
    .wrap { max-width:none; padding:0; }
    .weeks, .intro p { display:none; }
    .intro h1 { font-size:14pt; }
    table { font-size:8pt; }
    th, td { padding:1mm; }
    thead th { position:static; font-size:7pt; min-width:0 !important; }
    tbody th[scope="row"], td b { font-size:9pt; }
    td small { font-size:7pt; margin:0; }
    td:nth-child(6), thead th:nth-child(6) { display:none; }
    .wk th { font-size:10pt; padding:2mm 1mm 1mm; break-after:avoid; }
    tr { break-inside:avoid; }
  }
</style>
<script type="application/ld+json">
{
 "@context": "https://schema.org",
 "@graph": [
  {
   "@type": "WebPage",
   "name": "@@H1@@",
   "url": "@@URL@@",
   "inLanguage": "zh-Hant-TW",
   "description": "@@DESC@@",
   "isPartOf": {
    "@type": "WebApplication",
    "name": "學測英文單字表與列印字卡",
    "url": "https://nouploadweb.com/gsat-english-site/"
   }
  },
@@FAQ_JSON@@
 ]
}
</script>
</head>
<body>
<main class="wrap">
  <header class="intro">
    <h1>@@H1@@</h1>
    <p>C 級共 @@TOTAL@@ 個單字，歷屆學測和指考（106–115 年）都還沒考過，適合 A、B 級背熟之後用來擴大字彙範圍。總表依週次分成三頁，這一頁是@@WEEKS@@，共 @@COUNT@@ 字，附詞性、中文、同字族、日常使用頻率、建議優先度，以及自編例句和中譯。</p>
    <p>要翻字卡、做測驗或標記熟記，請用 <a href="vocab-c.html">C 級互動版</a>；還沒背 A、B 級的話，先看 <a href="vocab-a-list.html">A 級 244 字總表</a>和 <a href="vocab-b-list.html">B 級 1032 字總表</a>。</p>
  </header>
@@LIST@@
</main>
<p class="site-links" style="text-align:center;margin:24px 16px 0;font-size:.95rem"><a href="./" style="color:inherit">← 回單字表首頁</a>　｜　<a href="vocab-c.html" style="color:inherit">C 級互動版：字卡、測驗、列印 →</a></p>
<!-- ===== 說明區（給使用者看，也讓搜尋引擎看得懂；和 head 的 ld+json 一起由程式產生） ===== -->
<article class="info">
  <section>
    <h2>常見問題</h2>
@@FAQ_HTML@@
  </section>
</article>
<!-- 廣告空位：之後把廣告程式碼放進這個 div。還沒放時要保持完全空的（連空格、換行都不要）；列印時會自動隱藏 -->
<div class="ad-slot" id="adSlot"></div>
<!-- 頁尾：加到主畫面說明（不會自動跳出安裝提示） -->
<footer class="site-foot">
  <h2>加到手機主畫面</h2>
  <p><strong>iPhone / iPad：</strong>用 Safari 開啟本頁 → 點下方「分享」按鈕 → 選「加入主畫面」。主畫面 App 和 Safari 的學習紀錄是分開的，要沿用請先匯出再匯入。</p>
  <p><strong>Android：</strong>用 Chrome 開啟本頁 → 點右上角選單「⋮」→ 選「安裝應用程式」或「加到主畫面」。</p>
  <button type="button" id="installBtn" hidden>安裝到主畫面</button>
  <p>加到主畫面後，點圖示就能像 App 一樣全螢幕開啟，沒網路也能用。</p>
</footer>
<script src="pwa.js" defer></script>
<!-- NoUploadWeb 共用頁尾：/shared/nuw.js 會在這裡畫出「你可能也會用」（讀不到時保留這行回首頁連結） -->
<div id="nuw-footer"><p style="text-align:center;font-size:14px;margin:32px 0 16px"><a href="https://nouploadweb.com/">更多免費小工具：NoUploadWeb 首頁</a></p></div>
<script src="/shared/nuw.js" defer></script>
</body>
</html>
'''


def load_sync():
    spec = importlib.util.spec_from_file_location('sync_c_data', SITE / 'tools' / 'sync-c-data.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def esc(s):
    return html.escape(s)


def bold(s):
    """**目標字** 換成粗體。"""
    return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', esc(s))


def row(w):
    rank, word, pos, level, zh, family, zipf, priority, example, example_zh, _ = w
    return (f'<tr><td>{rank}</td><th scope="row" lang="en">{esc(word)}</th><td>{esc(pos)}</td>'
            + (f'<td>{level}</td>' if level else '<td class="off">表外</td>') + f'<td><b>{esc(zh)}</b>'
            + (f'<small>同字族：{esc(family)}</small>' if family else '') + '</td>'
            f'<td>{bold(example)}<small>{bold(example_zh)}</small></td>'
            f'<td>{format(zipf, ".2f") if zipf else "—"}</td><td>{esc(priority)}</td></tr>')


def build(words, no):
    name, first, last = PAGES[no]
    groups = [(k, [w for w in words if w[10] == k]) for k in range(first, last + 1)]
    count = sum(len(g) for _, g in groups)
    total = len(words)
    weeks = f'第 {first}–{last} 週'
    nav = '<nav class="weeks pages" aria-label="C 級總表分頁">' + ''.join(
        f'<a href="{n}"' + (' aria-current="page"' if n == name else '') + f'>第 {a}–{b} 週</a>' for n, a, b in PAGES) + '</nav>'
    head = ''.join(f'<th scope="col">{t}</th>' for t in (
        '排名', '單字', '詞性', '級別', '中文', '自編例句與中譯', '日常頻率<wbr>Zipf', '建議<wbr>優先度'))
    table = '\n'.join([
        nav,
        '<nav class="weeks" aria-label="跳到週次">' + ''.join(f'<a href="#week-{k}">第 {k} 週</a>' for k, _ in groups) + '</nav>',
        '<table>',
        f'<caption>學測英文 C 級補強 {total} 字，{weeks}，先依建議優先度、再依日常頻率排列</caption>',
        f'<thead><tr>{head}</tr></thead>',
        *(f'<tbody id="week-{k}">\n<tr class="wk"><th colspan="8" scope="rowgroup">第 {k} 週（{len(g)} 字）</th></tr>\n'
          + '\n'.join(map(row, g)) + '\n</tbody>' for k, g in groups),
        '</table>',
        nav])
    faq_json = json.dumps({'@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]},
        ensure_ascii=False, indent=1)
    values = {
        'TITLE': f'學測英文 C 級單字總表 {no + 1}/{len(PAGES)}：{weeks}（中文、詞性、例句）',
        'DESC': f'學測英文 C 級補強 {total} 字總表第 {no + 1} 頁，列出{weeks}共 {count} 字的詞性、中文、同字族、日常使用頻率、建議優先度，'
                '以及自編例句和中譯，都是歷屆還沒考過的字，可直接列印。免費、免註冊。',
        'URL': BASE + name, 'H1': f'學測英文 C 級補強 {total} 字總表：{weeks}',
        'WEEKS': weeks, 'COUNT': str(count), 'TOTAL': str(total), 'LIST': table,
        'FAQ_JSON': '\n'.join('  ' + s for s in faq_json.split('\n')),
        'FAQ_HTML': '\n'.join(f'    <h3>{html.escape(q, quote=False)}</h3>\n    <p>{html.escape(a, quote=False)}</p>' for q, a in FAQ)}
    return re.sub(r'@@([A-Z0-9_]+)@@', lambda m: values[m.group(1)], TEMPLATE), count


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    args = [a for a in sys.argv[1:] if a != '--check']
    check = '--check' in sys.argv
    if len(args) != 1:
        sys.exit(__doc__)
    sync = load_sync()
    words, info = sync.build(sync.read_master(args[0]))
    page = re.search(r'^const RAW_WORDS = (.*);$', (SITE / 'vocab-c.html').read_text(encoding='utf-8'), re.M)
    if json.loads(page.group(1)) != words:
        print('提醒：vocab-c.html 和母檔不同，請先跑 tools/sync-c-data.py（總表用的是母檔）')
    if len(info) != PAGES[-1][2]:
        sys.exit(f'母檔現在分成 {len(info)} 週，和 PAGES 設定不符，請調整 PAGES，已中止')
    words.sort(key=lambda w: (w[10], sync.PRI_ORDER.get(w[7], 9), w[0]))
    differ = False
    for no, (name, *_) in enumerate(PAGES):
        out, count = build(words, no)
        path = SITE / name
        same = path.exists() and path.read_text(encoding='utf-8') == out
        differ |= not same
        if not check and not same:
            path.write_text(out, encoding='utf-8', newline='\n')
        print(f'{name}：{count} 字，' + ('一致' if same else '和母檔不一致，請重跑（不加 --check）' if check else '已寫入'))
    if check and differ:
        sys.exit(1)


if __name__ == '__main__':
    main()
