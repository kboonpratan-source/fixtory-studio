// ทดสอบ ReviewVideo.gs กับ Apps Script จำลอง (ข้อมูลแต่งทั้งหมด): node tools/test_review_video.js [ที่อยู่ StockView.gs]
// Reviews.gs ในนี้เป็นตัวจำลองตามสัญญาคำขอ/คำตอบที่หน้าเว็บใช้ ไม่ใช่โค้ดจริงของร้าน
const fs=require('fs'),vm=require('vm'),path=require('path'),crypto=require('crypto');
const HEAD=['ID','เวลา','เลขที่ออเดอร์','รหัสสินค้า','สินค้า','ชื่อที่แสดง','ดาว','ข้อความ','รูป','สถานะ','ตอบกลับจากร้าน'];
const FAKE_CODE=`
const ADMIN_KEY='test-key';
function out_(o){return ContentService.createTextOutput(JSON.stringify(o)).setMimeType('json')}
function doGet(e){return ContentService.createTextOutput('running')}
function doPost(e){ /*LINE*/ var d=JSON.parse(e.postData.contents);var r=rvRoute_(d);if(r)return r;NEW_ORDERS.push(d);return out_({result:'success',orderNumber:'FX999'})}`;
const FAKE_REVIEWS=`
function rvSh_(){return SpreadsheetApp.getActiveSpreadsheet().getSheetByName('รีวิว')}
function rvRoute_(d){return {rvOrder:rvOrder_,rvSubmit:rvSubmit_,rvAdmin:rvAdmin_,rvSet:rvSet_,rvDelete:rvDelete_,rvPublic:rvPublic_}[d.action]?({rvOrder:rvOrder_,rvSubmit:rvSubmit_,rvAdmin:rvAdmin_,rvSet:rvSet_,rvDelete:rvDelete_,rvPublic:rvPublic_}[d.action])(d):null}
function rvTok_(d){return ORDERS[d.o]&&ORDERS[d.o].t===d.t}
function rvRows_(){return rvSh_().getDataRange().getValues().slice(1).map(function(r,i){return{row:i+2,id:r[0],d:r[1],no:r[2],pid:r[3],product:r[4],nick:r[5],stars:r[6],text:r[7],imgs:r[8]?String(r[8]).split('\\n'):[],status:r[9],reply:r[10]||''}})}
function rvOrder_(d){if(!rvTok_(d))return out_({result:'error',code:'token',message:'ลิงก์รีวิวไม่ถูกต้อง'});return out_({result:'success',no:d.o,nick:'',items:ORDERS[d.o].items,reviews:rvRows_().filter(function(r){return r.no===d.o}).map(function(r){return{pid:r.pid,stars:r.stars,text:r.text,nick:r.nick,imgs:r.imgs,status:r.status}})})}
function rvSubmit_(d){if(!rvTok_(d))return out_({result:'error',code:'token',message:'ลิงก์รีวิวไม่ถูกต้อง'});var sh=rvSh_(),ex=rvRows_().filter(function(r){return r.no===d.o&&r.pid===d.pid})[0];
  var row=[ex?ex.id:'RV'+(++SEQ.n),ex?ex.d:new Date(1790000000000+SEQ.n*1000),d.o,d.pid,d.product,d.nick,d.stars,d.text,(d.keepImgs||[]).concat((d.photos||[]).map(function(p,i){return 'https://lh3.googleusercontent.com/d/mock'+i})).join('\\n'),'รออนุมัติ',ex?ex.reply:''];
  if(ex&&MODE.reappend){sh.deleteRow(ex.row);sh.appendRow(row)}else if(ex)sh.getRange(ex.row,1,1,row.length).setValues([row]);else sh.appendRow(row);return out_({result:'success'})}
function rvAdmin_(d){if(d.key!==ADMIN_KEY)return out_({result:'error',message:'รหัสไม่ถูกต้อง'});return out_({result:'success',reviews:rvRows_()})}
function rvSet_(d){if(d.key!==ADMIN_KEY)return out_({result:'error',message:'รหัสไม่ถูกต้อง'});var x=rvRows_().filter(function(r){return r.id===d.id})[0];if(d.status)rvSh_().getRange(x.row,10).setValue(d.status);if(d.reply!==undefined)rvSh_().getRange(x.row,11).setValue(d.reply);return out_({result:'success'})}
function rvDelete_(d){if(d.key!==ADMIN_KEY)return out_({result:'error',message:'รหัสไม่ถูกต้อง'});var x=rvRows_().filter(function(r){return r.id===d.id})[0];rvSh_().deleteRow(x.row);return out_({result:'success'})}
function rvPublic_(){return out_({result:'success',reviews:rvRows_().filter(function(r){return r.status==='แสดง'}).map(function(r){var o={pid:r.pid,nick:r.nick,stars:r.stars,text:r.text,imgs:r.imgs,d:r.d,reply:r.reply};if(MODE.publicId)o.id=r.id;return o})})}`;
const dir=__dirname,read=f=>fs.readFileSync(f,'utf8');
const stockPath=process.argv[2]||path.join(dir,'StockView.gs');
const LIB={Code:FAKE_CODE,Reviews:FAKE_REVIEWS,Tier:read(path.join(dir,'TierCommission.gs')),Video:read(path.join(dir,'ReviewVideo.gs'))};
if(fs.existsSync(stockPath))LIB.Stock=read(stockPath);

function world(order,opt){
  opt=opt||{};
  const sheets={'รีวิว':[HEAD.slice()]},files={},cache={},NEW_ORDERS=[];let fid=0;
  const mkSheet=n=>{const v=sheets[n];const w=()=>Math.max(...v.map(r=>{let k=r.length;while(k&&(r[k-1]===''||r[k-1]==null))k--;return k}));
    return{getLastRow:()=>v.length,getLastColumn:w,getMaxColumns:()=>26,insertColumnAfter(){},deleteRow:i=>{v.splice(i-1,1)},appendRow:r=>{v.push(r.slice())},
      getDataRange:()=>({getValues:()=>{const n=w();return v.map(r=>Array.from({length:n},(_,i)=>r[i]==null?'':r[i]))}}),
      getRange:(r,c)=>({setValue:x=>{v[r-1][c-1]=x},setValues:a=>a[0].forEach((x,i)=>{v[r-1][c-1+i]=x})})}};
  const A={ANYONE_WITH_LINK:'LINK',PRIVATE:'PRIVATE'},P={VIEW:'VIEW',NONE:'NONE',EDIT:'EDIT'};
  const mkBlob=(b,m,n)=>({getBytes:()=>Array.from(new Int8Array(Buffer.from(b))),getContentType:()=>m,name:n,_b:Buffer.from(b.length!==undefined&&!Buffer.isBuffer(b)?Int8Array.from(b).buffer:b)});
  const folder={createFile(bl){if(opt.driveFail)throw new Error('drive down');const id='FILE'+String(++fid).padStart(28,'0');files[id]={id,name:bl.name,blob:bl,share:'PRIVATE',at:new Date()};return DriveApp.getFileById(id)},
    searchFiles:()=>{const l=Object.values(files).filter(f=>/^fxrv-tmp-/.test(f.name));let i=0;return{hasNext:()=>i<l.length,next:()=>DriveApp.getFileById(l[i++].id)}}};
  const DriveApp={Access:A,Permission:P,getFoldersByName:()=>({hasNext:()=>true,next:()=>folder}),
    getFileById:id=>{const f=files[id];if(!f)throw new Error('no file');return{getId:()=>id,getName:()=>f.name,getSize:()=>f.blob._b.length,getBlob:()=>f.blob,getDateCreated:()=>f.at,setTrashed(){delete files[id]},getSharingAccess:()=>f.share,setSharing(a){f.share=a}}}};
  const g={console:{log(){},error(){}},JSON,NEW_ORDERS,SEQ:{n:0},MODE:opt.mode||{},ORDERS:{FX901:{t:'tok901',items:[{pid:'other',name:'ปลอกขวดยาดม ใส่ชื่อได้',detail:'ตัวอย่าง'},{pid:'keycap',name:'ABC Clicker',detail:'ตัวอย่าง'}]},FX902:{t:'tok902',items:[{pid:'keycap',name:'ABC Clicker',detail:''}]}},
    ContentService:{MimeType:{JSON:'json'},createTextOutput:s=>({s,setMimeType(){return this},getContent(){return this.s}})},
    SpreadsheetApp:{flush(){},getActiveSpreadsheet:()=>({getSheetByName:n=>sheets[n]?mkSheet(n):null})},DriveApp,
    LockService:{getScriptLock:()=>({waitLock(){if(g._l)throw new Error('nested lock');g._l=1},releaseLock(){g._l=0}})},
    CacheService:{getScriptCache:()=>({get:k=>cache[k]||null,put:(k,v)=>{if(v.length>1e5)throw new Error('cache too big');cache[k]=v}})},
    Utilities:{getUuid:()=>crypto.randomUUID(),base64Decode:s=>Array.from(new Int8Array(Buffer.from(s,'base64'))),base64Encode:b=>Buffer.from(Int8Array.from(b).buffer).toString('base64'),newBlob:(b,m,n)=>mkBlob(b,m,n)}};
  vm.createContext(g);
  for(const k of order){let c=LIB[k];if(!c)continue;if(k==='Code'&&opt.line)c=c.replace('/*LINE*/',"if (typeof fxRvPost_ === 'function' && !e.fxRv) return fxRvPost_(e, doPost);");vm.runInContext(c,g,{filename:k+'.gs'})}
  const post=d=>JSON.parse(vm.runInContext('doPost',g)({postData:{contents:JSON.stringify(d)}}).getContent());
  return{g,post,sheets,files,cache,NEW_ORDERS,get:p=>vm.runInContext('doGet',g)({parameter:p}).getContent()};
}
const clip=(n,brand)=>{const b=Buffer.alloc(n,7);b.writeUInt32BE(24,0);b.write('ftyp'+(brand||'isom'),4,'latin1');return b};
function upload(w,who,buf,extra){const a=w.post(Object.assign({action:'rvVideoStart',size:buf.length,sec:12},who,extra));if(a.result!=='success')return a;
  for(let i=0;i*a.chunk<buf.length;i++){const r=w.post({action:'rvVideoPart',up:a.up,i,b64:buf.subarray(i*a.chunk,(i+1)*a.chunk).toString('base64')});if(r.result!=='success')return r}
  return Object.assign(w.post({action:'rvVideoEnd',up:a.up}),{up:a.up})}
module.exports={world,upload,clip,HEAD};
if(require.main!==module)return;

let n=0,bad=0;const ok=(t,c,x)=>{n++;if(!c)bad++;console.log((c?'✓ ':'✗ ')+t+(c?'':'  '+JSON.stringify(x)))};
const perm=a=>a.length<2?[a]:a.flatMap((x,i)=>perm([...a.slice(0,i),...a.slice(i+1)]).map(p=>[x,...p]));
const K={o:'FX901',t:'tok901',pid:'oilsleeve',product:'ปลอกขวดยาดม ใส่ชื่อได้'},ADM={key:'test-key'},names=Object.keys(LIB);
const review=(w,x)=>w.post(Object.assign({action:'rvSubmit',stars:5,text:'ทดสอบ',nick:'ลูกค้าตัวอย่าง',keepImgs:[],photos:[]},K,x));

// ลำดับโหลดไฟล์ทุกแบบ
let r1=0,r2=0,all=perm(names),after=all.filter(p=>p.indexOf('Code')<p.indexOf('Video'));
const works=(p,o)=>{const w=world(p,o);review(w);const r=w.post({action:'rvOrder',o:'FX901',t:'tok901'}),u=upload(w,K,clip(100)),ord=w.post({customer:'x'});return r.videoOn&&u.result==='success'&&ord.orderNumber==='FX999'&&w.NEW_ORDERS.length===1&&r.reviews.length===1};
after.forEach(p=>{if(works(p))r1++});ok('โหลดหลัง Code.gs ทุกลำดับ ('+after.length+' แบบ) ใช้ได้โดยไม่แก้ไฟล์เดิม',r1===after.length,r1);
all.forEach(p=>{if(works(p,{line:true}))r2++});ok('เพิ่ม 1 บรรทัดใน doPost ใช้ได้ทุกลำดับ ('+all.length+' แบบ)',r2===all.length,r2);
{const w=world(['Code','Reviews','Tier','Stock','Video'].filter(x=>LIB[x]));ok('?tier=1 ยังตอบ JSON',/"result"/.test(w.get({tier:1})));if(LIB.Stock)ok('?stock=1 ยังตอบ JSON',/"stock"|รหัส/.test(w.get({stock:1})));ok('หน้า GET เดิมยังตอบ',w.get({})==='running')}
{const w=world(['Code','Reviews']);const r=w.post({action:'rvOrder',o:'FX901',t:'tok901'});ok('ยังไม่วางไฟล์: ไม่มี videoOn',r.result==='success'&&!r.videoOn)}

for(const mode of [{},{reappend:true},{publicId:true}]){
  const T=' ['+(Object.keys(mode)[0]||'แก้แถวเดิม')+']',w=world(['Code','Reviews','Video'],{mode}),V=()=>w.post({action:'rvAdmin',...ADM}).reviews.find(x=>x.no==='FX901'),pub=()=>w.post({action:'rvPublic'}).reviews,fl=()=>Object.values(w.files);
  ok('แนบก่อนมีรีวิว → ปฏิเสธ'+T,upload(w,K,clip(100)).code==='norow');
  review(w);const buf=clip(7*1048576+5,'qt  '),u=upload(w,K,buf);
  ok('ส่งคลิป 7 MB (3 ก้อน) สำเร็จ'+T,u.result==='success'&&u.video.state==='รอตรวจ',u);
  ok('เนื้อไฟล์ครบทุกไบต์ · ลบก้อนชั่วคราวแล้ว · ชื่อไฟล์ไม่มีเลขออเดอร์'+T,fl().length===1&&fl()[0].blob._b.equals(buf)&&/^fixtory-review-\w{8}\.mov$/.test(fl()[0].name),fl().map(f=>f.name));
  ok('คอลัมน์ "วิดีโอ" ต่อท้าย คอลัมน์เดิมไม่ขยับ'+T,JSON.stringify(w.sheets['รีวิว'][0])===JSON.stringify([...HEAD,'วิดีโอ']));
  ok('กด End ซ้ำไม่พัง'+T,w.post({action:'rvVideoEnd',up:u.up}).result==='success'&&fl().length===1);
  const id=V().id;
  w.post({action:'rvSet',...ADM,id,status:'แสดง'});
  ok('รีวิวแสดงแต่คลิปรอตรวจ → API สาธารณะไม่มีร่องรอยคลิป · ไฟล์ส่วนตัว'+T,pub().length===1&&!/video|drive|FILE0/.test(JSON.stringify(pub()))&&fl()[0].share==='PRIVATE');
  ok('ลูกค้าเห็นแค่สถานะ ไม่เห็นลิงก์'+T,!/FILE0|drive/.test(JSON.stringify(w.post({action:'rvOrder',o:'FX901',t:'tok901'}))));
  ok('รหัสผิด: ดู/แสดงคลิปไม่ได้'+T,w.post({action:'rvVideoGet',key:'x',id}).code==='key'&&w.post({action:'rvVideoSet',key:'x',id,state:'แสดง'}).code==='key'&&w.post({action:'rvVideoSet',id,state:'แสดง',o:K.o,t:K.t,pid:K.pid}).code==='key'&&w.post({action:'rvVideoGet',id,ticket:'zz'}).code==='key');
  {let a=[],tk='',N=1;for(let i=0;i<N;i++){const r=w.post(tk?{action:'rvVideoGet',ticket:tk,i}:{action:'rvVideoGet',...ADM,id,i});tk=r.ticket;N=r.n;a.push(Buffer.from(r.b64,'base64'))}ok('หลังร้านโหลดคลิปมาดูได้ครบ'+T,Buffer.concat(a).equals(buf))}
  w.post({action:'rvVideoSet',...ADM,id,state:'แสดง'});
  ok('อนุมัติคลิป → ขึ้น API + เปิดลิงก์'+T,pub()[0].video&&pub()[0].video.id===fl()[0].id&&fl()[0].share==='LINK');
  w.post({action:'rvVideoSet',...ADM,id,state:'ซ่อน'});
  ok('ซ่อนเฉพาะคลิป รีวิวยังอยู่ · ปิดลิงก์'+T,pub().length===1&&!pub()[0].video&&fl()[0].share==='PRIVATE');
  w.post({action:'rvVideoSet',...ADM,id,state:'แสดง'});review(w,{text:'แก้ข้อความ'});
  ok('ลูกค้าแก้รีวิว: คลิปไม่หาย · ระหว่างรอตรวจปิดลิงก์'+T,V().text==='แก้ข้อความ'&&V().video&&pub().length===0&&fl()[0].share==='PRIVATE',V());
  w.post({action:'rvSet',...ADM,id,status:'แสดง'});ok('อนุมัติซ้ำ → คลิปกลับมา'+T,!!pub()[0].video&&fl()[0].share==='LINK');
  const first=fl()[0].id;upload(w,K,clip(500));ok('เปลี่ยนคลิป: ลบไฟล์เก่า · คลิปใหม่ต้องรอตรวจ'+T,fl().length===1&&fl()[0].id!==first&&!pub()[0].video&&V().video.state==='รอตรวจ');
  ok('ลูกค้าลบคลิป รีวิวยังอยู่'+T,w.post({action:'rvVideoRemove',...K}).result==='success'&&!V().video&&fl().length===0&&pub().length===1);
  ok('ร้านแนบคลิปย้อนหลังด้วยรหัสร้าน'+T,upload(w,{...ADM,id},clip(300)).result==='success'&&V().video.state==='รอตรวจ');
  w.post({action:'rvDelete',...ADM,id});ok('ลบรีวิว → ลบไฟล์คลิป'+T,fl().length===0);
  ok('ไม่มีคำสั่งไหนหลุดไปเป็นออเดอร์ใหม่'+T,w.NEW_ORDERS.length===0);
}
{const w=world(['Code','Reviews','Video']);review(w);const st=x=>w.post({action:'rvVideoStart',size:100,sec:5,...K,...x});
  ok('โทเคนผิด',st({t:'bad'}).code==='token');ok('โทเคนของออเดอร์อื่น',st({t:'tok902'}).code==='token');ok('ไม่มีโทเคน',st({t:''}).code==='token');
  ok('ใหญ่เกิน 20 MB',st({size:20*1048576+1}).code==='size');ok('ยาวเกิน',st({sec:25}).code==='long');ok('20.5 วินาทียังรับ',st({sec:20.5}).result==='success');
  const part=(buf,size)=>{const a=st({size:size||buf.length});return w.post({action:'rvVideoPart',up:a.up,i:0,b64:buf.toString('base64')})};
  ok('ไฟล์ปลอม (html)',part(Buffer.from('<html><script>alert(1)</script></html>')).code==='type');ok('รูป HEIC',part(clip(64,'heic')).code==='type');ok('ไฟล์เสียง M4A',part(clip(64,'M4A ')).code==='type');
  ok('ส่งเกินขนาดที่แจ้ง',part(clip(5000),100).code==='part');ok('up มั่ว',w.post({action:'rvVideoPart',up:'x',i:0,b64:''}).code==='expired');
  const a=st({size:7*1048576});w.post({action:'rvVideoPart',up:a.up,i:0,b64:clip(3*1048576).toString('base64')});ok('ส่งไม่ครบก้อนแล้วจบ',w.post({action:'rvVideoEnd',up:a.up}).code==='part');
  ok('webm ผ่าน',upload(w,K,Buffer.concat([Buffer.from([0x1A,0x45,0xDF,0xA3]),Buffer.alloc(100)])).result==='success')}
{const w=world(['Code','Reviews','Video'],{driveFail:true});ok('Drive ล่ม: รีวิวยังส่งได้ คลิปแจ้งพลาด',review(w).result==='success'&&upload(w,K,clip(100)).message==='ส่งวิดีโอไม่สำเร็จ ลองอีกครั้ง'&&w.sheets['รีวิว'].length===2)}
{const w=world(['Code','Reviews','Video']);review(w);w.g.ORDERS.FX902.t='tok902';w.post({action:'rvSubmit',o:'FX902',t:'tok902',pid:'oilsleeve',product:'p',stars:5,text:'ทดสอบ',nick:'ลูกค้าตัวอย่าง'});
  upload(w,K,clip(100));w.post({action:'rvAdmin',...ADM}).reviews.forEach(x=>w.post({action:'rvSet',...ADM,id:x.id,status:'แสดง'}));w.post({action:'rvVideoSet',...ADM,id:'RV1',state:'แสดง'});
  const p=w.post({action:'rvPublic'}).reviews;ok('รีวิวหน้าตาเหมือนกัน 2 ออเดอร์: คลิปขึ้นถูกอันเดียว',p.filter(x=>x.video).length===1&&!!p[0].video,p)}
{const w=world(['Code','Reviews','Video']);vm.runInContext('rvVideoSetup()',w.g);ok('rvVideoSetup เพิ่มหัวคอลัมน์ และไม่ทิ้งไฟล์ทดสอบ',w.sheets['รีวิว'][0][11]==='วิดีโอ'&&Object.keys(w.files).length===0)}
console.log(bad?'\nไม่ผ่าน '+bad+'/'+n:'\nผ่านทั้งหมด '+n+' ข้อ');process.exit(bad?1:0);
