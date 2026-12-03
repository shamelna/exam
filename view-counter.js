/*
 * Kaizen Academy — shared first-party page-view counter.
 *
 * Drop-in usage (no build step, no dependencies):
 *   <script src="view-counter.js" data-app="my-app-name"></script>
 *
 * Optional attributes:
 *   data-app="name"     override the app key (default: hostname slug)
 *   data-badge="true"   show a small "N views" badge (default: silent)
 *
 * Counting contract (design-studio rules/view-counters.md):
 *   - one view per initial page load, one per SPA/hash route change
 *   - refreshes count as new views
 *   - never sends query strings, anchors, user IDs or any user data
 *   - sendBeacon first, fetch keepalive fallback, never blocks the UI
 *
 * Backend: central HTTPS function incrementing Firestore server-side.
 * Fails silently: if offline or blocked, nothing breaks.
 *
 * Canonical copy lives in ops/view-counter/view-counter.js — edit there
 * and re-copy to each app.
 */
(function () {
  'use strict';

  if (location.protocol === 'file:') return; // no-op on local previews

  var ENDPOINT = 'https://australia-southeast1-ka-lean-six-sigma.cloudfunctions.net/viewCounter';

  var thisScript = document.currentScript || (function () {
    var s = document.getElementsByTagName('script');
    for (var i = s.length - 1; i >= 0; i--) {
      if ((s[i].src || '').indexOf('view-counter.js') !== -1) return s[i];
    }
    return s[s.length - 1];
  })();

  var appKey = (thisScript && thisScript.getAttribute('data-app')) ||
    location.hostname.replace(/[^a-z0-9]+/gi, '-').toLowerCase() || 'unknown-app';
  appKey = appKey.toLowerCase().replace(/[^a-z0-9-]/g, '-').replace(/^-+|-+$/g, '');
  // silent by default — pass data-badge="true" to show the views pill
  var showBadge = !!(thisScript && thisScript.getAttribute('data-badge') === 'true');

  // clean path: strip query, keep hash-router path, template opaque ids
  function cleanPath() {
    var p = location.pathname;
    if (location.hash && location.hash.indexOf('#/') === 0) p = location.hash.slice(1).split('?')[0];
    return p || '/';
  }

  function postView(path) {
    var payload = JSON.stringify({ v: 1, app: appKey, path: path });
    try {
      if (navigator.sendBeacon) {
        var blob = new Blob([payload], { type: 'text/plain' });
        if (navigator.sendBeacon(ENDPOINT, blob)) return;
      }
    } catch (e) { /* fall through to fetch */ }
    try {
      fetch(ENDPOINT, {
        method: 'POST',
        body: payload,
        headers: { 'Content-Type': 'text/plain' },
        keepalive: true,
        credentials: 'omit',
        mode: 'cors'
      }).catch(function () {});
    } catch (e) { /* best-effort */ }
  }

  function fetchCount(path, cb) {
    try {
      fetch(ENDPOINT + '?app=' + encodeURIComponent(appKey) + '&path=' + encodeURIComponent(path), {
        credentials: 'omit', mode: 'cors'
      }).then(function (r) { return r.ok ? r.json() : null; })
        .then(function (j) { if (j && typeof j.count === 'number') cb(j.count); })
        .catch(function () {});
    } catch (e) { /* no badge if unreadable */ }
  }

  function ensureBadge() {
    var badge = document.createElement('div');
    badge.id = 'ka-view-counter';
    badge.setAttribute('aria-label', 'Page views');
    badge.innerHTML =
      '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" ' +
      'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
      '<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path>' +
      '<circle cx="12" cy="12" r="3"></circle></svg>' +
      '<span class="ka-vc-count">…</span>';
    if (!document.getElementById('ka-view-counter-style')) {
      var style = document.createElement('style');
      style.id = 'ka-view-counter-style';
      style.textContent =
        '#ka-view-counter{position:fixed;bottom:10px;right:10px;z-index:9990;display:inline-flex;' +
        'align-items:center;gap:5px;padding:3px 9px;border-radius:999px;background:rgba(20,20,20,.72);' +
        'color:rgba(255,255,255,.82);font:500 11px/1.6 -apple-system,Segoe UI,Roboto,Arial,sans-serif;' +
        'letter-spacing:.02em;pointer-events:none;opacity:.75;transition:opacity .2s}' +
        '#ka-view-counter:hover{opacity:1}' +
        '#ka-view-counter svg{flex:none}';
      document.head.appendChild(style);
    }
    document.body.appendChild(badge);
    return badge.querySelector('.ka-vc-count');
  }

  function fmt(n) {
    return n >= 1000 ? (n / 1000).toFixed(n >= 10000 ? 0 : 1).replace(/\.0$/, '') + 'k' : String(n);
  }

  var countEl = null;
  function show(n) {
    if (!showBadge) return;
    if (!countEl) {
      if (!document.body) return;
      countEl = ensureBadge();
    }
    countEl.textContent = fmt(n) + ' views';
  }

  var lastCountedPath = null;
  function countView() {
    var path = cleanPath();
    if (path === lastCountedPath) return; // ignore duplicate pushState for same path
    var isFirst = lastCountedPath === null;
    lastCountedPath = path;
    postView(path);
    // the POST returns after increment; read the fresh count for the badge
    // (small delay so the write lands first on the initial load)
    setTimeout(function () {
      if (cleanPath() === path) fetchCount(path, show);
    }, isFirst ? 1200 : 400);
  }

  function hookHistory() {
    ['pushState', 'replaceState'].forEach(function (fn) {
      var orig = history[fn];
      history[fn] = function () {
        var r = orig.apply(this, arguments);
        setTimeout(countView, 0);
        return r;
      };
    });
    window.addEventListener('popstate', function () { setTimeout(countView, 0); });
    window.addEventListener('hashchange', function () { setTimeout(countView, 0); });
  }

  var booted = false;
  function boot() {
    if (booted) return;
    booted = true;
    try {
      countView();
      hookHistory();
    } catch (e) { /* never break the host page */ }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
