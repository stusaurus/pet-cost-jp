// Read-only browser audit: never visit real affiliate destinations or send analytics.
const {chromium,webkit}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const base='https://stusaurus.github.io/pet-cost-jp/';
const fixture=process.env.SHEET_MARKETPLACE_FIXTURE==='1';
const groups={regular:'レギュラー',wide:'ワイド','super-wide':'スーパーワイド'};
const specs={'4520699667989':['regular',112],'4520699672143':['wide',54],
 '4520699676066':['super-wide',23],'4972316207571':['super-wide',36],
 '4972316207557':['regular',180],'4972316208264':['wide',50], '4520699672143-4pack':['wide',216],
 '4520699667989-4pack':['regular',448], '4520699672143-2pack':['wide',108], '4520699676066-4pack':['super-wide',92]};
const pages=['','regular/','wide/','super-wide/'];
const root=path.resolve(__dirname,'..');
function verifyLink(link,jan){
 const u=new URL(link.href); assert.equal(u.protocol,'https:');
 assert.equal(link.id,jan); assert.equal(link.source,'marketplace_comparison');
 assert.equal(link.metric,'per_sheet'); assert.equal(link.category,'pet-sheets');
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
      document.addEventListener('click',e=>{if(e.target.closest('#sheet-marketplace a[data-affiliate-link]'))e.preventDefault();},true);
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
     const response=await page.goto(base+'categories/pet-sheets/'+suffix+'?test=1',{waitUntil:'domcontentloaded'});
     assert.equal(response.status(),200);
     const cards=await page.locator('[data-sheet-marketplace-jan]').evaluateAll(nodes=>nodes.map(n=>({
       jan:n.dataset.sheetMarketplaceJan,key:n.dataset.sheetMallKey,packs:Number(n.dataset.sheetMallPacks),count:Number(n.dataset.sheetMallCount),title:n.querySelector('h3').textContent,
       note:n.querySelector('.sheet-mall-note').textContent,
       offers:[...n.querySelectorAll('.sheet-mall-offer')].map(o=>{const a=o.querySelector('a[data-affiliate-link]');return {
        text:o.textContent,price:Number(o.querySelector('.sheet-mall-price').textContent.replace(/[^0-9]/g,'')),
        mall:a.dataset.merchant,href:a.href,rel:a.rel,target:a.target,id:a.dataset.itemId,
        category:a.dataset.categoryId,source:a.dataset.conversionSource,metric:a.dataset.metric,
        unit:Number(a.dataset.unitPrice),width:a.getBoundingClientRect().width,height:a.getBoundingClientRect().height};})})));
     if(!suffix)assert(cards.length>0,'No published comparison pairs; investigate fresh retrieval');
     else assert.deepEqual(cards.map(c=>c.key),[...expected.keys()].filter(j=>specs[j][0]===suffix.slice(0,-1)));
     if(fixture)assert.equal(cards.length,!suffix?10:suffix==='wide/'?4:3);
     for(const c of cards){
      assert(specs[c.jan]&&specs[c.key],'Unknown sale specification');
      const [group,count]=specs[c.key];
      assert(Number.isInteger(c.packs)&&c.packs>=1&&c.packs<=12);
      assert.equal(c.key,c.packs===1?c.jan:c.jan+'-'+c.packs+'pack');
      assert.equal(count,specs[c.jan][1]*c.packs);
      assert.equal(c.count,count);
      assert(c.title.includes(groups[group]));assert(c.title.includes(count+'枚'));
      if(c.packs>1)assert(c.title.includes(specs[c.jan][1]+'枚×'+c.packs+'パック'));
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
      for(const c of cards){
       const header=page.locator('[data-sheet-mall-key="'+c.key+'"] .sheet-spec-header');
       assert.equal(await header.count(),1);
       assert.equal(await header.locator('.sheet-spec-quantity').getAttribute('aria-label'),'1セットの総枚数 '+c.count+'枚');
       assert((await header.locator('.sheet-spec-kind').textContent()).includes(c.packs===1?'単袋':'まとめ買い・'+c.packs+'パック'));
       const card=page.locator('[data-sheet-mall-key="'+c.key+'"]');
       for(const price of await card.locator('.sheet-mall-price').all()){
        assert(await price.evaluate(el=>parseFloat(getComputedStyle(el).fontSize)>=19),'Price must be visually prominent');
       }
       const images=header.locator('img[data-sheet-product-image]');
       assert(await images.count()<=1);
       if(fixture)assert.equal(await images.count(),['4520699667989','4520699676066','4972316207557'].includes(c.jan)?1:0);
       if(await images.count()){
        const image=new URL(await images.first().getAttribute('src'));
        assert.equal(image.protocol,'https:');
        assert(['thumbnail.image.rakuten.co.jp','image.rakuten.co.jp'].includes(image.hostname));
        assert.equal(await images.first().getAttribute('loading'),'lazy');
        assert.equal(await images.first().getAttribute('width'),'128');
        if(fixture){await images.first().scrollIntoViewIfNeeded();await images.first().evaluate(img=>{img.loading='eager';});await page.waitForFunction(key=>{const img=document.querySelector('[data-sheet-mall-key="'+key+'"] img[data-sheet-product-image]');return img&&img.complete&&img.naturalWidth===16;},c.key,{timeout:10000});}
       }
      }
      const links=page.locator('#sheet-marketplace .sheet-mall-jumps a');
      assert.equal(await links.count(),cards.length);
      for(const c of cards){
       const id='sheet-spec-'+c.key;
       assert.equal(await page.locator('[id="'+id+'"]').count(),1);
       assert.equal(await links.filter({hasText:c.title}).count()>=1,true);
       assert.equal(await page.locator('#sheet-marketplace .sheet-mall-jumps a[href="#'+id+'"]').count(),1);
      }
      await links.first().click();
      assert.equal(new URL(page.url()).hash,'#sheet-spec-'+cards[0].key);
      assert(await page.locator('#sheet-marketplace').isVisible(),'Comparison must be visible before choosing a size');
      assert.equal(await page.locator('nav a[href="#sheet-marketplace"]').count(),1);
      await page.locator('nav a[href="#sheet-marketplace"]').click();
      assert.equal(new URL(page.url()).hash,'#sheet-marketplace');
      assert(await page.locator('#sheet-marketplace a[href="https://developer.yahoo.co.jp/sitemap/"]').count()===1);
      for(const mall of ['rakuten','yahoo']){
       await page.locator('#sheet-marketplace a[data-merchant="'+mall+'"]').first().click();
       assert(await page.evaluate(m=>window.__marketplaceEvents.some(e=>e[0]==='event'&&e[1]==='affiliate_click'&&e[2]?.merchant===m&&e[2]?.operator_test==='1'&&e[2]?.conversion_source==='marketplace_comparison'),mall));
      }
      // Reuse the household inputs; never send test analytics or visit merchant URLs.
      const group = !suffix ? specs[cards[0].key][0] : suffix.slice(0,-1);
      const groupId = group.replace('-','_');
      const button = page.locator('[data-group-button][data-group="'+groupId+'"]').first();
      if(await button.getAttribute('aria-pressed')!=='true') await button.click();
      const usage=page.locator('[data-usage-input]'), stock=page.locator('[data-sheet-stock-input]');
      async function verifyPlans(daily,inventory){
       await usage.fill(String(daily));await stock.fill(String(inventory));
       const required=Math.ceil(daily*30), shortage=Math.max(0,required-inventory);
       for(const c of cards){
        const card=page.locator('[data-sheet-mall-key="'+c.key+'"]');
        const plan=card.locator('[data-sheet-mall-plan]');
        if(specs[c.key][0]!==group){assert(!(await plan.isVisible()));continue;}
        const sets=Math.ceil(shortage/c.count);
        assert(await plan.isVisible());
        const str=await plan.textContent();
        assert(str.includes('必要'+required+'枚')&&str.includes('不足'+shortage+'枚'));
        assert(str.includes('余り'+(inventory+sets*c.count-required)+'枚'));
        assert(str.includes(sets===0?'買い足し不要':sets+'セット購入（計'+(sets*c.packs)+'パック）'));
        for(const o of c.offers){
         const amount=card.locator('[data-sheet-mall-monthly]').nth(o.mall==='rakuten'?0:1);
         assert(await amount.isVisible());
         assert((await amount.textContent()).includes((sets*o.price).toLocaleString('ja-JP')+'円'));
        }
       }
      }
      await verifyPlans(1,0);
      // Do not show an unrelated fixed Rakuten offer over independent marketplace cards.
      if(width<700){
       const bar=page.locator('[data-mobile-best]');
       const first=page.locator('#sheet-marketplace [data-sheet-mall-key]').first();
       await first.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}));
       await bar.waitFor({state:'hidden'});
       assert(await page.locator('.mobile-dock').isVisible());
       const ranking=page.locator('#product-ranking');
       await ranking.evaluate(el=>el.scrollIntoView({block:'start',behavior:'instant'}));
       await bar.waitFor({state:'visible'});
       assert.equal(await bar.locator('[data-mobile-best-link]').getAttribute('data-conversion-source'),'mobile_best_bar');
       await first.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}));
       await bar.waitFor({state:'hidden'});
      }
      // Explicit order postage, per sale specification and per purchase quantity.
      const spec=cards.find(c=>specs[c.key][0]===group);
      const shippingCard=page.locator('[data-sheet-mall-key="'+spec.key+'"]');
      const panel=shippingCard.locator('[data-sheet-shipping-panel]');
      const rInput=panel.locator('[data-sheet-shipping="rakuten"]');
      const yInput=panel.locator('[data-sheet-shipping="yahoo"]');
      const shippingResult=panel.locator('[data-sheet-shipping-result]');
      assert(await panel.isVisible());
      await panel.locator('summary').click();
      assert.equal(await rInput.inputValue(),'');
      assert.equal(await yInput.inputValue(),'');
      assert((await shippingResult.textContent()).includes('両店舗'));
      await rInput.fill('0');
      assert(!(await shippingResult.textContent()).includes('入力送料込みの試算：'));
      await yInput.fill('300');
      const baseSets=Math.ceil(30/spec.count);
      assert((await shippingResult.textContent()).includes('楽天 '+(baseSets*spec.offers[0].price).toLocaleString('ja-JP')+'円'));
      assert((await shippingResult.textContent()).includes('Yahoo! '+(baseSets*spec.offers[1].price+300).toLocaleString('ja-JP')+'円'));
      const delta=baseSets*(spec.offers[0].price-spec.offers[1].price);
      await rInput.fill(String(Math.max(0,-delta)));
      await yInput.fill(String(Math.max(0,delta)));
      assert((await shippingResult.textContent()).includes('同額'));
      await yInput.fill('-1');
      assert.equal(await yInput.getAttribute('aria-invalid'),'true');
      assert(!(await shippingResult.textContent()).includes('入力送料込みの試算：'));
      await yInput.fill('0');await rInput.fill('50');
      await usage.fill(String(Math.ceil(spec.count/30)+1));
      assert.equal(await rInput.inputValue(),'');
      assert.equal(await yInput.inputValue(),'');
      assert(!(await shippingResult.textContent()).includes('入力送料込みの試算：'));
      await verifyPlans(1,0);
      await rInput.fill('500');
      await stock.fill('100');
      assert(!(await panel.isVisible()));
      assert.equal(await rInput.inputValue(),'');
      assert.equal(await shippingResult.textContent(),'');
      await verifyPlans(1,0);
      await verifyPlans(14,0);
      if(fixture && group==='regular'){
       const summary=page.locator('[data-sheet-mall-summary]');
       assert((await summary.textContent()).includes('448枚')&&(await summary.textContent()).includes('7,198円'));
       await verifyPlans(14,400);
       assert((await summary.textContent()).includes('112枚')&&(await summary.textContent()).includes('1,936円'));
      }
      await verifyPlans(1,100);
      await stock.fill('-1');
      assert.equal(await page.locator('#sheet-marketplace [data-sheet-mall-plan]:visible').count(),0);
      assert(!(await page.locator('[data-sheet-mall-summary]').isVisible()));
      await stock.fill('0');await usage.fill('');
      assert.equal(await page.locator('#sheet-marketplace [data-sheet-mall-plan]:visible').count(),0);
      if(!suffix){
       await verifyPlans(1,12);
       const other=page.locator('[data-group-button]:visible');
       const next=await other.evaluateAll((nodes,current)=>nodes.find(n=>n.dataset.group!==current)?.dataset.group,groupId);
       if(next){
        await page.locator('[data-group-button][data-group="'+next+'"]').first().click();
        assert.equal(await stock.inputValue(),'0');
        assert.equal(await page.locator('[data-sheet-mall-group="'+groupId+'"] [data-sheet-mall-plan]:visible').count(),0);
       }
      }
      const out=path.join(root,'audit-results','marketplace',browserName);fs.mkdirSync(out,{recursive:true});
      await page.locator('#sheet-marketplace').screenshot({path:path.join(out,(suffix.replace('/','')||'all')+'-'+width+'.png')});
      if(fixture){
       const image=page.locator('#sheet-marketplace img[data-sheet-product-image]').first();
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
 console.log('MARKETPLACE_AUDIT '+JSON.stringify(results));
})().catch(e=>{console.error(e.message);process.exitCode=1});
