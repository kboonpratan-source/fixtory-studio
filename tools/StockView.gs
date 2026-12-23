/**
 * Fixtory Studio · หน้าสต๊อก — ไฟล์เสริม StockView.gs (22 ธ.ค. 2569 · Fixtory Web)
 * ------------------------------------------------------------------------------------------
 * อ่านชีตอย่างเดียว ไม่เขียน/ไม่แก้ข้อมูลในชีตเลย · ไม่ต้องแก้ Code.gs · ใช้ร่วมกับ TierCommission.gs ได้
 *
 * วิธีใส่ (ครั้งเดียว):
 *   1. เปิด Apps Script ของชีต Fixtory Orders → กด + ข้าง "Files" → Script → ตั้งชื่อ StockView
 *   2. ลบของเดิมในไฟล์ใหม่ทิ้ง แล้ววางไฟล์นี้ทั้งไฟล์
 *   3. Deploy → Manage deployments → ดินสอ → Version: New version → Deploy (URL เดิม)
 *   4. เปิดหลังร้าน → สต๊อก ต้องเห็นตาราง
 *
 * ที่ไฟล์นี้เพิ่ม:  ?stock=1&key=รหัสแอดมิน → JSON จำนวนคงเหลือตัวอักษร 3 คอลเลกชัน + สายคล้อง ให้หน้า stock.html
 *
 * ถ้าข้อ 4 ยังขึ้นว่า "ยังไม่ได้ติดตั้ง" ให้เพิ่ม 1 บรรทัดนี้เป็นบรรทัดแรกในฟังก์ชัน doGet ของ Code.gs แล้ว Deploy ใหม่:
 *   if (e && e.parameter && e.parameter.stock) return fxStockJson_(e.parameter);
 */

// ครอบ doGet เดิม (รวมตัวที่ TierCommission.gs ครอบไว้แล้ว): ?stock=… ตอบ JSON ของไฟล์นี้ · ที่เหลือส่งต่อทุกกรณี
(function (root) {
  var prev = root.doGet;
  if (typeof prev !== 'function' || prev.__fxStock) return;
  var wrapped = function (e) {
    var p = (e && e.parameter) || {};
    if (p.stock) return fxStockJson_(p);
    return prev.apply(this, arguments);
  };
  wrapped.__fxStock = true;
  if (prev.__fxTier) wrapped.__fxTier = true;   // กัน TierCommission ครอบซ้ำ
  root.doGet = wrapped;
})(typeof globalThis !== 'undefined' ? globalThis : this);

function fxStockOut_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

function fxStockJson_(p) {
  try {
    if (typeof ADMIN_KEY === 'undefined' || !ADMIN_KEY || String(p.key || '') !== String(ADMIN_KEY)) {
      return fxStockOut_({ result: 'error', code: 'key', message: 'รหัสไม่ถูกต้อง' });
    }
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    var txt = function (v) { return String(v == null ? '' : v).trim(); };
    var num = function (v) { return txt(v) === '' || isNaN(Number(v)) ? null : Number(v); };   // ช่องว่าง/ไม่ใช่ตัวเลข = null
    var isTotal = function (v) { return /^(total|รวม)/i.test(txt(v)); };
    var missing = [];

    var sets = ['Pastel', 'Dark mode', 'Polar White'].map(function (name) {
      var sh = ss.getSheetByName('Keycap Stock - ' + name);
      if (!sh) { missing.push('Keycap Stock - ' + name); return null; }
      var v = sh.getDataRange().getValues(), cols = [];
      v[0].forEach(function (h, i) { if (i > 0 && txt(h) && !isTotal(h)) cols.push(i); });
      return {
        name: name, gid: sh.getSheetId(),
        colors: cols.map(function (i) { return txt(v[0][i]); }),
        rows: v.slice(1).filter(function (r) { return txt(r[0]) && !isTotal(r[0]); })
          .map(function (r) { return { k: txt(r[0]), n: cols.map(function (i) { return num(r[i]); }) }; })
      };
    }).filter(Boolean);

    var straps = null, st = ss.getSheetByName('Strap Stock');
    if (!st) missing.push('Strap Stock');
    else straps = {
      gid: st.getSheetId(),
      rows: st.getDataRange().getValues().slice(1).filter(function (r) { return txt(r[0]) && !isTotal(r[0]); })
        .map(function (r) { return { k: txt(r[0]), n: num(r[1]) }; })
    };
    return fxStockOut_({ result: 'success', stock: 1, sets: sets, straps: straps, missing: missing, at: new Date().toISOString() });
  } catch (err) {
    return fxStockOut_({ result: 'error', message: String(err && err.message || err) });
  }
}
