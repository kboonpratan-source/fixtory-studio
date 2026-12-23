#!/usr/bin/env python3
"""แคตตาล็อก: ลดเมนูหมวดและข้อมูลซ้ำ (AU 22 ธ.ค. · tasks/web-catalog-declutter-20261222)

ใช้ 2 ทาง (แก้ชุดเดียวกัน รันซ้ำได้ ไม่แก้ซ้อน):
1) build_static_catalog.py เรียก apply() ให้เองทุกครั้ง → ถึง artifact ยังเป็นแบบเก่า build รอบหน้าก็ไม่ทับกลับ
2) ตอน AU ให้ขึ้นจริง ย้ายเข้า artifact แคตตาล็อก (slug 19001d45-8816-4c6d-9a10-28e5865476d0):
     python3 tools/catalog_declutter.py <ไฟล์ artifact ที่ read มา> <ไฟล์ใหม่ที่จะ publish>
   ตัดเปลือกที่ระบบ artifact ห่อให้ออกด้วย (ตอน publish ระบบห่อให้ใหม่)

ถ้าโค้ดใน artifact เปลี่ยนจนหาข้อความไม่เจอ สคริปต์จะหยุดและบอกจุด ไม่ข้ามเงียบ ๆ
"""
import json, re, sys

DATA_RE = re.compile(r'(<script type="application/json" id="data">)(.*?)(</script>)', re.S)

KEY = ('พวงกุญแจ', 'Keychains')
HOME = ('บ้าน & โต๊ะทำงาน', 'Home & Desk')
# หมวดเดิมทุกหมวดนอกจากพวงกุญแจ → บ้าน & โต๊ะทำงาน (รวมสินค้าร่าง/ซ่อน · สถานะไม่เปลี่ยน)
OLD_HOME = {'ของใช้ในบ้าน', 'โคมไฟ & ของแต่งบ้าน', 'ป้าย NFC', 'ของเล่นสัตว์เลี้ยง', 'รับพิมพ์งานตามสั่ง',
            'ของใช้เด็ก', 'เครื่องเขียน & ออฟฟิศ', 'ของใช้ร้านค้า & คลินิก'}

# บรรทัดบนหัวแคตตาล็อก: ไม่ใช้คำว่า "ออกแบบ" เพราะต้นคริสต์มาสเป็นแบบของ JR 3D (Licensed design)
HEAD_TH = 'ผลิตในกรุงเทพฯ · ผลิต 1–3 วันทำการ'
HEAD_EN = 'Made in Bangkok · Ready in 1–3 business days'

# (เดิม, ใหม่) ในโค้ดหน้า — ต้องเจอ "เดิม" ครั้งเดียว หรือมี "ใหม่" อยู่แล้ว
CODE = [
    # ข้อ 5 กล่องท้ายหน้า + ข้อ 3 ข้อความหัวแคตตาล็อก
    ("scan:'ทักแชทหาร้านทาง TikTok หรือ Facebook สแกน QR ด้านล่างได้เลย'",
     "scan:'กดเลือกสินค้าเพื่อสั่งซื้อได้เลย มีคำถามทักแชทได้ทาง TikTok หรือ Facebook',headline:'" + HEAD_TH + "'"),
    ("scan:'Message us on TikTok or Facebook — just scan a QR code below.'",
     "scan:'Tap a product to order. Questions? Message us on TikTok or Facebook.',headline:'" + HEAD_EN + "'"),
    ("    ),el('div',{class:'agslot'}));",
     "    ),el('p',{class:'headline'},t('headline')),el('div',{class:'agslot'}));"),
    (".eyebrow{", ".headline{margin:14px 0 0;text-align:center;font-size:14px;line-height:1.5;color:var(--muted)}\n.eyebrow{"),
    # ป้ายเหลือน้อยลง: การ์ดเตี้ยในแถวเดียวกันต้องไม่ยืดป้ายวัสดุ/ช่องไฟ (ราคาชิดล่างเหมือนเดิม) · ข้อความกล่องท้ายหน้าอยู่บรรทัดเดียวบนคอม
    (".card-b{padding:14px 8px 8px;display:grid;gap:4px;flex:1}", ".card-b{padding:14px 8px 8px;display:flex;flex-direction:column;gap:4px;flex:1}"),
    (".social>p{margin:6px 0 18px;color:var(--muted);font-size:14px;max-width:46ch}", ".social>p{margin:6px 0 18px;color:var(--muted);font-size:14px;max-width:64ch}"),
    # ข้อ 1 ลำดับปุ่มหมวดตามรายการหมวดของร้าน (ไม่ขึ้นกับลำดับสินค้า)
    ("const cats=[...new Set(visible().map(p=>L(p,'category')).filter(Boolean))];",
     "const catPos=p=>{const i=(S.categories||[]).indexOf(p.category);return i<0?99:i};\n"
     "  const cats=[...new Set(visible().sort((a,b)=>catPos(a)-catPos(b)).map(p=>L(p,'category')).filter(Boolean))];"),
    # ข้อ 3 การ์ด: เอา "ร้านออกแบบเอง" และ "ผลิต … วันทำการ" ออก · Licensed design คงไว้
    ("(p.materials||[]).length||p.leadDays||p.license?el('div',{class:'mats'},(p.materials||[]).map(m=>el('span',{class:'mat'},matLbl(p,m))),"
     "p.license==='own'?el('span',{class:'mat own'},t('own')):p.license==='licensed'?el('span',{class:'mat licd'},t('lic')):null,"
     "p.leadDays?el('span',{class:'mat lead'},(lang==='en'?'Ready in ':'ผลิต ')+T[lang].days(p.leadDays)):null):null,",
     "(p.materials||[]).length||p.license==='licensed'?el('div',{class:'mats'},(p.materials||[]).map(m=>el('span',{class:'mat'},matLbl(p,m))),"
     "p.license==='licensed'?el('span',{class:'mat licd'},t('lic')):null):null,"),
    # ข้อ 6 สินค้าที่ลูกค้าออกแบบเองบนหน้าออกแบบ: ไม่ต้องแจ้งหมายเลขแบบ (ตั้งใน data: noVarsHint)
    ("el('h4',{},t('vars'),el('small',{class:'h4-hint'},t('varsHint')))",
     "el('h4',{},t('vars'),p.noVarsHint?null:el('small',{class:'h4-hint'},t('varsHint')))"),
    # คำค้นซ่อน (searchKw) ไม่แสดงบนหน้า
    ("p.summaryEn,p.category,p.categoryEn,(p.materials||[])", "p.summaryEn,p.category,p.categoryEn,p.searchKw,(p.materials||[])"),
]


def patch_data(d):
    d['categories'] = [KEY[0], HOME[0]] + [c for c in d.get('categories', []) if c not in OLD_HOME | {KEY[0], HOME[0]}]
    by = {p['id']: p for p in d['products']}
    for p in d['products']:
        if p.get('category') in OLD_HOME:
            # คำค้นซ่อน: ชื่อหมวดเดิม → ค้น เครื่องเขียน ออฟฟิศ โคมไฟ ของแต่งบ้าน ของใช้ในบ้าน แล้วเจอเหมือนเดิม (AU 23 ธ.ค.)
            p['searchKw'] = ' '.join(x for x in (p['category'], p.get('categoryEn')) if x)
            p['category'], p['categoryEn'] = HOME
    # ข้อ 4 เครดิต "ออกแบบและผลิตโดย Fixtory Studio" มีใต้ชื่อสินค้าแล้ว ไม่ต้องซ้ำในจุดเด่น (ทุกสินค้า)
    for p in d['products']:
        if p.get('license') == 'own':
            for k, line in (('features', 'ออกแบบและผลิตโดย Fixtory Studio'), ('featuresEn', 'Designed and made by Fixtory Studio')):
                if p.get(k):
                    p[k] = '\n'.join(x for x in p[k].split('\n') if x.strip() != line)
    by['keycap']['noVarsHint'] = True                                   # ข้อ 6
    by['switchframe']['noVarsHint'] = True                              # แบบเดียวกัน (AU 23 ธ.ค.)
    by['xmasorn']['tag'] = by['snowtree']['tag']                        # ข้อ 7
    by['xmasorn']['tagEn'] = by['snowtree']['tagEn']
    return d


def apply(s):
    m = DATA_RE.search(s)
    if not m:
        sys.exit('catalog_declutter: ไม่พบ <script id="data">')
    d = patch_data(json.loads(m.group(2)))
    s = s[:m.start(2)] + json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + s[m.end(2):]
    for a, b in CODE:
        if s.count(b) == 1:
            continue
        if s.count(a) != 1:
            sys.exit('catalog_declutter: โค้ด artifact เปลี่ยน แก้ CODE: ' + a[:90])
        s = s.replace(a, b)
    return s


def unwrap(s):
    if s.startswith('<!doctype html><html><head><meta charset=utf8>'):
        s = s[s.index('<body>') + len('<body>'):].lstrip('\n')
        s = re.sub(r'\s*</body></html>\s*$', '\n', s)
    return s


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    out = apply(unwrap(open(sys.argv[1], encoding='utf-8').read()))
    open(sys.argv[2], 'w', encoding='utf-8').write(out)
    print('ok', sys.argv[2])
