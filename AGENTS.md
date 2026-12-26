# AGENTS.md｜學測英文自學站（舊站）

給接手修改本專案的 AI agent 閱讀。動手前請讀完「資料與同步」和「不可破壞的設計決策」兩節。

## 1. 專案概要

- 用途：學測英文單字與文法的互動學習網頁，部署在 GitHub Pages。有字卡、測驗、週計畫、考頻（或頻率）分析、列印字卡。
- 儲存庫：`chungyilin2005-sys/gsat-english-site`，網址 `https://nouploadweb.com/gsat-english-site/`（舊的 github.io 網址會自動轉過來）
- 這是**舊站**。新站是 `chungyilin2005-sys/vocab-quiz`（通常 clone 在 `C:\cowork\vocab-quiz`），題庫的正式資料與設計說明都在那邊，請一併參考它的 `AGENTS.md`。兩個網站各自獨立，要分別 commit 與 push。
- 維護者：Billy，非專業工程師。說明請用**繁體中文、台灣用語**，並交代前因後果，不要只給條列結論。

## 2. 檔案結構

```
index.html             首頁「單字表與列印字卡」，連到三個單字頁、vocab-quiz 與它的文法測驗
manifest.webmanifest   PWA 設定（名稱、圖示）
sw.js                  離線用 Service Worker：十二個頁面網路優先，圖示等快取優先
pwa.js                 註冊 sw.js、控制頁尾的安裝按鈕（首頁與三個單字頁共用）
icon-*.png、og-image.png   圖示（192、512、maskable）與 1200×630 分享圖
vocab-a.html           A 級必背 244 字（單一檔案：CSS、JS、資料）
vocab-a-list.html      A 級 244 字總表（靜態 HTML，給搜尋引擎讀；表格由 tools/build-a-list.js 產生，不要手改）
vocab-b.html           B 級重要 1032 字
vocab-b-list.html、vocab-b-list-2～4.html   B 級 1032 字總表，依週次分四頁（靜態 HTML；整頁由 tools/build-b-list.py 產生，不要手改）
vocab-c.html           C 級補強 807 字（2026-10 由 vocab-b.html 改作）
vocab-c-list.html、vocab-c-list-2～3.html   C 級 807 字總表，依週次分三頁（靜態 HTML；整頁由 tools/build-c-list.py 產生，不要手改）
grammar.html           文法專題測驗；與 vocab-quiz/grammar-exam.html 同題，canonical 指向那頁，首頁不再連到這裡
tools/sync-ab-from-quiz.js   把 vocab-quiz 的 A、B 級詞性、同字族與例句同步進 vocab-a/b
tools/build-a-list.js        用 vocab-a.html 的 RAW_WORDS 重寫 vocab-a-list.html 的表格
tools/build-b-list.py        用 B 級 Excel 母檔產生 B 級總表四頁（版面與常見問題也寫在程式裡）
tools/sync-c-data.py         把 C 級 Excel 母檔資料寫進 vocab-c.html，並重新分週
tools/build-c-list.py        用 C 級 Excel 母檔產生 C 級總表三頁（讀檔與分週共用 sync-c-data.py）
README.md              給人看的說明
AGENTS.md / CLAUDE.md  本檔與指向本檔的檔案
.nojekyll              讓 GitHub Pages 不經 Jekyll 處理
```

沒有建置步驟，也沒有 `data/` 資料夾：**單字資料直接內嵌在各 HTML 的 `RAW_WORDS` 常數裡**（一行 JSON 陣列），另有 `WEEKS_INFO`（週計畫）。

## 3. 資料與同步（最重要）

正式資料是 Excel 母檔，放在私人儲存庫 `chungyilin2005-sys/gsat-source`（通常在 `C:\cowork\gsat-source\2_題庫母檔\`），vocab-quiz 的 `data/*.json` 由它轉出。本站的頁面各存一份副本，母檔或 vocab-quiz 修改後**不會自動更新**，必須同步。2026-10 發現 A、B 頁有 526 句例句落後（空格沒補回、混入選項列、PDF 擷取破損），已同步一次。

### RAW_WORDS 欄位

A、B 級（16 欄）：

`[排名, 單字, 詞性, 級別, 中文, 同字族, 近5年學測場次, 前5年學測場次, 指考場次, 當正解次數, 當干擾選項次數, 總出現次數, 積分, 出處, 例句, 週次]`

- 例句（第 15 欄）沒有 `**`，結尾是全形括號出處。內含「選項之一」的句子，頁面會標「曾為選項」並排除在例句填空測驗之外。
- 考頻資料（第 7–14 欄）只存在這裡，vocab-quiz 沒有，**同步時不可覆蓋**。

C 級（11 欄）：

`[排名, 單字, 詞性, 級別(0=詞彙表外), 中文, 同字族, 日常頻率Zipf, 優先度(高/中/低), 例句, 例句中譯, 週次]`

- 例句與中譯保留 `**目標字**`，頁面用 `hl()` 轉成粗體；測驗、朗讀、搜尋用的是去掉 `**` 的版本。
- 只有 geopolitical 級別為 0、Zipf 為 0（不在參考詞彙表內，Billy 指定加入）。

### 同步指令

| 要同步 | 以誰為準 | 指令（在本資料夾執行） |
|---|---|---|
| A、B 級詞性、同字族與例句 | vocab-quiz 的 `data/A.json`、`B.json` | `node tools/sync-ab-from-quiz.js check <vocab-quiz資料夾>` 看差異，確認後改 `apply` |
| A 級總表 `vocab-a-list.html` | `vocab-a.html`（先同步好） | `node tools/build-a-list.js check` 比對，改 `apply` 寫入；**A 級資料一有修改就要跑** |
| B 級總表四頁 | B 級母檔；母檔沒有的正解次數、積分、出處、週次、同字族級別取自 `vocab-b.html`（先同步好） | `python tools/build-b-list.py C:\cowork\gsat-source\2_題庫母檔\B級題庫_母檔.xlsx --check` 比對，拿掉 `--check` 寫入；**B 級資料一有修改就要跑** |
| C 級全部資料與週計畫 | Excel 母檔 `C級題庫_母檔.xlsx` | `python tools/sync-c-data.py <母檔路徑>`（加 `--check` 只比對） |
| C 級總表三頁 | C 級母檔（先跑 `sync-c-data.py`） | `python tools/build-c-list.py C:\cowork\gsat-source\2_題庫母檔\C級題庫_母檔.xlsx --check` 比對，拿掉 `--check` 寫入；**C 級資料一有修改就要跑**；週數變了要改程式裡的 `PAGES` |

- 兩支程式只改 `RAW_WORDS`（與 C 級的 `WEEKS_INFO`），頁面其他部分不動。A、B 級程式只改詞性、同字族和例句，單字清單對不上會中止。同字族取自 vocab-quiz「解析」裡的「同字族：…。」（由母檔 L 欄產生），頁面的級別標記（如 `(4)＊`）會保留；母檔新增的同字族沒有級別，程式會提醒手動補上。
- 不需安裝套件，只要 Node.js 與 Python 3。
- 母檔在 `C:\cowork\gsat-source\2_題庫母檔\`（2026-10-29 起；`C:\學測英文單字練習_備份` 只是舊存檔）。同一儲存庫的 `4_建檔工具` 是當初從試卷 PDF 產生題庫的程式，**不要直接重跑**，會蓋掉母檔之後的人工修改；它的驗證程式（對照試卷與答案卷）可以用。
- 單字總數、級別選單、週數、標題等在 C 級頁面是載入時由資料算出的，同步 C 級資料時不用另外改文字。A、B 頁面的這些數字（244、1032、26 週）是寫死的，如果單字總數變動要手動改。

## 4. 各頁架構

三個單字頁結構相同：全域 `WORDS`（由 `RAW_WORDS` 轉成物件）、`userStatus`（熟記／待加強，存 localStorage）；分頁為探索總覽、3D 翻轉字卡、測驗、週計畫、分析、列印字卡。純 HTML＋原生 JavaScript，沒有框架。三個單字頁用系統字型，不連外網；只有 `index.html` 和 `grammar.html` 載入 Google Fonts（學校網路擋掉時會退回系統字型，不影響使用）。

- 測驗：看英文選中文、看中文選英文、例句填空。干擾選項是從同題庫隨機抽同詞性的字，不是人工設計的形近字（這點和 vocab-quiz 不同）。
- 例句填空只收「例句中含本字或其規則變化」的字（`isInflection`）；不規則變化（如 crept、knelt）不會被認出，C 級有 creep、kneel 兩字因此不出現在填空測驗。
- 列印字卡：`PR` 常數設定級別名稱、代碼、週數。
- localStorage 鍵：A `gsat_a244_status`、B `gsat_b1032_status`、C `gsat_c_status`。**改鍵名或改 word 文字，學生既有的紀錄會對不上。**
- 進度可匯出／匯入 JSON；匯入會檢查是否為同一級的字。

### A、B 與 C 的差別

A、B 級的字都考過，頁面圍繞歷屆考頻：排名、積分（`學測近5年×5 + 學測前5年×3 + 指考場次×2 + 正解次數×5 + 干擾項次數×2 + 總次數`）、正解王、積分分層、「曾為選項」。

C 級的字全部沒考過，所以 `vocab-c.html` 把這些換掉：排名與週次依「優先度高→中→低、同優先度依母檔排名」；分析頁改為日常頻率 Top 15、優先度分布、Zipf 分層、級別分布；例句是自編的，標「（自編例句）」並附中譯；週數 = ⌈字數÷40⌉，每週 38–39 字，複習為前一週加 `max(1, 週數−4)` 週。**優先度的判斷依據母檔沒有說明**，頁面上不要自行解釋它的來源。

## 5. 不可破壞的設計決策

| 決策 | 理由 |
|---|---|
| 三個單字頁各自獨立、資料內嵌，不讀外部 JSON | 單一檔案可直接開啟（`pwa.js`、共用頁尾讀不到也不影響使用）、部署簡單；代價是需要同步，所以才有 tools/ |
| 同步程式只動 `RAW_WORDS`／`WEEKS_INFO` | 頁面程式、考頻欄位都是舊站獨有的，不該被題庫同步蓋掉 |
| A、B 級以 vocab-quiz 為準、C 級以母檔為準 | A、B 的例句修正已在 vocab-quiz 完成；C 級排名、Zipf、優先度只存在母檔 |
| C 級頁面的數字由資料算出 | 之後母檔增減單字，只需重跑同步程式 |
| C 級例句不寫成歷屆原句 | 自編例句和真題要能分辨，學生才不會誤以為考過 |
| 進度分級各存各的 | 避免 A、B、C 的紀錄互相覆蓋 |

## 6. 修改後的檢查

1. 語法：把頁面的 `<script>` 內容存成 .js，跑 `node --check`。
2. 開本機伺服器（`python -m http.server`）開三個單字頁：主控台沒有錯誤；頁面文字沒有 `undefined`、`NaN`、`____`（A、B、C 的例句都不該有未補回的空格）。
3. 實際操作各分頁：探索（篩選、排序、表格／卡片）、字卡翻面、三種測驗各答一題、週計畫、分析、列印預覽、標記熟記後重新整理仍在。
4. 手機寬度（約 390px）與桌機各看一次，含深色模式。
5. 改了 A、B 資料後，在 vocab-quiz 開 `tools/check.html` 檢查題庫，確認來源沒問題再同步。

## 7. 部署注意

- 分工（2026-12）：本站負責查考頻、週計畫、列印字卡；刷題與發音在 vocab-quiz。各頁有自己的 title、description、canonical；頁尾的 `/shared/nuw.js` 由首頁儲存庫提供，本機單獨開啟時只會看到一行連結。首頁儲存庫的 `tools.json` 有本站的名稱與要列入 sitemap 的單字頁。
- PWA（2026-12，比照 `C:\cowork\購物清單`）：改了頁面、`pwa.js`、圖示或 manifest，都要把 `sw.js` 的 `VERSION` 加 1。只快取清單內自己的檔案，不可加入廣告網域。grammar.html 是重複頁，刻意不列入離線快取，也不放 AdSense。
- 每頁下方的「怎麼用」「常見問題」寫死在 HTML，FAQ 另有一份在 head 的 `ld+json`，兩邊要一起改。
- 廣告空位 `#adSlot` 沒放廣告時要完全空白；說明、廣告、頁尾列印時由 `@media print` 隱藏。
- Pages 由 `main` 分支根目錄提供。更新後若畫面沒變，請使用者按 Ctrl＋F5。
- 同步或修改後，請先讓 Billy 確認再 commit 與 push。

## 8. 已知問題與待辦

- A、B 頁面測驗答題後顯示「歷屆原句」；內含「選項之一」的例句，頁面靠 `includes('選項之一')` 判斷是否為選項題，同步例句時要保留這幾個字。
- B 級原本有 7 字沒有例句，2026-12 已在母檔補上：dine、swell、misunderstand 用歷屆原句（變化形）；considerate、dare、subjective、foundation 是自編，出處標「（自編例句）」。`vocab-b.html` 靠 `includes('自編例句')` 判斷，不把它們出成真題填空、也不標「歷屆原句」，同步時要保留這幾個字。
- C 級的建議優先度判斷標準未記錄，需向 Billy 確認。
- C 級頁面的手機版面尚未實際檢查過。
