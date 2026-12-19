// Fixtory หลังร้าน: แปลงแถวออเดอร์จากชีต → ชื่อสินค้า + กลุ่มสินค้าแคตตาล็อก
// ใช้ร่วมกัน: orders.html · admin.html · insights.html (ชุดกฎเดียวกับ review.html PID_RULES)
// แก้บั๊ก 18 ธ.ค. 2569: เดิมทุกสินค้าที่ไม่ใช่พับชู่/Sip/คลิป ตกเป็น "Alphabet Clicker"
(function(g){
  // ลำดับ = ลำดับแสดงผล · ปลอกขวดยาดมทุกขนาด = กลุ่มเดียว
  const PGROUPS=[
    {id:'oilsleeve',name:'ปลอกขวดยาดม',re:/ปลอก(ขวด)?ยา|ยาดม|\bOS\d\./i},
    {id:'letter',name:'Fixtory Letter',re:/Fixtory Letter|\bMN\d\./i},
    {id:'switchframe',name:'กรอบสวิตช์ไฟ',re:/สวิตช์|\bSF\d\./i},
    {id:'namepop',name:'NAME POP',re:/NAME ?POP|\bNP\d\./i},
    {id:'xmasorn',name:"พวงกุญแจ X'mas",re:/X'?mas|\bXM\d\./i},
    {id:'snowtree',name:'ต้นคริสต์มาสเกล็ดหิมะ',re:/เกล็ดหิมะ|\bST\d\./i},
    {id:'phapchoo',name:'น้องพับชู่',re:/พับชู่|\bPC\d\./i},
    {id:'sip',name:'Sip Buddy',re:/Sip ?Buddy|\bSB\d\./i},
    {id:'keycap',name:'Alphabet Clicker',re:/Alphabet|คีย์แคป|\bKC\d\./i},
    {id:'clips',name:'คลิปหนีบเอกสาร',re:/คลิป|\bCL\d\./i},
    // Mini Snack Clicker (รหัส SN1 · 19 ธ.ค. 2569) — ชื่อมีคำว่า Clicker แต่ห้ามตกกลุ่ม Alphabet/keycap (ชื่อสินค้าตรวจก่อนรายละเอียด)
    {id:'snack',name:'Mini Snack Clicker',re:/Snack Clicker|ขนมจิ๋ว|\bSN\d\./i},
    {id:'other',name:'อื่น ๆ',re:null}
  ];
  const s=v=>String(v==null?'':v).trim();
  // แถวเก่าจากฟอร์ม keycap เดิม: ช่องสินค้าว่าง แต่มีตัวอักษร/สี หรือคอลเลกชัน
  const hasKeycapData=r=>!!((Array.isArray(r.letters)&&r.letters.length)||s(r.col)||s(r.kcCase));
  function pgroupOf(r){
    const p=s(r.product);
    // ดูชื่อสินค้าก่อน (รายละเอียดของสินค้าอื่นอาจมีคำว่า "คลิป"/"สวิตช์" ปน) แล้วค่อยดูรายละเอียด/รหัสแบบ
    if(p){for(const G of PGROUPS)if(G.re&&G.re.test(p))return G.id}
    const d=s(r.detail);
    if(d){for(const G of PGROUPS)if(G.re&&G.re.test(d))return G.id}
    if(!p&&hasKeycapData(r))return'keycap';
    return'other';
  }
  // ชื่อที่แสดง = ชื่อจากชีตตามจริง · ไม่มีชื่อ → แถว keycap เก่า = Alphabet Clicker · ไม่รู้จัก = "ไม่ระบุสินค้า" (ห้ามเดาเป็น keycap)
  function pnameOf(r){
    const p=s(r.product);if(p)return p;
    const id=pgroupOf(r);
    return id==='other'?'ไม่ระบุสินค้า':PGROUPS.find(G=>G.id===id).name;
  }
  g.PGROUPS=PGROUPS;g.pgroupOf=pgroupOf;g.pnameOf=pnameOf;
  g.PGROUP_NAME=Object.fromEntries(PGROUPS.map(G=>[G.id,G.name]));
})(window);
