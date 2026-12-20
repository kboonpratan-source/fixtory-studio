/**
 * Fixtory Studio · ค่าคอมขั้นบันได — ไฟล์เสริม TierCommission.gs (20 ธ.ค. 2569 · Fixtory Web)
 * ------------------------------------------------------------------------------------------
 * อ่านชีตอย่างเดียว ไม่เขียน/ไม่แก้ข้อมูลในชีตเลย · ไม่ต้องแก้ Code.gs
 *
 * วิธีใส่ (ครั้งเดียว):
 *   1. เปิด Apps Script ของชีต Fixtory Orders → กด + ข้าง "Files" → Script → ตั้งชื่อ TierCommission
 *   2. ลบของเดิมในไฟล์ใหม่ทิ้ง แล้ววางไฟล์นี้ทั้งไฟล์ (ครั้งหน้าที่มีเวอร์ชันใหม่ ก็วางทับทั้งไฟล์ได้เลย)
 *   3. Deploy → Manage deployments → ดินสอ → Version: New version → Deploy (URL เดิม)
 *   4. ทดสอบ: เปิด  [URL เว็บแอป]?tier=1&sale=test  ต้องเห็นข้อความที่ขึ้นต้นด้วย {"result":"success"
 *
 * ที่ไฟล์นี้เพิ่ม:
 *   ?tier=1&sale=ชื่อ           → JSON ออเดอร์ของตัวแทนคนนั้น (ไม่มีเบอร์/ที่อยู่) ให้หน้า sales.html บนเว็บคิดขั้น
 *   ?tier=1&all=1&key=รหัสแอดมิน → JSON ออเดอร์ที่มีตัวแทนทุกคน (พร้อมรอบจ่ายค่าคอม) ให้หน้า commission.html
 *   ?sale=ชื่อ (หน้ายอดเดิม)     → เพิ่มแถบลิงก์ด้านบนไปหน้ายอดแบบขั้นบนเว็บ (ส่วนอื่นของหน้าเดิมเหมือนเดิมทุกอย่าง)
 * ตัวเลขขั้น/เรต/รายการยกเว้น อยู่ที่ไฟล์ commission.js บนเว็บที่เดียว ไฟล์นี้แค่ส่งข้อมูล
 *
 * ถ้าข้อ 4 ไม่ขึ้น {"result":"success" (บางโปรเจกต์โหลดไฟล์คนละลำดับ) ให้เพิ่ม 1 บรรทัดนี้
 * เป็นบรรทัดแรกในฟังก์ชัน doGet ของ Code.gs แล้ว Deploy ใหม่:
 *   if (e && e.parameter && e.parameter.tier) return fxTierJson_(e.parameter);
 */

var FX_TIER_SITE = 'https://fixtory-studio.pages.dev';

// ครอบ doGet เดิม: ?tier=… ตอบ JSON ของไฟล์นี้ · ที่เหลือส่งต่อให้ doGet เดิมทุกกรณี
(function (root) {
  var prev = root.doGet;
  if (typeof prev !== 'function' || prev.__fxTier) return;
  var wrapped = function (e) {
    var p = (e && e.parameter) || {};
    if (p.tier) return fxTierJson_(p);
    var out = prev.apply(this, arguments);
    if (p.sale && !p.report && !p.dash) { try { out = fxTierBanner_(out, String(p.sale)); } catch (x) {} }
    return out;
  };
  wrapped.__fxTier = true;
  root.doGet = wrapped;
})(typeof globalThis !== 'undefined' ? globalThis : this);

function fxTierOut_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

function fxTierJson_(p) {
  try {
    var adminMode = String(p.all || '') === '1';
    if (adminMode && (typeof ADMIN_KEY === 'undefined' || String(p.key || '') !== ADMIN_KEY)) {
      return fxTierOut_({ result: 'error', message: 'รหัสไม่ถูกต้อง' });
    }
    var want = String(p.sale || '').trim().toLowerCase();
    if (!adminMode && !want) return fxTierOut_({ result: 'error', message: 'ไม่มีชื่อตัวแทน' });

    var ss = SpreadsheetApp.getActiveSpreadsheet();
    var sheet = ss.getSheetByName('Orders') || ss.getActiveSheet();
    var data = sheet.getDataRange().getValues();
    var head = data[0].map(function (h) { return String(h).trim().replace(/\s+/g, ''); });
    function col(names) {
      for (var i = 0; i < names.length; i++) {
        var j = head.indexOf(String(names[i]).replace(/\s+/g, ''));
        if (j !== -1) return j;
      }
      return -1;
    }
    var C = {
      d: col(['วันที่']), no: col(['เลขที่ออเดอร์']), sale: col(['Sale/ตัวแทนขาย']),
      price: col(['ราคารวม (ตัวเลข)']), status: col(['สถานะ']), pay: col(['สถานะการชำระเงิน']),
      round: col(['รอบจ่ายค่าคอม']), name: col(['ชื่อลูกค้า']),
      product: col(['สินค้า', 'ชื่อสินค้า', 'Product', 'รายการสินค้า']),
      detail: col(['รายละเอียด', 'รายละเอียดสินค้า', 'ตัวเลือก']),
      kc1: col(['ตัวที่1']), kcCol: col(['คอลเลกชัน'])
    };
    var miss = ['d', 'no', 'sale', 'price', 'status', 'pay'].filter(function (k) { return C[k] === -1; });
    if (miss.length) return fxTierOut_({ result: 'error', message: 'หาหัวตารางไม่เจอ: ' + miss.join(', ') });

    // ข้อความสินค้าสำรอง (สำหรับจับรายการยกเว้น/กลุ่มสินค้า) — ไม่เอาช่องข้อมูลส่วนตัว/ลิงก์
    var PII = /ชื่อลูกค้า|เบอร์|LINE|ที่อยู่|จังหวัด|ไปรษณีย์|หมายเหตุ|สลิป|รูป|Sale|ตัวแทน|อีเมล|email|tracking|เลขพัสดุ/i;
    var textCols = [];
    head.forEach(function (h, i) { if (!PII.test(h) && [C.d, C.no, C.price, C.status, C.pay, C.round].indexOf(i) === -1) textCols.push(i); });

    var tz = Session.getScriptTimeZone();
    var isDate = function (v) { return Object.prototype.toString.call(v) === '[object Date]' && !isNaN(v); };
    var rows = [];
    for (var i = 1; i < data.length; i++) {
      var r = data[i];
      var sale = String(r[C.sale] || '').trim();
      if (!sale) continue;
      if (!adminMode && sale.toLowerCase() !== want) continue;
      var dv = r[C.d];
      var t = textCols.map(function (j) { var v = r[j]; return isDate(v) ? '' : String(v == null ? '' : v).trim(); })
        .filter(function (v) { return v && !/^https?:/i.test(v); }).join(' ').slice(0, 300);
      rows.push({
        no: String(r[C.no] || '').trim(),
        d: isDate(dv) ? dv.toISOString() : String(dv || ''),
        sale: sale,
        price: Number(r[C.price]) || 0,
        status: String(r[C.status] || 'ใหม่').trim(),
        pay: String(r[C.pay] || 'รอโอน').trim(),
        round: C.round === -1 ? '' : (isDate(r[C.round]) ? Utilities.formatDate(r[C.round], tz, 'yyyy-MM-dd') : String(r[C.round] || '').trim()),
        name: C.name === -1 ? '' : String(r[C.name] || '').trim(),
        product: C.product === -1 ? '' : String(r[C.product] || '').trim(),
        detail: C.detail === -1 ? t : (String(r[C.detail] || '').trim() || t),
        kc: (C.kc1 !== -1 && String(r[C.kc1] || '').trim() !== '') || (C.kcCol !== -1 && String(r[C.kcCol] || '').trim() !== '')
      });
    }
    return fxTierOut_({ result: 'success', sale: want, hasRound: C.round !== -1, rows: rows, at: new Date().toISOString() });
  } catch (err) {
    return fxTierOut_({ result: 'error', message: String(err && err.message || err) });
  }
}

// แถบลิงก์บนหน้ายอดเดิม (?sale=) → หน้ายอดแบบขั้นบนเว็บ · ถ้าแทรกไม่ได้ก็คืนหน้าเดิมตามปกติ
function fxTierBanner_(out, sale) {
  if (!out || typeof out.getContent !== 'function' || typeof out.setContent !== 'function') return out;
  var html = out.getContent();
  if (!html || html.indexOf('fxTierBar') !== -1) return out;
  var url = FX_TIER_SITE + '/sales?sale=' + encodeURIComponent(sale.trim().toLowerCase());
  var bar = '<div id="fxTierBar" style="max-width:720px;margin:0 auto 12px;background:#F5E3D8;color:#2C2420;border-radius:12px;padding:10px 14px;font:14px/1.6 sans-serif">' +
    '📈 ตั้งแต่ยอดเดือน ม.ค. 2570 ค่าคอมคิดแบบขั้น 10% / 12% / 15% — ' +
    '<a href="' + url + '" target="_blank" rel="noopener" style="color:#A3532F;font-weight:700">ดูยอดเดือนนี้ · ขั้นที่อยู่ · ค่าคอมประมาณการ →</a>' +
    '<br><span style="font-size:12.5px;color:#7A6E66">ตัวเลข "ค่าคอม 10%" ด้านล่างเป็นวิธีคิดเดิม ใช้กับยอด ธ.ค. 2569 และก่อนหน้า</span></div>';
  var m = html.match(/<body[^>]*>/i);
  html = m ? html.replace(m[0], m[0] + bar) : bar + html;
  out.setContent(html);
  return out;
}
