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
     const verifyScene=async(img,name)=>{
      await img.scrollIntoViewIfNeeded();
      const handle=await img.elementHandle();
      assert(handle,'Missing scene '+name);
      try{
       // Lazy SVGs may still be loading when scrolling completes in WebKit.
       await page.waitForFunction(el=>el.complete&&el.naturalWidth>0,handle,{timeout:10000});
       const info=await img.evaluate(async el=>{
        let decodeError=null;
        try{await el.decode()}catch(e){decodeError=String(e)}
        return {src:el.getAttribute('src'),complete:el.complete,naturalWidth:el.naturalWidth,naturalHeight:el.naturalHeight,renderWidth:el.getBoundingClientRect().width,renderHeight:el.getBoundingClientRect().height,decodeError};
       });
       console.log('PET_LIFE_SCENE '+JSON.stringify({browserName,width,name,...info}));
       assert.equal(info.decodeError,null,'SVG decode failed: '+JSON.stringify(info));
       assert(info.complete&&info.naturalWidth>0&&info.naturalHeight>0,'SVG not loaded: '+JSON.stringify(info));
       // WebKit can expose rounded SVG natural dimensions at the rendered size.
       // Keep the ratio check, allowing at most one CSS pixel of rounding per axis.
       const ratio=4/3;
       assert(Math.abs(info.naturalWidth-info.naturalHeight*ratio)<=1+ratio,'Incorrect SVG natural aspect ratio: '+JSON.stringify(info));
       assert(Math.abs(info.renderWidth-info.renderHeight*ratio)<=1,'Incorrect SVG rendered aspect ratio: '+JSON.stringify(info));
       assert(info.renderWidth>0&&info.renderHeight>0,'SVG has no visible bounds: '+JSON.stringify(info));
      }catch(e){
       console.error('PET_LIFE_SCENE_ERROR '+JSON.stringify({browserName,width,name,...await img.evaluate(el=>({src:el.getAttribute('src'),complete:el.complete,naturalWidth:el.naturalWidth,naturalHeight:el.naturalHeight,loading:el.loading}))}));
       throw e;
      }finally{await handle.dispose()}
     };
     const shot=async(name)=>{
      assert.equal(await page.locator('h1').count(),1);
      if(['cat','dog','litter','blink','sniff','winter-cat','winter-dog','groom-cat','groom-dog','head-tilt','high-places','bedtime-circles','keyboard-moments','color-vision','whiskers','nose-science','low-light-vision'].includes(name)){
       const slug={cat:'cat-cardboard-box',dog:'dog-find-toy',litter:'cat-litter-room',blink:'cat-slow-blink',sniff:'dog-sniff-walk','winter-cat':'cat-winter-rest','winter-dog':'dog-winter-walk','groom-cat':'cat-self-grooming','groom-dog':'dog-gentle-brushing','head-tilt':'dog-head-tilt','high-places':'cat-high-places','bedtime-circles':'dog-bedtime-circles','keyboard-moments':'cat-keyboard-moments','color-vision':'dog-color-vision','whiskers':'cat-whiskers','nose-science':'dog-nose-science','low-light-vision':'cat-low-light-vision'}[name];
       const img=page.locator('.pet-life-hero.scene-art');
       assert.equal(await img.getAttribute('src'),base+'assets/living/'+slug+'.svg');
       await verifyScene(img,name);
      }
      if(name==='index'){
       const cards=page.locator('.pet-life-index .pet-life-card');
       assert.equal(await cards.count(),17);
       assert.equal(await cards.evaluateAll(els=>new Set(els.map(el=>el.dataset.lifeArticle)).size),17);
       assert.equal(await cards.filter({has:page.locator('img.scene-art')}).count(),17);
       assert.equal(await page.locator('.pet-life-magazine .pet-life-card:visible').count(),6);
       assert.equal(await cards.first().getAttribute('data-life-theme'),'季節の暮らし');
       assert.equal(await cards.nth(2).getAttribute('data-life-article'),'cat-low-light-vision');
       assert.equal(await cards.nth(3).getAttribute('data-life-article'),'dog-nose-science');
       for(const card of await page.locator('.pet-life-magazine .pet-life-card:visible').all()){
        const img=card.locator('img.scene-art');
        await verifyScene(img,name);
        if(width<561){const b=await card.boundingBox(),a=await img.boundingBox();assert(a.width<b.width&&a.width>=80,'Mobile compact art size')}
       }
       const height=await page.locator('body').evaluate(el=>el.scrollHeight);
       console.log('PET_LIFE_INDEX_HEIGHT '+JSON.stringify({browserName,width,height}));
       if(width===390)assert(height<3500,'Initial index too long: '+height);
      }
      const inLife=name!=='home'&&name!=='comparison';
      const nav=page.locator((width<700?'.mobile-dock':'.topnav')+' a[href="'+base+'life/"]');
      assert.equal(await nav.count(),1);
      assert(await nav.isVisible());
      assert.equal(await nav.getAttribute('aria-current'),inLife?'page':null);
      assert((await nav.boundingBox()).height>=44);
      if(width<700){
       const dock=page.locator('.mobile-dock');
       assert.equal(await dock.locator('a').count(),5);
       const bounds=await dock.boundingBox();
       for(const link of await dock.locator('a').all()){
        const b=await link.boundingBox();
        assert(b&&b.width>=44&&b.height>=44&&b.x>=bounds.x&&b.x+b.width<=bounds.x+bounds.width+1,'Dock target exceeds viewport or too small');
       }
       assert.equal(await dock.locator('a[aria-current="page"]').count(),1);
      }
      const overflow=await page.evaluate(()=>({viewport:innerWidth,document:document.documentElement.scrollWidth,
        elements:[...document.querySelectorAll('body *')].filter(el=>{
          const b=el.getBoundingClientRect();
          return b.width>0&&b.right>innerWidth+2&&getComputedStyle(el).position!=='fixed';
        }).map(el=>({tag:el.tagName,id:el.id,cls:typeof el.className==='string'?el.className:'',right:Math.round(el.getBoundingClientRect().right),width:Math.round(el.getBoundingClientRect().width)})).slice(0,30)}));
      if(overflow.document>overflow.viewport+2)console.error('PET_LIFE_OVERFLOW '+JSON.stringify({name,browserName,width,...overflow}));
      assert(overflow.document<=overflow.viewport+2,'Horizontal overflow: '+name);
      const dir=path.join(output,browserName);fs.mkdirSync(dir,{recursive:true});
      await page.evaluate(()=>window.scrollTo(0,0));
      await page.waitForFunction(()=>window.scrollY===0);
      if(name.startsWith('quiz-')){
       const active=page.locator(name==='quiz-course'?'#quiz-start':name==='quiz-question'?'[data-question]:visible button[data-answer]':name==='quiz-feedback'?'#quiz-next':'#quiz-reset').first();
       const box=await active.boundingBox();assert(box&&box.height>=44,'Quiz action too small');
      }
      if(inLife){
       const headline=await page.locator('h1').boundingBox(),header=await page.locator('.topnav').boundingBox();
       assert(headline&&header&&headline.y>=header.y+header.height-1,'Headline obscured by top navigation '+name+' '+width);
       await page.screenshot({path:path.join(dir,name+'-viewport-'+width+'.png')});
      }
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
     assert.equal(await life.locator('[data-life-article]').count(),3);
     for(const link of await life.locator('[data-life-article]').all())assert((await link.boundingBox()).height>=44);
     await shot('home');
     await page.locator((width<700?'.mobile-dock':'.topnav')+' a[href="'+base+'life/"]').click();
     await page.waitForURL(base+'life/');
     await shot('index');
     const quiz=page.locator('#life-quiz');
     const quizStored=await page.evaluate(()=>({local:JSON.stringify(localStorage),session:JSON.stringify(sessionStorage)}));
     await quiz.locator('a[href="'+base+'life/quiz/"]').click();
     await page.waitForURL(base+'life/quiz/');
     const course=quiz.locator('input[name="quiz-course"]'),q=quiz.locator('[data-question]:visible');
     assert.equal(await course.count(),3);
     assert.equal(await page.locator('link[rel="canonical"]').getAttribute('href'),base+'life/quiz/');
     for(const art of await quiz.locator('.quiz-course-scenes img').all())await verifyScene(art,'quiz-course-art');
     assert.equal(await quiz.locator('[data-question]').count(),66);
     await shot('quiz-course');
     const playRound=async(kind,takeShots=false)=>{
      const ids=new Set(),animals=[];
      for(let i=0;i<6;i++){
       assert.equal(await q.count(),1);
       const id=await q.getAttribute('data-question');
       assert(!ids.has(id),'Duplicate question within round');ids.add(id);
       animals.push(await q.getAttribute('data-quiz-species'));
       assert.equal(await q.locator('.pet-quiz-progress').textContent(),'第'+(i+1)+'問 / 6問');
       assert.equal(await quiz.locator('#quiz-progress').getAttribute('max'),'6');
       assert.equal(await quiz.locator('#quiz-progress').evaluate(el=>el.value),i);
       if(takeShots&&i===0){await verifyScene(q.locator('img'),'quiz-question');await shot('quiz-question')}
       const correct=Number(await q.getAttribute('data-correct'));
       const wrong=takeShots&&i===0;
       await q.locator('button[data-answer="'+(wrong?(correct+1)%3:correct)+'"]').click();
       assert(await q.locator('.pet-quiz-feedback').isVisible());
       assert(await q.locator('.pet-quiz-feedback #quiz-next').isVisible());
       assert.equal(await q.locator('button[data-answer]:disabled').count(),3);
       assert.equal(await q.locator('button[data-result="correct"]').count(),1);
       assert((await q.locator('.pet-quiz-feedback a').getAttribute('href')).startsWith(base+'life/'));
       if(wrong){assert((await q.locator('.pet-quiz-verdict').textContent()).startsWith('正解は'));await shot('quiz-feedback')}
       else assert.equal(await q.locator('.pet-quiz-verdict').textContent(),'正解！');
       assert.equal(await quiz.locator('#quiz-progress').evaluate(el=>el.value),i+1);
       await quiz.locator('#quiz-next').click();
      }
      assert.equal(await quiz.locator('#quiz-score').textContent(),takeShots?'6問中 5問正解。':'6問中 6問正解。');
      if(takeShots)await shot('quiz-finish');
      assert.equal(animals.filter(x=>x==='猫').length,kind==='mixed'?3:kind==='猫'?6:0);
      assert.equal(animals.filter(x=>x==='犬').length,kind==='mixed'?3:kind==='犬'?6:0);
      return [...ids].sort();
     };
     await quiz.locator('#quiz-start').click();
     const first=await playRound('mixed',true);
     await quiz.locator('#quiz-reset').click();
     assert.equal(await q.locator('button[data-answer]:enabled').count(),3);
     const replay=await playRound('mixed');
     assert.notDeepEqual(first,replay,'Replay repeated identical set');
     for(const kind of ['犬','猫']){
      await quiz.locator('#quiz-back').click();
      await course.filter({}).evaluateAll((els,kind)=>{els.find(el=>el.value===kind).click()},kind);
      assert(await quiz.locator('#quiz-start').isVisible());
      await quiz.locator('#quiz-start').click();
      await playRound(kind);
     }
     await quiz.locator('#quiz-back').click();
     // The boundary must be midnight in Tokyo, not the browser's local timezone.
     await page.clock.setFixedTime(new Date('2026-12-04T14:59:00Z'));
     await page.reload({waitUntil:'domcontentloaded'});
     assert.equal(await quiz.locator('#quiz-daily-date').textContent(),'2026年12月4日（日本時間）');
     await quiz.locator('#quiz-daily-start').click();
     assert.equal(await quiz.locator('#quiz-course-name').textContent(),'今日の犬猫クイズ');
     const today=await playRound('mixed');
     assert.equal(await quiz.locator('#quiz-reset').textContent(),'今日の6問をもう一度');
     await quiz.locator('#quiz-reset').click();
     assert.deepEqual(await playRound('mixed'),today,'Daily retry changed question set');
     await page.reload({waitUntil:'domcontentloaded'});
     await quiz.locator('#quiz-daily-start').click();
     assert.deepEqual(await playRound('mixed'),today,'Same-day reload changed question set');
     await page.clock.setFixedTime(new Date('2026-12-04T15:01:00Z'));
     await page.reload({waitUntil:'domcontentloaded'});
     assert.equal(await quiz.locator('#quiz-daily-date').textContent(),'2026年12月5日（日本時間）');
     await quiz.locator('#quiz-daily-start').click();
     let yesterday=await playRound('mixed');
     assert(yesterday.every(id=>!today.includes(id)),'Consecutive daily rounds repeated questions');
     if(browserName==='chromium'&&width===390){
      const covered=new Set([...today,...yesterday]);
      for(let day=6;day<=14;day++){
       await page.clock.setFixedTime(new Date(Date.UTC(2026,11,day-1,15,1)));
       await page.reload({waitUntil:'domcontentloaded'});
       await quiz.locator('#quiz-daily-start').click();
       const current=await playRound('mixed');
       assert(current.every(id=>!yesterday.includes(id)),'Consecutive daily rounds repeated questions');
       current.forEach(id=>covered.add(id));
       yesterday=current;
      }
      assert.equal(covered.size,66,'Eleven consecutive daily rounds did not cover bank');
      console.log('PET_QUIZ_FULL_BANK '+JSON.stringify({questions:covered.size,days:11,browserName,width}));
     }
     assert.deepEqual(await page.evaluate(()=>({local:JSON.stringify(localStorage),session:JSON.stringify(sessionStorage)})),quizStored);
     await page.locator('.quiz-page > a').first().click();
     await page.waitForURL(base+'life/');
     const species=page.locator('#life-filter-species'),theme=page.locator('#life-filter-theme');
     const visibleCards=page.locator('.pet-life-magazine .pet-life-card:visible');
     const count=page.locator('#life-result-count'),more=page.locator('#life-more');
     assert.equal(await count.textContent(),'17件中 6件を表示');
     await more.click();
     assert.equal(await visibleCards.count(),12);
     assert.equal(await count.textContent(),'17件中 12件を表示');
     await more.click();
     assert.equal(await visibleCards.count(),17);
     assert.equal(await count.textContent(),'17件中 17件を表示');
     assert(!(await more.isVisible()));
     for(const card of await visibleCards.all())await verifyScene(card.locator('img.scene-art'),'index-expanded');
     await species.selectOption('猫');
     assert.equal(await visibleCards.count(),6);
     assert.equal(await count.textContent(),'9件中 6件を表示');
     await more.click();
     assert.equal(await visibleCards.count(),9);
     await theme.selectOption('季節の暮らし');
     assert.equal(await visibleCards.count(),1);
     assert.equal(await visibleCards.first().getAttribute('data-life-article'),'cat-winter-rest');
     await theme.selectOption('犬猫あるある');
     assert.equal(await visibleCards.count(),1);
     assert.equal(await visibleCards.first().getAttribute('data-life-article'),'cat-keyboard-moments');
     await theme.selectOption('感覚の科学');
     assert.deepEqual(await visibleCards.evaluateAll(els=>els.map(el=>el.dataset.lifeArticle)),['cat-low-light-vision','cat-whiskers']);
     await species.selectOption('犬');
     assert.deepEqual(await visibleCards.evaluateAll(els=>els.map(el=>el.dataset.lifeArticle)),['dog-nose-science','dog-color-vision']);
     await species.selectOption('猫');
     await theme.selectOption('一緒に遊ぶ');
     assert.equal(await visibleCards.count(),0);
     assert(await page.locator('#life-empty').isVisible());
     await page.locator('#life-reset').click();
     assert.equal(await visibleCards.count(),6);
     assert(!(await page.locator('#life-empty').isVisible()));
     await species.selectOption('猫');
     if(await more.isVisible())await more.click();
     await page.locator('[data-life-article="cat-cardboard-box"]').click();
     await page.waitForURL(base+'life/cat-cardboard-box/');
     assert(await page.locator('.pet-life-sources').isVisible());
     assert.equal(await page.locator('.pet-life-sources a').count(),2);
     assert.equal(await page.locator('.pet-life-related a').getAttribute('href'),base+'categories/cat-toys/');
     assert.equal(await page.locator('a[data-affiliate-link]').count(),0);
     await shot('cat');
     await page.locator('.pet-life-article > a').first().click();
     await page.waitForURL(base+'life/');
     await page.locator('#life-filter-species').selectOption('犬');
     if(await more.isVisible())await more.click();
     await page.locator('[data-life-article="dog-find-toy"]').click();
     await page.waitForURL(base+'life/dog-find-toy/');
     assert.equal(await page.locator('.pet-life-related a').getAttribute('href'),base+'categories/dog-toys/');
     assert.equal(await page.locator('.pet-life-sources a').count(),2);
     await shot('dog');
     await page.locator('.pet-life-article > a').first().click();
     await page.waitForURL(base+'life/');
     await page.locator('#life-filter-species').selectOption('猫');
     if(await more.isVisible())await more.click();
     await page.locator('[data-life-article="cat-litter-room"]').click();
     await page.waitForURL(base+'life/cat-litter-room/');
     const check=page.locator('[data-life-check]'),boxes=check.locator('input[type=checkbox]');
     assert.equal(await boxes.count(),4);
     const before=await page.evaluate(()=>({local:JSON.stringify(localStorage),session:JSON.stringify(sessionStorage)}));
     for(const box of await boxes.all())assert(!(await box.isChecked()));
     await check.locator('label').nth(0).click();
     await boxes.nth(1).focus();
     await page.keyboard.press('Space');
     assert.equal(await check.locator('input:checked').count(),2);
     await shot('litter-checked');
     await check.getByRole('button',{name:'チェックをクリア'}).click();
     assert.equal(await check.locator('input:checked').count(),0);
     assert.deepEqual(await page.evaluate(()=>({local:JSON.stringify(localStorage),session:JSON.stringify(sessionStorage)})),before);
     const scene=page.locator('.pet-life-hero.scene-art');
     await scene.scrollIntoViewIfNeeded();
     assert(await scene.evaluate(async img=>{try{await img.decode();return img.naturalWidth>0}catch{return false}}));
     assert.equal(await page.locator('.pet-life-related a').getAttribute('href'),base+'categories/cat-litter/');
     assert.equal(await page.locator('.pet-life-sources a').count(),2);
     assert.equal(await page.locator('a[data-affiliate-link]').count(),0);
     await shot('litter');
     for(const [slug,shotName] of [['cat-slow-blink','blink'],['dog-sniff-walk','sniff'],['cat-winter-rest','winter-cat'],['dog-winter-walk','winter-dog'],['cat-self-grooming','groom-cat'],['dog-gentle-brushing','groom-dog'],['dog-head-tilt','head-tilt'],['cat-high-places','high-places'],['dog-bedtime-circles','bedtime-circles'],['cat-keyboard-moments','keyboard-moments'],['dog-color-vision','color-vision'],['cat-whiskers','whiskers'],['dog-nose-science','nose-science'],['cat-low-light-vision','low-light-vision']]){
      await page.locator('.pet-life-article > a').first().click();
      await page.waitForURL(base+'life/');
      await page.locator('#life-filter-species').selectOption(slug.startsWith('cat-')?'猫':'犬');
      if(await more.isVisible())await more.click();
      await page.locator('[data-life-article="'+slug+'"]').click();
      await page.waitForURL(base+'life/'+slug+'/');
      assert.equal(await page.locator('.pet-life-sources a').count(),2);
      assert.equal(await page.locator('.pet-life-related').count(),0);
      assert.equal(await page.locator('a[data-affiliate-link]').count(),0);
      if(['dog-color-vision','cat-whiskers','dog-nose-science','cat-low-light-vision'].includes(slug))assert.equal(await page.locator('.quiz-entry a').getAttribute('href'),base+'life/quiz/');
      await shot(shotName);
     }
     await page.locator((width<700?'.mobile-dock':'.topnav')+' a[href="'+base+'categories/pet-sheets/"]').click();
     await page.waitForURL(base+'categories/pet-sheets/');
     await shot('comparison');
     await page.locator((width<700?'.mobile-dock':'.topnav')+' a[href="'+base+'life/"]').click();
     await page.waitForURL(base+'life/');
     assert.deepEqual(errors,[]);
    }finally{await context.close();}
   }
  }finally{await browser.close();}
 }
 console.log('PET_LIFE_AUDIT '+JSON.stringify(results));
})().catch(e=>{console.error(e.stack||e.message);process.exitCode=1});
