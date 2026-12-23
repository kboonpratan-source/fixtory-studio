#!/usr/bin/env python3
"""สร้าง catalog.html (เว็บร้าน) จาก artifact แคตตาล็อก (slug 19001d45-8816-4c6d-9a10-28e5865476d0)

ใช้:  python3 tools/build_static_catalog.py <ไฟล์ artifact ที่ read มา หรือไฟล์ที่ publish>
แล้วรันต่อทุกครั้ง:  python3 tools/seo_catalog.py

- ตัดเปลือกที่ระบบ artifact ห่อให้ (บรรทัด <!doctype ...><body> และ </body></html>) ออก ถ้ามี
- หัวไฟล์ใช้หัวคงที่ของเว็บ (lang=th, viewport, og:image/og:url, twitter) — seo_catalog.py ใส่ title/description/JSON-LD ให้
- รูป/วิดีโอใน <script id="data"> ที่เป็น /_blob/<id> เปลี่ยนเป็นไฟล์ใน cat/ ตามคู่ที่ catalog.html เดิมใช้อยู่
  (จับคู่ตามตำแหน่งในข้อมูลสินค้าเดิม) ถ้ามี blob ใหม่ที่ไม่รู้จัก ให้ใส่คู่ใน tools/catalog_blob_map.json
  {"<blob id>": "cat/<ไฟล์>?v=<เวอร์ชัน>"} แล้วรันใหม่ (สคริปต์จะหยุดและบอก id ที่ขาด)
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import catalog_declutter

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, 'catalog.html')
EXTRA = os.path.join(REPO, 'tools', 'catalog_blob_map.json')
DATA_RE = re.compile(r'(<script type="application/json" id="data">)(.*?)(</script>)', re.S)

HEAD = ('<!doctype html><html lang="th"><head><meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
        '<meta property="og:image" content="https://fixtory-studio.pages.dev/og-catalog.jpg">'
        '<meta property="og:url" content="https://fixtory-studio.pages.dev/catalog">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        '<style>[hidden]{display:none!important}body{margin:0}img{max-width:100%}</style>\n')

# (ข้อความใน artifact, ข้อความบนเว็บ)
WEB_ONLY = [
    ('</style>\n<header class="top">',
     '</style>\n<script src="cart.js?v=20261220" defer></script>\n<header class="top">'),
    ("cur:' บาท',from:'เริ่ม'}",
     "cur:' บาท',from:''}"),
    ("el('div',{class:'row'},el('span',{class:'price'+(p.price==null||p.price===''?' ask':'')},(p.priceFrom||tiers(p).length>1&&!p.perPiece)&&p.price!=null&&p.price!==''?el('small',{},t('from')):null,priceText(p),p.perPiece?el('small',{style:'margin:0 0 0 4px'},'/ '+(lang==='en'?(p.unitEn||'pc'):(p.unit||'ชิ้น'))):null),",
     "el('div',{class:'row'},el('span',{class:'price'+(p.price==null||p.price===''?' ask':'')},priceText(p),(p.perPiece||((p.priceFrom||tiers(p).length>1)&&p.price!=null&&p.price!==''))?el('small',{style:'margin:0 0 0 4px'},'/ '+(lang==='en'?(p.unitEn||'pc'):(p.unit||'ชิ้น'))):null),"),
    # วิดีโอในรีวิว (ลูกค้าแนบ · ร้านอนุมัติแล้ว) — โหลดตัวเล่นเมื่อแตะเท่านั้น ไม่มีเสียงเอง
    (".rvit .rp{background:",
     ".rvit .rvv{justify-self:start;font:inherit;font-size:13.5px;font-weight:600;color:var(--accent-text);background:var(--sunk);border:0;border-radius:999px;padding:9px 16px;cursor:pointer;margin-top:2px}\n"
     ".rvit .rvf{display:grid;gap:4px;font-size:12.5px;margin-top:2px}.rvit .rvf iframe{width:100%;max-width:300px;aspect-ratio:3/4;border:0;border-radius:12px;background:var(--sunk)}.rvit .rvf a{color:var(--accent-text)}\n"
     ".rvit .rp{background:"),
    ("photo:'รูปจากลูกค้า'}", "photo:'รูปจากลูกค้า',vid:'ดูวิดีโอจากลูกค้า',vidNew:'เปิดวิดีโอในแท็บใหม่'}"),
    ("photo:'Customer photo'}", "photo:'Customer photo',vid:'Watch customer video',vidNew:'Open video in a new tab'}"),
    ("function fillReviews(p){\n",
     "function rvVid(v){   // v.id = ไฟล์ที่ร้านอนุมัติแล้ว (จากหลังร้าน) · แตะแล้วค่อยโหลดตัวเล่น\n"
     "  if(!v||!/^[\\w-]{20,}$/.test(v.id||''))return null;\n"
     "  const u='https://drive.google.com/file/d/'+v.id+'/';\n"
     "  return el('button',{class:'rvv',type:'button',onclick:e=>e.currentTarget.replaceWith(el('div',{class:'rvf'},el('iframe',{src:u+'preview',title:rt('vid'),allow:'fullscreen',allowfullscreen:true}),el('a',{href:u+'view',target:'_blank',rel:'noopener'},rt('vidNew'))))},'▶ '+rt('vid'));\n"
     "}\n"
     "function fillReviews(p){\n"),
    ("alt:rt('photo'),loading:'lazy'})))):null,\n", "alt:rt('photo'),loading:'lazy'})))):null,\n        rvVid(x.video),\n"),
]


def load_data(s):
    m = DATA_RE.search(s)
    if not m:
        sys.exit('ไม่พบ <script id="data">')
    return json.loads(m.group(2).replace('<\\/', '</'))


def pair(a, b, out):
    """จับคู่ค่า /_blob/ ใน artifact กับ path ใน catalog.html เดิม ตามตำแหน่งเดียวกัน"""
    if isinstance(a, dict) and isinstance(b, dict):
        for k in a:
            if k in b:
                pair(a[k], b[k], out)
    elif isinstance(a, list) and isinstance(b, list):
        for x, y in zip(a, b):
            pair(x, y, out)
    elif isinstance(a, str) and isinstance(b, str) and a.startswith('/_blob/') and not b.startswith('/_blob/'):
        out.setdefault(a, b)


def products_by_id(d):
    return {p.get('id'): p for p in d.get('products', [])}


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = open(sys.argv[1], encoding='utf-8').read()
    # ตัดเปลือก artifact
    if src.startswith('<!doctype html><html><head><meta charset=utf8>'):
        src = src[src.index('<body>') + len('<body>'):].lstrip('\n')
    src = re.sub(r'\s*</body></html>\s*$', '\n', src)
    # ตัด title / meta ของ artifact ด้านบน (เว็บใช้ของ seo_catalog.py)
    src = re.sub(r'^<title>[^<]*</title>\n', '', src, count=1)
    src = re.sub(r'^<meta name="claude:viewport-fit-sides" content="cover">\n', '', src, count=1)
    src = src.replace('\\n<meta name="claude:viewport-fit-sides" content="cover">\\n', '\\n\\n')

    # ลดหมวด/ข้อมูลซ้ำ (AU 22 ธ.ค.) — ใส่ให้ทุกครั้ง ไม่ว่า artifact จะแก้แล้วหรือยัง
    src = catalog_declutter.apply(src)

    # คู่ blob → ไฟล์ใน cat/
    mp = {}
    if os.path.exists(OUT):
        old, new = load_data(open(OUT, encoding='utf-8').read()), load_data(src)
        pair(new.get('shop', {}), old.get('shop', {}), mp)
        ob = products_by_id(old)
        for p in new.get('products', []):
            if p.get('id') in ob:
                pair(p, ob[p['id']], mp)
    if os.path.exists(EXTRA):
        mp.update(json.load(open(EXTRA, encoding='utf-8')))

    # ร่างใหม่ที่ยังไม่เคยอยู่ใน catalog.html → ไม่เอาขึ้นเว็บ (รูปยังไม่มีใน cat/ และยังไม่ประกาศ) · เอาขึ้นตอนเปิดขาย (status live)
    m = DATA_RE.search(src)
    raw = m.group(2)
    if os.path.exists(OUT):
        data = json.loads(raw.replace('<\\/', '</'))
        skip = [p['id'] for p in data['products'] if p.get('status') != 'live' and p.get('id') not in ob]
        if skip:
            data['products'] = [p for p in data['products'] if p['id'] not in skip]
            raw = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
            print('ข้ามร่างใหม่ (ยังไม่ขึ้นเว็บ):', ', '.join(skip))
    missing = sorted(set(re.findall(r'/_blob/[0-9a-f]+', raw)) - set(mp))
    if missing:
        sys.exit('blob ที่ยังไม่มีไฟล์ใน cat/ (ใส่ใน tools/catalog_blob_map.json):\n' + '\n'.join(missing))
    raw = re.sub(r'/_blob/[0-9a-f]+', lambda x: mp[x.group(0)], raw)
    src = src[:m.start(2)] + raw + src[m.end(2):]
    # ส่วนที่มีเฉพาะบนเว็บ (ตะกร้า + ป้ายราคา "/ ชิ้น" แทน "เริ่ม" · AU 20 ธ.ค.) — artifact ไม่มี ต้องใส่ทุกครั้งที่สร้าง
    for a, b in WEB_ONLY:
        if b in src:
            continue
        if src.count(a) != 1:
            sys.exit('ใส่ส่วนเฉพาะเว็บไม่ได้ (โค้ด artifact เปลี่ยน) แก้ WEB_ONLY: ' + a[:80])
        src = src.replace(a, b)
    if '/_blob/' in src[m.start():m.start() + len(raw) + 100]:
        sys.exit('ยังมี /_blob/ เหลือในข้อมูล')

    open(OUT, 'w', encoding='utf-8').write(HEAD + src.rstrip('\n') + '\n</body></html>')
    print('ok catalog.html ·', len(mp), 'blob → cat/ · ต่อด้วย: python3 tools/seo_catalog.py')


if __name__ == '__main__':
    main()
