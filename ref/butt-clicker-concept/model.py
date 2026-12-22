# Fixtory Design · ภาพร่าง Clicker ก้นสัตว์ 4 แบบ (โมเดลร่าง ไม่ใช่ไฟล์พิมพ์จริง)
# ทรงออกแบบเองทั้งหมดด้วย manifold3d (CSG) · หน่วย มม.
# แกน: x = ขวา, y = ไปทางหัว (ก้นหันไป -y), z = ขึ้น · ตั้งบนพื้นที่ z = 0
# แนวกด: ฝาก้น (ปุ่ม) เลื่อนไป +y เข้าหาฐาน · สวิตช์ MX นอนแกน y ฝังในฐาน หัวสวิตช์เสมอหน้าหลังฐาน (y=0)
# ฝาก้นเป็นชิ้นตัน มีรูกากบาทเสียบแกนสวิตช์ตรง ๆ (ไม่ต้องมีโพรง → ก้นกลมได้เต็มที่)
# พิมพ์: ฐานวางพื้นเรียบ (ผนังตั้ง/โดมบน, ช่องสวิตช์แนวนอนใช้บริดจ์ 15.6 มม.)
#        ฝาก้นวางหน้าตัดเรียบลงเตียง (ก้นหันขึ้น = ครึ่งทรงรีด้านบน) → ไม่ต้องซัพพอร์ต
# รัน: python3 model.py <outdir>  → เขียน <animal>.json + section.json + summary.json ให้ render.html ใช้
import json, sys, math
import manifold3d as m

M = m.Manifold
SEG = 96

# ---------- สเปกร่วม ----------
SZ = 14.0           # ความสูงแกนสวิตช์
PLATE_T = 1.5       # เพลตยึดสวิตช์ MX ช่อง 14×14
PL = 6.6            # หน้าเพลต (หัวสวิตช์สูง 6.6 เหนือเพลต → เสมอหน้าหลังฐาน y=0)
REST = -3.8         # หน้าตัดฝาก้นตอนปล่อย (แกนยื่น 3.6 + เผื่อ 0.2) → ระยะกด ~3.8 มม.
CROSS = (4.15 + 0.1, 1.35 + 0.1)  # แกนกากบาท + เผื่อ 0.1 (ค่าที่ใช้ใน Santa Clicker V1 · ยังไม่ได้วัดกับไฟล์ Alphabet)

CHEEKS = [((-9.5, REST, 15.0), (10.0, 12.0, 10.5)), ((9.5, REST, 15.0), (10.0, 12.0, 10.5))]
RUMP = ((0.0, REST, 15.0), (9.0, 8.5, 10.5))  # เติมกลางให้มีเนื้อรอบรูกากบาท · ร่องก้นลึก ~3 มม.


def ell(rx, ry, rz, c=(0, 0, 0), seg=SEG):
    return M.sphere(1.0, seg).scale([rx, ry, rz]).translate(list(c))


def box(sx, sy, sz, c=(0, 0, 0)):
    return M.cube([sx, sy, sz], True).translate(list(c))


def rbox_y(sx, sz, y0, y1, r=2.5, cz=SZ):
    """กล่องมุมมน (ตัดขวาง x-z) ยาวตามแกน y"""
    cs = m.CrossSection.square([sx - 2 * r, sz - 2 * r], True).offset(r, m.JoinType.Round, 2, 48)
    ex = M.extrude(cs, abs(y1 - y0))           # ตามแกน z
    ex = ex.rotate([90, 0, 0])                  # z → -y
    return ex.translate([0, max(y0, y1), cz])


def half(s, axis, lo=None, hi=None):
    n = {"x": [1, 0, 0], "y": [0, 1, 0], "z": [0, 0, 1]}[axis]
    if lo is not None:
        s = s.trim_by_plane(n, lo)
    if hi is not None:
        s = s.trim_by_plane([-v for v in n], -hi)
    return s


def capsule(p, q, r1, r2=None, seg=48):
    r2 = r1 if r2 is None else r2
    return M.batch_hull([M.sphere(r1, seg).translate(list(p)), M.sphere(r2, seg).translate(list(q))])


def ysurf(x, z):
    """ผิวด้านหลังของฝาก้น (ค่า y ต่ำสุด) ที่ตำแหน่ง x,z"""
    best = REST
    for (c, r) in CHEEKS + [RUMP]:
        v = ((x - c[0]) / r[0]) ** 2 + ((z - c[2]) / r[2]) ** 2
        if v < 1:
            best = min(best, c[1] - r[1] * math.sqrt(1 - v))
    return best


def ridge(path, rads, out):
    """ท่อแนบผิวด้านหลัง (หาง) · ฮัลล์กับเงาที่ดันเข้าเนื้อ → ไม่มีส่วนลอย/undercut ตอนพิมพ์ก้นหงาย"""
    parts = []
    for i in range(len(path) - 1):
        sp = []
        for (x, z), r, o in ((path[i], rads[i], out[i]), (path[i + 1], rads[i + 1], out[i + 1])):
            y = ysurf(x, z) - o
            sp += [M.sphere(r, 40).translate([x, y, z]), M.sphere(r, 40).translate([x, y + r + 2.5, z])]
        parts.append(M.batch_hull(sp))
    return M.batch_boolean(parts, m.OpType.Add)


# ---------- ชิ้นฐาน (ตัว + ขาหลัง + ช่องสวิตช์) ----------
def base_body():
    top = ell(17.5, 20.0, 14.0, (0, 0, 13.0))
    foot = M.cylinder(0.01, 1, 1, SEG).scale([17.5, 20.0, 1])
    body = half(M.batch_hull([top, foot]), "y", lo=0.0)
    b = body
    b = b - rbox_y(15.6, 15.6, PL + PLATE_T, PL + PLATE_T + 5.2, 0.8)   # ช่องตัวสวิตช์ใต้เพลต
    b = b - rbox_y(12.0, 8.0, PL + PLATE_T + 5.1, PL + PLATE_T + 7.7, 1.5, SZ + 1.0)  # ช่องขาสวิตช์
    b = b - rbox_y(14.0, 14.0, PL - 0.01, PL + PLATE_T + 0.01, 0.3)     # ช่อง 14×14 ทะลุเพลต
    b = b - rbox_y(15.8, 15.8, -0.01, PL, 0.8)                          # โพรงหัวสวิตช์ (เปิดด้านหลัง)
    b = b - M.cylinder(14, 2.2, 2.2, 32).rotate([-90, 0, 0]).translate([0, PL + 5, SZ])  # รูดันสวิตช์ออก (ทะลุหน้าอก)
    return b


def legs(long=False):
    out = []
    fy, fry = (-5.0, 7.0) if not long else (-5.5, 8.4)
    for sx in (-1, 1):
        # ต้นขา/แข้ง ฮัลล์กับรอยเท้าบนพื้นที่เล็กกว่า → ใต้ส่วนโป่งเอียงไม่เกิน ~45° พิมพ์ได้ไม่ต้องซัพพอร์ต
        thigh = M.batch_hull([ell(4.2, 8.5, 7.5, (sx * 15.2, 4.0, 7.5), 64), ell(2.6, 6.5, 0.05, (sx * 14.4, 4.0, 0.05), 64)])
        shin = M.batch_hull([capsule((sx * 14.0, 3.0, 4.5), (sx * 11.5, -2.0, 2.0), 3.6, 3.0),
                             capsule((sx * 14.0, 3.0, 0.05), (sx * 11.5, -2.0, 0.05), 3.6, 3.0).scale([1, 1, 1])])
        foot = ell(4.4, fry, 3.8, (sx * 11.2, fy, 0.0), 64)
        out.append(half(thigh + shin + foot, "z", lo=0.0))
    return out[0] + out[1]


def toe_tip(long=False):
    fy, fry = (-5.0, 7.0) if not long else (-5.5, 8.4)
    return M.batch_boolean([half(ell(5, 4.0, 5, (sx * 11.2, fy - fry + 1.0, 0)), "z", lo=0) for sx in (-1, 1)], m.OpType.Add)


def pads(long=False):
    fy, fry = (-5.0, 7.0) if not long else (-5.5, 8.4)
    tip = fy - fry
    ps = []
    for sx in (-1, 1):
        ps.append(ell(1.9, 1.6, 1.1, (sx * 11.2, tip + 1.6, 1.1), 32))
        for dx in (-2.2, 0, 2.2):
            ps.append(ell(0.8, 1.0, 0.75, (sx * 11.2 + dx, tip + 2.3 + abs(dx) * 0.25, 2.9 - abs(dx) * 0.25), 24))
    return half(M.batch_boolean(ps, m.OpType.Add), "z", lo=0)


# ---------- ชิ้นฝาก้น (ปุ่มกด) ----------
def cap_shell():
    cheeks = [ell(*r, c) for c, r in CHEEKS]
    rump = ell(*RUMP[1], RUMP[0])
    cap = half(cheeks[0] + cheeks[1] + rump, "y", hi=REST)
    cross = box(CROSS[0], 4.0, CROSS[1], (0, REST - 2.0 + 0.01, SZ)) + box(CROSS[1], 4.0, CROSS[0], (0, REST - 2.0 + 0.01, SZ))
    return cap - cross


def inlay(main, shape, skin=None):
    """แบ่งสีแบบฝังผิว (พิมพ์หลายสี AMS) → (ส่วนสีหลัก, ส่วนสีรอง) · skin = จำกัดความลึกสีรองไว้ที่ผิว"""
    if skin is not None:
        shape = shape - skin
    return main - shape, main ^ shape


def cap_core(depth=1.2):
    """แกนในของฝาก้น (หดจากผิว ~depth มม.) ใช้จำกัดสีรองให้เป็นแค่ผิว ไม่เปลืองเส้นเปลี่ยนสี"""
    parts = [ell(r[0] - depth, r[1] - depth, r[2] - depth, c) for c, r in CHEEKS + [RUMP]]
    return M.batch_boolean(parts, m.OpType.Add)


# ---------- สัตว์แต่ละตัว ----------
def corgi():
    C = dict(main="#E0954A", white="#FBF6EE", pink="#F2A7B0")
    cap = cap_shell()
    # ขนขาวรูปหัวใจกลางก้น (ทรงเอกลักษณ์คอร์กี้) · แม่พิมพ์ 2 มิติดันตามแกน y
    hc = m.CrossSection.circle(6.4, 64)
    heart2d = m.CrossSection.batch_hull([hc.translate([-5.0, 16.0]), m.CrossSection.square([0.6, 0.6], True).translate([0, 3.6])]) + \
        m.CrossSection.batch_hull([hc.translate([5.0, 16.0]), m.CrossSection.square([0.6, 0.6], True).translate([0, 3.6])])
    heart = M.extrude(heart2d, 20).rotate([90, 0, 0]).translate([0, -4.0, 0])  # x-z → ยาวไปทาง -y
    cap, capw = inlay(cap, heart, cap_core())
    nub = M.batch_hull([ell(3.6, 2.6, 3.2, (0, ysurf(0, 23.5) - 1.2, 23.5), 48), ell(3.6, 2.6, 3.2, (0, ysurf(0, 23.5) + 3, 23.5), 48)])
    base = base_body()
    lg = legs()
    tip = toe_tip()
    pd = pads()
    return C, [("base", base - lg, "main"), ("legs", lg - tip, "main"), ("toes", (lg ^ tip) - pd, "white"),
               ("pads", pd ^ lg, "pink"), ("cap", cap - nub, "main"), ("cap_w", capw - nub, "white"), ("tail", nub, "main")]


def orange_cat():
    C = dict(main="#F28C33", dark="#C55A17", white="#FBF6EE")
    cap = cap_shell()
    # ลายสลิดแนวนอนบนก้น (ไม่ทับร่องกลาง)
    bands = M.batch_boolean([box(60, 30, 1.9, (0, -10, z)) for z in (8.0, 13.0, 18.0, 23.0)], m.OpType.Add)
    bands = bands - box(5.0, 40, 40, (0, -10, 15)) - ell(20, 40, 6, (0, -10, 15))
    cap, capd = inlay(cap, bands, cap_core())
    # หางยาวม้วนเป็นตะขอตามขอบแก้มก้นขวา
    path = [(0.0, 18.5), (2.0, 22.0), (6.0, 23.6), (10.5, 23.2), (14.2, 20.6), (16.0, 16.0), (15.6, 11.0), (13.0, 7.4)]
    rads = [2.9, 2.8, 2.8, 2.7, 2.6, 2.6, 2.5, 2.5]
    out = [0.9, 1.2, 1.4, 1.5, 1.5, 1.5, 1.5, 1.4]
    tail = ridge(path, rads, out)
    tipball = M.sphere(4.6, 48).translate([14.6, ysurf(14.6, 8.6) - 1, 8.6])
    tail_tip = tail ^ tipball
    tail_main = tail - tipball
    base = base_body()
    lg = legs()
    # ลายสลิดพาดหลังบนตัวฐาน
    bstripe = M.batch_boolean([box(60, 2.0, 40, (0, y, 40)) for y in (5.0, 10.0, 15.0)], m.OpType.Add)
    base_m, base_d = inlay(base - lg, bstripe)
    tip = toe_tip()
    return C, [("base", base_m, "main"), ("base_d", base_d, "dark"), ("legs", lg - tip, "main"), ("toes", lg ^ tip, "white"),
               ("cap", cap - tail, "main"), ("stripes", capd - tail, "dark"), ("tail", tail_main, "main"), ("tail_tip", tail_tip, "dark")]


def shiba():
    C = dict(main="#D8732C", cream="#F7E6C8")
    cap = cap_shell()
    ura = ell(23, 30, 7.0, (0, -10, 3.0))                         # urajiro ครีมใต้ก้น
    cap, capc = inlay(cap, ura, cap_core())
    # หางม้วนวงบนสะโพก (ทอรัสฝังครึ่ง + ฮัลล์เข้าเนื้อ = ไม่ลอย)
    R, r, zc = 5.4, 2.9, 20.8
    yc = ysurf(0, zc) - 0.6
    ring = M.revolve(m.CrossSection.circle(r, 48).translate([R, 0]), 72).rotate([90, 0, 0])
    tor = ring.translate([0, yc, zc]) + ring.translate([0, yc + 2.5, zc])
    disc = M.cylinder(r * 2, R - 0.3, R - 0.3, 64).rotate([90, 0, 0]).translate([0, yc + r, zc])
    tail_in = (disc - ring.translate([0, yc, zc])) ^ half(M.cube([60, 60, 60], True), "y", lo=yc - 0.6)
    tail_in = tail_in - cap
    base = base_body()
    lg = legs()
    inner = M.batch_boolean([ell(5.0, 9, 6, (sx * 10.5, -3, 1.0), 48) for sx in (-1, 1)], m.OpType.Add)
    return C, [("base", base - lg, "main"), ("legs", lg - inner, "main"), ("legs_c", lg ^ inner, "cream"),
               ("cap", cap - tor, "main"), ("ura", capc - tor, "cream"), ("tail", tor - cap, "main"), ("tail_in", tail_in, "cream")]


def bunny():
    C = dict(main="#CDB49A", white="#FBF7F1", pink="#F2A7B0")
    cap = cap_shell()
    base = base_body()
    lg = legs(long=True)
    tip = toe_tip(long=True)
    pd = pads(long=True)
    # หางปอมปอม: ทรงกลมต่อแท่งเข้าเนื้อ (ไม่มี undercut ตอนพิมพ์ก้นหงาย)
    zc = 17.0
    yc = ysurf(0, zc) - 1.4
    pom = M.batch_hull([M.sphere(5.6, 64).translate([0, yc, zc]), M.sphere(5.6, 64).translate([0, yc + 5, zc])])
    pom = pom + M.batch_hull([M.sphere(3.4, 48).translate([2.6, yc - 1.6, zc + 2.6]), M.sphere(3.4, 48).translate([2.6, yc + 3, zc + 2.6])])
    pom = pom + M.batch_hull([M.sphere(3.2, 48).translate([-3.0, yc - 1.2, zc - 2.2]), M.sphere(3.2, 48).translate([-3.0, yc + 3, zc - 2.2])])
    return C, [("base", base - lg, "main"), ("legs", lg - tip, "main"), ("toes", (lg ^ tip) - pd, "white"),
               ("pads", pd ^ lg, "pink"), ("cap", cap - pom, "main"), ("tail", pom - cap, "white")]


ANIMALS = {"corgi": corgi, "orange_cat": orange_cat, "shiba": shiba, "bunny": bunny}


def switch_dummy():
    """สวิตช์ MX จำลองหยาบ ๆ (เพื่อภาพตัดเท่านั้น)"""
    q = PL + PLATE_T
    bot = rbox_y(14.0, 14.0, PL, q + 5.0, 0.5)
    lip = rbox_y(15.4, 15.4, PL, PL - 1.0, 0.5)
    top = M.batch_hull([rbox_y(15.0, 15.0, PL - 1.0, PL - 1.4, 0.5), rbox_y(11.4, 11.0, 0.4, 0.0, 1.5)])
    pins = M.cylinder(3.3, 0.75, 0.75, 16).rotate([-90, 0, 0]).translate([-3.8, q + 5.0, SZ + 2.5]) + \
        M.cylinder(3.3, 0.75, 0.75, 16).rotate([-90, 0, 0]).translate([2.5, q + 5.0, SZ + 5.0]) + \
        M.cylinder(3.0, 2.0, 2.0, 24).rotate([-90, 0, 0]).translate([0, q + 5.0, SZ])
    housing = bot + lip + top + pins
    stem = box(4.0, 3.6, 1.2, (0, -1.8, SZ)) + box(1.2, 3.6, 4.0, (0, -1.8, SZ)) + \
        M.cylinder(0.6, 2.8, 2.8, 32).rotate([90, 0, 0]).translate([0, 0.3, SZ])
    return housing, stem


def to_json(man):
    mesh = man.to_mesh()
    vp = mesh.vert_properties[:, :3]
    return {"pos": [round(float(v), 3) for v in vp.flatten()], "idx": [int(i) for i in mesh.tri_verts.flatten()]}


CAPNAMES = ("cap", "stripes", "tail", "ura")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    summary = {}
    for name, fn in ANIMALS.items():
        C, parts = fn()
        parts = [(n, p, c) for n, p, c in parts if not p.is_empty()]
        bb = None
        for _, p, _ in parts:
            b = p.bounding_box()
            bb = b if bb is None else tuple(min(bb[i], b[i]) for i in range(3)) + tuple(max(bb[i], b[i]) for i in range(3, 6))
        vc = sum(p.volume() for n, p, _ in parts if n.startswith(CAPNAMES)) / 1000
        vb = sum(p.volume() for n, p, _ in parts if not n.startswith(CAPNAMES)) / 1000
        summary[name] = {"size_WxDxH_mm": [round(bb[3] - bb[0], 1), round(bb[4] - bb[1], 1), round(bb[5] - bb[2], 1)],
                         "vol_base_cm3": round(vb, 2), "vol_cap_cm3": round(vc, 2), "colors": sorted(set(C[c] for _, _, c in parts)),
                         "genus_ok": all(p.status() == m.Error.NoError for _, p, _ in parts)}
        js = {"parts": [dict(name=n, color=C[c], kind=("cap" if n.startswith(CAPNAMES) else "base"), **to_json(p)) for n, p, c in parts]}
        json.dump(js, open(f"{out}/{name}.json", "w"))
        if name == "corgi":
            housing, stem = switch_dummy()
            sec = []
            for n, p, c in parts + [("switch", housing, None), ("stem", stem, None)]:
                col = C[c] if c else ("#4a4f57" if n == "switch" else "#d23b3b")
                q = p.trim_by_plane([1, 0, 0], 0)
                if not q.is_empty():
                    sec.append(dict(name=n, color=col, kind=("cap" if n.startswith(CAPNAMES) else "base"), **to_json(q)))
            json.dump({"parts": sec}, open(f"{out}/section.json", "w"))
    json.dump(summary, open(f"{out}/summary.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False))
