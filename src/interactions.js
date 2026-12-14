/* Shared by the static pages and both languages of the offline preview. */
const compactHeader = matchMedia('(max-width: 1100px)');
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');

document.querySelectorAll('.site-header').forEach(header => {
  const menu = header.querySelector('.nav');
  const search = header.querySelector('.search');
  const panels = new Map([
    [menu, header.querySelector('.nav-toggle')],
    [search, header.querySelector('.search-toggle')]
  ]);
  let active;
  // Mobile keyboards shrink the visual viewport without resizing the page.
  function fitSearch() {
    if (active !== search || !window.visualViewport) return;
    const available = window.visualViewport.height - header.offsetHeight - search.offsetHeight - 12;
    search.style.setProperty('--search-room', Math.max(72, available) + 'px');
  }
  window.visualViewport?.addEventListener('resize', fitSearch);
  function show(next) {
    active = next;
    panels.forEach((button, panel) => {
      button.setAttribute('aria-expanded', panel === next);
      panel.classList.toggle('is-open', panel === next);
    });
    if (next === search) {
      fitSearch();
      search.querySelector('input').focus({preventScroll: true});
    }
    else {
      search.querySelector('.search__panel').classList.remove('is-open');
      if (search.contains(document.activeElement)) document.activeElement.blur();
    }
  }
  panels.forEach((button, panel) => {
    button.addEventListener('click', () => show(panel === active ? null : panel));
  });
  document.addEventListener('click', event => {
    if (active && (!header.contains(event.target) || event.target.closest('a, .search__foot'))) show(null);
  });
  document.addEventListener('focusin', event => {
    if (active && !header.contains(event.target)) show(null);
  });
  document.addEventListener('keydown', event => {
    if (active && event.key === 'Escape') {
      panels.get(active).focus({preventScroll: true});
      show(null);
    }
  });
  header.addEventListener('closepanels', () => show(null));
  compactHeader.addEventListener('change', () => show(null));
  window.addEventListener('pageshow', event => { if (event.persisted) show(null); });
});

document.querySelectorAll('[data-slider]').forEach(root => {
  const track = root.querySelector('.slider__track');
  const dots = Array.from(root.querySelectorAll('.slider__dots button'));
  const desktopPointer = matchMedia('(hover: hover) and (pointer: fine)');
  let visible = false, touching = false, timer;
  function current() {
    return Math.min(dots.length - 1, Math.round(Math.abs(track.scrollLeft) / track.clientWidth) || 0);
  }
  function go(index) {
    const sign = getComputedStyle(track).direction === 'rtl' ? -1 : 1;
    track.scrollTo({left: sign * track.clientWidth * index, behavior: reduceMotion.matches ? 'instant' : 'smooth'});
    schedule();
  }
  function schedule() {
    clearTimeout(timer);
    if (!visible || touching || document.hidden || reduceMotion.matches || dots.length < 2 ||
        root.querySelector(':focus-visible') || (desktopPointer.matches && root.matches(':hover, :focus-within'))) return;
    timer = setTimeout(() => go((current() + 1) % dots.length), compactHeader.matches ? 5500 : 3000);
  }
  dots.forEach((dot, i) => dot.addEventListener('click', () => go(i)));
  root.querySelectorAll('[data-step]').forEach(button => {
    button.addEventListener('click', () => go((current() + Number(button.dataset.step) + dots.length) % dots.length));
  });
  track.addEventListener('scroll', () => {
    const index = current();
    dots.forEach((dot, i) => dot.setAttribute('aria-current', i === index));
    schedule();
  }, {passive: true});
  root.addEventListener('touchstart', () => { touching = true; schedule(); }, {passive: true});
  ['touchend', 'touchcancel'].forEach(type => {
    root.addEventListener(type, () => { touching = false; schedule(); }, {passive: true});
  });
  ['mouseenter', 'mouseleave', 'focusin'].forEach(type => root.addEventListener(type, schedule));
  root.addEventListener('focusout', () => requestAnimationFrame(schedule));
  document.addEventListener('visibilitychange', schedule);
  reduceMotion.addEventListener('change', schedule);
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([entry]) => {
      visible = entry.intersectionRatio >= .25;
      schedule();
    }, {threshold: .25}).observe(root);
  }
});

// Only animate elements that have yet to enter the viewport.
if (!reduceMotion.matches && 'IntersectionObserver' in window) {
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      observer.unobserve(entry.target);
      entry.target.classList.add('is-in');
    }
  }, {rootMargin: '0px 0px 30px 0px'});
  document.querySelectorAll('[data-reveal]').forEach(node => observer.observe(node));
  document.documentElement.classList.add('reveal-enabled');
}

document.querySelectorAll('.sortbar').forEach(function (bar) {
  const grid = bar.nextElementSibling;
  const locale = bar.closest('[lang]').lang;
  const select = bar.querySelector('select');
  select.addEventListener('change', () => bar.querySelector('[data-sort="' + select.value + '"]').click());
  bar.addEventListener('click', function (event) {
    const button = event.target.closest('[data-sort]');
    if (!button) return;
    bar.querySelectorAll('[data-sort]').forEach(function (item) {
      item.setAttribute('aria-pressed', item === button);
    });
    const key = button.dataset.sort;
    select.value = key;
    const items = Array.from(grid.children).filter(item => item.hasAttribute('data-idx'));
    items.sort(function (a, b) {
      const left = a.dataset;
      const right = b.dataset;
      if (key === 'brand' || key === 'name') {
        return left[key].localeCompare(right[key], locale);
      }
      if (key === 'newest' || key === 'oldest') {
        // Search results can also include undated brands, categories and events.
        if (!left.year || !right.year) {
          return Number(Boolean(right.year)) - Number(Boolean(left.year)) || left.idx - right.idx;
        }
        const difference = left.year - right.year;
        if (difference) return key === 'oldest' ? difference : -difference;
      }
      return left.idx - right.idx;
    });
    grid.append(...items);
  });
});

(function () {
  // header condenses after the first bit of scrolling
  document.querySelectorAll('.site-header').forEach(function (header) {
    var onScroll = function () {
      header.classList.toggle('is-stuck', window.scrollY > 40);
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  });

  // stat numbers count up the first time they are seen
  var FA = '\u06F0\u06F1\u06F2\u06F3\u06F4\u06F5\u06F6\u06F7\u06F8\u06F9';
  function toFa(n, el) {
    var host = el && el.closest('[lang]');
    if (host && host.getAttribute('lang').slice(0, 2) !== 'fa') return String(n);
    return String(n).replace(/[0-9]/g, function (d) { return FA[+d]; });
  }
  var nums = document.querySelectorAll('.stat__num[data-count]');
  if (nums.length && !reduceMotion.matches && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target;
        io.unobserve(el);
        var raw = el.dataset.count;
        var suffix = raw.replace(/[0-9\u06F0-\u06F9]/g, '');
        var target = parseInt(raw.replace(/[\u06F0-\u06F9]/g, function (d) {
          return FA.indexOf(d);
        }).replace(/[^0-9]/g, ''), 10);
        if (!target) return;
        var start = performance.now(), dur = compactHeader.matches ? 520 : 900;
        (function step(now) {
          var t = reduceMotion.matches ? 1 : Math.min(1, Math.max(0, now - start) / dur);
          var eased = 1 - Math.pow(1 - t, 3);
          el.textContent = toFa(Math.round(target * eased), el) + suffix;
          if (t < 1) requestAnimationFrame(step);
        })(start);
      });
    }, { threshold: 0.5 });
    nums.forEach(function (n) { io.observe(n); });
  }

  // the mega menu is CSS :hover driven, which keeps it open after a click
  // because focus stays inside — dismiss it explicitly
  document.querySelectorAll('.has-mega').forEach(function (m) {
    var release = function () { m.classList.remove('is-dismissed'); };
    m.addEventListener('click', function (e) {
      if (!e.target.closest('a')) return;
      m.classList.add('is-dismissed');
      if (document.activeElement && document.activeElement.blur) document.activeElement.blur();
    });
    m.addEventListener('keydown', function (event) {
      if (event.key === 'Escape') {
        m.querySelector('a').focus();
        m.classList.add('is-dismissed');
      }
    });
    m.addEventListener('focusin', release);
    m.addEventListener('mouseleave', release);
    m.addEventListener('mouseenter', release);
  });

})();

(function () {
  document.querySelectorAll('[data-catalogue]').forEach(function (button) {
    button.addEventListener('click', function () {
      const status = button.nextElementSibling;
      status.hidden = false;
      status.textContent = button.dataset.catalogue;
    });
  });
  document.querySelectorAll('[data-enquiry]').forEach(function (form) {
    const message = form.querySelector('textarea');
    const output = form.querySelector('output');
    form.addEventListener('input', () => { output.textContent = ''; });
    form.addEventListener('submit', function (event) {
      event.preventDefault();
      if (!message.value.trim()) { message.value = ''; message.reportValidity(); return; }
      const topic = form.dataset.device || form.querySelector('select').value;
      output.textContent = topic + ' — ' + message.value.trim();
    });
  });
  document.querySelectorAll('[data-faq]').forEach(function (list) {
    const items = list.querySelectorAll('details');
    const running = new WeakMap();
    function toggle(item, expand) {
      const start = item.getBoundingClientRect().height;
      const previous = running.get(item);
      if (previous) previous.cancel();
      item.open = expand;
      const end = item.getBoundingClientRect().height;
      if (reduceMotion.matches ||
          !item.animate || start === end) {
        running.delete(item);
        item.classList.remove('closing');
        return;
      }
      // Keep the answer visible while the card contracts.
      item.open = true;
      item.classList.toggle('closing', !expand);
      const animation = item.animate(
        [{ height: start + 'px' }, { height: end + 'px' }],
        { duration: 260, easing: 'cubic-bezier(.22,.7,.25,1)' }
      );
      running.set(item, animation);
      animation.onfinish = function () {
        if (running.get(item) !== animation) return;
        item.open = expand;
        item.classList.remove('closing');
        running.delete(item);
      };
    }
    items.forEach(function (item) {
      item.querySelector('summary').addEventListener('click', function (event) {
        event.preventDefault();
        const expand = !item.open || item.classList.contains('closing');
        if (expand) {
          items.forEach(function (other) {
            if (other !== item && other.open && !other.classList.contains('closing')) toggle(other, false);
          });
        }
        toggle(item, expand);
      });
    });
  });
})();
