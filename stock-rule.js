// กฎสถานะสต๊อก ใช้ร่วมกัน: stock.html (การ์ด + กราฟ) และ admin.html (ตัวเลขที่เมนูสต๊อก)
// ── ปรับค่าตรงนี้ที่เดียว: เหลือ 1 ถึงเท่านี้ = ใกล้หมด · 0 หรือติดลบ = หมด · มากกว่านี้ = พอขาย ──
const LOW=3;
const stockLevel=n=>typeof n!=='number'||isNaN(n)?'blank':n<=0?'out':n<=LOW?'low':'ok';
// 1 รายการ = ตัวอักษร 1 ตัวในสีหนึ่งของชุดหนึ่ง หรือสายคล้อง 1 แบบ · blank = ยังไม่ได้ใส่จำนวน (ไม่นับในการ์ดใด)
function stockGroups(d){
  const g={out:[],low:[],ok:[],blank:[]},add=x=>g[stockLevel(x.n)].push(x);
  (d.sets||[]).forEach(s=>s.rows.forEach(r=>s.colors.forEach((c,i)=>add({k:r.k,color:c,set:s.name,n:r.n[i]}))));
  ((d.straps||{}).rows||[]).forEach(r=>add({k:r.k,strap:true,n:r.n}));
  ['out','low','ok'].forEach(k=>g[k].sort((a,b)=>a.n-b.n));
  return g;
}
