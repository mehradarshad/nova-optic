// One picker per language. The preview has two independent catalogues.
document.querySelectorAll('dialog.comparison').forEach(dialog => {
  const app = dialog.closest('.nova-app');
  const scope = app || document;
  const en = dialog.closest('[lang]').lang === 'en';
  const catalog = app && en ? window.NOVA_EN : window.NOVA;
  const products = catalog.all.filter(item => item.t === 'product');
  const find = selector => dialog.querySelector(selector);
  const picker = find('.compare-picker');
  const result = find('.compare-result');
  const list = find('.compare-options');
  const input = find('input[type=search]');
  const differences = find('input[type=checkbox]');
  const change = find('.compare-change');
  const label = (fa, english) => en ? english : fa;
  const year = item => String(item.year).replace(/\d/g, d => en ? d : '۰۱۲۳۴۵۶۷۸۹'[d]);
  let first, choices;

  function element(tag, text, className) {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    if (className) node.className = className;
    return node;
  }

  function identity(item) {
    const card = element('span', '', 'compare-identity');
    if (item.i) {
      const photo = element('img');
      photo.alt = '';
      photo.loading = 'lazy';
      photo.src = item.i;
      card.append(photo);
    }
    const copy = element('span');
    const code = element('small', item.b + ' · ' + item.m);
    code.dir = 'ltr';
    copy.append(element('strong', item.n), code);
    card.append(copy);
    return card;
  }

  function filterOptions() {
    const terms = input.value.trim().split(/\s+/).map(catalog.fold);
    const matches = choices.filter(item => terms.every(term =>
      [item.n, item.e, item.a, item.b, item.c, item.m, item.year].some(v => catalog.fold(v).includes(term))));
    const fragment = document.createDocumentFragment();
    let group;
    for (const item of matches) {
      const current = item.c === first.c;
      if (group !== current) {
        group = current;
        fragment.append(element('h3', group ? label('هم‌گروه با این دستگاه', 'In the same category') :
          label('سایر دستگاه‌ها', 'Other devices')));
      }
      const option = element('button', '', 'compare-option');
      option.type = 'button';
      option.append(identity(item), element('span', year(item), 'device-year'));
      option.addEventListener('click', () => showComparison(item));
      fragment.append(option);
    }
    list.replaceChildren(fragment);
    list.scrollTop = 0;
    find('.compare-empty').hidden = matches.length > 0;
  }

  function pickSecond() {
    result.hidden = true;
    picker.hidden = false;
    input.value = '';
    find('.compare-source strong').textContent = first.n;
    find('.compare-source bdi').textContent = first.m;
    const keys = new Set(first.sp.map(row => row.k));
    const score = item => (item.c === first.c ? 100 : 0) +
      item.sp.filter(row => keys.has(row.k)).length * 2 + Number(item.b === first.b);
    choices = products.filter(item => item.r !== first.r).sort((a, b) => score(b) - score(a));
    filterOptions();
    if (!dialog.open) dialog.showModal();
    // Avoid covering the suggestions with a software keyboard on touch screens.
    if (matchMedia('(pointer: fine)').matches) input.focus();
    else find('.compare-close').focus({preventScroll: true});
  }

  function showComparison(second) {
    const head = element('tr');
    const title = element('th', label('ویژگی', 'Feature'));
    title.scope = 'col';
    head.append(title);
    for (const item of [first, second]) {
      const cell = element('th');
      cell.scope = 'col';
      if (item === first) cell.append(identity(item));
      else {
        const link = element('a');
        link.href = app ? '#' : item.s;
        if (app) link.dataset.route = item.r;
        link.append(identity(item));
        link.addEventListener('click', () => dialog.close());
        cell.append(link);
      }
      head.append(cell);
    }
    find('thead').replaceChildren(head);

    function features(item) {
      return new Map([
        [label('سازنده', 'Manufacturer'), item.b],
        [label('کشور سازنده', 'Country'), item.country],
        [label('سال ساخت', 'Year of manufacture'), year(item)],
        [label('دسته‌بندی', 'Category'), item.c],
        ...item.sp.map(row => [row.k, row.v])
      ]);
    }
    const left = features(first), right = features(second);
    const keys = [...new Set([...left.keys(), ...right.keys()])];
    // Shared fields come first. Preserve catalogue order within each group.
    const shared = key => left.has(key) && right.has(key);
    keys.sort((a, b) => Number(shared(b)) - Number(shared(a)));
    const rows = keys.map(key => {
      const row = element('tr');
      const heading = element('th', key);
      heading.scope = 'row';
      row.append(heading);
      for (const data of [left, right]) {
        const cell = element('td');
        cell.append(element('bdi', data.get(key) || '—'));
        row.append(cell);
      }
      if (left.get(key) === right.get(key)) row.classList.add('is-equal');
      return row;
    });
    find('tbody').replaceChildren(...rows);
    differences.checked = false;
    picker.hidden = true;
    result.hidden = false;
    change.focus({preventScroll: true});
    find('.compare-scroll').scrollTop = 0;
  }

  scope.addEventListener('click', event => {
    const button = event.target.closest('[data-compare]');
    if (!button) return;
    first = products.find(item => item.r === button.dataset.compare);
    if (first) pickSecond();
  });
  input.addEventListener('input', filterOptions);
  input.addEventListener('keydown', event => {
    if (event.isComposing) return;
    const option = list.querySelector('button');
    if (event.key === 'Enter' && option) option.click();
    if (event.key === 'ArrowDown' && option) { event.preventDefault(); option.focus(); }
  });
  differences.addEventListener('change', () => {
    dialog.querySelectorAll('.is-equal').forEach(row => { row.hidden = differences.checked; });
    find('.compare-scroll').scrollTop = 0;
  });
  change.addEventListener('click', pickSecond);
  find('.compare-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const rect = dialog.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right ||
        event.clientY < rect.top || event.clientY > rect.bottom) dialog.close();
  });
  dialog.addEventListener('close', () => {
    if (dialog.open) return;
    list.replaceChildren();
    find('thead').replaceChildren();
    find('tbody').replaceChildren();
  });
});
