import argparse
import html
import json
import os
import re
import shutil
from datetime import datetime
from pathlib import Path
from statistics import median
from zoneinfo import ZoneInfo

from common.engine import choose_ranked
from common.rakuten import fetch_items
from common.catalog import collect as collect_catalog, audit as audit_catalog
from discovery import journey, catalog_body, profile
from decisions import enrich
from sheet_marketplace_ui import build_pairs, render as render_marketplace, inject as inject_marketplace
import litter_marketplace_ui
import system_sheet_marketplace_ui
import pet_life

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'site'
CONFIG = ROOT / 'config' / 'categories.json'
FIXTURE = ROOT / 'fixtures' / 'demo_products.json'
BASE_URL = 'https://choice-kurashi.com/pet-cost-jp/'
SITE_NAME = 'ペット用品コスパ比較'
CSS = (ROOT / 'assets' / 'comparison.css').read_text(encoding='utf-8')
CSS += '\n' + (ROOT / 'assets' / 'living.css').read_text(encoding='utf-8')
CSS += '\n' + pet_life.STYLE
CSS += '\n' + (ROOT / 'assets' / 'journal.css').read_text(encoding='utf-8')


def yen(value):
    if value is None:
        return '-'
    if value < 10:
        return f'¥{value:.2f}'
    if value < 100:
        return f'¥{value:.1f}'
    return f'¥{value:,.0f}'


def esc(value):
    return html.escape(str(value or ''), quote=True)


def display_name(name):
    """Trim promotional brackets for display; retain original titles in data/GA4."""
    def bracket(match):
        return ' ' if re.search(r'クーポン|ポイント|SALE|セール|限定|当選|OFF|オフ|円引|要エントリー|激アツ|全商品対象', match.group(0), re.I) else match.group(0)
    text = re.sub(r'【[^】]*】|\[[^\]]*\]', bracket, name)
    text = re.sub(r'当選確率\S*\s*1等最大\S*\s*', '', text)
    text = re.sub(r'^[■★\s]*最大ポイント\d+倍\s*', '', text)
    return re.sub(r'\s+', ' ', text).strip() or name


def load_categories():
    return json.loads(CONFIG.read_text(encoding='utf-8'))


def load_fixture(category_id):
    return json.loads(FIXTURE.read_text(encoding='utf-8')).get(category_id, []) if FIXTURE.exists() else []


def analytics_head():
    measurement = os.environ.get('GA_MEASUREMENT_ID', '').strip()
    runtime = (ROOT / 'scripts' / 'sheet_purchase_plan.js').read_text(encoding='utf-8') + '\n'
    runtime += (ROOT / 'scripts' / 'analytics_runtime.js').read_text(encoding='utf-8')
    runtime += '\n' + (ROOT / 'scripts' / 'living_runtime.js').read_text(encoding='utf-8')
    runtime += '\n' + (ROOT / 'scripts' / 'decision_runtime.js').read_text(encoding='utf-8')
    if not measurement:
        return f'<script>{runtime}</script>'
    return f'''<script async src="https://www.googletagmanager.com/gtag/js?id={esc(measurement)}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}};gtag('js',new Date());gtag('config','{esc(measurement)}');</script><script>{runtime}</script>'''


def schema_script(data):
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace('<', '\\u003c') + '</script>'


def shell(title, description, body, category_id='', schema=None, page_path=None, page_class=None):
    url = f"{BASE_URL}{page_path if page_path is not None else ('categories/'+category_id+'/' if category_id else '')}"
    return f'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#426553"><title>{esc(title)}</title><meta name="description" content="{esc(description)}"><meta name="robots" content="index,follow"><link rel="canonical" href="{esc(url)}"><link rel="icon" href="{BASE_URL}assets/favicon.svg" type="image/svg+xml"><link rel="manifest" href="{BASE_URL}assets/site.webmanifest"><meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{esc(url)}"><meta property="og:image" content="{BASE_URL}assets/living/home.webp"><meta property="og:image:alt" content="朝の光の中でくつろぐ犬と猫、いつもの用品がある暮らし"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(description)}"><meta name="twitter:image" content="{BASE_URL}assets/living/home.webp">{schema_script(schema) if schema else ''}{analytics_head()}<style>{CSS}</style></head><body data-category-id="{esc(category_id)}" data-ui-version="pet-living-1" class="page-{esc(page_class or category_id or 'home')}"><a class="skip-link" href="#main">比較へ進む</a>{body}</body></html>'''


def icon(kind):
    shapes = {
        'book': '<path d="M3 5h6a3 3 0 0 1 3 3v13a3 3 0 0 0-3-3H3zM21 5h-6a3 3 0 0 0-3 3v13a3 3 0 0 1 3-3h6z"/>',
        'home': '<path d="m3 10 9-7 9 7v11h-7v-7h-4v7H3z"/>',
        'pet-sheets': '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 7h8M8 11h8M8 15h5"/>',
        'cat-litter': '<path d="M3 10h18l-2 11H5zM7 6h.01M12 3h.01M17 6h.01M8 15h.01M13 17h.01M17 14h.01"/>',
        'system-toilet-sheets': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M7 9h10M7 15h4m3-2 2 2 4-4"/>',
        'fit': '<path d="M8 3H3v5m13-5h5v5M3 16v5h5m13-5v5h-5M7 12l3 3 7-7"/>',
        'quantity': '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h3m4 0h1M8 16h3m4 0h1"/>',
        'audit': '<path d="M20 8a8 8 0 1 0 0 8M20 3v5h-5M8 12l3 3 6-6"/>',
        'unit': '<circle cx="12" cy="12" r="8"/><path d="m8 8 4 4 4-4m-4 4v5m-3-3h6"/>',
        'total': '<path d="M4 7V5h14v3M4 8h16v12H4zM15 12h5v5h-5zM17 14h.01"/>',
        'bulk': '<path d="m3 8 9-5 9 5v12H3zM3 8h18M12 3v5m-5 4h10M7 16h6"/>',
    }
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + shapes.get(kind, shapes['home']) + '</svg>'


def care_art(category_id, group='', role='home'):
    """Purpose-made editorial assets; labels, dimensions and fit come from data.

    These concept illustrations never establish actual size, material composition,
    manufacturer compatibility or quality. Empty alt preserves existing UI names.
    """
    illustrated_groups = {
        'pet-sheets': {'regular', 'wide', 'super_wide'},
        'cat-litter': {'paper', 'okara', 'wood', 'mineral', 'mixed', 'system'},
        'system-toilet-sheets': {'deotoilet', 'nyantomo', 'universal'},
    }
    if group in illustrated_groups.get(category_id, set()):
        family = {'pet-sheets': 'sheet', 'cat-litter': 'litter',
                  'system-toilet-sheets': 'system'}[category_id]
        filename = f'filter-{family}-{group}.webp'
        width, height = 240, 180
    else:
        # New/unspecified conditions use a neutral scene, not a guessed material.
        prefix = 'key' if role == 'category' or group else 'scene'
        filename = f'{prefix}-{category_id}.webp'
        width, height = 352, 264
    if not group:
        living_name = {'pet-sheets': 'sheets', 'cat-litter': 'litter', 'system-toilet-sheets': 'system'}[category_id]
        prefix = 'header-' if role == 'category' else ''
        return (f'<img class="editorial-art" src="{BASE_URL}assets/living/{prefix}{living_name}.webp" '
                'width="320" height="240" alt="" aria-hidden="true" data-art-version="pet-living-2" decoding="async">')
    return (f'<img class="editorial-art" src="{BASE_URL}assets/illustrations/{filename}" '
            f'width="{width}" height="{height}" alt="" aria-hidden="true" '
            'data-art-version="editorial-art-1" decoding="async" draggable="false">')


def trust_strip(target):
    return f'<a class="trust-strip" href="#{target}" data-open-standards aria-label="比較の基準を読む"><span>{icon("fit")}条件別に比較</span><span>{icon("quantity")}数量の根拠を確認</span><span>{icon("audit")}更新ごとに監査</span><span class="trust-more" aria-hidden="true">↗</span></a>'


def category_theme(category_id):
    return {'pet-sheets': 'theme-sheet', 'cat-litter': 'theme-litter', 'system-toilet-sheets': 'theme-system'}.get(category_id, 'theme-sheet')


def short_name(category):
    return category['name'].replace('猫用システムトイレシート', 'システムトイレシート')


def nav(categories, current='', life=False):
    links = ''.join(f'<a class="chip{" current" if c["id"] == current else ""}" href="{BASE_URL}categories/{esc(c["id"])}/" {"aria-current=page" if c["id"] == current else ""}><span class="nav-icon">{icon(c["id"])}</span>{esc(short_name(c))}</a>' for c in categories)
    tool = '<a class="nav-tool" href="#comparison-conditions">うちの条件</a>' if current else f'<a class="nav-tool" href="{BASE_URL}#pet-journey">うちの子から選ぶ</a>'
    life_link = f'<a class="chip life-nav-link{" current" if life else ""}" href="{BASE_URL}life/" {"aria-current=page" if life else ""}>読み物</a>'
    return f'<nav class="topnav" aria-label="メインナビ"><div class="wrap"><a class="brand" href="{BASE_URL}" aria-label="ペット用品コスパ比較 トップ"><img class="brand-logo" src="{BASE_URL}assets/pet-cost-logo.svg" alt="ペット用品コスパ比較" width="204" height="40"></a><div class="category-nav">{links}{life_link}</div>{tool}</div></nav>'


def mobile_dock(categories, current='', life=False):
    links = [f'<a class="dock-link{" current" if not current and not life else ""}" href="{BASE_URL}" {"aria-current=page" if not current and not life else ""}><span class="dock-icon">{icon("home")}</span><span>トップ</span></a>']
    for c in categories:
        label = {'pet-sheets': 'シーツ', 'cat-litter': '猫砂', 'system-toilet-sheets': 'トイレ用'}[c['id']]
        links.append(f'<a class="dock-link{" current" if c["id"] == current else ""}" href="{BASE_URL}categories/{esc(c["id"])}/" aria-label="{esc(c["name"])}" {"aria-current=page" if c["id"] == current else ""}><span class="dock-icon">{icon(c["id"])}</span><span>{label}</span></a>')
    links.append(f'<a class="dock-link{" current" if life else ""}" href="{BASE_URL}life/" {"aria-current=page" if life else ""}><span class="dock-icon">{icon("book")}</span><span>読み物</span></a>')
    return '<nav class="mobile-dock" aria-label="モバイルナビ">' + ''.join(links) + '</nav>'


def group_label(category, group):
    return category.get('groups', {}).get(group, group or '条件')


def shipping_label(flag):
    if str(flag) == '0':
        return '送料込み'
    return '送料別・金額は楽天で確認' if str(flag) == '1' else '送料は楽天で確認'


def visible_default_items(category, items):
    group = category.get('default_group', 'all')
    return items if group == 'all' else [x for x in items if x.get('group') == group]


def comparison_stats(items):
    prices = sorted(x['unit_price'] for x in items)
    return {'min': prices[0] if prices else None, 'median': median(prices) if prices else None}


def relative_price_label(value, middle):
    if not value or not middle or middle <= 0:
        return '比較対象なし'
    diff = (value - middle) / middle * 100
    if abs(diff) < 2:
        return '中央値付近'
    return f"中央値より{abs(diff):.0f}%{'安い' if diff < 0 else '高い'}"


def deal_percent(min_price, median_price):
    return max(0, round((median_price-min_price)/median_price*100)) if min_price and median_price else 0


def affiliate_attrs(category, item, position, source):
    return f'''data-affiliate-link data-merchant="rakuten" data-category-id="{esc(category['id'])}" data-item-id="{esc(item['product_id'])}" data-item-name="{esc(item['name'])}" data-metric="{esc(category['metric'])}" data-unit-price="{item['unit_price']}" data-position="{position}" data-conversion-source="{source}" href="{esc(item['url'])}" target="_blank" rel="nofollow sponsored noopener"'''


def quantity_text(category, item):
    return f"{item['quantity']:g}{'L' if category['metric'] == 'per_liter' else '枚'}"


def group_counts(category, items):
    counts = {}
    for item in items:
        counts[item.get('group', 'unknown')] = counts.get(item.get('group', 'unknown'), 0) + 1
    if 'all' in category.get('groups', {}):
        counts['all'] = len(items)
    return counts


def filter_label(label):
    if label == 'スーパーワイド':
        return '<span>スーパー</span><span>ワイド</span>'
    return esc(label)


def filter_buttons(category, items):
    counts, default = group_counts(category, items), category.get('default_group', 'all')
    hints = {'pet-sheets': '同じサイズ', 'cat-litter': '同じ素材・用途', 'system-toilet-sheets': '同じ対応シリーズ'}
    def buttons(keys):
        return ''.join(f'''<button type="button" class="filter-chip" data-group-button data-group="{esc(key)}" data-group-label="{esc(label)}" aria-pressed="false"><span class="filter-art">{care_art(category['id'], key)}</span><span class="filter-label">{filter_label(label) if key != 'all' else '素材を問わず'}</span><span class="filter-meta">{hints[category['id']] if key != 'all' else '価格の目安・適合は未指定'}</span><span class="filter-count">{counts.get(key, 0)}件</span><span class="filter-check" aria-hidden="true">✓</span></button>''' for key, label in category.get('groups', {}).items() if key in keys and (counts.get(key, 0) > 0 or key == default))
    if category['id'] == 'cat-litter' and len(category.get('groups', {})) > 1:
        primary = ['paper', 'okara', 'wood', 'mineral']
        return '<div class="filters">' + buttons(primary) + '</div><details class="other-conditions" data-other-conditions><summary>その他の素材・用途 / 素材を問わず</summary><div class="filters">' + buttons([k for k in category['groups'] if k not in primary]) + '</div><p class="condition-note">素材を問わず見る場合は、用途・相性が違う商品も含む価格の目安です。</p></details>'
    return '<div class="filters">' + buttons(category.get('groups', {})) + '</div>'


def sheet_size_overview(category, items):
    """Visible, independent size summaries from the same accepted catalog."""
    if category['id'] != 'pet-sheets':
        return ''
    cards = []
    for group in ('regular', 'wide', 'super_wide'):
        matches = [item for item in items if item.get('group') == group]
        label = group_label(category, group)
        if not matches:
            content = '<p>現在、安全に単価比較できる掲載候補がありません。</p>'
        else:
            best = min(matches, key=lambda item: (item['unit_price'], item['price']))
            smallest = min(matches, key=lambda item: (item['price'], item['unit_price']))
            content = (f'<p>{len(matches)}件を同じサイズ内で比較</p>'
                       f'<p><strong>掲載単価最小 {yen(best["unit_price"])} / 1枚</strong></p>'
                       f'<p>{quantity_text(category, best)}・商品価格 {yen(best["price"])}'
                       f'・{esc(shipping_label(best.get("postage_flag")))}</p>'
                       '<details><summary>商品名・少額で買う候補を見る</summary>'
                       f'<p>単価最小の商品：{esc(display_name(best["name"]))}</p>'
                       f'<p>商品価格が最小の候補：{yen(smallest["price"])} / '
                       f'{quantity_text(category, smallest)}・{esc(shipping_label(smallest.get("postage_flag")))}</p></details>'
                       f'<a class="text-link" href="#comparison-conditions" data-size-overview="{group}">'
                       f'{esc(label)}だけで詳しく比較 →</a>')
        cards.append(f'<article class="size-overview-card" data-size-summary="{group}"><h3>{esc(label)}</h3>{content}</article>')
    return ('<section class="section size-overview" aria-labelledby="size-overview-heading">'
            '<h2 id="size-overview-heading">いつものサイズの価格と買う量を確認</h2>'
            '<p>サイズごとに別の比較です。単価と商品価格が最小の候補は異なる場合があります。'
            '送料別・送料不明の送料は加算していません。吸収力・厚さ・トレーへの適合は購入前に確認してください。</p>'
            '<div class="size-overview-grid">' + ''.join(cards) + '</div></section>')


def pet_sheet_answer(category, items):
    """Answer first: the lowest postage-included unit price of each size."""
    if category['id'] != 'pet-sheets':
        return ''
    cards, prices = [], []
    for position, group in enumerate(('regular', 'wide', 'super_wide'), 1):
        label = group_label(category, group)
        included = [item for item in items if item.get('group') == group and str(item.get('postage_flag')) == '0']
        if not included:
            cards.append(f'<li class="sheet-answer-card" data-sheet-answer="{group}"><h3>{esc(label)}</h3>'
                         '<p>いま、送料込みと確認できた候補がありません。</p>'
                         f'<a class="text-link" href="{BASE_URL}categories/pet-sheets/{SHEET_SIZE_PATHS[group]}/">送料別も含めて見る →</a></li>')
            continue
        best = min(included, key=lambda item: (item['unit_price'], item['price']))
        prices.append((best['unit_price'], label))
        cards.append(
            f'<li class="sheet-answer-card" data-sheet-answer="{group}"><h3>{esc(label)}</h3>'
            f'<p class="sheet-answer-price"><strong>{yen(best["unit_price"])}</strong> / 1枚</p>'
            f'<p class="sheet-answer-total">{quantity_text(category, best)}で{yen(best["price"])}（送料込み）'
            f'<br>1日5枚なら約{int(best["quantity"] // 5)}日分</p>'
            f'<p class="sheet-answer-name">{esc(display_name(best["name"]))}</p>'
            f'<a class="btn" {affiliate_attrs(category, best, position, "sheet_answer")}>楽天で確認</a></li>')
    if not prices:
        return ''
    low, label = min(prices)
    heading = f'送料込みで安いのは、{esc(label)}で1枚{yen(low)}から'
    return ('<section class="section sheet-answer" aria-labelledby="sheet-answer-heading">'
            '<p class="step-label">PR・先に答え</p>'
            f'<h2 id="sheet-answer-heading">{heading}</h2>'
            '<p>1日5枚使うなら、30日で150枚です。1枚の値段はサイズで変わるので、同じサイズ同士で比べてください。</p>'
            f'<ul class="sheet-answer-grid">{"".join(cards)}</ul>'
            '<p class="condition-note">送料込みと表示された掲載商品だけの、1枚あたりの安い順です。'
            '厚さや吸収力の順位ではありません。薄型は交換が増えることがあるため、いつもの厚さで選んでください。'
            '価格・在庫・地域別の送料は楽天で確認してください。楽天アフィリエイト広告を利用しています。</p></section>')


def cat_litter_answer(category, items):
    """Answer first: the lowest postage-included price per litre of each material."""
    if category['id'] != 'cat-litter':
        return ''
    cards, prices = [], []
    for position, group in enumerate(LITTER_MATERIAL_PATHS, 1):
        label = group_label(category, group)
        included = [item for item in items if item.get('group') == group and str(item.get('postage_flag')) == '0']
        if not included:
            cards.append(f'<li class="sheet-answer-card" data-litter-answer="{group}"><h3>{esc(label)}</h3>'
                         '<p>いま、送料込みと確認できた候補がありません。</p>'
                         f'<a class="text-link" href="{BASE_URL}categories/cat-litter/{LITTER_MATERIAL_PATHS[group]}/">送料別も含めて見る →</a></li>')
            continue
        best = min(included, key=lambda item: (item['unit_price'], item['price']))
        prices.append((best['unit_price'], label))
        months = int(best['quantity'] // 10)
        lasts = f'<br>月10L使うなら約{months}か月分' if months else ''
        cards.append(
            f'<li class="sheet-answer-card" data-litter-answer="{group}"><h3>{esc(label)}</h3>'
            f'<p class="sheet-answer-price"><strong>{yen(best["unit_price"])}</strong> / 1L</p>'
            f'<p class="sheet-answer-total">{quantity_text(category, best)}で{yen(best["price"])}（送料込み）{lasts}</p>'
            f'<p class="sheet-answer-name">{esc(display_name(best["name"]))}</p>'
            f'<a class="btn" {affiliate_attrs(category, best, position, "litter_answer")}>楽天で確認</a></li>')
    if not prices:
        return ''
    low, label = min(prices)
    return ('<section class="section sheet-answer" aria-labelledby="litter-answer-heading">'
            '<p class="step-label">PR・先に答え</p>'
            f'<h2 id="litter-answer-heading">送料込みで安いのは、{esc(label)}で1L{yen(low)}から</h2>'
            '<p>素材で固まり方・重さ・捨て方が変わります。いつもの素材の中で比べてください。</p>'
            f'<ul class="sheet-answer-grid sheet-answer-grid--four">{"".join(cards)}</ul>'
            '<p class="condition-note">送料込みと表示された掲載商品だけの、1Lあたりの安い順です。'
            '月10Lは計算例で、使う量は猫の数やトイレで変わります。素材を替えるときは、まず少ない量で試してください。'
            '価格・在庫・地域別の送料は楽天で確認してください。楽天アフィリエイト広告を利用しています。</p></section>')


def group_answer(category, items, group):
    """Answer first on one size or material: lowest unit price, and lowest amount to pay."""
    if category['id'] not in DEDICATED_PATHS or not group:
        return ''
    included = [item for item in items if item.get('group') == group and str(item.get('postage_flag')) == '0']
    if not included:
        return ''
    sheets = category['id'] == 'pet-sheets'
    unit = '1枚' if sheets else '1L'
    by_unit = min(included, key=lambda item: (item['unit_price'], item['price']))
    by_total = min(included, key=lambda item: (item['price'], item['unit_price']))
    picks = [('1回の支払いも単価も安い' if by_total is by_unit else f'{unit}あたりが安い', by_unit)]
    if by_total is not by_unit:
        picks.append(('1回の支払いが少ない', by_total))
    cards = []
    for position, (label, item) in enumerate(picks, 1):
        days = int(item['quantity'] // 5) if sheets else int(item['quantity'] * 3)
        usage = '1日5枚なら' if sheets else '月10L使うなら'
        cards.append(
            f'<li class="sheet-answer-card" data-group-answer="{position}"><h3>{label}</h3>'
            f'<p class="sheet-answer-price"><strong>{yen(item["unit_price"])}</strong> / {unit}</p>'
            f'<p class="sheet-answer-total">{quantity_text(category, item)}で{yen(item["price"])}（送料込み）'
            f'<br>{usage}約{days}日分</p>'
            f'<p class="sheet-answer-name">{esc(display_name(item["name"]))}</p>'
            f'<a class="btn" {affiliate_attrs(category, item, position, "group_answer")}>楽天で確認</a></li>')
    caution = ('薄型は交換が増えることがあるため、いつもの厚さで選んでください。' if sheets else
               '「固まるタイプ」か「システムトイレ用」か、お使いのトイレに合うかを先に確認してください。')
    return ('<section class="section sheet-answer" aria-labelledby="group-answer-heading">'
            '<p class="step-label">PR・先に答え</p>'
            f'<h2 id="group-answer-heading">{esc(group_label(category, group))}は、送料込みで{unit}{yen(by_unit["unit_price"])}から</h2>'
            f'<ul class="sheet-answer-grid sheet-answer-grid--two">{"".join(cards)}</ul>'
            f'<p class="condition-note">送料込みと表示された掲載商品だけの比較です。{caution}'
            '使う量は計算例です。価格・在庫・地域別の送料は楽天で確認してください。楽天アフィリエイト広告を利用しています。</p></section>')


def system_sheet_answer(category, items):
    """Answer first, by toilet series: a cheaper sheet for another toilet is no answer."""
    if category['id'] != 'system-toilet-sheets':
        return ''
    cards, prices = [], []
    for group in category['groups']:
        label = group_label(category, group)
        offers = [item for item in items if item.get('group') == group]
        if not offers:
            continue
        included = [item for item in offers if str(item.get('postage_flag')) == '0']
        if not included:
            cards.append(f'<li class="sheet-answer-card" data-system-answer="{group}"><h3>{esc(label)}</h3>'
                         '<p>いま、送料込みと確認できた候補がありません。</p>'
                         '<a class="text-link" href="#comparison-conditions">送料別も含めて見る →</a></li>')
            continue
        best = min(included, key=lambda item: (item['unit_price'], item['price']))
        prices.append(f'{esc(label)}は1枚{yen(best["unit_price"])}')
        cards.append(
            f'<li class="sheet-answer-card" data-system-answer="{group}"><h3>{esc(label)}</h3>'
            f'<p class="sheet-answer-price"><strong>{yen(best["unit_price"])}</strong> / 1枚</p>'
            f'<p class="sheet-answer-total">{quantity_text(category, best)}で{yen(best["price"])}（送料込み）'
            f'<br>週1枚の交換なら約{int(best["quantity"])}週間分</p>'
            f'<p class="sheet-answer-name">{esc(display_name(best["name"]))}</p>'
            f'<a class="btn" {affiliate_attrs(category, best, len(prices), "system_sheet_answer")}>楽天で確認</a></li>')
    if not prices:
        return ''
    return ('<section class="section sheet-answer" aria-labelledby="system-answer-heading">'
            '<p class="step-label">PR・先に答え</p>'
            f'<h2 id="system-answer-heading">送料込みの最安は、{"、".join(prices)}から</h2>'
            '<p>先に、使っているトイレ本体を確かめてください。シリーズが違うと、安くても合わないことがあります。</p>'
            f'<ul class="sheet-answer-grid">{"".join(cards)}</ul>'
            '<p class="condition-note">送料込みと表示された掲載商品だけの、シリーズ別の1枚あたりの安い順です。'
            '週1枚は計算例で、交換の目安は商品の表示と猫の数で変わります。「各社共通」でも、本体の型番と寸法を販売ページで確認してください。'
            '価格・在庫・地域別の送料は楽天で確認してください。楽天アフィリエイト広告を利用しています。</p></section>')


def monthly_pet_sheet_guide():
    """Show a crawlable use-case answer before requiring a size selection."""
    examples = [(1, 30), (3, 90), (5, 150), (10, 300)]
    cells = ''.join(
        f'<li><strong>1日{per_day}枚</strong><span>30日で<b>{per_month}枚</b></span></li>'
        for per_day, per_month in examples
    )
    return f'''<section class="section monthly-sheet-guide" aria-labelledby="monthly-sheet-guide-heading">
<div class="monthly-sheet-head"><div><p class="step-label">買う前に、必要な枚数を確認</p>
<h2 id="monthly-sheet-guide-heading">ペットシーツは1か月に何枚必要？</h2>
<p>1日に使う枚数 × 30日で必要枚数を計算できます。これは使い方を決める目安ではなく、
実際の使用量に合わせた買い足し計画です。</p></div></div>
<ul class="monthly-sheet-examples" aria-label="1日あたりの使用枚数別の30日必要枚数">{cells}</ul>
<p class="monthly-sheet-next"><a href="#comparison-conditions" class="text-link">使っているサイズを選び、30日分の必要セット数と購入額を計算する →</a></p>
<p class="condition-note">購入するときは商品ごとの総枚数で切り上げます。30日で150枚必要でも、
100枚入りなら2セット購入して50枚残る計算です。吸収力・厚さ・トレーのサイズは別途確認してください。</p>
<h3 id="sheet-stock-example">手持ちの在庫がある場合は、買い足す枚数から計算</h3>
<p>例えば1日5枚使い、手元に同じサイズのシーツが40枚ある場合、30日で必要な150枚から40枚を引くと、
買い足しが必要なのは110枚です。仮に100枚入りの商品なら2セット購入し、30日後は90枚残る計算です。
これは数量だけの計算例で、商品代金や送料・適合性を保証するものではありません。</p>
<p class="monthly-sheet-next"><a href="#comparison-conditions" class="text-link">いつものサイズ・1日の使用枚数・手持ち在庫で、実際の必要セット数を計算する →</a></p>
<details class="sheet-thickness-guide"><summary>薄型・厚型はどちらが安い？ 比較の手順を見る</summary>
<h3 id="sheet-thickness-cost">1枚の安さと使う枚数を分けて比較</h3>
<p>薄型・厚型を選ぶときは、トレーに合うサイズ、商品の吸収仕様、実際の交換枚数の順に確認します。
同じサイズでも厚さや吸収力は商品ごとに異なるため、このページの単価順は吸収性能の順位ではありません。</p>
<ol>
<li>商品ページで厚さ・寸法・用途を確認し、普段使えるものに候補を絞ります。</li>
<li>実際に使う1日枚数と手持ち在庫を、下の購入計算に入力します。薄型・厚型の交換枚数を一律には決めません。</li>
<li>30日分の必要セット数・商品代金・余る枚数を確認します。使う枚数が違う場合は、それぞれの実使用量で計算し直します。</li>
</ol>
<p>1枚単価が低くても、交換枚数や購入単位によって今回の支払額は変わります。
送料別・送料不明の商品は送料未加算として確認し、注文全体の送料は購入先で確かめてください。</p>
<p><a class="text-link" href="#comparison-conditions">サイズを選んで、いつもの使用枚数で計算する →</a></p>
<p class="condition-note">選び方の参考：<a href="https://www.aeonpet.com/topics/pet-column_175.html" rel="noopener" target="_blank">イオンペット：ペットシーツの厚さ・サイズの確認ポイント</a>。
掲載商品の厚さ・吸収回数をこの資料から推定するものではありません。</p>
</details>
</section>'''


def cat_litter_monthly_guide():
    """Explain the genuine monthly-purchase use case without an assumed consumption rate."""
    return '''<section class="section monthly-sheet-guide" aria-labelledby="monthly-litter-heading">
<div class="monthly-sheet-head"><div><p class="step-label">いつもの消費量から、買うセット数を決める</p>
<h2 id="monthly-litter-heading">猫砂は1か月に何袋必要？</h2>
<p>使う量は猫の数、猫砂の種類、トイレの使い方で異なります。交換量を決めつけず、
ご家庭で実際に1か月で使うL数を入力し、商品の販売総容量から必要な購入セット数と代金を計算します。</p></div></div>
<ul class="monthly-sheet-examples" aria-label="1か月に10L使う場合の仮の購入例">
<li><strong>6L単袋の商品</strong><span>10Lなら<b>2袋</b>購入後2L残る</span></li>
<li><strong>6L×3袋セット</strong><span>10Lなら<b>1セット</b>購入後8L残る</span></li>
<li><strong>8L単袋の商品</strong><span>10Lなら<b>2袋</b>購入後6L残る</span></li>
<li><strong>5L×2袋セット</strong><span>10Lなら<b>1セット</b>購入後0L残る</span></li>
</ul>
<p class="monthly-sheet-next"><a href="#comparison-conditions" class="text-link">普段使う猫砂の素材と月間使用L数から、購入セット数・商品代金を計算する →</a></p>
<p class="condition-note">上記は実在商品の価格や推奨交換量ではなく数量計算例です。
販売単位が複数袋のとき、計算する「1セット」は1袋ではありません。送料別・送料不明の場合は送料未加算、
配送先ごとの追加送料・適合性・購入時の価格は販売店で確認してください。kg表記をLへ推測換算しません。</p>
</section>'''


def usage_panel(category):
    period, label, suffix, example = {
        'pet-sheets': ('day', '1日に何枚使いますか？', '枚 / 日', '5'),
        'cat-litter': ('month', '1か月に何L使いますか？', 'L / 月', '10'),
        'system-toilet-sheets': ('week', '1週間に何枚交換しますか？', '枚 / 週', '1'),
    }[category['id']]
    heading = ('30日分の購入セット数・商品代金を計算する' if category['id'] == 'pet-sheets'
               else '猫砂30日分の購入セット数・商品代金を計算する' if category['id'] == 'cat-litter'
               else 'うちの使用量で見る')
    teaser = ('必要な枚数から購入個数まで' if category['id'] == 'pet-sheets'
              else '月間L数から買うセット数まで' if category['id'] == 'cat-litter'
              else '任意 · どのくらい持つ？')
    sheet_stock_field = "<div class=\"sheet-stock-field\" data-sheet-stock-field><label class=\"input-label\" for=\"pet-sheet-stock\">いつものサイズの手持ちシーツ（0〜100000枚）</label><span class=\"usage-input-wrap\"><input id=\"pet-sheet-stock\" class=\"input\" type=\"text\" inputmode=\"numeric\" autocomplete=\"off\" data-sheet-stock-input value=\"0\" aria-describedby=\"sheet-stock-help sheet-stock-error\"><span>枚</span></span><p id=\"sheet-stock-help\" class=\"condition-note\">選んだサイズで使えるシーツだけ入力してください。在庫枚数はこのページだけで使い、保存しません。</p><p id=\"sheet-stock-error\" data-sheet-stock-error class=\"calc-message\" role=\"status\" hidden></p></div>" if category['id'] == 'pet-sheets' else ''
    sheet_usage_presets = (
        '<fieldset class="sheet-usage-presets" data-sheet-usage-presets>'
        '<legend>いつも1日に使う枚数を選ぶ</legend>'
        '<div class="sheet-usage-presets-options">'
        + ''.join(
            f'<button type="button" class="sheet-usage-preset" data-usage-preset="{count}"'
            f' aria-pressed="false">{count}枚/日</button>'
            for count in (1, 3, 5, 10)
        )
        + '</div><p>数字はおすすめの交換頻度ではありません。'
        '実際に使っている枚数を選ぶか、下の入力欄から正確に入力してください。</p>'
        '</fieldset>'
    ) if category['id'] == 'pet-sheets' else ''
    help_text = ('猫砂は実際に1か月で使うL数から、商品ごとの販売総容量に応じた購入セット数・代金・余剰量を計算します。'
                 '1セットが複数袋の場合もあります。送料別の送料は未加算です。交換量のおすすめではありません。'
                 if category['id'] == 'cat-litter' else
                 'いつもの使用量を入れると、各商品の持つ期間と30日分の消費額の目安が分かります。'
                 'ペットシーツは手持ち在庫を差し引き、必要購入セット数・商品代金を計算します。'
                 '1か月＝30日、1週間＝7日で換算。交換頻度のおすすめではありません。')
    return f'''<details class="usage-panel" data-usage-panel hidden><summary><span>{heading}</span><span class="usage-teaser" data-usage-teaser>{teaser}</span></summary><form data-usage-form data-usage-period="{period}" novalidate>{sheet_usage_presets}<div class="usage-form-row"><label class="input-label">{label}<span class="usage-input-wrap"><input class="input" type="text" inputmode="decimal" autocomplete="off" data-usage-input aria-label="{label}" aria-describedby="usage-help usage-error" placeholder="例：{example}"><span>{suffix}</span></span></label><button type="submit" class="btn secondary">使用量を反映</button><button type="button" class="text-button" data-usage-clear>入力を消す</button></div><p class="calc-message" data-usage-error id="usage-error" role="status" hidden></p>{sheet_stock_field}<p class="condition-note" id="usage-help">{help_text}</p></form></details>'''


def reason_badges(item, items, middle):
    if not items:
        return []
    reasons = []
    if item['unit_price'] == min(x['unit_price'] for x in items):
        reasons.append(('unit', '商品価格の単価最小'))
    if middle and item['unit_price'] < middle*.98:
        reasons.append(('median', relative_price_label(item['unit_price'], middle)))
    if item['price'] == min(x['price'] for x in items):
        reasons.append(('total', '商品価格が最小'))
    if item['quantity'] == max(x['quantity'] for x in items):
        reasons.append(('bulk', '最大容量'))
    return reasons


def price_chart(value, middle, metric, prefix='', style_class='price-chart'):
    maximum = max(value or 0, middle or 0, 1)
    rows = []
    for key, label, price in [('min', '掲載単価最小', value), ('median', '掲載中央値', middle)]:
        reference = ' is-reference' if key == 'median' else ''
        bar_hook, value_hook = (f'data-{prefix}-{key}-bar', f'data-{prefix}-{key}-value') if prefix else ('', '')
        rows.append(f'<div class="chart-row"><span>{label}</span><span class="bar-track"><i class="bar-fill{reference}" style="--bar:{(price or 0)/maximum*100:.2f}%" {bar_hook}></i></span><b class="chart-value" {value_hook}>{yen(price)}</b></div>')
    return f'<div class="{style_class}" aria-label="{esc(metric)}あたりの価格差">' + ''.join(rows) + '</div>'


def featured_box(category, item, items=None):
    items = items or ([item] if item else [])
    middle = comparison_stats(items)['median']
    label = group_label(category, category.get('default_group', 'all'))
    attrs = affiliate_attrs(category, item, 1, 'featured_product') if item else 'data-affiliate-link'
    image = f'<img class="featured-img" data-featured-image src="{esc(item.get("image", ""))}" alt="" width="128" height="128">' if item and item.get('image') else '<img class="featured-img" data-featured-image alt="" width="64" height="64" hidden>'
    reason_html = ''.join(f'<span class="cover-reason{" is-primary" if i == 0 else ""}" data-reason-role="{role}">{esc(text)}</span>' for i, (role, text) in enumerate(reason_badges(item, items, middle) if item else []) if role != 'median')
    shipping_scope = '送料込み' if item and str(item.get('postage_flag')) == '0' else '送料未加算'
    return f'''<div class="answer-surface featured" data-featured-box {'hidden' if not item else ''}>
      <p class="answer-condition" data-featured-condition>{esc(label)} · {len(items)}件を比較</p>
      <div class="answer-layout"><div class="answer-data">
        <h2 class="answer-heading" data-featured-badge>掲載単価最小（{shipping_scope}）</h2>
        <div class="answer-price-line"><strong class="featured-unit" data-featured-unit>{yen(item['unit_price']) if item else '-'}</strong><span class="metric">/ {esc(category['metric_label'])}</span></div>
      </div><div class="answer-product"><div class="listing-visual">{image}<span class="listing-missing" {'hidden' if item and item.get("image") else ''}>商品画像なし</span></div><div><h3 class="featured-title" data-featured-title>{esc(display_name(item['name'])) if item else ''}</h3><p class="featured-shop" data-featured-shop>{esc(item.get('shop')) if item else ''}</p></div>
        <div class="answer-checkout"><p class="featured-total" data-featured-total>商品総額 {yen(item['price']) if item else '-'}</p><p class="featured-quantity" data-featured-quantity>{quantity_text(category, item) + ' · ' + esc(item['quantity_evidence']) if item else ''}</p><p class="shipping" data-featured-shipping>{shipping_label(item.get('postage_flag')) if item else ''}</p><div class="featured-action"><a class="btn" {attrs}>楽天で確認</a></div></div>
      </div><div class="usage-outcome" data-featured-usage hidden></div></div>
      <details class="answer-evidence"><summary>中央値との差・単価の計算根拠</summary>
        <div class="answer-diff"><strong class="featured-diff" data-featured-diff>{esc(relative_price_label(item['unit_price'], middle)) if item else ''}</strong><span class="diff-amount" data-featured-gap-amount>{yen(middle-item['unit_price']) if item else '-'} / {esc(category['metric_label'])}の差</span></div>
        {price_chart(item['unit_price'] if item else 0, middle, category['metric_label'], 'answer')}
        <p class="chart-note">同条件の掲載商品との比較。過去価格ではありません。</p>
        <div class="answer-reasons"><p class="reason-title">なぜ、この単価になる？</p><p class="reason-formula" data-featured-formula>{yen(item['price']) + ' ÷ ' + quantity_text(category, item) if item else '-'} = {yen(item['unit_price']) if item else '-'}</p><div class="cover-reasons" data-featured-reasons aria-label="安さの理由">{reason_html}</div><details class="answer-proof"><summary>数量・比較の根拠を見る</summary><p class="reason-copy">商品名で確認できた総数量を使って計算しています。サイズ・素材・対応シリーズが曖昧な候補は掲載せず、更新ごとに分類・数量・単価・重複を監査しています。品質やペットとの相性を保証するものではありません。</p></details></div>
      </details><p class="answer-caveat">掲載商品価格を数量で割った単価の比較です。送料別商品の送料は未加算のため、支払総額の最安順位ではありません。品質・吸収力・相性の順位でもありません。</p></div>'''


def snapshot_cards(category, items):
    middle = comparison_stats(items)['median']
    maximum = max([middle or 0] + [x['unit_price'] for x in items[:3]] + [1])
    parts = []
    for rank, item in enumerate(items[:3], 1):
        delta = item['unit_price'] - items[0]['unit_price']
        difference = '単価が最小' if rank == 1 else ('1位と同じ単価' if abs(delta) < 1e-9 else f"1位より +{yen(delta)} / {category['metric_label']}")
        parts.append(f'''<a class="top3-card" data-top3-card {affiliate_attrs(category, item, rank, 'top3_snapshot')}><span class="top3-rank">{rank}</span><div class="top3-copy"><span class="top3-unit">{yen(item['unit_price'])}<small> / {esc(category['metric_label'])}</small></span><span class="top3-difference">{esc(difference)}</span><span class="top3-name">{esc(display_name(item['name']))}</span><div class="top3-meta"><span>商品総額 {yen(item['price'])}</span><span>{esc(relative_price_label(item['unit_price'], middle))}</span><span>{esc(shipping_label(item.get('postage_flag')))}</span></div></div><div class="top3-chart"><span class="bar-track"><i class="bar-fill" style="--bar:{item['unit_price']/maximum*100:.2f}%"></i></span><div class="top3-chart-label"><span>{'最小' if rank == 1 else '同じ尺度で比較'}</span><span>楽天で確認</span></div></div></a>''')
    return ''.join(parts)


def angle_picks(items):
    if not items:
        return []
    return [('unit', '長く使って安く', '単価重視', min(items, key=lambda x: (x['unit_price'], x['price']))), ('total', '今日は出費を抑える', '商品価格重視', min(items, key=lambda x: (x['price'], x['unit_price']))), ('bulk', '買い足す回数を減らす', 'まとめ買い重視', max(items, key=lambda x: (x['quantity'], -x['unit_price'])))]


def angle_cards(category, items):
    picks = angle_picks(items) or [('unit', '長く使って安く', '単価重視', None), ('total', '今日は出費を抑える', '商品価格重視', None), ('bulk', '買い足す回数を減らす', 'まとめ買い重視', None)]
    def value(role, item):
        if not item:
            return '-'
        return yen(item['unit_price']) + ' / ' + category['metric_label'] if role == 'unit' else yen(item['price']) if role == 'total' else quantity_text(category, item)
    return ''.join(f'''<button type="button" class="angle-card" data-angle-card data-angle-role="{role}" aria-pressed="{'true' if role == 'unit' else 'false'}"><span class="angle-symbol">{icon(role)}</span><span class="angle-label">{label}</span><span class="angle-sub">{reason}</span><span class="angle-value" data-angle-value>{esc(value(role, item))}</span><span class="angle-lifetime" data-angle-lifetime hidden></span><span class="angle-state" aria-hidden="true">この選び方で見る <b>→</b></span></button>''' for role, label, reason, item in picks)


def angle_detail(category, items):
    item = angle_picks(items)[0][3] if items else None
    attrs = affiliate_attrs(category, item, 1, 'comparison_angle_unit') if item else 'data-affiliate-link'
    return f'''<div class="angle-detail" data-angle-detail {'hidden' if not item else ''}><div><p class="angle-detail-reason" data-angle-reason>この条件で、単価が最小</p><h3 class="angle-detail-title" data-angle-name>{esc(display_name(item['name'])) if item else ''}</h3></div><div class="angle-metrics"><div class="angle-metric"><span>単価 / {esc(category['metric_label'])}</span><b data-angle-unit>{yen(item['unit_price']) if item else '-'}</b></div><div class="angle-metric"><span>商品総額</span><b data-angle-total>{yen(item['price']) if item else '-'}</b></div><div class="angle-metric"><span>総数量</span><b data-angle-quantity>{quantity_text(category, item) if item else '-'}</b></div></div><div class="usage-outcome" data-angle-usage hidden></div><div class="angle-detail-foot"><p class="angle-explain" data-angle-explain>1枚・1Lの負担を抑える選び方。購入額・送料も一緒に確認してください。</p><a class="btn secondary" data-angle-link {attrs}>楽天で確認</a></div></div>'''


def product_rows(items, category):
    visible = visible_default_items(category, items)
    middle = comparison_stats(visible)['median']
    parts = []
    for item in items:
        rank = visible.index(item)+1 if item in visible else 0
        classes = 'shop-card' + (f' is-rank-{rank}' if 0 < rank <= 3 else '')
        reasons = reason_badges(item, visible, middle) if rank else []
        reasons_html = ''.join(f'<span class="value-badge{" is-primary" if i == 0 else " value-badge-secondary"}" data-reason-role="{role}">{esc(text)}</span>' for i, (role, text) in enumerate(reasons))
        if not reasons:
            reasons_html = f'<span class="value-badge">{esc(relative_price_label(item["unit_price"], middle)) if rank else ""}</span>'
        image = f'<img class="shop-card-image" src="{esc(item.get("image"))}" alt="" loading="lazy" width="64" height="64">' if item.get('image') else ''
        parts.append(f'''<article class="{classes}" id="product-{esc(item['product_id'])}" data-product-row data-group="{esc(item['group'])}" data-row-unit-price="{item['unit_price']}" data-total-price="{item['price']}" data-quantity="{item['quantity']}" data-quantity-evidence="{esc(item['quantity_evidence'])}" data-image="{esc(item.get('image'))}" data-item-id="{esc(item['product_id'])}" data-item-name="{esc(item['name'])}" data-display-name="{esc(display_name(item['name']))}" data-shop="{esc(item.get('shop'))}" data-shipping="{esc(shipping_label(item.get('postage_flag')))}" data-url="{esc(item['url'])}" {'hidden' if not rank else ''}>
          <span class="shop-card-rank" data-rank-cell aria-label="単価順位">{rank}</span><div class="shop-card-image-wrap">{image}</div><div class="shop-card-prices"><div class="shop-unit">{yen(item['unit_price'])}<small> / {esc(category['metric_label'])}</small></div></div><div class="value-badge-row" data-value-badges aria-label="安さの理由">{reasons_html}</div><div class="shop-card-head"><details class="product-name"><summary><span class="shop-card-title">{esc(display_name(item['name']))}</span><span class="name-toggle" aria-hidden="true"></span></summary><p class="original-name">楽天の商品名：{esc(item['name'])}</p></details><div class="shop-card-shop">{esc(item.get('shop'))}</div><div class="shop-card-tags">{quantity_text(category, item)} · {esc(item['quantity_evidence'])} · {esc(group_label(category, item['group']))}</div><p class="shop-usage" data-row-usage hidden></p></div><div class="shop-checkout"><div class="shop-card-meta"><div class="shop-total"><span>商品総額</span>{yen(item['price'])}</div><div class="shipping">{esc(shipping_label(item.get('postage_flag')))}</div></div><div class="shop-card-action"><a class="btn secondary" {affiliate_attrs(category, item, rank, 'comparison_card')}>楽天で確認</a></div></div></article>''')
    return ''.join(parts)


def guide_html(category):
    return '<div class="guide-grid">' + ''.join(f'<p class="guide-item">{esc(x)}</p>' for x in category.get('guide', [])) + '</div>'


def faq_html(category):
    return '<div class="faq">' + ''.join(f'<details><summary>{esc(x["q"])}</summary><p>{esc(x["a"])}</p></details>' for x in category.get('faq', [])) + '</div>'


def footer():
    discovery_links = ''.join(f'<a href="{BASE_URL}categories/{key}/">{name}</a> ' for key,name in [('dog-food','犬のごはん'),('cat-food','猫のごはん'),('dog-toys','犬のおもちゃ'),('cat-toys','猫のおもちゃ')])
    return f'''<footer class="footer"><div class="wrap footer-box"><nav aria-label="暮らしと用品" class="discovery-links">{discovery_links}<a href="{BASE_URL}life/">暮らしの読み物</a></nav><div class="footer-brand"><img class="footer-logo" src="{BASE_URL}assets/pet-cost-logo.svg" alt="ペット用品コスパ比較" width="184" height="36"></div><div>当サイトはアフィリエイト広告を利用しています。価格・在庫・送料・商品仕様は取得後に変更される場合があるため、購入前に各販売店の商品ページでご確認ください。<p><a href="{BASE_URL}privacy/">プライバシーポリシー・アクセス解析について</a></p></div><div class="rakuten-credit"><!-- Rakuten Web Services Attribution Snippet FROM HERE --><a href="https://developers.rakuten.com/" target="_blank" rel="noopener">Supported by Rakuten Developers</a><!-- Rakuten Web Services Attribution Snippet TO HERE --></div></div></footer>'''


def privacy_page(categories):
    """Explain actual third-party analytics, local storage and affiliate links."""
    body = f'''{nav(categories)}
<main id="main" class="main wrap">
  <header class="page-intro"><div class="category-intro-copy">
    <p class="home-kicker">サイトの運営とデータについて</p>
    <h1>プライバシーポリシー</h1>
    <p class="intro-copy">当サイトのアクセス解析、端末内への設定保存、アフィリエイト広告について説明します。</p>
  </div></header>
  <section class="section method-section" aria-label="プライバシーの取り扱い">
    <h2>1. アクセス解析について</h2>
    <p>当サイトはGoogle アナリティクス 4（GA4）を利用しています。ページの閲覧、カテゴリーの選択、比較機能の利用、広告リンクのクリックなどの利用状況を把握し、サイトの改善に役立てます。Google アナリティクスはCookieなどの技術を使用し、閲覧状況やブラウザ・端末に関する情報を収集する場合があります。</p>
    <p>当サイト独自のイベントでは、比較カテゴリー・商品識別子・単価・操作の種類などを送信する場合があります。一方、ペットシーツの1日の使用枚数や手持ち在庫の具体的な数値は、サイト独自のGA4イベントには含めません。</p>
    <p>Googleによるデータの取り扱いは<a href="https://policies.google.com/technologies/partner-sites?hl=ja" rel="noopener" target="_blank">Googleのサービスを使用するサイトから収集した情報の使用</a>をご確認ください。</p>
    <h2>2. Cookie・解析を制限する方法</h2>
    <p>ブラウザの設定でCookieを制限・削除できます。対応ブラウザでは<a href="https://tools.google.com/dlpage/gaoptout?hl=ja" rel="noopener" target="_blank">Google アナリティクス オプトアウト アドオン</a>も利用できます。これらの設定によってアクセス解析の一部が行われなくなる場合があります。</p>
    <h2>3. 端末内に保存する情報</h2>
    <p>比較に使用するカテゴリーやサイズ、使用量、保存した商品の識別子などは、お使いのブラウザのローカルストレージに保存される場合があります。ペットシーツの手持ち在庫は計算中だけ保持し、端末には保存しません。ページを開き直すかサイズを切り替えると0枚に戻ります。保存した情報はブラウザのサイトデータを削除すれば消去できます。会員登録や氏名・住所の入力は必要ありません。</p>
    <h2>4. 広告と外部サイトについて</h2>
    <p>当サイトは楽天市場、Yahoo!ショッピング（バリューコマース）などへのアフィリエイト広告リンクを利用し、リンク先で購入された場合などに紹介料を受け取ることがあります。商品の販売、決済、配送、Cookieの取り扱いはリンク先の事業者が行います。表示価格・在庫・送料・商品仕様は取得後に変更される場合があり、購入前に販売ページでご確認ください。</p>
    <h2>5. お問い合わせ・改定</h2>
    <p>サイトの表示や比較方法については<a href="https://github.com/stusaurus/pet-cost-jp/issues" rel="noopener" target="_blank">公開GitHub Issue</a>をご利用いただけます。投稿内容は公開され、GitHubのアカウントが必要になる場合があります。氏名・連絡先などの個人情報は公開投稿しないでください。</p>
    <p>計測方法や利用サービスの変更に伴い、この内容を更新する場合があります。最終更新：2026年11月21日。</p>
    <p><a class="text-link" href="{BASE_URL}">比較サイトのトップに戻る →</a></p>
  </section>
</main>{footer()}{mobile_dock(categories, 'privacy')}'''
    schema = {'@context': 'https://schema.org', '@type': 'WebPage',
              'name': 'プライバシーポリシー', 'url': BASE_URL + 'privacy/'}
    return shell(f'プライバシーポリシー | {SITE_NAME}',
                 'アクセス解析、Cookie、比較条件の端末保存、アフィリエイト広告の取り扱いを説明します。',
                 body, schema=schema, page_path='privacy/', page_class='privacy')


def category_choice_guide(category):
    """Visible, product-neutral advice: never imply an unselected size is cheapest."""
    notes = {
        'pet-sheets': (
            'ペットシーツを選ぶときの確認ポイント',
            'レギュラー・ワイド・スーパーワイドは別の条件です。実際に使うサイズを選んでから1枚単価を比較し、吸収力・厚さは販売ページの仕様で確認してください。',
            '猫砂の素材別単価を比べる', 'cat-litter',
        ),
        'cat-litter': (
            '猫砂の価格を比べるときの確認ポイント',
            '紙・おから・木・鉱物では使い方や処理方法が異なります。素材をそろえて1L単価を比較し、kg表記だけの商品を勝手にL換算しません。',
            'システムトイレ用シートを比べる', 'system-toilet-sheets',
        ),
        'system-toilet-sheets': (
            'システムトイレ用シートを選ぶときの確認ポイント',
            '1枚単価だけでなく、本体に対応するシリーズ・寸法・必要な交換頻度を確認してください。対応が不明な商品は無理に同じランキングへ混ぜません。',
            '猫砂の素材別単価を比べる', 'cat-litter',
        ),
    }
    title, explanation, link_label, target = notes[category['id']]
    return f'''<section class="section method-section" aria-label="選ぶ前に確かめたいこと">
<h2>{esc(title)}</h2><p>{esc(explanation)}</p>
<p><a class="text-link" href="{BASE_URL}categories/{target}/">{esc(link_label)} →</a></p>
</section>'''


SHEET_SIZE_PATHS = {'regular': 'regular', 'wide': 'wide', 'super_wide': 'super-wide'}
LITTER_MATERIAL_PATHS = {'paper': 'paper', 'okara': 'okara', 'wood': 'wood', 'mineral': 'mineral'}
DEDICATED_PATHS = {'pet-sheets': SHEET_SIZE_PATHS, 'cat-litter': LITTER_MATERIAL_PATHS}


def category_page(category, items, categories, updated, fixed_group=None):
    dedicated_paths = DEDICATED_PATHS.get(category['id'], {})
    if fixed_group:
        if fixed_group not in dedicated_paths:
            raise ValueError('Unsupported dedicated size')
        items = [item for item in items if item.get('group') == fixed_group]
        category = {**category, 'default_group': fixed_group, 'groups': {fixed_group: category['groups'][fixed_group]}, 'rank_all': False}
    initial = visible_default_items(category, items)
    stats = comparison_stats(initial)
    label = group_label(category, category.get('default_group', 'all'))
    prompt = {'pet-sheets': '使っているサイズは？', 'cat-litter': '普段使っている素材は？', 'system-toilet-sheets': '使っているトイレは？'}[category['id']]
    fit_note = {'pet-sheets': 'いつものサイズだけで比較します。厚さ・吸収力は商品ごとに確かめてください。', 'cat-litter': 'いつもの素材・用途だけで比較します。kgからLへの推測換算はしません。', 'system-toilet-sheets': '本体に合うシリーズだけで比較します。寸法・対応機種は購入前に商品ページで確認してください。'}[category['id']]
    suffix = 'L' if category['metric'] == 'per_liter' else '枚'
    search_heading = {
        'pet-sheets': 'ペットシーツの価格比較と30日分の買い足し計算',
        'cat-litter': '猫砂の素材別価格比較と1か月の購入量計算',
        'system-toilet-sheets': 'システムトイレ用シートの対応商品と1枚単価比較',
    }[category['id']]
    search_intro = {
        'pet-sheets': 'レギュラー・ワイド・スーパーワイドから普段使うサイズを選び、1枚単価・商品価格・送料条件を比較。1日の使用枚数と手持ち在庫から30日分の必要セット数も計算できます。',
        'cat-litter': '紙・おから・木・鉱物など普段使う素材に絞り、猫砂の1L単価・商品価格・送料条件を比較。1か月の使用L数から必要セット数と余る量を計算できます。トイレ方式への適合は別途確認してください。',
        'system-toilet-sheets': '使っているトイレ本体に合うシートを選び、1枚あたりの単価・商品価格・送料条件を比較します。対応機種・寸法は購入前に確認してください。',
    }[category['id']]
    if fixed_group and category['id'] == 'pet-sheets':
        search_heading = f'{label}サイズのペットシーツ価格比較・30日分の購入計算'
        size_note = {'regular': 'レギュラー表記でも寸法は商品ごとに異なるため、トレーに合うか確認してください。', 'wide': 'ワイド表記でも実寸や吸収部分の広さは商品ごとに異なります。使用中のトレーを測って確認してください。', 'super_wide': 'スーパーワイド表記でも実寸は商品ごとに異なります。敷く場所とトレーへの適合、収納場所を確認してください。'}[fixed_group]
        search_intro = f'{label}だけを比較し、1枚単価と商品価格、送料条件を確認。普段使う枚数と在庫から必要な購入セット数を計算できます。{size_note}'
    if fixed_group and category['id'] == 'cat-litter':
        material_name = {'paper': '紙製', 'okara': 'おから', 'wood': '木製', 'mineral': '鉱物系'}[fixed_group]
        material_note = {'paper': '紙製でも固まり方や処理方法は商品により異なります。', 'okara': 'おから製でも原材料・処理方法は商品により異なります。', 'wood': '木製でも固まる砂とシステムトイレ用チップは用途が異なります。', 'mineral': '鉱物系でも粒の大きさ・粉立ち・処理方法は商品により異なります。'}[fixed_group]
        search_heading = f'{material_name}の猫砂の価格比較・30日分の購入量計算'
        search_intro = f'{material_name}の猫砂を1L単価・商品価格・送料条件で比較し、月間使用量から購入セット数と余る量を計算できます。{material_note}使用中のトイレへの適合を購入前に確認してください。kgのみの商品は推測換算しません。'
    # Keep the price and quantity phrases together when the heading wraps.
    split_at = '・' if fixed_group else 'と'
    heading_parts = search_heading.split(split_at, 1)
    heading_html = esc(heading_parts[0] + split_at) + '<wbr><span>' + esc(heading_parts[1]) + '</span>'
    entry_links = {
        'pet-sheets': [('#comparison-conditions', 'サイズを選んで比べる'),
                       ('#monthly-sheet-guide-heading', '30日分の必要枚数'),
                       ('#comparison-method', '比較方法を確認する')],
        'cat-litter': [('#comparison-conditions', '素材を選んで比べる'),
                       ('#monthly-litter-heading', '1か月の必要量'),
                       ('#comparison-method', '比較方法を確認する')],
        'system-toilet-sheets': [('#comparison-conditions', '対応シリーズを選ぶ'),
                                ('#comparison-method', '比較方法を確認する')],
    }[category['id']]
    entry_navigation = ('<nav aria-label="このページでできること" class="results-bridge">'
                        + ''.join(f'<a class="text-link" href="{href}">{esc(label)} →</a>'
                                  for href, label in entry_links) + '</nav>')
    schema = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'トップ', 'item': BASE_URL},
        {'@type': 'ListItem', 'position': 2, 'name': category['name'], 'item': f"{BASE_URL}categories/{category['id']}/"},
    ]}
    if fixed_group:
        schema['itemListElement'].append({'@type': 'ListItem', 'position': 3, 'name': label, 'item': BASE_URL + 'categories/' + category['id'] + '/' + dedicated_paths[fixed_group] + '/'})
    size_navigation = ''
    if category['id'] == 'pet-sheets':
        names = {'regular': 'レギュラー', 'wide': 'ワイド', 'super_wide': 'スーパーワイド'}
        size_links = [f'<a class="text-link" href="{BASE_URL}categories/pet-sheets/{slug}/">{names[group]}専用の価格・購入量比較へ →</a>' for group, slug in SHEET_SIZE_PATHS.items() if group != fixed_group]
        if fixed_group:
            size_links.insert(0, f'<a class="text-link" href="{BASE_URL}categories/pet-sheets/">全サイズの比較へ →</a>')
        size_navigation = '<nav class="results-bridge" aria-label="ペットシーツのサイズ別比較">' + ''.join(size_links) + '</nav>'
    if category['id'] == 'cat-litter':
        names = {'paper': '紙製', 'okara': 'おから', 'wood': '木製', 'mineral': '鉱物系'}
        links = [f'<a class="text-link" href="{BASE_URL}categories/cat-litter/{slug}/">{names[group]}の猫砂の比較へ →</a>' for group, slug in dedicated_paths.items() if group != fixed_group]
        if fixed_group:
            links.insert(0, f'<a class="text-link" href="{BASE_URL}categories/cat-litter/">全素材の比較へ →</a>')
        size_navigation = '<nav class="results-bridge" aria-label="猫砂の素材別比較">' + ''.join(links) + '</nav>'
    body = f'''{nav(categories, category['id'])}
    <header class="page-intro wrap"><div class="category-intro-copy"><p class="home-kicker">うちの子の、いつもの用品</p><h1>{heading_html}</h1><p class="intro-copy">{esc(search_intro)}</p><span class="updated">最終更新 {esc(updated)}</span></div><div class="category-art">{care_art(category['id'], role='category')}</div></header>
    <main id="main" class="main wrap" data-metric="{category['metric']}" data-metric-label="{category['metric_label']}">
      {entry_navigation}
      {pet_sheet_answer(category, items) if not fixed_group else ''}
      {cat_litter_answer(category, items) if not fixed_group else ''}
      {system_sheet_answer(category, items)}
      {group_answer(category, items, fixed_group)}
      <section class="condition-panel" id="comparison-conditions" aria-labelledby="condition-heading" data-condition-panel>
        <div class="condition-heading-row"><div><div class="step-label"><span class="step-number">01</span>まずは、いつも使うものから</div><h2 id="condition-heading">{prompt}</h2></div><span class="condition-progress" data-condition-progress>条件を選ぶ <span aria-hidden="true">→</span> 比較する</span></div>
        <p class="condition-note">{fit_note}</p>
        {'<p class="condition-note" role="note" data-litter-fit-warning><strong>先にトイレ方式・素材を確認：</strong>固まる猫砂とシステムトイレ用チップは用途が異なります。木製でも両方式があるため、素材名だけで適合を判断せず、商品説明で「固まるタイプ／システムトイレ用」と使用中の本体への対応を確認してください。素材を問わない価格比較は購入推奨ではありません。</p>' if category['id'] == 'cat-litter' else ''}
        <div class="filter-wrap"><div data-group-filter data-fixed-group="{esc(fixed_group or '')}" data-default-group="{esc(category.get('default_group', 'all'))}" data-rank-all="{1 if category.get('rank_all') else 0}">{filter_buttons(category, items)}</div></div>
        {'<div class="condition-note" data-litter-switch-panel><label for="litter-current-unit-price"><strong>今使っている猫砂の1L単価（税込・円）</strong></label> <input id="litter-current-unit-price" type="number" min="1" max="1000000" step="0.01" inputmode="decimal" data-litter-current-unit-price placeholder="例：150" aria-describedby="litter-switch-help"> <label for="litter-current-pack-liters">現在の商品1セットの総容量（L）</label> <input id="litter-current-pack-liters" type="number" min="0.01" max="1000000" step="any" inputmode="decimal" data-litter-current-pack-liters placeholder="例：7"> <label for="litter-current-pack-price">現在の商品1セットの価格（税込・円）</label> <input id="litter-current-pack-price" type="number" min="1" max="100000000" step="any" inputmode="decimal" data-litter-current-pack-price placeholder="例：980"> <p id="litter-switch-help">単価のみなら月間消費額の差を試算します。現在のセット容量と価格も両方入力すると、30日分の購入セット数・支払商品代金・余剰量を候補商品と比較します。送料・トイレ本体代・交換負担は含みません。同じ用途・対応方式の商品だけで比較してください。</p><p data-litter-switch-result role="status" aria-live="polite">素材を選び、月間使用量と今の1L単価を入力すると差額を表示します。</p></div>' if category['id'] == 'cat-litter' else ''}
        <div class="condition-foot"><p class="result-status" data-result-status role="status" aria-live="polite" aria-atomic="true">選ぶと、うちの条件の比較に切り替わります。</p><span class="condition-save">次回もこの端末で引き継げます</span></div>
        {usage_panel(category)}
      </section>
      <div class="condition-start" data-condition-start><span class="start-mark">{icon('fit')}</span><div><p>いつもの条件が、比較のスタート。</p><span>選んだあとに、単価・買う量・今回の出費を比べられます。使用量の入力は任意です。</span></div></div>
      <noscript><style>[data-comparison-results][hidden]{{display:block!important}}[data-condition-start],[data-group-filter],.condition-foot{{display:none!important}}</style><p class="condition-note">JavaScriptが無効のため、{esc(label)}の比較例を表示しています。条件・使用量の変更にはJavaScriptを有効にしてください。</p></noscript>
      <div data-comparison-results hidden>
      <aside class="comparison-sticky" data-comparison-sticky aria-label="現在の比較条件"><div class="comparison-sticky-inner">
        <a class="sticky-cell sticky-condition" href="#comparison-conditions" aria-label="比較条件を変更"><span class="sticky-label" data-sticky-condition-title>比較例の条件</span><strong class="sticky-value" data-sticky-condition>{esc(label)}</strong></a>
        <div class="sticky-cell sticky-price"><span class="sticky-label">掲載単価最小</span><strong class="sticky-value" data-sticky-min>{yen(stats['min'])} / {esc(category['metric_label'])}</strong></div>
        <div class="sticky-cell sticky-gap"><span class="sticky-label">中央値との差</span><strong class="sticky-value" data-sticky-gap>{relative_price_label(stats['min'], stats['median'])}</strong></div>
        <div class="sticky-cell sticky-count"><span class="sticky-label">表示件数</span><strong class="sticky-value" data-sticky-count>{len(initial)}件</strong></div><a class="sticky-jump" href="#product-ranking" aria-label="商品ランキングへ移動">一覧</a>
      </div></aside>
      <section class="answer-section" id="comparison-answer" aria-label="この条件の比較結果">
        {featured_box(category, initial[0] if initial else None, initial)}
        <p class="empty-result" data-empty-result {'hidden' if initial else ''}>この条件では、安全に単価を比較できる掲載商品がありません。別の条件を選んでください。</p>
        <div class="results-bridge"><a class="text-link" href="#top-three">2位・3位の差を見る</a><a class="text-link" href="#comparison-angles">別の選び方で比べる</a></div>
      </section>
      <section class="section snapshot-section" id="top-three" aria-labelledby="top3-heading">
        <div class="section-head"><div><div class="step-label"><span class="step-number">02</span>うちに合う買い方を比べる</div><h2 id="top3-heading">1位・2位・3位、どのくらい違う？</h2><p class="section-sub">バーの長さは単価。同じ尺度、0円から表示しています。</p></div></div>
        <div class="top3-strip" data-top3-strip>{snapshot_cards(category, initial)}</div><p class="snapshot-note">同じ単価なら、バーも同じ長さ。送料別商品の送料は未加算です。順位は商品価格順で、支払総額や品質のおすすめではありません。</p>
      </section>
      <section class="section buying-section" id="comparison-angles" aria-labelledby="angle-heading">
        <div class="section-head"><div><p class="section-eyebrow">暮らしに合わせて、選び方も。</p><h2 id="angle-heading">次の買い足し、どう買う？</h2><p class="section-sub">今日はどれを大切にしますか？ 押すと、その選び方の候補へ。</p></div><a class="text-link" href="#comparison-conditions" data-open-usage>使用量を入れる</a></div>
        <div class="angle-grid" data-angle-grid>{angle_cards(category, initial)}</div><p class="condition-note" data-usage-scale-note hidden>細いバーは持つ期間。3候補を同じ尺度で比べています。</p>{angle_detail(category, initial)}
        <p class="angle-note">品質のおすすめではなく、数値による選び方です。同じ商品が複数の候補になることもあります。商品総額に送料別の送料は未加算です。</p>
      </section>
      <section class="section" id="product-ranking" aria-labelledby="ranking-heading">
        <div class="section-head list-heading"><div><div class="step-label"><span class="step-number">03</span>買う量と今回の出費を確かめる</div><h2 id="ranking-heading">うちの条件で、商品価格の単価が安い順</h2><p class="section-sub" data-list-context>{esc(label)} · {len(initial)}件 · {esc(category['metric_label'])}あたり</p></div><a class="text-link" href="#comparison-conditions">条件を変更</a></div>
        <div class="product-grid" data-product-grid>{product_rows(items, category)}</div><p class="empty-result" data-list-empty {'hidden' if initial else ''}>比較できる商品がありません。</p>
      </section>
      <section class="section calc-section" id="store-calculator" aria-labelledby="calculator-heading">
        <div class="section-head"><div><p class="step-label">お店で同じ条件の商品を見つけたら</p><h2 id="calculator-heading">店頭の商品も、うちの条件で比較</h2></div></div>
        <div class="calc-steps" aria-label="店頭比較の流れ"><span>値段と数量を入力</span><span>{category['metric_label']}単価に換算</span><span>掲載最安と比較</span></div>
        <div class="calc-layout"><form class="calculator" data-calculator novalidate><div class="calc-inputs">
          <label class="input-label">店頭の値段<span class="input-unit">（税込・円）</span><input class="input" type="text" inputmode="decimal" autocomplete="off" data-calc-price aria-label="店頭商品の総額" aria-describedby="calc-error" placeholder="例：980"></label>
          <label class="input-label">総数量<span class="input-unit">（{suffix}）</span><input class="input" type="text" inputmode="decimal" autocomplete="off" data-calc-qty aria-label="店頭商品の数量" aria-describedby="calc-error" placeholder="例：{'10' if suffix == 'L' else '100'}"></label>
        </div><button class="btn secondary" data-calc-button type="submit">この価格を比較する</button><p class="calc-message" id="calc-error" data-calc-error role="status" hidden></p><p class="calc-context">比較する条件：<strong data-calc-condition>{esc(label)}</strong> <a href="#comparison-conditions" class="text-link">変更</a></p></form>
        <div class="calc-output" aria-live="polite" aria-atomic="true"><p class="calc-placeholder" data-calc-placeholder><b>袋の値段を、同じ単位に。</b>値段 ÷ 総数量で{category['metric_label']}単価に換算し、現在掲載中の楽天商品と比べます。</p><div data-calc-result hidden></div></div></div>
        <p class="calc-disclaimer">店頭商品も選択中の条件と合うか確認してください。送料別の掲載商品は送料未加算です。吸収力・素材の質・ペットとの相性は価格比較に含みません。</p>
      </section>
      </div>
      <a class="text-link" href="{BASE_URL}#pet-journey">うちの子と用品を選び直す →</a>
      {size_navigation}
      {sheet_size_overview(category, items) if not fixed_group else ''}
      {monthly_pet_sheet_guide() if category['id'] == 'pet-sheets' else cat_litter_monthly_guide() if category['id'] == 'cat-litter' else ''}
      {profile('dog' if category['id'] == 'pet-sheets' else 'cat')}
      <section class="section method-section" id="comparison-method" aria-label="比較方法とよくある質問">
        <details class="method-details"><summary>比較するときのポイント</summary>{guide_html(category)}</details>
        <details class="method-details"><summary>このランキングの作り方</summary><p class="method">楽天市場の商品名に明記された枚数・容量だけを使い、「掲載商品価格 ÷ 総数量」で単価を計算します。</p><ul class="method method-list"><li>サイズ・容量が一意に確定できない選択式商品は除外</li><li>kgしかない猫砂はLへ推測換算しない</li><li>中古・訳あり・定期便・ふるさと納税などは除外</li><li>同じ商品ファミリーは最小単価と最小商品価格の最大2件まで</li><li>中央値は単価を安い順に並べた中央の値。偶数件では中央2件の平均</li><li>表示単価は小数点以下を丸めています。順位と価格差は丸める前の値で計算</li></ul><p class="method">これは送料別商品の送料を加算しない商品価格の単価順位です。支払総額の順位ではなく、吸収力・消臭力・原材料・ペットとの相性の評価でもありません。</p></details>
        <h2>よくある質問</h2>{faq_html(category)}
      </section>
      {category_choice_guide(category)}
    </main>{footer()}{mobile_dock(categories, category['id'])}'''
    if category['id'] == 'pet-sheets':
        title = f"ペットシーツの30日必要枚数・買い足し計算｜楽天・Yahoo!価格比較 | {SITE_NAME}"
        desc = ("ペットシーツの30日分を1日の使用枚数と手持ち在庫から計算。"
                "レギュラー・ワイド・スーパーワイド別に必要セット数、商品代金、余る枚数を計算。同一商品を楽天・Yahoo!で照合できた場合は単袋・まとめ買いの価格も比較できます。")
    elif category['id'] == 'cat-litter':
        title = f"猫砂は1か月に何袋必要？購入セット数・商品代金と1L単価を比較 | {SITE_NAME}"
        desc = ("猫砂を月に何L使うか入力すると、紙・おから・木・鉱物など素材別の商品について、"
                "30日分の購入セット数・商品代金・余るL数を計算できます。販売単位と送料条件も明示。")
    else:
        title = f"{category['name']}はどれが安い？{category['metric_label']}あたりで比較 | {SITE_NAME}"
        desc = f"{category['name']}を{category['metric_label']}あたりに換算して安い順に比較。数量が曖昧な商品は除外し、条件別の最安値・総額・数量根拠まで確認できます。"
    if fixed_group:
        title = (f'ペットシーツ {label}の価格比較｜楽天・Yahoo!・30日購入計算 | {SITE_NAME}' if category['id'] == 'pet-sheets' else f'{material_name}の猫砂の価格比較｜1L単価・30日分の購入額 | {SITE_NAME}')
        desc = search_intro + (' 同一商品を両モールで照合できた場合は楽天・Yahoo!の価格、単袋・まとめ買いの購入代金も比較できます。' if category['id'] == 'pet-sheets' else '')
    return shell(title, desc, body, category['id'], schema, page_path=f"categories/{category['id']}/{dedicated_paths[fixed_group]}/" if fixed_group else None)


def homepage(categories, summaries, updated):
    ordered = sorted(categories, key=lambda c: (summaries.get(c['id'], {}).get('deal_percent', 0), summaries.get(c['id'], {}).get('total_count', 0)), reverse=True)
    entries = []
    for position, category in enumerate(ordered, 1):
        s = summaries.get(category['id'], {})
        gap = s.get('deal_percent', 0)
        entries.append(f'''<a class="category-entry {category_theme(category['id'])}" data-editorial-category="{category['id']}" data-editorial-position="{position}" data-spotlight-link data-category-id="{category['id']}" data-gap-percent="{gap}" href="{BASE_URL}categories/{category['id']}/">
          <div class="entry-top"><span class="entry-icon">{icon(category['id'])}</span><h3>{esc(short_name(category))}</h3></div><p class="entry-condition">{esc(s.get('default_label', ''))} · {esc(category['metric_label'])}あたりで比較</p>
          <div class="entry-price-wrap"><p class="entry-caption">この条件の掲載単価最小</p><p class="entry-price">{yen(s.get('min'))}<small> / {category['metric_label']}</small></p></div>
          <div class="entry-gap"><b>{gap}%</b><span>掲載中央値より低い</span></div><div class="entry-chart">{price_chart(s.get('min'), s.get('median'), category['metric_label'], style_class='price-chart')}</div>
          <div class="entry-cta"><span>条件を選んで比較</span><span class="entry-count">この条件 {s.get('default_count', 0)}件</span></div>
        </a>''')
    starts = []
    for c in categories:
        question, choices, pet = {
            'pet-sheets': ('使っているサイズは？', 'レギュラー / ワイド / スーパーワイド', '犬・猫のトイレに'),
            'cat-litter': ('普段使っている素材は？', '紙 / おから / 木 / 鉱物など', '猫のトイレに'),
            'system-toilet-sheets': ('使っているトイレは？', 'デオトイレ / ニャンとも / 各社共通など', '猫のシステムトイレに'),
        }[c['id']]
        starts.append(f'''<a class="care-entry {category_theme(c['id'])}" data-pet-category="{c['id']}" href="{BASE_URL}categories/{c['id']}/"><span class="care-art">{care_art(c['id'])}</span><div class="care-copy"><span class="care-for">{pet}</span><h3>{esc(short_name(c))}</h3><p class="care-question">{question}</p><p class="care-choices" data-saved-condition>{choices}</p></div><span class="care-arrow" aria-hidden="true">→</span></a>''')
    schema = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': SITE_NAME, 'url': BASE_URL, 'description': 'うちで使えるペット用品を、うちの条件・使用量で比較するサイト'}
    body = f'''{nav(categories)}<main id="main" class="main wrap">
      <header class="home-intro"><div class="home-intro-copy"><p class="home-kicker">犬と猫の暮らし手帖</p><h1>うちの子と、<br><em>今日を楽しむ。</em></h1><p class="home-note">しぐさの理由を読んだり、雨の日の遊びを探したり。<br>いつもの用品は、使う量と買い足す金額で比べられます。</p><nav class="hero-quick-actions" aria-label="商品選びの近道"><a class="hero-start" href="#categories">商品をすぐ比べる <span aria-hidden="true">↓</span></a><a class="hero-secondary" href="#pet-journey">犬・猫から選ぶ →</a><a class="hero-secondary" href="#pet-life">暮らしの読み物 →</a></nav></div><figure class="home-scene"><img class="home-photo" src="{BASE_URL}assets/living/home.webp" alt="朝の光の中、犬と猫がラグでくつろぐ。ごはんと遊びの道具が自然にある暮らし" width="1200" height="800" fetchpriority="high"></figure></header>
      {pet_life.living_routes()}
      {pet_life.homepage_section()}
      {journey()}
      <section class="home-comparison" id="categories" aria-labelledby="categories-heading"><div class="section-head"><div><p class="section-eyebrow">条件が決まっている方へ</p><h2 id="categories-heading">いつもの用品をすぐ比べる</h2></div><span class="section-count">サイズ・素材・本体から</span></div><div class="care-entry-grid">{''.join(starts)}</div></section>
      <nav class="home-extra-categories" aria-label="ペットシーツのサイズ別比較">
        <strong>ペットシーツ｜使っているサイズで直接比較</strong>
        {''.join(f'<a data-home-dedicated-entry href="{BASE_URL}categories/pet-sheets/{slug}/">ペットシーツ {label} →</a>' for label, slug in [('レギュラー', 'regular'), ('ワイド', 'wide'), ('スーパーワイド', 'super-wide')])}
        <small>1枚単価と、使用枚数・在庫に応じた30日分の購入額を比較できます。</small>
      </nav>
      <nav class="home-extra-categories" aria-label="猫砂の素材別比較">
        <strong>猫砂｜使っている素材で直接比較</strong>
        {''.join(f'<a data-home-dedicated-entry href="{BASE_URL}categories/cat-litter/{slug}/">{label}の猫砂 →</a>' for label, slug in [('紙製', 'paper'), ('おから', 'okara'), ('木製', 'wood'), ('鉱物系', 'mineral')])}
        <small>1L単価と月間購入量を比較できます。素材に加えてトイレ方式・商品仕様も確認してください。</small>
      </nav>
      <section class="home-monthly-sheet-entry" aria-label="ペットシーツの必要枚数から探す">
        <h2>ペットシーツ、1か月で何枚使う？</h2>
        <p>1日5枚なら30日で150枚。手持ちの同じサイズのシーツが40枚あれば、買い足しは110枚です。使っているサイズを選び、実際の使用枚数と在庫から、商品ごとの必要セット数・購入額・余る枚数を計算できます。送料別商品の送料は未加算で、交換回数をおすすめするものではありません。</p>
        <a class="hero-secondary" data-monthly-sheet-entry href="{BASE_URL}categories/pet-sheets/#comparison-conditions">手持ち在庫を引いて、30日分の購入セット数を計算する →</a>
      </section>
      <nav class="home-extra-categories" aria-label="犬猫のごはん・遊びの用品">
        <strong>ごはん・遊びの用品も比較</strong>
        <a href="{BASE_URL}categories/dog-food/">犬のごはん →</a>
        <a href="{BASE_URL}categories/cat-food/">猫のごはん →</a>
        <a href="{BASE_URL}categories/dog-toys/">犬のおもちゃ →</a>
        <a href="{BASE_URL}categories/cat-toys/">猫のおもちゃ →</a>
        <small>対応商品が確認できる範囲で表示します。価格と適合条件は各ページで確認してください。</small>
      </nav>
      {trust_strip('comparison-standards')}
      <section class="home-journey" aria-label="うちの使い方で比較する流れ"><div><span class="journey-icon">{icon('fit')}</span><h3>うちで使える？</h3><p>いつものサイズ・素材・本体から。<br>使える条件だけで価格を比較。</p></div><div><span class="journey-icon">{icon('audit')}</span><h3>どのくらい持つ？</h3><p>使用量を入れれば、期間と月の費用に。<br>単価を、暮らしの数字へ。</p></div><div><span class="journey-icon">{icon('bulk')}</span><h3>買い足すならどれ？</h3><p>今回の出費も、まとめ買いも。<br>うちに合う買い方を選ぶ。</p></div></section>
      <p class="home-usage-note">使用量の入力は任意。条件・使用量は、この端末に保存されます。</p>
      <details class="home-price-details" data-daily-spotlight><summary><span>今日の価格差も見る</span><span class="updated">最終更新 {esc(updated)}</span></summary><p class="section-sub">代表条件での比較例。価格差が大きい順に表示しています。</p><div class="category-entry-grid">{''.join(entries)}</div><p class="home-price-note">価格差は、表示した条件の「掲載単価の最小値と中央値の差」です。過去価格や値下げを示すものではありません。ご自身の条件は、カテゴリを開いて選んでください。</p></details>
      <section class="home-tools"><details class="home-standards" id="comparison-standards"><summary><span class="standards-icon">{icon('fit')}</span><span>気持ちよく選ぶために、<br><b>比較の基準をそろえています。</b></span><span class="disclosure-mark" aria-hidden="true">+</span></summary><div class="standards-body"><p>サイズ・素材・対応シリーズを混ぜずに比較。数量が曖昧な選択式商品、中古・訳あり商品は除外し、更新ごとに数量・分類・単価・重複を監査しています。</p><p>単価順位は、品質やペットとの相性のおすすめではありません。送料別の送料は未加算。購入前に楽天で仕様・送料・現在価格を確認してください。</p></div></details><div class="store-home-note"><span class="standards-icon">{icon('quantity')}</span><div><h3>お店で見つけた、いつもの用品も。</h3><p>各カテゴリの店頭比較で、値段と数量を同じ単位に。うちの条件の商品と比べられます。</p></div></div></section>
    </main>{footer()}{mobile_dock(categories)}'''
    return shell(f'{SITE_NAME} | うちの条件・使い方で比べる', 'ペットシーツのサイズ、猫砂の素材、システムトイレ本体に合う条件から価格比較。使用量を入れると持つ期間と30日分の費用も分かります。', body, schema=schema)


def write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')


def copy_static_verification_files():
    for source in ROOT.glob('google*.html'):
        shutil.copy2(source, SITE / source.name)
    if (ROOT / 'assets').exists():
        shutil.copytree(ROOT / 'assets', SITE / 'assets', dirs_exist_ok=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--reuse-data', action='store_true', help='Render committed, audited data without calling the API (local/PR QA only).')
    args = parser.parse_args()
    categories = load_categories()
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir(parents=True)
    updated = datetime.now(ZoneInfo('Asia/Tokyo')).strftime('%Y-%m-%d %H:%M JST')
    demo = os.environ.get('PET_COST_DEMO') == '1'
    summaries = {}
    for category in categories:
        category_updated = updated
        if args.reuse_data:
            payload = json.loads((ROOT / 'data' / f"{category['id']}.json").read_text(encoding='utf-8'))
            ranked = choose_ranked(payload['items'], category)
            category_updated = payload['updated']
        else:
            raw = load_fixture(category['id']) if demo else []
            if not demo:
                for keyword in category.get('keywords', [category.get('keyword', '')]):
                    if keyword:
                        raw.extend(fetch_items(keyword, pages=int(category.get('pages_per_keyword', 1))))
            ranked = choose_ranked(raw, category)
        pairs = []
        litter_pairs = []
        system_pairs = []
        if not args.reuse_data and not demo:
            if category['id'] == 'pet-sheets':
                pairs = build_pairs(category)
            elif category['id'] == 'cat-litter':
                litter_pairs = litter_marketplace_ui.build_pairs(category)
            elif category['id'] == 'system-toilet-sheets':
                system_pairs = system_sheet_marketplace_ui.build_pairs(category)
        def add_marketplace(page, group=None):
            page = inject_marketplace(page, render_marketplace(pairs, category_updated, group))
            page = litter_marketplace_ui.inject(page, litter_marketplace_ui.render(litter_pairs, category_updated, group))
            return system_sheet_marketplace_ui.inject(page, system_sheet_marketplace_ui.render(system_pairs, category_updated))
        page = category_page(category, ranked, categories, category_updated)
        write_text(SITE / 'categories' / category['id'] / 'index.html', add_marketplace(page))
        if category['id'] in DEDICATED_PATHS:
            for group, slug in DEDICATED_PATHS[category['id']].items():
                page = category_page(category, ranked, categories, category_updated, fixed_group=group)
                write_text(SITE / 'categories' / category['id'] / slug / 'index.html', add_marketplace(page, group))
        write_text(SITE / 'data' / f"{category['id']}.json", json.dumps({'updated': category_updated, 'category': category, 'items': ranked}, ensure_ascii=False, indent=2))
        spotlight_group = 'paper' if category['id'] == 'cat-litter' else category.get('default_group', 'all')
        initial = [x for x in ranked if x['group'] == spotlight_group]
        stats = comparison_stats(initial)
        summaries[category['id']] = {'total_count': len(ranked), 'default_count': len(initial), **stats, 'deal_percent': deal_percent(stats['min'], stats['median']), 'best': initial[0] if initial else None, 'default_label': group_label(category, spotlight_group)}
    if args.reuse_data:
        updated = max(json.loads((ROOT / 'data' / f"{c['id']}.json").read_text())['updated'] for c in categories)
    discovery_config = json.loads((ROOT / 'config' / 'discovery.json').read_text())
    discovery_data = {}
    prior_path = ROOT / 'data' / 'discovery.json'
    prior = json.loads(prior_path.read_text()) if prior_path.exists() else {}
    for key, config in discovery_config.items():
        if key == 'version':
            continue
        if args.reuse_data or demo:
            result = prior.get(key, {'items': [], 'research': {'fetched': 0, 'eligible': 0, 'held_by_reason': {}}, 'version': 1})
            if config.get('publish_products'):
                result = {**result, 'items': collect_catalog(result.get('items',[]),config)['items']}
        else:
            raw = []
            try:
                for keyword in config['keywords']:
                    raw.extend(fetch_items(keyword, pages=1))
                # Reviewed shops can fall outside the first broad-search page.
                # Use the documented shopCode filter; every result still passes the URL/title gate.
                for lookup in config.get('reviewed_lookups',[]):
                    raw.extend(fetch_items(lookup['keyword'], pages=1, shop_code=lookup['shop_code']))
                result = collect_catalog(raw, config)
            except Exception as error:
                # Never expose request URLs/credentials. Unverified prior prices are not reused.
                result = {'items': [], 'research': {'fetched': len(raw), 'eligible': 0, 'fetch_status': type(error).__name__}, 'version': 1}
        if not args.reuse_data and not demo:
            print('DISCOVERY_REVIEW ' + json.dumps({'category': key, **result}, ensure_ascii=False))
        if not config.get('publish_products'):
            result = {**result, 'items': []}
        result['updated'] = result.get('updated', '') if args.reuse_data else updated
        discovery_data[key] = result
        body = catalog_body(key, config, result, nav(categories), footer(), mobile_dock(categories))
        if key == 'dog-food':
            from a8_dog_food import inject_dog_food_ad, check_ad_integrity
            from a8_mogwan import inject_mogwan_ad, check_mogwan_ad_integrity
            body = inject_dog_food_ad(body)
            check_ad_integrity(body)
            body = inject_mogwan_ad(body)
            # Preserve both existing and new advertiser tracking originals.
            check_ad_integrity(body)
            check_mogwan_ad_integrity(body)
        schema = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'トップ', 'item': BASE_URL}, {'@type': 'ListItem', 'position': 2, 'name': config['name'], 'item': f'{BASE_URL}categories/{key}/'}]}
        if config.get('kind') == 'food':
            fit = '年齢・体格' if config.get('species') == 'dog' else '年齢'
            description = f"{config['name']}を{fit}とメーカー表記を確認した銘柄から比較。100g単価・商品総額・内容量に加え、入力した1日量から持つ日数や30日分の費用も確認できます。"
        else:
            description = f"{config['name']}を好きな遊び方から探し、商品タイトル・寸法・対象条件を確認できた候補だけを表示。価格ランキングではなく、楽天でサイズや仕様を確かめて選べます。"
        if config.get('kind') == 'food':
            seo_title = f"{config['name']}の価格・容量を比較｜100g単価と30日分の費用 | {SITE_NAME}"
        else:
            seo_title = f"{config['name']}を遊び方・サイズで探す｜楽天の商品を比較 | {SITE_NAME}"
        write_text(SITE / 'categories' / key / 'index.html', shell(seo_title, description, body, key, schema))
    errors = audit_catalog(discovery_data, discovery_config)
    if errors:
        raise RuntimeError('Discovery quality audit failed: '+ '; '.join(errors))
    write_text(SITE / 'data' / 'discovery.json', json.dumps(discovery_data, ensure_ascii=False, indent=2))
    write_text(SITE / 'index.html', homepage(categories, summaries, updated))
    life_title = 'うちの子との毎日｜犬と猫の暮らしの読み物'
    life_desc = '犬と猫の行動の豆知識や室内遊びを紹介。買い物がない日にも楽しめる暮らしの読み物。'
    life_schema = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': life_title, 'url': BASE_URL + 'life/', 'description': life_desc}
    write_text(SITE / 'life' / 'index.html', shell(life_title + ' | ' + SITE_NAME, life_desc, nav(categories, life=True) + pet_life.index_body() + footer() + mobile_dock(categories, life=True), schema=life_schema, page_path='life/', page_class='life'))
    quiz_title = '犬猫ものしりクイズ'
    quiz_desc = '毎日変わる今日の6問と犬・猫・混合の3コース。全66問から、解説と読み物で犬猫の行動を楽しく学べます。'
    quiz_path = 'life/quiz/'
    quiz_schema = {'@context': 'https://schema.org', '@type': 'WebPage', 'name': quiz_title, 'description': quiz_desc, 'url': BASE_URL + quiz_path, 'inLanguage': 'ja'}
    write_text(SITE / quiz_path / 'index.html', shell(quiz_title + ' | ' + SITE_NAME, quiz_desc, nav(categories, life=True) + pet_life.quiz_body() + footer() + mobile_dock(categories, life=True), schema=quiz_schema, page_path=quiz_path, page_class='life-quiz'))
    for article in pet_life.ARTICLES:
        page_path = pet_life.article_path(article)
        schema = {'@context': 'https://schema.org', '@type': 'Article', 'headline': article['title'], 'description': article['lead'], 'url': BASE_URL + page_path, 'inLanguage': 'ja'}
        write_text(SITE / page_path / 'index.html', shell(article['title'] + ' | ' + SITE_NAME, article['lead'], nav(categories, life=True) + pet_life.article_body(article) + footer() + mobile_dock(categories, life=True), schema=schema, page_path=page_path, page_class='life-article'))
    write_text(SITE / 'privacy' / 'index.html', privacy_page(categories))
    write_text(SITE / 'robots.txt', f'User-agent: *\nAllow: /\nSitemap: {BASE_URL}sitemap.xml\n')
    urls = [BASE_URL, BASE_URL + 'privacy/'] + [f"{BASE_URL}categories/{c['id']}/" for c in categories] + [f'{BASE_URL}categories/{key}/' for key in discovery_data]
    urls.extend(BASE_URL + 'categories/' + category_id + '/' + slug + '/' for category_id, paths in DEDICATED_PATHS.items() for slug in paths.values())
    urls += [BASE_URL + 'life/', BASE_URL + 'life/quiz/'] + [BASE_URL + pet_life.article_path(a) for a in pet_life.ARTICLES]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{u}</loc></url>' for u in urls) + '</urlset>'
    write_text(SITE / 'sitemap.xml', sitemap)
    enrich(SITE, ROOT / 'data', display_name)
    write_text(SITE / '404.html', '<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="robots" content="noindex,follow"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ページが見つかりません | ペット用品コスパ比較</title></head><body><main><h1>ページが見つかりません</h1><p>用品を選び直してください。</p><a href="'+BASE_URL+'">トップへ戻る</a></main></body></html>')
    copy_static_verification_files()
    print(f'Built {len(categories) + len(discovery_data)} category pages in {SITE}')


if __name__ == '__main__':
    main()
