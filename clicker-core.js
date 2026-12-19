// กฎกลางของ Clicker (Mini Snack Clicker และซีรีส์ถัดไป) · ใช้ร่วมกัน: snack.html (หน้าเลือกปุ่ม) + shop-order.html (หน้าสั่งซื้อ)
// ข้อมูลทั้งหมดอยู่ใน clicker-items.json · ราคาคิดจากรหัส + ไฟล์ข้อมูลเท่านั้น (ไม่เชื่อราคาจาก URL)
// รหัสชุด: <code ซีรีส์>.<id ฐาน 1 ตัว><ขนาด หรือ doubleTag>.<id ปุ่ม คั่นด้วย -> เช่น SN1.k4d.bg-d2-cy
// ราคา (ต่อซีรีส์ หรือ ต่อฐาน):
//   perBase ที่ฐาน > perBase ที่ซีรีส์ > ขนาด × perSlot ของซีรีส์
//   เช่น อาหาร perSlot 50 · ชั้นวาง Shelf perSlot 89 · ชั้นวาง Shop perBase 499 (ฐาน sizes [2]) — เพิ่มใน clicker-items.json ได้เลย ไม่ต้องแก้โค้ด
(function (g) {
  'use strict';
  var cache = null;
  function load() {
    if (!cache) cache = fetch('clicker-items.json', { cache: 'no-cache' })
      .then(function (r) { if (!r.ok) throw new Error('http ' + r.status); return r.json(); })
      .catch(function (e) { cache = null; throw e; });
    return cache;
  }
  var slotsOf = function (it) { return it && it.slots === 2 ? 2 : 1; };
  var visible = function (x) { return x && !x.hide; };
  function seriesById(D, id) { return ((D && D.series) || []).find(function (s) { return s.id === id; }) || null; }
  function seriesByCode(D, code) { return ((D && D.series) || []).find(function (s) { return s.code === code; }) || null; }
  function priceOf(S, base, size) {
    if (base && base.perBase != null) return Number(base.perBase) || 0;
    if (S && S.perBase != null) return Number(S.perBase) || 0;
    return (Number(size) || 0) * (Number(S && S.perSlot) || 0);
  }
  function isDouble(S, size, bigs) { var d = S && S.doubleTag ? parseInt(S.doubleTag, 10) : 0; return !!d && size === d && bigs > 0; }
  function sizeText(size, dbl) { return size + ' ช่อง' + (dbl ? ' (ช่องคู่)' : ''); }
  // ข้อความราคาสำหรับลูกค้า เช่น "2 ช่อง ฿100 · 4 ช่อง ฿200" (ไม่ใช้คำว่า "เริ่ม")
  function priceText(S) {
    var fmt = function (n) { return '฿' + Number(n).toLocaleString('th-TH'); };
    var bases = (S.bases || []).filter(visible), sizes = S.sizes || [];
    var per = {};
    sizes.forEach(function (n) { bases.forEach(function (b) { if ((b.sizes || []).indexOf(n) >= 0) { var p = priceOf(S, b, n); (per[n] = per[n] || []).indexOf(p) < 0 && per[n].push(p); } }); });
    return sizes.filter(function (n) { return per[n]; }).map(function (n) { var a = per[n].sort(function (x, y) { return x - y; }); return n + ' ช่อง ' + (a.length > 1 ? fmt(a[0]) + '–' + fmt(a[a.length - 1]) : fmt(a[0])); }).join(' · ');
  }

  // ตรวจรหัสหนึ่งชุด → {ok:true, code, S, base, size, double, items, price, name, label, detail} หรือ {ok:false, code, msg}
  // opts.allowHidden = true ให้ซีรีส์ที่ซ่อนอยู่ผ่าน (ใช้ทดสอบเท่านั้น หน้าสั่งซื้อไม่ส่งค่านี้)
  function parse(D, raw, opts) {
    opts = opts || {};
    var code = String(raw == null ? '' : raw).trim().replace(/\s+/g, '');
    var bad = function (msg) { return { ok: false, code: code, msg: msg }; };
    var m = /^([A-Za-z]{2}\d+)\.([a-z0-9])([0-9]+[a-z]?)\.([a-z0-9]+(?:-[a-z0-9]+)*)$/.exec(code);
    if (!m) return bad('รหัสชุดไม่ถูกต้อง');
    var S = seriesByCode(D, m[1].toUpperCase());
    if (!S || (S.hide && !opts.allowHidden)) return bad('ชุดแบบนี้ยังสั่งทางเว็บไม่ได้');
    var base = (S.bases || []).find(function (b) { return b.id === m[2]; });
    if (!base) return bad('รหัสชุดไม่ถูกต้อง');
    if (base.hide) return bad('ฐาน' + base.th + 'ไม่มีให้เลือกแล้ว');
    var dTag = S.doubleTag || '', dbl = !!dTag && m[3] === dTag, size = parseInt(m[3], 10);
    if (!dbl && !/^\d+$/.test(m[3])) return bad('รหัสชุดไม่ถูกต้อง');
    if ((S.sizes || []).indexOf(size) < 0 || (base.sizes || []).indexOf(size) < 0) return bad('ฐาน' + base.th + 'ไม่มีขนาด ' + size + ' ช่อง');
    var byId = {}; (S.items || []).forEach(function (it) { byId[it.id] = it; });
    var items = [], ids = m[4].split('-');
    for (var i = 0; i < ids.length; i++) {
      var it = byId[ids[i]];
      if (!it) return bad('รหัสชุดไม่ถูกต้อง');
      if (it.hide) return bad(it.th + 'ไม่มีให้เลือกแล้ว');
      items.push(it);
    }
    var used = items.reduce(function (a, it) { return a + slotsOf(it); }, 0);
    var bigs = items.filter(function (it) { return slotsOf(it) === 2; }).length;
    var maxBig = S.maxBigPerBase == null ? 1 : S.maxBigPerBase;
    if (bigs > maxBig) return bad('ฐานหนึ่งใส่ชิ้นใหญ่ได้ ' + maxBig + ' ชิ้น');
    if (used < size) return bad('ชุดนี้ยังไม่เต็มกล่อง (ขาดอีก ' + (size - used) + ' ช่อง)');
    if (used > size) return bad('ใส่เกินขนาดฐาน ' + size + ' ช่อง');
    if (dbl !== isDouble(S, size, bigs)) return bad('รหัสชุดไม่ถูกต้อง');
    var norm = S.code + '.' + base.id + (dbl ? dTag : String(size)) + '.' + ids.join('-');
    var label = base.th + ' ' + sizeText(size, dbl) + ': ' + items.map(function (it) { return it.th; }).join(', ');
    return { ok: true, code: norm, S: S, base: base, size: size, double: dbl, items: items, price: priceOf(S, base, size),
      name: S.en || S.th, label: label, detail: label + ' [' + norm + ']' };
  }

  // วางในฐาน: ชิ้นใหญ่ลงช่องคู่ (แถวล่าง) · ชิ้นเล็กเรียงตามลำดับที่เลือก · คืน [{it, big}]
  function layout(S, size, items) {
    var big = items.filter(function (it) { return slotsOf(it) === 2; }), small = items.filter(function (it) { return slotsOf(it) === 1; }), cells = [], i;
    if (size === 2) { if (big.length) cells.push({ it: big[0], big: true }); else { cells.push({ it: small[0] }); cells.push({ it: small[1] }); } }
    else if (isDouble(S, size, big.length)) { cells.push({ it: small[0] }); cells.push({ it: small[1] }); cells.push({ it: big[0], big: true }); }
    else for (i = 0; i < size; i++) cells.push({ it: small[i] });
    return cells;
  }
  // รูปชุดสำหรับตะกร้า/รูปสรุปออเดอร์ → Promise<dataURL jpeg>
  function shot(S, base, size, items) {
    return new Promise(function (done) {
      var C = 120, G = 10, P = 14, rows = size === 2 ? 1 : Math.ceil(size / 2), W = P * 2 + 2 * C + G, H = P * 2 + rows * C + (rows - 1) * G;
      var cv = document.createElement('canvas'); cv.width = W + 40; cv.height = H + 40; var g = cv.getContext('2d');
      g.fillStyle = '#F3ECE4'; g.fillRect(0, 0, cv.width, cv.height);
      g.fillStyle = (base && base.color) || '#ddd'; g.beginPath(); if (g.roundRect) g.roundRect(20, 20, W, H, 18); else g.rect(20, 20, W, H); g.fill();
      var cells = layout(S, size, items), pos = [], k = 0;
      cells.forEach(function (c) { var r = Math.floor(k / 2), q = k % 2; if (c.big) { pos.push([20 + P, 20 + P + r * (C + G), C * 2 + G, C]); k += 2; } else { pos.push([20 + P + q * (C + G), 20 + P + r * (C + G), C, C]); k += 1; } });
      var pending = cells.length;
      var end = function () { if (--pending > 0) return; try { done(cv.toDataURL('image/jpeg', 0.85)); } catch (e) { done(''); } };
      if (!pending) { pending = 1; end(); return; }
      cells.forEach(function (c, j) {
        var p = pos[j]; g.fillStyle = '#FBF7F0'; g.fillRect(p[0], p[1], p[2], p[3]);
        if (!c.it) { end(); return; }
        var im = new Image(); im.onload = function () { g.save(); g.globalCompositeOperation = 'multiply'; g.drawImage(im, p[0], p[1], p[2], p[3]); g.restore(); end(); }; im.onerror = end;
        im.src = (S.imgDir || '') + c.it.img;
      });
    });
  }
  // เก็บรูปชุดไว้ให้หน้าสั่งซื้อ (โดเมนเดียวกัน) · fxClkImg:<รหัส> · เก็บล่าสุด 30 ชุด
  function saveImg(code, url) {
    if (!url) return;
    try { var K = 'fxClkImgs', l = JSON.parse(localStorage.getItem(K) || '[]').filter(function (x) { return x !== code; }); l.unshift(code); while (l.length > 30) localStorage.removeItem('fxClkImg:' + l.pop()); localStorage.setItem('fxClkImg:' + code, url); localStorage.setItem(K, JSON.stringify(l)); } catch (e) {}
  }
  function getImg(code) { try { return localStorage.getItem('fxClkImg:' + code) || ''; } catch (e) { return ''; } }

  g.FxClk = { load: load, parse: parse, priceOf: priceOf, priceText: priceText, isDouble: isDouble, sizeText: sizeText, layout: layout, shot: shot, saveImg: saveImg, getImg: getImg, seriesById: seriesById, seriesByCode: seriesByCode, slotsOf: slotsOf };
})(window);
