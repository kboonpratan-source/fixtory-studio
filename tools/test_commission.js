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
// AU 22 ธ.ค.: ไม่มีรายการยกเว้นแล้ว — ทุกสินค้านับยอดและได้ตามขั้น
eq('ไม่มีรายการยกเว้น',ctx.window.FX_COMM.EXCEPTIONS.length,0);
const c=FxComm.calc([row(4900),row(35,{product:'Alphabet Clicker ตัวเดียว'}),row(49,{product:'Fixtory Letter',detail:'MN1. ...'}),row(99,{product:'กรอบสวิตช์ไฟแบบคันโยก',detail:'ราคาส่ง'})],'2027-01');
eq('Alphabet/Letter/กรอบสวิตช์/ราคาส่ง นับยอดปกติ',c.base,5083);eq('ไม่มียอดราคาพิเศษ',c.exc,0);eq('ขึ้นขั้น 2 ได้',c.tier,1);
eq('ค่าคอม 500 + 83×12% = 509.96 → 510',c.total,510);
eq('Alphabet ฿35 ไม่ใช่ข้อยกเว้น',FxComm.exceptionOf(row(35,{product:'Alphabet Clicker'})),null);
// AU 22 ธ.ค.: Alphabet Clicker เปลี่ยนชื่อเป็น ABC Clicker — แถวชื่อเก่า/ใหม่/แถวเก่าช่องสินค้าว่าง ต้องได้กลุ่มเดียวกันและแสดงชื่อใหม่
const W=ctx.window,KCROWS=[{product:'Alphabet Clicker'},{product:'ABC Clicker'},{product:'',col:'Pastel',letters:['A:ฟ้า']},{product:'',detail:'รหัส KC1.p14v.FIX.012'}];
for(const r of KCROWS){eq('กลุ่ม keycap: '+JSON.stringify(r),W.pgroupOf(r),'keycap');eq('ชื่อที่แสดง: '+JSON.stringify(r),W.pnameOf(r),'ABC Clicker')}
eq('ชื่อกลุ่ม',W.PGROUP_NAME.keycap,'ABC Clicker');
eq('Fixtory Letter สลักชื่อ ABC ไม่ปนกลุ่ม keycap',W.pgroupOf({product:'Fixtory Letter',detail:'ชื่อ "ABC Clicker"'}),'letter');
for(const m of ['2026-12','2027-01'])eq('ค่าคอมชื่อเก่า = ชื่อใหม่ '+m,FxComm.calc([row(8000,{product:'ABC Clicker'})],m).total,FxComm.calc([row(8000,{product:'Alphabet Clicker'})],m).total);
// กฎเดียวกันใน review.html และ tools/sold_count.py
const read=f=>fs.readFileSync(path.join(__dirname,'..',f),'utf8');
const rv=new RegExp(read('review.html').match(/\[\/([^\/]*)\/i,'keycap'\]/)[1],'i'),sc=new RegExp(read('tools/sold_count.py').match(/\('keycap', r'([^']*)'\)/)[1],'i');
for(const n of ['Alphabet Clicker','ABC Clicker']){eq('review.html จับ '+n,rv.test(n),true);eq('sold_count.py จับ '+n,sc.test(n),true)}
// ขวดยา: ไม่นับยอด ไม่มีค่าคอม (หักออกจากแถวก่อนคิด)
const os=(price,detail,product)=>row(price,{product:product||'ปลอกขวดยาดมลูกกลิ้ง ใส่ชื่อ',detail});
eq('ปลอกขวด ฿129 + ขวด ฿65 (คำใหม่ "+ ขวดยา ฿65") → ค่าขวด',FxComm.bottleOf(os(194,'ปลอกขวดยาดมลูกกลิ้ง ใส่ชื่อ (ขวดลูกกลิ้ง 8 ซีซี ทรงยาว) · ... + ขวดยา ฿65 ยาน้ำมันตราวังว่าน + แถมจี้ดอกไม้ (สีสุ่ม) · รหัส OS2.l.1234.AOM.b')),65);
const cb=FxComm.calc([os(194,'... + ขวดยา ฿65 ... · รหัส OS2.l.1234.AOM.b')],'2027-01');
eq('แถวปลอกขวด ฿129 + ขวด ฿65 นับยอด',cb.base,129);eq('ค่าขวดแยกไว้ (ไม่นับยอด)',cb.bottle,65);eq('ยอดขายรวมยังเป็น 194',cb.sales,194);eq('ค่าคอม = 10% ของ 129 เท่านั้น',cb.total,13);
eq('ออเดอร์เก่า (+ ขวดยี่ห้อ · รหัส .b) ขวด 8 ซีซี',FxComm.bottleOf(os(194,'(ขวดลูกกลิ้ง 8 ซีซี ทรงยาว) + ขวดยาน้ำมันตราวังว่าน ชนิดลูกกลิ้ง 8 ซีซี + แถมจี้ดอกไม้ (สีสุ่ม) · รหัส OS2.l.1234.AOM.b')),65);
eq('ออเดอร์เก่า ขวด 5 ซีซี ฿161',FxComm.bottleOf(os(161,'(ขวดลูกกลิ้ง 5 ซีซี) + ขวดพิมเสนน้ำ · รหัส OS2.m.1234.AB.b','ปลอกยาดมลูกกลิ้ง ใส่ชื่อ · ขวด 5 ซีซี')),42);
eq('ออเดอร์เก่า ขวดเตี้ย ฿134 (จับจากราคา ไม่มีรายละเอียด)',FxComm.bottleOf(os(134,'','ปลอกขวดยาเตี้ย ใส่ชื่อ · ขวด 3 ซีซี')),25);
eq('ปลอกขวดไม่รับขวด ฿129 → ไม่หัก',FxComm.bottleOf(os(129,'(ขวดลูกกลิ้ง 8 ซีซี ทรงยาว) + แถมจี้ดอกไม้ (สีสุ่ม) · รหัส OS2.l.1234.AOM')),0);
eq('สินค้าอื่นไม่หัก',FxComm.bottleOf(row(194,{product:'NAME POP'})),0);
eq('ขวดยา: เดือนเก่า (ธ.ค.) คง 10% ทั้งแถว',FxComm.calc([os(194,'+ ขวดยา ฿65')],'2026-12').total,19);
const mix=FxComm.calc([row(4900),os(194,'+ ขวดยา ฿65')],'2027-01');
eq('ขวดไม่ช่วยขึ้นขั้น: 4,900 + ปลอก 129 = 5,029',mix.base,5029);eq('ค่าคอม 500 + 29×12% = 503.48 → 503',mix.total,503);
// เดือนตามเวลาไทย: 31 ธ.ค. 2569 18:00 UTC = 1 ม.ค. 2570 01:00 น.
eq('เดือนตามเวลาไทย',FxComm.monthOf('2026-12-31T18:00:00Z'),'2027-01');
// จัดกลุ่ม + นับเฉพาะจ่ายแล้ว+จัดส่งแล้ว + หักส่วนที่จ่ายไปแล้ว
const G=FxComm.groupBySaleMonth([row(6000,{round:'2027-02-01'}),row(2000),row(3000,{status:'กำลังทำ'}),row(500,{pay:'รอโอน'}),row(100,{sale:''})]);
const g=G['ploy|2027-01'];eq('นับเฉพาะจ่ายแล้ว+จัดส่งแล้ว',g.ok.length,2);
const d=FxComm.due(g);eq('ค่าคอมทั้งเดือน 8,000',d.all.total,860);eq('จ่ายไปแล้ว (6,000)',d.paid,620);eq('ต้องโอนเพิ่ม',d.due,240);
// ตารางหลังร้าน "ยอดรายเดือนต่อตัวแทน": ออเดอร์ไม่จ่ายค่าคอม (เช่น FX011) ค่าคอม 0 · ยอดขายยังโชว์ · ไม่ดันขั้น · ตรงกับ due/settle
const NC={round:'ไม่จ่ายค่าคอม (ตกลงกันแล้ว)'};
for(const m of ['2026-12','2027-01']){
  const day={d:m+'-10T05:00:00Z'},grp=l=>FxComm.groupBySaleMonth(l)['ploy|'+m],only=FxComm.monthRow(grp([row(500,Object.assign({no:'FX011'},NC,day))]));
  eq('ตาราง '+m+': มีแต่ออเดอร์ไม่จ่ายค่าคอม → ค่าคอม',only.c.total,0);eq('ตาราง '+m+': ยอดขายยังแสดง',only.noComm,500);
  const g2=grp([row(4900,day),row(3000,Object.assign({},NC,day)),row(700,Object.assign({status:'กำลังทำ'},NC,day))]),r=FxComm.monthRow(g2);
  eq('ตาราง '+m+': ปนกัน ค่าคอมเฉพาะ 4,900',r.c.total,490);eq('ตาราง '+m+': ไม่ดันขั้น',r.c.tier,0);eq('ตาราง '+m+': ยอดไม่จ่ายค่าคอม (เฉพาะจ่ายแล้ว+ส่งแล้ว)',r.noComm,3000);
  eq('ตาราง '+m+': ตรงกับต้องโอนรอบนี้',r.c.total,FxComm.payables(g2.rows,m).reduce((a,o)=>a+o.due,0));
  eq('ตาราง '+m+': ตรงกับการ์ดหน้ายอดขายตัวแทน',r.c.total,FxComm.pendingSummary(g2.rows,new Date(m+'-20T05:00:00Z')).pending);
}
const plain=FxComm.monthRow(g);eq('ตาราง: ไม่มีออเดอร์แบบนี้ ค่าเท่าเดิม',plain.c.total+' '+plain.noComm,'860 0');
// ── รอโอน / โอนแล้ว / สะสม (การ์ดบนหน้ายอดขายตัวแทน) + วันจ่าย ──
const NOWD=new Date('2026-12-23T05:00:00Z'),nov={d:'2026-11-20T05:00:00Z'},dec={d:'2026-12-16T05:00:00Z'},jan=new Date('2027-01-20T05:00:00Z');
const P=(name,rows,now,want)=>{const p=FxComm.pendingSummary(rows,now);eq(name,[p.pending,p.paid,p.total,p.months.map(x=>x.month+':'+x.due).join(' ')].join(' | '),want.join(' | '));return p};
const p1=P('พ.ย. 1,030 + ธ.ค. 119',[row(1030,nov),row(119,dec)],NOWD,[115,0,115,'2026-11:103 2026-12:12']);
eq('กำกับประมาณการ',p1.estimate,true);eq('วันจ่ายรอบหน้า',p1.date,'2027-01-04');
P('ธ.ค. 2,183',[row(2183,dec)],NOWD,[218,0,218,'2026-12:218']);
P('โอนแล้ว 1,480',[row(1480,Object.assign({round:'2026-12-01'},nov))],NOWD,[0,148,148,'']);
P('โอนแล้ว 1,480 + รอโอน 2,183',[row(1480,Object.assign({round:'2026-12-01'},nov)),row(2183,dec)],NOWD,[218,148,366,'2026-12:218']);
for(const x of [dec,{d:'2027-01-10T05:00:00Z'}])P('แถวไม่จ่ายค่าคอม '+x.d.slice(0,7),[row(500,Object.assign({round:'ไม่จ่ายค่าคอม (ตกลงกันแล้ว)'},x))],jan,[0,0,0,'']);
P('เดือนแบบขั้นโอนบางส่วน 6,000 + 2,000',[row(6000,{round:'2027-02-01'}),row(2000)],jan,[240,620,860,'2027-01:240']);
P('ไม่มีออเดอร์',[],NOWD,[0,0,0,'']);
P('ยังไม่จ่าย/ยังไม่ส่ง ไม่นับ',[row(900,Object.assign({pay:'รอโอน'},dec)),row(900,Object.assign({status:'กำลังทำ'},dec))],NOWD,[0,0,0,'']);
// 1–4 ม.ค. ก่อนโอน: รอบหน้า = ยอดที่ปิดแล้วเท่านั้น · ยอด ม.ค. แยกไว้รอบถัดไป
const mixed=[row(1030,nov),row(119,dec),row(1000,{d:'2027-01-02T05:00:00Z'})];
const p2=P('2 ม.ค. ก่อนวันจ่าย',mixed,new Date('2027-01-02T06:00:00Z'),[115,0,115,'2026-11:103 2026-12:12']);
eq('ไม่ใช่ประมาณการ',p2.estimate,false);eq('วันจ่าย',p2.date,'2027-01-04');eq('ยอด ม.ค. รอบถัดไป',p2.later.due+' '+p2.later.date,'100 2027-02-01');
eq('4 ม.ค. (วันจ่าย) ยังเป็นรอบนี้',FxComm.pendingSummary(mixed,new Date('2027-01-04T16:59:00Z')).date,'2027-01-04');
eq('5 ม.ค. ยอดค้างไปรอบถัดไป',FxComm.pendingSummary(mixed,new Date('2027-01-04T17:01:00Z')).date,'2027-02-01');
// ปัดเศษ: ยอดรวมต้องเท่าหน้าค่าคอมหลังร้านเสมอ (งวดเก่ารวมก้อนแล้วปัดครั้งเดียว)
const rd=[row(1035,nov),row(115,dec)],pr=FxComm.pendingSummary(rd,new Date('2027-01-02T06:00:00Z'));
eq('ปัดเศษรวม = หน้าหลังร้าน',pr.pending,FxComm.payables(rd,'2026-12').reduce((a,o)=>a+o.due,0));eq('ผลรวมรายเดือน = ยอดเด่น',pr.months.reduce((a,x)=>a+x.due,0),pr.pending);
for(const [m,w] of [['2026-11','2026-12-01'],['2026-12','2027-01-04'],['2027-01','2027-02-01'],['2027-04','2027-05-05'],['2027-07','2027-08-02']])eq('วันจ่ายของยอด '+m,FxComm.payday(m),w);
eq('ข้อความวันจ่าย',FxComm.dayLabel('2027-01-04'),'จันทร์ 4 ม.ค. 2570');
console.log(fail?`\n${fail} ข้อไม่ผ่าน`:'\nผ่านทุกข้อ');process.exit(fail?1:0);
