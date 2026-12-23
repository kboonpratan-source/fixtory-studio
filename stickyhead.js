/* stickyhead.js — หน้าสินค้า: หัวหน้า (ชื่อ + คำโปรย + แถบข้อมูล) ค้างบนจอเวลาเลื่อน
 * หน้าตาหัวเหมือนเดิมทุกอย่าง (ไม่ย่อ ไม่ตัดข้อความ) · แถวโลโก้ด้านบนเลื่อนพ้นจอไปตามปกติ
 *
 * จอคอม (> 860px)
 *   - หน้าแบบ "viz panel / sum panel": ห่อ .viz + .summary เป็นคอลัมน์ซ้าย (.fx-side) ติดจอใต้หัว
 *     (ถ้าหน้ามี .side อยู่แล้ว เช่น snack.html ใช้ตัวนั้น)
 *   - หน้าแบบ "viz sum" (รูปจริง + กล่องสั่งซื้อ): กล่องสั่งซื้อติดจอใต้หัว (รูปไม่ย่อ)
 *   - จอเตี้ย: ย่อภาพตัวอย่างลง (ไม่ต่ำกว่าราว 30% ของพื้นที่) ถ้ายังไม่พอ กล่องสรุปเลื่อนในตัว
 *     ปุ่มสั่งซื้อติดขอบล่างกล่อง (fx-tight) · ถ้ายังไม่พออีก คอลัมน์นั้นเลื่อนตามปกติ
 * มือถือ (≤ 860px)
 *   - หัว + ภาพตัวอย่าง (.viz) ค้างจอทั้งคู่ · ย่อภาพให้หัว+ภาพรวมกันราว 55% ของความสูงจอ
 * ท้ายหน้าสั้น (เช่น switchframe.html มีแค่ footer ต่อจากตัวเลือก): ใส่ <body data-fx-end="fit"> ให้คอลัมน์ที่ติดจอ
 *   ไม่ไหลขึ้นไปอยู่ใต้หัวตอนเลื่อนถึงท้ายหน้า (คิดระยะท้ายหน้าเข้าไปในความสูงที่ใช้ได้ ถ้ายังไม่พอ ให้คอลัมน์ล้นลงที่ว่างท้ายหน้า)
 *   หน้าแบบ "viz panel / sum panel" ที่ไม่ได้ใส่ค่านี้เอง: เปิดให้อัตโนมัติ (autoEnd) + ย้ายกล่อง .info ใต้ .app เข้าแถวสุดท้ายของ .app
 *   (ของที่ติดจอค้างได้แค่ในกรอบ .app) ภาพจึงค้างจนสุดหน้า · จอคอมกล่อง .info อยู่คอลัมน์ขวา มือถืออยู่ท้ายสุดเหมือนเดิม
 * จอเตี้ยมาก (fx-compact): ถ้า fx-tight ยังไม่พอ กล่องภาพใช้ระยะขอบ/ปุ่มขนาดเดียวกับมือถือ (ข้อความอยู่ครบ)
 * หน้าที่ autoEnd เปิดให้ (จอคอม): ป้ายใต้ชื่อสินค้าอยู่แถวเดียวกัน (.fx-tags) · กล่องราคาตอน fx-tight ไม่เลื่อนทั้งกล่อง
 *   ราคา + จำนวน + แถวปุ่มอยู่กับที่ เลื่อนเฉพาะข้อความ (.fx-more: ราคาตามจำนวน รายการ แชต รหัสแบบ) · ลำดับที่เห็นตอนไม่ tight และมือถือเท่าเดิม (ใช้ order)
 * หน้าที่ย่อภาพเอง (snack.html) ใส่ <body data-fx-fit="own"> แล้วอ่านค่า FxStickyHead.hdr() · ความสูงหัวเปลี่ยน → event 'fx:hdr'
 * ไม่เปลี่ยนข้อความ ราคา รูป สี ฟอนต์
 */
(function () {
  'use strict';
  var header = document.querySelector('.wrap > header') || document.querySelector('header');
  if (!header) return;
  var root = document.documentElement;
  var app = document.querySelector('.app');
  var viz = app && app.querySelector(':scope > .viz, :scope > .side > .viz');
  var MOBILE = '(max-width: 860px)';
  var MOBILE_SHARE = 0.55;   // หัว + ภาพ บนมือถือ ไม่เกินราวนี้ของความสูงจอ
  var GAP = 12;              // ช่องว่างใต้หัวตอนค้าง (จอคอม)

  var css = '' +
    '.fx-sticky-head { position: sticky; top: var(--fx-hdr-top, 0px); z-index: 30; background: var(--bg);' +
    '  box-shadow: 0 0 0 100vmax var(--bg); clip-path: inset(0 -100vmax calc(-1 * var(--fx-band, 0px)) -100vmax); }' +
    '.fx-tags, .fx-more { display: contents; }' +
    '@media (min-width: 861px) {' +
    '  :root { --fx-band: ' + GAP + 'px; }' +
    '  .app.fx-has-side { grid-template-areas: "side panel" !important; grid-template-rows: auto !important; }' +
    '  .fx-side { grid-area: side; min-width: 0; display: flex; flex-direction: column; gap: 20px; }' +
    '  .fx-stick { position: sticky !important; top: calc(var(--fx-hdr, 0px) + ' + GAP + 'px) !important; align-self: start; }' +
    // จอเตี้ยมาก: คอลัมน์ซ้ายสูงเท่าจอ กล่องสรุปเลื่อนในตัว ปุ่มสั่งซื้อติดขอบล่างกล่อง (หน้าตาปุ่มเหมือนเดิม)
    '  .fx-side.fx-tight { max-height: calc(100vh - var(--fx-hdr, 0px) - ' + (GAP * 2) + 'px); }' +
    '  .fx-side.fx-tight > .viz { flex: none; }' +
    '  .fx-side.fx-tight > .summary { flex: 1 1 auto; min-height: 0; overflow-y: auto; overscroll-behavior: contain; }' +
    '  .fx-side.fx-tight .order-btn { position: sticky; bottom: 0; z-index: 1; box-shadow: 0 0 0 10px var(--surface); }' +
    // cart.js ห่อปุ่มสั่งซื้อไว้ใน .fxc-row (ใส่ตะกร้า + ซื้อเลย) → ทั้งแถวติดขอบล่างกล่องแทนปุ่มเดี่ยว
    '  .fx-side.fx-tight .fxc-row { position: sticky; bottom: 0; z-index: 1; background: var(--surface); box-shadow: 0 10px 0 10px var(--surface); }' +
    '  .fx-side.fx-tight .fxc-row > .order-btn { position: static; box-shadow: none; }' +
    '  .fx-side.fx-compact { gap: 12px; }' +
    '  .fx-side.fx-compact .pvbox { padding: 8px; gap: 6px; }' +
    '  .fx-side.fx-compact .pvtools .btn { min-height: 32px; padding: 4px 10px; font-size: 13px; }' +
    '  .fx-side.fx-compact .viewsw button { min-height: 28px; padding: 3px 12px; font-size: 12.5px; }' +
    '  .app.fx-has-info { grid-template-areas: "side panel" "side info" !important; grid-template-rows: auto 1fr !important; }' +
    '  .app.fx-has-info > .info { grid-template-columns: minmax(0, 1fr); }' +
    '  .fx-side.fx-tight .order-btn[aria-disabled="true"] { opacity: 1; background: color-mix(in srgb, var(--accent) 45%, var(--surface)); color: color-mix(in srgb, var(--accent-ink) 45%, var(--surface)); }' +
    '  .fx-tags { display: flex; flex-wrap: wrap; gap: 4px 8px; }' +
    '  .fx-tags > .tag { margin-top: 0; }' +
    // กล่องราคา: เลื่อนเฉพาะข้อความ (.fx-more) · จำนวนวางข้อความกับปุ่มในแถวเดียว
    '  .fx-side.fx-tight > .fx-sum { overflow: visible; gap: 8px; padding-block: 14px; }' +
    '  .fx-side.fx-tight > .fx-sum > * { flex: none; }' +
    '  .fx-side.fx-tight > .fx-sum > .fx-more { display: flex; flex-direction: column; gap: 10px; flex: 1 1 auto; min-height: 0; overflow-y: auto; overscroll-behavior: contain; order: 1; }' +
    '  .fx-side.fx-tight > .fx-sum > .fx-more > * { flex: none; }' +
    '  .fx-side.fx-tight > .fx-sum > .step { flex-direction: row; align-items: center; justify-content: space-between; }' +
    '  .fx-side.fx-tight > .fx-sum > .fxc-row { position: static; box-shadow: none; }' +
    '  .fx-side.fx-compact > .fx-sum { padding-block: 10px; gap: 6px; }' +
    '}' +
    '.fx-sum > .price-row { order: 0; } .fx-sum .tiers { order: 1; } .fx-sum > .step { order: 2; } .fx-sum .lines { order: 3; }' +
    '.fx-sum > .fxc-row, .fx-sum > .order-btn { order: 4; } .fx-sum > .fx-more > :not(.tiers):not(.lines) { order: 5; }' +
    '.app.fx-has-info > .info { grid-area: info; min-width: 0; }' +
    '@media (max-width: 860px) {' +
    '  .app.fx-has-info { grid-template-areas: "viz" "panel" "sum" "info" !important; }' +
    '  .fx-side { display: contents; }' +
    '  .app > .viz, .app > .side > .viz, .app > .fx-side > .viz { position: sticky; top: var(--fx-hdr, 0px) !important; z-index: 5; background: var(--bg); }' +
    '}';
  var st = document.createElement('style');
  st.id = 'fx-sticky-head-css';
  st.textContent = css;
  document.head.appendChild(st);
  header.classList.add('fx-sticky-head');

  // ---- จัดคอลัมน์ซ้าย (จอคอม) ----
  var side = app && app.querySelector(':scope > .side');
  var sum = app && app.querySelector(':scope > .summary');
  var panel = app && app.querySelector(':scope > .panel');
  var cols = []; // องค์ประกอบที่ค้างจอบนคอม
  var more = null;  // ส่วนข้อความที่เลื่อนได้ในกล่องราคา (.fx-more)
  var made = false; // คอลัมน์ซ้ายที่ไฟล์นี้สร้างเอง
  if (side) {
    cols.push(side);
  } else if (app && viz && sum && panel) {
    side = document.createElement('div');
    side.className = 'fx-side';
    app.insertBefore(side, viz);
    side.appendChild(viz);
    side.appendChild(sum);
    app.classList.add('fx-has-side');
    made = true;
    cols.push(side);
  } else if (app && viz && sum) {
    // รูปจริงเป็นคอลัมน์ที่สูงกว่าอยู่แล้ว (ติดไม่ได้ในช่องกริดตัวเอง) → ให้กล่องสั่งซื้อติดจอใต้หัว
    cols.push(sum);
  }

  var ownFit = document.body && document.body.getAttribute('data-fx-fit') === 'own';
  var endFit = document.body && document.body.getAttribute('data-fx-end') === 'fit';
  var autoEnd = made && !ownFit && !endFit;
  if (autoEnd) {
    endFit = true;
    var info = app.nextElementSibling;
    if (info && info.classList.contains('info')) { app.appendChild(info); app.classList.add('fx-has-info'); }
    tidy();
  }
  // จัดกลุ่มครั้งเดียวตอนเปิดหน้า: ป้ายใต้ชื่อ → .fx-tags · ข้อความในกล่องราคา → .fx-more (ไม่ย้ายปุ่ม/จำนวน โฟกัสจึงไม่หลุด)
  function tidy() {
    var tags = header.querySelectorAll(':scope > .tag');
    if (tags.length > 1) {
      var tw = document.createElement('div');
      tw.className = 'fx-tags';
      header.insertBefore(tw, tags[0]);
      for (var i = 0; i < tags.length; i++) tw.appendChild(tags[i]);
    }
    if (!sum.querySelector(':scope > .step .qty') || !sum.querySelector('.order-btn')) return;
    more = document.createElement('div');
    more.className = 'fx-more';
    Array.prototype.slice.call(sum.children).forEach(function (e) {
      if (!e.matches('.price-row, .step, .fxc-row, .order-btn')) more.appendChild(e);
    });
    sum.appendChild(more);
    sum.classList.add('fx-sum');
  }
  // ภาพ 3 มิติที่คำนวณขนาดกล้องตามกรอบเอง (ResizeObserver): <body data-fx-stage="fill"> ย่อด้วยความสูงแทนความกว้าง
  var fillStage = document.body && document.body.getAttribute('data-fx-stage') === 'fill';
  var foot = endFit ? document.querySelector('.wrap > footer') : null;
  var hdr = 0;

  function measure() {
    // แถวโลโก้ (ลูกตัวแรกของหัว ถ้าเป็น .brand) เลื่อนพ้นจอ ส่วนที่เหลือค้าง
    var brand = header.firstElementChild;
    var off = 0;
    if (brand && brand.classList.contains('brand') && header.children.length > 1) {
      var second = header.children[1];
      off = second.getBoundingClientRect().top - header.getBoundingClientRect().top - parseFloat(getComputedStyle(second).marginTop || 0);
      if (!(off > 0)) off = 0;
    }
    var prev = hdr;
    hdr = Math.ceil(header.offsetHeight - off);
    if (prev && prev !== hdr) setTimeout(function () { window.dispatchEvent(new Event('fx:hdr')); }, 0);
    root.style.setProperty('--fx-hdr-top', (-off) + 'px');
    root.style.setProperty('--fx-hdr', hdr + 'px');
  }

  // สื่อหลักของภาพตัวอย่าง (svg / รูป / เวที 3 มิติ) ตัวที่ใหญ่สุดที่มองเห็น
  function mainMedia() {
    if (!viz) return null;
    var list = viz.querySelectorAll('#pv > svg, #pv > img, #pv > canvas, img.photo, .stage3d:not([hidden]), .stage');
    var best = null, area = 0;
    for (var i = 0; i < list.length; i++) {
      var r = list[i].getBoundingClientRect();
      if (r.width * r.height > area) { area = r.width * r.height; best = list[i]; }
    }
    return best;
  }

  var shrunk = [];
  function resetShrink() {
    shrunk.forEach(function (e) { e.style.maxWidth = ''; e.style.marginInline = ''; e.style.minHeight = ''; e.style.height = ''; e.style.aspectRatio = ''; });
    shrunk = [];
  }
  // ย่อสื่อหลักแบบคงสัดส่วน (จำกัดความกว้าง) ให้ box สูงไม่เกิน budget
  function shrinkTo(box, budget, minH) {
    var m = mainMedia();
    if (!m) return box.offsetHeight <= budget;
    // เวที 3 มิติ มีปุ่ม/คำแนะนำซ้อนในกรอบ ย่อได้ไม่ต่ำกว่า 300px ไม่ให้ปุ่มทับข้อความ
    // (fx-compact ใช้เฉพาะหน้าที่ปุ่มอยู่นอกกรอบภาพ จึงย่อต่อได้)
    if (m.matches('.stage, .stage3d') && !window.matchMedia(MOBILE).matches && !(side && side.classList.contains('fx-compact'))) minH = Math.max(minH, 300);
    for (var k = 0; k < 3; k++) {
      var over = box.offsetHeight - budget;
      if (over <= 1) return true;
      var pv = m.closest('.pvbox');
      if (pv && shrunk.indexOf(pv) < 0) { pv.style.minHeight = '0px'; shrunk.push(pv); continue; }
      var mr = m.getBoundingClientRect(), w = mr.width, h = mr.height; // svg ไม่มี offsetWidth
      if (!w || !h) return false;
      var nh = Math.max(minH, h - over);
      if (nh >= h - 0.5) return false;
      if (fillStage && m.matches('.stage, .stage3d')) {
        // ภาพ 3 มิติ: ลดความสูง คงความกว้างเต็มช่อง (กล้องคำนวณสัดส่วนใหม่เอง) ปุ่ม/คำแนะนำในกรอบไม่ชนกัน
        m.style.aspectRatio = 'auto';
        m.style.height = Math.floor(nh) + 'px';
      } else {
        m.style.maxWidth = Math.floor(w * nh / h) + 'px';
        m.style.marginInline = 'auto';
      }
      if (shrunk.indexOf(m) < 0) shrunk.push(m);
    }
    return box.offsetHeight - budget <= 1;
  }

  var busy = false;
  function fit() {
    if (busy) return;
    busy = true;
    try {
      measure();
      if (ownFit) return;
      resetShrink();
      var vh = window.innerHeight;
      if (window.matchMedia(MOBILE).matches) {
        cols.forEach(function (c) { c.classList.remove('fx-stick'); c.style.marginBottom = ''; c.style.maxHeight = ''; });
        if (foot) foot.style.paddingLeft = '';
        if (viz) shrinkTo(viz, Math.round(vh * MOBILE_SHARE) - hdr, 90);
      } else {
        var budget = vh - hdr - GAP * 2;
        cols.forEach(function (c) {
          c.style.marginBottom = '';
          if (foot) foot.style.paddingLeft = '';
          if (endFit && c === side && app) {
            // ระยะจากท้าย .app ถึงท้ายหน้า: ตอนเลื่อนสุด คอลัมน์ติดจอจะถูกดันขึ้นด้วยระยะนี้
            var tail = Math.max(0, root.scrollHeight - (app.getBoundingClientRect().bottom + window.scrollY));
            var room = vh - hdr - GAP - tail;       // ความสูงที่คอลัมน์ใช้ได้โดยไม่มุดใต้หัวตอนเลื่อนสุด
            if (!autoEnd && room < budget && fitCol(c, room)) return;
            // ตอนเปิดหน้า (ยังไม่เลื่อน) แถวโลโก้ดันคอลัมน์ลง → เผื่อไว้ให้ปุ่มซื้อเห็นตั้งแต่แรก ถ้าภาพไม่เล็กกว่า LEAD_IMG
            var lead = vh - (app.getBoundingClientRect().top + window.scrollY) - 8;
            if ((autoEnd && lead < budget && fitCol(c, lead, LEAD_IMG)) || fitCol(c, budget)) {
              var over = c.offsetHeight - room;     // ยังเกิน → ให้ล้นลงที่ว่างท้ายหน้า (ไม่เกินระยะท้ายหน้า)
              if (over > 0) {
                c.style.marginBottom = -Math.min(over, tail) + 'px';
                // footer อยู่ในที่ว่างนั้น → จัดข้อความ footer ไปอยู่กลางพื้นที่ขวาของคอลัมน์ ไม่ให้โดนบัง (ข้อความเหมือนเดิม)
                if (foot) foot.style.paddingLeft = Math.max(0, Math.ceil(c.getBoundingClientRect().right - foot.getBoundingClientRect().left + 20)) + 'px';
              }
            }
            return;
          }
          fitCol(c, budget);
        });
      }
    } finally { busy = false; }
  }

  var SUM_MIN = 142; // กล่องสรุปเตี้ยสุดที่ยังเห็นราคา + แถวปุ่มสั่งซื้อครบ
  var LEAD_IMG = 130; // ภาพเตี้ยสุดที่ยอมย่อเพื่อให้ปุ่มซื้อเห็นตั้งแต่เปิดหน้า
  var MORE_MIN = 24; // ส่วนข้อความที่เลื่อนได้ เห็นอย่างน้อย 1 บรรทัด
  function sumMin() { // ความสูงกล่องที่ ราคา + จำนวน + ปุ่ม อยู่ครบ (วัดตอนใส่ fx-tight fx-compact)
    if (!more) return SUM_MIN;
    var cs = getComputedStyle(sum), h = parseFloat(cs.paddingTop) + parseFloat(cs.paddingBottom), n = 0;
    for (var i = 0; i < sum.children.length; i++) {
      var e = sum.children[i], eh = e === more ? MORE_MIN : e.offsetHeight;
      if (eh) { h += eh; n++; }
    }
    return Math.ceil(h + (n - 1) * (parseFloat(cs.rowGap) || 0));
  }
  function tight(c, budget) {
    c.classList.add('fx-tight');
    c.style.maxHeight = budget + 'px'; // = ค่าใน CSS (fx-tight) ยกเว้นตอนคิดระยะท้ายหน้า (data-fx-end)
    var ob = sum.querySelector('.order-btn');
    var ok = c.offsetHeight <= budget + 1 && (more ? more.clientHeight >= Math.min(more.scrollHeight, MORE_MIN) - 1 : sum.clientHeight >= Math.min(sum.scrollHeight, 130)) && (!ob || ob.getBoundingClientRect().bottom <= c.getBoundingClientRect().bottom + 1);
    if (!ok) { c.classList.remove('fx-tight'); c.style.maxHeight = ''; }
    return ok;
  }

  function fitCol(c, budget, minImg) {
    var box = more || sum, keep = box ? box.scrollTop : 0; // กล่องสรุปที่เลื่อนค้างไว้ (fx-tight) ไม่เด้งกลับบนสุดตอนคิดขนาดใหม่
    c.classList.remove('fx-tight', 'fx-compact');
    c.style.maxHeight = '';
    resetShrink();
    var isSide = c === side, ok = c.offsetHeight <= budget;
    // ภาพตัวอย่างย่อได้ แต่ไม่เล็กกว่าราว 30% ของพื้นที่
    if (!ok && (isSide || c === viz)) ok = shrinkTo(c, budget, Math.max(120, Math.round(budget * 0.3)));
    if (!ok && isSide && sum) {
      ok = tight(c, budget);
      if (!ok && autoEnd) {
        // ยังไม่พอ: กล่องภาพใช้ระยะแบบมือถือ แล้วย่อภาพให้เหลือที่พอโชว์ราคา + แถวปุ่ม
        resetShrink();
        c.classList.add('fx-tight', 'fx-compact');
        shrinkTo(viz, budget - 12 - sumMin(), minImg || 72);
        ok = tight(c, budget);
        if (!ok) c.classList.remove('fx-compact');
      }
      if (ok && keep) box.scrollTop = keep;
    }
    c.classList.toggle('fx-stick', ok);
    if (!ok && (isSide || c === viz)) resetShrink();
    return ok;
  }

  var raf = 0;
  function schedule() { if (raf) return; raf = requestAnimationFrame(function () { raf = 0; fit(); }); }
  window.addEventListener('resize', function () { measure(); schedule(); });
  window.addEventListener('load', schedule);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(schedule);
  // ภาพตัวอย่าง/สรุปเปลี่ยน (เลือกสี เพิ่มรายการ) → คิดใหม่
  if (window.MutationObserver) {
    var mo = new MutationObserver(schedule);
    cols.concat(viz ? [viz] : []).forEach(function (c) { mo.observe(c, { childList: true, subtree: true, characterData: true }); });
    mo.observe(header, { childList: true, subtree: true, characterData: true });
  }
  measure();
  schedule();

  window.FxStickyHead = { hdr: function () { return hdr; }, refit: schedule };
})();
