"""การ์ด/ป้ายห้อย To-From ขนาด 55×90 มม. — 3 แบบ (แดง / เขียว / ขาว) แบบละ 3 ใบ ต่อ A4 พร้อมเส้นตัด
ใช้: python3 tofrom_card.py <โฟลเดอร์ output>
"""
import sys, os
import img2pdf
from common import *

OUT = sys.argv[1]
INK = (34, 36, 40)
PAPER = (255, 253, 248)
SC = 2480 / 2100                     # หน่วย 0.1 มม. → 300 dpi
TW, TH = 550, 900                    # ป้าย 55×90 มม.
MX, MY = (2100 - 3 * TW) / 2, (2970 - 3 * TH) / 2

THEMES = [
    ("แดง", RED, (255, 255, 255, 90), INK),
    ("เขียว", GREEN, (255, 255, 255, 90), INK),
    ("ขาว", (250, 250, 250), None, INK),
]


def tag(c, x, y, theme):
    name, col, flake_col, ink = theme
    white = name == "ขาว"
    c.rrect((x, y, x + TW, y + TH), 0, fill=PAPER)
    # แถบหัว
    band = 300
    c.d.rectangle(c.box((x, y, x + TW, y + band)), fill=col)
    fc = (RED + (150,)) if white else flake_col
    for (fx, fy, r) in ((x + 80, y + 240, 42), (x + 470, y + 240, 42), (x + 275, y + 250, 28), (x + 470, y + 62, 26), (x + 80, y + 62, 26)):
        draw_snowflake(c, fx, fy, r, fill=(GREEN + (150,)) if (white and r < 30) else fc, width=5)
    tcol = RED if white else WHITE
    c.text((x + TW / 2, y + 150), "Merry Christmas", 48, 700, fill=tcol, anchor="mm")
    if white:
        c.line([(x + 40, y + band), (x + TW - 40, y + band)], fill=GREEN + (255,), width=4)
    # รูร้อยเชือก
    c.ellipse((x + TW / 2 - 26, y + 34, x + TW / 2 + 26, y + 86), fill=PAPER, outline=(ink + (140,)), width=3)
    # ช่องเขียน
    fy = y + band + 70
    for lab in ("To:", "From:"):
        c.text((x + 40, fy), lab, 36, 700, fill=ink, anchor="ls")
        lw = c.tlen(lab, 36, 700)
        c.line([(x + 50 + lw, fy + 4), (x + TW - 40, fy + 4)], fill=(ink + (120,)), width=2.5)
        fy += 100
    c.text((x + 40, fy - 10), "ข้อความ", 26, 600, fill=(col if not white else GREEN), anchor="ls")
    fy += 60
    for _ in range(3):
        c.line([(x + 40, fy), (x + TW - 40, fy)], fill=(ink + (90,)), width=2)
        fy += 78
    # โลโก้เล็ก
    c.text((x + TW / 2, y + TH - 46), "FIXTORY STUDIO", 20, 700, fill=(ink + (150,)), anchor="ms")
    c.text((x + TW / 2, y + TH - 20), SHOP_WEB, 15, 400, fill=(ink + (120,)), anchor="ms")


def crop_marks(c):
    L = 50
    xs = [MX + i * TW for i in range(4)]
    ys = [MY + j * TH for j in range(4)]
    g = (120, 120, 120, 255)
    for xx in xs:
        c.line([(xx, MY - L - 10), (xx, MY - 10)], fill=g, width=2)
        c.line([(xx, ys[-1] + 10), (xx, ys[-1] + L + 10)], fill=g, width=2)
    for yy in ys:
        c.line([(MX - L - 10, yy), (MX - 10, yy)], fill=g, width=2)
        c.line([(xs[-1] + 10, yy), (xs[-1] + L + 10, yy)], fill=g, width=2)
    # เส้นตัดจางระหว่างป้าย
    for xx in xs:
        c.line([(xx, MY), (xx, ys[-1])], fill=(0, 0, 0, 28), width=1.5)
    for yy in ys:
        c.line([(MX, yy), (xs[-1], yy)], fill=(0, 0, 0, 28), width=1.5)


c = Canvas(2100, 2970, SC, bg=WHITE)
for j, th in enumerate(THEMES):
    for i in range(3):
        tag(c, MX + i * TW, MY + j * TH, th)
crop_marks(c)
c.text((1050, 2970 - 22), "ป้ายห้อย To/From 55×90 มม. · ตัดตามเส้น เจาะรูร้อยริบบิ้น · Fixtory Studio", 22, 400, fill=(130, 130, 130), anchor="ms")
os.makedirs(OUT, exist_ok=True)
p = os.path.join(OUT, "_tofrom.png"); c.save(p)
with open(os.path.join(OUT, "snowtree_tofrom_card.pdf"), "wb") as f:
    f.write(img2pdf.convert(p, layout_fun=img2pdf.get_layout_fun((img2pdf.mm_to_pt(210), img2pdf.mm_to_pt(297)))))
os.remove(p)
print("ok")
