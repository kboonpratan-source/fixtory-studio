"""Fixtory Thank You card V2 — การ์ดต้นฉบับของ AU + QR แคตตาล็อก (QR ที่ 3)

แก้เฉพาะในกล่อง "สแกนเพื่อติดตามร้าน": ลบป้าย "@ fixtory.studio" + ลูกศร/เส้นแสงทางขวา
แล้ววาง QR แคตตาล็อก (กรอบขาว + ป้ายใต้แบบเดียวกับ TikTok/Facebook) ที่ระยะห่างเท่ากัน
ส่วนอื่นของรูปเป็นพิกเซลเดิมทั้งหมด · QR TikTok/Facebook ไม่แตะ

ใช้:  python3 Fixtory_Thank_You_V2_build.py <ต้นฉบับ.png 1024x1536> <ต้นฉบับ A4.pdf> <Prompt-SemiBold.ttf> <out_dir>
ต้นฉบับอยู่ใน branch ref/thankyou-au-original (8952c28) · ฟอนต์ Prompt จาก github.com/google/fonts (ofl/prompt)
"""
import sys, os, zlib
import numpy as np
import qrcode
import pikepdf
from PIL import Image, ImageDraw, ImageFont

CATALOG = 'https://fixtory-studio.pages.dev/catalog'
LABEL = 'แคตตาล็อก'

# พิกัดที่วัดจากรูปต้นฉบับ (px บนรูป 1024x1536)
TT_FRAME = (118, 719, 353, 937)      # กรอบขาว TikTok (x0,y0,x1,y1 รวมขอบ)
FB_FRAME = (396, 719, 631, 936)
PITCH = FB_FRAME[0] - TT_FRAME[0]    # 278
DIV_X = (366, 376)                   # เส้นคั่นแนวตั้งระหว่าง TikTok/Facebook
DIV_Y = (740, 941)
ERASE = (640, 735, 946, 942)         # พื้นที่ป้าย @ + ลูกศร + เส้นแสง (อยู่ในกรอบส้ม ห่างเส้นกรอบ/มุมโค้ง)
PILL_INSET = 9                       # ป้ายใต้ QR เยื้องจากขอบกรอบขาว (FB: 405..621)
PILL_BOTTOM = 970
PILL_COLOR = (254, 226, 194)
TEXT_COLOR = (66, 31, 10)
TEXT_BASELINE = 959                  # baseline ของคำ TikTok/Facebook
LATIN_CAP_PX = 21                    # ความสูงตัว F ใน "Facebook"
QR_OFFSET = (31, 21)                 # QR ในกรอบขาว (TikTok: x+30, y+21)
MODULE = 6                           # px ต่อโมดูล (เท่าของเดิม ~6 px)


def fill_background(a, box):
    """เติมพื้นครีมแบบไล่ค่าตามแถวจากขอบซ้าย→ขวาของพื้นที่ + noise เบา ๆ ให้เนียนเหมือนเดิม"""
    x0, y0, x1, y1 = box
    rng = np.random.default_rng(7)
    for y in range(y0, y1):
        L = a[y, x0 - 4:x0].astype(float).mean(0)
        R = a[y, x1:x1 + 3].astype(float).mean(0)
        t = np.linspace(0, 1, x1 - x0)[:, None]
        row = L * (1 - t) + R * t + rng.normal(0, 0.6, (x1 - x0, 3))
        a[y, x0:x1] = np.clip(np.round(row), 0, 255)


def supersampled_pill(w, h, r, color, bg_patch, ss=4):
    m = Image.new('L', (w * ss, h * ss), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), r * ss, fill=255)
    m = m.resize((w, h), Image.LANCZOS)
    top = Image.new('RGB', (w, h), color)
    return Image.composite(top, bg_patch, m)


def build_card(src_png, font_path):
    im = Image.open(src_png).convert('RGB')
    assert im.size == (1024, 1536)
    a = np.asarray(im).copy()

    # 1) ลบป้าย @fixtory.studio + ลูกศร + เส้นแสง
    fill_background(a, ERASE)

    # 2) เส้นคั่นที่ 2 — คัดลอกเส้นคั่นเดิมไปทางขวา 1 ช่อง
    x0, x1 = DIV_X
    a[DIV_Y[0]:DIV_Y[1], x0 + PITCH:x1 + PITCH] = np.asarray(im)[DIV_Y[0]:DIV_Y[1], x0:x1]
    out = Image.fromarray(a)

    fx0 = TT_FRAME[0] + 2 * PITCH
    fy0, fx1, fy1 = TT_FRAME[1], TT_FRAME[2] + 2 * PITCH, TT_FRAME[3]

    # 3) ป้ายใต้ (pill) — ส่วนบนซ่อนใต้กรอบขาวแบบของเดิม
    px0, px1 = fx0 + PILL_INSET, fx1 - PILL_INSET + 1
    py0, py1 = fy1 - 30, PILL_BOTTOM
    patch = out.crop((px0, py0, px1, py1))
    out.paste(supersampled_pill(px1 - px0, py1 - py0, 22, PILL_COLOR, patch), (px0, py0))

    # 4) กรอบขาว
    ImageDraw.Draw(out).rectangle((fx0, fy0, fx1, fy1), fill=(255, 255, 255))

    # 5) QR แคตตาล็อก (โมดูลเต็มพิกเซล คม)
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0, box_size=1)
    q.add_data(CATALOG); q.make(fit=True)
    mat = np.array(q.get_matrix(), dtype=bool)
    n = mat.shape[0]
    qr = Image.fromarray(np.where(mat, 0, 255).astype(np.uint8)).resize((n * MODULE,) * 2, Image.NEAREST)
    out.paste(qr.convert('RGB'), (fx0 + QR_OFFSET[0], fy0 + QR_OFFSET[1]))

    # 6) คำบนป้าย — Prompt SemiBold ขนาดเทียบให้ตัว F สูงเท่า "Facebook" เดิม
    size = 10
    while True:
        f = ImageFont.truetype(font_path, size, layout_engine=ImageFont.Layout.RAQM)
        bb = f.getbbox('F', anchor='ls')
        if -bb[1] >= LATIN_CAP_PX: break
        size += 0.25
    ss = 4
    fbig = ImageFont.truetype(font_path, size * ss, layout_engine=ImageFont.Layout.RAQM)
    bb = fbig.getbbox(LABEL, anchor='ls')
    tw, th = bb[2] - bb[0] + 8 * ss, bb[3] - bb[1] + 8 * ss
    m = Image.new('L', (tw, th), 0)
    ImageDraw.Draw(m).text((4 * ss - bb[0], 4 * ss - bb[1]), LABEL, font=fbig, fill=255, anchor='ls')
    m = m.resize((tw // ss, th // ss), Image.LANCZOS)
    cx = (fx0 + fx1 + 1) / 2
    x = round(cx - (bb[2] - bb[0]) / 2 / ss - 4)
    y = round(TEXT_BASELINE - 4 + bb[1] / ss)  # baseline ตรงกับ TikTok/Facebook
    out.paste(Image.new('RGB', m.size, TEXT_COLOR), (x, y), m)
    info = dict(qr_version=q.version, modules=n, qr_px=n * MODULE, qr_box=(fx0 + QR_OFFSET[0], fy0 + QR_OFFSET[1]),
                frame=(fx0, fy0, fx1, fy1), font_px=size)
    return out, info


def build_pdf(card, src_pdf, out_pdf):
    pdf = pikepdf.open(src_pdf)
    xo = pdf.pages[0].Resources.XObject
    imgs = [v for v in xo.values() if v.get('/Subtype') == '/Image']
    assert len(imgs) == 1  # รูปเดียววาดซ้ำ 4 ตำแหน่ง → เปลี่ยนรูปที่เดียว ตำแหน่ง/crop mark คงเดิม
    obj = imgs[0]
    assert int(obj.Width) == 1024 and int(obj.Height) == 1536
    obj.write(zlib.compress(card.tobytes(), 9), filter=pikepdf.Name.FlateDecode)
    title = 'Fixtory Studio Thank You Card V2 - catalog QR added'
    pdf.docinfo['/Title'] = title
    with pdf.open_metadata(set_pikepdf_as_editor=False) as meta:
        meta['dc:title'] = title
    pdf.save(out_pdf)


if __name__ == '__main__':
    src_png, src_pdf, font, out_dir = sys.argv[1:5]
    os.makedirs(out_dir, exist_ok=True)
    card, info = build_card(src_png, font)
    print(info)
    card.save(os.path.join(out_dir, 'Fixtory_Thank_You_V2_card_1024x1536.png'), optimize=True)
    build_pdf(card, src_pdf, os.path.join(out_dir, 'Fixtory_Thank_You_V2_A4_4up.pdf'))
