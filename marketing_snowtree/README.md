# สื่อขาย ต้นคริสต์มาสเกล็ดหิมะ DIY มีไฟ LED (Fixtory Marketing · 29 พ.ย. 2569)

| ไฟล์ | ใช้ทำอะไร |
|---|---|
| `snowtree_poster_th.jpg` | โปสเตอร์โซเชียล 1080×1350 |
| `snowtree_poster_a4.pdf` | โปสเตอร์ A4 300 dpi สำหรับพิมพ์ตั้งบูท |
| `snowtree_howto_card.pdf` | การ์ดวิธีประกอบ A6 สองหน้า (หน้า 1 ขั้นตอนประกอบ 6 ขั้น · หน้า 2 วิธีถอดเก็บ + QR คลิป + ช่องทางร้าน + เครดิต) |
| `snowtree_tofrom_card.pdf` | ป้ายห้อย To/From 55×90 มม. 3 แบบ (แดง/เขียว/ขาว) แบบละ 3 ใบต่อ A4 มีเส้นตัด |
| `captions.md` | แคปชัน Facebook/IG · TikTok · Shopee |
| `video_script.md` | สคริปต์คลิปสั้น 15–30 วิ ให้ AU ถ่าย |
| `preview/` | PNG พรีวิวทุกไฟล์ |
| `src/` | สคริปต์สร้างไฟล์ (PIL + RAQM + ฟอนต์ Prompt) |

QR: สั่งซื้อ/คลิป → `https://fixtory.studio/shop-order.html?p=snowtree` · TikTok/Facebook ใช้ลิงก์เดียวกับ `switchframe_poster_th.jpg`
เครดิตบังคับ: "ออกแบบโดย JR 3D (Printables) · CC BY 4.0" (อยู่บนโปสเตอร์ทั้ง 2 ไฟล์ + การ์ดวิธีประกอบ)

รูปสินค้าบนโปสเตอร์เป็นรูปจริงจาก branch `ref/snowtree-photos` (48e61df) ครอป/ย่อเท่านั้น: ภาพหลัก = ref_1 · ช่องสี แดง = ref_2, เขียว = ref_3, ขาว = ref_1 (ครอปต้นขาว) · ชิ้นส่วน = ref_5 · ภาพประกอบบนการ์ดเป็นลายเส้นอธิบายขั้นตอน ไม่ใช่ภาพสินค้า

## สร้างใหม่
```
# ฟอนต์ Prompt (Google Fonts) ไว้ที่ ~/.fonts/prompt/ · pip: pillow(raqm) qrcode img2pdf
git show origin/ref/snowtree-photos:ref_snowtree/snowtree_ref_N.jpg > <dir>/snowtree_ref_N.jpg   # N=1..6
cd src && python3 poster.py <dir> .. && python3 howto_card.py .. && python3 tofrom_card.py ..
```

## ค้างรอ
- QR "ดูคลิปวิธีประกอบ" ชี้หน้าสั่งซื้อไว้ก่อน — รอคลิปจาก AU แล้วเปลี่ยน URL ใน `src/howto_card.py`
- ขั้นตอน "พันไฟ LED" ใส่ไว้หลังซ้อนชั้น (ตามรูปจริงที่ไฟอยู่บนกิ่งด้านนอก) — AU ช่วยยืนยันลำดับจริง
- ยังไม่มีรูปจริงของกล่องของขวัญ (ref_6 เป็นถุงแพ็ก) จึงไม่ได้ใส่รูปกล่องบนโปสเตอร์
