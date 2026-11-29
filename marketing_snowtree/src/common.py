"""ตัวช่วยร่วมสำหรับสื่อ Snowflake Tree (Fixtory Marketing)
ภาษาไทยเรนเดอร์ด้วย PIL + RAQM + ฟอนต์ Prompt (Google Fonts, OFL)
"""
import math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import qrcode

FONT_DIR = os.environ.get("PROMPT_DIR", os.path.expanduser("~/.fonts/prompt"))
W8 = {400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold", 800: "ExtraBold"}
_cache = {}

def font(size, w=400):
    k = (int(size), w)
    if k not in _cache:
        _cache[k] = ImageFont.truetype(os.path.join(FONT_DIR, f"Prompt-{W8[w]}.ttf"), int(size),
                                       layout_engine=ImageFont.Layout.RAQM)
    return _cache[k]

# ---------- ช่องทางร้าน (เหมือนโปสเตอร์เดิม switchframe_poster_th.jpg) ----------
SHOP_WEB = "fixtory.studio"
SHOP_TEL = "081-336-8232"
URL_TIKTOK = "https://www.tiktok.com/@fixtory.studio?_r=1&_t=ZS-9AyXzUIeoh2"
URL_FB = "https://www.facebook.com/profile.php?id=61590383887781"
URL_ORDER = "https://fixtory.studio/shop-order.html?p=snowtree"
CREDIT = "ออกแบบโดย JR 3D (Printables) · CC BY 4.0"

# ---------- สี ----------
BG1, BG2 = (31, 33, 38), (17, 18, 21)
RED = (214, 40, 60)
GREEN = (38, 140, 84)
GOLD = (246, 196, 92)
WHITE = (255, 255, 255)
MUTED = (205, 207, 212)
LINE = (255, 255, 255, 46)
CARD = (255, 255, 255, 16)


class Canvas:
    """วาดในหน่วยออกแบบ แล้วคูณ scale ตอนเรนเดอร์ (ใช้เลย์เอาต์เดียวกันได้หลายความละเอียด)"""
    def __init__(self, w, h, s=1.0, bg=None):
        self.w, self.h, self.s = w, h, s
        W, H = round(w * s), round(h * s)
        self.img = Image.new("RGB", (W, H), bg or BG2)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def S(self, v):
        return round(v * self.s)

    def box(self, b):
        return tuple(self.S(v) for v in b)

    def gradient(self, c1=BG1, c2=BG2):
        W, H = self.img.size
        g = Image.linear_gradient("L").resize((W, H)).rotate(0)
        top = Image.new("RGB", (W, H), c1); bot = Image.new("RGB", (W, H), c2)
        self.img.paste(Image.composite(bot, top, g), (0, 0))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def text(self, xy, t, size, w=400, fill=WHITE, anchor="la", spacing=0.25):
        f = font(self.S(size), w)
        self.d.text((self.S(xy[0]), self.S(xy[1])), t, font=f, fill=fill, anchor=anchor,
                    language="th", spacing=self.S(size * spacing))

    def tlen(self, t, size, w=400):
        return self.d.textlength(t, font=font(self.S(size), w), language="th") / self.s

    def fit(self, t, size, w, maxw):
        while self.tlen(t, size, w) > maxw and size > 6:
            size -= 0.5
        return size

    def rrect(self, b, r, fill=None, outline=None, width=1):
        self.d.rounded_rectangle(self.box(b), radius=self.S(r), fill=fill, outline=outline,
                                 width=max(1, self.S(width)))

    def line(self, pts, fill=WHITE, width=2, joint="curve"):
        self.d.line([(self.S(x), self.S(y)) for x, y in pts], fill=fill, width=max(1, self.S(width)), joint=joint)

    def ellipse(self, b, fill=None, outline=None, width=1):
        self.d.ellipse(self.box(b), fill=fill, outline=outline, width=max(1, self.S(width)))

    def polygon(self, pts, fill=None, outline=None, width=1):
        self.d.polygon([(self.S(x), self.S(y)) for x, y in pts], fill=fill, outline=outline,
                       width=max(1, self.S(width)))

    def photo(self, im, b, r=18, focus=(0.5, 0.5), border=None):
        """วางรูปจริงแบบ crop-to-fill (ไม่ดัดแปลงเนื้อหา แค่ครอป/ย่อ)"""
        x0, y0, x1, y1 = self.box(b)
        bw, bh = x1 - x0, y1 - y0
        iw, ih = im.size
        sc = max(bw / iw, bh / ih)
        nw, nh = math.ceil(iw * sc), math.ceil(ih * sc)
        im2 = im.convert("RGB").resize((nw, nh), Image.LANCZOS)
        cx = min(max(int(nw * focus[0] - bw / 2), 0), nw - bw)
        cy = min(max(int(nh * focus[1] - bh / 2), 0), nh - bh)
        im2 = im2.crop((cx, cy, cx + bw, cy + bh))
        m = Image.new("L", (bw, bh), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, bw - 1, bh - 1), radius=self.S(r), fill=255)
        self.img.paste(im2, (x0, y0), m)
        if border:
            self.rrect(b, r, outline=border, width=2)

    def paste_qr(self, data, b, pad=8, label=None, label_size=15, sub=None):
        x0, y0, x1, y1 = b
        self.rrect(b, 14, fill=WHITE)
        q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0, box_size=10)
        q.add_data(data); q.make(fit=True)
        qi = q.make_image(fill_color="black", back_color="white").convert("RGB")
        side = self.S(min(x1 - x0, y1 - y0) - 2 * pad)
        qi = qi.resize((side, side), Image.NEAREST)
        self.img.paste(qi, (self.S(x0 + pad), self.S(y0 + pad)))
        if label:
            self.text(((x0 + x1) / 2, y1 + 6), label, label_size, 700, anchor="ma")
        if sub:
            self.text(((x0 + x1) / 2, y1 + 6 + label_size * 1.35), sub, label_size * 0.72, 400, fill=MUTED, anchor="ma")

    def logo(self, x, y, size=40, color=WHITE, tag=True):
        """โลโก้ตัวอักษร FIXTORY แบบเดียวกับโปสเตอร์เดิม: Fixtory / Studio | From Craft to Smart Design"""
        self.text((x, y), "Fixtory", size, 700, fill=color)
        self.text((x, y + size * 0.92), "Studio", size * 0.85, 400, fill=color)
        if tag:
            lx = x + self.tlen("Fixtory", size, 700) + size * 0.55
            self.line([(lx, y + size * 0.2), (lx, y + size * 1.9)], fill=(255, 255, 255, 70), width=2)
            self.text((lx + size * 0.55, y + size * 0.28), "From Craft to", size * 0.52, 400, fill=(232, 232, 232))
            self.text((lx + size * 0.55, y + size * 0.28 + size * 0.66), "Smart Design", size * 0.52, 400, fill=(232, 232, 232))

    def save(self, path, **kw):
        self.img.convert("RGB").save(path, **kw)


# ---------- ภาพเส้นเรียบง่าย ----------
def snowflake_pts(cx, cy, r, arms=6, rot=-90):
    """คืนลิสต์เส้น (polyline) ของเกล็ดหิมะแบบกิ่งเรียบ ๆ"""
    segs = []
    for i in range(arms):
        a = math.radians(rot + i * 360 / arms)
        ex, ey = cx + r * math.cos(a), cy + r * math.sin(a)
        segs.append([(cx, cy), (ex, ey)])
        for t, L in ((0.55, 0.32), (0.8, 0.22)):
            bx, by = cx + r * t * math.cos(a), cy + r * t * math.sin(a)
            for s in (-1, 1):
                b = a + s * math.radians(45)
                segs.append([(bx, by), (bx + r * L * math.cos(b), by + r * L * math.sin(b))])
    return segs


def draw_snowflake(c, cx, cy, r, fill=(255, 255, 255, 40), width=3, rot=-90):
    for seg in snowflake_pts(cx, cy, r, rot=rot):
        c.line(seg, fill=fill, width=width)


def star_pts(cx, cy, r_out, r_in, n=6, rot=-90):
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts
