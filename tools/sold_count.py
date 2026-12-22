#!/usr/bin/env python3
"""ยอด "ขายแล้ว 10+ ชิ้น" ในแคตตาล็อก (งาน web-eco-posters-2-sold-count-20261218 · AU อนุมัติ 18 ธ.ค. 2569)

ใช้:  python3 tools/sold_count.py <ไฟล์ JSON ของชีต> [--dry]
  <ไฟล์ JSON> = ผลอ่านชีต Fixtory Orders (16uKGJIaiGbsmQmMO5gJtaC5GXyJ1CNR_v7U55-4geVM · Sheet1 ทั้งแผ่น)
  แบบเดียวกับที่ Google Sheets connector (get_values) คืนมา: {"values": [[หัวตาราง...], [แถว...], ...]}
  เก็บไฟล์นี้ไว้นอก repo เสมอ (มีชื่อ/เบอร์/ที่อยู่ลูกค้า)

ผลลัพธ์: sold.json ที่ราก repo (เว็บเสิร์ฟที่ https://fixtory-studio.pages.dev/sold.json)
  มีแค่ตัวเลขขั้นที่ปัดลงแล้ว 10 / 20 / 50 / 100 / 200 / 500 ต่อสินค้า — ไม่มีข้อมูลลูกค้า ไม่มียอดจริง
  สินค้าที่ยอด < 10 ไม่อยู่ในไฟล์ (หน้าแคตตาล็อกไม่แสดงอะไร)
  ไฟล์เขียนใหม่เฉพาะเมื่อตัวเลขเปลี่ยน (วันที่ updated เปลี่ยนตามไปด้วย) → ไม่มี commit เปล่าทุกวัน

กติกานับ:
  - นับเฉพาะ สถานะ = "จัดส่งแล้ว" · ข้ามแถวที่มีคำว่า ยกเลิก / ทดสอบ / test ในสถานะ หมายเหตุ หรือชื่อสินค้า
  - 1 แถว = 1 หน่วยของสินค้านั้น (ชิ้น/ชุด/เซ็ต) · ออเดอร์หลายชิ้นลงชีตแยกแถวอยู่แล้ว (เช่น ชิ้นที่ 1/20)
  - ABC Clicker (แถวเก่าในชีต = Alphabet Clicker): 1 แถว = 1 พวงกุญแจ (ไม่นับเป็นจำนวนตัวอักษร) → แคตตาล็อกแสดงหน่วย "ชิ้น"
  - จัดกลุ่มด้วยกฎเดียวกับ pgroup.js (ปลอกขวดยาดมทุกขนาด = การ์ดเดียว oilsleeve)
  - บวก "ยอดยกมา" จาก tools/sold_base.json (ยอดนอกชีต เช่น บูธ/CBE · PM เป็นคนแจ้ง ค่าเริ่ม 0)
"""
import datetime, json, os, re, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, 'sold.json')
BASE = os.path.join(REPO, 'tools', 'sold_base.json')
STEPS = [500, 200, 100, 50, 20, 10]

# ลำดับและ regex เดียวกับ pgroup.js · id = id สินค้าในแคตตาล็อก (กลุ่ม sip ของ pgroup.js = sipbuddy)
PGROUPS = [
    ('oilsleeve', r'ปลอก(ขวด)?ยา|ยาดม|\bOS\d\.'),
    ('letter', r'Fixtory Letter|\bMN\d\.'),
    ('switchframe', r'สวิตช์|\bSF\d\.'),
    ('namepop', r'NAME ?POP|\bNP\d\.'),
    ('xmasorn', r"X'?mas|\bXM\d\."),
    ('snowtree', r'เกล็ดหิมะ|\bST\d\.'),
    ('phapchoo', r'พับชู่|\bPC\d\.'),
    ('sipbuddy', r'Sip ?Buddy|\bSB\d\.'),
    ('keycap', r'Alphabet|ABC ?Clicker|คีย์แคป|\bKC\d\.'),
    ('clips', r'คลิป|\bCL\d\.'),
]
PGROUPS = [(i, re.compile(r, re.I)) for i, r in PGROUPS]
SKIP = re.compile(r'ยกเลิก|ทดสอบ|\btest\b', re.I)


def col(head, name):
    for i, h in enumerate(head):
        if str(h).strip() == name:
            return i
    sys.exit('ไม่พบคอลัมน์ "%s" ในชีต' % name)


def group_of(product, detail, has_keycap):
    if product:
        for gid, rx in PGROUPS:
            if rx.search(product):
                return gid
    if detail:
        for gid, rx in PGROUPS:
            if rx.search(detail):
                return gid
    if not product and has_keycap:
        return 'keycap'
    return None


def step(n):
    for s in STEPS:
        if n >= s:
            return s
    return 0


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        sys.exit(__doc__)
    rows = json.load(open(args[0], encoding='utf-8'))['values']
    head, rows = rows[0], rows[1:]
    c = {k: col(head, k) for k in ['สถานะ', 'สินค้า', 'รายละเอียดสินค้า', 'คอลเลกชัน', 'ตัวที่1', 'หมายเหตุ']}
    g = lambda r, k: str(r[c[k]]).strip() if c[k] < len(r) else ''

    counts, other = {}, 0
    for r in rows:
        st = g(r, 'สถานะ')
        if st != 'จัดส่งแล้ว':
            continue
        if SKIP.search(' '.join([st, g(r, 'หมายเหตุ'), g(r, 'สินค้า')])):
            continue
        gid = group_of(g(r, 'สินค้า'), g(r, 'รายละเอียดสินค้า'), bool(g(r, 'คอลเลกชัน') or g(r, 'ตัวที่1')))
        if gid is None:
            other += 1
            continue
        counts[gid] = counts.get(gid, 0) + 1

    base = json.load(open(BASE, encoding='utf-8')) if os.path.exists(BASE) else {}
    base = {k: int(v) for k, v in base.items() if not k.startswith('_') and str(v).strip().lstrip('-').isdigit()}
    ids = sorted(set(counts) | set(base))
    print('สินค้า\tชีต\tยกมา\tรวม\tแสดง')
    shown = {}
    for i in ids:
        tot = counts.get(i, 0) + base.get(i, 0)
        s = step(tot)
        if s:
            shown[i] = s
        print('%s\t%d\t%d\t%d\t%s' % (i, counts.get(i, 0), base.get(i, 0), tot, ('%d+' % s) if s else '-'))
    if other:
        print('ไม่รู้ว่าเป็นสินค้าไหน (ไม่นับ): %d แถว' % other)

    old = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
    if old.get('counts') == shown:
        print('sold.json ไม่เปลี่ยน')
        return
    if '--dry' in sys.argv:
        print('(dry) sold.json จะเปลี่ยนเป็น', shown)
        return
    out = {'updated': datetime.date.today().isoformat(), 'counts': shown}
    open(OUT, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, sort_keys=True) + '\n')
    print('เขียน sold.json แล้ว:', out)


if __name__ == '__main__':
    main()
