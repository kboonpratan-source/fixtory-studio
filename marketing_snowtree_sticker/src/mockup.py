"""ม็อกอัป: วางสติกเกอร์บนฝากล่องดำด้านจากรูป ref_snowtree/snowtree_ref_7.jpg (branch ref/snowtree-photos)
ดวง 60 มม. บนฝา (เอียงตามขอบฝาจริง) + ดวง 30 มม. ปิดปากถุงขุ่น
รัน: python3 mockup.py <snowtree_ref_7.jpg> <Prompt-600.ttf> <Prompt-500.ttf>
(ต้องรัน gen.py ก่อน เพื่อให้มี print/_tmp/{A,B,C}_{lid_60mm,bag_30mm}.png)"""
import sys, os, math
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(os.path.join(HERE, '..'))
TMP = os.path.join(OUT, 'print', '_tmp')
ref, F6, F5 = sys.argv[1:4]
base = Image.open(ref).convert('RGB')   # 1666×2212

# เรขาคณิตฝากล่อง (พิกเซลรูปต้นฉบับ): ขอบบนฝา (0,780)→(796,655), ขอบขวา (796,655)→(924,2212)
ex = np.array([796, -125.0]); ex /= np.linalg.norm(ex)
ey = np.array([128, 1557.0]); ey /= np.linalg.norm(ey)
PX_PER_MM = 4.0           # ประมาณ: ฝากว้าง ~21 ซม. ≈ 840 px
LID = dict(c=(415, 1390), ex=ex, ey=ey * 0.97, mm=64.0)            # ดวงใหญ่ + bleed (ภาพ 64 มม.)
BAG = dict(c=(1255, 560), ex=np.array([0.995, -0.10]), ey=np.array([0.10, 0.96]), mm=34.0)

def place(canvas, sticker_png, g, bleed_mm=2.0, light_from=None):
    st = Image.open(sticker_png).convert('RGBA')
    S = st.width; mm_full = g['mm']; cut_mm = mm_full - 2 * bleed_mm
    # ตัดตามเส้นไดคัท (ทิ้ง bleed)
    m = Image.new('L', (S, S), 0)
    r = S * cut_mm / mm_full / 2
    ImageDraw.Draw(m).ellipse((S/2 - r, S/2 - r, S/2 + r, S/2 + r), fill=255)
    st.putalpha(Image.fromarray(np.minimum(np.asarray(st.getchannel('A')), np.asarray(m))))
    k = PX_PER_MM * mm_full / S   # px รูป ต่อ px สติกเกอร์
    cx, cy = g['c']; a = g['ex'] * k; b = g['ey'] * k
    # forward: X = cx + a*(u-S/2) + b*(v-S/2)  → inverse สำหรับ PIL
    A = np.array([[a[0], b[0]], [a[1], b[1]]]); Ai = np.linalg.inv(A)
    W, H = canvas.size
    off = np.array([cx, cy]) - A @ np.array([S/2, S/2])
    inv = Ai; t = -Ai @ off
    warped = st.transform((W, H), Image.AFFINE, (inv[0,0], inv[0,1], t[0], inv[1,0], inv[1,1], t[1]), resample=Image.BICUBIC)
    alpha = warped.getchannel('A')
    # เงาบาง ๆ (สติกเกอร์บางมาก)
    sh = alpha.filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v * 0.35))
    shadow_layer = Image.new('RGB', (W, H), (0, 0, 0))
    shifted = Image.new('L', (W, H), 0); shifted.paste(sh, (2, 3))
    canvas = Image.composite(shadow_layer, canvas, shifted)
    # แสงตามพื้นผิวจริง: ความสว่างท้องถิ่นของพื้นรอบ ๆ (ฝาดำด้าน มีไล่แสง)
    lum = np.asarray(canvas.convert('L').filter(ImageFilter.GaussianBlur(40)), float)
    ys, xs = np.nonzero(np.asarray(alpha) > 0)
    ref_l = np.median(lum[ys, xs])
    gain = np.clip(lum / max(ref_l, 1), 0.88, 1.12)
    rgb = np.asarray(warped.convert('RGB'), float) * gain[..., None] * 0.93
    # เนื้อด้าน (matte) + grain เล็กน้อย
    rng = np.random.default_rng(7)
    rgb += rng.normal(0, 2.2, rgb.shape)
    rgb = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    return Image.composite(rgb, canvas, alpha)

def label(draw, xy, text, size, fill, font=F6, anchor='la'):
    f = ImageFont.truetype(font, size, layout_engine=ImageFont.Layout.RAQM)
    draw.text(xy, text, font=f, fill=fill, anchor=anchor)

NAMES = {'A': 'แบบ A · ทองบนดำ — โลโก้ + เกล็ดหิมะ + Merry Christmas',
         'B': 'แบบ B · ขาวบนแดง — เกล็ดหิมะใหญ่ + Snowflake Tree DIY',
         'C': 'แบบ C · ตราประทับครีมคราฟต์ — HANDMADE IN BANGKOK'}
crops = {}
for k in 'ABC':
    im = base.copy()
    im = place(im, f'{TMP}/{k}_lid_60mm.png', LID)
    im = place(im, f'{TMP}/{k}_bag_30mm.png', BAG)
    crop = im.crop((0, 380, 1666, 1960))
    d = ImageDraw.Draw(crop)
    d.rectangle((0, 0, crop.width, 96), fill=(20, 20, 20))
    label(d, (34, 48), NAMES[k], 40, (240, 232, 215), anchor='lm')
    label(d, (crop.width - 34, 48), 'ม็อกอัป · ฝา Ø6 ซม. + ถุง Ø3 ซม.', 30, (180, 170, 150), font=F5, anchor='rm')
    crop.save(f'{OUT}/mockup/mockup_{k}_snowtree_lid.png', optimize=True)
    crops[k] = crop

# compare.png — 3 แบบข้างกัน
tw = 760; th = int(crops['A'].height * tw / crops['A'].width)
pad = 30; top = 150; bottom = 470
C = Image.new('RGB', (pad + 3 * (tw + pad), top + th + bottom), (246, 241, 235))
d = ImageDraw.Draw(C)
label(d, (pad, 62), 'สติกเกอร์ฝากล่อง · ต้นคริสต์มาสเกล็ดหิมะ DIY มีไฟ LED (฿499) — เลือก 1 แบบ', 46, (74, 44, 32), anchor='lm')
label(d, (pad, 116), 'ดวงฝา Ø 6 ซม. + ดวงปิดถุงขุ่น Ø 3 ซม. · ม็อกอัปบนกล่องดำด้านจริง · ด้านล่างคือขนาดจริงเทียบกัน', 28, (130, 100, 80), font=F5, anchor='lm')
for i, k in enumerate('ABC'):
    x = pad + i * (tw + pad)
    C.paste(crops[k].resize((tw, th), Image.LANCZOS), (x, top))
    # ตัวสติกเกอร์แบน ๆ ใต้ม็อกอัป
    big = Image.open(f'{TMP}/{k}_lid_60mm.png').convert('RGBA'); sm = Image.open(f'{TMP}/{k}_bag_30mm.png').convert('RGBA')
    bs = 330; ss = int(bs * 34 / 64)
    def cut(img, size, cut_frac):
        img = img.resize((size, size), Image.LANCZOS); m = Image.new('L', (size, size), 0)
        r = size * cut_frac / 2; ImageDraw.Draw(m).ellipse((size/2-r, size/2-r, size/2+r, size/2+r), fill=255)
        img.putalpha(m); return img
    b = cut(big, bs, 60/64); s = cut(sm, ss, 30/34)
    y0 = top + th + 40
    C.paste(b, (x + 40, y0), b); C.paste(s, (x + 40 + bs + 60, y0 + bs - ss), s)
    label(d, (x + 40 + bs // 2, y0 + bs + 40), 'Ø 6 ซม.', 28, (110, 80, 60), font=F5, anchor='mm')
    label(d, (x + 40 + bs + 60 + ss // 2, y0 + bs + 40), 'Ø 3 ซม.', 28, (110, 80, 60), font=F5, anchor='mm')
    label(d, (x + tw - 20, y0 + 10), k, 120, (74, 44, 32), anchor='ra')
C.save(f'{OUT}/mockup/compare.png', optimize=True)
print('ok', C.size)
