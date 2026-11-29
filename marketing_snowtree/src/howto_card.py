"""การ์ดวิธีประกอบ A6 สองหน้า (พิมพ์ใส่กล่อง) — ภาพประกอบเส้นเรียบง่าย
ใช้: python3 howto_card.py <โฟลเดอร์ output>
"""
import sys, os, math
import img2pdf
from common import *

OUT = sys.argv[1]
INK = (34, 36, 40)
PAPER = (255, 253, 248)
SOFT = (110, 112, 118)
PANEL = (244, 240, 232)
U_W, U_H = 1050, 1480           # หน่วยออกแบบ = 0.1 มม. (A6 105×148 มม.)
SC = 1240 / U_W                  # 300 dpi


def tree_side(c, cx, by, h, n=15, col=GREEN, star=True, lights=False, twist=True):
    """ภาพด้านข้างต้นไม้: ฐานดาว + ชั้นเกล็ดหิมะซ้อน (เส้นเรียบง่าย)"""
    # ฐานดาว (ด้านข้าง = ทรงปิรามิดเตี้ย)
    bw = h * 0.36
    c.polygon([(cx - bw / 2, by), (cx + bw / 2, by), (cx + bw * 0.12, by - h * 0.08), (cx - bw * 0.12, by - h * 0.08)],
              fill=col + (60,), outline=INK, width=4)
    top = by - h * 0.08
    step = (h * 0.78) / n
    for i in range(n):
        y = top - i * step - step * 0.5
        w = h * (0.62 - 0.5 * i / (n - 1))
        off = (w * 0.06) * math.sin(i * 1.1) if twist else 0
        c.line([(cx - w / 2 + off, y), (cx + w / 2 + off, y)], fill=col + (255,), width=7)
    c.line([(cx, top), (cx, top - n * step)], fill=INK, width=4)
    if star:
        sy = top - n * step - h * 0.07
        c.polygon(star_pts(cx, sy, h * 0.065, h * 0.028, n=5), fill=GOLD + (255,), outline=INK, width=3)
    if lights:
        for i in range(0, n, 2):
            y = top - i * step - step * 0.2
            w = h * (0.62 - 0.5 * i / (n - 1))
            x = cx + (w / 2 - 8) * (1 if i % 4 == 0 else -1)
            c.ellipse((x - 9, y - 9, x + 9, y + 9), fill=GOLD + (255,), outline=INK, width=2)


def flake(c, cx, cy, r, col=RED, w=6, rot=-90):
    for seg in snowflake_pts(cx, cy, r, rot=rot):
        c.line(seg, fill=col + (255,), width=w)
    c.ellipse((cx - r * 0.12, cy - r * 0.12, cx + r * 0.12, cy + r * 0.12), fill=PAPER, outline=INK, width=3)


def star_base_top(c, cx, cy, r):
    c.polygon(star_pts(cx, cy, r, r * 0.55, n=6), fill=RED + (70,), outline=INK, width=4)
    c.ellipse((cx - r * 0.12, cy - r * 0.12, cx + r * 0.12, cy + r * 0.12), fill=PAPER, outline=INK, width=3)


def battery(c, x, y, w=90, h=60):
    c.rrect((x, y, x + w, y + h), 8, fill=WHITE, outline=INK, width=4)
    c.rrect((x + w * 0.62, y + h * 0.3, x + w * 0.85, y + h * 0.7), 4, outline=INK, width=3)


def arrow(c, p0, p1, col=INK, w=5):
    c.line([p0, p1], fill=col, width=w)
    a = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    for s in (-1, 1):
        b = a + math.pi + s * 0.5
        c.line([p1, (p1[0] + 26 * math.cos(b), p1[1] + 26 * math.sin(b))], fill=col, width=w)


def curved_arrow(c, cx, cy, r, a0, a1, col=INK, w=5):
    pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(a0, a1 + 1, 4)]
    c.line(pts, fill=col, width=w)
    arrow(c, pts[-3], pts[-1], col, w)


def logo_dark(c, x, y, size):
    c.text((x, y), "Fixtory", size, 700, fill=INK)
    c.text((x, y + size * 0.92), "Studio", size * 0.85, 400, fill=INK)


def header(c, title, sub):
    c.rrect((0, 0, U_W, 210), 0, fill=GREEN + (255,))
    for (x, y, r) in ((960, 60, 46), (880, 160, 26), (1010, 175, 18)):
        draw_snowflake(c, x, y, r, fill=(255, 255, 255, 70), width=4)
    c.text((60, 46), title, 64, 800)
    c.text((62, 138), sub, 30, 500, fill=(230, 245, 236))


def footer_credit(c, y):
    c.text((U_W / 2, y), CREDIT, 24, 600, fill=INK, anchor="ma")


def page1():
    c = Canvas(U_W, U_H, SC, bg=PAPER)
    header(c, "วิธีประกอบ", "ต้นคริสต์มาสเกล็ดหิมะ · มีไฟ LED")
    steps = [
        ("ตรวจของในกล่อง", "เกล็ดหิมะ 15 ชั้น · ฐานรูปดาว · ดาวยอด\nไฟ LED + กล่องถ่าน + ถ่าน"),
        ("วางฐานดาว", "เสียบเกล็ดหิมะชิ้นใหญ่สุด\nลงรูกลางฐานให้แน่น"),
        ("ซ้อนจากใหญ่ไปเล็ก", "เรียงขนาดก่อน แล้วซ้อนทีละชั้นจนครบ 15 ชั้น\nหมุนเหลื่อมทีละนิด ให้กิ่งวนเป็นเกลียว"),
        ("ใส่ดาวยอด", "เสียบดาวประดับบนชั้นเล็กสุด"),
        ("พันไฟ LED", "พันสายไฟวนรอบต้นจากยอดลงล่าง\nวางกล่องถ่านไว้หลังฐาน"),
        ("เปิดไฟ!", "ปิดไฟห้อง เปิดสวิตช์กล่องถ่าน\nถ่ายรูปเก็บความทรงจำได้เลย"),
    ]
    gx0, gy0, gap = 46, 240, 22
    cw = (U_W - 2 * gx0 - gap) / 2
    ch = (U_H - gy0 - 110 - 2 * gap) / 3
    for i, (t, d) in enumerate(steps):
        x = gx0 + (i % 2) * (cw + gap); y = gy0 + (i // 2) * (ch + gap)
        c.rrect((x, y, x + cw, y + ch), 22, fill=PANEL, outline=(0, 0, 0, 30), width=2)
        c.ellipse((x + 16, y + 16, x + 76, y + 76), fill=RED + (255,))
        c.text((x + 46, y + 46), str(i + 1), 36, 800, anchor="mm")
        c.text((x + 90, y + 46), t, c.fit(t, 32, 700, cw - 104), 700, fill=INK, anchor="lm")
        # พื้นที่ภาพ
        ix0, iy0, ix1, iy1 = x + 20, y + 92, x + cw - 20, y + ch - 112
        icx, icy = (ix0 + ix1) / 2, (iy0 + iy1) / 2
        ih = iy1 - iy0
        if i == 0:
            flake(c, icx - 110, icy - 10, ih * 0.36)
            flake(c, icx + 10, icy - 30, ih * 0.24)
            flake(c, icx + 80, icy + 30, ih * 0.15)
            c.polygon(star_pts(icx + 145, icy - 50, 26, 11, n=5), fill=GOLD + (255,), outline=INK, width=3)
            battery(c, icx + 110, icy + 8, 70, 44)
        elif i == 1:
            star_base_top(c, icx - 70, icy + 20, ih * 0.32)
            arrow(c, (icx + 40, icy - 30), (icx - 40, icy + 5))
            flake(c, icx + 110, icy - 40, ih * 0.3)
        elif i == 2:
            for k, rr in enumerate((0.46, 0.36, 0.26)):
                flake(c, icx - 30, icy, ih * rr, col=(RED if k == 0 else (230, 90, 100) if k == 1 else (245, 150, 155)), rot=-90 + k * 14, w=5)
            curved_arrow(c, icx - 30, icy, ih * 0.56, -70, 10, col=GREEN, w=6)
            c.text((ix1 - 10, iy1 - 10), "ใหญ่ → เล็ก", 22, 700, fill=GREEN, anchor="rd")
        elif i == 3:
            tree_side(c, icx, iy1, ih * 0.98, star=False)
            sy = iy0 + 6
            c.polygon(star_pts(icx + 70, sy + 8, 30, 13, n=5), fill=GOLD + (255,), outline=INK, width=3)
            arrow(c, (icx + 52, sy + 30), (icx + 10, sy + 50))
        elif i == 4:
            tree_side(c, icx - 20, iy1, ih * 0.98, lights=True)
            battery(c, icx + 90, iy1 - 52, 74, 46)
            c.line([(icx + 90, iy1 - 30), (icx + 40, iy1 - 30), (icx + 20, iy1 - 40)], fill=INK, width=3)
        elif i == 5:
            c.rrect((ix0, iy0, ix1, iy1), 14, fill=(30, 34, 46, 255))
            tree_side(c, icx - 40, iy1 - 8, ih * 0.9, lights=True, col=(60, 170, 100))
            battery(c, icx + 80, iy1 - 60, 74, 46)
            c.text((icx + 117, iy1 - 82), "ON", 22, 800, fill=GOLD, anchor="mm")
        # คำอธิบาย
        c.text((x + 24, y + ch - 98), d, c.fit(max(d.split("\n"), key=len), 23, 400, cw - 44), 400, fill=INK, spacing=0.2)
    c.text((U_W / 2, U_H - 76), "พลิกด้านหลัง: วิธีถอดเก็บ + คลิปวิธีประกอบ", 24, 600, fill=SOFT, anchor="ma")
    return c


def page2():
    c = Canvas(U_W, U_H, SC, bg=PAPER)
    header(c, "ถอดเก็บง่าย", "หมดเทศกาลถอดเก็บแบนราบ ใช้ใหม่ได้ทุกปี")
    steps = [
        ("ปิดสวิตช์ แล้วคลายสายไฟ LED ออกจากต้น", "off"),
        ("ถอดดาวยอด แล้วถอดเกล็ดหิมะทีละชั้นจากบนลงล่าง", "unstack"),
        ("วางชิ้นส่วนแบนราบซ้อนกัน เก็บลงกล่องพร้อมไฟ", "flat"),
    ]
    y = 250
    for i, (t, k) in enumerate(steps):
        c.rrect((46, y, U_W - 46, y + 190), 22, fill=PANEL, outline=(0, 0, 0, 30), width=2)
        c.ellipse((66, y + 66, 126, y + 126), fill=GREEN + (255,))
        c.text((96, y + 96), str(i + 1), 34, 800, anchor="mm")
        ix = 150
        if k == "off":
            battery(c, ix + 10, y + 65, 90, 60)
            c.text((ix + 55, y + 150), "OFF", 20, 800, fill=SOFT, anchor="mm")
        elif k == "unstack":
            flake(c, ix + 60, y + 95, 62, w=5)
            arrow(c, (ix + 60, y + 60), (ix + 60, y + 8), col=GREEN)
        else:
            for j in range(4):
                c.rrect((ix - 6 + j * 4, y + 140 - j * 18, ix + 134 - j * 4, y + 152 - j * 18), 5, fill=RED + (200,), outline=INK, width=2)
        c.text((310, y + 95), t, c.fit(t, 27, 500, U_W - 310 - 70), 500, fill=INK, anchor="lm")
        y += 210
    # คำแนะนำ
    tips = ("ข้อแนะนำ", "• มีชิ้นส่วนเล็ก ควรประกอบโดยมีผู้ใหญ่ดูแลเด็กเล็ก\n• ปิดสวิตช์ไฟเมื่อไม่ใช้งาน · วางให้ห่างจากความร้อน\n• เก็บนานควรถอดถ่านออกจากกล่องถ่าน")
    c.text((60, y + 6), tips[0], 28, 700, fill=RED)
    c.text((60, y + 52), tips[1], 22, 400, fill=INK, spacing=0.3)
    # QR คลิป + ช่องทาง
    qy = y + 200
    c.rrect((46, qy, U_W - 46, qy + 330), 24, fill=(30, 32, 37, 255))
    c.paste_qr(URL_ORDER, (76, qy + 30, 336, qy + 290), pad=14)
    c.text((370, qy + 40), "ดูคลิปวิธีประกอบ", 38, 800, fill=GOLD)
    c.text((370, qy + 100), "สแกน QR นี้ด้วยกล้องมือถือ", 23, 400, fill=MUTED)
    c.logo(370, qy + 160, 40, tag=False)
    c.text((560, qy + 166), SHOP_WEB, 26, 700)
    c.text((560, qy + 204), "โทร " + SHOP_TEL, 24, 500)
    c.text((560, qy + 240), "TikTok @fixtory.studio · Facebook Fixtory Studio", 19, 400, fill=MUTED)
    footer_credit(c, qy + 360)
    c.text((U_W / 2, qy + 400), "ขอบคุณที่เลือก Fixtory Studio · สุขสันต์วันคริสต์มาส", 22, 500, fill=SOFT, anchor="ma")
    return c


os.makedirs(OUT, exist_ok=True)
paths = []
for n, c in enumerate((page1(), page2()), 1):
    p = os.path.join(OUT, f"_howto_{n}.png"); c.save(p); paths.append(p)
with open(os.path.join(OUT, "snowtree_howto_card.pdf"), "wb") as f:
    f.write(img2pdf.convert(paths, layout_fun=img2pdf.get_layout_fun((img2pdf.mm_to_pt(105), img2pdf.mm_to_pt(148)))))
for p in paths: os.remove(p)
print("ok")
