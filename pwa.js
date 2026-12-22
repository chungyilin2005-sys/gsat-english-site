// PWA：安裝與離線（首頁與三個單字頁共用，做法比照購物清單）
// 不主動跳安裝提示：攔下瀏覽器的提示，只在頁尾「加到手機主畫面」顯示按鈕，使用者自己按才安裝
(function () {
  var btn = document.getElementById('installBtn'), deferred = null;
  window.addEventListener('beforeinstallprompt', function (e) {
    e.preventDefault(); deferred = e; if (btn) btn.hidden = false;
  });
  if (btn) btn.addEventListener('click', async function () {
    if (!deferred) return;
    deferred.prompt(); await deferred.userChoice; deferred = null; btn.hidden = true;
  });
  window.addEventListener('appinstalled', function () { if (btn) btn.hidden = true; });
  if ('serviceWorker' in navigator && location.protocol !== 'file:') {
    navigator.serviceWorker.register('sw.js').catch(function () {});
  }
})();
