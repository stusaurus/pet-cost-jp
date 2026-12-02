const {chromium,webkit}=require('playwright');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const base='https://stusaurus.github.io/pet-cost-jp/';
const fixture=process.env.LITTER_QA_FIXTURE==='1';
const root=path.resolve(__dirname,'..');
const groups=['','paper/','okara/','wood/','mineral/'];
(async()=>{
 const results=[];
 for(const [name,engine] of Object.entries({chromium,webkit})){
  const browser=await engine.launch();
  try{
   for(const width of [320,390,1440]){
    const context=await browser.newContext({viewport:{width,height:900},locale:'ja-JP'});
    await context.addInitScript(()=>{window.__qaEvents=[];window.addEventListener('DOMContentLoaded',()=>{
      window.gtag=(...a)=>window.__qaEvents.push(a);
      document.addEventListener('click',e=>{if(e.target.closest('#litter-marketplace a[data-affiliate-link]'))e.preventDefault();},true);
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
    const main=new Map();
    for(const suffix of groups){
      const page=await context.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
      const response=await page.goto(base+'categories/cat-litter/'+suffix+'?test=1',{waitUntil:'domcontentloaded'});
      assert.equal(response.status(),200);
      const cards=await page.locator('[data-litter-marketplace-jan]').evaluateAll(nodes=>nodes.map(n=>({
        jan:n.dataset.litterMarketplaceJan, key:n.dataset.litterMallKey, packs:Number(n.dataset.litterMallPacks), group:n.dataset.litterMallGroup, liters:Number(n.dataset.litterMallLiters),
        offers:[...n.querySelectorAll('[data-litter-mall-price]')].map(o=>{const a=o.querySelector('a');return {
          price:Number(o.dataset.litterMallPrice),mall:a.dataset.merchant,href:a.href,metric:a.dataset.metric,unit:Number(a.dataset.unitPrice),id:a.dataset.itemId,
          category:a.dataset.categoryId,rel:a.rel,source:a.dataset.conversionSource};})
      })));
      if(!suffix)assert(cards.length>0,'No fresh cat litter pairs');
      else assert.deepEqual(cards.map(c=>c.key),[...main.values()].filter(c=>c.group===suffix.slice(0,-1)).map(c=>c.key));
      if(fixture)assert.equal(cards.length,!suffix?11:suffix==='paper/'?6:suffix==='okara/'?1:2);
      assert.equal(new Set(cards.map(c=>c.key)).size,cards.length);
      for(const c of cards){
        assert.deepEqual(c.offers.map(o=>o.mall),['rakuten','yahoo']);
        for(const o of c.offers){
          assert.equal(o.id,c.key);assert.equal(o.metric,'per_liter');assert.equal(o.category,'cat-litter');assert.equal(o.source,'marketplace_comparison');
          assert(o.rel.includes('sponsored'));assert(Math.abs(o.unit-o.price/c.liters)<=.000051);
          const url=new URL(o.href);assert.equal(url.protocol,'https:');
          if(o.mall==='rakuten'){assert.equal(url.hostname,'hb.afl.rakuten.co.jp');assert.equal(new URL(url.searchParams.get('pc')).hostname,'item.rakuten.co.jp');}
          else{assert.equal(url.hostname,'ck.jp.ap.valuecommerce.com');if(!fixture){assert.equal(url.searchParams.get('sid'),'3790024');assert.equal(url.searchParams.get('pid'),'892760229');}assert(['store.shopping.yahoo.co.jp','lohaco.yahoo.co.jp'].includes(new URL(url.searchParams.get('vc_url')).hostname));}
        }
        assert.equal(c.key,c.packs===1?c.jan:c.jan+'-'+c.packs+'pack');
        assert(Number.isInteger(c.packs)&&c.packs>=1&&c.packs<=12);
        if(!suffix)main.set(c.key,c);else assert.deepEqual(c,main.get(c.key));
      }
      if(cards.length){
        async function selectAll(){
          const all=page.locator('[data-group-button][data-group="all"]');
          assert.equal(await all.count(),1,'All-materials filter is missing');
          if(!(await all.isVisible())){
            await page.locator('[data-other-conditions] > summary').click();
          }
          assert(await all.isVisible(),'All-materials filter is not visible after opening other conditions');
          if(await all.getAttribute('aria-pressed')!=='true')await all.click();
          assert.equal(await all.getAttribute('aria-pressed'),'true');
        }
        if(!suffix)await selectAll();
        assert(await page.locator('#litter-marketplace').isVisible());
        const discovery=page.locator('[data-litter-discovery]');
        assert(await discovery.isVisible());
        const indices=discovery.locator('[data-litter-index-group]');
        assert.equal(await indices.count(),new Set(cards.map(c=>c.group)).size);
        if(!suffix)assert.equal(await discovery.locator('details[open]').count(),0);
        else assert.equal(await discovery.locator('details[open]').count(),1);
        const compactHeight=(await discovery.boundingBox()).height;
        for(const index of await indices.all()){
          assert((await index.locator('summary').boundingBox()).height>=44);
          const group=await index.getAttribute('data-litter-index-group');
          assert((await index.locator('summary').innerText()).includes(cards.filter(c=>c.group===group).length+'規格'));
          if(await index.getAttribute('open')===null)await index.locator('summary').click();
        }
        if(!suffix&&cards.length>new Set(cards.map(c=>c.group)).size){
          assert((await discovery.boundingBox()).height>compactHeight,'Expanded index should be larger');
        }
        assert.equal(await discovery.locator('a:visible').count(),cards.length);
        for(const c of cards){
          const jump=discovery.locator('a[href="#litter-spec-'+c.key+'"]');
          assert.equal(await jump.count(),1);
          assert.equal(await jump.getAttribute('data-litter-jump-group'),c.group);
          assert((await jump.boundingBox()).height>=44);
          assert.equal(await page.locator('#litter-spec-'+c.key).getAttribute('data-litter-mall-key'),c.key);
        }
        const target=cards.find(c=>c.packs>1)||cards[0];
        await discovery.locator('a[href="#litter-spec-'+target.key+'"]').click();
        assert.equal(new URL(page.url()).hash,'#litter-spec-'+target.key);
        assert(await page.locator('#litter-spec-'+target.key).isVisible());
        assert(await page.locator('[data-usage-input]').isVisible());
        await page.locator('[data-usage-input]').fill('15');
        for(const c of cards){
          const card=page.locator('[data-litter-mall-key="'+c.key+'"]');
          assert(await card.isVisible());
          const header=card.locator('.sheet-spec-header');
          assert.equal(await header.locator('.sheet-spec-quantity').getAttribute('aria-label'),'1セットの総容量 '+c.liters+'L');
          assert((await header.locator('.sheet-spec-kind').textContent()).includes(c.packs===1?'1袋':'まとめ買い・'+c.packs+'袋'));
          for(const price of await card.locator('.sheet-mall-price').all()){
            assert(await price.evaluate(el=>parseFloat(getComputedStyle(el).fontSize)>=19));
          }
          const images=header.locator('img[data-litter-product-image]');
          assert(await images.count()<=1);
          if(fixture)assert.equal(await images.count(),c.group==='okara'?0:1);
          if(await images.count()){
            const url=new URL(await images.first().getAttribute('src'));
            assert.equal(url.protocol,'https:');
            assert(['thumbnail.image.rakuten.co.jp','image.rakuten.co.jp'].includes(url.hostname));
            assert.equal(await images.first().getAttribute('loading'),'lazy');
            assert.equal(await images.first().getAttribute('width'),'128');
            if(fixture){
              await images.first().scrollIntoViewIfNeeded();
              await images.first().evaluate(img=>{img.loading='eager';});
              await page.waitForFunction(key=>{const img=document.querySelector('[data-litter-mall-key="'+key+'"] img[data-litter-product-image]');return img&&img.complete&&img.naturalWidth===16;},c.key,{timeout:10000});
            }
          }
          const sets=Math.ceil(15/c.liters);
          const plan=await card.locator('[data-litter-mall-plan]').innerText();
          assert(plan.includes(c.packs===1?sets+'袋購入':sets+'セット購入（計'+(sets*c.packs)+'袋）'));
          assert(plan.includes('残り'+(sets*c.liters-15)+'L'));
          for(const o of c.offers){
            const link=card.locator('a[data-merchant="'+o.mall+'"]');
            assert((await link.boundingBox()).height>=44);
            assert((await link.locator('..').locator('[data-litter-mall-total]').innerText()).includes((sets*o.price).toLocaleString('ja-JP')+'円'));
          }
        }
        if(!suffix){
          await page.locator('[data-group-button][data-group="paper"]').click();
          assert.equal(await page.locator('[data-litter-marketplace-jan]:visible').count(),cards.filter(c=>c.group==='paper').length);
          assert.equal(await discovery.locator('a:visible').count(),cards.filter(c=>c.group==='paper').length);
          assert.equal(await discovery.locator('a[data-litter-jump-group]:visible:not([data-litter-jump-group="paper"])').count(),0);
          const paperIndex=discovery.locator('[data-litter-index-group="paper"]');
          assert(await paperIndex.getAttribute('open')!==null);
          await paperIndex.locator('summary').click();
          await page.locator('[data-usage-input]').fill('16');
          assert.equal(await paperIndex.getAttribute('open'),null,'Changing usage must not reopen user-collapsed index');
          await page.locator('[data-usage-input]').fill('15');
          await selectAll();
          assert.equal(await page.locator('[data-litter-marketplace-jan]:visible').count(),cards.length);
          assert.equal(await discovery.locator('details[open]').count(),0);
          assert.equal(await indices.count(),new Set(cards.map(c=>c.group)).size);
        }
        if(width<700){
          const bar=page.locator('[data-mobile-best]');
          const first=page.locator('#litter-marketplace [data-litter-mall-key]').first();
          await first.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}));
          await bar.waitFor({state:'hidden'});
          assert(await page.locator('.mobile-dock').isVisible());
          await page.locator('#product-ranking').evaluate(el=>el.scrollIntoView({block:'start',behavior:'instant'}));
          await bar.waitFor({state:'visible'});
          assert.equal(await bar.locator('[data-mobile-best-link]').getAttribute('data-conversion-source'),'mobile_best_bar');
          await first.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}));
          await bar.waitFor({state:'hidden'});
        }
        const spec=cards.find(c=>c.packs>1)||cards[0];
        const card=page.locator('[data-litter-mall-key="'+spec.key+'"]');
        const shipping=card.locator('[data-litter-shipping-panel]');
        const rShip=shipping.locator('[data-litter-shipping="rakuten"]');
        const yShip=shipping.locator('[data-litter-shipping="yahoo"]');
        const shipResult=shipping.locator('[data-litter-shipping-result]');
        assert(await shipping.isVisible());
        await shipping.locator('summary').click();
        assert.equal(await rShip.inputValue(),'');
        assert.equal(await yShip.inputValue(),'');
        await rShip.fill('0');
        assert(!(await shipResult.innerText()).includes('入力送料込みの試算：'));
        await yShip.fill('500');
        const sets=Math.ceil(15/spec.liters);
        const rTotal=sets*spec.offers[0].price;
        const yTotal=sets*spec.offers[1].price+500;
        const txt=await shipResult.innerText();
        assert(txt.includes('楽天 '+rTotal.toLocaleString('ja-JP')+'円'));
        assert(txt.includes('Yahoo! '+yTotal.toLocaleString('ja-JP')+'円'));
        const delta=rTotal-yTotal;
        assert(txt.includes(delta===0?'同額':(delta<0?'楽天市場':'Yahoo!ショッピング')+'が'+Math.abs(delta).toLocaleString('ja-JP')+'円低い'));
        await rShip.fill('-1');
        assert.equal(await rShip.getAttribute('aria-invalid'),'true');
        assert(!(await shipResult.innerText()).includes('入力送料込みの試算：'));
        await rShip.fill('0');
        await page.locator('[data-usage-input]').fill(String(Math.max(100,spec.liters*(sets+1))));
        assert.equal(await rShip.inputValue(),'');
        assert.equal(await yShip.inputValue(),'');
        await page.locator('[data-usage-input]').fill('15');
        await shipping.locator('summary').click();
        for(const mall of ['rakuten','yahoo']){
          await card.locator('a[data-merchant="'+mall+'"]').click();
          assert(await page.evaluate(m=>window.__qaEvents.some(e=>e[0]==='event'&&e[1]==='affiliate_click'&&e[2]?.merchant===m&&e[2]?.category_id==='cat-litter'&&e[2]?.operator_test==='1'),mall));
        }
        await page.locator('[data-usage-input]').fill('-1');
        assert.equal(await page.locator('[data-litter-mall-total]:visible').count(),0);
        await page.locator('[data-usage-input]').fill('15');
        const dir=path.join(root,'audit-results','litter-marketplace',name);fs.mkdirSync(dir,{recursive:true});
        await page.locator('#litter-marketplace').screenshot({path:path.join(dir,(suffix.replace('/','')||'all')+'-'+width+'.png')});
        if(fixture){
         const image=page.locator('#litter-marketplace img[data-litter-product-image]').first();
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
          await product.screenshot({path:path.join(dir,'image-failure-'+(suffix.replace('/','')||'all')+'-'+width+'.png')});
         }
        }
      }
      assert.equal(errors.length,0,errors.join(','));
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),'Horizontal overflow');
      results.push({browser:name,width,page:suffix||'all',pairs:cards.length});await page.close();
    }
    await context.close();
   }
  }finally{await browser.close();}
 }
 console.log('LITTER_MARKETPLACE_AUDIT '+JSON.stringify(results));
})().catch(e=>{console.error(e.stack);process.exitCode=1});
