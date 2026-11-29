"""การ์ดวิธีประกอบ A6 สองหน้า (พิมพ์ใส่กล่อง) — ภาพประกอบเส้นเรียบง่าย
รอบ 2: แบบ V3 ทุกข้อต่อเป็นเกลียว M8 ขันต่อกันทีละชั้น ไม่ต้องใช้กาว · ต้นสูง ~21 ซม.
ดาวยอดมีก้านเกลียว (ขันโดยจับก้าน) · ไฟ = ไฟเส้นลวดเงินเม็ดเล็ก + กล่องถ่าน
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
WIRE = (112, 116, 126)
BAG = (226, 230, 236)
U_W, U_H = 1050, 1480           # หน่วยออกแบบ = 0.1 มม. (A6 105×148 มม.)
SC = 1240 / U_W                  # 300 dpi


# ---------- ชิ้นส่วนภาพเส้น ----------
def threads(c, x0, y0, x1, y1, w=2):
    """ส่วนเกลียว: สี่เหลี่ยม + ขีดเฉียง"""
    c.rrect((x0, y0, x1, y1), 2, fill=WHITE, outline=INK, width=w)
    n = max(2, int((y1 - y0) / 7))
    for k in range(1, n):
        yy = y0 + (y1 - y0) * k / n
        c.line([(x0 + 1, yy + 2.5), (x1 - 1, yy - 2.5)], fill=INK, width=max(1, w - 1))


def layer_w(h, i, n):
    return h * (0.62 - 0.5 * i / (n - 1))


def tree_side(c, cx, by, h, n=15, col=GREEN, star=True, layers=None):
    """ภาพด้านข้างต้นไม้: ฐานดาว + ชั้นเกล็ดหิมะขันต่อกันเป็นข้อ ๆ"""
    bw = h * 0.36
    c.polygon([(cx - bw / 2, by), (cx + bw / 2, by), (cx + bw * 0.12, by - h * 0.08), (cx - bw * 0.12, by - h * 0.08)],
              fill=col + (60,), outline=INK, width=4)
    top = by - h * 0.08
    step = (h * 0.78) / n
    hub = max(5, h * 0.026)
    m = n if layers is None else layers
    # ข้อต่อตรงกลาง (หัวเกลียวของแต่ละชั้นต่อกัน)
    for i in range(m):
        y = top - i * step
        c.rrect((cx - hub, y - step, cx + hub, y), 1, fill=WHITE, outline=INK, width=2)
    for i in range(m):
        y = top - i * step - step * 0.5
        w = layer_w(h, i, n)
        off = (w * 0.06) * math.sin(i * 1.1)
        c.line([(cx - w / 2 + off, y), (cx + w / 2 + off, y)], fill=col + (255,), width=7)
    sy = top - m * step
    if star and m == n:
        c.rrect((cx - hub * 0.6, sy - h * 0.035, cx + hub * 0.6, sy), 1, fill=GOLD + (255,), outline=INK, width=2)
        c.polygon(star_pts(cx, sy - h * 0.035 - h * 0.05, h * 0.06, h * 0.027, n=6), fill=GOLD + (255,), outline=INK, width=3)
    return top, step


def wire_lights(c, cx, by, h, n=15, turns=4.5, dot=4.2, wire=WIRE, colors=(GOLD,), glow=False, start=0.03):
    """ไฟเส้นลวดเม็ดเล็ก พันวนรอบต้นจากล่างขึ้นบน (ส่วนหลังจาง ส่วนหน้าเข้ม)"""
    top = by - h * 0.08
    pts = []
    N = 260
    for k in range(N + 1):
        t = start + (0.97 - start) * k / N
        y = top - t * h * 0.78
        w = h * (0.62 - 0.5 * t) * 0.5 * 0.92
        ph = 2 * math.pi * turns * t
        pts.append((cx + w * math.sin(ph), y + w * 0.10 * math.cos(ph), math.cos(ph)))
    for k in range(N):
        x0, y0, z0 = pts[k]; x1, y1, z1 = pts[k + 1]
        a = 255 if z0 > 0 else 110
        c.line([(x0, y0), (x1, y1)], fill=wire + (a,), width=3)
    for j, k in enumerate(range(4, N, 9)):
        x, y, z = pts[k]
        col = colors[j % len(colors)]
        if glow:
            c.ellipse((x - dot * 3.2, y - dot * 3.2, x + dot * 3.2, y + dot * 3.2), fill=col + (70,))
        c.ellipse((x - dot, y - dot, x + dot, y + dot), fill=col + (255 if z > 0 else 150,))
    return pts[0][:2]


def flake(c, cx, cy, r, col=RED, w=6, rot=-90):
    for seg in snowflake_pts(cx, cy, r, rot=rot):
        c.line(seg, fill=col + (255,), width=w)
    c.ellipse((cx - r * 0.13, cy - r * 0.13, cx + r * 0.13, cy + r * 0.13), fill=WHITE, outline=INK, width=3)


def star_base_top(c, cx, cy, r):
    c.polygon(star_pts(cx, cy, r, r * 0.55, n=6), fill=RED + (70,), outline=INK, width=4)


def battery(c, x, y, w=90, h=60):
    c.rrect((x, y, x + w, y + h), 8, fill=WHITE, outline=INK, width=4)
    c.rrect((x + w * 0.62, y + h * 0.3, x + w * 0.85, y + h * 0.7), 4, outline=INK, width=3)


def star_stem(c, cx, cy, r, stem=None):
    """ดาวยอดมีก้านเกลียวด้านล่าง (cy = กลางดาว) คืนพิกัดก้าน"""
    stem = stem or r * 1.3
    sw = r * 0.32
    s0 = cy + r * 0.45
    threads(c, cx - sw, s0, cx + sw, s0 + stem)
    c.polygon(star_pts(cx, cy, r, r * 0.45, n=6), fill=GOLD + (255,), outline=INK, width=3)
    return (cx - sw, s0, cx + sw, s0 + stem)


def arrow(c, p0, p1, col=INK, w=5, head=26):
    c.line([p0, p1], fill=col, width=w)
    a = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    for s in (-1, 1):
        b = a + math.pi + s * 0.5
        c.line([p1, (p1[0] + head * math.cos(b), p1[1] + head * math.sin(b))], fill=col, width=w)


def curved_arrow(c, cx, cy, r, a0, a1, col=INK, w=5, ry=None, head=22):
    """ลูกศรโค้ง (มุมเพิ่มขึ้น = ตามเข็มนาฬิกาบนจอ) ry = ทำเป็นวงรีได้"""
    ry = ry or r
    stp = 4 if a1 >= a0 else -4
    pts = [(cx + r * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))) for a in range(a0, a1 + stp, stp)]
    c.line(pts, fill=col, width=w)
    arrow(c, pts[-3], pts[-1], col, w, head)


def cross(c, x, y, r, col=RED, w=5):
    c.line([(x - r, y - r), (x + r, y + r)], fill=col + (255,), width=w)
    c.line([(x - r, y + r), (x + r, y - r)], fill=col + (255,), width=w)


def coil(c, cx, cy, r, turns=3):
    """ไฟเส้นลวดม้วน (ในถุงอุปกรณ์)"""
    for k in range(turns):
        rr = r * (1 - k * 0.18)
        c.ellipse((cx - rr + k * 3, cy - rr * 0.8, cx + rr + k * 3, cy + rr * 0.8), outline=WIRE + (255,), width=2)
    for a in range(0, 360, 40):
        x = cx + r * math.cos(math.radians(a)); y = cy + r * 0.8 * math.sin(math.radians(a))
        c.ellipse((x - 3, y - 3, x + 3, y + 3), fill=GOLD + (255,))


def bag(c, b, frosted=True):
    x0, y0, x1, y1 = b
    c.rrect(b, 10, fill=(BAG + (255,)) if frosted else (255, 255, 255, 150), outline=INK, width=3)
    c.line([(x0 + 8, y0 + 16), (x1 - 8, y0 + 16)], fill=SOFT, width=3)   # แนวซิป


def logo_dark(c, x, y, size):
    c.text((x, y), "Fixtory", size, 700, fill=INK)
    c.text((x, y + size * 0.92), "Studio", size * 0.85, 400, fill=INK)


def header(c, title, sub):
    c.rrect((0, 0, U_W, 210), 0, fill=GREEN + (255,))
    for (x, y, r) in ((960, 60, 46), (880, 160, 26), (1010, 175, 18)):
        draw_snowflake(c, x, y, r, fill=(255, 255, 255, 70), width=4)
    c.text((60, 46), title, 64, 800)
    c.text((62, 138), sub, c.fit(sub, 30, 500, 780), 500, fill=(230, 245, 236))


def footer_credit(c, y):
    c.text((U_W / 2, y), CREDIT, 24, 600, fill=INK, anchor="ma")


# ---------- หน้า 1 ----------
STEPS = [
    ("ตรวจของในกล่อง", "ถุงชิ้นส่วน: เกล็ดหิมะ 15 ชั้น + ฐานดาว\nถุงอุปกรณ์: ไฟเส้น + กล่องถ่าน + ดาวยอด"),
    ("ขันชั้นแรกเข้าฐาน", "ขันเกล็ดหิมะชั้นใหญ่สุดเข้ากับฐานดาว\nหมุนตามเข็มนาฬิกาจนแน่นพอดี"),
    ("ขันทีละชั้น ใหญ่ → เล็ก", "เรียงขนาดก่อนขัน แล้วขันทีละชั้น\nจากใหญ่ไปเล็ก จนครบ 15 ชั้น"),
    ("ขันดาวยอด", "ตอนขันให้จับที่ก้านด้านล่าง\nอย่าจับที่ตัวดาว"),
    ("พันไฟเส้น", "พันไฟเส้นรอบต้นจากล่างขึ้นบน\nวางกล่องถ่านไว้ข้างฐาน"),
    ("เปิดไฟ!", "เปิดสวิตช์ที่กล่องถ่าน ปิดไฟห้อง\nถ่ายรูปเก็บความทรงจำได้เลย"),
]


def page1():
    c = Canvas(U_W, U_H, SC, bg=PAPER)
    header(c, "วิธีประกอบ", "ต้นคริสต์มาสเกล็ดหิมะ · ขันเกลียว ไม่ต้องใช้กาว · สูง ~21 ซม.")
    gx0, gy0, gap = 46, 240, 22
    cw = (U_W - 2 * gx0 - gap) / 2
    ch = (U_H - gy0 - 110 - 2 * gap) / 3
    for i, (t, d) in enumerate(STEPS):
        x = gx0 + (i % 2) * (cw + gap); y = gy0 + (i // 2) * (ch + gap)
        c.rrect((x, y, x + cw, y + ch), 22, fill=PANEL, outline=(0, 0, 0, 30), width=2)
        c.ellipse((x + 16, y + 16, x + 76, y + 76), fill=RED + (255,))
        c.text((x + 46, y + 46), str(i + 1), 36, 800, anchor="mm")
        c.text((x + 90, y + 46), t, c.fit(t, 32, 700, cw - 104), 700, fill=INK, anchor="lm")
        ix0, iy0, ix1, iy1 = x + 20, y + 90, x + cw - 20, y + ch - 110
        icx, icy = (ix0 + ix1) / 2, (iy0 + iy1) / 2
        ih = iy1 - iy0
        if i == 0:
            # ถุงชิ้นส่วน (ขุ่น)
            bag(c, (ix0 + 6, iy0 + 2, ix0 + 196, iy1 - 2), frosted=True)
            flake(c, ix0 + 70, iy0 + 78, 44, w=5)
            flake(c, ix0 + 140, iy0 + 62, 28, w=4)
            flake(c, ix0 + 150, iy0 + 118, 18, w=3)
            c.polygon(star_pts(ix0 + 60, iy1 - 30, 22, 12, n=6), fill=RED + (90,), outline=INK, width=2)
            # ถุงอุปกรณ์ (ใส)
            bx0 = ix1 - 196
            bag(c, (bx0, iy0 + 2, ix1 - 6, iy1 - 2), frosted=False)
            coil(c, bx0 + 52, iy0 + 62, 30)
            battery(c, bx0 + 100, iy0 + 40, 70, 46)
            star_stem(c, bx0 + 60, iy1 - 52, 16, stem=18)
            c.line([(bx0 + 82, iy0 + 72), (bx0 + 100, iy0 + 64)], fill=WIRE + (255,), width=2)
        elif i == 1:
            # มุมบน: ฐานดาว + เกล็ดหิมะ หมุนตามเข็มนาฬิกา
            tx, ty = ix0 + 110, icy + 4
            star_base_top(c, tx, ty, ih * 0.44)
            flake(c, tx, ty, ih * 0.36, w=5)
            curved_arrow(c, tx, ty, ih * 0.5, -150, -40, col=GREEN, w=6)
            # มุมข้าง: ฐาน + เกลียว + ชั้นแรก
            sx, sb = ix1 - 110, iy1 - 4
            c.polygon([(sx - 70, sb), (sx + 70, sb), (sx + 22, sb - 26), (sx - 22, sb - 26)], fill=RED + (60,), outline=INK, width=4)
            threads(c, sx - 10, sb - 58, sx + 10, sb - 26)
            c.line([(sx - 90, iy0 + 28), (sx + 90, iy0 + 28)], fill=RED + (255,), width=8)
            c.rrect((sx - 13, iy0 + 18, sx + 13, iy0 + 40), 2, fill=WHITE, outline=INK, width=2)
            curved_arrow(c, sx, iy0 + 30, 40, 200, 340, col=GREEN, w=5, ry=13, head=16)
            arrow(c, (sx + 58, iy0 + 50), (sx + 58, sb - 50), col=INK, w=4, head=16)
        elif i == 2:
            # เรียงขนาด ใหญ่ → เล็ก
            for k, (rr, dx) in enumerate(((0.3, 0), (0.22, 82), (0.15, 146), (0.1, 190))):
                flake(c, ix0 + 50 + dx, icy - 10, ih * rr, w=4)
            c.text((ix0 + 120, iy1 - 4), "ใหญ่ → เล็ก", 22, 700, fill=GREEN, anchor="md")
            # ขันต่อทีละชั้น
            th = ih * 1.02
            tcx = ix1 - 80
            top, step = tree_side(c, tcx, iy1, th, layers=9, star=False)
            ny = top - 9 * step - 22
            nw = layer_w(th, 9, 15)
            c.line([(tcx - nw / 2, ny), (tcx + nw / 2, ny)], fill=GREEN + (255,), width=7)
            c.rrect((tcx - 7, ny - 8, tcx + 7, ny + 8), 2, fill=WHITE, outline=INK, width=2)
            curved_arrow(c, tcx, ny, nw / 2 + 14, 200, 340, col=RED, w=5, ry=11, head=15)
        elif i == 3:
            th = ih * 1.02
            tcx = icx - 60
            top, step = tree_side(c, tcx, iy1, th, star=False)
            # ดาวยอดมีก้าน
            scx, scy = icx + 90, iy0 + 30
            s = star_stem(c, scx, scy, 24, stem=34)
            # จับที่ก้าน ✓ / อย่าจับตัวดาว ✗
            c.ellipse((s[0] - 14, s[1] + 2, s[2] + 14, s[3] + 6), outline=GREEN + (255,), width=4)
            c.text((s[2] + 22, (s[1] + s[3]) / 2 + 4), "จับก้าน", 20, 700, fill=GREEN, anchor="lm")
            cross(c, scx + 40, scy - 16, 9)
            c.text((scx + 56, scy - 16), "ไม่จับดาว", 17, 700, fill=RED, anchor="lm")
            arrow(c, (scx - 30, s[3] + 4), (tcx + 14, top - 15 * step - 6), col=INK, w=4, head=16)
        elif i == 4:
            th = ih * 1.02
            tcx = icx - 50
            tree_side(c, tcx, iy1, th, col=(GREEN))
            x0w, y0w = wire_lights(c, tcx, iy1, th)
            bx, by_ = tcx + 92, iy1 - 44
            battery(c, bx, by_, 70, 42)
            c.line([(bx, by_ + 22), (tcx + 50, by_ + 22), (x0w, y0w)], fill=WIRE + (255,), width=2)
            arrow(c, (ix1 - 30, iy1 - 30), (ix1 - 30, iy0 + 20), col=GREEN, w=4, head=16)
            c.text((ix1 - 44, iy0 + 22), "ล่าง → บน", 18, 700, fill=GREEN, anchor="ra")
        elif i == 5:
            c.rrect((ix0, iy0, ix1, iy1), 14, fill=(30, 34, 46, 255))
            th = ih * 0.92
            tcx = icx - 60
            tree_side(c, tcx, iy1 - 6, th, col=(60, 170, 100))
            x0w, y0w = wire_lights(c, tcx, iy1 - 6, th, wire=(200, 204, 212), glow=True,
                                   colors=(GOLD, (255, 255, 240)))
            bx, by_ = tcx + 100, iy1 - 54
            battery(c, bx, by_, 70, 42)
            c.line([(bx, by_ + 21), (x0w, y0w)], fill=(200, 204, 212, 255), width=2)
            c.text((bx + 35, by_ - 18), "ON", 22, 800, fill=GOLD, anchor="mm")
        c.text((x + 24, y + ch - 96), d, c.fit(max(d.split("\n"), key=len), 23, 400, cw - 44), 400, fill=INK, spacing=0.2)
    c.text((U_W / 2, U_H - 76), "พลิกด้านหลัง: วิธีถอดเก็บ + คลิปวิธีประกอบ", 24, 600, fill=SOFT, anchor="ma")
    return c


# ---------- หน้า 2 ----------
def page2():
    c = Canvas(U_W, U_H, SC, bg=PAPER)
    header(c, "ถอดเก็บง่าย", "หมดเทศกาลถอดเก็บแบนราบ ใช้ใหม่ได้ทุกปี")
    steps = [
        ("ปิดสวิตช์ แล้วคลายไฟเส้นออกจากต้น", "off"),
        ("คลายดาวยอดออก (จับที่ก้าน อย่าจับตัวดาว)", "star"),
        ("คลายเกลียวทีละชั้น จากบนลงล่าง", "unscrew"),
        ("วางชิ้นส่วนแบนราบ เก็บลงกล่องพร้อมไฟ", "flat"),
    ]
    y, rh = 236, 148
    for i, (t, k) in enumerate(steps):
        c.rrect((46, y, U_W - 46, y + rh), 22, fill=PANEL, outline=(0, 0, 0, 30), width=2)
        my = y + rh / 2
        c.ellipse((66, my - 30, 126, my + 30), fill=GREEN + (255,))
        c.text((96, my), str(i + 1), 34, 800, anchor="mm")
        ix = 150
        if k == "off":
            battery(c, ix, my - 34, 76, 50)
            c.text((ix + 38, my + 38), "OFF", 20, 800, fill=SOFT, anchor="mm")
            c.line([(ix + 76, my - 9), (ix + 94, my - 9)], fill=WIRE + (255,), width=2)
            coil(c, ix + 112, my - 9, 16, turns=2)
        elif k == "star":
            s = star_stem(c, ix + 66, my - 30, 28, stem=34)
            c.ellipse((s[0] - 12, s[1] + 2, s[2] + 12, s[3] + 6), outline=GREEN + (255,), width=4)
            arrow(c, (ix + 128, my + 36), (ix + 128, my - 40), col=GREEN, w=4, head=14)
        elif k == "unscrew":
            c.line([(ix + 10, my + 30), (ix + 120, my + 30)], fill=RED + (255,), width=7)
            c.line([(ix + 25, my - 8), (ix + 105, my - 8)], fill=RED + (255,), width=7)
            c.rrect((ix + 58, my - 16, ix + 72, my + 38), 2, fill=WHITE, outline=INK, width=2)
            curved_arrow(c, ix + 65, my - 8, 52, 340, 200, col=GREEN, w=4, ry=12, head=14)
            arrow(c, (ix + 135, my + 20), (ix + 135, my - 44), col=GREEN, w=4, head=14)
        else:
            for j in range(4):
                c.rrect((ix + j * 4, my + 30 - j * 18, ix + 130 - j * 4, my + 40 - j * 18), 5, fill=RED + (200,), outline=INK, width=2)
        c.text((310, my), t, c.fit(t, 27, 500, U_W - 310 - 70), 500, fill=INK, anchor="lm")
        y += rh + 14
    # คำแนะนำ (คงเดิม)
    tips = ("ข้อแนะนำ", "• มีชิ้นส่วนเล็ก ควรประกอบโดยมีผู้ใหญ่ดูแลเด็กเล็ก\n• ปิดสวิตช์ไฟเมื่อไม่ใช้งาน · วางให้ห่างจากความร้อน\n• เก็บนานควรถอดถ่านออกจากกล่องถ่าน")
    c.text((60, y + 4), tips[0], 28, 700, fill=RED)
    c.text((60, y + 48), tips[1], 22, 400, fill=INK, spacing=0.3)
    # QR คลิป + ช่องทาง (คงเดิม)
    qy = y + 176
    c.rrect((46, qy, U_W - 46, qy + 300), 24, fill=(30, 32, 37, 255))
    c.paste_qr(URL_ORDER, (76, qy + 26, 324, qy + 274), pad=14)
    c.text((360, qy + 34), "ดูคลิปวิธีประกอบ", 38, 800, fill=GOLD)
    c.text((360, qy + 94), "ส่องกล้องมือถือที่ QR นี้", 23, 400, fill=MUTED)
    c.logo(360, qy + 150, 40, tag=False)
    c.text((550, qy + 156), SHOP_WEB, 26, 700)
    c.text((550, qy + 194), "โทร " + SHOP_TEL, 24, 500)
    c.text((550, qy + 230), "TikTok @fixtory.studio · Facebook Fixtory Studio", c.fit("TikTok @fixtory.studio · Facebook Fixtory Studio", 19, 400, U_W - 550 - 64), 400, fill=MUTED)
    footer_credit(c, qy + 322)
    c.text((U_W / 2, qy + 362), "ขอบคุณที่เลือก Fixtory Studio · สุขสันต์วันคริสต์มาส", 22, 500, fill=SOFT, anchor="ma")
    return c


os.makedirs(OUT, exist_ok=True)
paths = []
for n, c in enumerate((page1(), page2()), 1):
    p = os.path.join(OUT, f"_howto_{n}.png"); c.save(p); paths.append(p)
with open(os.path.join(OUT, "snowtree_howto_card.pdf"), "wb") as f:
    f.write(img2pdf.convert(paths, layout_fun=img2pdf.get_layout_fun((img2pdf.mm_to_pt(105), img2pdf.mm_to_pt(148)))))
for p in paths: os.remove(p)
print("ok")
