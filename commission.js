// Fixtory · ค่าคอมตัวแทน — ไฟล์ค่าตั้งเดียว + ตัวคำนวณ (AU OK 20 ธ.ค. 2569)
// ใช้ร่วมกัน: sales.html (หน้ายอดตัวแทน) · commission.html (สรุปค่าคอมของร้าน) · agents.html (รายชื่อตัวแทน)
// ต้องโหลด pgroup.js ก่อนไฟล์นี้ (ใช้ pgroupOf แยกกลุ่มสินค้า)
//
// ── แก้ค่าตรงนี้ที่เดียว ─────────────────────────────────────────────
// กติกา: ต่อตัวแทน ต่อเดือน (เดือนตาม "วันที่" ของออเดอร์ เวลาไทย) · นับเฉพาะแถวที่
// สถานะการชำระเงิน = จ่ายแล้ว และ สถานะ = จัดส่งแล้ว · ยอด = "ราคารวม (ตัวเลข)" ไม่รวมค่าส่ง
// คิดแบบส่วนเกิน (marginal) ไม่ปรับทั้งเดือน
(function (g) {
  const FX_COMM = {
    START: '2027-01',        // ยอดเดือน ม.ค. 2570 เป็นต้นไปคิดแบบขั้น · เดือนก่อนหน้าคิด OLD_RATE ทุกแถวเหมือนเดิม
    OLD_RATE: 0.10,
    TIERS: [                 // upTo = เพดานของขั้น (บาท) · ขั้นสุดท้ายไม่มีเพดาน
      { upTo: 5000, rate: 0.10 },
      { upTo: 10000, rate: 0.12 },
      { upTo: Infinity, rate: 0.15 }
    ],
    // รายการยกเว้น (ราคาส่งทางแชต/ราคาพิเศษ): ได้ EXCEPT_RATE คงที่ และ "ไม่นับ" ขึ้นขั้น
    // group = กลุ่มสินค้าใน pgroup.js · price = ราคาของแถวนั้น (ตรงเป๊ะ) · re = คำในชื่อสินค้า/รายละเอียด
    // แถวเข้าเงื่อนไขเมื่อตรงทุกช่องที่ใส่ไว้ในรายการนั้น
    EXCEPT_RATE: 0.10,
    EXCEPTIONS: [
      { label: 'Alphabet ตัวเดียว ฿35', group: 'keycap', price: 35 },
      { label: 'Fixtory Letter 10+ ฿49', group: 'letter', price: 49 },
      { label: 'กรอบสวิตช์ 10+ ฿99', group: 'switchframe', price: 99 },
      { label: 'ราคาส่ง/ราคาพิเศษ (เขียนไว้ในรายละเอียด)', re: /ราคาส่ง|ราคาพิเศษ/ }
      // ร่างจาก Pricing 20 ธ.ค. — รอ PM/AU ยืนยันก่อน (ลบ // หน้าบรรทัดเพื่อเปิดใช้):
      // ,{ label: 'Fixtory Letter 5–9 ฿55', group: 'letter', price: 55 }
    ],
    // เลขที่ออเดอร์ที่ทั้งออเดอร์เป็นราคาพิเศษ (ใช้เมื่อจับจากราคา/ชื่อสินค้าไม่ได้) เช่น ['FX061','FX070']
    EXCEPT_ORDERS: []
  };
  // ────────────────────────────────────────────────────────────────────

  const s = v => String(v == null ? '' : v).trim();
  const r2 = n => Math.round(n * 100) / 100;

  // 'YYYY-MM' ตามเวลาไทย
  function monthOf(d) {
    const t = d instanceof Date ? d : new Date(d);
    if (isNaN(t)) return '';
    const p = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Bangkok', year: 'numeric', month: '2-digit' }).formatToParts(t);
    return p.find(x => x.type === 'year').value + '-' + p.find(x => x.type === 'month').value;
  }
  function monthLabel(m, long) {
    const [y, mo] = m.split('-').map(Number);
    return new Date(Date.UTC(y, mo - 1, 15)).toLocaleDateString('th-TH', { month: long ? 'long' : 'short', year: 'numeric', timeZone: 'UTC' });
  }
  const isTiered = m => m >= FX_COMM.START;
  const countable = r => s(r.pay) === 'จ่ายแล้ว' && s(r.status) === 'จัดส่งแล้ว';

  function exceptionOf(r) {
    if (FX_COMM.EXCEPT_ORDERS.map(s).includes(s(r.no))) return 'ราคาพิเศษ (กำหนดตามเลขออเดอร์)';
    const grp = typeof g.pgroupOf === 'function' ? g.pgroupOf(r) : '';
    const text = s(r.product) + ' ' + s(r.detail);
    const price = Number(r.price) || 0;
    for (const E of FX_COMM.EXCEPTIONS) {
      if (!E.group && E.price == null && !E.re) continue;
      if (E.group && E.group !== grp) continue;
      if (E.price != null && E.price !== price) continue;
      if (E.re && !E.re.test(text)) continue;
      return E.label;
    }
    return null;
  }

  // แตกยอดตามขั้น: [{i, from, to, rate, amt, comm}]
  function tierParts(base) {
    const out = []; let from = 0;
    FX_COMM.TIERS.forEach((T, i) => {
      const to = T.upTo, amt = Math.max(0, Math.min(base, to) - from);
      out.push({ i, from, to, rate: T.rate, amt, comm: amt * T.rate });
      from = to;
    });
    return out;
  }
  // ขั้นปัจจุบัน = ขั้นที่บาทถัดไปจะตกอยู่ (ยอดพอดี 5,000 = ขั้น 2 แล้ว)
  function tierIndex(base) {
    for (let i = 0; i < FX_COMM.TIERS.length; i++) if (base < FX_COMM.TIERS[i].upTo) return i;
    return FX_COMM.TIERS.length - 1;
  }

  // คิดค่าคอมของแถวชุดหนึ่ง (ตัวแทนเดียว เดือนเดียว · ส่งเฉพาะแถวที่นับค่าคอมได้)
  function calc(rows, month) {
    const tiered = isTiered(month);
    let base = 0, exc = 0;
    const excRows = [];
    rows.forEach(r => {
      const p = Number(r.price) || 0;
      const e = tiered ? exceptionOf(r) : null;
      if (e) { exc += p; excRows.push(r); } else base += p;
    });
    let parts, commBase;
    if (tiered) { parts = tierParts(base); commBase = parts.reduce((a, x) => a + x.comm, 0); }
    else { parts = [{ i: 0, from: 0, to: Infinity, rate: FX_COMM.OLD_RATE, amt: base, comm: base * FX_COMM.OLD_RATE }]; commBase = base * FX_COMM.OLD_RATE; }
    const commExc = exc * FX_COMM.EXCEPT_RATE;
    const ti = tiered ? tierIndex(base) : 0;
    const next = tiered && ti < FX_COMM.TIERS.length - 1 ? FX_COMM.TIERS[ti] : null;
    return {
      month, tiered, base: r2(base), exc: r2(exc), parts, commBase: r2(commBase), commExc: r2(commExc),
      total: Math.round(commBase + commExc), tier: ti, rate: tiered ? FX_COMM.TIERS[ti].rate : FX_COMM.OLD_RATE,
      toNext: next ? r2(next.upTo - base) : 0, nextRate: next ? FX_COMM.TIERS[ti + 1].rate : null, excRows
    };
  }

  // จัดกลุ่มแถวทั้งหมด → { 'sale|YYYY-MM': {sale, month, rows:[ทุกแถว], ok:[นับค่าคอม], ...} }
  function groupBySaleMonth(rows) {
    const G = {};
    rows.forEach(r => {
      const sale = s(r.sale).toLowerCase(); if (!sale) return;
      const m = monthOf(r.d); if (!m) return;
      const k = sale + '|' + m;
      (G[k] = G[k] || { sale, month: m, rows: [], ok: [] }).rows.push(r);
      if (countable(r)) G[k].ok.push(r);
    });
    return G;
  }
  // ค่าคอมเต็มเดือน − ส่วนที่จ่ายไปแล้ว (แถวที่มีรอบจ่ายค่าคอม) = ที่ยังต้องโอน
  function due(group) {
    const all = calc(group.ok, group.month);
    const paidRows = group.ok.filter(r => s(r.round));
    const paid = paidRows.length ? calc(paidRows, group.month).total : 0;
    return { all, paid, due: Math.max(0, all.total - paid), unpaidRows: group.ok.filter(r => !s(r.round)) };
  }

  const fmtRate = r => (Math.round(r * 1000) / 10) + '%';
  g.FX_COMM = FX_COMM;
  g.FxComm = { monthOf, monthLabel, isTiered, countable, exceptionOf, tierParts, tierIndex, calc, groupBySaleMonth, due, fmtRate };
})(typeof window !== 'undefined' ? window : globalThis);
