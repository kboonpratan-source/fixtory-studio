const {chromium}=require('playwright');
(async()=>{
 const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const jobs=JSON.parse(process.argv[2]);
 for(const [q,out,w,h] of jobs){
  const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:1});
  p.on('console',m=>console.log('console:',m.text())); p.on('pageerror',e=>console.log('err:',e.message));
  await p.goto('http://localhost:8765/render_v2.html?'+q+`&w=${w}&h=${h}`);
  await p.waitForSelector('body[data-done]',{timeout:120000});
  await p.waitForTimeout(300);
  await p.screenshot({path:out});
  await p.close(); console.log('ok',out);
 }
 await b.close();
})();
