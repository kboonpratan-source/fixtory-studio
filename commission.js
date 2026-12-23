// Fixtory · ค่าคอมตัวแทน — ไฟล์ค่าตั้งเดียว + ตัวคำนวณ (AU OK 20 ธ.ค. 2569 · ปรับ 22 ธ.ค.: ทุกสินค้าคิดตามขั้น · ขวดยาไม่นับยอด)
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
    // รายการยกเว้น: ได้ EXCEPT_RATE คงที่ และ "ไม่นับ" ขึ้นขั้น — กลไกเก็บไว้ แต่ตอนนี้ไม่มีรายการ
    // AU 22 ธ.ค. 2569: ทุกสินค้าคิดตามขั้นเหมือนกัน (ยกเลิก Alphabet ฿35 · Letter ฿49 · กรอบสวิตช์ ฿99 · ราคาส่ง/ราคาพิเศษ)
    // ถ้าวันหน้าจะเปิดอีก: { label: 'ชื่อที่โชว์', group: 'keycap', price: 35 } · re: /คำในชื่อ|รายละเอียด/ · ตรงทุกช่องที่ใส่
    EXCEPT_RATE: 0.10,
    EXCEPTIONS: [],
    EXCEPT_ORDERS: [],
    // ขวดยาที่ลูกค้าซื้อเพิ่มกับปลอกขวดยาดม (ราคาทุน) — ไม่นับยอดขั้น และไม่มีค่าคอม (AU 22 ธ.ค. 2569)
    // หักค่าขวดออกจากราคาของแถวนั้นก่อนคิด · ใช้กับเดือนที่คิดแบบขั้นเท่านั้น (เดือนเก่าคง 10% ทั้งแถว)
    // จับจาก: "+ ขวดยา ฿65" ในรายละเอียด (หน้าตะกร้าส่งแบบนี้ตั้งแต่ 22 ธ.ค.) → ใช้ตัวเลขนั้น
    //   หรือแถวปลอกขวดที่มีรหัสลงท้าย .b / คำว่า "+ ขวด" / ราคาแถว = ราคาปลอก + ขวด → ใช้ราคาขวดตามขนาด
    BOTTLE: {
      group: 'oilsleeve',
      sizes: { l: { sleeve: 129, bottle: 65 }, m: { sleeve: 119, bottle: 42 }, s: { sleeve: 109, bottle: 25 } },
      label: 'ค่าขวดยา (ไม่นับยอด · ไม่มีค่าคอม)'
    },
    // วันจ่าย = วันที่ 1 ของเดือนถัดไป · ตรงเสาร์/อาทิตย์/วันหยุดในรายการนี้ → เลื่อนเป็นวันทำการถัดไป
    // วันหยุดธนาคาร 2570 ตามประกาศ ธปท. ที่ 37/2569 · ปลายปี 2570 ต้องเติมของปี 2571 (วันจ่ายของยอด ธ.ค. 2570 = ต้น ม.ค. 2571)
    HOLIDAYS: [
      '2027-01-01', '2027-02-22', '2027-04-06', '2027-04-13', '2027-04-14', '2027-04-15', '2027-05-03', '2027-05-04', '2027-05-20',
      '2027-06-03', '2027-07-19', '2027-07-28', '2027-08-12', '2027-10-13', '2027-10-25', '2027-12-06', '2027-12-10', '2027-12-31'
    ],
    // ช่องรอบจ่ายที่มีคำนี้ = ออเดอร์ที่ร้านตกลงไม่จ่ายค่าคอม: ไม่ใช่ทั้งโอนแล้วและรอโอน ไม่เข้าสะสม
    NO_COMM: /ไม่จ่ายค่าคอม/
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

  // ค่าขวดยาในแถวนี้ (บาท) · 0 = ไม่มีขวด
  function sizeOf(text) {
    const m = text.match(/\bOS[12]\.([lms])\./i);
    if (m) return m[1].toLowerCase();
    if (/5\s*ซีซี/.test(text)) return 'm';
    if (/เตี้ย|3\s*ซีซี/.test(text)) return 's';
    return 'l';
  }
  function bottleOf(r) {
    const B = FX_COMM.BOTTLE; if (!B) return 0;
    const text = s(r.product) + ' ' + s(r.detail);
    const price = Number(r.price) || 0;
    const ex = text.match(/\+\s*ขวดยา\s*฿\s*([\d,]+)/);
    if (ex) return Math.min(price, Number(ex[1].replace(/,/g, '')) || 0);
    const grp = typeof g.pgroupOf === 'function' ? g.pgroupOf(r) : '';
    if (grp !== B.group) return 0;
    for (const k in B.sizes) if (price === B.sizes[k].sleeve + B.sizes[k].bottle) return B.sizes[k].bottle;
    if (/\bOS[12]\.\S*\.b(?=$|[\s·,)])/i.test(text) || /\+\s*ขวด/.test(text)) {
      const z = B.sizes[sizeOf(text)];
      return z ? Math.min(price, z.bottle) : 0;
    }
    return 0;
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
    let base = 0, exc = 0, bottle = 0;
    const excRows = [], bottleRows = [];
    rows.forEach(r => {
      let p = Number(r.price) || 0;
      const b = tiered ? bottleOf(r) : 0;
      if (b > 0) { bottle += b; p -= b; bottleRows.push(r); }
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
      month, tiered, base: r2(base), exc: r2(exc), bottle: r2(bottle), sales: r2(base + exc + bottle), parts, commBase: r2(commBase), commExc: r2(commExc),
      total: Math.round(commBase + commExc), tier: ti, rate: tiered ? FX_COMM.TIERS[ti].rate : FX_COMM.OLD_RATE,
      toNext: next ? r2(next.upTo - base) : 0, nextRate: next ? FX_COMM.TIERS[ti + 1].rate : null, excRows, bottleRows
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
  // แถว "ไม่จ่ายค่าคอม" ตัดออกก่อนคิด
  const noComm = r => FX_COMM.NO_COMM.test(s(r.round));
  const isPaid = r => !!s(r.round) && !noComm(r);
  function due(group) {
    const ok = group.ok.filter(r => !noComm(r));
    const all = calc(ok, group.month);
    const paidRows = ok.filter(isPaid);
    const paid = paidRows.length ? calc(paidRows, group.month).total : 0;
    return { all, paid, due: Math.max(0, all.total - paid), unpaidRows: ok.filter(r => !s(r.round)) };
  }

  // แถวของตาราง "ยอดรายเดือนต่อตัวแทน": แถวไม่จ่ายค่าคอมไม่เข้าค่าคอมและไม่ดันขั้น แต่ยังคืนยอดขายไว้โชว์ (noComm)
  function monthRow(group) {
    return {
      c: calc(group.ok.filter(r => !noComm(r)), group.month),
      noComm: r2(group.ok.filter(noComm).reduce((a, r) => a + (Number(r.price) || 0), 0))
    };
  }

  function shiftMonth(m, n) {
    const [y, mo] = m.split('-').map(Number);
    return new Date(Date.UTC(y, mo - 1 + n, 1)).toISOString().slice(0, 7);
  }
  // 'YYYY-MM-DD' ตามเวลาไทย
  function dayOf(d) {
    return new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Bangkok', year: 'numeric', month: '2-digit', day: '2-digit' }).format(d);
  }
  // วันจ่ายค่าคอมของยอดเดือน m → 'YYYY-MM-DD'
  function payday(m) {
    const t = new Date(shiftMonth(m, 1) + '-01T00:00:00Z');
    const iso = () => t.toISOString().slice(0, 10);
    while ([0, 6].includes(t.getUTCDay()) || FX_COMM.HOLIDAYS.includes(iso())) t.setUTCDate(t.getUTCDate() + 1);
    return iso();
  }
  // 'จันทร์ 4 ม.ค. 2570'
  function dayLabel(iso) {
    const t = new Date(iso + 'T00:00:00Z'), f = o => t.toLocaleDateString('th-TH', Object.assign({ timeZone: 'UTC' }, o));
    return f({ weekday: 'long' }).replace(/^วัน/, '') + ' ' + t.getUTCDate() + ' ' + f({ month: 'short' }) + ' ' + (t.getUTCFullYear() + 543);
  }

  // ยอดรอโอนต่อคนต่องวด ถึงเดือน through (รวม) — ใช้ร่วมกัน: หน้าค่าคอมหลังร้าน + การ์ดรอโอนในหน้ายอดขาย
  // ยอดก่อน START รวมเป็นก้อนเดียวต่อคน (10% เดิม ปัดเศษครั้งเดียว) · ตั้งแต่ START คิดแยกเดือน
  function settle(rows, through) {
    const G = groupBySaleMonth(rows), out = {};
    Object.values(G).forEach(x => {
      if (x.month > through) return;
      const old = !isTiered(x.month), k = x.sale + '|' + (old ? 'old' : x.month);
      const o = out[k] = out[k] || { sale: x.sale, month: old ? 'old' : x.month, ok: [] }; o.ok.push(...x.ok);
    });
    return Object.values(out).map(o => {
      if (o.month === 'old') {
        const flat = l => Math.round(l.reduce((a, r) => a + (Number(r.price) || 0), 0) * FX_COMM.OLD_RATE);
        const unpaid = o.ok.filter(r => !s(r.round)), rounds = {};
        o.ok.filter(isPaid).forEach(r => (rounds[s(r.round)] = rounds[s(r.round)] || []).push(r));
        // โอนแล้ว: ปัดเศษต่อรอบจ่าย เท่ากับยอดที่โอนจริงรอบนั้น
        return Object.assign(o, { unpaid, c: calc(unpaid, shiftMonth(FX_COMM.START, -1)), due: flat(unpaid), paid: Object.values(rounds).reduce((a, l) => a + flat(l), 0) });
      }
      const d = due(o);
      return Object.assign(o, { unpaid: d.unpaidRows, c: d.all, due: d.due, paid: d.paid });
    });
  }
  const payables = (rows, through) => settle(rows, through).filter(o => o.unpaid.length && o.due > 0)
    .sort((a, b) => a.month.localeCompare(b.month) || b.due - a.due);

  // สรุปของตัวแทนคนเดียว ณ เวลา now: รอโอนรอบหน้า (แยกเดือน) · โอนแล้ว · สะสม = รอโอน + โอนแล้ว
  // ช่วงวันที่ 1 ถึงวันจ่าย ถ้ายังมียอดเดือนที่ปิดแล้วค้างอยู่ รอบหน้า = เฉพาะเดือนที่ปิดแล้ว · เดือนปัจจุบันแยกไว้ใน later
  function pendingSummary(rows, now) {
    const cur = monthOf(now), prev = shiftMonth(cur, -1), sum = l => l.reduce((a, o) => a + o.due, 0);
    const closed = payables(rows, prev), upToNow = payables(rows, cur);
    const wait = dayOf(now) <= payday(prev) && sum(closed) > 0;
    const list = wait ? closed : upToNow, months = [];
    list.forEach(o => {
      if (o.month !== 'old') { months.push({ month: o.month, due: o.due }); return; }
      // แยกก้อนเดิมเป็นรายเดือนแบบปัดเศษสะสม ให้ผลรวมเท่ายอดก้อนเสมอ
      const by = {}; o.unpaid.forEach(r => { const m = monthOf(r.d); by[m] = (by[m] || 0) + (Number(r.price) || 0); });
      let acc = 0, done = 0;
      Object.keys(by).sort().forEach(m => { acc += by[m]; const v = Math.round(acc * FX_COMM.OLD_RATE); if (v !== done) months.push({ month: m, due: v - done }); done = v; });
    });
    const pending = sum(list), paid = settle(rows, cur).reduce((a, o) => a + o.paid, 0);
    return {
      pending, paid, total: pending + paid, months, date: payday(wait ? prev : cur),
      estimate: months.some(x => x.month === cur),
      later: wait && sum(upToNow) > pending ? { month: cur, due: sum(upToNow) - pending, date: payday(cur) } : null
    };
  }

  const fmtRate = r => (Math.round(r * 1000) / 10) + '%';
  g.FX_COMM = FX_COMM;
  g.FxComm = { monthOf, monthLabel, isTiered, countable, exceptionOf, bottleOf, tierParts, tierIndex, calc, groupBySaleMonth, due, monthRow, fmtRate, noComm, isPaid, shiftMonth, payday, dayLabel, payables, pendingSummary };
})(typeof window !== 'undefined' ? window : globalThis);
