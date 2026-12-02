// Read-only browser audit: never visit real affiliate destinations or send analytics.
const {chromium,webkit}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const base='https://stusaurus.github.io/pet-cost-jp/';
const fixture=process.env.SYSTEM_SHEET_FIXTURE==='1';
const groups={deotoilet:'デオトイレ',nyantomo:'ニャンとも清潔トイレ'};
const specs={'4520699613443':['deotoilet',10,'standard'],'4520699677919':['deotoilet',20,'standard'],
 '4520699632291':['deotoilet',16,'multi'],'4901070575152':['nyantomo',12,'standard'],'4901070575176':['nyantomo',8,'multi']};
const pages=[''];
const root=path.resolve(__dirname,'..');
function verifyLink(link,jan){
 const u=new URL(link.href); assert.equal(u.protocol,'https:');
 assert.equal(link.id,jan); assert.equal(link.source,'marketplace_comparison');
 assert.equal(link.metric,'per_sheet'); assert.equal(link.category,'system-toilet-sheets');
 for(const rel of ['sponsored','nofollow','noopener']) assert(link.rel.split(/\s+/).includes(rel));
 assert.equal(link.target,'_blank');
 if(link.mall==='rakuten'){
  assert.equal(u.hostname,'hb.afl.rakuten.co.jp');
  const t=new URL(u.searchParams.get('pc'));
  assert.equal(t.protocol,'https:');assert.equal(t.hostname,'item.rakuten.co.jp');
  assert.match(t.pathname,/^\/[\w-]+\/[\w.-]+\/?$/);
 }else{
  assert.equal(link.mall,'yahoo'); assert.equal(u.hostname,'ck.jp.ap.valuecommerce.com');
  assert.equal(u.pathname,'/servlet/referral');
  for(const key of ['sid','pid']) assert.match(u.searchParams.get(key)||'',/^\d+$/);
  if(!fixture){assert.equal(u.searchParams.get('sid'),'3790024');assert.equal(u.searchParams.get('pid'),'892760229');}
  const t=new URL(u.searchParams.get('vc_url'));assert.equal(t.protocol,'https:');
  assert(['store.shopping.yahoo.co.jp','lohaco.yahoo.co.jp'].includes(t.hostname));
  assert(t.hostname==='store.shopping.yahoo.co.jp'?/^\/[\w-]+\/[\w.-]+\.html$/.test(t.pathname):/^\/store\/h-lohaco\/item\/[\w-]+\/?$/i.test(t.pathname));
 }
}
(async()=>{
 const results=[];
 for(const [browserName,engine] of Object.entries({chromium,webkit})){
  const browser=await engine.launch();
  try{
   for(const width of [320,390,1440]){
    const context=await browser.newContext({viewport:{width,height:900},locale:'ja-JP'});
    await context.addInitScript(()=>{window.__marketplaceEvents=[];window.addEventListener('DOMContentLoaded',()=>{
      window.gtag=(...args)=>window.__marketplaceEvents.push(args);
      document.addEventListener('click',e=>{if(e.target.closest('#system-sheet-marketplace a[data-affiliate-link]'))e.preventDefault();},true);
    });});
    await context.route('**/*',route=>{
      const u=new URL(route.request().url());
      if(fixture&&u.origin==='https://stusaurus.github.io'&&u.pathname.startsWith('/pet-cost-jp/')){
        const rel=u.pathname.slice('/pet-cost-jp/'.length);
        const f=path.resolve(root,'site',rel.endsWith('/')?rel+'index.html':rel);
        if(f.startsWith(path.join(root,'site')+path.sep)&&fs.existsSync(f)&&fs.statSync(f).isFile())return route.fulfill({path:f});
        return route.abort();
      }
      if(fixture&&u.hostname==='thumbnail.image.rakuten.co.jp'&&decodeURIComponent(u.pathname).startsWith('/@0_mall/fixture/')){
        return route.fulfill({contentType:'image/png',body:Buffer.from('iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAIAAACQkWg2AAAAKklEQVR42mN88vopAymAiYFEwAJnxVXl4Ve6qG0SOTaMahjVgAMwkpq8AasTCIljIzEdAAAAAElFTkSuQmCC','base64')});
      }
      if(!fixture&&u.origin==='https://stusaurus.github.io')return route.continue();
      return route.abort();
    });
    const expected=new Map();
    for(const suffix of pages){
     const page=await context.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
     const response=await page.goto(base+'categories/system-toilet-sheets/'+suffix+'?test=1',{waitUntil:'domcontentloaded'});
     assert.equal(response.status(),200);
     const cards=await page.locator('[data-system-sheet-jan]').evaluateAll(nodes=>nodes.map(n=>({
       jan:n.dataset.systemSheetJan,key:n.dataset.systemSheetJan,group:n.dataset.systemSheetGroup,variant:n.dataset.systemSheetVariant,count:Number(n.dataset.systemSheetCount),title:n.querySelector('h3').textContent,
       note:n.querySelector('.sheet-mall-note').textContent,
       offers:[...n.querySelectorAll('.sheet-mall-offer')].map(o=>{const a=o.querySelector('a[data-affiliate-link]');return {
        text:o.textContent,price:Number(o.querySelector('.sheet-mall-price').textContent.replace(/[^0-9]/g,'')),
        mall:a.dataset.merchant,href:a.href,rel:a.rel,target:a.target,id:a.dataset.itemId,
        category:a.dataset.categoryId,source:a.dataset.conversionSource,metric:a.dataset.metric,
        unit:Number(a.dataset.unitPrice),width:a.getBoundingClientRect().width,height:a.getBoundingClientRect().height};})})));
     if(!suffix)assert(cards.length>0,'No published comparison pairs; investigate fresh retrieval');
     else assert.deepEqual(cards.map(c=>c.key),[...expected.keys()].filter(j=>specs[j][0]===suffix.slice(0,-1)));
     if(fixture)assert.equal(cards.length,5);
     for(const c of cards){
      assert(specs[c.jan]&&specs[c.key],'Unknown sale specification');
      const [group,count,variant]=specs[c.key];
      assert.equal(c.group,group);assert.equal(c.variant,variant);assert.equal(c.count,count);
      assert(c.title.includes(groups[group]));assert(c.title.includes(count+'枚'));
      assert(c.title.includes(variant==='multi'?'複数ねこ用':'標準'));
      const card=page.locator('[data-system-sheet-jan="'+c.jan+'"]');
      const header=card.locator('.sheet-spec-header');
      assert.equal(await header.locator('.sheet-spec-quantity').getAttribute('aria-label'),'1セットの総枚数 '+c.count+'枚');
      assert((await header.locator('.sheet-spec-kind').textContent()).includes(groups[c.group]+'用 / '+(c.variant==='multi'?'複数ねこ用':'標準')));
      for(const price of await card.locator('.sheet-mall-price').all()){
       assert(await price.evaluate(el=>parseFloat(getComputedStyle(el).fontSize)>=19));
      }
      const images=header.locator('img[data-system-product-image]');
      assert(await images.count()<=1);
      if(fixture)assert.equal(await images.count(),c.variant==='multi'?0:1);
      if(await images.count()){
       const url=new URL(await images.first().getAttribute('src'));
       assert.equal(url.protocol,'https:');
       assert(['thumbnail.image.rakuten.co.jp','image.rakuten.co.jp'].includes(url.hostname));
       assert.equal(await images.first().getAttribute('loading'),'lazy');
       assert.equal(await images.first().getAttribute('width'),'128');
       if(fixture){
        await images.first().scrollIntoViewIfNeeded();
        await images.first().evaluate(img=>{img.loading='eager';});
        await page.waitForFunction(key=>{const img=document.querySelector('[data-system-sheet-jan="'+key+'"] img[data-system-product-image]');return img&&img.complete&&img.naturalWidth===16;},c.jan,{timeout:10000});
       }
      }
      assert.deepEqual(c.offers.map(o=>o.mall),['rakuten','yahoo']);
      for(const o of c.offers){verifyLink(o,c.key);assert(o.price>0);assert(Math.abs(o.unit-o.price/count)<=0.000051);
       assert(o.text.includes((o.price/count).toLocaleString('en-US',{minimumFractionDigits:1,maximumFractionDigits:1})+'円'));
       assert(o.width>0&&o.height>=44, 'Purchase target size '+o.mall+' '+o.width+' x '+o.height);if(o.text.includes('送料・条件は販売店で確認'))assert(o.text.includes('購入総額：送料未確定'));}
      const [a,b]=c.offers;
      assert(c.note.includes('送料差は未反映'));
      if(a.price===b.price)assert(c.note.includes('同額'));
      else assert(c.note.includes(Math.abs(a.price-b.price).toLocaleString('en-US')+'円低い'));
      if(!suffix){assert(!expected.has(c.key));expected.set(c.key,c.offers.map(o=>[o.mall,o.price,o.href]));}
      else assert.deepEqual(c.offers.map(o=>[o.mall,o.price,o.href]),expected.get(c.key));
     }
     if(cards.length){
      assert(await page.locator('#system-sheet-marketplace').isVisible(),'Comparison must be visible');
      assert.equal(await page.locator('[data-system-sheet-series] [data-system-sheet-jan]').count(),cards.length);
      for(const c of cards)assert.equal(await page.locator('[data-system-sheet-series="'+c.group+'"] [data-system-sheet-jan="'+c.jan+'"]').count(),1);
      assert.equal(await page.locator('nav a[href="#system-sheet-marketplace"]').count(),1);
      await page.locator('nav a[href="#system-sheet-marketplace"]').click();
      assert.equal(new URL(page.url()).hash,'#system-sheet-marketplace');
      assert(await page.locator('#system-sheet-marketplace a[href="https://developer.yahoo.co.jp/sitemap/"]').count()===1);
      for(const mall of ['rakuten','yahoo']){
       await page.locator('#system-sheet-marketplace a[data-merchant="'+mall+'"]').first().click();
       assert(await page.evaluate(m=>window.__marketplaceEvents.some(e=>e[0]==='event'&&e[1]==='affiliate_click'&&e[2]?.merchant===m&&e[2]?.category_id==='system-toilet-sheets'&&e[2]?.operator_test==='1'&&e[2]?.conversion_source==='marketplace_comparison'),mall));
      }
      if(width<700){
       const groupButtons=page.locator('[data-group-button]');
       if(await groupButtons.count()){
        const firstGroup=groupButtons.first();
        if(await firstGroup.getAttribute('aria-pressed')!=='true')await firstGroup.click();
       }
       const bar=page.locator('[data-mobile-best]');
       const ranking=page.locator('#product-ranking');
       await ranking.evaluate(el=>el.scrollIntoView({block:'start',behavior:'instant'}));
       await bar.waitFor({state:'visible'});
       assert.equal(await bar.locator('[data-mobile-best-link]').getAttribute('data-conversion-source'),'mobile_best_bar');
       const first=page.locator('#system-sheet-marketplace [data-system-sheet-jan]').first();
       await first.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}));
       await bar.waitFor({state:'hidden'});
       assert(await page.locator('.mobile-dock').isVisible());
      }
      const out=path.join(root,'audit-results','system-sheet',browserName);fs.mkdirSync(out,{recursive:true});
      await page.locator('#system-sheet-marketplace').screenshot({path:path.join(out,(suffix.replace('/','')||'all')+'-'+width+'.png')});
      if(fixture){
       const image=page.locator('#system-sheet-marketplace img[data-system-product-image]').first();
       if(await image.count()){
        const failed='https://thumbnail.image.rakuten.co.jp/@0_mall/fixture/failed.png';
        await page.route(failed,route=>route.abort());
        await image.evaluate((img,src)=>{img.loading='eager';img.src=src;},failed);
        const figure=image.locator('..');
        await figure.locator('.sheet-spec-image-unavailable').waitFor({state:'visible'});
        assert.equal(await figure.getAttribute('data-image-unavailable'),'1');
        assert(await image.isHidden());
        assert(await figure.locator('figcaption').isHidden());
        const product=image.locator('xpath=ancestor::article[1]');
        assert(await product.locator('h3').isVisible());
        assert.equal(await product.locator('a[data-affiliate-link]:visible').count(),2);
        assert.equal(await figure.locator('.sheet-spec-image-unavailable').count(),1);
        await product.screenshot({path:path.join(out,'image-failure-'+(suffix.replace('/','')||'all')+'-'+width+'.png')});
       }
      }
     }
     assert.equal(errors.length,0);assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),'Horizontal overflow');
     results.push({browser:browserName,width,page:suffix||'all',pairs:cards.length});
     await page.close();
    }
    await context.close();
   }
  }finally{await browser.close();}
 }
 console.log('SYSTEM_SHEET_AUDIT '+JSON.stringify(results));
})().catch(e=>{console.error(e.message);process.exitCode=1});
