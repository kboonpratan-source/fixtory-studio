// หน้าเลือกปุ่ม Clicker (snack.html) · ข้อมูลทั้งหมดอยู่ใน clicker-items.json (เพิ่มปุ่ม/หมวด/ฐาน/ซีรีส์ แก้ที่นั่นที่เดียว)
// ลำดับ: เลือกปุ่ม → เลือกฐาน (2/4 ช่อง) → ต้องเต็มฐาน → หลายชุดต่อออเดอร์ → shop-order.html?p=<ซีรีส์>&clk=<รหัส,รหัส>&sale=
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var el = function (t, a) { var e = document.createElement(t); a = a || {}; Object.keys(a).forEach(function (x) { var v = a[x]; if (v == null || v === false) return; if (x === 'class') e.className = v; else if (x === 'html') e.innerHTML = v; else if (x.slice(0, 2) === 'on') e.addEventListener(x.slice(2), v); else e.setAttribute(x, v === true ? '' : v); }); for (var i = 2; i < arguments.length; i++) { var c = arguments[i]; if (c == null || c === false) continue; [].concat(c).forEach(function (k) { if (k != null && k !== false) e.append(k.nodeType ? k : document.createTextNode(k)); }); } return e; };
  var fmt = function (n) { return '฿' + Number(n).toLocaleString('th-TH'); };
  var esc = function (t) { return String(t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var params = new URLSearchParams(location.search);
  var SALE = params.get('sale') || '';
  var MAX_SETS = 10;

  fetch('clicker-items.json', { cache: 'no-cache' }).then(function (r) { return r.json(); }).then(start).catch(function () {
    $('status').textContent = 'โหลดรายการไม่สำเร็จ ลองรีเฟรชอีกครั้ง';
  });

  function start(DATA) {
    var all = DATA.series || [];
    var S = all.find(function (x) { return x.id === params.get('s'); }) || all.find(function (x) { return !x.hide; });
    if (!S) return;
    var IMG = S.imgDir || '';
    if (!(S.items || []).some(function (it) { return !it.hide; }) || !(S.bases || []).some(function (b) { return !b.hide; })) { $('status').textContent = 'ยังไม่มีรายการ'; return; }
    var byId = {};
    var ITEMS = (S.items || []).map(function (it, i) { it.slots = it.slots === 2 ? 2 : 1; it._i = i; byId[it.id] = it; return it; })
      .sort(function (a, b) { return (a.order == null ? 1e9 : a.order) - (b.order == null ? 1e9 : b.order) || a._i - b._i; });
    var shown = ITEMS.filter(function (it) { return !it.hide; });
    // แท็บหมวด: จาก cats ตาม order + หมวดที่ปุ่มใช้แต่ยังไม่มีใน cats (สร้างให้อัตโนมัติ) · ซ่อนแท็บที่ไม่มีปุ่มแสดง
    var cats = (S.cats || []).slice().sort(function (a, b) { return (a.order || 0) - (b.order || 0); });
    shown.forEach(function (it) { if (it.cat && !cats.some(function (c) { return c.id === it.cat; })) cats.push({ id: it.cat, th: it.cat }); });
    cats = cats.filter(function (c) { return shown.some(function (it) { return it.cat === c.id; }); });
    var BASES = (S.bases || []).filter(function (b) { return !b.hide; });
    var SIZES = S.sizes || [2, 4], PER = S.perSlot || 0, MAXBIG = S.maxBigPerBase == null ? 1 : S.maxBigPerBase, CAP = Math.max.apply(null, SIZES);
    var DEF = SIZES.indexOf(S.defaultSize) >= 0 ? S.defaultSize : SIZES[0];
    var KEY = 'fxClk:' + S.id;

    // ข้อความหัวหน้าตามซีรีส์
    if (S.th) { $('h1').textContent = S.th; document.title = S.th + ' | Fixtory Studio'; }
    if (S.lede) $('lede').textContent = S.lede;
    if (S.facts) $('facts').innerHTML = S.facts.map(function (f) { return '<span>' + f + '</span>'; }).join('');
    if (S.pick) $('pickT').textContent = S.pick;
    // ราคา: กฎเดียวกับหน้าสั่งซื้อ (clicker-core.js · perBase ที่ฐาน > perBase ที่ซีรีส์ > ขนาด × perSlot)
    var priceOf = function (s) { return FxClk.priceOf(S, baseOf(s), s.size); };
    var flat = S.perBase == null && !(S.bases || []).some(function (b) { return b.perBase != null; });
    $('tiers').innerHTML = flat ? 'ช่องละ ' + fmt(PER) + ' · ' + SIZES.map(function (n) { return 'ฐาน ' + n + ' ช่อง <b>' + fmt(n * PER) + '</b>'; }).join(' · ') + ' · รวมฐานและห่วงพวงกุญแจแล้ว · ราคาเดียวทุกฐาน'
      : esc(FxClk.priceText(S)) + ' · รวมฐานและห่วงพวงกุญแจแล้ว';

    var ok = function (id) { return byId[id] && !byId[id].hide; };
    var newSet = function (base) { return { items: [], size: DEF, base: base || (BASES[0] && BASES[0].id) }; };
    var sets = [newSet()], cur = 0, cat = 'all', q = '';
    try { var d0 = JSON.parse(localStorage.getItem(KEY) || 'null'); if (d0 && Array.isArray(d0.sets) && d0.sets.length) { sets = d0.sets.slice(0, MAX_SETS).map(function (s) { return { items: (s.items || []).filter(ok), size: SIZES.indexOf(s.size) >= 0 ? s.size : DEF, base: BASES.some(function (b) { return b.id === s.base; }) ? s.base : BASES[0].id }; }); cur = Math.min(d0.cur || 0, sets.length - 1); } } catch (e) {}

    var used = function (s) { return s.items.reduce(function (a, i) { return a + byId[i].slots; }, 0); };
    var bigs = function (s) { return s.items.filter(function (i) { return byId[i].slots === 2; }).length; };
    var isDouble = function (s) { return s.size === 4 && bigs(s) > 0; };   // ฐาน 4 ช่องที่มีชิ้นใหญ่ = ฐานแบบช่องคู่ (ระบบเลือกให้เอง)
    var full = function (s) { return s.items.length > 0 && used(s) === s.size; };
    var baseOf = function (s) { return BASES.find(function (b) { return b.id === s.base; }) || BASES[0]; };
    var smallestFit = function (u, b) { return SIZES.filter(function (n) { return n >= u && (!b || b.sizes.indexOf(n) >= 0); }).sort(function (a, c) { return a - c; })[0]; };
    function fits(s, it) { return used(s) + it.slots <= CAP && !(it.slots === 2 && bigs(s) >= MAXBIG); }
    function grow(s) { if (used(s) > s.size) { var n = smallestFit(used(s), baseOf(s)) || CAP; if (n !== s.size) { s.size = n; toast('เปลี่ยนเป็นฐาน ' + n + ' ช่องให้แล้ว'); } } }

    var toastT;
    function toast(msg) { var t = $('toast'); t.textContent = msg; t.classList.add('on'); clearTimeout(toastT); toastT = setTimeout(function () { t.classList.remove('on'); }, 2400); }
    function notice(msg, btnLabel, fn) {
      var n = $('notice'); n.textContent = ''; if (!msg) { n.hidden = true; return; }
      n.hidden = false; n.append(el('span', {}, msg));
      if (btnLabel) n.append(el('button', { type: 'button', class: 'btn primary sm', onclick: fn }, btnLabel));
    }
    function intoNewSet(it) { var ns = newSet(sets[cur].base); ns.items.push(it.id); if (used(ns) > ns.size) ns.size = smallestFit(used(ns), baseOf(ns)) || CAP; sets.push(ns); cur = sets.length - 1; }
    function add(it) {
      var s = sets[cur];
      if (fits(s, it)) { s.items.push(it.id); grow(s); notice(''); render(); return; }
      if (full(s) && sets.length < MAX_SETS) { intoNewSet(it); toast('ชุดที่ ' + cur + ' เต็มแล้ว · ต่อด้วยชุดที่ ' + (cur + 1)); notice(''); render(); return; }
      var why = it.slots === 2 && bigs(s) >= MAXBIG ? 'ฐานหนึ่งใส่ชิ้นใหญ่ได้ ' + MAXBIG + ' ชิ้น' : 'ชุดนี้เหลือที่ไม่พอสำหรับ' + it.th;
      notice(why, sets.length < MAX_SETS ? 'ใส่ในชุดใหม่' : null, function () { intoNewSet(it); notice(''); render(); });
    }

    // วางในฐาน: ชิ้นใหญ่ลงช่องคู่ (แถวล่าง) · ชิ้นเล็กเรียงตามลำดับที่เลือก
    function layout(s) {
      var big = s.items.filter(function (i) { return byId[i].slots === 2; }), small = s.items.filter(function (i) { return byId[i].slots === 1; }), cells = [], i;
      if (s.size === 2) { if (big.length) cells.push({ id: big[0], big: true }); else { cells.push({ id: small[0] }); cells.push({ id: small[1] }); } }
      else if (isDouble(s)) { cells.push({ id: small[0] }); cells.push({ id: small[1] }); cells.push({ id: big[0], big: true }); }
      else for (i = 0; i < s.size; i++) cells.push({ id: small[i] });
      return cells;
    }
    function kitHtml(s, px) {
      var b = baseOf(s) || {}, look = b.look || 'box', h = '<div class="kit' + (look === 'basket' ? ' has-handle' : '') + '" style="--c:' + px + 'px;--bc:' + esc(b.color || '#D7B48A') + '"><div class="ring" aria-hidden="true"></div>';
      h += '<div class="base s' + s.size + ' look-' + esc(look) + '">' + (look === 'basket' ? '<div class="handle" aria-hidden="true"></div>' : '');
      layout(s).forEach(function (c) { var it = c.id && byId[c.id]; h += '<div class="cell' + (c.big ? ' big' : '') + (it ? '' : ' empty') + '">' + (it ? '<img src="' + esc(IMG + it.img) + '" alt="' + esc(it.th) + '">' : '+') + '</div>'; });
      return h + '</div></div>';
    }
    function code(s) { return S.code + '.' + s.base + (isDouble(s) ? (S.doubleTag || '4d') : String(s.size)) + '.' + s.items.join('-'); }
    var ORDER_BASE = (/fixtory-studio\.pages\.dev$|^localhost$|^127\.0\.0\.1$/.test(location.hostname) ? 'shop-order.html' : 'https://fixtory-studio.pages.dev/shop-order.html') + '?p=' + encodeURIComponent(S.id);

    var match = function (it) { if (!q) return true; var t = (it.th + ' ' + (it.en || '')).toLowerCase(); return q.split(/\s+/).every(function (w) { return t.indexOf(w) >= 0; }); };
    function renderMenu() {
      var s = sets[cur], m = $('menu'); m.textContent = '';
      var list = shown.filter(function (it) { return (cat === 'all' || it.cat === cat) && match(it); });
      list.forEach(function (it) {
        var n = s.items.filter(function (i) { return i === it.id; }).length;
        m.append(el('button', { type: 'button', class: 'tile' + (it.slots === 2 ? ' big' : ''), 'aria-label': 'ใส่' + it.th + (n ? ' (มี ' + n + ')' : ''), onclick: function () { add(it); } },
          el('span', { class: 'ph' }, el('img', { src: IMG + it.img, alt: '', loading: 'lazy', decoding: 'async' })),
          it.slots === 2 ? el('span', { class: 'badge' }, 'ชิ้นใหญ่ · 2 ช่อง') : null,
          n ? el('span', { class: 'n' }, '×' + n) : null,
          el('span', {}, it.th)));
      });
      if (!list.length) m.append(el('div', { class: 'empty-q' }, 'ไม่พบรายการ'));
    }

    function render() {
      var s = sets[cur], u = used(s), left = s.size - u, b = baseOf(s);
      var tb = $('setTabs'); tb.textContent = '';
      if (sets.length > 1) sets.forEach(function (x, i) { tb.append(el('button', { type: 'button', 'aria-pressed': String(i === cur), onclick: function () { cur = i; notice(''); render(); } }, 'ชุดที่ ' + (i + 1), el('span', { class: 'st' }, full(x) ? '✓' : used(x) + '/' + x.size))); });
      $('pv').innerHTML = kitHtml(s, window.matchMedia('(max-width: 860px)').matches ? 60 : 118);
      var st = $('status');
      if (!s.items.length) { st.className = 'status'; st.textContent = 'เลือกด้านล่างได้เลย'; }
      else if (left > 0) { st.className = 'status need'; st.textContent = 'เพิ่มอีก ' + left + ' ชิ้นให้เต็มกล่อง'; }
      else { st.className = 'status ok'; st.textContent = 'เต็มกล่องแล้ว · ' + fmt(priceOf(s)); }

      var cs = $('cats'); cs.textContent = '';
      [{ id: 'all', th: 'ทั้งหมด' }].concat(cats).forEach(function (c) { cs.append(el('button', { type: 'button', 'aria-pressed': String(cat === c.id), onclick: function () { cat = c.id; render(); } }, c.th)); });
      cs.hidden = cats.length < 2;
      $('q').hidden = shown.length < 16;   // ช่องค้นหาโผล่เมื่อปุ่มเยอะ
      renderMenu();

      $('slotCnt').textContent = u + '/' + s.size + ' ช่อง';
      var p = $('picked'); p.textContent = '';
      if (!s.items.length) p.append(el('span', { class: 'hint' }, 'ยังไม่ได้เลือก'));
      s.items.forEach(function (id, i) { var it = byId[id]; p.append(el('span', { class: 'chip' }, el('img', { src: IMG + it.img, alt: '' }), it.th, el('button', { type: 'button', 'aria-label': 'เอา' + it.th + 'ออก', onclick: function () { s.items.splice(i, 1); notice(''); render(); } }, '×'))); });

      // ขนาด: กดได้เฉพาะขนาดที่ใส่ได้พอดี
      var sz = $('sizes'); sz.textContent = '';
      SIZES.forEach(function (n) { sz.append(el('button', { type: 'button', 'aria-pressed': String(s.size === n), disabled: !(u <= n && b && b.sizes.indexOf(n) >= 0), onclick: function () { s.size = n; render(); } }, n + ' ช่อง · ' + fmt(FxClk.priceOf(S, b, n)))); });
      $('sizeHint').textContent = isDouble(s) ? 'มีชิ้นใหญ่ ใช้ฐานแบบช่องคู่ให้อัตโนมัติ' : 'ชิ้นใหญ่ใส่ได้ ' + MAXBIG + ' ชิ้นต่อฐาน';
      var bs = $('bases'); bs.textContent = '';
      BASES.forEach(function (x) {
        if (x.sizes.indexOf(s.size) < 0) return;
        var box = el('span', { class: 'bimg', html: kitHtml({ items: [], size: s.size, base: x.id }, 26) });
        var src = x.img && x.img[s.size];
        if (src) { var im = new Image(); im.alt = ''; im.onload = function () { box.textContent = ''; box.append(im); }; im.src = IMG + src; }
        bs.append(el('button', { type: 'button', class: 'bopt', 'aria-pressed': String(s.base === x.id), onclick: function () { s.base = x.id; render(); } }, box, el('b', { style: 'font-weight:600' }, x.th), x.sub ? el('small', {}, x.sub) : null));
      });

      var L = $('lines'); L.textContent = '';
      var total = 0, ready = true;
      sets.forEach(function (x, i) {
        var f = full(x), price = priceOf(x); if (f) total += price; else ready = false;
        L.append(el('div', { class: 'line' },
          el('span', { class: 'l' }, el('span', { html: kitHtml(x, 16), style: 'display:inline-flex' }),
            el('span', {}, 'ชุดที่ ' + (i + 1) + ' · ' + baseOf(x).th + ' ' + x.size + ' ช่อง', el('br'), f ? null : el('span', { class: 'need' }, x.items.length ? 'เพิ่มอีก ' + (x.size - used(x)) + ' ชิ้นให้เต็มกล่อง' : 'ยังไม่ได้เลือก'))),
          el('span', { class: 'l' }, f ? fmt(price) : '—', sets.length > 1 ? el('button', { type: 'button', class: 'x', onclick: function () { sets.splice(i, 1); cur = Math.min(cur, sets.length - 1); render(); } }, 'ลบ') : null)));
      });
      L.append(el('div', { class: 'line tot' }, el('span', {}, 'รวม (ยังไม่รวมค่าส่ง)'), el('span', {}, fmt(total))));
      $('total').textContent = fmt(total);
      $('setCount').textContent = sets.length + ' ชุด';
      $('newSet').disabled = sets.length >= MAX_SETS || !full(s);
      var codes = sets.filter(full).map(code);
      $('codes').innerHTML = codes.length ? codes.map(function (c) { return '<span class="code">' + esc(c) + '</span>'; }).join(' ') : '—';
      var ob = $('orderBtn');
      if (ready) { ob.removeAttribute('aria-disabled'); ob.href = ORDER_BASE + '&clk=' + encodeURIComponent(codes.join(',')) + (SALE ? '&sale=' + encodeURIComponent(SALE) : ''); ob.textContent = 'สั่งซื้อ ' + sets.length + ' ชุด · ' + fmt(total); }
      else { ob.setAttribute('aria-disabled', 'true'); ob.href = '#'; ob.textContent = !s.items.length && sets.length === 1 ? 'เลือกก่อนสั่ง' : 'ใส่ให้เต็มกล่องทุกชุดก่อนสั่ง'; }
      try { localStorage.setItem(KEY, JSON.stringify({ sets: sets, cur: cur })); } catch (e) {}
      fitSide(s);
    }

    // หัวหน้าค้างจอ (stickyhead.js) · ภาพชุดย่อทีละขั้นให้พอดีจอ
    // จอกว้าง: คอลัมน์ซ้าย (ภาพชุด + สรุป) ติดจอใต้หัว (CSS .side sticky) · ถ้าสูงเกินจอ ย่อจนปุ่มสั่งซื้อพ้นจอ
    // มือถือ: หัว + ภาพชุด ค้างบนจอ · ย่อภาพชุดให้รวมกันไม่เกินราว 55% ของความสูงจอ เหลือที่เลือกขนม
    function fitSide(s) {
      var side = $('side');
      if (!side) return;
      if (window.matchMedia('(max-width: 860px)').matches) {
        var hdr = window.FxStickyHead ? FxStickyHead.hdr() : 0, budget = Math.round(window.innerHeight * 0.55) - hdr, viz = side.querySelector('.viz');
        for (var p = 60; p > 34; p -= 4) {
          if (viz.offsetHeight <= budget) return;
          $('pv').innerHTML = kitHtml(s, p - 4);
        }
        return;
      }
      var lines = $('lines'); lines.style.maxHeight = '';
      for (var px = 118; px > 46; px -= 8) {
        if (side.scrollHeight <= side.clientHeight + 1) return;
        $('pv').innerHTML = kitHtml(s, px - 8);
      }
      // ย่อภาพสุดแล้วยังเกิน: รายการหลายชุดในกล่องสรุปเตี้ยลง (เลื่อนในกล่อง) ปุ่มสั่งซื้อยังอยู่ในจอ
      var over = side.scrollHeight - side.clientHeight;
      if (over > 1) lines.style.maxHeight = Math.max(64, lines.clientHeight - over) + 'px';
    }
    window.addEventListener('fx:hdr', function () { render(); });

    $('q').addEventListener('input', function () { q = this.value.trim().toLowerCase(); renderMenu(); });
    $('newSet').onclick = function () { if (sets.length >= MAX_SETS) return; sets.push(newSet(sets[cur].base)); cur = sets.length - 1; notice(''); render(); window.scrollTo({ top: 0, behavior: 'smooth' }); };
    var real = $('real'); (S.real || []).forEach(function (f) { var im = el('img', { src: IMG + f, alt: 'ตัวอย่างงานจริง', loading: 'lazy' }); im.onerror = function () { im.remove(); }; real.append(im); });
    real.parentNode.hidden = !(S.real || []).length;

    // รูปแต่ละชุดสำหรับตะกร้าหน้าสั่งซื้อ (โดเมนเดียวกัน ใช้ localStorage ร่วม) · fxClkImg:<รหัส> · วาดด้วย clicker-core.js
    // ถ้าหน้าสั่งซื้อเปิดก่อนรูปเสร็จ หน้าสั่งซื้อจะวาดรูปเองจากรหัส (ไม่หาย)
    $('orderBtn').addEventListener('click', function () {
      sets.filter(full).forEach(function (s) { var c = code(s); FxClk.shot(S, baseOf(s), s.size, s.items.map(function (i) { return byId[i]; })).then(function (u) { FxClk.saveImg(c, u); }); });
    }, true);
    var rz; window.addEventListener('resize', function () { clearTimeout(rz); rz = setTimeout(render, 150); });
    render();
  }
})();
