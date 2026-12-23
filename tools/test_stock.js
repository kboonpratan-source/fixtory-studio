// ทดสอบ StockView.gs คู่กับ TierCommission.gs ทั้ง 2 ลำดับการโหลดไฟล์: node tools/test_stock.js (ข้อมูลแต่ง)
const fs=require('fs'),vm=require('vm'),path=require('path');let fail=0;
const eq=(n,g,w)=>{const ok=JSON.stringify(g)===JSON.stringify(w);if(!ok)fail++;console.log((ok?'✓':'✗')+' '+n+(ok?'':' → '+JSON.stringify(g)+' (ต้องได้ '+JSON.stringify(w)+')'))};
const read=f=>fs.readFileSync(path.join(__dirname,f),'utf8');
const TABS={
  'Keycap Stock - Pastel':[['','ฟ้า','ชมพู ',''],['A',10,3,''],['หัวใจ',0,-1,''],['Total',10,2,'']],
  'Keycap Stock - Dark mode':[['','ฟ้า','น้ำตาล'],['A','',9],['Total',0,9]],
  'Strap Stock':[['แบบ','คงเหลือ'],['ฟ้า / ขาว',4],['ดำ / ชมพู',0],['Total',4]],
  'Orders':[['วันที่','เลขที่ออเดอร์','Sale/ตัวแทนขาย','ราคารวม (ตัวเลข)','สถานะ','สถานะการชำระเงิน'],['2027-01-05','FX1','ploy',100,'ใหม่','รอโอน']]};
let writes=0;
const sheet=n=>new Proxy({getDataRange:()=>({getValues:()=>TABS[n].map(r=>r.slice())}),getSheetId:()=>n.length},{get:(o,k)=>k in o?o[k]:()=>{writes++;throw Error('เรียกคำสั่งนอกเหนือจากการอ่าน: '+String(k))}});
function load(files){
  const out=t=>({t,setMimeType(){return this}});
  const c={ContentService:{createTextOutput:out,MimeType:{JSON:1}},Session:{getScriptTimeZone:()=>'Asia/Bangkok'},Utilities:{},console,
    SpreadsheetApp:{getActiveSpreadsheet:()=>({getSheetByName:n=>TABS[n]?sheet(n):null,getActiveSheet:()=>sheet('Orders')})}};
  vm.createContext(c);
  vm.runInContext("const ADMIN_KEY='test-key';function doGet(e){return ContentService.createTextOutput('ORIG:'+JSON.stringify(e&&e.parameter||null))}",c);
  files.forEach(f=>vm.runInContext(read(f),c));
  return p=>{c.__e=p===undefined?undefined:{parameter:p};return vm.runInContext('doGet(__e)',c).t};
}
const S='StockView.gs',T='TierCommission.gs';
for(const [n,files] of [['Stock→Tier',[S,T]],['Tier→Stock',[T,S]],['Stock อย่างเดียว',[S]],['วางซ้ำ',[S,T,S,T]]]){
  const get=load(files),r=JSON.parse(get({stock:'1',key:'test-key'}));
  eq(n+': อ่านได้',[r.result,r.stock],['success',1]);
  eq(n+': ข้าม Total + คอลัมน์ว่าง + ตัดช่องว่างหัวสี',r.sets[0],{name:'Pastel',gid:21,colors:['ฟ้า','ชมพู'],rows:[{k:'A',n:[10,3]},{k:'หัวใจ',n:[0,-1]}]});
  eq(n+': ช่องว่าง = null',r.sets[1].rows[0].n,[null,9]);
  eq(n+': สายคล้อง',r.straps.rows,[{k:'ฟ้า / ขาว',n:4},{k:'ดำ / ชมพู',n:0}]);
  eq(n+': แจ้งแท็บที่หาย',r.missing,['Keycap Stock - Polar White']);
  for(const key of ['ผิด','',undefined]){const b=JSON.parse(get({stock:'1',key}));eq(n+': รหัส '+key+' ไม่ได้ข้อมูล',[b.result,b.code,b.sets],['error','key',undefined])}
  if(files.includes(T)){eq(n+': ?tier ยังทำงาน',JSON.parse(get({tier:'1',all:'1',key:'test-key'})).rows.length,1);eq(n+': ?tier&sale',JSON.parse(get({tier:'1',sale:'ploy'})).result,'success')}
  eq(n+': อื่น ๆ ส่งต่อ doGet เดิม',get({dash:'1',key:'x'}),'ORIG:{"dash":"1","key":"x"}');
  eq(n+': ไม่มีพารามิเตอร์',get(undefined),'ORIG:null');
}
eq('ไม่มีคำสั่งเขียนชีต',writes,0);
console.log(fail?`\n${fail} ข้อไม่ผ่าน`:'\nผ่านทุกข้อ');process.exit(fail?1:0);
