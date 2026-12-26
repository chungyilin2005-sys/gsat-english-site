// 學測英文單字表 PWA：混合型 Service Worker（做法比照購物清單，改成支援多個頁面）
// ・HTML（首頁、三個單字頁、A 級總表、B 級總表四頁、C 級總表三頁）：網路優先，沒網路才用快取 → 有網路時永遠拿到最新版
// ・自己的靜態檔（manifest、pwa.js、圖示）：快取優先，改版時靠 VERSION 換新
// ・只處理下面列出的檔案；外部網域（Google 廣告、Google Fonts 等）和 /shared/nuw.js、
//   /tools.json 完全不攔截、不快取，直接交給瀏覽器
//
// ★ 每次改版（改了頁面、pwa.js、圖示、manifest 或本檔）都要把 VERSION 加 1
const VERSION = 6;
const PREFIX = 'gsat-english-site-';
const CACHE = PREFIX + 'v' + VERSION;

const PAGES = ['./index.html', './vocab-a.html', './vocab-a-list.html', './vocab-b.html',
  './vocab-b-list.html', './vocab-b-list-2.html', './vocab-b-list-3.html', './vocab-b-list-4.html', './vocab-c.html',
  './vocab-c-list.html', './vocab-c-list-2.html', './vocab-c-list-3.html'];
const ASSETS = ['./manifest.webmanifest', './pwa.js', './icon-192.png', './icon-512.png', './icon-maskable-512.png'];
const full = f => new URL(f, self.location).href;
const HOME = full('./index.html');
const PAGE_SET = new Set(PAGES.map(full));
const ASSET_SET = new Set(ASSETS.map(full));

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE)
    .then(c => c.addAll([...PAGES, ...ASSETS].map(f => new Request(full(f), { cache: 'reload' }))))
    .then(() => self.skipWaiting()));
});

// 刪掉舊版快取（只刪自己前綴的，不碰同網域其他工具的）
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k.startsWith(PREFIX) && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // 比對時不看查詢字串；資料夾網址（…/gsat-english-site/）等於 index.html
  let key = url.origin + url.pathname;
  if (key === full('./')) key = HOME;

  if (PAGE_SET.has(key)) {
    e.respondWith((async () => {
      const cache = await caches.open(CACHE);
      try {
        const res = await fetch(req);
        if (res.ok && res.type === 'basic') e.waitUntil(cache.put(key, res.clone()).catch(() => {}));
        return res;
      } catch (err) {
        const hit = await cache.match(key);
        if (hit) return hit;
        throw err;
      }
    })());
    return;
  }
  if (ASSET_SET.has(key)) {
    e.respondWith(caches.open(CACHE).then(c => c.match(key)).then(hit => hit || fetch(req)));
  }
  // 其他檔案（grammar.html、tools/ 等）不攔截、不快取
});
