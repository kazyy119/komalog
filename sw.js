/* komalog Service Worker
 * アプリシェルをキャッシュしてオフライン起動できるようにする。
 * 更新を出すときは CACHE_VERSION を上げること（index.html を差し替えただけでは
 * 古いキャッシュが残る場合があるため）。生徒データは localStorage 側にあり、
 * このキャッシュとは無関係なので、更新でデータが消えることはない。
 */
const CACHE_VERSION = '3.18.1';
const CACHE_PREFIX = 'komalog-cache-';
const CACHE_NAME = CACHE_PREFIX + 'v' + CACHE_VERSION;

const APP_SHELL = [
  './',
  './index.html',
  './manifest.webmanifest',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/icon-maskable-512.png',
  './icons/apple-touch-icon.png'
];

self.addEventListener('install', (event) => {
  // ここでは skipWaiting しない。既存ユーザーの画面を勝手に切り替えず、
  // アプリ側の「今すぐ更新」ボタン（SKIP_WAITING メッセージ）で適用する。
  // 初回インストール時は待機中の旧SWがいないので、そのまま有効化される。
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(APP_SHELL))
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(
      keys
        .filter((key) => key.startsWith(CACHE_PREFIX) && key !== CACHE_NAME)
        .map((key) => caches.delete(key))
    );
    await self.clients.claim();
  })());
});

self.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'SKIP_WAITING') {
    self.skipWaiting();
  }
});

self.addEventListener('fetch', (event) => {
  const { request } = event;
  if (request.method !== 'GET') return;

  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  // ページ遷移: ネットワーク優先（新しい index.html を取りにいく）。
  // オフライン時はキャッシュした index.html で起動する。
  if (request.mode === 'navigate') {
    event.respondWith((async () => {
      try {
        const fresh = await fetch(request);
        const cache = await caches.open(CACHE_NAME);
        cache.put('./index.html', fresh.clone());
        return fresh;
      } catch (err) {
        const cached = await caches.match('./index.html', { ignoreSearch: true });
        if (cached) return cached;
        throw err;
      }
    })());
    return;
  }

  // アイコン・マニフェスト等: キャッシュ優先＋裏で更新（stale-while-revalidate）。
  event.respondWith((async () => {
    const cached = await caches.match(request, { ignoreSearch: true });
    const network = fetch(request)
      .then(async (response) => {
        if (response && response.ok) {
          const cache = await caches.open(CACHE_NAME);
          cache.put(request, response.clone());
        }
        return response;
      })
      .catch(() => null);
    return cached || (await network) || Response.error();
  })());
});
