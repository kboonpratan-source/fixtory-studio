// ทดสอบตัวคำนวณค่าคอมขั้นบันได: node tools/test_commission.js
const fs=require('fs'),vm=require('vm'),path=require('path');
const ctx={window:{},Intl,Date,Math,Number,String,Array,Object,Infinity,isNaN,console};ctx.globalThis=ctx.window;
vm.createContext(ctx);
for(const f of ['pgroup.js','commission.js'])vm.runInContext(fs.readFileSync(path.join(__dirname,'..',f),'utf8'),ctx);
const {FxComm}=ctx.window;let fail=0;
const eq=(name,got,want)=>{const ok=got===want;if(!ok)fail++;console.log((ok?'✓':'✗')+' '+name+' → '+got+(ok?'':' (ต้องได้ '+want+')'))};
const row=(price,extra)=>Object.assign({no:'FX1',d:'2027-01-10T05:00:00Z',sale:'ploy',pay:'จ่ายแล้ว',status:'จัดส่งแล้ว',product:'NAME POP',price},extra||{});
// เคสที่ PM กำหนด
for(const [b,w] of [[4000,400],[8000,860],[12000,1400]])eq('ม.ค. 2570 ยอด '+b,FxComm.calc([row(b)],'2027-01').total,w);
// ขอบขั้น
eq('ยอด 5,000 พอดี = ขั้น 2',FxComm.calc([row(5000)],'2027-01').tier,1);
eq('ยอด 5,000 ค่าคอม',FxComm.calc([row(5000)],'2027-01').total,500);
eq('ยอด 10,000 ค่าคอม',FxComm.calc([row(10000)],'2027-01').total,1100);
eq('ยอด 4,000 ขาดอีก',FxComm.calc([row(4000)],'2027-01').toNext,1000);
eq('ยอด 8,000 ขาดอีก',FxComm.calc([row(8000)],'2027-01').toNext,2000);
eq('ยอด 12,000 ขาดอีก (ขั้นสุดท้าย)',FxComm.calc([row(12000)],'2027-01').toNext,0);
// เดือนก่อน ม.ค. 2570 = 10% เดิม
eq('ธ.ค. 2569 ยอด 12,000 = 10%',FxComm.calc([row(12000)],'2026-12').total,1200);
eq('ธ.ค. 2569 ยอด 8,000 = 10%',FxComm.calc([row(8000)],'2026-12').total,800);
// รายการยกเว้น: 10% คงที่ ไม่นับขึ้นขั้น
const c=FxComm.calc([row(4900),row(35,{product:'Alphabet Clicker ตัวเดียว'}),row(49,{product:'Fixtory Letter',detail:'MN1. ...'}),row(99,{product:'กรอบสวิตช์ไฟแบบคันโยก'})],'2027-01');
eq('ยกเว้น: ยอดนับขั้นไม่รวมราคาพิเศษ',c.base,4900);eq('ยกเว้น: ยอดราคาพิเศษ',c.exc,183);eq('ยกเว้น: ยังอยู่ขั้น 1',c.tier,0);
eq('ยกเว้น: ค่าคอมรวม (490+18.3)',c.total,508);
eq('Letter ราคาปกติ ฿69 ไม่ใช่รายการยกเว้น',FxComm.exceptionOf(row(69,{product:'Fixtory Letter'})),null);
eq('เดือนเก่า: ราคาพิเศษก็ 10% เหมือนเดิม',FxComm.calc([row(35,{product:'Alphabet'})],'2026-12').exc,0);
// เดือนตามเวลาไทย: 31 ธ.ค. 2569 18:00 UTC = 1 ม.ค. 2570 01:00 น.
eq('เดือนตามเวลาไทย',FxComm.monthOf('2026-12-31T18:00:00Z'),'2027-01');
// จัดกลุ่ม + นับเฉพาะจ่ายแล้ว+จัดส่งแล้ว + หักส่วนที่จ่ายไปแล้ว
const G=FxComm.groupBySaleMonth([row(6000,{round:'2027-02-01'}),row(2000),row(3000,{status:'กำลังทำ'}),row(500,{pay:'รอโอน'}),row(100,{sale:''})]);
const g=G['ploy|2027-01'];eq('นับเฉพาะจ่ายแล้ว+จัดส่งแล้ว',g.ok.length,2);
const d=FxComm.due(g);eq('ค่าคอมทั้งเดือน 8,000',d.all.total,860);eq('จ่ายไปแล้ว (6,000)',d.paid,620);eq('ต้องโอนเพิ่ม',d.due,240);
console.log(fail?`\n${fail} ข้อไม่ผ่าน`:'\nผ่านทุกข้อ');process.exit(fail?1:0);
