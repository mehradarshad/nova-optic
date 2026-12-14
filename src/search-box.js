(function () {
  var box = document.querySelector('.search');
  if (!box) return;
  var input = box.querySelector('input');
  var panel = box.querySelector('.search__panel');
  var clear = box.querySelector('.search__clear');
  var cursor = -1, hits = [];

  function go(q) { window.location.href = '{{prefix}}/search/?q=' + encodeURIComponent(q); }

  function render() {
    var q = input.value.trim();
    box.classList.toggle('has-value', !!q);
    if (!q) { panel.classList.remove('is-open'); panel.innerHTML = ''; return; }
    hits = window.NOVA.search(q).slice(0, 6);
    cursor = -1;
    if (!hits.length) {
      panel.innerHTML = '<div class="search__empty">{{no_results}}</div>';
    } else {
      panel.innerHTML = hits.map(function (d) {
        return '<a class="search__hit" href="' + d.s + '">' +
          window.NOVA.thumb(d) +
          '<span class="search__hit-text">' +
          '<span class="search__hit-name">' + window.NOVA.esc(d.n) + '</span>' +
          '<span class="search__hit-meta">' + (d.b ? window.NOVA.esc(d.b) + ' · ' : '') + window.NOVA.esc(d.c) + '</span>' +
          '</span></a>';
      }).join('') +
      '<div class="search__foot">{{see_all_for}} \u00AB' + window.NOVA.esc(q) + '\u00BB</div>';
      panel.querySelector('.search__foot').addEventListener('click', function () { go(q); });
    }
    panel.classList.add('is-open');
  }

  input.addEventListener('input', render);
  input.addEventListener('focus', render);
  clear.addEventListener('click', function () { input.value = ''; input.focus(); render(); });

  input.addEventListener('keydown', function (e) {
    var items = panel.querySelectorAll('.search__hit');
    if (e.key === 'Enter') {
      if (cursor >= 0 && items[cursor]) { window.location.href = items[cursor].href; }
      else if (input.value.trim()) { go(input.value.trim()); }
      e.preventDefault();
    } else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      if (!items.length) return;
      e.preventDefault();
      cursor += (e.key === 'ArrowDown' ? 1 : -1);
      if (cursor < 0) cursor = items.length - 1;
      if (cursor >= items.length) cursor = 0;
      items.forEach(function (n, i) { n.classList.toggle('is-cursor', i === cursor); });
      items[cursor].scrollIntoView({block: 'nearest'});
    } else if (e.key === 'Escape') {
      panel.classList.remove('is-open'); input.blur();
    }
  });

  document.addEventListener('click', function (e) {
    if (!box.contains(e.target)) panel.classList.remove('is-open');
  });
})();
