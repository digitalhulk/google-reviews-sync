/*! google-reviews-sync widget v1.0.0 | MIT | https://github.com/digitalhulk/google-reviews-sync
 * Shows your Google rating and reviews from a reviews.json file on ANY website.
 *
 *   <div data-google-reviews="/reviews.json" data-count="6"
 *        data-review-url="https://g.page/r/YOUR_ID/review"></div>
 *   <script src="https://cdn.jsdelivr.net/gh/digitalhulk/google-reviews-sync@v1.0.0/widget/google-reviews.js" defer></script>
 *
 * reviews.json comes from: gbp-reviews-sync run --out reviews.json
 * No tracking, no cookies, no calls to Google from the visitor's browser.
 */
(function () {
  var CSS = '.grs{--grs-gold:#fbbc04;font:inherit;color:inherit;margin:2rem 0}' +
    '.grs-head{display:flex;flex-wrap:wrap;align-items:center;gap:10px 18px;margin-bottom:16px}' +
    '.grs-score{font-size:2rem;font-weight:700;line-height:1}.grs-muted{opacity:.7}' +
    '.grs-stars{--f:100%;font-size:18px;letter-spacing:2px;background:linear-gradient(90deg,var(--grs-gold) var(--f),#dadce0 var(--f));-webkit-background-clip:text;background-clip:text;color:transparent}' +
    '.grs-stars:before{content:"\\2605\\2605\\2605\\2605\\2605"}' +
    '.grs-btn{margin-left:auto;padding:9px 16px;border-radius:999px;background:#1a73e8;color:#fff;text-decoration:none;font-weight:600}' +
    '.grs-grid{display:grid;gap:14px;grid-template-columns:repeat(auto-fill,minmax(240px,1fr))}' +
    '.grs-card{border:1px solid rgba(0,0,0,.12);border-radius:12px;padding:16px;background:rgba(255,255,255,.9)}' +
    '.grs-card p{margin:8px 0 0;line-height:1.55}.grs-name{font-weight:600}';

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function stars(n) {
    var f = Math.max(0, Math.min(5, Number(n) || 0)) / 5 * 100;
    return '<span class="grs-stars" style="--f:' + f + '%" aria-label="' + esc(n) + ' out of 5"></span>';
  }
  function render(el, d) {
    var count = parseInt(el.getAttribute('data-count') || '6', 10);
    var url = el.getAttribute('data-review-url');
    var title = el.getAttribute('data-title') || 'What our customers say';
    var cards = (d.reviews || []).slice(0, count).map(function (r) {
      return '<article class="grs-card"><div class="grs-name">' + esc(r.name) + '</div>' +
        '<div class="grs-muted">' + esc(r.date) + '</div>' + stars(r.stars) + '<p>' + esc(r.text) + '</p></article>';
    }).join('');
    el.innerHTML = '<section class="grs"><h3>' + esc(title) + '</h3><div class="grs-head">' +
      '<span class="grs-score">' + Number(d.rating).toFixed(1) + '</span>' + stars(d.rating) +
      '<span class="grs-muted">' + esc(d.count) + ' Google reviews</span>' +
      (url && /^https:\/\//.test(url) ? '<a class="grs-btn" href="' + esc(url) + '" target="_blank" rel="noopener">Write a review</a>' : '') +
      '</div><div class="grs-grid">' + cards + '</div></section>';
  }
  function init() {
    var els = document.querySelectorAll('[data-google-reviews]');
    if (!els.length) return;
    if (!document.getElementById('grs-css')) {
      var st = document.createElement('style');
      st.id = 'grs-css';
      st.textContent = CSS;
      document.head.appendChild(st);
    }
    Array.prototype.forEach.call(els, function (el) {
      fetch(el.getAttribute('data-google-reviews'), { cache: 'no-cache' })
        .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
        .then(function (d) { render(el, d); })
        .catch(function (e) { console.warn('google-reviews-sync: could not load reviews', e); });
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
