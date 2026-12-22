/* cart.js — ตะกร้าแบบ Shopee (AU 20 ธ.ค. 2569) · ใส่ทุกหน้าที่ลูกค้าเห็น (แคตตาล็อก หน้าสินค้า หน้าออกแบบ about)
 *
 * 1) ไอคอนตะกร้า + ตัวเลขจำนวนชิ้น มุมบนขวา (แคตตาล็อก: อยู่ในแถบหัว · หน้าอื่น: ลอยมุมบนขวา) กดแล้วไปหน้าตะกร้า shop-order.html
 * 2) หน้าออกแบบ/หน้าสินค้าที่มีปุ่ม #orderBtn (ลิงก์ shop-order.html?p=..&<รหัส>=..&qty=..):
 *    - เพิ่มปุ่ม "ใส่ตะกร้า" → เก็บลิงก์นั้นลงคิว localStorage fxCartQ แล้วอยู่หน้าเดิม ขึ้นแจ้ง "เพิ่มลงตะกร้าแล้ว" ตัวเลขบนไอคอนเพิ่ม
 *    - ปุ่มเดิมเปลี่ยนชื่อเป็น "ซื้อเลย" → เปิดหน้าตะกร้าในแท็บเดิม (ลิงก์เดิม = ใส่ตะกร้าให้แล้วเปิดตะกร้า)
 *    หน้าตะกร้าอ่านคิวด้วยทางเดียวกับลิงก์ (ingest ใน shop-order.html) จึงตรวจรหัส/จำนวนสูงสุด/ราคาเหมือนเดิมทุกอย่าง
 *    ปุ่มเดิมของหน้า (บันทึกรูปตัวอย่าง ตรวจว่าครบไหม) ยังทำงานเหมือนกดสั่งซื้อทุกครั้ง
 * 3) #bulkOrder (สั่งหลายชื่อของ Fixtory Letter): หน้าเขียนลงตะกร้าเองอยู่แล้ว → แค่ไม่เปิดแท็บใหม่ ขึ้นแจ้งแทน
 * 4) ?sale= : จำไว้ใน sessionStorage (คีย์เดียวกับหน้าตะกร้า) และติดไปกับลิงก์ตะกร้า
 * 5) แก้ไขจากตะกร้า (?edit=<ชนิด>:<รหัส>&eq=<จำนวนเดิม>): ตั้งจำนวนเดิม และส่ง &replace= ไปกับการใส่ตะกร้าครั้งแรก → แทนที่บรรทัดเดิม
 * localStorage ทุกจุดครอบ try/catch (โหมดไม่ระบุตัวตน / แอปในตัวบางแอป)
 */
(function () {
  'use strict';
  if (window.FxCart) return;
  var Q = 'fxCartQ';
  // ตะกร้าแต่ละชนิดที่หน้า shop-order.html เก็บไว้ (นับจำนวนชิ้นให้ตัวเลขบนไอคอน)
  var KEYS = ['fxPcCart', 'fxSbCart', 'fxClCart', 'fxLetterCart', 'fxSwitchCart', 'fxNpCart', 'fxXmCart', 'fxStCart', 'fxOsCart', 'fxFixCart', 'fxKcCart', 'fxClkCart'];
  function rd(k) { try { var v = JSON.parse(localStorage.getItem(k) || '[]'); return Array.isArray(v) ? v : []; } catch (e) { return []; } }
  function qtyOf(search) {   // จำนวนชิ้นของรายการในคิว (Mini Snack Clicker ส่งหลายชุดเป็น clk=รหัส,รหัส)
    try { var P = new URLSearchParams(search), c = P.get('clk'), n = parseInt(P.get('qty'), 10); if (c) return Math.min(c.split(',').filter(Boolean).length || 1, 99); return n > 0 ? Math.min(n, 99) : 1; } catch (e) { return 1; }
  }
  function count() {
    var n = 0;
    KEYS.forEach(function (k) {
      rd(k).forEach(function (x) {
        if (typeof x === 'string') n += 1;
        else if (Array.isArray(x)) n += Math.max(1, x[1] | 0);
        else if (x && typeof x === 'object') n += Math.max(1, x.qty | 0);
      });
    });
    rd(Q).forEach(function (x) { if (x && typeof x.s === 'string') n += x.n || 1; });
    return n;
  }

  var P0 = new URLSearchParams(location.search);
  var sale = P0.get('sale') || '';
  try { if (sale) sessionStorage.setItem('fixtorySaleRef', sale); else sale = sessionStorage.getItem('fixtorySaleRef') || ''; } catch (e) {}
  var edit = P0.get('edit') || '';
  var SAME = /fixtory-studio\.pages\.dev$|^localhost$|^127\.0\.0\.1$/.test(location.hostname);
  var CART_URL = (SAME ? '' : 'https://fixtory-studio.pages.dev/') + 'shop-order.html';
  function cartHref() { return CART_URL + (sale ? '?sale=' + encodeURIComponent(sale) : ''); }

  // ---------- หน้าตา (ใช้สีธีมของหน้านั้น ๆ มีค่าสำรอง) ----------
  var css = '' +
    '.fxc-cart{position:relative;display:inline-grid;place-items:center;width:40px;height:40px;border-radius:999px;background:var(--surface,#fff);color:var(--ink,#2C2420);' +
    '  box-shadow:inset 0 0 0 1.5px var(--line,#EDE2D6);text-decoration:none;flex:none;-webkit-tap-highlight-color:transparent}' +
    '.fxc-cart svg{width:22px;height:22px;display:block}' +
    '.fxc-cart b{position:absolute;top:-4px;right:-4px;min-width:20px;height:20px;padding:0 5px;border-radius:999px;background:var(--accent,#C4714A);color:#fff;' +
    '  font:700 11.5px/20px "DM Sans","Prompt",system-ui,sans-serif;text-align:center;box-shadow:0 0 0 2px var(--bg,#FAF8F4);font-variant-numeric:tabular-nums}' +
    '.fxc-cart b[hidden]{display:none}' +
    '.fxc-cart.fxc-inline{width:34px;height:30px;color:var(--accent-text,#A9572F)}' +
    '.fxc-cart.fxc-inline svg{width:18px;height:18px}' +
    '.fxc-cart.fxc-inline b{top:-7px;right:-7px;min-width:18px;height:18px;line-height:18px;font-size:10.5px}' +
    '.fxc-cart.fxc-float{position:fixed;z-index:60;top:calc(10px + env(safe-area-inset-top));right:calc(12px + env(safe-area-inset-right));' +
    '  box-shadow:inset 0 0 0 1.5px var(--line,#EDE2D6),0 6px 18px -8px rgba(44,36,32,.45)}' +
    '.fxc-cart.fxc-pop{animation:fxcPop .45s ease}' +
    '@keyframes fxcPop{0%{transform:scale(1)}35%{transform:scale(1.22)}100%{transform:scale(1)}}' +
    '.fxc-row{display:flex;gap:8px;align-items:stretch;width:100%}' +
    '.fxc-row>#orderBtn{flex:1 1 0;min-width:0;width:auto;margin:0}' +
    '.fxc-add{flex:0 0 auto;display:inline-flex;align-items:center;justify-content:center;gap:6px;border:0;border-radius:999px;padding:10px 16px;cursor:pointer;' +
    '  font:inherit;font-weight:600;font-size:15px;background:var(--surface,#fff);color:var(--accent-text,var(--accent,#A9572F));box-shadow:inset 0 0 0 2px var(--accent,#C4714A);white-space:nowrap}' +
    '.fxc-add svg{width:19px;height:19px;flex:none}' +
    '.fxc-add:disabled{opacity:.45;cursor:not-allowed}' +
    '.fxc-toast{position:fixed;left:50%;top:calc(62px + env(safe-area-inset-top));transform:translate(-50%,-12px);z-index:80;display:flex;align-items:center;gap:12px;' +
    '  width:max-content;max-width:calc(100vw - 32px);padding:10px 10px 10px 14px;border-radius:16px;background:#2C2420;color:#FAF8F4;font:500 14px/1.4 "DM Sans","Prompt",system-ui,sans-serif;' +
    '  box-shadow:0 14px 34px -12px rgba(0,0,0,.55);opacity:0;pointer-events:none;transition:opacity .2s,transform .2s}' +
    '.fxc-toast.on{opacity:1;transform:translate(-50%,0);pointer-events:auto}' +
    '.fxc-toast span{white-space:nowrap}' +
    '.fxc-pad{padding-right:50px}' +
    '.fxc-toast a{flex:none;color:#2C2420;background:#F5E8DC;border-radius:999px;padding:6px 12px;font-weight:600;text-decoration:none;white-space:nowrap}' +
    '.fxc-toast i{font-style:normal;width:22px;height:22px;border-radius:50%;background:#6B7A4A;display:grid;place-items:center;flex:none}' +
    '@media (max-width:380px){.fxc-add{padding:10px 12px;font-size:14px}.fxc-add span{display:none}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  var CART_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 4h2.2l2.1 10.2a1.6 1.6 0 0 0 1.6 1.3h7.9a1.6 1.6 0 0 0 1.6-1.2L20 8H6.2"/><circle cx="9.5" cy="19.5" r="1.3"/><circle cx="17" cy="19.5" r="1.3"/></svg>';
  var ADD_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 4h2.2l2.1 10.2a1.6 1.6 0 0 0 1.6 1.3h7.9a1.6 1.6 0 0 0 1.6-1.2L20 8H6.2"/><circle cx="9.5" cy="19.5" r="1.3"/><circle cx="17" cy="19.5" r="1.3"/><path d="M13 9.5v4M11 11.5h4"/></svg>';

  // ---------- ไอคอนตะกร้า ----------
  function mk(cls) {
    var a = document.createElement('a');
    a.className = 'fxc-cart ' + cls; a.href = cartHref();
    a.innerHTML = CART_SVG + '<b hidden>0</b>';
    return a;
  }
  // แคตตาล็อก: แถบหัว (โชว์ตอนเลื่อน) + กล่องหัวหน้า (hero ที่หน้าวาดใหม่ได้) → ใส่ในทั้งสองที่ และใส่กลับถ้าถูกวาดใหม่
  var SLOTS = ['header.top .wrap', '.hero .hero-ctrl'];
  function mount() {
    var any = false;
    SLOTS.forEach(function (sel) {
      var box = document.querySelector(sel); if (!box || !box.querySelector('.thm')) return; any = true;
      if (box.querySelector(':scope > .fxc-cart')) return;
      var a = mk('fxc-inline'); if (sel === SLOTS[0]) { var lg = box.querySelector(':scope > .lang') || box.querySelector(':scope > .thm'); box.insertBefore(a, lg); } else box.insertBefore(a, box.firstChild);
      paintOne(a, count());
    });
    return any;
  }
  var floatIcon = null;
  if (!mount()) {
    floatIcon = mk('fxc-float'); floatIcon.id = 'fxCartIcon'; document.body.appendChild(floatIcon);
    // หัวข้อหน้า (ชื่อสินค้า) ไม่ให้ชนไอคอนลอย
    var hd = document.querySelector('.wrap > header') || document.querySelector('header');
    var h1 = hd && hd.querySelector('h1'); if (h1) h1.classList.add('fxc-pad'); else if (hd) hd.classList.add('fxc-pad');
  } else {
    var mt = 0; new MutationObserver(function () { clearTimeout(mt); mt = setTimeout(mount, 30); }).observe(document.body, { childList: true, subtree: true });
    var first = document.querySelector('.fxc-cart'); if (first) first.id = 'fxCartIcon';
  }
  function paintOne(a, n) {
    var b = a.querySelector('b');
    b.textContent = n > 99 ? '99+' : String(n); b.hidden = !n;
    a.setAttribute('aria-label', 'ตะกร้าสินค้า' + (n ? ' ' + n + ' ชิ้น' : ''));
    a.href = cartHref();
  }
  function paint(pop) {
    var n = count();
    [].forEach.call(document.querySelectorAll('.fxc-cart'), function (a) {
      paintOne(a, n);
      if (pop) { a.classList.remove('fxc-pop'); void a.offsetWidth; a.classList.add('fxc-pop'); }
    });
  }
  paint(false);
  addEventListener('storage', function () { paint(false); });
  addEventListener('pageshow', function () { paint(false); });   // กลับมาด้วยปุ่มย้อนกลับ

  // ---------- แจ้งสั้น ๆ ----------
  var toast = null, tt = 0;
  function say(msg) {
    if (!toast) {
      toast = document.createElement('div'); toast.className = 'fxc-toast'; toast.setAttribute('role', 'status'); toast.setAttribute('aria-live', 'polite');
      document.body.appendChild(toast);
    }
    toast.innerHTML = '<i aria-hidden="true"><svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></i><span></span><a>ดูตะกร้า</a>';
    toast.querySelector('span').textContent = msg;
    toast.querySelector('a').href = cartHref();
    toast.classList.add('on'); clearTimeout(tt); tt = setTimeout(function () { toast.classList.remove('on'); }, 2600);
  }

  // ---------- คิว ----------
  function push(search) {
    try {
      var L = rd(Q); L.push({ s: search, n: qtyOf(search), t: Date.now() });
      localStorage.setItem(Q, JSON.stringify(L.slice(-60)));
      return true;
    } catch (e) { return false; }
  }
  function withEdit(search) {
    if (!edit) return search;
    var s = search + (search ? '&' : '') + 'replace=' + encodeURIComponent(edit);
    return s;
  }
  function editDone() {   // แทนที่บรรทัดเดิมครั้งเดียว · กดใส่ตะกร้าอีกครั้ง = เพิ่มเป็นรายการใหม่
    edit = '';
    try { var u = new URL(location.href); u.searchParams.delete('edit'); u.searchParams.delete('eq'); history.replaceState(history.state, '', u); } catch (e) {}
  }
  function cartLink(a) {   // ลิงก์ไปหน้าตะกร้าบนเว็บเดียวกันไหม (ต่างเว็บ = localStorage คนละที่ ปล่อยลิงก์ทำงานแบบเดิม)
    try { var u = new URL(a.getAttribute('href') || '', location.href); return u.origin === location.origin && /\/shop-order(\.html)?$/.test(u.pathname) ? u : null; } catch (e) { return null; }
  }

  // ---------- ปุ่มใส่ตะกร้า / ซื้อเลย ----------
  var ob = document.getElementById('orderBtn');
  if (ob) {
    var adding = false;
    var add = document.createElement('button');
    add.type = 'button'; add.className = 'fxc-add'; add.id = 'fxAddBtn';
    add.innerHTML = ADD_SVG + '<span>ใส่ตะกร้า</span>';
    add.setAttribute('aria-label', 'ใส่ตะกร้า');
    var row = document.createElement('div');
    // แถวปุ่มซ่อน/โชว์ตามปุ่มเดิม (เช่น letter: one-only ซ่อนตอนโหมดสั่งหลายชื่อ)
    row.className = 'fxc-row ' + String(ob.className).split(/\s+/).filter(function (c) { return /-only$/.test(c); }).join(' ');
    ob.parentNode.insertBefore(row, ob); row.appendChild(add); row.appendChild(ob);
    ob.removeAttribute('target');   // ซื้อเลย = แท็บเดิม (ตะกร้าเดียวกัน)
    var relabel = function () {
      var t = ob.textContent, n = t.replace(/^สั่งซื้อแบบนี้/, 'ซื้อเลย').replace(/^สั่งซื้อ(?=$|\s)/, 'ซื้อเลย');
      if (n !== t) ob.textContent = n;
      add.disabled = ob.getAttribute('aria-disabled') === 'true';
      row.style.display = ob.style.display === 'none' ? 'none' : '';   // หน้าสินค้าที่ยังไม่เปิดขายซ่อนปุ่มสั่ง
      var offsite = !cartLink(ob) && /^https?:/i.test(ob.getAttribute('href') || '');   // เปิดหน้านี้จากเว็บอื่น → ใช้ลิงก์เดิม
      add.style.display = offsite ? 'none' : '';
    };
    relabel();
    new MutationObserver(relabel).observe(ob, { childList: true, characterData: true, subtree: true, attributes: true, attributeFilter: ['aria-disabled', 'style', 'href'] });
    add.addEventListener('click', function () {
      if (ob.getAttribute('aria-disabled') === 'true') return;
      adding = true;
      try { ob.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, view: window })); } finally { adding = false; }
    });
    // ฟังทีหลังสุด (ไฟล์นี้โหลดท้ายหน้า): ตัวจัดการของหน้าทำงานก่อน (บันทึกรูป/ตรวจความครบ) ถ้าหน้ากันไว้ (preventDefault) = ไม่ใส่
    ob.addEventListener('click', function (e) {
      var u = cartLink(ob);
      if (!u || e.defaultPrevented || ob.getAttribute('aria-disabled') === 'true') return;
      if (e.button || e.metaKey || e.ctrlKey || e.shiftKey) { if (!adding) return; }
      var s = withEdit(u.search.replace(/^\?/, ''));
      e.preventDefault();
      if (adding) {
        if (push(s)) { editDone(); paint(true); say('เพิ่มลงตะกร้าแล้ว'); }
        else location.href = u.pathname + '?' + s;   // เก็บในเครื่องไม่ได้ (โหมดส่วนตัวบางแอป) → ไปหน้าตะกร้าเลย
        return;
      }
      location.href = u.pathname + '?' + s;
    });
  }
  var bo = document.getElementById('bulkOrder');
  if (bo) {
    bo.removeAttribute('target');
    bo.textContent = 'ใส่ตะกร้าทั้งหมด';
    bo.addEventListener('click', function (e) {
      if (e.defaultPrevented || bo.getAttribute('aria-disabled') === 'true' || !cartLink(bo)) return;
      e.preventDefault(); paint(true); say('เพิ่มลงตะกร้าแล้ว');
    });
  }

  // แก้ไขจากตะกร้า: ตั้งจำนวนเดิมด้วยปุ่ม + ของหน้า (ราคาบนหน้าตรงกับจำนวน)
  var eq = parseInt(P0.get('eq'), 10);
  if (edit && eq > 1) {
    var setQty = function () {
      var plus = document.getElementById('plus'), q = document.getElementById('qty'), guard = 0;
      if (!plus || !q) return;
      while ((parseInt(q.textContent, 10) || 1) < eq && !plus.disabled && guard++ < 40) plus.click();
    };
    if (document.readyState === 'complete') setTimeout(setQty, 0); else addEventListener('load', function () { setTimeout(setQty, 0); });
  }

  window.FxCart = { count: count, refresh: paint, href: cartHref };
})();
