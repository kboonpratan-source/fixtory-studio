/**
 * Fixtory Studio · วิดีโอในรีวิว — ไฟล์เสริม ReviewVideo.gs (23 ธ.ค. 2569 · Fixtory Web)
 * ------------------------------------------------------------------------------------------
 * ลูกค้าแนบวิดีโอได้ 1 คลิปต่อรีวิว (ไม่เกิน 20 วินาที / 20 MB) · ร้านอนุมัติก่อนขึ้นแคตตาล็อก
 * ไม่ต้องแก้ Reviews.gs · ใช้ร่วมกับ TierCommission.gs และ StockView.gs ได้
 *
 * วิธีใส่ (ครั้งเดียว):
 *   1. เปิด Apps Script ของชีต Fixtory Orders → กด + ข้าง "Files" → Script → ตั้งชื่อ ReviewVideo
 *   2. ลบของเดิมในไฟล์ใหม่ทิ้ง แล้ววางไฟล์นี้ทั้งไฟล์ → กดบันทึก
 *   3. เลือกฟังก์ชัน  rvVideoSetup  ด้านบน → Run (ถ้าขึ้นขออนุญาต Google Drive ให้กด Allow)
 *      ในช่อง Execution log ต้องขึ้น "พร้อมใช้งาน"
 *   4. Deploy → Manage deployments → ดินสอ → Version: New version → Deploy (URL เดิม)
 *   5. เปิดลิงก์รีวิวของออเดอร์ใดก็ได้ ต้องเห็นช่อง "วิดีโอ"
 *
 * ถ้าข้อ 5 ยังไม่เห็นช่องวิดีโอ (บางโปรเจกต์โหลดไฟล์คนละลำดับ) ให้เพิ่ม 1 บรรทัดนี้
 * เป็นบรรทัดแรกในฟังก์ชัน doPost ของ Code.gs แล้ว Deploy ใหม่:
 *   if (typeof fxRvPost_ === 'function' && !e.fxRv) return fxRvPost_(e, doPost);
 *
 * สิ่งที่ไฟล์นี้เขียน:
 *   แท็บ "รีวิว" → คอลัมน์ใหม่ "วิดีโอ" ต่อท้ายคอลัมน์สุดท้าย (คอลัมน์เดิมไม่ขยับ)
 *     รูปแบบในช่อง:  ลิงก์คลิป · รอตรวจ | แสดง | ซ่อน     ← ขึ้นแคตตาล็อกเฉพาะ "แสดง" และรีวิวนั้นต้อง "แสดง" ด้วย
 *   Drive → โฟลเดอร์ "Fixtory Reviews" · คลิปเป็นไฟล์ส่วนตัวจนกว่าร้านจะกดแสดง
 *
 * ทำไมแบ่งส่งเป็นก้อน: Google ไม่ได้ประกาศเพดานขนาดคำขอ POST ของเว็บแอป และ base64 ทำให้ไฟล์ใหญ่ขึ้น 1/3
 * จึงส่งก้อนละ 3 MB (≈ 4 MB หลังแปลง) แล้วต่อกันฝั่งนี้
 * การตรวจโทเคนลูกค้า/รหัสร้าน: ถามผ่าน rvOrder / rvAdmin ของ Reviews.gs เดิม ไม่มีรหัสอยู่ในไฟล์นี้
 */

var FX_RV = { SHEET: 'รีวิว', COL: 'วิดีโอ', FOLDER: 'Fixtory Reviews', MB: 20, SEC: 20, CHUNK: 3 * 1024 * 1024, TTL: 3600, TMP: 'fxrv-tmp-' };

// ครอบ doPost เดิม: เฉพาะคำสั่งรีวิว (rv…) ที่ไฟล์นี้เกี่ยวข้อง · ที่เหลือส่งต่อทุกกรณี
(function (root) {
  var prev = root.doPost;
  if (typeof prev !== 'function' || prev.__fxRv) return;
  var wrapped = function (e) {
    if (e && e.fxRv) return prev.apply(this, arguments);
    return fxRvPost_(e, prev);
  };
  Object.keys(prev).forEach(function (k) { wrapped[k] = prev[k]; });   // เก็บเครื่องหมายของไฟล์เสริมอื่นไว้ กันครอบซ้ำ
  wrapped.__fxRv = true;
  root.doPost = wrapped;
})(typeof globalThis !== 'undefined' ? globalThis : this);

function fxRvPost_(e, inner) {
  var pass = function () { return inner(fxRvEvent_(e, null)); };
  var raw = e && e.postData && e.postData.contents;
  if (!raw || String(raw).indexOf('"rv') === -1) return pass();
  var d;
  try { d = JSON.parse(raw); } catch (x) { return pass(); }
  if (!d) return pass();
  var ask = function (body) { return JSON.parse(inner(fxRvEvent_(e, body)).getContent()); };

  switch (d.action) {
    case 'rvVideoStart': return fxRvTry_(function () { return fxRvStart_(d, ask); });
    case 'rvVideoPart': return fxRvTry_(function () { return fxRvPart_(d); });
    case 'rvVideoEnd': return fxRvTry_(function () { return fxRvEnd_(d); });
    case 'rvVideoRemove': return fxRvTry_(function () { return fxRvRemove_(d, ask); });
    case 'rvVideoSet': return fxRvTry_(function () { return fxRvSet_(d, ask); });
    case 'rvVideoGet': return fxRvTry_(function () { return fxRvGet_(d, ask); });
    case 'rvOrder': return fxRvPatch_(pass(), function (r) { fxRvOnOrder_(r, d); });
    case 'rvAdmin': return fxRvPatch_(pass(), fxRvOnAdmin_);
    case 'rvPublic': return fxRvPatch_(pass(), fxRvOnPublic_);
    case 'rvSubmit': case 'rvSet': case 'rvDelete': return fxRvAround_(d, pass);
  }
  return pass();
}

// ---------- ตัวช่วย ----------
function fxRvEvent_(e, body) {
  var o = {};
  for (var k in (e || {})) o[k] = e[k];
  if (body) { var s = JSON.stringify(body); o.postData = { contents: s, type: 'text/plain', length: s.length, name: 'postData' }; o.contentLength = s.length; }
  o.fxRv = true;
  return o;
}
function fxRvOut_(obj) { return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON); }
function fxRvErr_(msg, code) { var x = new Error(msg); x.fxRv = true; x.code = code || ''; return x; }
function fxRvTry_(fn) {
  try { var r = fn() || {}; r.result = 'success'; return fxRvOut_(r); }
  catch (x) {
    if (!x || !x.fxRv) { try { console.error(x && x.stack || x); } catch (y) {} }
    return fxRvOut_({ result: 'error', code: x && x.code || '', message: x && x.fxRv ? x.message : 'ส่งวิดีโอไม่สำเร็จ ลองอีกครั้ง' });
  }
}
// เติมข้อมูลลงคำตอบเดิม · ถ้าพลาดตรงไหน คืนคำตอบเดิมทั้งก้อน (รีวิวแบบรูปต้องใช้ได้เสมอ)
function fxRvPatch_(out, fn) {
  try { var r = JSON.parse(out.getContent()); if (!r || r.result !== 'success') return out; fn(r); return fxRvOut_(r); }
  catch (x) { try { console.error(x && x.stack || x); } catch (y) {} return out; }
}
function fxRvLock_(fn) {
  var l = LockService.getScriptLock(); l.waitLock(20000);
  try { return fn(); } finally { SpreadsheetApp.flush(); l.releaseLock(); }
}
function fxRvPid_(p) {
  p = String(p == null ? '' : p).trim();
  return { 'oilsleeve-m': 'oilsleeve', 'oilsleeve-short': 'oilsleeve', poysian: 'oilsleeve', sip: 'sipbuddy' }[p] || p;
}

// ---------- ชีต ----------
// อ่านแท็บรีวิว (หาคอลัมน์จากหัวตาราง ไม่อ้างตำแหน่ง) · create=true → เพิ่มหัวคอลัมน์ "วิดีโอ" ต่อท้ายถ้ายังไม่มี
function fxRvTable_(create) {
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(FX_RV.SHEET);
  if (!sh || sh.getLastRow() < 1) return null;
  var v = sh.getDataRange().getValues(), head = v[0].map(function (h) { return String(h).trim(); });
  var C = { id: head.indexOf('ID'), d: head.indexOf('เวลา'), no: head.indexOf('เลขที่ออเดอร์'), pid: head.indexOf('รหัสสินค้า'), product: head.indexOf('สินค้า'),
    nick: head.indexOf('ชื่อที่แสดง'), stars: head.indexOf('ดาว'), text: head.indexOf('ข้อความ'), status: head.indexOf('สถานะ'), video: head.indexOf(FX_RV.COL) };
  if (C.id < 0 || C.no < 0 || C.pid < 0 || C.status < 0) throw fxRvErr_('หัวตารางแท็บรีวิวไม่ครบ');
  if (C.video < 0 && create) {
    C.video = sh.getLastColumn();
    if (sh.getMaxColumns() < C.video + 1) sh.insertColumnAfter(sh.getMaxColumns());
    sh.getRange(1, C.video + 1).setValue(FX_RV.COL);
  }
  var g = function (r, k) { return C[k] < 0 || r[C[k]] == null ? '' : r[C[k]]; };
  var rows = v.slice(1).map(function (r, i) {
    return { row: i + 2, id: String(g(r, 'id')).trim(), d: g(r, 'd'), no: String(g(r, 'no')).trim().toUpperCase(), pid: fxRvPid_(g(r, 'pid')), product: String(g(r, 'product')).trim(),
      nick: String(g(r, 'nick')).trim(), stars: Number(g(r, 'stars')) || 0, text: String(g(r, 'text')).trim(), status: String(g(r, 'status')).trim(), cell: String(g(r, 'video')).trim() };
  }).filter(function (r) { return r.id || r.no; });
  rows.forEach(function (r) { r.v = fxRvCell_(r.cell); });
  return { sh: sh, C: C, rows: rows };
}
// "https://drive.google.com/file/d/<id>/view · แสดง" → {id, state} · สถานะที่อ่านไม่ออก = รอตรวจ (ไม่ขึ้นหน้าร้าน)
function fxRvCell_(s) {
  var m = String(s || '').match(/\/d\/([\w-]{20,})/); if (!m) return null;
  var st = String(s).split('·').pop().trim();
  return { id: m[1], state: st === 'แสดง' || st === 'ซ่อน' ? st : 'รอตรวจ' };
}
function fxRvWrite_(t, row, id, state) {
  t.sh.getRange(row, t.C.video + 1).setValue(id ? 'https://drive.google.com/file/d/' + id + '/view · ' + state : '');
}
function fxRvFind_(t, key) {
  if (!t) return null;
  var a = t.rows.filter(function (r) { return key.id ? r.id === key.id : r.no === key.no && r.pid === key.pid; });
  if (!a.length && !key.id && key.product) a = t.rows.filter(function (r) { return r.no === key.no && r.product === key.product; });
  return a.length ? a[a.length - 1] : null;
}

// ---------- Drive ----------
function fxRvFolder_() { var f = DriveApp.getFoldersByName(FX_RV.FOLDER); return f.hasNext() ? f.next() : DriveApp.createFolder(FX_RV.FOLDER); }
function fxRvTrash_(id) { try { if (id) DriveApp.getFileById(id).setTrashed(true); } catch (x) {} }
// เปิดให้ดูด้วยลิงก์เฉพาะคลิปที่ "แสดง" ของรีวิวที่ "แสดง" · นอกนั้นเป็นไฟล์ส่วนตัวของร้าน
function fxRvShare_(id, open) {
  var f = DriveApp.getFileById(id), A = DriveApp.Access, P = DriveApp.Permission;
  if (open) { f.setSharing(A.ANYONE_WITH_LINK, P.VIEW); return; }
  if (f.getSharingAccess() === A.PRIVATE) return;
  try { f.setSharing(A.PRIVATE, P.NONE); } catch (x) { f.setSharing(A.PRIVATE, P.EDIT); }   // PRIVATE = เฉพาะเจ้าของ/คนที่แชร์ให้โดยตรง
}
function fxRvLive_(r) { return !!(r && r.v && r.v.state === 'แสดง' && r.status === 'แสดง'); }
function fxRvSweep_(folder) {   // ก้อนที่ค้างจากการส่งไม่จบเกิน 2 ชม.
  try {
    var it = folder.searchFiles('title contains "' + FX_RV.TMP + '"'), n = 0;
    while (it.hasNext() && n++ < 30) { var f = it.next(); if (f.getName().indexOf(FX_RV.TMP) === 0 && Date.now() - f.getDateCreated().getTime() > 72e5) f.setTrashed(true); }
  } catch (x) {}
}
// ดูชนิดจากเนื้อไฟล์จริง ไม่เชื่อชื่อ/นามสกุลที่ส่งมา
function fxRvKind_(b) {
  var u = function (i) { return (b[i] + 256) % 256; }, s = function (i, n) { var o = ''; for (; n--; i++) o += String.fromCharCode(u(i)); return o; };
  if (b.length < 16) return null;
  if (u(0) === 0x1A && u(1) === 0x45 && u(2) === 0xDF && u(3) === 0xA3) return { mime: 'video/webm', ext: 'webm' };
  if (s(4, 4) !== 'ftyp') return null;
  var br = s(8, 4).toLowerCase();
  if (/^(hei|hev|mif|msf|avi|m4a|m4b|crx)/.test(br)) return null;   // รูป HEIC/AVIF และไฟล์เสียง
  return br === 'qt  ' ? { mime: 'video/quicktime', ext: 'mov' } : { mime: 'video/mp4', ext: 'mp4' };
}

// ---------- สิทธิ์ ----------
function fxRvAuth_(d, ask) {
  var r;
  if (d.key) {
    r = ask({ action: 'rvAdmin', key: d.key });
    if (!r || r.result !== 'success') throw fxRvErr_((r && r.message) || 'รหัสไม่ถูกต้อง', 'key');
    if (!d.id) throw fxRvErr_('ไม่พบรีวิวนี้');
    return { id: String(d.id), admin: true };
  }
  if (!d.o || !d.t) throw fxRvErr_('ลิงก์ไม่ครบ', 'token');
  r = ask({ action: 'rvOrder', o: d.o, t: d.t });
  if (!r || r.result !== 'success') throw fxRvErr_((r && r.message) || 'ลิงก์รีวิวไม่ถูกต้อง', 'token');
  return { no: String(d.o).trim().toUpperCase(), pid: fxRvPid_(d.pid), product: String(d.product || '').trim() };
}

// ---------- อัปโหลด: Start → Part × n → End ----------
function fxRvStart_(d, ask) {
  var who = fxRvAuth_(d, ask), size = Number(d.size) || 0, sec = Number(d.sec) || 0;
  if (size < 16) throw fxRvErr_('ไฟล์วิดีโอว่างเปล่า', 'type');
  if (size > FX_RV.MB * 1048576) throw fxRvErr_('วิดีโอใหญ่เกิน ' + FX_RV.MB + ' MB', 'size');
  if (sec > FX_RV.SEC + 1) throw fxRvErr_('วิดีโอยาวเกิน ' + FX_RV.SEC + ' วินาที', 'long');
  if (!fxRvFind_(fxRvTable_(false), who)) throw fxRvErr_('ไม่พบรีวิวนี้ ส่งรีวิวก่อนแล้วค่อยแนบวิดีโอ', 'norow');
  var up = Utilities.getUuid();
  fxRvSweep_(fxRvFolder_());
  fxRvSave_(up, { who: who, size: size, n: Math.ceil(size / FX_RV.CHUNK), parts: [] });
  return { up: up, chunk: FX_RV.CHUNK };
}
function fxRvSave_(up, m) { CacheService.getScriptCache().put('fxrv:' + up, JSON.stringify(m), FX_RV.TTL); }
function fxRvLoad_(up) {
  var s = /^[\w-]{30,40}$/.test(String(up || '')) && CacheService.getScriptCache().get('fxrv:' + up);
  if (!s) throw fxRvErr_('การส่งวิดีโอหมดเวลา ลองส่งใหม่อีกครั้ง', 'expired');
  return JSON.parse(s);
}
function fxRvPart_(d) {
  var m = fxRvLoad_(d.up), i = Number(d.i);
  if (!(i >= 0 && i < m.n) || i % 1) throw fxRvErr_('ข้อมูลวิดีโอไม่ถูกต้อง');
  var want = Math.min(FX_RV.CHUNK, m.size - i * FX_RV.CHUNK), b64 = String(d.b64 || '');
  if (b64.length !== Math.ceil(want / 3) * 4) throw fxRvErr_('ข้อมูลวิดีโอไม่ครบ', 'part');
  var bytes = Utilities.base64Decode(b64);
  if (bytes.length !== want) throw fxRvErr_('ข้อมูลวิดีโอไม่ครบ', 'part');
  if (i === 0 && !fxRvKind_(bytes)) throw fxRvErr_('ไฟล์นี้ไม่ใช่วิดีโอที่รองรับ (mp4, mov, webm)', 'type');
  var f = fxRvFolder_().createFile(Utilities.newBlob(bytes, 'application/octet-stream', FX_RV.TMP + d.up + '-' + i));
  var old = m.parts[i]; m.parts[i] = f.getId(); fxRvSave_(d.up, m); fxRvTrash_(old);
  return { i: i };
}
function fxRvEnd_(d) {
  var m = fxRvLoad_(d.up);
  if (m.done) return { video: m.done };   // กดซ้ำ/เน็ตหลุดหลังเสร็จแล้ว
  for (var i = 0; i < m.n; i++) if (!m.parts[i]) throw fxRvErr_('ข้อมูลวิดีโอไม่ครบ', 'part');
  var bytes = [].concat.apply([], m.parts.map(function (id) { return DriveApp.getFileById(id).getBlob().getBytes(); }));
  var kind = fxRvKind_(bytes);
  if (bytes.length !== m.size || !kind) throw fxRvErr_('ข้อมูลวิดีโอไม่ครบ', 'part');
  var file = fxRvFolder_().createFile(Utilities.newBlob(bytes, kind.mime, 'fixtory-review-' + String(d.up).slice(0, 8) + '.' + kind.ext)), id = file.getId(), old = null;
  try {
    fxRvShare_(id, false);
    fxRvLock_(function () {
      var t = fxRvTable_(true), r = fxRvFind_(t, m.who);
      if (!r) throw fxRvErr_('ไม่พบรีวิวนี้ ส่งรีวิวก่อนแล้วค่อยแนบวิดีโอ', 'norow');
      old = r.v && r.v.id; fxRvWrite_(t, r.row, id, 'รอตรวจ');
    });
  } catch (x) { fxRvTrash_(id); throw x; }
  fxRvTrash_(old); m.parts.forEach(fxRvTrash_);
  m.done = { state: 'รอตรวจ' }; m.parts = []; fxRvSave_(d.up, m);
  return { video: m.done };
}
function fxRvRemove_(d, ask) {
  var who = fxRvAuth_(d, ask), old = null;
  fxRvLock_(function () { var t = fxRvTable_(false), r = fxRvFind_(t, who); if (r && r.v) { old = r.v.id; fxRvWrite_(t, r.row, '', ''); } });
  fxRvTrash_(old);
  return {};
}

// ---------- หลังร้าน ----------
function fxRvSet_(d, ask) {
  if (!d.key) throw fxRvErr_('รหัสไม่ถูกต้อง', 'key');
  if (['แสดง', 'ซ่อน'].indexOf(d.state) < 0) throw fxRvErr_('สถานะไม่ถูกต้อง');
  var who = fxRvAuth_(d, ask), r;
  fxRvLock_(function () {
    var t = fxRvTable_(false); r = fxRvFind_(t, who);
    if (!r || !r.v) throw fxRvErr_('รีวิวนี้ไม่มีวิดีโอ');
    r.v.state = d.state;
    fxRvWrite_(t, r.row, r.v.id, d.state);
  });
  fxRvShare_(r.v.id, fxRvLive_(r));
  return { video: { state: d.state } };
}
// ส่งคลิปให้หลังร้านดูก่อนอนุมัติ (ไฟล์ยังเป็นส่วนตัว) ทีละก้อน · บัตรผ่านชั่วคราว 10 นาที จะได้ไม่ต้องตรวจรหัสทุกก้อน
function fxRvGet_(d, ask) {
  var c = CacheService.getScriptCache(), tk = String(d.ticket || ''), id = tk && c.get('fxrvt:' + tk);
  if (!id) {
    if (!d.key) throw fxRvErr_('รหัสไม่ถูกต้อง', 'key');
    var r = fxRvFind_(fxRvTable_(false), fxRvAuth_(d, ask));
    if (!r || !r.v) throw fxRvErr_('รีวิวนี้ไม่มีวิดีโอ');
    id = r.v.id; tk = Utilities.getUuid(); c.put('fxrvt:' + tk, id, 600);
  }
  var blob = DriveApp.getFileById(id).getBlob(), b = blob.getBytes(), step = FX_RV.CHUNK * 2, i = Math.max(0, Number(d.i) || 0);
  return { ticket: tk, i: i, n: Math.ceil(b.length / step), mime: blob.getContentType(), b64: Utilities.base64Encode(b.slice(i * step, (i + 1) * step)) };
}

// ---------- เติมข้อมูลวิดีโอลงคำตอบเดิม ----------
function fxRvLimits_() { return { mb: FX_RV.MB, sec: FX_RV.SEC }; }
function fxRvOnOrder_(r, d) {
  var no = String(d.o || '').trim().toUpperCase(), t = fxRvTable_(false);
  r.videoOn = fxRvLimits_();   // หน้าเว็บเปิดช่องวิดีโอเมื่อเห็นค่านี้เท่านั้น
  (r.reviews || []).forEach(function (x) { var w = fxRvFind_(t, { no: no, pid: fxRvPid_(x.pid) }); if (w && w.v) x.video = { state: w.v.state }; });
}
function fxRvOnAdmin_(r) {
  var t = fxRvTable_(false), by = {};
  if (t) t.rows.forEach(function (w) { by[w.id] = w; });
  r.videoOn = fxRvLimits_();
  (r.reviews || []).forEach(function (x) { var w = by[String(x.id)]; if (w && w.v) x.video = { state: w.v.state, url: 'https://drive.google.com/file/d/' + w.v.id + '/view' }; });
}
// API สาธารณะ: เฉพาะคลิป "แสดง" ของรีวิว "แสดง" · จับคู่ไม่ได้แน่ชัด = ไม่แนบ
function fxRvOnPublic_(r) {
  var t = fxRvTable_(false); if (!t || t.C.video < 0) return;
  var ok = t.rows.filter(function (w) { return w.status === 'แสดง'; }); if (!ok.some(fxRvLive_)) return;
  var time = function (v) { var n = v ? new Date(v).getTime() : NaN; return isNaN(n) ? null : Math.floor(n / 1000); };
  (r.reviews || []).forEach(function (x) {
    var a = x.id ? ok.filter(function (w) { return w.id === String(x.id); })
      : ok.filter(function (w) { return w.pid === fxRvPid_(x.pid) && w.stars === Number(x.stars) && w.nick === String(x.nick || '').trim() && w.text === String(x.text || '').trim(); });
    if (a.length > 1) a = a.filter(function (w) { return time(w.d) !== null && time(w.d) === time(x.d); });
    if (a.length === 1 && fxRvLive_(a[0])) x.video = { id: a[0].v.id };
  });
}

// ---------- คำสั่งเดิมที่กระทบคลิป: ส่ง/แก้รีวิว · เปลี่ยนสถานะ · ลบ ----------
function fxRvAround_(d, pass) {
  var key = d.action === 'rvSubmit' ? { no: String(d.o || '').trim().toUpperCase(), pid: fxRvPid_(d.pid), product: String(d.product || '').trim() } : { id: String(d.id || '') }, before = null;
  try { before = fxRvFind_(fxRvTable_(false), key); } catch (x) {}
  var out = pass();
  if (!before || !before.v) return out;
  try {
    if (JSON.parse(out.getContent()).result !== 'success') return out;
    if (d.action === 'rvDelete') { fxRvTrash_(before.v.id); return out; }
    var t = fxRvTable_(true), r = fxRvFind_(t, key);
    if (r && !r.v) {   // Reviews.gs เขียนแถวใหม่ทับ → ใส่ลิงก์คลิปคืน
      fxRvLock_(function () { t = fxRvTable_(true); r = fxRvFind_(t, key); if (r && !r.v) { fxRvWrite_(t, r.row, before.v.id, before.v.state); r.v = before.v; } });
    }
    if (r && r.v && fxRvLive_(r) !== fxRvLive_(before)) fxRvShare_(r.v.id, fxRvLive_(r));
  } catch (x) { try { console.error(x && x.stack || x); } catch (y) {} }
  return out;
}

// ---------- ติดตั้ง: กด Run ครั้งเดียว ----------
// ขอสิทธิ์ Drive · เพิ่มหัวคอลัมน์ "วิดีโอ" · ลองต่อไฟล์ขนาดเท่าเพดานจริง 1 ครั้งแล้วลบทิ้ง
function rvVideoSetup() {
  var t = fxRvLock_(function () { return fxRvTable_(true); });
  if (!t) throw new Error('ไม่พบแท็บ "รีวิว" ในชีตนี้');
  var folder = fxRvFolder_(), piece = [], ids = [], n = Math.floor(FX_RV.MB * 1048576 / FX_RV.CHUNK);
  for (var i = 0; i < FX_RV.CHUNK; i++) piece.push(i % 127);
  try {
    for (var k = 0; k < n; k++) ids.push(folder.createFile(Utilities.newBlob(piece, 'application/octet-stream', FX_RV.TMP + 'test-' + k)).getId());
    var all = [].concat.apply([], ids.map(function (id) { return DriveApp.getFileById(id).getBlob().getBytes(); }));
    var f = folder.createFile(Utilities.newBlob(all, 'application/octet-stream', FX_RV.TMP + 'test-all')); ids.push(f.getId());
    if (f.getSize() !== n * FX_RV.CHUNK) throw new Error('ต่อไฟล์ไม่ครบ');
    fxRvShare_(f.getId(), true); fxRvShare_(f.getId(), false);   // เปิด/ปิดลิงก์ได้จริง (ไฟล์ทดสอบเปล่า)
  } finally { ids.forEach(fxRvTrash_); }
  console.log('พร้อมใช้งาน · คอลัมน์ "' + FX_RV.COL + '" = คอลัมน์ที่ ' + (t.C.video + 1) + ' · ทดสอบไฟล์ ' + (n * FX_RV.CHUNK / 1048576) + ' MB ผ่าน · ต่อไป: Deploy → New version');
}
