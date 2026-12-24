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
    # วิดีโอในรีวิว (ลูกค้าแนบ · ร้านอนุมัติแล้ว) — ช่องแรกในแถวรูปลูกค้า ภาพนิ่ง + ▶ (AU 23 ธ.ค.) · โหลดตัวเล่นเมื่อแตะเท่านั้น ไม่มีเสียงเอง
    # กรอบใหญ่ใต้แถวกรอบเดียวต่อรีวิว: วิดีโอ/รูปสลับกันในกรอบเดิม แตะรูปใหญ่ = เต็มจอ (AU 23 ธ.ค. รอบ 3)
    (".rvit .rp{background:",
     ".rvit .rvv{position:relative;width:64px;height:64px;padding:0;border:0;border-radius:10px;overflow:hidden;background:#2C2420;box-shadow:inset 0 0 0 1.5px var(--lav-2);cursor:pointer}\n"
     ".rvit .rvv img{position:absolute;inset:0;display:block}\n"
     ".rvit .rvv .vl{position:absolute;left:50%;bottom:3px;transform:translateX(-50%);padding:0 6px;border-radius:999px;background:rgba(44,36,32,.82);color:#fff;font-size:10.5px;font-weight:600;line-height:15px;white-space:nowrap}\n"
     ".rvit .ph button[aria-pressed=\"true\"]{box-shadow:0 0 0 2.5px var(--accent)}\n"
     ".rvit .rvf{position:relative;width:100%;aspect-ratio:3/4;max-height:60vh;margin-top:4px;border-radius:12px;overflow:hidden;background:var(--sunk)}\n"
     ".rvit .rvf>*,.rvit .rvz img{position:absolute;inset:0;width:100%;height:100%;border:0}\n"
     ".rvit .rvz{padding:0;background:none;cursor:zoom-in}.rvit .rvz img{object-fit:contain}.rvit .rvz:focus-visible{outline-offset:-4px}\n"
     ".rvit .rp{background:"),
    ("photo:'รูปจากลูกค้า'}", "photo:'รูปจากลูกค้า',vid:'ดูวิดีโอจากลูกค้า',vidTag:'วิดีโอ'}"),
    ("photo:'Customer photo'}", "photo:'Customer photo',vid:'Watch customer video',vidTag:'Video'}"),
    ("function fillReviews(p){\n",
     "function rvVid(v){   // v.id = ไฟล์ที่ร้านอนุมัติแล้ว (จากหลังร้าน) · คืน [ช่องวิดีโอ, ตัวสร้างตัวเล่น] · แตะแล้วค่อยโหลดตัวเล่น\n"
     "  if(!v||!/^[\\w-]{20,}$/.test(v.id||''))return null;\n"
     "  const im=el('img',{alt:'',loading:'lazy',referrerpolicy:'no-referrer'});\n"
     "  im.onerror=()=>im.remove();im.onload=()=>{if(im.naturalWidth<100)im.remove()};   // Drive ยังทำภาพไม่เสร็จ (หรือให้มาแค่ไอคอนเล็ก) → เหลือช่องสีเข้ม + ▶\n"
     "  im.src='https://drive.google.com/thumbnail?id='+v.id+'&sz=w400';\n"
     "  return [el('button',{class:'rvv',type:'button','aria-label':rt('vid'),'aria-pressed':'false'},im,el('span',{class:'vt-play','aria-hidden':'true'}),el('span',{class:'vl','aria-hidden':'true'},rt('vidTag'))),\n"
     "    ()=>el('iframe',{src:'https://drive.google.com/file/d/'+v.id+'/preview',title:rt('vid'),allow:'fullscreen',allowfullscreen:true})];\n"
     "}\n"
     "function rvBig(p,im,i){   // รูปใหญ่ในกรอบ: =w200 รองพื้นจน =w1600 มา · แตะ = ตัวดูรูปเต็มจอ เฉพาะรูปของรีวิวนี้\n"
     "  const lo=el('img',{src:im[i]+'=w200',alt:''}),hi=el('img',{alt:'',decoding:'async'});\n"
     "  hi.onload=()=>lo.remove();hi.onerror=()=>hi.remove();hi.src=im[i]+'=w1600';\n"
     "  return el('button',{class:'rvz',type:'button','aria-label':rt('photo')+' — '+(lang==='en'?'View full screen':'ขยายรูปเต็มจอ'),onclick:e=>openViewer(p,im.map(z=>z+'=w1600'),i,e.currentTarget,rt('photo'))},lo,hi);\n"
     "}\n"
     "function rvMedia(p,x){   // แถวรูปลูกค้า: วิดีโอช่องแรก ตามด้วยรูป · กรอบใหญ่ใต้แถวกรอบเดียวต่อรีวิว: แตะช่องอื่น = สลับ (ตัวเล่นถูกเอาออก เสียงหยุด) แตะช่องเดิม = ปิด\n"
     "  const v=rvVid(x.video),im=x.imgs||[];\n"
     "  if(!v&&!im.length)return [];\n"
     "  const box=el('div',{class:'rvf',hidden:true});let on=null;\n"
     "  const pick=(b,mk)=>{if(on)on.setAttribute('aria-pressed','false');on=on===b?null:b;if(on)on.setAttribute('aria-pressed','true');box.replaceChildren(...(on?[mk()]:[]));box.hidden=!on};\n"
     "  if(v)v[0].addEventListener('click',()=>pick(v[0],v[1]));\n"
     "  return [el('div',{class:'ph'},v&&v[0],...im.map((u,i)=>el('button',{class:'rvp',type:'button','aria-pressed':'false',onclick:e=>pick(e.currentTarget,()=>rvBig(p,im,i))},el('img',{src:u+'=w200',alt:rt('photo'),loading:'lazy'})))),box];\n"
     "}\n"
     "function fillReviews(p){\n"),
    ("(x.imgs||[]).length?el('div',{class:'ph'},x.imgs.map(u=>el('a',{href:u,target:'_blank',rel:'noopener'},el('img',{src:u+'=w200',alt:rt('photo'),loading:'lazy'})))):null,\n",
     "...rvMedia(p,x),\n"),
    # รูปลูกค้าในรีวิวเปิดในหน้าเดิม ไม่เด้งแท็บใหม่ · เต็มจอใช้ตัวดูรูปเดียวกับแกลเลอรี (AU 23 ธ.ค.)
    (".rvit .ph a{width:64px;height:64px;border-radius:10px;overflow:hidden;background:var(--sunk);display:block}",
     ".rvit .rvp{width:64px;height:64px;padding:0;border:0;border-radius:10px;overflow:hidden;background:var(--sunk);display:block;cursor:pointer}"),
    ("function openViewer(p,urls,start,opener){",
     "function openViewer(p,urls,start,opener,alt){"),
    ("alt:imgAlt(p,u)+' — '+(en?",
     "alt:(alt||imgAlt(p,u))+' — '+(en?"),
    # กดลูกศรจนสุดแล้วปุ่มถูกปิด โฟกัสหลุด ทำให้ Esc ไม่ทำงาน → ย้ายโฟกัสไปปุ่มปิด
    ("prev.disabled=idx===0;next.disabled=idx===N-1}",
     "const f=document.activeElement;prev.disabled=idx===0;next.disabled=idx===N-1;if(f&&f.disabled)xBtn.focus({preventScroll:true})}"),
    # คลิปแนวตั้งที่มีคำกำกับ: ย่อให้พอดีกรอบ ไม่สูงเกินจนโดนตัดบนมือถือ (AU 24 ธ.ค.)
    (".vid-cap{position:relative;width:100%;height:100%;min-height:0;display:grid;place-items:center;",
     ".vid-cap{position:relative;width:100%;height:100%;min-height:0;display:grid;place-items:center;grid-template-rows:minmax(0,1fr);"),
    # ช่องขนาดหน้า EN ใช้ sizeEn (ไม่มี = size เดิม) (AU 24 ธ.ค.)
    ("[t('size'),p.size]", "[t('size'),L(p,'size')]"),
]


# กรอบสวิตช์: คลิปวิธีประกอบ + ขั้นตอนประกอบ (AU 24 ธ.ค.) — artifact ยังไม่มี ใส่ให้ทุกครั้งที่สร้าง
# ถ้า artifact มีแล้ว (คลิปเดียวกัน / ขึ้นต้น "วิธีประกอบ:") จะไม่ใส่ซ้ำ
HOWTO_CLIP = {'url': 'cat/switchframe-howto.mp4?v=20261224', 'poster': 'cat/switchframe-howto-poster.jpg?v=20261224',
              'cap': 'วิธีประกอบ · คลิปจากลูกค้า', 'capEn': 'How to assemble · Customer video'}
HOWTO_STEPS = [   # (ช่อง, ต่อจากบรรทัดที่ขึ้นต้นด้วย, ขึ้นต้นบรรทัดใหม่, ข้อความต่อ)
    ('features', 'หัวคันโยก Snap-Fit', 'วิธีประกอบ:',
     ' 1) เช็ดปุ่มสวิตช์ให้สะอาดและแห้ง ติดก้านด้วยเทป 2 หน้า  2) สวมกรอบครอบหน้ากากสวิตช์ ให้ก้านโผล่ออกมาตรงช่อง  3) กดหัวกลมเข้ากับก้านจนล็อก แล้วลองดันขึ้นลง'),
    ('featuresEn', 'Snap-fit lever head', 'How to assemble:',
     ' 1) Wipe the switch clean and dry, then stick the stem on with double-sided tape  2) Fit the frame over the switch plate so the stem comes through the slot  3) Press the round knob onto the stem until it locks, then try it up and down'),
]

# ขนาดภาษาอังกฤษ (AU 24 ธ.ค.) — artifact ยังไม่มี sizeEn · ถ้า artifact ใส่แล้วใช้ของ artifact
SIZE_EN = {
    'switchframe': 'Frame 90 × 90 mm, 17 mm deep · inside 88.09 × 88.09 mm · round knob Ø 24 mm',
    'oilsleeve': '8 / 5 / 3 cc',
    'letter': '~6.5 cm tall · 5 mm thick',
    'namepop': 'Ø40 / 50 / 60 mm · Griptok Ø40 mm',
    'snowtree': 'About 21 cm tall',
}


def web_data(d):
    """ข้อมูลสินค้าที่มีเฉพาะบนเว็บ (เรียกหลังแปลง blob → cat/ แล้ว) · รันซ้ำได้"""
    by = products_by_id(d)
    for pid, en in SIZE_EN.items():
        if pid in by and not by[pid].get('sizeEn'):
            by[pid]['sizeEn'] = en
    p = by['switchframe']
    vids = p.setdefault('videos', [])
    if not any('switchframe-howto.mp4' in v.get('url', '') for v in vids):
        i = next((k for k, v in enumerate(vids) if 'switchframe-customer.mp4' in v.get('url', '')), None)
        if i is None:
            sys.exit('web_data: ไม่พบคลิปลูกค้าเดิมของ switchframe')
        vids.insert(i + 1, dict(HOWTO_CLIP))
    for key, after, head, text in HOWTO_STEPS:
        lines = p[key].split('\n')
        if any(x.startswith(head) for x in lines):
            continue
        i = next((k for k, x in enumerate(lines) if x.startswith(after)), None)
        if i is None:
            sys.exit('web_data: ไม่พบบรรทัด "' + after + '" ใน switchframe.' + key)
        lines.insert(i + 1, head + text)
        p[key] = '\n'.join(lines)
    return d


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
    raw = json.dumps(web_data(json.loads(raw.replace('<\\/', '</'))), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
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
