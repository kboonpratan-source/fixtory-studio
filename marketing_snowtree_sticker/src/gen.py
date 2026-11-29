"""Fixtory · Snowflake Tree DIY — สติกเกอร์ฝากล่อง Ø60 มม. + ปิดถุง Ø30 มม. (3 แบบ A/B/C)
สร้าง SVG ต้นฉบับ (ตัวอักษรแปลงเป็น path แล้ว) + แผ่น A4 (ART / CUT / PROOF) + PDF + PNG 300 dpi
รัน: python3 gen.py   (ต้องมี rsvg-convert, fontTools, pypdf)"""
import json, math, os, subprocess
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from pypdf import PdfWriter, PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..'))
BLEED = 2.0
MONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
LORA_I = '/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf'

# ---------------------------------------------------------------- fonts → paths
_fc = {}
def font(path, wght):
    k = (path, wght)
    if k not in _fc:
        f = TTFont(path)
        if 'fvar' in f:
            f = instantiateVariableFont(f, {'wght': wght})
        _fc[k] = f
    return _fc[k]

def text_d(fnt, text, size, x, y, anchor='middle', track=0.0):
    """ตัวอักษร → path d (หน่วย มม.) size = em, track = em fraction"""
    gs = fnt.getGlyphSet(); cmap = fnt.getBestCmap(); upm = fnt['head'].unitsPerEm
    s = size / upm
    names = [cmap[ord(c)] for c in text]
    adv = [fnt['hmtx'][n][0] * s + track * size for n in names]
    W = sum(adv) - track * size
    cx = x - (W / 2 if anchor == 'middle' else (W if anchor == 'end' else 0))
    out = []
    for n, a in zip(names, adv):
        pen = SVGPathPen(gs)
        gs[n].draw(TransformPen(pen, (s, 0, 0, -s, cx, y)))
        out.append(pen.getCommands()); cx += a
    return ' '.join(out)

def text_width(fnt, text, size, track=0.0):
    cmap = fnt.getBestCmap(); upm = fnt['head'].unitsPerEm
    return sum(fnt['hmtx'][cmap[ord(c)]][0] * size / upm + track * size for c in text) - track * size

def cap_to_em(fnt, cap):
    return cap * fnt['head'].unitsPerEm / fnt['OS/2'].sCapHeight

def arc_text(fnt, text, size, R, center_deg, track=0.0, inside=False):
    """ตัวอักษรตามวงกลม. inside=False: อ่านตามเข็ม (ฐานอยู่ที่ R หัวชี้ออก)
    inside=True: อ่านทวนเข็ม ด้านล่างวง (ฐานที่ R หัวชี้เข้าศูนย์กลาง)"""
    gs = fnt.getGlyphSet(); cmap = fnt.getBestCmap(); upm = fnt['head'].unitsPerEm
    s = size / upm
    names = [cmap[ord(c)] for c in text]
    adv = [fnt['hmtx'][n][0] * s for n in names]
    L = sum(adv) + track * size * (len(adv) - 1)
    pos = -L / 2; out = []
    for n, a in zip(names, adv):
        mid = pos + a / 2
        if not inside:
            th = math.radians(center_deg) + mid / R; rot = th + math.pi / 2
        else:
            th = math.radians(center_deg) - mid / R; rot = th - math.pi / 2
        px, py = R * math.cos(th), R * math.sin(th)
        c, si = math.cos(rot), math.sin(rot)
        # glyph local: x' = (gx*s - a/2), y' = -gy*s  → rotate → translate
        # fontTools affine (xx, xy, yx, yy, dx, dy): x' = xx*x + yx*y + dx
        t = (s * c, s * si, s * si, -s * c, px - c * a / 2, py - si * a / 2)
        pen = SVGPathPen(gs)
        gs[n].draw(TransformPen(pen, t))
        out.append(pen.getCommands())
        pos += a + track * size
    return ' '.join(out), L

# ---------------------------------------------------------------- logo (trace จาก icons/icon-512.png)
LOGO = json.load(open(os.path.join(HERE, 'logo_paths.json')))
def logo(cx, cy, h, mono=None):
    s = h / LOGO['h']; w = LOGO['w'] * s
    g = f'<g transform="translate({cx - w/2:.3f},{cy - h/2:.3f}) scale({s:.5f})">'
    order = sorted(LOGO['paths'], key=lambda p: p['color'] == '#c97a53')  # หน้าบนวาดทีหลัง
    for p in order:
        col = mono or p['color']
        g += f'<path d="{p["d"]}" fill="{col}" fill-rule="evenodd" stroke="{col}" stroke-width="0.9" stroke-linejoin="round"/>'
    return g + '</g>'

# ---------------------------------------------------------------- เกล็ดหิมะ 6 แฉก (เส้นเรียบ ออกแบบเอง)
def snowflake(cx, cy, r, sw, col, rot=0):
    d = []
    for k in range(6):
        a = math.radians(rot - 90 + 60 * k)
        ux, uy = math.cos(a), math.sin(a)
        def P(t, off_deg=0, l=0):
            bx, by = cx + ux * r * t, cy + uy * r * t
            if not l: return bx, by
            b = a + math.radians(off_deg)
            return bx + math.cos(b) * r * l, by + math.sin(b) * r * l
        x0, y0 = P(0.2); x1, y1 = P(1.0)
        d.append(f'M{x0:.3f},{y0:.3f} L{x1:.3f},{y1:.3f}')
        for t, l in ((0.42, 0.30), (0.70, 0.20)):
            bx, by = P(t)
            for off in (-45, 45):
                ex, ey = P(t, off, l)
                d.append(f'M{bx:.3f},{by:.3f} L{ex:.3f},{ey:.3f}')
    # ห้าเหลี่ยม→หกเหลี่ยมเล็กตรงกลาง
    hx = [(cx + 0.2 * r * math.cos(math.radians(rot - 60 + 60 * k)), cy + 0.2 * r * math.sin(math.radians(rot - 60 + 60 * k))) for k in range(6)]
    d.append('M' + ' L'.join(f'{x:.3f},{y:.3f}' for x, y in hx) + 'Z')
    return f'<path d="{" ".join(d)}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'

def ring(r, sw, col):
    return f'<circle cx="0" cy="0" r="{r}" fill="none" stroke="{col}" stroke-width="{sw}"/>'
def tpath(d, col):
    return f'<path d="{d}" fill="{col}"/>'

# ---------------------------------------------------------------- 3 แบบ
M6 = font(MONT, 600); M7 = font(MONT, 700); M5 = font(MONT, 500); LI = font(LORA_I, 500)
STY = {
    'A': dict(name='A · ทองบนดำ', bg='#161616', ink='#C9A45C', logo='#C9A45C'),
    'B': dict(name='B · ขาวบนแดง', bg='#A3202B', ink='#FFFFFF', logo='#FFFFFF'),
    'C': dict(name='C · ตราประทับครีมคราฟต์', bg='#EBDCC0', ink='#4A2C20', logo=None),
}

def big(k):
    st = STY[k]; ink = st['ink']; R = 30
    g = [f'<circle cx="0" cy="0" r="{R + BLEED}" fill="{st["bg"]}"/>']
    if k == 'A':
        g += [ring(28.2, 0.6, ink), ring(26.9, 0.22, ink)]
        g.append(logo(0, -8.2, 16.5, st['logo']))
        g.append(tpath(text_d(M6, 'FIXTORY', cap_to_em(M6, 3.3), 0, 6.6, track=0.26), ink))
        g.append(tpath(text_d(LI, 'Merry Christmas', 5.4, 0, 13.8), ink))
        g.append(tpath(text_d(M5, 'fixtory.studio', cap_to_em(M5, 1.55), 0, 19.6, track=0.10), ink))
        for (x, y, r) in ((-15.5, -13, 2.3), (15.5, -13, 2.3), (-20.5, -3.5, 1.5), (20.5, -3.5, 1.5), (-10.5, -20.5, 1.3), (10.5, -20.5, 1.3)):
            g.append(snowflake(x, y, r, 0.32 if r > 2 else 0.26, ink))
    elif k == 'B':
        g += [ring(28.2, 0.5, ink)]
        g.append(snowflake(0, 0, 15.2, 1.45, ink, rot=0))
        cap = 3.5; em = cap_to_em(M7, cap)
        d, _ = arc_text(M7, 'FIXTORY', em, 21.9, -90, track=0.30)
        g.append(tpath(d, ink))
        cap2 = 2.75; em2 = cap_to_em(M6, cap2)
        d, _ = arc_text(M6, 'Snowflake Tree DIY', em2, 21.9 + cap2 + 0.35, 90, track=0.06, inside=True)
        g.append(tpath(d, ink))
        for ang in (0, 180):
            x = 23.6 * math.cos(math.radians(ang))
            g.append(f'<circle cx="{x:.3f}" cy="0" r="0.7" fill="{ink}"/>')
    else:  # C seal
        g += [ring(28.3, 0.75, ink), ring(27.2, 0.22, ink), ring(20.4, 0.5, ink)]
        txt = 'FIXTORY · HANDMADE IN BANGKOK · 3D PRINTED · '
        Rb = 22.5; cap = 3.35; em = cap_to_em(M6, cap)
        # ปรับระยะห่างตัวอักษรให้เต็มรอบวงพอดี
        n = len(txt); w0 = text_width(M6, txt, em) + 0  # รวมช่องว่างท้าย
        track = (2 * math.pi * Rb - w0) / (em * n)
        wF = text_width(M6, 'FIXTORY', em, track)
        d, _ = arc_text(M6, txt, em, Rb, 90 - math.degrees(wF / 2 / Rb), track=track)
        g.append(tpath(d, ink))
        g.append(logo(0, -0.6, 19.5, None))
        for x in (-10.2, 10.2):
            g.append(snowflake(x, 5.5, 1.9, 0.3, ink))
    return '\n'.join(g)

def small(k):
    st = STY[k]; ink = st['ink']; R = 15
    g = [f'<circle cx="0" cy="0" r="{R + BLEED}" fill="{st["bg"]}"/>']
    g.append(ring(13.4, 0.42 if k != 'C' else 0.55, ink))
    if k == 'A': g.append(ring(12.6, 0.15, ink))
    g.append(snowflake(0, -9.1, 1.9, 0.28, ink))
    g.append(logo(0, -1.4, 9.6, st['logo']))
    g.append(tpath(text_d(M7, 'FIXTORY', cap_to_em(M7, 2.15), 0, 8.4, track=0.13), ink))
    return '\n'.join(g)

CUT = '#EC008C'  # spot "CutContour"
def svg_doc(w, h, body, extra_ns=True):
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" '
            f'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
            f'width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">\n{body}\n</svg>\n')

def layer(label, body):
    return f'<g id="{label}" inkscape:groupmode="layer" inkscape:label="{label}">\n{body}\n</g>'

def single_svg(k, size):
    R = size / 2; W = size + 2 * BLEED; c = W / 2
    art = big(k) if size == 60 else small(k)
    body = layer('ART', f'<g transform="translate({c},{c})">{art}</g>')
    body += '\n' + layer('CutContour', f'<circle cx="{c}" cy="{c}" r="{R}" fill="none" stroke="{CUT}" stroke-width="0.1"/>')
    return svg_doc(W, W, body)

# A4: 3×3 ดวง 60 มม. (pitch 66) + 2×5 ดวง 30 มม. (pitch 36)
def positions():
    P = []
    for r in range(3):
        for c in range(3):
            P.append((39 + 66 * c, 39 + 66 * r, 60))
    for r in range(2):
        for c in range(5):
            P.append((33 + 36 * c, 225 + 36 * r, 30))
    return P

def sheet_svg(k, mode):
    arts = {60: big(k), 30: small(k)}
    a, cut, lab = [], [], []
    for x, y, s in positions():
        a.append(f'<g transform="translate({x},{y})">{arts[s]}</g>')
        cut.append(f'<circle cx="{x}" cy="{y}" r="{s/2}" fill="none" stroke="{CUT}" stroke-width="{0.1 if mode!="proof" else 0.25}"/>')
    body = ''
    if mode in ('art', 'proof', 'layers'):
        body += layer('ART', '\n'.join(a))
    if mode in ('cut', 'proof', 'layers'):
        body += '\n' + layer('CutContour', '\n'.join(cut))
    if mode == 'proof':
        info = f'FIXTORY Snowflake Tree sticker {k} - PROOF (p1 = ART, p2 = CutContour only, p3 = proof) - 60mm x9 + 30mm x10 - bleed 2mm - A4'
        body += '\n' + layer('INFO', tpath(text_d(M5, info, 2.6, 105, 292), '#888888'))
    return svg_doc(210, 297, body)

def run(*a):
    subprocess.run(a, check=True)

if __name__ == '__main__':
    os.makedirs(f'{OUT}/svg', exist_ok=True); os.makedirs(f'{OUT}/print', exist_ok=True)
    tmp = os.path.join(OUT, 'print', '_tmp'); os.makedirs(tmp, exist_ok=True)
    for k in 'ABC':
        for s, nm in ((60, 'lid_60mm'), (30, 'bag_30mm')):
            open(f'{OUT}/svg/sticker_{k}_{nm}.svg', 'w').write(single_svg(k, s))
        open(f'{OUT}/svg/sheet_{k}_A4_layers.svg', 'w').write(sheet_svg(k, 'layers'))
        pdfw = PdfWriter()
        for mode in ('art', 'cut', 'proof'):
            sp = f'{tmp}/{k}_{mode}.svg'; pp = f'{tmp}/{k}_{mode}.pdf'
            open(sp, 'w').write(sheet_svg(k, mode))
            run('rsvg-convert', '-f', 'pdf', '-o', pp, sp)
            pdfw.append(PdfReader(pp))
        pdfw.write(f'{OUT}/print/sticker_{k}_A4_print.pdf')
        # PNG 300 dpi ของแผ่นงานศิลป์ (ไว้ส่งร้านที่รับไฟล์ภาพ)
        run('rsvg-convert', '-w', '2480', '-h', '3508', '-b', 'white', '-o', f'{OUT}/print/sticker_{k}_A4_art_300dpi.png', f'{tmp}/{k}_art.svg')
        # พรีวิวดวงเดี่ยว (ไว้ใช้ทำม็อกอัป)
        for s, nm in ((60, 'lid_60mm'), (30, 'bag_30mm')):
            px = round((s + 2 * BLEED) / 25.4 * 600)
            W = s + 2 * BLEED; art = big(k) if s == 60 else small(k)
            open(f'{tmp}/{k}_{nm}_art.svg', 'w').write(svg_doc(W, W, f'<g transform="translate({W/2},{W/2})">{art}</g>'))
            run('rsvg-convert', '-w', str(px), '-h', str(px), '-o', f'{tmp}/{k}_{nm}.png', f'{tmp}/{k}_{nm}_art.svg')
    print('done')
