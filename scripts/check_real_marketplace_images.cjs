// Read-only diagnostic: retrieve published HTML and exact Rakuten listing
// images only. No retailer navigation, analytics, redirects or credentials.
const {chromium,webkit,request}=require('playwright');
const fs=require('node:fs'),path=require('node:path');
const {performance}=require('node:perf_hooks');
const base='https://stusaurus.github.io/pet-cost-jp/categories/';
const configs=[
 ['pet-sheets','#sheet-marketplace','[data-sheet-mall-key]','data-sheet-mall-key','[data-sheet-product-image]'],
 ['cat-litter','#litter-marketplace','[data-litter-mall-key]','data-litter-mall-key','[data-litter-product-image]'],
 ['system-toilet-sheets','#system-sheet-marketplace','[data-system-sheet-jan]','data-system-sheet-jan','[data-system-product-image]']
];
const out=path.resolve(__dirname,'../audit-results/marketplace/real-images');
fs.mkdirSync(out,{recursive:true});
const allowed=new Set(['thumbnail.image.rakuten.co.jp','image.rakuten.co.jp']);
function safeImage(value){
 try{
  const u=new URL(value);
  return u.protocol==='https:'&&allowed.has(u.hostname)&&!u.port&&!u.username&&!u.password&&!u.hash&&u.pathname!=='/'&&u.href===value;
 }catch{return false;}
}
(async()=>{
 const client=await request.newContext({timeout:10000});
 const pages=[],assets=new Map(),results=[];
 let failures=0;
 try{
  // Capture the current live HTML once and use the same snapshot in both engines.
  const parser=await chromium.launch();
  try{
   const blank=await parser.newPage();
   for(const [category,section,card,keyAttr,imgSel] of configs){
    const url=base+category+'/';
    const response=await client.get(url,{maxRedirects:0});
    if(!response.ok())throw Error(category+' HTML HTTP '+response.status());
    const html=await response.text();
    await response.dispose();
    const rows=await blank.evaluate(({html,section,card,keyAttr,imgSel})=>{
     const doc=new DOMParser().parseFromString(html,'text/html');
     const mount=doc.querySelector(section);
     return mount?[...mount.querySelectorAll(card)].map(c=>({
      key:c.getAttribute(keyAttr),images:[...c.querySelectorAll(imgSel)].map(i=>i.getAttribute('src'))
     })):[];
    },{html,section,card,keyAttr,imgSel});
    if(!rows.length)throw Error(category+' has no published comparison cards');
    pages.push({category,url,section,card,keyAttr,imgSel,html,rows});
    for(const row of rows){
     if(row.images.length!==1||!safeImage(row.images[0])){
      results.push({category,key:row.key,status:row.images.length===0?'missing-image':'invalid-image-reference'});
      failures++;continue;
     }
     const src=row.images[0];
     if(assets.has(src))continue;
     const start=performance.now();
     let record={ok:false};
     try{
      const r=await client.get(src,{maxRedirects:0,timeout:8000});
      const elapsedMs=Math.round(performance.now()-start);
      const mime=(r.headers()['content-type']||'').split(';')[0].trim().toLowerCase();
      const body=await r.body();
      record={ok:r.status()===200&&/^image\/(jpeg|png|webp|gif|avif)$/.test(mime)&&body.length>0&&body.length<=5*1024*1024,http:r.status(),mime,bytes:body.length,elapsedMs,body};
      await r.dispose();
     }catch{
      record={ok:false,error:'request-failed-or-timed-out',elapsedMs:Math.round(performance.now()-start)};
     }
     assets.set(src,record);
    }
   }
  }finally{await parser.close();}
  for(const [browserName,engine] of Object.entries({chromium,webkit})){
   const browser=await engine.launch();
   try{
    for(const p of pages){
     const context=await browser.newContext({viewport:{width:390,height:844},locale:'ja-JP',serviceWorkers:'block'});
     try{
      // Serve only the captured public document and the actual downloaded image
      // bytes. All GA, affiliate, other image and third-party requests are blocked.
      await context.route('**/*',route=>{
       const req=route.request(),url=req.url();
       if(req.resourceType()==='document'&&url===p.url)return route.fulfill({contentType:'text/html; charset=utf-8',body:p.html});
       const a=assets.get(url);
       if(req.resourceType()==='image'&&a?.ok)return route.fulfill({contentType:a.mime,body:a.body});
       return route.abort();
      });
      const page=await context.newPage();
      await page.goto(p.url,{waitUntil:'domcontentloaded',timeout:15000});
      const rendered=await page.locator(p.section+' '+p.card).evaluateAll(async(cards,{keyAttr,imgSel})=>{
       return Promise.all(cards.map(async c=>{
        const key=c.getAttribute(keyAttr),imgs=c.querySelectorAll(imgSel);
        if(imgs.length!==1)return {key,decoded:false,reason:'no-single-image'};
        const img=imgs[0],start=performance.now();
        img.loading='eager';
        let timer;
        try{
         await Promise.race([img.decode(),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('timeout')),8000);})]);
         return {key,decoded:img.complete&&img.naturalWidth>0&&img.naturalHeight>0,width:img.naturalWidth,height:img.naturalHeight,decodeWaitMs:Math.round(performance.now()-start)};
        }catch{return {key,decoded:false,reason:'decode-failed-or-timed-out'};}
        finally{clearTimeout(timer);}
       }));
      },{keyAttr:p.keyAttr,imgSel:p.imgSel});
      const byKey=new Map(rendered.map(r=>[r.key,r]));
      for(const row of p.rows){
       const src=row.images[0],a=assets.get(src),r=byKey.get(row.key);
       const {body,...network}=a||{};
       const ok=row.images.length===1&&safeImage(src)&&a?.ok&&r?.decoded;
       if(!ok)failures++;
       results.push({category:p.category,browser:browserName,key:row.key,status:ok?'decoded':'failed',network,render:r||null});
      }
      await page.locator(p.section).screenshot({path:path.join(out,p.category+'-'+browserName+'-390.png'),timeout:15000});
     }finally{await context.close();}
    }
   }finally{await browser.close();}
  }
 }finally{
  await client.dispose();
  const report={checkedAt:new Date().toISOString(),cards:pages.reduce((n,p)=>n+p.rows.length,0),uniqueImageUrls:assets.size,failures,results,notes:'HTTP timing measured by CI request client; decode wait uses captured real bytes, not end-user page-load time. Other network requests blocked.'};
  fs.writeFileSync(path.join(out,'report.json'),JSON.stringify(report,null,2));
  console.log('REAL_IMAGE_AUDIT '+JSON.stringify({cards:report.cards,uniqueImageUrls:report.uniqueImageUrls,failures,results:results.map(({category,browser,key,status,network,render})=>({category,browser,key,status,http:network?.http,ms:network?.elapsedMs,bytes:network?.bytes,width:render?.width,height:render?.height}))}));
 }
 if(failures)process.exitCode=1;
})().catch(e=>{console.error('Real image diagnostic failed:',e.message);process.exitCode=1;});
