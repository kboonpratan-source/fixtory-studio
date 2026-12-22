# Fixtory Design · Clicker ก้นสัตว์ V2 (สไลต์ "ตัวกลมป้อม มองจากหลัง") · ปั้นเองทั้งหมดด้วย manifold3d (CSG) · หน่วย มม.
# ไม่ได้ trace/แปลงจากภาพ AI หรือไฟล์ของใคร · ภาพ AU ใช้เป็นแนวทางสไตล์เท่านั้น
# แกน: x = ขวา (เมื่อมองจากด้านหลัง), y = ไปทางหัว (ก้นหันไป -y), z = ขึ้น · ฐานวางพื้น z = 0
# กลไก: สวิตช์ MX นอนแกน y · หัวสวิตช์ (ผิวบนเสื้อสวิตช์) อยู่ที่ y = 0 · เพลต 14×14 หนา 1.5 อยู่ y 6.6–8.1
#        ฝาก้น (ปุ่ม) มีแกนแบบปุ่มคีย์บอร์ด (อยู่ในกรอบ 5.5×5.5) รูกากบาท 4.25×1.45 ลึก 3.6 เสียบแกนสวิตช์
#        หน้าฝาก้นห่างหัวสวิตช์ 4.4 มม. → กดได้สุดระยะสวิตช์ 4 มม. ไม่ชนตัว
#        ฝาก้นอยู่ในช่องหลังตัว (pocket) เผื่อรอบ 0.35 มม.
# ค่าสวิตช์ = ค่ามาตรฐาน MX (ยังไม่ได้วัดสวิตช์จริง) · ปรับได้ที่ค่าคงที่ด้านล่าง
# รัน: python3 model_v2.py <outdir> [stl]  → <animal>.json (ให้ render.html) + summary.json · ถ้าใส่ stl จะเขียน STL คอร์กี้ด้วย
import json, sys, math
import numpy as np
import manifold3d as m

M = m.Manifold
CS = m.CrossSection
SEG = 96
VER = "V1"

# ---------- สเปกสวิตช์ / ช่อง ----------
SZ = 13.5            # ความสูงแกนสวิตช์จากพื้น
PL = 6.6             # หน้าเพลต (เสื้อสวิตช์สูง 6.6 เหนือเพลต → หัวสวิตช์ที่ y=0)
PLATE_T = 1.5
PLATE_HOLE = 14.0
STEM_TOP = -5.0      # ปลายแกนสวิตช์ตอนปล่อย (สูงจากหัวสวิตช์ 5.0 · ค่ามาตรฐาน 11.6−6.6)
SOCKET = 3.6         # ความลึกรูกากบาท → ปลายแกนกลมอยู่ y=-1.4 (เหนือบ่าแกนสวิตช์ ~0.2)
BOSS_R = 2.75        # แกนกลม Ø5.5 แบบปุ่มคีย์บอร์ด
FACE = -4.4          # หน้าฝาก้น (ห่างหัวสวิตช์ 4.4 > ระยะกด 4.0)
CROSS = (4.15 + 0.1, 1.35 + 0.1)
GAP = 0.35           # เผื่อรอบฝาก้นในช่อง
# โปรไฟล์ช่องก้น (มองจากหลัง x-z)
P_W, P_Z0, P_Z1, P_R = 28.0, 5.3, 21.8, 6.5

# ---------- ทรงตัว ----------
BODY_C = (0.0, 4.5, 14.5)
BODY_R = (19.5, 14.5, 16.5)
FOOT_PRINT = (12.5, 11.5)   # รอยฐานบนพื้น (rx, ry) ศูนย์ y=6.5
KEY_HOLE = 2.6              # รูห่วงพวงกุญแจ (หยดน้ำ ไม่ต้องซัพพอร์ต)


def ell(rx, ry, rz, c=(0, 0, 0), seg=SEG):
    return M.sphere(1.0, seg).scale([rx, ry, rz]).translate(list(c))


def box(sx, sy, sz, c=(0, 0, 0)):
    return M.cube([sx, sy, sz], True).translate(list(c))


def U(parts):
    parts = [p for p in parts if not p.is_empty()]
    return M.batch_boolean(parts, m.OpType.Add) if len(parts) > 1 else parts[0]


def zcut(s, lo=0.0):
    return s.trim_by_plane([0, 0, 1], lo)


def ext_y(cs, y0, y1):
    """ดัน CrossSection (x, z) ไปตามแกน y จาก y0 ถึง y1"""
    lo, hi = min(y0, y1), max(y0, y1)
    return M.extrude(cs, hi - lo).rotate([90, 0, 0]).translate([0, hi, 0])


def ext_x(cs, x0, x1):
    """CrossSection (y, z) ดันตามแกน x"""
    lo, hi = min(x0, x1), max(x0, x1)
    return M.extrude(cs, hi - lo).rotate([90, 0, 90]).translate([lo, 0, 0])


def rrect(w, h, r, cx=0.0, cz=0.0):
    return CS.square([w - 2 * r, h - 2 * r], True).offset(r, m.JoinType.Round, 2, 48).translate([cx, cz])


def profile(inset=0.0):
    """โปรไฟล์ช่อง/ฝาก้น: มุมบนโค้ง · มุมล่างลบ 45° (พิมพ์ตั้งได้ไม่ต้องซัพพอร์ต)"""
    w = P_W / 2 - inset
    z0, z1 = P_Z0 + inset, P_Z1 - inset
    r = P_R - inset
    pts = [CS.circle(r, 64).translate([sx * (w - r), z1 - r]) for sx in (-1, 1)]
    ch = 4.5
    poly = CS([[(-w + ch, z0), (w - ch, z0), (w, z0 + ch), (-w, z0 + ch)]])
    return CS.batch_hull(pts + [poly])


def erode(s, d=1.1):
    """แกนใน (ผิวหดเข้า ~d) โดยตัดซ้อนหลายทิศ → ใช้ทำสีฝังผิว"""
    dirs = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    k = 1 / math.sqrt(3)
    dirs += [(a * k, b * k, c * k) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    out = s
    for v in dirs:
        out = out ^ s.translate([v[0] * d, v[1] * d, v[2] * d])
    return out


def capsule(p, q, r1, r2=None, seg=40):
    r2 = r1 if r2 is None else r2
    return M.batch_hull([M.sphere(r1, seg).translate(list(p)), M.sphere(r2, seg).translate(list(q))])


def tube(path, rads, seg=40):
    return U([capsule(path[i], path[i + 1], rads[i], rads[i + 1], seg) for i in range(len(path) - 1)])


def spiral_tail(cx, cz, surf, r0=4.2, turns=1.15, tr0=2.3, tr1=1.3, out=1.0, th0=-0.5 * math.pi, n=26, side=1):
    """หางม้วนก้นหอย แนบผิวด้านหลัง · แต่ละท่อนฮัลล์เข้าหาเนื้อ (ไม่มีช่องใต้หาง)"""
    segs = []
    prev = None
    for i in range(n + 1):
        t = i / n
        th = th0 + side * t * turns * 2 * math.pi
        rad = r0 * (1 - 0.72 * t)
        x, z = cx + rad * math.cos(th), cz + rad * math.sin(th)
        tr = tr0 + (tr1 - tr0) * t
        y = surf(x, z) - out
        cur = (x, y, z, tr)
        if prev is not None:
            ps = []
            for (px, py, pz, pr) in (prev, cur):
                ps += [M.sphere(pr, 32).translate([px, py, pz]), M.sphere(pr, 32).translate([px, py + pr + 2.5, pz])]
            segs.append(M.batch_hull(ps))
        prev = cur
    return U(segs)


# ---------- ชิ้นส่วนพื้นฐาน ----------
def body_shell():
    top = ell(*BODY_R, BODY_C)
    foot = M.cylinder(0.01, 1, 1, SEG).scale([FOOT_PRINT[0], FOOT_PRINT[1], 1]).translate([0, 6.5, 0])
    return M.batch_hull([top, foot])


def body_y_back(x, z):
    """ค่า y ของผิวหลังตัว (โดยประมาณจากทรงรี) ที่ x,z"""
    v = ((x - BODY_C[0]) / BODY_R[0]) ** 2 + ((z - BODY_C[2]) / BODY_R[2]) ** 2
    return BODY_C[1] - BODY_R[1] * math.sqrt(max(0.0, 1 - v))


def body_z_top(x, y):
    v = ((x - BODY_C[0]) / BODY_R[0]) ** 2 + ((y - BODY_C[1]) / BODY_R[1]) ** 2
    return BODY_C[2] + BODY_R[2] * math.sqrt(max(0.0, 1 - v))


def cap_y_back(x, z, cheek_r=(7.8, 6.0, 9.5), cheek_x=6.4, cheek_y=-6.8, cheek_z=12.6):
    """ค่า y ผิวหลังของแก้มก้น (โดยประมาณ)"""
    best = FACE
    for cxx, cy, r in ((-cheek_x, cheek_y, cheek_r), (cheek_x, cheek_y, cheek_r), (0.0, cheek_y + 1.4, (5.5, 4.6, 8.4))):
        v = ((x - cxx) / r[0]) ** 2 + ((z - cheek_z) / r[2]) ** 2
        if v < 1:
            best = min(best, cy - r[1] * math.sqrt(1 - v))
    return best


def switch_cuts():
    def rb(w, h, y0, y1, r=0.6):
        return ext_y(rrect(w, h, r, 0, SZ), y0, y1)
    c = rb(15.8, 15.8, -0.01, PL, 0.8)                                   # โพรงหัวสวิตช์ (ใส่สวิตช์จากด้านหลัง)
    c += rb(PLATE_HOLE, PLATE_HOLE, PL - 0.01, PL + PLATE_T + 0.01, 0.3)  # ช่อง 14×14 ทะลุเพลต
    c += rb(15.6, 15.6, PL + PLATE_T, PL + PLATE_T + 5.2, 0.8)          # ใต้เพลต (ที่ให้ขาล็อกสวิตช์กาง)
    c += ext_y(rrect(13.0, 9.6, 1.5, 0, SZ + 1.7), PL + PLATE_T + 5.1, PL + PLATE_T + 8.9)  # ขาสวิตช์ + เดือยกลาง (วางขาสวิตช์ขึ้นด้านบน)
    c += M.cylinder(12, 2.2, 2.2, 32).rotate([-90, 0, 0]).translate([0, PL + PLATE_T + 8.5, SZ])  # รูดันสวิตช์ออก (หน้าอก)
    return c


def feet(rx=5.0, ry=6.6, rz=5.0, x0=10.6, y0=-6.2):
    return U([zcut(ell(rx, ry, rz, (sx * x0, y0, 0), 72)) for sx in (-1, 1)])


def pads(x0=10.6, y0=-6.2, ry=6.6, rz=5.0, depth=0.8):
    """พุ่งเท้าสีชมพูบนผิวด้านหลังของเท้า (ฝังผิว 0.8)"""
    out = []
    for sx in (-1, 1):
        cx = sx * x0
        main = CS.batch_hull([CS.circle(1.15, 32).translate([cx - 0.7, 1.75]), CS.circle(1.15, 32).translate([cx + 0.7, 1.75]),
                              CS.circle(0.9, 32).translate([cx, 0.95])])
        toes = [CS.circle(0.72, 24).translate([cx + dx, 3.55 - abs(dx) * 0.22]) for dx in (-1.85, 0, 1.85)]
        cs = main + toes[0] + toes[1] + toes[2]
        foot = zcut(ell(5.0, ry, rz, (cx, y0, 0), 72))
        core = zcut(ell(5.0 - depth, ry - depth, rz - depth, (cx, y0, 0), 72), -1)
        out.append((ext_y(cs, y0 - 10, y0) ^ foot) - core)
    return zcut(U(out))


def ear(x, tip, base_c, base_r=(5.2, 2.4), tip_r=1.2, y=4.5, seg=48):
    """หูทรงกรวยมน: ฐานฝังในตัว + ปลายมน (หนาพอพิมพ์ ~3–4 มม.)"""
    bx, bz = base_c
    base = ell(base_r[0], base_r[1], 2.5, (bx, y, bz), seg)
    tipb = M.sphere(tip_r, 32).scale([1, 1.25, 1]).translate([tip[0], y + 0.3, tip[1]])
    return M.batch_hull([base, tipb])


def key_tab():
    """ห่วงเล็กกลางหัวระหว่างหู (แบบหูแขวน) · รูแนวซ้าย-ขวา (แกน x) ทรงหยดน้ำปลายแหลมขึ้น พิมพ์ได้ไม่ต้องซัพพอร์ต"""
    yc = 4.5
    zt = body_z_top(0, yc)
    r = KEY_HOLE / 2
    hz = zt + 0.35 + r                      # รูลอยเหนือหลังเล็กน้อย ให้ห่วงสอดใต้โค้งได้
    ring2d = CS.batch_hull([CS.circle(r + 1.5, 48).translate([0, hz]), CS.square([2 * r + 4.4, 0.1], True).translate([0, zt - 2.5])])
    hole2d = CS.batch_hull([CS.circle(r, 32), CS.square([0.3, 0.3], True).translate([0, r * 1.414])]).translate([0, hz])
    bail = ext_x(ring2d.translate([yc, 0]), -1.6, 1.6)
    bail = bail ^ ell(2.4, 6.0, 6.0, (0, yc, hz), 48).scale([1, 1, 1])
    bail = bail ^ M.batch_hull([ell(1.7, 4.4, 4.4, (0, yc, hz), 48), box(3.2, 7.0, 0.1, (0, yc, zt - 2.5))])
    hole = ext_x(hole2d.translate([yc, 0]), -6, 6)
    return bail, hole


# ---------- ฝาก้น ----------
def cap_shape(cheek_r=(7.8, 6.0, 9.5), cheek_x=6.4, cheek_y=-6.8, cheek_z=12.6, rump=True):
    prism = ext_y(profile(GAP), FACE, -30)
    fill = body_shell()                          # ส่วนในช่องเต็มโปรไฟล์ เสมอผิวหลังตัวพอดี
    cheeks = [ell(*cheek_r, (sx * cheek_x, cheek_y, cheek_z)) for sx in (-1, 1)]
    parts = [fill] + cheeks
    if rump:
        parts.append(ell(5.5, 4.6, 8.4, (0, cheek_y + 1.4, cheek_z)))
    cap = prism ^ U(parts)
    # แกนกลมแบบปุ่มคีย์บอร์ด (หยดน้ำปลายลง 45° ให้พิมพ์ตั้งได้) + รูกากบาท
    boss_cs = (CS.batch_hull([CS.circle(BOSS_R, 48), CS.square([0.3, 0.3], True).translate([0, -BOSS_R * 1.414])]) ^
               CS.square([2 * BOSS_R, 2 * BOSS_R], True)).translate([0, SZ])   # ใต้แกนลาด 45° แต่ไม่เกินกรอบ 5.5×5.5
    boss_y0 = STEM_TOP + SOCKET                  # ปลายแกนกลม (ด้านสวิตช์)
    boss = ext_y(boss_cs, boss_y0, FACE - 0.5)
    cap = cap + boss
    cross = box(CROSS[0], SOCKET + 0.02, CROSS[1], (0, boss_y0 - SOCKET / 2 + 0.01, SZ)) + \
        box(CROSS[1], SOCKET + 0.02, CROSS[0], (0, boss_y0 - SOCKET / 2 + 0.01, SZ))
    return cap - cross


def skin_y(s, d=1.2):
    """ผิวด้านหลัง (หันไป -y) หนา d"""
    return s - s.translate([0, d, 0])


# ---------- ตัวพื้นฐานรวม ----------
def build_body(ear_list, tail=None, foot_kw=None):
    fk = foot_kw or {}
    shell = body_shell()
    hump, hole = key_tab()
    ears = U(ear_list)
    ft = feet(**fk)
    body = U([shell, ears, hump, ft] + ([tail] if tail is not None else []))
    body = body - ext_y(profile(0), 0.0, -40) - switch_cuts() - hole
    body = zcut(body)
    return body, ft


def corner_ears(xb, zb, xt, zt, base_r=(5.2, 2.4), tip_r=1.2, y=4.5):
    return [ear(0, (s * xt, zt), (s * xb, zb), base_r, tip_r, y) for s in (-1, 1)]


# ---------- สัตว์แต่ละตัว ----------
def corgi():
    C = dict(main="#E39A4C", white="#FBF6EE", pink="#F2A7B0")
    ears = corner_ears(9.4, 27.0, 12.8, 34.6, (6.0, 3.8), 1.7)
    body, ft = build_body(ears)
    pd = pads()
    cap = cap_shape()
    # ขนขาวรูปหัวใจคว่ำบนก้น (ทรงเอกลักษณ์คอร์กี้) + หางกุดขาวฟู
    hc = CS.circle(7.6, 64)
    heart = CS.batch_hull([hc.translate([-5.6, 9.8]), CS.square([0.6, 0.6], True).translate([0, 21.0])]) + \
        CS.batch_hull([hc.translate([5.6, 9.8]), CS.square([0.6, 0.6], True).translate([0, 21.0])])
    heart = heart ^ CS.square([40, 40], True).translate([0, 20 + 5.65])
    hp = ext_y(heart, -40, FACE + 0.5)
    capw = cap ^ hp ^ skin_y(cap, 1.2)
    zt = 19.6
    yt = -10.2
    nub = M.batch_hull([ell(3.4, 2.6, 2.9, (0, yt, zt), 48), ell(3.4, 2.6, 2.9, (0, yt + 3.5, zt), 48)])
    nub = nub ^ ext_y(profile(GAP), FACE, -30)
    pieces = [("body", body - ft, "main"), ("body", ft - pd, "white"), ("body", pd, "pink"),
              ("butt", cap - capw - nub, "main"), ("butt", (capw - nub) + (nub - capw) + (capw ^ nub), "white")]
    return C, pieces


def shiba():
    C = dict(main="#D8732C", cream="#F7E6C8", pink="#F2A7B0")
    ears = corner_ears(9.6, 27.0, 12.0, 33.8, (5.4, 3.6), 1.5)
    # หางม้วนก้นหอยบนหลัง (ติดตัว ไม่ขยับ) เหนือช่องก้น · ปลายในสีครีม
    tail = spiral_tail(1.0, 27.6, body_y_back, r0=4.4, tr0=2.4, tr1=1.5, out=1.2, th0=-0.5 * math.pi, side=1)
    body, ft = build_body(ears, tail=tail)
    tail_in = (M.sphere(3.0, 48).translate([1.0, body_y_back(1.0, 27.6) - 2.0, 27.6])) ^ body
    # ใต้ท้อง/ขาครีม (urajiro) · ฝาก้นครีมช่วงล่าง
    pd = pads()
    cap = cap_shape()
    ura = ext_y(CS.circle(12.5, 96).scale([1.25, 0.9]).translate([0, 4.5]), -40, FACE + 0.5)
    capc = cap ^ ura ^ skin_y(cap, 1.2)
    pieces = [("body", body - ft - tail_in, "main"), ("body", tail_in, "cream"), ("body", ft - pd, "cream"), ("body", pd, "pink"),
              ("butt", cap - capc, "main"), ("butt", capc, "cream")]
    return C, pieces


def cat_tail(zb=21.0, side=1):
    """หางแมวตั้งพาดขึ้นตามหลัง (ติดตัว) ปลายงอไปข้าง"""
    pts, rads = [], []
    for i, (x, z) in enumerate([(0.0, zb), (0.4, zb + 4), (0.9, zb + 8), (1.8, zb + 11.5), (3.4, zb + 14.5), (5.6, zb + 16.4), (7.6, zb + 16.9)]):
        y = min(body_y_back(x, z) + 1.4, 1.0) if z < BODY_C[2] + BODY_R[2] - 1 else 1.5
        pts.append((side * x, y, z))
        rads.append([2.6, 2.6, 2.5, 2.4, 2.35, 2.3, 2.2][i])
    return tube(pts, rads), pts


def tabby():
    C = dict(main="#F28C33", dark="#C55A17", pink="#F2A7B0")
    ears = corner_ears(9.8, 27.0, 12.6, 34.0, (5.4, 3.6), 1.3)
    tail, pts = cat_tail()
    body, ft = build_body(ears, tail=tail)
    pd = pads()
    # ลายสลิดบนหลังตัว (หลายแถบ เว้นช่องก้น) + บนหาง
    core = erode(body - ft, 1.0)
    bands = U([box(60, 60, 1.8, (0, 0, z)) for z in (23.8, 27.6)] + [box(60, 1.8, 16, (0, y, 39)) for y in (8.5, 13.0)])
    tail_bands = U([M.sphere(3.4, 32).translate([pts[i][0], pts[i][1], pts[i][2]]) for i in (2, 4)])
    tip = M.sphere(3.0, 32).translate(list(pts[-1]))
    side_bands = U([ext_y(CS.square([3.0, 1.8], True).translate([sx * 18.0, z]), -30, 30) for sx in (-1, 1) for z in (12.0, 16.5)])
    dark_body = ((bands + side_bands) ^ (body - ft - core) - tail) + ((tail_bands + tip) ^ tail)
    cap = cap_shape()
    cb = U([box(5.0, 40, 1.7, (sx * 9.5, -10, z)) for sx in (-1, 1) for z in (15.2, 19.0)])
    capd = cap ^ cb ^ skin_y(cap, 1.0)
    pieces = [("body", body - ft - dark_body, "main"), ("body", dark_body, "dark"), ("body", ft - pd, "main"), ("body", pd, "pink"),
              ("butt", cap - capd, "main"), ("butt", capd, "dark")]
    return C, pieces


def black_cat():
    C = dict(main="#2E2C30", pink="#F2A7B0")
    ears = corner_ears(9.8, 27.0, 12.8, 34.2, (5.4, 3.6), 1.3)
    tail, pts = cat_tail(side=-1)
    body, ft = build_body(ears, tail=tail)
    pd = pads()
    cap = cap_shape()
    return C, [("body", body - pd, "main"), ("body", pd, "pink"), ("butt", cap, "main")]


def bunny():
    C = dict(main="#FBF7F1", pink="#F2A7B0")
    ears = [M.batch_hull([ell(3.6, 2.7, 2.0, (s * 5.8, 5.0, 27.5), 48), ell(4.3, 2.5, 3.5, (s * 7.6, 5.0, 34.5), 48), M.sphere(2.3, 40).scale([1, 1.05, 1]).translate([s * 9.0, 5.2, 41.0])]) for s in (-1, 1)]
    body, ft = build_body(ears, foot_kw=dict(ry=7.6, y0=-6.6))
    pd = pads(y0=-6.6, ry=7.6)
    # ชมพูด้านในหู (ฝั่งหน้า +y) ให้เห็นขอบชมพูเล็กน้อยจากมุมข้าง
    inner = U([M.batch_hull([ell(2.0, 1.0, 1.0, (s * 6.4, 7.2, 30.0), 32), ell(1.8, 1.0, 2.2, (s * 8.5, 6.9, 40.0), 32)]) for s in (-1, 1)]) ^ body
    cap = cap_shape()
    # หางปอมปอมกลมฟู (ในโปรไฟล์ฝาก้น · ฮัลล์เข้าเนื้อ ไม่มีส่วนลอย)
    zc, yc = 15.0, -12.2
    pom = M.batch_hull([M.sphere(4.6, 64).translate([0, yc, zc]), M.sphere(4.6, 64).translate([0, yc + 5, zc])])
    pom += M.batch_hull([M.sphere(3.0, 40).translate([2.2, yc - 0.6, zc + 2.4]), M.sphere(3.0, 40).translate([2.2, yc + 3, zc + 2.4])])
    pom = (pom ^ ext_y(profile(GAP), FACE, -30)) - cap
    return C, [("body", body - pd - inner, "main"), ("body", pd, "pink"), ("body", inner, "pink"),
               ("butt", cap, "main"), ("butt", pom, "main")]


def pig():
    C = dict(main="#F4B3C0", rose="#E27D96", hoof="#7A5446")
    # หูหมูสามเหลี่ยมพับไปข้างหน้าเล็กน้อย
    ears = [M.batch_hull([ell(5.0, 3.2, 2.0, (s * 10.0, 5.5, 26.8), 48), M.sphere(2.0, 32).scale([1, 1.1, 0.8]).translate([s * 13.4, 8.2, 31.6])]) for s in (-1, 1)]
    body, ft = build_body(ears, foot_kw=dict(rz=4.6, ry=6.0, y0=-5.8))
    # กีบเท้าสีน้ำตาล: ปลายเท้าด้านหลังทั้งหน้า + ร่องแยกกีบ
    hoof = U([zcut(ell(5.6, 3.0, 5.6, (sx * 10.6, -12.0, 0), 48)) for sx in (-1, 1)]) ^ ft
    split = U([box(0.7, 6, 10, (sx * 10.6, -11.6, 3)) for sx in (-1, 1)])
    hoof = hoof - split
    cap = cap_shape()
    # หางหมูขดก้นหอยเล็ก ๆ กลางบนก้น (บนฝาก้น ขยับตามปุ่ม)
    curl = spiral_tail(0.6, 17.6, cap_y_back, r0=2.8, turns=1.25, tr0=1.35, tr1=0.9, out=0.6, th0=-0.5 * math.pi, side=-1)
    curl = (curl ^ ext_y(profile(GAP), FACE, -30)) - cap
    return C, [("body", body - hoof, "main"), ("body", hoof, "hoof"), ("butt", cap, "main"), ("butt", curl, "rose")]


ANIMALS = {"corgi": corgi, "shiba": shiba, "tabby": tabby, "black_cat": black_cat, "bunny": bunny, "pig": pig}


def switch_dummy():
    """สวิตช์ MX จำลองหยาบ (ภาพตัดเท่านั้น)"""
    def rb(w, h, y0, y1, r=0.5):
        return ext_y(rrect(w, h, r, 0, SZ), y0, y1)
    q = PL + PLATE_T
    bot = rb(13.9, 13.9, PL, q + 5.0)
    lip = rb(15.4, 15.4, PL, PL - 1.0)
    top = M.batch_hull([rb(15.0, 15.0, PL - 1.0, PL - 1.4), rb(11.4, 11.0, 0.4, 0.0, 1.5)])
    pins = M.cylinder(3.3, 2.0, 2.0, 24).rotate([-90, 0, 0]).translate([0, q + 5.0, SZ]) + \
        M.cylinder(3.3, 0.75, 0.75, 16).rotate([-90, 0, 0]).translate([-3.8, q + 5.0, SZ + 2.5]) + \
        M.cylinder(3.3, 0.75, 0.75, 16).rotate([-90, 0, 0]).translate([2.5, q + 5.0, SZ + 5.0])
    stem = box(4.0, 3.8, 1.2, (0, STEM_TOP + 1.9, SZ)) + box(1.2, 3.8, 4.0, (0, STEM_TOP + 1.9, SZ)) + box(5.4, 1.2, 4.4, (0, -0.6, SZ))
    return bot + lip + top + pins, stem


def to_json(man):
    mesh = man.to_mesh()
    vp = mesh.vert_properties[:, :3]
    return {"pos": [round(float(v), 3) for v in vp.flatten()], "idx": [int(i) for i in mesh.tri_verts.flatten()]}


def overhang_area(man, bed, limit_deg=46):
    """พื้นที่ผิวที่ยื่นเกิน limit (นับจากแนวตั้ง) ไม่รวมผิวที่แนบพื้นเตียง"""
    mesh = man.to_mesh()
    v = mesh.vert_properties[:, :3]
    t = mesh.tri_verts
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    n = np.cross(b - a, c - a)
    area = np.linalg.norm(n, axis=1) / 2
    nz = n[:, 2] / np.maximum(np.linalg.norm(n, axis=1), 1e-12)
    zmin = np.minimum(np.minimum(a[:, 2], b[:, 2]), c[:, 2])
    bad = (nz < -math.sin(math.radians(90 - limit_deg))) & (zmin > bed + 0.25)
    zc = (a[:, 2] + b[:, 2] + c[:, 2]) / 3
    return float(area[bad].sum()), [(round(float(x), 1), round(float(y), 1), round(float(z), 1)) for x, y, z in ((a[bad] + b[bad] + c[bad]) / 3)[:0]], zc[bad]


def clean(man):
    """ทิ้งเศษบาง/ปริมาตรศูนย์ที่เกิดจาก boolean"""
    comps = [c for c in man.decompose() if c.volume() > 0.5]
    return U(comps) if comps else M()


def merge_pieces(pieces):
    """รวมส่วนสีเดียวกันในชิ้นเดียวกัน → [(piece, color_key, manifold)]"""
    out = {}
    for pc, man, col in pieces:
        if man.is_empty():
            continue
        k = (pc, col)
        out[k] = man if k not in out else out[k] + man
    return [(k[0], k[1], clean(v)) for k, v in out.items()]


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    want_stl = len(sys.argv) > 2 and sys.argv[2] == "stl"
    only = sys.argv[3].split(",") if len(sys.argv) > 3 else list(ANIMALS)
    summary = {}
    for name in only:
        C, pieces = ANIMALS[name]()
        parts = merge_pieces(pieces)
        bb = None
        for _, _, p in parts:
            b = p.bounding_box()
            bb = b if bb is None else tuple(min(bb[i], b[i]) for i in range(3)) + tuple(max(bb[i], b[i]) for i in range(3, 6))
        whole = {pc: clean(U([p for q, _, p in parts if q == pc])) for pc in ("body", "butt")}
        cap_bed = whole["butt"].bounding_box()[2]
        oh = {pc: round(overhang_area(whole[pc], 0.0 if pc == "body" else cap_bed)[0], 1) for pc in whole}
        summary[name] = {"size_WxDxH_mm": [round(bb[3] - bb[0], 1), round(bb[4] - bb[1], 1), round(bb[5] - bb[2], 1)],
                         "vol_body_cm3": round(whole["body"].volume() / 1000, 2), "vol_butt_cm3": round(whole["butt"].volume() / 1000, 2),
                         "colors": {k: C[k] for k in sorted(set(c for _, c, _ in parts))},
                         "genus": {pc: whole[pc].genus() for pc in whole},
                         "components": {pc: len(whole[pc].decompose()) for pc in whole},
                         "overhang_gt46deg_mm2": oh,
                         "status_ok": all(p.status() == m.Error.NoError for _, _, p in parts)}
        js = {"parts": [dict(name=f"{pc}_{c}", color=C[c], kind=("cap" if pc == "butt" else "base"), **to_json(p)) for pc, c, p in parts]}
        json.dump(js, open(f"{out}/{name}.json", "w"))
        if name == "corgi":
            housing, stem = switch_dummy()
            sec = []
            for pc, c, p in parts + [("sw", "switch", housing), ("sw", "stem", stem)]:
                col = C[c] if c in C else ("#4a4f57" if c == "switch" else "#d23b3b")
                if pc == "body" and c in C:          # ภาพตัด: ตัวเข้มกว่า ฝาก้นสีปกติ ให้แยกชิ้นออก
                    col = "#%02x%02x%02x" % tuple(int(int(col[i:i + 2], 16) * 0.72) for i in (1, 3, 5))
                q = p.trim_by_plane([-1, 0, 0], 0)
                if not q.is_empty():
                    sec.append(dict(name=f"{pc}_{c}", color=col, kind=("cap" if pc == "butt" else "base"), **to_json(q)))
            json.dump({"parts": sec}, open(f"{out}/section.json", "w"))
        if want_stl and name == "corgi":
            import trimesh
            cname = {"main": "orange", "white": "white", "pink": "pink"}
            files = {}

            def save(man, fn, dz):
                mesh = man.translate([0, 0, -dz]).to_mesh()
                tm = trimesh.Trimesh(mesh.vert_properties[:, :3], mesh.tri_verts, process=True)
                tm.export(f"{out}/{fn}")
                files[fn] = {"watertight": bool(tm.is_watertight), "winding_ok": bool(tm.is_winding_consistent),
                             "volume_cm3": round(float(tm.volume) / 1000, 2), "tris": int(len(tm.faces)),
                             "bbox_mm": [round(float(x), 2) for x in (tm.bounds[1] - tm.bounds[0])]}
            for pc in ("body", "butt"):
                dz = whole[pc].bounding_box()[2]
                save(whole[pc], f"Fixtory_ButtClicker_Corgi_{VER}_{pc}.stl", dz)
                for q, c, p in parts:
                    if q == pc:
                        save(p, f"Fixtory_ButtClicker_Corgi_{VER}_{pc}_{cname[c]}.stl", dz)
            summary["corgi_stl"] = files
    json.dump(summary, open(f"{out}/summary.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False, indent=1))
