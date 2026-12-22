#!/usr/bin/env python3
"""Fixtory thank-you card V1 — builds BW PNG (203/300 dpi) + colour PDF (bleed 3 mm)."""
import base64, os, sys
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

SP = os.path.dirname(os.path.abspath(__file__))  # วางโฟลเดอร์ fonts/ (DM Serif Display, Prompt, Chonburi จาก github.com/google/fonts) ไว้ข้างไฟล์นี้
FONTS = os.path.join(SP, 'fonts')
REPO = os.path.dirname(SP)
OUT = SP
os.makedirs(OUT, exist_ok=True)

def qr_svg(path, color):
    """Trace the module grid of an existing QR PNG (no re-encoding) into crisp SVG rects."""
    a = np.array(Image.open(path).convert('L')) < 128
    ys, xs = np.where(a)
    x0, y0 = xs.min(), ys.min()
    m = 12  # px per module in source files (verified)
    n = (xs.max() - x0 + 1) // m
    rects = []
    for r in range(n):
        for c in range(n):
            if a[y0 + r*m + m//2, x0 + c*m + m//2]:
                rects.append(f'<rect x="{c}" y="{r}" width="1.02" height="1.02"/>')
    return n, (f'<svg viewBox="0 0 {n} {n}" shape-rendering="crispEdges" fill="{color}" '
               f'xmlns="http://www.w3.org/2000/svg">{"".join(rects)}</svg>')

def font_face():
    out = []
    for fam, f, w in [('Prompt', 'Prompt-Light.ttf', 300), ('Prompt', 'Prompt-Regular.ttf', 400),
                      ('Prompt', 'Prompt-Medium.ttf', 500), ('Prompt', 'Prompt-SemiBold.ttf', 600),
                      ('DM Serif Display', 'DMSerifDisplay-Regular.ttf', 400),
                      ('Chonburi', 'Chonburi-Regular.ttf', 400)]:
        b = base64.b64encode(open(os.path.join(FONTS, f), 'rb').read()).decode()
        out.append(f"@font-face{{font-family:'{fam}';src:url(data:font/ttf;base64,{b});font-weight:{w}}}")
    return '\n'.join(out)

WORDING = {
    'a': ('ขอบคุณที่อุดหนุนนะคะ',
          'ชิ้นงานนี้พิมพ์ทีละชิ้นที่ร้านเล็ก ๆ ของเราในกรุงเทพฯ<br>หวังว่าจะได้อยู่ใช้งานกับคุณไปอีกนาน'),
    'b': ('ขอบคุณที่เลือก Fixtory นะคะ',
          'ทุกชิ้นพิมพ์ทีละชิ้นที่สตูดิโอเล็ก ๆ ในกรุงเทพฯ<br>ถ้าชอบ ฝากบอกต่อเพื่อน ๆ ด้วยนะคะ ♥'),
}

LOGO_COLOR = '''<svg viewBox="0 0 40 58" aria-hidden="true"><rect x="15.5" y="0" width="9" height="4.5" rx="1.6" fill="#C4714A"/><rect x="18" y="4" width="4" height="3.5" fill="#A85E3B"/><path d="M20 7.5L36 16.5L20 25.5L4 16.5Z" fill="#C97A53"/><path d="M4 16.5L20 25.5V28.5L4 19.5Z" fill="#A85E3B"/><path d="M36 16.5L20 25.5V28.5L36 19.5Z" fill="#B66A43"/><path d="M4 24.0L20 33.0L36 24.0V28.2L20 37.2L4 28.2Z" fill="#B4663F"/><path d="M4 29.2L20 38.2L36 29.2V33.4L20 42.4L4 33.4Z" fill="#9A5737"/><path d="M4 34.4L20 43.4L36 34.4V38.6L20 47.6L4 38.6Z" fill="#7C4830"/><path d="M4 39.6L20 48.6L36 39.6V43.8L20 52.8L4 43.8Z" fill="#5E3A2A"/><path d="M4 44.8L20 53.8L36 44.8V49.0L20 58.0L4 49.0Z" fill="#432D24"/></svg>'''
# Pure black version: same geometry, top face as outline so the shape still reads on 1-bit thermal.
LOGO_BW = '''<svg viewBox="0 0 40 58" aria-hidden="true"><rect x="15.5" y="0" width="9" height="4.5" rx="1.6" fill="#000"/><rect x="18" y="4" width="4" height="3.5" fill="#000"/><path d="M20 8.9L34 16.5L20 24.1L6 16.5Z" fill="#fff" stroke="#000" stroke-width="2.2"/><path d="M4 16.5L20 25.5V28.5L4 19.5Z" fill="#000"/><path d="M36 16.5L20 25.5V28.5L36 19.5Z" fill="#000"/><path d="M4 24.0L20 33.0L36 24.0V28.2L20 37.2L4 28.2Z" fill="#000"/><path d="M4 29.2L20 38.2L36 29.2V33.4L20 42.4L4 33.4Z" fill="#000"/><path d="M4 34.4L20 43.4L36 34.4V38.6L20 47.6L4 38.6Z" fill="#000"/><path d="M4 39.6L20 48.6L36 39.6V43.8L20 52.8L4 43.8Z" fill="#000"/><path d="M4 44.8L20 53.8L36 44.8V49.0L20 58.0L4 49.0Z" fill="#000"/></svg>'''

def html(mode, wording='a', qr_css_px=None, bleed=0):
    bw = mode == 'bw'
    if bw:
        C = dict(bg='#fff', ink='#000', acc='#000', soft='#fff', muted='#000', line='#000', qr='#000')
    else:
        C = dict(bg='#FAF8F4', ink='#2C2420', acc='#C4714A', soft='#F5E8DC', muted='#76665C', line='#E3D3C3', qr='#2C2420')
    n, tk = qr_svg(os.path.join(REPO, 'cat/qr-tiktok.png'), C['qr'])
    _, fb = qr_svg(os.path.join(REPO, 'cat/qr-facebook.png'), C['qr'])
    qs = f'{qr_css_px}px' if qr_css_px else '25mm'
    head, body = WORDING[wording]
    W, H = 100 + 2*bleed, 150 + 2*bleed
    logo = LOGO_BW if bw else LOGO_COLOR
    return f'''<!doctype html><html lang="th"><head><meta charset="utf-8"><style>
{font_face()}
@page{{size:{W}mm {H}mm;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{W}mm;height:{H}mm;background:{C['bg']};-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{font-family:'Prompt',sans-serif;color:{C['ink']};position:relative;overflow:hidden}}
.card{{position:absolute;left:{bleed}mm;top:{bleed}mm;width:100mm;height:150mm;padding:6mm 7mm 6.5mm;display:flex;flex-direction:column}}
.top{{display:flex;align-items:center;gap:2.6mm}}
.top svg{{width:7.6mm;height:11mm;flex:none}}
.wm{{font-family:'DM Serif Display','Chonburi',serif;font-size:19pt;letter-spacing:.09em;line-height:1;white-space:nowrap}}
.wm em{{font-style:normal;color:{C['acc']}}}
.tag{{font-size:8.5pt;font-weight:{500 if bw else 400};letter-spacing:.04em;color:{C['muted']};margin-top:1.2mm}}
.to{{margin-top:4.5mm;font-size:11pt;font-weight:500;display:flex;align-items:flex-end;gap:2mm}}
.to i{{flex:1;border-bottom:{'0.45mm solid #000' if bw else '0.3mm dashed '+C['muted']};height:6mm}}
h1{{margin-top:3.5mm;font-family:'Chonburi',serif;font-weight:400;font-size:{19 if wording=='a' else 17}pt;line-height:1.25;color:{C['acc'] if not bw else '#000'}}}
.body{{margin-top:2.2mm;font-size:9.6pt;line-height:1.5;font-weight:{500 if bw else 400}}}
.box{{margin-top:4mm;border:{'0.5mm solid #000' if bw else 'none'};background:{C['soft']};border-radius:3mm;padding:3.2mm 3.8mm}}
.box b{{display:block;font-size:11pt;font-weight:600;line-height:1.3}}
.box p{{font-size:9pt;line-height:1.5;margin-top:1mm;font-weight:{500 if bw else 400}}}
.care{{margin-top:3mm;font-size:8.5pt;line-height:1.45;font-weight:{500 if bw else 400};display:flex;gap:2mm}}
.care b{{font-weight:600;white-space:nowrap}}
.sp{{flex:1}}
.qrs{{display:flex;justify-content:space-around;align-items:flex-start;border-top:{'0.45mm solid #000' if bw else '0.3mm solid '+C['line']};padding-top:3mm}}
.q{{text-align:center;font-size:8.5pt;line-height:1.3;font-weight:{500 if bw else 400}}}
.q .im{{width:{qs};height:{qs};margin:0 auto 1.4mm;background:#fff;box-sizing:content-box;padding:0.9mm;border-radius:{0 if bw else 1.5}mm}}
.q .im svg{{display:block;width:100%;height:100%}}
.q b{{display:block;font-weight:600;font-size:9.5pt}}
.foot{{margin-top:2.4mm;text-align:center;font-size:9pt;font-weight:{500 if bw else 400};line-height:1.45}}
.foot b{{font-weight:600}}
</style></head><body><div class="card">
<div class="top">{logo}<div><div class="wm">FIXTORY<em>.STUDIO</em></div><div class="tag">Fixtory Studio · งานพิมพ์ 3 มิติ กรุงเทพฯ</div></div></div>
<div class="to">ถึง<i></i></div>
<h1>{head}</h1>
<p class="body">{body}</p>
<div class="box"><b>ชอบไหมคะ? ฝากรีวิวให้หน่อยนะ <svg viewBox="0 0 24 24" style="width:1em;height:1em;vertical-align:-0.12em;fill:currentColor"><path d="M12 2.6l2.9 5.9 6.5.9-4.7 4.6 1.1 6.5L12 17.4l-5.8 3.1 1.1-6.5L2.6 9.4l6.5-.9z"/></svg></b><p>สแกน QR “รีวิวสินค้า” บนใบปะหน้ากล่อง<br>หรือกดลิงก์รีวิวที่ร้านส่งให้ในแชต · ใช้เวลาไม่ถึง 1 นาที</p></div>
<p class="care"><b>ดูแลชิ้นงาน PLA</b><span>ห้ามทิ้งไว้ในรถกลางแดด ห้ามใส่น้ำร้อนหรือ<span style="white-space:nowrap">เครื่องล้างจาน</span> ชิ้นงานอาจบิดเสียรูป</span></p>
<div class="sp"></div>
<div class="qrs"><div class="q"><div class="im">{tk}</div><b>TikTok</b>@fixtory.studio</div><div class="q"><div class="im">{fb}</div><b>Facebook</b>fixtory.studio</div></div>
<div class="foot">ดูสินค้าทั้งหมด <b>fixtory-studio.pages.dev/catalog</b><br>สั่งทำ / สอบถาม โทร. <b>081-336-8232</b></div>
</div></body></html>''', n

def render_png(page, mode, dpi, wording, out):
    wpx = round(100/25.4*dpi); hpx = round(150/25.4*dpi)
    dsf = wpx/378
    mod = 7 if dpi < 250 else 10          # integer device px per QR module
    src, n = html(mode, wording, qr_css_px=n_css(mod, dsf))
    page.set_viewport_size({'width': 378, 'height': 567})
    # device scale factor needs a new context; handled by caller
    page.set_content(src); page.wait_for_timeout(300)
    page.screenshot(path=out, clip={'x':0,'y':0,'width':378,'height':567})
    return wpx, hpx

def n_css(mod, dsf, n=29):
    return n*mod/dsf

def main():
    with sync_playwright() as p:
        b = p.chromium.launch()
        jobs = []
        for dpi in (203, 300):
            for wording in ('a', 'b'):
                if wording == 'b' and dpi == 300: continue
                jobs.append((dpi, wording))
        for dpi, wording in jobs:
            wpx = round(100/25.4*dpi); hpx = round(150/25.4*dpi); dsf = wpx/378
            ctx = b.new_context(device_scale_factor=dsf, viewport={'width':378,'height':567})
            pg = ctx.new_page()
            mod = 7 if dpi < 250 else 10
            src, n = html("bw", wording, qr_css_px=29*mod/dsf)
            pg.set_content(src); pg.wait_for_timeout(400)
            print('spacer px', pg.evaluate("document.querySelector('.sp').getBoundingClientRect().height"), 'card bottom', pg.evaluate("document.querySelector('.foot').getBoundingClientRect().bottom"))
            raw = os.path.join('/tmp', f'raw_bw_{dpi}_{wording}.png')
            pg.screenshot(path=raw)
            im = Image.open(raw).convert('L')
            if im.size != (wpx, hpx):
                print('size', im.size, '->', (wpx, hpx)); im = im.crop((0,0,wpx,hpx))
            bw = im.point(lambda v: 255 if v > 150 else 0).convert('1')   # pure 1-bit, no grey
            name = f'fixtory_thankyou_V1_bw_100x150_{dpi}dpi.png' if wording=='a' else f'fixtory_thankyou_V1_bw_100x150_{dpi}dpi_wordingB.png'
            bw.save(os.path.join(OUT, name), dpi=(dpi, dpi))
            print('wrote', name, bw.size)
            ctx.close()
        # colour PDF 106x156 (bleed 3 mm) + preview PNG
        ctx = b.new_context(device_scale_factor=300/96)
        pg = ctx.new_page()
        src, _ = html('color', 'a', bleed=3)
        pg.set_content(src); pg.wait_for_timeout(400)
        pg.pdf(path=os.path.join(OUT, 'fixtory_thankyou_V1_color_100x150_bleed3mm.pdf'),
               width='106mm', height='156mm', print_background=True, prefer_css_page_size=True)
        pg.set_viewport_size({'width': round(106/25.4*96), 'height': round(156/25.4*96)})
        pg.screenshot(path=os.path.join('/tmp', 'color_bleed_300.png'))
        ctx.close(); b.close()

if __name__ == '__main__':
    main()
