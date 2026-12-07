(() => {
  const TEST_KEY = 'pet_cost_operator_test_v1';
  const params = new URLSearchParams(location.search);
  let operator = false;
  try { operator = localStorage.getItem(TEST_KEY) === '1'; } catch (_) {}
  const testValue = params.get('test') ?? params.get('operator_test');
  if (testValue === '1' || testValue === '0') {
    operator = testValue === '1';
    try { if (operator) localStorage.setItem(TEST_KEY, '1'); else localStorage.removeItem(TEST_KEY); } catch (_) {}
    const url = new URL(location.href);
    url.searchParams.delete('test');
    url.searchParams.delete('operator_test');
    try { history.replaceState(history.state, '', url.href); } catch (_) {}
  }
  const send = (name, data = {}) => {
    if (typeof window.gtag !== 'function') return;
    window.gtag('event', name, { site_id: 'pet-cost-jp', ...data, ...(operator ? { operator_test: '1' } : {}) });
  };
  window.petCostTrack = send;
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
  const formatYen = (value) => {
    if (!Number.isFinite(value) || value < 0) return '-';
    if (value < 10) return '¥' + value.toFixed(2);
    if (value < 100) return '¥' + value.toFixed(1);
    return '¥' + Math.round(value).toLocaleString('ja-JP');
  };
  const relativeLabel = (value, median) => {
    if (!(value > 0) || !(median > 0)) return '比較対象なし';
    const diff = (value - median) / median * 100;
    if (Math.abs(diff) < 2) return '中央値付近';
    return '中央値より' + Math.abs(diff).toFixed(0) + '%' + (diff < 0 ? '安い' : '高い');
  };
  const number = (row, key) => Number(row?.dataset[key] || 0);
  const unit = row => number(row, 'rowUnitPrice');
  const total = row => number(row, 'totalPrice');
  const quantity = row => number(row, 'quantity');
  const name = row => row?.dataset.displayName || row?.dataset.itemName || '';
  const text = (selector, value, root = document) => { const node = $(selector, root); if (node) node.textContent = value; };
  const element = (tag, className, value) => {
    const node = document.createElement(tag);
    node.className = className;
    if (value !== undefined) node.textContent = value;
    return node;
  };
  const motionAllowed = () => !(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  const respond = (node) => {
    if (!node || !motionAllowed()) return;
    node.classList.remove('result-changed');
    void node.offsetWidth;
    node.classList.add('result-changed');
    node.addEventListener('animationend', () => node.classList.remove('result-changed'), { once: true });
  };
  const setBar = (node, value, maximum) => {
    if (node) node.style.setProperty('--bar', (maximum > 0 ? Math.max(0, Math.min(100, value / maximum * 100)) : 0).toFixed(2) + '%');
  };

  document.addEventListener('DOMContentLoaded', () => {
    const category = document.body.dataset.categoryId || '';
    // An unavailable listing image must not resemble a product or hide its
    // verified specifications, prices, and retailer links. No replacement URL.
    const imageSelector = 'img[data-sheet-product-image], img[data-litter-product-image], img[data-system-product-image]';
    const showImageUnavailable = img => {
      const figure = img.closest('.sheet-spec-figure');
      if (!figure || figure.dataset.imageUnavailable === '1') return;
      figure.dataset.imageUnavailable = '1';
      img.hidden = true;
      const caption = $('figcaption', figure);
      if (caption) caption.hidden = true;
      const notice = element('p', 'sheet-spec-image-unavailable', '商品画像を表示できません');
      figure.appendChild(notice);
    };
    document.addEventListener('error', event => {
      if (event.target instanceof HTMLImageElement && event.target.matches(imageSelector)) showImageUnavailable(event.target);
    }, true);
    $$(imageSelector).forEach(img => {
      if (img.complete && img.naturalWidth === 0) showImageUnavailable(img);
    });
    const featuredImage = $('[data-featured-image]');
    const missingImage = $('.listing-missing');
    function showFeaturedImage(available) {
      if (!featuredImage || !missingImage) return;
      featuredImage.hidden = !available;
      missingImage.hidden = available;
    }
    if (featuredImage) {
      featuredImage.addEventListener('error', () => showFeaturedImage(false));
      featuredImage.addEventListener('load', () => showFeaturedImage(true));
      if (featuredImage.complete) showFeaturedImage(featuredImage.naturalWidth > 0);
    }
    const HOME_KEY = 'pet_cost_household_v1';
    let household = {};
    try { const stored = JSON.parse(localStorage.getItem(HOME_KEY) || '{}'); if (stored && typeof stored === 'object' && !Array.isArray(stored)) household = stored; } catch (_) {}
    const metric = $('[data-metric]')?.dataset.metric || 'per_sheet';
    const metricLabel = $('[data-metric-label]')?.dataset.metricLabel || '1枚';
    const quantityLabel = row => quantity(row).toLocaleString('ja-JP', { maximumFractionDigits: 6 }) + (metric === 'per_liter' ? 'L' : '枚');
    const allRows = [...document.querySelectorAll('[data-product-row]')].sort((a, b) => unit(a) - unit(b));
    const mobileBest = (() => {
      if (!category || !allRows.length) return null;
      const bar = element('aside', 'mobile-best');
      bar.hidden = true;
      bar.dataset.mobileBest = '1';
      bar.setAttribute('aria-label', '掲載単価最小の商品（送料別商品の送料は未加算）');
      const copy = element('div', 'mobile-best-copy');
      const label = element('span', 'mobile-best-label', '掲載単価最小');
      label.dataset.mobileBestLabel = '1';
      const price = element('strong', 'mobile-best-price', '-');
      price.dataset.mobileBestPrice = '1';
      const sub = element('span', 'mobile-best-sub', '');
      sub.dataset.mobileBestSub = '1';
      copy.append(label, price, sub);
      const link = element('a', 'btn mobile-best-link', '楽天で確認');
      link.dataset.mobileBestLink = '1';
      bar.append(copy, link);
      document.body.appendChild(bar);
      return bar;
    })();
    let visibleRows = [];
    let activeGroup = '';
    let activeLabel = '';
    let angleRole = 'unit';
    let stats = { min: 0, median: 0, minTotal: 0, maxQuantity: 0 };
    let calcActive = false;
    const usagePeriod = $('[data-usage-form]')?.dataset.usagePeriod || 'day';
    const periodDays = { day: 1, week: 7, month: 30 }[usagePeriod];
    const periodLabel = { day: '1日', week: '1週間', month: '1か月' }[usagePeriod];
    let usage = null;
    let stockSheets = 0; // Non-persistent, current size only.
    let stockValid = true;
    let stockCommitted = false; // Explicit inventory input, never restored or sent as a value.
    let stockCalculationReported = false; // At most one successful use per page view.
    let lastUsageEvent = 'null';
    const decimal = value => value.toLocaleString('ja-JP', { maximumFractionDigits: 1 });
    const daysText = value => value < 1 ? '1日未満' : decimal(value) + '日';
    const monthlyYen = value => '¥' + Math.round(value).toLocaleString('ja-JP');
    function saveHome() {
      if (!category || !activeGroup) return;
      household[category] = { group: activeGroup, usage };
      try { localStorage.setItem(HOME_KEY, JSON.stringify(household)); } catch (_) {}
    }
    function usageValues(row) {
      if (!usage || !row) return null;
      const duration = quantity(row) / usage;
      const days = duration * periodDays;
      const span = duration < .1 ? '0.1未満' : decimal(duration);
      const supply = usagePeriod === 'month' ? (duration < .1 ? '0.1か月未満' : '約' + span + 'か月分') : usagePeriod === 'week' ? (duration < .1 ? '0.1週間未満' : '約' + span + '週間分') : days < 1 ? '1日未満' : '約' + daysText(days) + '分';
      return { days, supply, monthly: unit(row) * usage * 30 / periodDays };
    }
    function appendSheetPurchasePlan(mount, row) {
      if (category !== 'pet-sheets' || !row || !usage ||
          !stockValid || typeof window.petCostSheetPurchaseWithStock !== 'function') return;
      const plan = window.petCostSheetPurchaseWithStock(quantity(row), total(row), usage, stockSheets);
      if (!plan) return;
      const container = element('section', 'sheet-purchase-plan');
      container.dataset.sheetPurchasePlan = '1';
      container.setAttribute('aria-label', '30日分を買うときの商品代金');
      container.appendChild(element('strong', 'sheet-purchase-title', plan.noBuy ? '今は買い足し不要' : '在庫を引いた30日分の買い足し'));
      const metrics = element('div', 'sheet-purchase-metrics');
      const cells = [
        ['必要枚数', plan.sheetsRequired.toLocaleString('ja-JP') + '枚'],
        ['手持ち在庫', plan.stockSheets.toLocaleString('ja-JP') + '枚'],
        ['不足枚数', plan.shortage.toLocaleString('ja-JP') + '枚'],
        ['購入するセット数', plan.setsToBuy.toLocaleString('ja-JP') + 'セット'],
        ['余る枚数', plan.remainingSheets.toLocaleString('ja-JP') + '枚'],
      ];
      for (const [label, amount] of cells) {
        const cell = element('div', 'sheet-purchase-metric');
        cell.append(element('span', '', label), element('b', '', amount));
        metrics.appendChild(cell);
      }
      const cashCell = element('div', 'sheet-purchase-metric sheet-purchase-cash');
      const priceLabel = row.dataset.shipping === '送料込み'
        ? '購入時の掲載価格（送料込み表示）'
        : '購入時の商品代金（送料未加算）';
      cashCell.append(element('span', '', priceLabel),
                      element('b', '', monthlyYen(plan.purchaseTotal)));
      metrics.appendChild(cashCell);
      container.appendChild(metrics);
      container.appendChild(element('p', 'sheet-purchase-note',
        (plan.noBuy ? '今のサイズの手持ち在庫で、30日分の予定量をまかなえます。追加購入は不要です。' : '同じ商品を' + plan.setsToBuy + 'セット購入する計算です。') + '価格は取得時点の参考値。' +
        '地域別の追加送料・在庫・販売単位・吸収力は販売店でご確認ください。' +
        '月の消費額の目安とは異なります。'));
      mount.appendChild(container);
    }

    function updateSheetMarketplace() {
      const section = $('#sheet-marketplace');
      if (!section || category !== 'pet-sheets') return;
      const calculate = window.petCostSheetPurchaseWithStock;
      const byJan = new Map();
      const yen = n => n.toLocaleString('ja-JP') + '円';
      for (const card of $$('[data-sheet-marketplace-jan]', section)) {
        const mount = $('[data-sheet-mall-plan]', card);
        const offers = $$('[data-sheet-mall-price]', card);
        const count = Number(card.dataset.sheetMallCount);
        const packs = Number(card.dataset.sheetMallPacks);
        const selected = Boolean(activeGroup && activeGroup === card.dataset.sheetMallGroup);
        const plans = selected && stockValid && usage > 0 && typeof calculate === 'function'
          ? offers.map(o => calculate(count, Number(o.dataset.sheetMallPrice), usage, stockSheets)) : [];
        const valid = plans.length === 2 && plans.every(Boolean);
        mount.hidden = !valid;
        mount.textContent = valid ? '30日分：必要' + plans[0].sheetsRequired + '枚・不足' + plans[0].shortage +
          '枚 → ' + (plans[0].noBuy ? '買い足し不要' : plans[0].setsToBuy + 'セット購入（計' +
          (plans[0].setsToBuy * packs) + 'パック）') + '・余り' + plans[0].remainingSheets + '枚' : '';
        offers.forEach((o,i) => {
          const output = $('[data-sheet-mall-monthly]', o);
          output.hidden = !valid;
          output.textContent = valid ? '30日分の商品代金（送料未加算）：' + yen(plans[i].purchaseTotal) : '';
        });
        const panel = $('[data-sheet-shipping-panel]', card);
        if (panel) {
          const fields = $$('[data-sheet-shipping]', panel);
          const result = $('[data-sheet-shipping-result]', panel);
          const buying = valid && !plans[0].noBuy;
          const key = buying ? String(plans[0].setsToBuy) : '';
          if (panel.dataset.quantityKey !== key) {
            fields.forEach(input => { input.value = ''; input.removeAttribute('aria-invalid'); });
            panel.dataset.quantityKey = key;
          }
          panel.hidden = !buying;
          if (!buying) {
            panel.open = false;
            result.textContent = '';
          } else {
            const parsed = fields.map(input => {
              const raw = input.value.normalize('NFKC').trim();
              const ok = /^[0-9]{1,7}$/.test(raw);
              input.setAttribute('aria-invalid', String(raw !== '' && !ok));
              return ok ? Number(raw) : null;
            });
            if (fields.length !== 2 || parsed.some(n => n === null)) {
              result.textContent = fields.some(input => input.getAttribute('aria-invalid') === 'true')
                ? '送料は0〜9,999,999円の整数で入力してください。'
                : '両店舗の注文送料が分かると、送料込みの試算を表示します。';
            } else {
              const totals = plans.map((p,i) => p.purchaseTotal + parsed[i]);
              if (!totals.every(Number.isSafeInteger)) {
                result.textContent = '金額が大きすぎるため試算できません。';
              } else {
                const delta = totals[0] - totals[1];
                const verdict = delta === 0 ? '同額' :
                  (delta < 0 ? '楽天市場' : 'Yahoo!ショッピング') + 'が' + yen(Math.abs(delta)) + '低い';
                result.textContent = '入力送料込みの試算：楽天 ' + yen(totals[0]) + ' ／ Yahoo! ' + yen(totals[1]) +
                  '。' + verdict + '（この販売規格の表示中の2販売店のみ・入力値による試算）';
              }
            }
          }
        }
        if (!valid) continue;
        const jan = card.dataset.sheetMarketplaceJan;
        if (!byJan.has(jan)) byJan.set(jan, []);
        const entries = byJan.get(jan);
        offers.forEach((o,i) => entries.push({
          key: card.dataset.sheetMallKey, count, packs, plan: plans[i],
          name: $('h3', card).textContent, mall: $('[data-affiliate-link]', o).dataset.merchant
        }));
      }
      const summary = $('[data-sheet-mall-summary]', section);
      summary.replaceChildren();
      for (const entries of byJan.values()) {
        if (new Set(entries.map(e => e.key)).size < 2) continue;
        const cheapest = Math.min(...entries.map(e => e.plan.purchaseTotal));
        const winners = entries.filter(e => e.plan.purchaseTotal === cheapest);
        if (winners[0].plan.noBuy) {
          summary.appendChild(element('p', '', winners[0].name + '：手持ち在庫で足ります。買い足し不要（0円）。'));
          continue;
        }
        summary.appendChild(element('p', '', '同一商品・掲載販売規格の中で商品代金が最小：' +
          winners.map(e => e.name + '／' + (e.mall === 'rakuten' ? '楽天市場' : 'Yahoo!ショッピング') +
            ' ' + e.plan.setsToBuy + 'セット').join('・') + '、' + yen(cheapest) +
          '（送料未加算・同一販売規格を繰り返し購入する場合。異なる規格の組み合わせは未計算）'));
      }
      summary.hidden = !summary.childElementCount;
    }

    function litterPurchase(liters, price, monthlyLiters) {
      if (![liters, price, monthlyLiters].every(v => Number.isFinite(v) && v > 0)) return null;
      // Round only the division's floating-point noise near an integer boundary.
      const ratio = monthlyLiters / liters;
      const nearest = Math.round(ratio);
      const sets = Math.max(1, Math.abs(ratio - nearest) <= Number.EPSILON * Math.max(1, ratio) * 4 ? nearest : Math.ceil(ratio));
      const payable = sets * price;
      if (!Number.isSafeInteger(sets) || sets > 1000000 || !Number.isSafeInteger(payable)) return null;
      return {sets, payable, remaining: Math.max(0, sets * liters - monthlyLiters)};
    }
    function updateLitterMarketplace() {
      const section = $('#litter-marketplace');
      if (!section || category !== 'cat-litter') return;
      const cards = $$('[data-litter-marketplace-jan]', section);
      let shown = 0;
      for (const card of cards) {
        card.hidden = Boolean(activeGroup && activeGroup !== 'all' && activeGroup !== card.dataset.litterMallGroup);
        if (!card.hidden) shown++;
        const liters = Number(card.dataset.litterMallLiters);
        const packs = Number(card.dataset.litterMallPacks || 1);
        const offers = $$('[data-litter-mall-price]', card);
        const plans = offers.map(o => litterPurchase(liters, Number(o.dataset.litterMallPrice), usage));
        const valid = plans.length === 2 && plans.every(Boolean);
        const plan = $('[data-litter-mall-plan]', card);
        plan.hidden = !valid;
        plan.textContent = valid ? '30日分：' + usage.toLocaleString('ja-JP', {maximumFractionDigits:6}) + 'L → ' +
          plans[0].sets.toLocaleString('ja-JP') + (packs === 1 ? '袋購入' : 'セット購入（計' + (plans[0].sets * packs).toLocaleString('ja-JP') + '袋）') + '・残り' +
          plans[0].remaining.toLocaleString('ja-JP', {maximumFractionDigits:6}) + 'L（商品代金の差 ' +
          Math.abs(plans[0].payable - plans[1].payable).toLocaleString('ja-JP') + '円）' : '';
        offers.forEach((o,i) => {
          const total = $('[data-litter-mall-total]', o);
          total.hidden = !valid;
          total.textContent = valid ? '30日分の商品代金（送料未加算）：' + plans[i].payable.toLocaleString('ja-JP') + '円' : '';
        });
        const shippingPanel = $('[data-litter-shipping-panel]', card);
        if (shippingPanel) {
          const fields = $$('[data-litter-shipping]', shippingPanel);
          const result = $('[data-litter-shipping-result]', shippingPanel);
          const quantityKey = valid ? String(plans[0].sets) : '';
          if (shippingPanel.dataset.quantityKey !== quantityKey) {
            fields.forEach(input => { input.value = ''; input.removeAttribute('aria-invalid'); });
            shippingPanel.dataset.quantityKey = quantityKey;
          }
          shippingPanel.hidden = !valid;
          if (!valid) {
            result.textContent = '';
            shippingPanel.open = false;
          } else {
            const parsed = fields.map(input => {
              const raw = input.value.trim();
              const ok = /^[0-9]{1,7}$/.test(raw);
              input.setAttribute('aria-invalid', String(raw !== '' && !ok));
              return ok ? Number(raw) : null;
            });
            const yen = value => value.toLocaleString('ja-JP') + '円';
            if (fields.length !== 2 || parsed.some(v => v === null)) {
              result.textContent = fields.some(input => input.getAttribute('aria-invalid') === 'true')
                ? '送料は0〜9,999,999円の整数で入力してください。'
                : '両方の注文送料が分かると、送料込みの試算を表示します。';
            } else {
              const totals = plans.map((p,i) => p.payable + parsed[i]);
              if (!totals.every(Number.isSafeInteger)) {
                result.textContent = '金額が大きすぎるため試算できません。';
              } else {
                const delta = totals[0] - totals[1];
                const verdict = delta === 0 ? '同額' : (delta < 0 ? '楽天市場' : 'Yahoo!ショッピング') + 'が' + yen(Math.abs(delta)) + '低い';
                result.textContent = '入力送料込みの試算：楽天 ' + yen(totals[0]) + ' ／ Yahoo! ' + yen(totals[1]) + '。' + verdict + '（表示中の2販売店のみ・入力値による試算）';
              }
            }
          }
        }
      }
      const discovery = $('[data-litter-discovery]', section);
      if (discovery) {
        discovery.hidden = shown === 0;
        const condition = activeGroup || 'all';
        const changed = discovery.dataset.indexCondition !== condition;
        $$('[data-litter-index-group]', discovery).forEach(index => {
          const selected = condition === index.dataset.litterIndexGroup;
          index.hidden = condition !== 'all' && !selected;
          if (changed) index.open = selected;
        });
        discovery.dataset.indexCondition = condition;
      }
      $('[data-litter-marketplace-empty]', section).hidden = shown !== 0;
    }

    function appendLitterPurchasePlan(mount, row) {
      // The entered L/month is a household observation, never a recommended usage rate.
      // An offer can contain multiple bags; one purchased set is not necessarily one bag.
      if (category !== 'cat-litter' || !row || !(usage > 0) ||
          !(quantity(row) > 0) || !(total(row) > 0)) return;
      const purchase = litterPurchase(quantity(row), total(row), usage);
      if (!purchase) return;
      const {sets, payable, remaining} = purchase;
      const liters = value => value.toLocaleString('ja-JP', { maximumFractionDigits: 6 }) + 'L';
      const container = element('section', 'sheet-purchase-plan');
      container.dataset.litterPurchasePlan = '1';
      container.setAttribute('aria-label', '猫砂30日分の購入セット数と商品代金');
      container.appendChild(element('strong', 'sheet-purchase-title', '30日分を買うなら'));
      const metrics = element('div', 'sheet-purchase-metrics');
      for (const [label, value] of [
        ['30日で使う量', liters(usage)],
        ['この商品の販売総容量', liters(quantity(row))],
        ['購入する商品セット数', sets.toLocaleString('ja-JP') + 'セット'],
        ['購入後に残る量', liters(remaining)]
      ]) {
        const cell = element('div', 'sheet-purchase-metric');
        cell.append(element('span', '', label), element('b', '', value));
        metrics.appendChild(cell);
      }
      const cash = element('div', 'sheet-purchase-metric sheet-purchase-cash');
      const shipping = row.dataset.shipping === '送料込み'
        ? '商品代金の合計（送料込み表示）'
        : '商品代金の合計（送料未加算）';
      cash.append(element('span', '', shipping), element('b', '', monthlyYen(payable)));
      metrics.appendChild(cash);
      container.appendChild(metrics);
      container.appendChild(element('p', 'sheet-purchase-note',
        'これは販売単位ごとの購入計算です。1セットに複数袋が入る商品もあります。' +
        '30日分の消費額の目安とは異なります。素材・用途を確かめ、地域別追加送料・在庫・' +
        '実際の注文総額は販売店で確認してください。'));
      mount.appendChild(container);
    }

    function renderUsage(mount, row) {
      if (!mount) return;
      const values = usageValues(row);
      mount.hidden = !values;
      mount.replaceChildren();
      if (!values) return;
      mount.appendChild(element('p', 'usage-equation', quantityLabel(row) + ' ÷ ' + periodLabel + usage.toLocaleString('ja-JP') + (metric === 'per_liter' ? 'L' : '枚')));
      const metrics = element('div', 'usage-metrics');
      const supply = element('div', 'usage-metric'); supply.appendChild(element('span', '', 'うちの使用量なら')); supply.appendChild(element('b', '', values.supply)); metrics.appendChild(supply);
      const cost = element('div', 'usage-metric'); cost.appendChild(element('span', '', '月の費用（30日分）')); cost.appendChild(element('b', '', '約' + monthlyYen(values.monthly))); metrics.appendChild(cost);
      mount.appendChild(metrics);
      mount.appendChild(element('p', 'usage-footnote', '新品を使い始めてから' + (values.days < 1 ? '1日未満' : '約' + daysText(values.days)) + 'で使い切る計算。送料別の送料は未加算。'));
      appendSheetPurchasePlan(mount, row);
      appendLitterPurchasePlan(mount, row);
    }
    function updateLitterSwitch() {
      if (category !== 'cat-litter') return;
      const input = $('[data-litter-current-unit-price]');
      const output = $('[data-litter-switch-result]');
      if (!input || !output) return;
      const raw = input.value.trim();
      const current = Number(raw);
      if (raw && (!Number.isFinite(current) || current <= 0 || current > 1000000)) {
        output.textContent = '今の1L単価は0より大きい100万円以下の数値で入力してください。';
        return;
      }
      if (!(usage > 0) || !activeGroup || activeGroup === 'all' || !visibleRows.length) {
        output.textContent = '素材を選び、月間使用量と今の1L単価を入力すると差額を表示します。';
        return;
      }
      const packLitersInput = $('[data-litter-current-pack-liters]');
      const packPriceInput = $('[data-litter-current-pack-price]');
      const litersRaw = packLitersInput?.value.trim() || '';
      const priceRaw = packPriceInput?.value.trim() || '';
      if (litersRaw || priceRaw) {
        const packLiters = Number(litersRaw), packPrice = Number(priceRaw);
        if (!litersRaw || !priceRaw || !Number.isFinite(packLiters) ||
            !Number.isFinite(packPrice) || packLiters < 0.01 ||
            packLiters > 1000000 || packPrice <= 0 || packPrice > 100000000 || !Number.isSafeInteger(packPrice)) {
          output.textContent = '現在の商品の1セット総容量（L）と税込価格（円）を両方、正しい数値で入力してください。';
          return;
        }
      }
      const candidate = visibleRows[0];
      const candidateUnit = unit(candidate);
      if (!(candidateUnit > 0)) { output.textContent = '比較可能な価格がありません。'; return; }
      if (litersRaw && priceRaw) {
        const packLiters = Number(litersRaw), packPrice = Number(priceRaw);
        const candidateLiters = quantity(candidate), candidatePrice = total(candidate);
        const oldSets = Math.ceil(usage / packLiters);
        const newSets = Math.ceil(usage / candidateLiters);
        const oldTotal = oldSets * packPrice, newTotal = newSets * candidatePrice;
        if (!(candidateLiters > 0) || !(candidatePrice > 0) ||
            !Number.isSafeInteger(oldSets) || !Number.isSafeInteger(newSets) ||
            !Number.isSafeInteger(oldTotal) || !Number.isSafeInteger(newTotal)) {
          output.textContent = '購入セット数を安全に計算できません。入力値を確認してください。';
          return;
        }
        output.textContent = '30日分の購入計画：現在の商品 ' + oldSets + 'セット・' +
          monthlyYen(oldTotal) + '・余剰' + (oldSets * packLiters - usage).toLocaleString('ja-JP', {maximumFractionDigits: 6}) +
          'L／比較先 ' + newSets + 'セット・' + monthlyYen(newTotal) +
          '・余剰' + (newSets * candidateLiters - usage).toLocaleString('ja-JP', {maximumFractionDigits: 6}) +
          'L。差額 ' + monthlyYen(Math.abs(oldTotal - newTotal)) +
          (oldTotal > newTotal ? '（比較先が安い）' : oldTotal < newTotal ? '（比較先が高い）' : '（同額）') +
          '。送料別商品の送料・追加送料・適合性は未反映。購入前に販売店で確認してください。';
        return;
      }
      if (!raw) { output.textContent = '今の1L単価、または現在のセット容量と価格を入力してください。'; return; }
      const difference = (current - candidateUnit) * usage;
      const amount = Math.round(Math.abs(difference));
      output.textContent = '現在の消費額目安：約' + monthlyYen(current * usage) +
        '／比較先の消費額目安：約' + monthlyYen(candidateUnit * usage) +
        '。差額は月約' + monthlyYen(amount) +
        (difference > 0 ? '安い計算' : difference < 0 ? '高い計算' : 'でほぼ同額') +
        'です（掲載単価最小の商品との試算）。送料・購入セット単位・適合性を反映した支払総額ではありません。';
    }
    function updateUsage() {
      updateSheetMarketplace();
      updateLitterMarketplace();
      if (category === 'pet-sheets') {
        document.querySelectorAll('[data-usage-preset]').forEach(button => {
          const selected = Number(button.dataset.usagePreset) === usage;
          button.setAttribute('aria-pressed', String(selected));
        });
      }
      const note = $('[data-usage-scale-note]'); if (note) note.hidden = !usage;
      text('[data-open-usage]', usage ? '使用量を変える' : '使用量を入れる');
      text('[data-usage-teaser]', usage ? periodLabel + usage.toLocaleString('ja-JP') + (metric === 'per_liter' ? 'L' : '枚') + 'で比較中' : '任意 · どのくらい持つ？');
      updateLitterSwitch();
      renderUsage($('[data-featured-usage]'), visibleRows[0]);
      const picks = anglePicks();
      renderUsage($('[data-angle-usage]'), picks[angleRole]);
      allRows.forEach(row => {
        const mount = $('[data-row-usage]', row), values = usageValues(row);
        if (mount) { mount.hidden = !values; mount.textContent = values ? values.supply + ' · 30日分 約' + monthlyYen(values.monthly) : ''; }
      });
      $$('[data-top3-card]').forEach((link, i) => {
        let mount = $('[data-top3-usage]', link);
        if (!mount) { mount = element('span', 'top3-usage'); mount.dataset.top3Usage = '1'; $('.top3-copy', link)?.appendChild(mount); }
        const values = usageValues(visibleRows[i]);
        mount.hidden = !values; mount.textContent = values ? values.supply + ' · 30日分 約' + monthlyYen(values.monthly) : '';
      });
      const maxDays = Math.max(...Object.values(picks).map(row => usageValues(row)?.days || 0), 1);
      $$('[data-angle-card]').forEach(button => {
        const values = usageValues(picks[button.dataset.angleRole]);
        let mount = $('[data-angle-lifetime]', button);
        if (!mount) { mount = element('span', 'angle-lifetime'); mount.dataset.angleLifetime = '1'; button.appendChild(mount); }
        mount.hidden = !values; mount.replaceChildren();
        if (values) {
          mount.appendChild(element('span', '', values.supply));
          const track = element('span', 'bar-track'); const bar = element('i', 'bar-fill'); setBar(bar, values.days, maxDays); track.appendChild(bar); mount.appendChild(track);
        }
      });
    }
    function reportStockCalculation() {
      if (category !== 'pet-sheets' || stockCalculationReported || !stockCommitted ||
          !stockValid || !(stockSheets > 0) || !(usage > 0) || !visibleRows.length ||
          !$('[data-featured-usage] [data-sheet-purchase-plan]')) return;
      stockCalculationReported = true;
      send('pet_sheet_stock_calculated', { category_id: 'pet-sheets', conversion_source: 'stock_input', stock_entered: true });
    }
    function setSheetStock(commit = false) {
      if (category !== 'pet-sheets') return;
      const input = $('[data-sheet-stock-input]'), error = $('[data-sheet-stock-error]');
      if (!input) return;
      const raw = input.value.trim();
      const valid = /^\d+$/.test(raw) && Number.isSafeInteger(Number(raw)) && Number(raw) <= 100000;
      stockValid = valid;
      if (valid) stockSheets = Number(raw);
      if (commit && valid && stockSheets > 0) stockCommitted = true;
      input.setAttribute('aria-invalid', String(!valid));
      if (error) {
        error.hidden = valid;
        error.textContent = valid ? '' : '0〜100000枚の整数で入力してください。購入額は計算しません。';
      }
      updateAngles();
      updateUsage();
      if (commit) reportStockCalculation();
    }
    function setUsage(emit = false, clear = false) {
      const input = $('[data-usage-input]'), error = $('[data-usage-error]');
      if (!input) return;
      if (clear) input.value = '';
      const empty = !input.value.trim();
      const value = empty ? null : readInput('[data-usage-input]');
      usage = value;
      input.setAttribute('aria-invalid', String(!empty && value === null));
      if (error) { error.hidden = empty || value !== null; error.textContent = '0より大きい、いつもの使用量を入力してください。'; }
      saveHome();
      if (category === 'pet-sheets') updateAngles();
      updateUsage();
      if (emit) reportStockCalculation();
      if (emit && (empty || value !== null) && lastUsageEvent !== String(value)) {
        lastUsageEvent = String(value);
        send('pet_usage_change', { category_id: category, filter_value: activeGroup, usage_period: usagePeriod, usage_enabled: value !== null });
      }
      if (!empty && value !== null) respond($('[data-featured-usage]'));
    }

    function affiliate(link, row, position, source) {
      if (!link || !row) return;
      link.href = row.dataset.url;
      link.target = '_blank';
      link.rel = 'nofollow sponsored noopener';
      Object.assign(link.dataset, { affiliateLink: '1', merchant: 'rakuten', categoryId: category, itemId: row.dataset.itemId || '', itemName: row.dataset.itemName || '', metric, unitPrice: String(unit(row)), position: String(position), conversionSource: source });
    }
    // The Rakuten ranking's fixed purchase link must not masquerade as the
    // selected listing while the independent two-mall comparison is on screen.
    const activeMarketplace = category === 'pet-sheets' ? $('#sheet-marketplace') : category === 'cat-litter' ? $('#litter-marketplace') : category === 'system-toilet-sheets' ? $('#system-sheet-marketplace') : null;
    function syncMobileBestVisibility() {
      if (!mobileBest) return;
      let comparing = false;
      if (activeMarketplace && window.matchMedia('(max-width:699px)').matches) {
        const rect = activeMarketplace.getBoundingClientRect();
        const top = $('.topnav')?.getBoundingClientRect().height || 48;
        const dock = $('.mobile-dock')?.getBoundingClientRect().height || 61;
        comparing = rect.height > 0 && rect.bottom > top && rect.top < window.innerHeight - dock;
      }
      const show = Boolean(visibleRows[0]) && !comparing;
      mobileBest.hidden = !show;
      document.body.classList.toggle('has-mobile-best', show);
    }
    function updateMobileBest() {
      if (!mobileBest) return;
      const row = visibleRows[0];
      syncMobileBestVisibility();
      if (!row) return;
      text('[data-mobile-best-label]', (activeGroup === 'all' ? '素材指定なし' : activeLabel) + 'の掲載単価最小', mobileBest);
      text('[data-mobile-best-price]', formatYen(unit(row)) + ' / ' + metricLabel, mobileBest);
      text('[data-mobile-best-sub]', '商品総額 ' + formatYen(total(row)) + ' · ' + (row.dataset.shipping || '送料は楽天で確認'), mobileBest);
      affiliate($('[data-mobile-best-link]', mobileBest), row, 1, 'mobile_best_bar');
    }
    function reasons(row) {
      const result = [];
      if (unit(row) > 0 && Math.abs(unit(row) - stats.min) < 1e-9) result.push(['unit', '商品価格の単価最小']);
      if (stats.median > 0 && unit(row) < stats.median * .98) result.push(['median', relativeLabel(unit(row), stats.median)]);
      if (total(row) > 0 && Math.abs(total(row) - stats.minTotal) < 1e-9) result.push(['total', '商品価格が最小']);
      if (quantity(row) > 0 && Math.abs(quantity(row) - stats.maxQuantity) < 1e-9) result.push(['bulk', '最大容量']);
      return result;
    }
    function updateReasons(row) {
      const mount = $('[data-value-badges]', row);
      if (!mount) return;
      const values = reasons(row);
      mount.replaceChildren();
      values.forEach(([role, value], index) => {
        const badge = element('span', 'value-badge' + (index === 0 ? ' is-primary' : ' value-badge-secondary'), value);
        badge.dataset.reasonRole = role;
        mount.appendChild(badge);
      });
      if (!values.length) mount.appendChild(element('span', 'value-badge', relativeLabel(unit(row), stats.median)));
    }
    function updateFeatured() {
      const box = $('[data-featured-box]');
      if (!box) return;
      const row = visibleRows[0];
      box.hidden = !row;
      if (!row) return;
      text('[data-featured-condition]', (activeGroup === 'all' ? '素材を問わず：' : 'あなたの条件：') + activeLabel + ' · ' + visibleRows.length + '件を比較');
      const tied = visibleRows.filter(r => Math.abs(unit(r) - stats.min) < 1e-9).length;
      const priceScope = row.dataset.shipping === '送料込み' ? '送料込み' : '送料未加算';
      const rankLabel = (activeGroup === 'all' && category === 'cat-litter' ? '素材を問わず比較した' : 'この条件の') + '掲載単価最小（' + priceScope + '）';
      text('[data-featured-badge]', rankLabel + (tied > 1 ? '（同単価 ' + tied + '件）' : ''));
      text('[data-featured-unit]', formatYen(unit(row)));
      text('[data-featured-diff]', relativeLabel(unit(row), stats.median));
      text('[data-featured-gap-amount]', formatYen(stats.median - unit(row)) + ' / ' + metricLabel + 'の差');
      text('[data-answer-min-value]', formatYen(unit(row)));
      text('[data-answer-median-value]', formatYen(stats.median));
      setBar($('[data-answer-min-bar]'), unit(row), Math.max(unit(row), stats.median));
      setBar($('[data-answer-median-bar]'), stats.median, Math.max(unit(row), stats.median));
      text('[data-featured-formula]', formatYen(total(row)) + ' ÷ ' + quantityLabel(row) + ' = ' + formatYen(unit(row)));
      text('[data-featured-title]', name(row));
      text('[data-featured-shop]', row.dataset.shop || '');
      text('[data-featured-total]', '商品総額 ' + formatYen(total(row)));
      text('[data-featured-quantity]', quantityLabel(row) + ' · ' + row.dataset.quantityEvidence);
      text('[data-featured-shipping]', row.dataset.shipping || '送料は楽天で確認');
      if (featuredImage) {
        const src = row.dataset.image;
        if (!src) featuredImage.removeAttribute('src');
        else if (src !== featuredImage.getAttribute('src')) featuredImage.src = src;
        showFeaturedImage(Boolean(src) && (!featuredImage.complete || featuredImage.naturalWidth > 0));
      }
      const mount = $('[data-featured-reasons]');
      if (mount) {
        mount.replaceChildren();
        reasons(row).filter(([role]) => role !== 'median').forEach(([role, value], index) => {
          const span = element('span', 'cover-reason' + (index === 0 ? ' is-primary' : ''), value);
          span.dataset.reasonRole = role;
          mount.appendChild(span);
        });
      }
      affiliate($('[data-affiliate-link]', box), row, 1, 'featured_product');
    }
    function updateTop3() {
      const strip = $('[data-top3-strip]');
      if (!strip) return;
      strip.replaceChildren();
      const max = Math.max(stats.median, ...visibleRows.slice(0, 3).map(unit), 1);
      visibleRows.slice(0, 3).forEach((row, index) => {
        const link = element('a', 'top3-card');
        link.dataset.top3Card = '1';
        affiliate(link, row, index + 1, 'top3_snapshot');
        link.appendChild(element('span', 'top3-rank', String(index + 1)));
        const copy = element('div', 'top3-copy');
        const value = element('span', 'top3-unit', formatYen(unit(row)));
        value.appendChild(element('small', '', ' / ' + metricLabel));
        copy.appendChild(value);
        const delta = unit(row) - stats.min;
        copy.appendChild(element('span', 'top3-difference', index === 0 ? '単価が最小' : Math.abs(delta) < 1e-9 ? '1位と同じ単価' : '1位より +' + formatYen(delta) + ' / ' + metricLabel));
        copy.appendChild(element('span', 'top3-name', name(row)));
        const meta = element('div', 'top3-meta');
        meta.appendChild(element('span', '', '商品総額 ' + formatYen(total(row))));
        meta.appendChild(element('span', '', relativeLabel(unit(row), stats.median)));
        meta.appendChild(element('span', '', row.dataset.shipping || '送料は楽天で確認'));
        copy.appendChild(meta);
        link.appendChild(copy);
        const chart = element('div', 'top3-chart');
        const track = element('span', 'bar-track');
        const bar = element('i', 'bar-fill');
        setBar(bar, unit(row), max);
        track.appendChild(bar);
        chart.appendChild(track);
        const caption = element('div', 'top3-chart-label');
        caption.appendChild(element('span', '', index === 0 ? '最小' : '同じ尺度で比較'));
        caption.appendChild(element('span', '', '楽天で確認'));
        chart.appendChild(caption);
        link.appendChild(chart);
        strip.appendChild(link);
      });
    }
    // Only compare 30-day checkout totals within the same size and among offers
    // explicitly displayed as postage-included. Do not rank missing postage as ¥0.
    function sheetMonthlyChoice() {
      if (category !== 'pet-sheets' || !(usage > 0) || !stockValid ||
          stockSheets >= Math.ceil(usage * 30) ||
          typeof window.petCostSheetPurchaseWithStock !== 'function') return null;
      const candidates = visibleRows.filter(row => row.dataset.shipping === '送料込み')
        .map(row => ({
          row,
          plan: window.petCostSheetPurchaseWithStock(quantity(row), total(row), usage, stockSheets)
        })).filter(candidate => candidate.plan && Number.isFinite(candidate.plan.purchaseTotal));
      // With just one verified offer there is no meaningful checkout comparison.
      if (candidates.length < 2) return null;
      candidates.sort((a, b) => a.plan.purchaseTotal - b.plan.purchaseTotal ||
        unit(a.row) - unit(b.row) || total(a.row) - total(b.row));
      return { best: candidates[0], count: candidates.length };
    }
    function anglePicks(monthly = sheetMonthlyChoice()) {
      if (!visibleRows.length) return {};
      return {
        unit: [...visibleRows].sort((a, b) => unit(a) - unit(b) || total(a) - total(b))[0],
        total: monthly?.best.row || [...visibleRows].sort((a, b) => total(a) - total(b) || unit(a) - unit(b))[0],
        bulk: [...visibleRows].sort((a, b) => quantity(b) - quantity(a) || unit(a) - unit(b))[0]
      };
    }
    function updateAngles() {
      const grid = $('[data-angle-grid]');
      const detail = $('[data-angle-detail]');
      if (!grid || !detail) return;
      grid.hidden = detail.hidden = !visibleRows.length;
      if (!visibleRows.length) return;
      const monthly = sheetMonthlyChoice();
      const noBuy = category === 'pet-sheets' && usage > 0 && stockValid && stockSheets >= Math.ceil(usage * 30);
      const picks = anglePicks(monthly);
      const cashButton = $('[data-angle-role="total"]', grid);
      const cashLabel = $('.angle-label', cashButton);
      const cashSub = $('.angle-sub', cashButton);
      if (cashLabel) cashLabel.textContent = noBuy ? '今は買い足し不要' : monthly ? '30日分の購入額を抑える' : '今日は出費を抑える';
      if (cashSub) cashSub.textContent = noBuy ? 'このサイズの在庫で30日分をまかなえます' : monthly ? '送料込み表示の' + monthly.count + '商品から比較' : '1セットの商品価格重視';
      $$('[data-angle-card]', grid).forEach(button => {
        const role = button.dataset.angleRole, row = picks[role];
        button.setAttribute('aria-pressed', String(role === angleRole));
        text('[data-angle-value]', role === 'unit' ? formatYen(unit(row)) + ' / ' + metricLabel : role === 'total' && noBuy ? '¥0（追加購入なし）' : role === 'total' ? formatYen(monthly ? monthly.best.plan.purchaseTotal : total(row)) : quantityLabel(row), button);
      });
      const row = picks[angleRole];
      text('[data-angle-name]', name(row));
      text('[data-angle-reason]', angleRole === 'total' && noBuy ? '手持ちシーツだけで30日分をまかなえます' : angleRole === 'total' && monthly ? '送料込み表示の候補内で、30日分の購入額が最小' : { unit: 'この条件で、単価が最小', total: 'この条件で、1セットの商品価格が最小', bulk: 'この条件で、購入できる総数量が最大' }[angleRole]);
      text('[data-angle-unit]', formatYen(unit(row)));
      text('[data-angle-total]', formatYen(total(row)));
      text('[data-angle-quantity]', quantityLabel(row));
      let explanation = angleRole === 'unit' ? '1枚・1Lの負担を抑える選び方。購入額・送料も一緒に確認してください。' : angleRole === 'total' && monthly ? '1日あたりの入力枚数×30日を満たす購入セット数で比較。送料込み表示の' + monthly.count + '商品の掲載価格から算出しました。別送料の商品は除外し、地域別の追加送料・在庫は楽天で確認してください。' : angleRole === 'total' ? '1セットの商品価格が最小。30日分の総購入額の比較ではありません。送料別の場合、送料は加算されていません。' : '買う量をまとめる選び方。保管場所と、今回払う商品総額も確認してください。';
      if (angleRole === 'total' && noBuy) explanation = '今のサイズの手持ちが30日分を満たすため、買い足す必要はありません。掲載商品は比較参考です。';
      if (angleRole !== 'unit' && !noBuy && row === picks.unit) explanation = '単価最安と同じ商品です。' + explanation;
      text('[data-angle-explain]', explanation);
      affiliate($('[data-angle-link]'), row, visibleRows.indexOf(row) + 1, 'comparison_angle_' + angleRole);
      const angleLink = $('[data-angle-link]');
      if (angleLink) angleLink.hidden = angleRole === 'total' && noBuy;
    }
    function applyGroup(group, feedback = false) {
      if (category === 'pet-sheets' && activeGroup && activeGroup !== group) {
        // Inventory for regular-size sheets must never carry over to wide-size offers.
        stockSheets = 0;
        stockValid = true;
        stockCommitted = false;
        const stockInput = $('[data-sheet-stock-input]');
        if (stockInput) { stockInput.value = '0'; stockInput.setAttribute('aria-invalid', 'false'); }
        const stockError = $('[data-sheet-stock-error]');
        if (stockError) { stockError.hidden = true; stockError.textContent = ''; }
      }
      activeGroup = group;
      const active = $('[data-group-button][data-group="' + group + '"]');
      activeLabel = active?.dataset.groupLabel || '現在の条件';
      $$('[data-group-button]').forEach(button => { const selected = button === active; button.setAttribute('aria-pressed', String(selected)); button.classList.toggle('active', selected); });
      if (active?.closest('[data-other-conditions]')) active.closest('[data-other-conditions]').open = true;
      const results = $('[data-comparison-results]'), start = $('[data-condition-start]'), usagePanel = $('[data-usage-panel]');
      if (results) results.hidden = false;
      if (start) start.hidden = true;
      if (usagePanel) {
        usagePanel.hidden = false;
        if (category === 'pet-sheets' || category === 'cat-litter') usagePanel.open = true;
      }
      visibleRows = allRows.filter(row => group === 'all' || row.dataset.group === group);
      updateLitterSwitch();
      const prices = visibleRows.map(unit).filter(x => x > 0).sort((a, b) => a - b);
      const length = prices.length, middle = Math.floor(length / 2);
      stats = { min: prices[0] || 0, median: length ? length % 2 ? prices[middle] : (prices[middle - 1] + prices[middle]) / 2 : 0, minTotal: length ? Math.min(...visibleRows.map(total)) : 0, maxQuantity: length ? Math.max(...visibleRows.map(quantity)) : 0 };
      allRows.forEach(row => {
        const rank = visibleRows.indexOf(row) + 1;
        row.hidden = rank === 0;
        row.classList.remove('is-rank-1', 'is-rank-2', 'is-rank-3');
        if (rank > 0 && rank <= 3) row.classList.add('is-rank-' + rank);
        if (rank > 0) {
          text('[data-rank-cell]', String(rank), row);
          $('[data-affiliate-link]', row).dataset.position = String(rank);
          updateReasons(row);
        }
      });
      text('[data-sticky-condition]', activeLabel);
      text('[data-sticky-condition-title]', group === 'all' ? '素材指定なし' : 'あなたの条件');
      text('[data-sticky-min]', stats.min > 0 ? formatYen(stats.min) + ' / ' + metricLabel : '比較対象なし');
      text('[data-sticky-gap]', relativeLabel(stats.min, stats.median));
      text('[data-sticky-count]', visibleRows.length + '件');
      text('[data-result-status]', (group === 'all' ? '素材指定なし：' : 'あなたの条件：') + activeLabel + ' · ' + visibleRows.length + '件' + (feedback ? 'に更新しました' : 'を比較中'));
      const progress = $('[data-condition-progress]');
      if (progress) { progress.classList.add('is-ready'); progress.textContent = group === 'all' ? '素材指定なしの比較' : 'うちの条件で比較中'; }
      text('[data-list-context]', activeLabel + ' · ' + visibleRows.length + '件 · ' + metricLabel + 'あたり');
      text('[data-calc-condition]', activeLabel);
      $$('[data-empty-result], [data-list-empty]').forEach(node => { node.hidden = !!visibleRows.length; });
      updateFeatured(); updateTop3(); updateAngles(); updateUsage(); updateMobileBest(); saveHome();
      if (calcActive) calculate(false);
      if (feedback) { respond($('[data-featured-box]')); respond($('[data-top3-strip]')); respond($('[data-angle-detail]')); respond($('[data-comparison-sticky]')); respond($('[data-result-status]')); }
    }
    function readInput(selector) {
      const input = $(selector);
      const raw = (input?.value || '').normalize('NFKC').trim();
      const validText = /^(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d+)?$/.test(raw);
      const value = validText ? Number(raw.replaceAll(',', '')) : NaN;
      const valid = Number.isFinite(value) && value > 0 && value <= 1e12;
      input?.setAttribute('aria-invalid', String(!valid));
      return valid ? value : null;
    }
    function calculate(emit = true) {
      const result = $('[data-calc-result]');
      if (!result) return;
      const price = readInput('[data-calc-price]'), qty = readInput('[data-calc-qty]');
      const error = $('[data-calc-error]'), placeholder = $('[data-calc-placeholder]');
      if (price === null || qty === null) {
        if (error) { error.hidden = false; error.textContent = '0より大きい値段と総数量を入力してください。'; }
        result.hidden = true;
        if (placeholder) placeholder.hidden = false;
        return;
      }
      calcActive = true;
      if (error) error.hidden = true;
      if (placeholder) placeholder.hidden = true;
      const value = price / qty, benchmark = stats.min;
      let verdict = 'benchmark_unavailable', message = 'この条件には比較できる掲載商品がありません。';
      if (benchmark > 0) {
        const diff = (value - benchmark) / benchmark * 100;
        verdict = diff <= -2 ? 'store_cheaper' : diff >= 2 ? 'online_cheaper' : 'roughly_same';
        message = verdict === 'store_cheaper' ? '掲載最安より約' + Math.abs(diff).toFixed(0) + '%安い店頭価格' : verdict === 'online_cheaper' ? '掲載最安より約' + diff.toFixed(0) + '%高い店頭価格' : '掲載最安とほぼ同じ単価（差は2%未満）';
      }
      result.replaceChildren();
      result.appendChild(element('p', 'calc-equation', formatYen(price) + ' ÷ ' + qty.toLocaleString('ja-JP') + (metric === 'per_liter' ? 'L' : '枚')));
      result.appendChild(element('p', 'calc-unit', formatYen(value) + ' / ' + metricLabel));
      result.appendChild(element('p', 'calc-verdict', message));
      result.appendChild(element('p', 'calc-context', '比較条件：' + activeLabel));
      if (benchmark > 0) {
        const max = Math.max(value, benchmark);
        [['店頭', value], ['掲載最安', benchmark]].forEach(([label, amount]) => {
          const row = element('div', 'chart-row'); row.appendChild(element('span', '', label));
          const track = element('span', 'bar-track'), bar = element('i', 'bar-fill'); setBar(bar, amount, max); track.appendChild(bar);
          row.appendChild(track); row.appendChild(element('b', 'chart-value', formatYen(amount))); result.appendChild(row);
        });
      }
      result.hidden = false;
      if (emit) {
        respond($('.calc-output'));
        send('unit_calculator_use', { category_id: category, filter_value: activeGroup, input_price: price, input_quantity: qty, calculated_unit_price: Number(value.toFixed(4)), benchmark_unit_price: Number(benchmark.toFixed(4)), comparison_result: verdict });
      }
    }
    const filter = $('[data-group-filter]');
    const saved = household[category];
    if (filter && saved && typeof saved.group === 'string' && $$('[data-group-button]').some(b => b.dataset.group === saved.group)) {
      usage = typeof saved.usage === 'number' && Number.isFinite(saved.usage) && saved.usage > 0 && saved.usage <= 1e12 ? saved.usage : null;
      if (usage) $('[data-usage-input]').value = String(usage);
      lastUsageEvent = String(usage);
      applyGroup(saved.group);
    }
    if (filter?.dataset.fixedGroup && activeGroup !== filter.dataset.fixedGroup) {
      applyGroup(filter.dataset.fixedGroup);
    }
    $$('[data-pet-category]').forEach(link => {
      const previous = household[link.dataset.petCategory];
      const labels = { regular: 'レギュラー', wide: 'ワイド', super_wide: 'スーパーワイド', paper: '紙', okara: 'おから', wood: '木', mineral: '鉱物', silica: 'シリカ', mixed: '混合素材', system: 'システムトイレ用', all: '素材指定なし', deotoilet: 'デオトイレ系', nyantomo: 'ニャンとも系', iris: 'アイリス系', universal: '各社共通・汎用', unknown: '素材不明' };
      if (previous && labels[previous.group]) text('[data-saved-condition]', '前回の条件：' + labels[previous.group], link);
    });
    if (mobileBest && activeMarketplace) {
      let scheduled = false;
      const scheduleVisibility = () => {
        if (scheduled) return;
        scheduled = true;
        window.requestAnimationFrame(() => {
          scheduled = false;
          syncMobileBestVisibility();
        });
      };
      window.addEventListener('scroll', scheduleVisibility, { passive: true });
      window.addEventListener('resize', scheduleVisibility);
      window.addEventListener('hashchange', scheduleVisibility);
      if (typeof ResizeObserver === 'function') {
        new ResizeObserver(scheduleVisibility).observe(activeMarketplace);
      }
      syncMobileBestVisibility();
    }
    const panel = $('[data-condition-panel]'), sticky = $('[data-comparison-sticky]');
    if (panel && sticky) {
      let queued = false;
      const compact = () => { sticky.classList.toggle('is-compact', panel.getBoundingClientRect().bottom <= ($('.topnav')?.getBoundingClientRect().height || 48)); queued = false; };
      window.addEventListener('scroll', () => { if (!queued) { queued = true; window.requestAnimationFrame(compact); } }, { passive: true });
      window.addEventListener('resize', compact);
      compact();
    }
    $('[data-calculator]')?.addEventListener('submit', event => { event.preventDefault(); calculate(true); });
    $('[data-usage-form]')?.addEventListener('submit', event => { event.preventDefault(); setUsage(true); });
    $('[data-usage-input]')?.addEventListener('input', () => setUsage(false));
    $$('[data-sheet-shipping]').forEach(input => input.addEventListener('input', updateSheetMarketplace));
    $$('[data-litter-shipping]').forEach(input => input.addEventListener('input', updateLitterMarketplace));
    $('[data-litter-current-unit-price]')?.addEventListener('input', updateLitterSwitch);
    $('[data-litter-current-pack-liters]')?.addEventListener('input', updateLitterSwitch);
    $('[data-litter-current-pack-price]')?.addEventListener('input', updateLitterSwitch);
    $('[data-usage-input]')?.addEventListener('change', () => setUsage(true));
    $('[data-sheet-stock-input]')?.addEventListener('input', () => setSheetStock(false));
    $('[data-sheet-stock-input]')?.addEventListener('change', () => setSheetStock(true));
    $$('[data-calc-price], [data-calc-qty]').forEach(input => input.addEventListener('input', () => { if (calcActive) calculate(false); }));
    if (category && filter) { send('comparison_view', { category_id: category }); send('view_item_list', { item_list_id: category, item_list_name: category }); }
    document.addEventListener('click', event => {
      const usagePreset = event.target.closest('[data-usage-preset]');
      if (usagePreset && category === 'pet-sheets') {
        const count = Number(usagePreset.dataset.usagePreset);
        const input = $('[data-usage-input]');
        if ([1, 3, 5, 10].includes(count) && input && activeGroup) {
          input.value = String(count);
          setUsage(true);
        }
        return;
      }
      const sizeOverview = event.target.closest('[data-size-overview]');
      if (sizeOverview) {
        const group = sizeOverview.dataset.sizeOverview;
        $$('[data-group-button]').find(button => button.dataset.group === group)?.click();
      }
      const groupButton = event.target.closest('[data-group-button]');
      if (groupButton) {
        if (groupButton.getAttribute('aria-pressed') === 'true') return;
        applyGroup(groupButton.dataset.group || 'all', true);
        send('comparison_filter', { category_id: category, filter_type: 'group', filter_value: activeGroup, result_count: visibleRows.length, min_unit_price: stats.min, median_unit_price: stats.median });
      }
      const angle = event.target.closest('[data-angle-card]');
      if (angle && angleRole !== angle.dataset.angleRole) {
        angleRole = angle.dataset.angleRole; updateAngles(); updateUsage(); respond($('[data-angle-detail]'));
        send('comparison_angle_select', { category_id: category, filter_value: activeGroup, angle_role: angleRole, item_id: anglePicks()[angleRole]?.dataset.itemId || '' });
      }
      if (event.target.closest('[data-usage-clear]')) setUsage(true, true);
      if (event.target.closest('[data-open-usage]')) { const usagePanel = $('[data-usage-panel]'); if (usagePanel) usagePanel.open = true; }
      if (event.target.closest('[data-open-standards]')) { const standards = $('#comparison-standards'); if (standards) standards.open = true; }
      const monthlySheet = event.target.closest('a[data-monthly-sheet-entry]');
      if (monthlySheet) send('pet_sheet_entry_click', { category_id: 'pet-sheets', conversion_source: 'homepage_stock_entry' });
      const care = event.target.closest('[data-pet-category]');
      if (care) send('pet_category_select', { category_id: care.dataset.petCategory, conversion_source: 'household_start' });
      const editorial = event.target.closest('a[data-editorial-category]');
      if (editorial) send('homepage_editorial_click', { category_id: editorial.dataset.editorialCategory || '', editorial_position: Number(editorial.dataset.editorialPosition || 0), conversion_source: 'homepage_editorial' });
      const spotlight = event.target.closest('a[data-spotlight-link]');
      if (spotlight) send('daily_spotlight_click', { category_id: spotlight.dataset.categoryId || '', price_gap_percent: Number(spotlight.dataset.gapPercent || 0), conversion_source: 'daily_price_gap' });
      const link = event.target.closest('a[data-affiliate-link]');
      if (!link) return;
      const data = { merchant: link.dataset.merchant || 'rakuten', category_id: link.dataset.categoryId || category, item_id: link.dataset.itemId || '', item_name: link.dataset.itemName || '', unit_metric: link.dataset.metric || '', unit_price: Number(link.dataset.unitPrice || 0), position: Number(link.dataset.position || 0), conversion_source: link.dataset.conversionSource || 'comparison_table' };
      send('affiliate_click', data); send('product_result_click', data);
      send('select_item', { item_list_id: data.category_id, item_list_name: data.category_id, items: [{ item_id: data.item_id, item_name: data.item_name, index: data.position, affiliation: data.merchant }] });
    });
  });
})();
