function createSearch(DATA, locale) {
  if (window.__NOVA_IMG__) {
    DATA.forEach(function (item) { item.i = window.__NOVA_IMG__[item.i] || ''; });
  }

  // Persian text needs folding before it can be matched loosely: Arabic yeh/kaf,
  // the zero-width non-joiner, and Persian digits all vary by keyboard.
  function fold(s) {
    return (s || '').toString().toLowerCase()
      .replace(/[\u064A\u0649]/g, '\u06CC')
      .replace(/\u0643/g, '\u06A9')
      .replace(/[\u0622\u0623\u0625]/g, '\u0627')
      .replace(/\u0629/g, '\u0647')
      .replace(/[\u0660-\u0669]/g, function (d) { return d.charCodeAt(0) - 0x0660; })
      .replace(/[\u06F0-\u06F9]/g, function (d) { return d.charCodeAt(0) - 0x06F0; })
      .replace(/[^\p{L}\p{N}]+/gu, '');
  }

  function lev(a, b) {
    if (a === b) return 0;
    if (!a.length || !b.length) return (a.length || b.length);
    var prev = [], i, j;
    for (j = 0; j <= b.length; j++) prev[j] = j;
    for (i = 1; i <= a.length; i++) {
      var cur = [i];
      for (j = 1; j <= b.length; j++) {
        cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1,
          prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      }
      prev = cur;
    }
    return prev[b.length];
  }

  // how well does one folded needle sit inside one folded haystack
  function partScore(hay, needle) {
    if (!needle) return 0;
    var at = hay.indexOf(needle);
    if (at === 0) return 100;
    if (at > 0) return 82;
    if (needle.length < 3) return 0;
    // slide a same-length window and take the closest edit distance
    var best = 99, w = needle.length;
    for (var i = 0; i <= Math.max(0, hay.length - w); i++) {
      var d = lev(hay.substr(i, w), needle);
      if (d < best) best = d;
      if (!best) break;
    }
    var tolerance = needle.length <= 5 ? 1 : needle.length <= 8 ? 2 : 3;
    return best <= tolerance ? 70 - best * 12 : 0;
  }

  DATA.forEach(function (d) {
    d._n = fold(d.n); d._e = fold(d.e); d._b = fold(d.b); d._c = fold(d.c);
    // Keep multi-word Persian names intact across spaces and half-spaces.
    d._fa = fold(d.fa);
    d._a = (d.a || '').split(' ').map(fold).filter(Boolean);
  });

  function search(q) {
    var folded = fold(q);
    if (!folded) return [];
    var words = q.split(/\s+/).map(fold).filter(Boolean);
    var out = [];
    DATA.forEach(function (d) {
      var score = Math.max(
        partScore(d._n, folded) * 1.0,
        partScore(d._e, folded) * 0.95,
        partScore(d._fa, folded) * 0.95,
        partScore(d._b, folded) * 0.9,
        partScore(d._c, folded) * 0.6,
        d._a.reduce(function (m, al) { return Math.max(m, partScore(al, folded) * 0.88); }, 0)
      );
      if (words.length > 1) {
        var hit = words.filter(function (w) {
          return partScore(d._n, w) || partScore(d._e, w) || partScore(d._fa, w) ||
                 partScore(d._b, w) || partScore(d._c, w) ||
                 d._a.some(function (al) { return partScore(al, w); });
        }).length;
        score = Math.max(score, (hit / words.length) * 78);
      }
      // typing a company name should surface that company's page, not its
      // individual devices, so brands get a small edge on equal matches
      if (d.t === 'brand') score *= 1.2;
      if (d.t === 'category') score *= 1.1;
      if (score > 0) out.push({ d: d, score: score });
    });
    out.sort(function (a, b) { return b.score - a.score || a.d.n.localeCompare(b.d.n, locale); });
    return out.map(function (r) { return r.d; });
  }

  function esc(s) {
    return s.replace(/[&<>"]/g, function (ch) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[ch];
    });
  }

  function thumb(d) {
    return d.i
      ? '<span class="search__thumb"><img src="' + d.i + '" alt=""></span>'
      : '<span class="search__thumb">' + ICON_IMG + '</span>';
  }

  var ICON_IMG = '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="8.5" cy="9.5" r="1.5"/><path d="M4 17l5-5 4 4 3-3 4 4"/></svg>';

  return { search: search, fold: fold, esc: esc, thumb: thumb, all: DATA };
}
