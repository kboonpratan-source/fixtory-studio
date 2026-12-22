#!/usr/bin/env python3
"""ให้เสิร์ช/AI อ่าน catalog.html ได้โดยไม่ต้องรัน JS (งาน web-ai-search-visibility-20261212)

รันทุกครั้งหลัง build_static_catalog.py:  python3 tools/seo_catalog.py
- ชื่อแท็บ / คำอธิบาย / og ของหน้าแคตตาล็อก + canonical
- JSON-LD: OnlineStore (ร้าน) + ItemList ของ Product เฉพาะสินค้า status live
- <noscript> รายการสินค้า (ชื่อ คำอธิบายสั้น ราคา ลิงก์) + ลิงก์ "เกี่ยวกับ Fixtory Studio"
ข้อมูลทั้งหมดดึงจาก <script id="data"> ในไฟล์เอง · สินค้าร่าง/ซ่อน ไม่ถูกใส่ · รันซ้ำได้ (แทนที่บล็อกเดิม)
"""
import html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catalog_declutter import HEAD_TH

BASE = 'https://fixtory-studio.pages.dev/'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(REPO, 'catalog.html')
s = open(P, encoding='utf-8').read()
d = json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', s, re.S).group(1).replace('<\\/', '</'))
shop = d['shop']
live = [p for p in d['products'] if p.get('status') == 'live']
e = lambda t: html.escape(str(t or ''), quote=True)
absu = lambda u: u if re.match(r'https?://', u or '') else BASE + (u or '').lstrip('/')
names = [p['name'] for p in live]

TITLE = 'แคตตาล็อกสินค้า Fixtory Studio · งานพิมพ์ 3 มิติ กรุงเทพฯ'
DESC = ('Fixtory Studio ร้านงานพิมพ์ 3 มิติ ' + HEAD_TH + ' · ใส่ชื่อได้ — '
        + ' · '.join(names)
        + ' · สั่งออนไลน์ ส่งทั่วประเทศ')
OGD = ' · '.join(names[:4]) + ' — ดูสินค้าและสั่งซื้อออนไลน์ได้เลย'

socials = [x['url'] for x in shop.get('socials', []) if x.get('url')]
org = {
    '@type': 'OnlineStore', '@id': BASE + '#store',
    'name': 'Fixtory Studio', 'alternateName': 'fixtory.studio',
    'url': BASE + 'catalog', 'logo': BASE + 'icons/icon-512.png', 'image': BASE + 'og-catalog.jpg',
    'description': 'ร้านงานพิมพ์ 3 มิติ ' + HEAD_TH + ' — พวงกุญแจใส่ชื่อ ของใช้ในบ้านและโต๊ะทำงาน สั่งออนไลน์ ส่งทั่วประเทศ',
    'telephone': '+66-81-336-8232',
    'address': {'@type': 'PostalAddress', 'addressLocality': 'Bangkok', 'addressRegion': 'กรุงเทพมหานคร', 'addressCountry': 'TH'},
    'areaServed': {'@type': 'Country', 'name': 'Thailand'},
    'sameAs': socials,
    'contactPoint': {'@type': 'ContactPoint', 'telephone': '+66-81-336-8232', 'contactType': 'customer service', 'availableLanguage': ['th', 'en']},
}
items = []
for i, p in enumerate(live, 1):
    url = p.get('orderUrl') or (BASE + 'catalog#p-' + p['id'])
    prod = {'@type': 'Product', 'name': p['name'], 'description': p.get('summary', '').strip(),
            'image': [absu(u) for u in p.get('images', [])[:3]] or [BASE + 'og-catalog.jpg'],
            'brand': {'@type': 'Brand', 'name': 'Fixtory Studio'}, 'category': p.get('category', ''), 'url': url}
    if p.get('price') and p.get('priceMax') and p['priceMax'] > p['price']:
        # สินค้าหลายขนาดในการ์ดเดียว (เช่น ปลอกขวดยาดม 109–129) → ช่วงราคา
        prod['offers'] = {'@type': 'AggregateOffer', 'lowPrice': str(p['price']), 'highPrice': str(p['priceMax']),
                          'priceCurrency': 'THB', 'offerCount': str(len([l for l in (p.get('tiers') or '').split('\n') if '|' in l]) or 2),
                          'availability': 'https://schema.org/InStock', 'url': url,
                          'seller': {'@id': BASE + '#store'}}
    elif p.get('price'):
        prod['offers'] = {'@type': 'Offer', 'price': str(p['price']), 'priceCurrency': 'THB',
                          'availability': 'https://schema.org/InStock', 'url': url,
                          'seller': {'@id': BASE + '#store'}}
    items.append({'@type': 'ListItem', 'position': i, 'item': prod})
ld = {'@context': 'https://schema.org', '@graph': [org, {'@type': 'ItemList', 'name': 'สินค้า Fixtory Studio', 'itemListElement': items}]}
LD = json.dumps(ld, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

head = ('<!--seo:start-->\n<title>' + e(TITLE) + '</title>\n'
        '<meta name="description" content="' + e(DESC) + '">\n'
        '<link rel="canonical" href="' + BASE + 'catalog">\n'
        '<meta property="og:site_name" content="Fixtory Studio"><meta property="og:type" content="website"><meta property="og:title" content="' + e(TITLE) + '">\n'
        '<meta property="og:description" content="' + e(OGD) + '">\n'
        '<script type="application/ld+json">' + LD + '</script>\n<!--seo:end-->')
lis = ''.join('<li><h2><a href="' + e(p.get('orderUrl') or 'catalog') + '">' + e(p['name']) + '</a></h2><p>' + e(p.get('summary', '').strip())
              + '</p><p>ราคา ฿' + e(p.get('price')) + (' – ' + e(p['priceMax']) if (p.get('priceMax') or 0) > (p.get('price') or 0) else '') + (' · ' + e(p['priceNote']) if p.get('priceNote') else '') + '</p></li>' for p in live)
body = ('<!--seo-body:start--><noscript><main><h1>Fixtory Studio · แคตตาล็อกสินค้า</h1><p>' + e(HEAD_TH)
        + '</p><ul>' + lis + '</ul><p>' + e(shop.get('contact')) + '</p></main></noscript>'
        '<footer class="fx-about"><a href="about">เกี่ยวกับ Fixtory Studio</a></footer>'
        '<script>(function(){try{var m=location.search.match(/[?&]sale=([^&#]*)/)||[0,sessionStorage.getItem("fixtorySaleRef")];if(!m[1])return;var a=document.querySelector(".fx-about a[href=about]");if(a)a.href="about?sale="+m[1]}catch(e){}})();'
        # ลิงก์ท้ายหน้าเปลี่ยนภาษาตามปุ่ม TH/EN (หน้าแคตตาล็อกตั้ง <html lang> ทุกครั้งที่สลับ)
        '(function(){var h=document.documentElement,a=document.querySelector(".fx-about a[href^=about]");if(!a)return;function f(){a.textContent=h.lang==="en"?"About Fixtory Studio":"เกี่ยวกับ Fixtory Studio"}f();new MutationObserver(f).observe(h,{attributes:true,attributeFilter:["lang"]})})()</script>'
        '<style>.fx-about{text-align:center;font:13px/1.6 "DM Sans","Prompt",system-ui,sans-serif;color:#6F6056;padding:4px 16px calc(28px + env(safe-area-inset-bottom))}.fx-about a{color:#A9572F}</style><!--seo-body:end-->')

s = re.sub(r'<!--seo:start-->.*?<!--seo:end-->\n?', '', s, flags=re.S)
s = re.sub(r'<!--seo-body:start-->.*?<!--seo-body:end-->', '', s, flags=re.S)
# หัวเดิมจาก build script: เอา title / description / og:type / og:title / og:description ออก (บรรทัดแรก ๆ ของไฟล์เท่านั้น)
top, rest = s[:3000], s[3000:]
top = re.sub(r'<title>[^<]*</title>\n?', '', top, count=1)
top = re.sub(r'<meta name="description"[^>]*>\n?', '', top, count=1)
top = re.sub(r'<meta property="og:type"[^>]*>', '', top, count=1)
top = re.sub(r'<meta property="og:title"[^>]*>\n?', '', top, count=1)
top = re.sub(r'<meta property="og:description"[^>]*>\n?', '', top, count=1)
top = re.sub(r'<link rel="canonical"[^>]*>\n?', '', top)
s = top + rest
i = s.index('<meta name="viewport"'); i = s.index('>', i) + 1
s = s[:i] + '\n' + head + s[i:]
j = s.rindex('</body>')
s = s[:j] + body + s[j:]
open(P, 'w', encoding='utf-8').write(s)
print('ok', len(live), 'live products ·', ', '.join(p['id'] for p in live))
