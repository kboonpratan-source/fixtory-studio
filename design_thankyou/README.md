# การ์ดขอบคุณแนบในพัสดุ · V1 (Fixtory Design · 20 ธ.ค. 2026)

| ไฟล์ | ใช้ทำอะไร |
|---|---|
| `fixtory_thankyou_V1_bw_100x150_203dpi.png` | เครื่องพิมพ์ฉลากความร้อน 203 dpi (799×1199 px) ใบ 100×150 เดียวกับฉลาก TikTok · ขาวดำ 1-bit ไม่มีเทา |
| `fixtory_thankyou_V1_bw_100x150_300dpi.png` | เครื่องพิมพ์ความร้อน 300 dpi (1181×1772 px) |
| `fixtory_thankyou_V1_bw_100x150_203dpi_wordingB.png` | ข้อความแบบ B (ทางเลือก) 203 dpi |
| `fixtory_thankyou_V1_color_100x150_bleed3mm.pdf` | ส่งร้านพิมพ์กระดาษแข็ง · 106×156 มม. (ตัดเหลือ 100×150) · ตัวอักษรเวกเตอร์ ฝังฟอนต์ครบ |
| `fixtory_thankyou_V1_preview.png` | ภาพพรีวิว (ไม่ใช่ไฟล์พิมพ์) |
| `fixtory_thankyou_V1_build.py` | สคริปต์สร้างไฟล์ (ต้องวางโฟลเดอร์ `fonts/` ข้างไฟล์) |

- QR TikTok/Facebook คัดลอกตารางโมดูลจาก `cat/qr-tiktok.png` / `cat/qr-facebook.png` ตรง ๆ (ไม่ได้สร้างใหม่) ปลายทางตรงกับโปสเตอร์บนเว็บและ socials ในแคตตาล็อก
- QR กว้าง ~25 มม. · ตัวอักษรเล็กสุด 8.5pt
- ไม่มี QR รีวิวบนการ์ด: `review.html` ต้องมี `?o=FX…&t=…` ของแต่ละออเดอร์ ลิงก์เปล่าจะขึ้นหน้า "ลิงก์ไม่ครบ" — การ์ดจึงชี้ไปที่ QR รีวิวบนใบปะหน้า (labels.html) แทน

## V2 (20 ธ.ค. 2026) — การ์ดต้นฉบับของ AU + QR แคตตาล็อก

AU เปลี่ยนแผน: ใช้การ์ดที่ร้านใช้อยู่ (branch `ref/thankyou-au-original` 8952c28) เพิ่ม QR แคตตาล็อกอย่างเดียว · ไฟล์ V1 ด้านบนเก็บไว้เฉย ๆ

- `Fixtory_Thank_You_V2_A4_4up.pdf` — A4 การ์ด 4 ใบ 90×135 มม. ตำแหน่งและ crop mark เหมือนต้นฉบับทุกจุด (เปลี่ยนแค่รูปการ์ดที่ฝังใน PDF แบบ lossless)
- `Fixtory_Thank_You_V2_card_1024x1536.png` — การ์ดใบเดียว
- `Fixtory_Thank_You_V2_preview_before_after.png` — เทียบก่อน/หลัง
- `Fixtory_Thank_You_V2_build.py` — สคริปต์สร้าง (ต้นฉบับ + ฟอนต์ Prompt SemiBold)

ที่แก้: ในกล่อง "สแกนเพื่อติดตามร้าน" ลบป้าย "@ fixtory.studio" + ลูกศร + เส้นแสง แล้ววาง QR ที่ 3 → https://fixtory-studio.pages.dev/catalog
กรอบขาว 236×218 px + QR 29×29 โมดูล 174 px (เท่า TikTok/Facebook) ระยะห่างเท่ากัน + เส้นคั่น + ป้าย "แคตตาล็อก"
พิกเซลนอกพื้นที่ x640–945, y719–969 ไม่เปลี่ยน · QR TikTok/Facebook ไม่แตะ
