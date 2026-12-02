const {chromium,webkit}=require('playwright');
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'../site'),base='https://stusaurus.github.io/pet-cost-jp/';
const output=path.resolve(__dirname,'../audit-results/sheet-presentation/pet-life');
(async()=>{
 const results=[];
 for(const [browserName,engine] of Object.entries({chromium,webkit})){
  const browser=await engine.launch();
  try{
   for(const width of [320,390,1440]){
    const context=await browser.newContext({viewport:{width,height:900},locale:'ja-JP'});
    try{
     await context.route('**/*',route=>{
      const u=new URL(route.request().url());
      if(!u.href.startsWith(base))return route.abort();
      const rel=u.pathname.slice('/pet-cost-jp/'.length);
      const file=path.resolve(root,rel.endsWith('/')||!rel?rel+'index.html':rel);
      return file.startsWith(root+path.sep)&&fs.existsSync(file)&&fs.statSync(file).isFile()?route.fulfill({path:file}):route.abort();
     });
     const page=await context.newPage(),errors=[];
     page.on('pageerror',e=>errors.push(e.message));
     const shot=async(name)=>{
      assert.equal(await page.locator('h1').count(),1);
      const overflow=await page.evaluate(()=>({viewport:innerWidth,document:document.documentElement.scrollWidth,
        elements:[...document.querySelectorAll('body *')].filter(el=>{
          const b=el.getBoundingClientRect();
          return b.width>0&&b.right>innerWidth+2&&getComputedStyle(el).position!=='fixed';
        }).map(el=>({tag:el.tagName,id:el.id,cls:typeof el.className==='string'?el.className:'',right:Math.round(el.getBoundingClientRect().right),width:Math.round(el.getBoundingClientRect().width)})).slice(0,30)}));
      if(overflow.document>overflow.viewport+2)console.error('PET_LIFE_OVERFLOW '+JSON.stringify({name,browserName,width,...overflow}));
      assert(overflow.document<=overflow.viewport+2,'Horizontal overflow: '+name);
      const dir=path.join(output,browserName);fs.mkdirSync(dir,{recursive:true});
      await page.screenshot({path:path.join(dir,name+'-'+width+'.png'),fullPage:true});
      results.push({browser:browserName,width,page:name});
     };
     await page.goto(base,{waitUntil:'domcontentloaded'});
     assert(await page.locator('#categories').isVisible());
     const hero=await page.locator('.home-intro').boundingBox();
     for(const selector of ['.home-intro-copy','.home-scene','.home-photo']){
      const bounds=await page.locator(selector).boundingBox();
      assert(bounds&&bounds.x>=hero.x-1&&bounds.x+bounds.width<=hero.x+hero.width+1,'Hero child exceeds grid: '+selector+' at '+width);
     }
     const life=page.locator('#pet-life');
     assert(await life.isVisible());
     assert.equal(await life.locator('[data-life-article]').count(),2);
     for(const link of await life.locator('[data-life-article]').all())assert((await link.boundingBox()).height>=44);
     await shot('home');
     await life.locator('a[href="'+base+'life/"]').click();
     await page.waitForURL(base+'life/');
     await shot('index');
     await page.locator('[data-life-article="cat-cardboard-box"]').click();
     await page.waitForURL(base+'life/cat-cardboard-box/');
     assert(await page.locator('.pet-life-sources').isVisible());
     assert.equal(await page.locator('.pet-life-sources a').count(),2);
     assert.equal(await page.locator('.pet-life-related a').getAttribute('href'),base+'categories/cat-toys/');
     assert.equal(await page.locator('a[data-affiliate-link]').count(),0);
     await shot('cat');
     await page.locator('[data-life-article="dog-find-toy"]').click();
     await page.waitForURL(base+'life/dog-find-toy/');
     assert.equal(await page.locator('.pet-life-related a').getAttribute('href'),base+'categories/dog-toys/');
     assert.equal(await page.locator('.pet-life-sources a').count(),2);
     await shot('dog');
     assert.deepEqual(errors,[]);
    }finally{await context.close();}
   }
  }finally{await browser.close();}
 }
 console.log('PET_LIFE_AUDIT '+JSON.stringify(results));
})().catch(e=>{console.error(e.message);process.exitCode=1});
