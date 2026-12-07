// Capture both revisions with the same catalog. Only the original retailer
// thumbnails are fetched. Navigation, analytics and all other traffic stay local.
const { chromium, webkit } = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const base = 'https://stusaurus.github.io/pet-cost-jp/';
const out = path.resolve('audit-results/journal');
const images = new Map();

async function render(context, root, width, engine, revision) {
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.route('**/*', async route => {
    const url = new URL(route.request().url());
    if (url.href.startsWith(base)) {
      const rel = decodeURIComponent(url.pathname.slice(new URL(base).pathname.length));
      const file = path.resolve(root, rel.endsWith('/') || !rel ? rel + 'index.html' : rel);
      if (file.startsWith(root + path.sep) && fs.existsSync(file)) return route.fulfill({path:file});
    }
    if (route.request().resourceType() === 'image' && url.origin === 'https://thumbnail.image.rakuten.co.jp') {
      if (!images.has(url.href)) {
        images.set(url.href, context.request.get(url.href, {timeout:4500, maxRedirects:0})
          .then(async response => {
            try {
              const type = response.headers()['content-type'];
              return response.ok() && type?.startsWith('image/') ? {body:await response.body(), contentType:type} : null;
            } finally { await response.dispose(); }
          }).catch(() => null));
      }
      const image = await images.get(url.href);
      if (image) return route.fulfill(image);
    }
    return route.abort();
  });
  const dir = path.join(out, revision, engine, String(width));
  fs.mkdirSync(dir, {recursive:true});
  const visit = slug => page.goto(base + slug, {waitUntil:'domcontentloaded'});
  const shot = async name => {
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({path:path.join(dir, name + '.jpg'), quality:80, animations:'disabled'});
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 2), name + ' overflow');
  };
  await visit('');
  await shot('home');
  await visit('life/');
  await shot('journal');
  await visit('life/cat-litter-room/');
  await page.locator('.pet-life-related a').scrollIntoViewIfNeeded();
  await shot('article-to-product');
  await page.locator('.pet-life-related a').click();
  await page.waitForURL(base + 'categories/cat-litter/');
  for (const [category,group,usage] of [['cat-litter','paper','10'], ['pet-sheets','regular','5']]) {
    if (category === 'pet-sheets') await visit('categories/pet-sheets/');
    await shot(category);
    const lines = await page.locator('h1').evaluate(heading => {
      const byLine = new Map();
      const walker = document.createTreeWalker(heading, NodeFilter.SHOW_TEXT);
      const range = document.createRange();
      while (walker.nextNode()) {
        const node = walker.currentNode;
        for (let i = 0; i < node.length; i++) {
          range.setStart(node, i); range.setEnd(node, i + 1);
          const top = Math.round(range.getBoundingClientRect().top);
          byLine.set(top, (byLine.get(top) || '') + node.data[i]);
        }
      }
      return [...byLine.values()];
    });
    if (revision === 'after') assert(lines.at(-1).length > 1, 'Single-character last line: ' + lines);
    const conditionY = await page.locator('#comparison-conditions').evaluate(el => Math.round(el.getBoundingClientRect().top + scrollY));
    await page.locator('[data-group-button][data-group="' + group + '"]').click();
    const panel = page.locator('[data-usage-panel]');
    if (!await panel.evaluate(el => el.open)) await panel.locator('summary').click();
    await page.locator('[data-usage-input]').fill(usage);
    await page.locator('[data-usage-form] button[type=submit]').click();
    const result = page.locator('[data-featured-box]');
    assert(await result.locator('[data-featured-usage]').isVisible());
    const first = page.locator('[data-product-row]:visible').first();
    const price = Number(await first.getAttribute('data-total-price'));
    assert.equal(await result.locator('[data-featured-total]').innerText(), '商品総額 ¥' + price.toLocaleString('ja-JP'));
    await result.evaluate(el => window.scrollTo({top:el.getBoundingClientRect().top + scrollY - 100, behavior:'instant'}));
    const photo = result.locator('[data-featured-image]');
    await photo.evaluate(img => img.decode().catch(() => {}));
    await shot(category + '-result');
    const loaded = await photo.evaluate(img => img.naturalWidth > 0);
    if (!loaded && revision === 'after') assert(await result.locator('.listing-missing').isVisible());
    console.log(JSON.stringify({revision,engine,width,category,conditionY,lines,productPhoto:loaded}));
  }
  assert.deepEqual(errors, []);
}
(async () => {
  for (const [engine,type] of Object.entries({chromium,webkit})) {
    const browser = await type.launch();
    try {
      for (const width of [320,390,1440]) {
        for (const [revision,root] of [['before',process.argv[2]],['after','site']]) {
          const context = await browser.newContext({viewport:{width,height:width===1440?900:844},locale:'ja-JP',reducedMotion:'reduce'});
          try { await render(context,path.resolve(root),width,engine,revision); }
          finally { await context.close(); }
        }
      }
    } finally { await browser.close(); }
  }
})().catch(error => {console.error(error);process.exitCode=1;});
