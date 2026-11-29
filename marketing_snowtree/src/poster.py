"""โปสเตอร์ขาย ต้นคริสต์มาสเกล็ดหิมะ (1080×1350 โซเชียล + A4 PDF)
ใช้: python3 poster.py <โฟลเดอร์รูปจริง ref_snowtree> <โฟลเดอร์ output>
รูปสินค้าทุกภาพเป็นรูปจริงจาก branch ref/snowtree-photos (ครอป/ย่อเท่านั้น)
"""
import sys, os, math
import img2pdf
from PIL import Image
from common import *

REF, OUT = sys.argv[1], sys.argv[2]
ref = {i: Image.open(os.path.join(REF, f"snowtree_ref_{i}.jpg")) for i in (1, 2, 3, 7, 8)}


def icon(c, kind, cx, cy, r, col):
    c.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (40,), outline=col + (255,), width=2)
    k = r * 0.5; lw = 3
    if kind == "gift":
        c.rrect((cx - k, cy - k * 0.35, cx + k, cy + k), 3, outline=WHITE, width=lw)
        c.rrect((cx - k * 1.12, cy - k * 0.75, cx + k * 1.12, cy - k * 0.35), 3, outline=WHITE, width=lw)
        c.line([(cx, cy - k * 0.75), (cx, cy + k)], width=lw)
        c.line([(cx, cy - k * 0.75), (cx - k * 0.6, cy - k * 1.25), (cx - k * 0.15, cy - k * 1.2), (cx, cy - k * 0.75)], width=lw)
        c.line([(cx, cy - k * 0.75), (cx + k * 0.6, cy - k * 1.25), (cx + k * 0.15, cy - k * 1.2), (cx, cy - k * 0.75)], width=lw)
    elif kind == "light":
        c.polygon(star_pts(cx, cy, k * 1.05, k * 0.45, n=5), outline=WHITE, width=lw)
        for a in (-150, -30, 30, 150):
            t = math.radians(a)
            c.line([(cx + k * 1.3 * math.cos(t), cy + k * 1.3 * math.sin(t)),
                    (cx + k * 1.6 * math.cos(t), cy + k * 1.6 * math.sin(t))], width=lw)
    elif kind == "box":
        c.rrect((cx - k * 1.1, cy - k * 0.7, cx + k * 1.1, cy + k * 0.9), 4, outline=WHITE, width=lw)
        c.line([(cx - k * 1.1, cy - k * 0.2), (cx + k * 1.1, cy - k * 0.2)], width=lw)
        # ถ่าน
        c.rrect((cx - k * 0.55, cy + k * 0.05, cx + k * 0.45, cy + k * 0.6), 2, outline=GOLD, width=lw)
        c.line([(cx + k * 0.45, cy + k * 0.22), (cx + k * 0.6, cy + k * 0.22), (cx + k * 0.6, cy + k * 0.43), (cx + k * 0.45, cy + k * 0.43)], fill=GOLD, width=lw)
    elif kind == "flat":
        for i, yy in enumerate((-0.6, 0.0, 0.6)):
            ww = 1.15 - i * 0.0
            c.line([(cx - k * ww, cy + k * yy), (cx + k * ww, cy + k * yy)], width=lw + 1)
        c.line([(cx + k * 0.0, cy - k * 1.25), (cx, cy - k * 0.85)], width=lw)


def render(H, s):
    c = Canvas(1080, H, s)
    c.gradient((36, 38, 44), (16, 17, 20))
    # เกล็ดหิมะตกแต่งพื้นหลัง (กราฟิก ไม่ใช่ภาพสินค้า)
    for (x, y, r, a) in ((980, 230, 70, 22), (1040, 60, 34, 16), (560, 120, 26, 14), (720, 40, 18, 12)):
        draw_snowflake(c, x, y, r, fill=(255, 255, 255, a), width=3)

    # หัว
    c.logo(44, 34, 40)
    pill = "สินค้าเฉพาะช่วงเทศกาล"
    pw = c.tlen(pill, 19, 600) + 40
    c.rrect((1040 - pw, 44, 1040, 86), 21, fill=GREEN + (255,))
    c.text((1040 - pw / 2, 65), pill, 19, 600, anchor="mm")

    c.text((40, 124), "ต้นคริสต์มาสเกล็ดหิมะ", 74, 800)
    x = 42
    t1 = "ประกอบเอง"
    w1 = c.tlen(t1, 38, 700) + 44
    c.rrect((x, 232, x + w1, 290), 29, fill=RED + (255,))
    c.text((x + w1 / 2, 261), t1, 38, 700, anchor="mm")
    c.text((x + w1 + 18, 261), "พร้อมไฟ LED", 38, 700, fill=GOLD, anchor="lm")
    c.text((44, 302), "DIY Snowflake Christmas Tree with LED Lights", 22, 400, fill=MUTED)
    # สเปกจริง (AU ยืนยันรอบ 2)
    cx_ = 42
    for chip, col in (("ไฟ 2 แบบ: ขาว / หลากสี", GOLD), ("สูง ~21 ซม. · ขันเกลียว ไม่ต้องใช้กาว", (150, 215, 175))):
        cw_ = c.tlen(chip, 21, 600) + 36
        c.rrect((cx_, 344, cx_ + cw_, 384), 20, fill=(255, 255, 255, 18), outline=col + (200,), width=1.5)
        c.text((cx_ + cw_ / 2, 364), chip, 21, 600, fill=col, anchor="mm")
        cx_ += cw_ + 12

    # ฮีโร่
    y0, y1 = 404, H - 462
    hh = y1 - y0
    c.photo(ref[1], (40, y0, 560, y1), r=22, focus=(0.5, 0.52), border=(255, 255, 255, 50))
    # ราคา
    bx, by, br = 150, y1 - 116, 100
    c.ellipse((bx - br - 6, by - br - 6, bx + br + 6, by + br + 6), fill=(255, 255, 255, 235))
    c.ellipse((bx - br, by - br, bx + br, by + br), fill=RED + (255,))
    c.text((bx, by - 12), "฿499", 62, 800, anchor="mm")
    c.text((bx, by + 38), "ราคาเดียวทุกช่องทาง", 14.5, 500, anchor="mm")

    # 3 สี
    rx0, rx1 = 580, 1040
    c.text((rx0, y0 - 4), "มี 3 สี", 28, 700)
    c.text((rx0 + c.tlen("มี 3 สี", 28, 700) + 12, y0 + 7), "แดง · เขียว · ขาว", 19, 400, fill=MUTED)
    ty0 = y0 + 46
    th = (hh - 46) * 0.55
    tw = (rx1 - rx0 - 24) / 3
    tiles = ((ref[2], (0.48, 0.42), "แดง", RED), (ref[3], (0.5, 0.45), "เขียว", GREEN), (ref[1], (0.78, 0.5), "ขาว", (236, 236, 236)))
    for i, (im, fo, name, col) in enumerate(tiles):
        tx = rx0 + i * (tw + 12)
        c.photo(im, (tx, ty0, tx + tw, ty0 + th), r=16, focus=fo, border=(255, 255, 255, 50))
        lw = c.tlen(name, 20, 700) + 46
        lx = tx + (tw - lw) / 2
        c.rrect((lx, ty0 + th - 46, lx + lw, ty0 + th - 12), 17, fill=(20, 20, 22, 215))
        c.ellipse((lx + 10, ty0 + th - 37, lx + 26, ty0 + th - 21), fill=col + (255,), outline=WHITE, width=1.5)
        c.text((lx + 32, ty0 + th - 29), name, 20, 700, anchor="lm")
    py0 = ty0 + th + 14
    # ในกล่อง: รูปแพ็กจริง ref_7 (กล่องดำมีฝา + กระดาษรังผึ้ง + ถุงเกล็ดหิมะ) · ref_8 (ถุงอุปกรณ์) ครอปอย่างเดียว
    hw = (rx1 - rx0 - 12) / 2
    c.photo(ref[7], (rx0, py0, rx0 + hw, y1), r=16, focus=(0.62, 0.47), border=(255, 255, 255, 50))
    c.photo(ref[8], (rx1 - hw, py0, rx1, y1), r=16, focus=(0.5, 0.33), border=(255, 255, 255, 50))
    for (bx_, cap, sz) in ((rx0, "ในกล่อง", 19), (rx1 - hw, "ถุงอุปกรณ์ + ไฟ", 15)):
        cw = c.tlen(cap, sz, 600) + 26
        c.rrect((bx_ + 10, py0 + 10, bx_ + 10 + cw, py0 + 16 + sz * 1.5), 16, fill=(20, 20, 22, 215))
        c.text((bx_ + 10 + cw / 2, py0 + 13 + sz * 0.75), cap, sz, 600 if sz < 19 else 700, anchor="mm")

    # จุดขาย 4 ข้อ
    pts = (
        ("gift", RED, "ของขวัญ DIY", "ประกอบเองสนุก ทำด้วยกันทั้งครอบครัว"),
        ("light", GOLD, "เปิดไฟสวย", "สว่างสวย ถ่ายรูปลงโซเชียลได้เลย"),
        ("box", GREEN, "ในกล่องครบ ถ่านพร้อม", "ชิ้นส่วนครบชุด · ไฟ LED · การ์ด To/From"),
        ("flat", (120, 190, 230), "ถอดเก็บแบน ใช้ได้ทุกปี", "หมดเทศกาลถอดเก็บ ไม่เปลืองที่"),
    )
    gy0 = y1 + 22
    ch = (H - 240 - gy0 - 12) / 2
    cw2 = (1000 - 14) / 2
    for i, (k, col, t, sub) in enumerate(pts):
        gx = 40 + (i % 2) * (cw2 + 14); gy = gy0 + (i // 2) * (ch + 12)
        c.rrect((gx, gy, gx + cw2, gy + ch), 18, fill=CARD, outline=(255, 255, 255, 40), width=1.5)
        icon(c, k, gx + 50, gy + ch / 2, 30, col)
        c.text((gx + 96, gy + ch / 2 - 4), t, 26, 700, anchor="ls")
        c.text((gx + 96, gy + ch / 2 + 6), sub, c.fit(sub, 17.5, 400, cw2 - 110), 400, fill=MUTED, anchor="lt")

    # ท้าย
    fy = H - 222
    c.line([(40, fy), (1040, fy)], fill=(255, 255, 255, 50), width=1.5)
    c.paste_qr(URL_ORDER, (40, fy + 18, 190, fy + 168), pad=9, label="สแกนสั่งซื้อ", label_size=18)
    c.paste_qr(URL_TIKTOK, (214, fy + 18, 330, fy + 134), pad=7, label="TikTok", label_size=16, sub="@fixtory.studio")
    c.paste_qr(URL_FB, (352, fy + 18, 468, fy + 134), pad=7, label="Facebook", label_size=16)
    c.line([(494, fy + 22), (494, H - 26)], fill=(255, 255, 255, 50), width=1.5)
    c.text((520, fy + 14), SHOP_WEB, 36, 700)
    c.text((520, fy + 66), "ติดต่อ / Contact", 15, 400, fill=MUTED)
    c.text((520, fy + 84), SHOP_TEL, 36, 700)
    c.text((520, fy + 140), CREDIT, 18, 600, fill=GOLD)
    c.text((520, fy + 168), "พิมพ์ จัดชุด และจำหน่ายโดย Fixtory Studio", 15, 400, fill=MUTED)
    return c


os.makedirs(OUT, exist_ok=True)
c = render(1350, 1.0)
c.save(os.path.join(OUT, "snowtree_poster_th.jpg"), quality=93, subsampling=0)

# A4 300dpi: 2480×3508 → สูง 1080*3508/2480 = 1527.7 หน่วย
s = 2480 / 1080
c = render(3508 / s, s)
jp = os.path.join(OUT, "_a4.jpg")
c.save(jp, quality=92, subsampling=0)
with open(os.path.join(OUT, "snowtree_poster_a4.pdf"), "wb") as f:
    f.write(img2pdf.convert(jp, layout_fun=img2pdf.get_layout_fun((img2pdf.mm_to_pt(210), img2pdf.mm_to_pt(297)))))
os.remove(jp)
print("ok")
