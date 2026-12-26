import json
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import build_site


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.tags = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def with_attr(self, attr):
        return [attrs for _, attrs in self.tags if attr in attrs]


class RenderTests(unittest.TestCase):

    def test_home_starts_with_direct_purchase_comparison_and_optional_species_path(self):
        home = build_site.homepage(self.categories, {}, '2026-11-04 08:00 JST')
        self.assertIn('href="#categories">商品をすぐ比べる', home)
        self.assertIn('href="#pet-journey">犬・猫から選ぶ', home)
        self.assertLess(home.index('href="#categories">商品をすぐ比べる'),
                        home.index('id="pet-journey"'))
        self.assertIn('id="categories"', home)
        self.assertIn('使用量を入れれば', home)


    def test_home_stock_entry_links_directly_to_the_existing_calculator(self):
        home = build_site.homepage(self.categories, {}, '2026-11-21 00:00 JST')
        destination = build_site.BASE_URL + 'categories/pet-sheets/#comparison-conditions'
        links = [a for a in Page(home).with_attr('href') if a.get('href') == destination]
        self.assertEqual(len(links), 1)
        self.assertIn('data-monthly-sheet-entry', links[0])
        self.assertIn('手持ち在庫を引いて、30日分の購入セット数を計算する', home)
        self.assertIn('1日5枚なら30日で150枚', home)
        self.assertIn('買い足しは110枚', home)
        self.assertIn('送料別商品の送料は未加算', home)
        self.assertNotIn('href="' + build_site.BASE_URL + 'categories/pet-sheets/#monthly-sheet-guide-heading"', home)
        sheets = build_site.category_page(self.categories[0], [self.item], self.categories, '2026-11-21 00:00 JST')
        self.assertIn('id="comparison-conditions"', sheets)

    def test_privacy_page_discloses_analytics_storage_and_affiliate_relationships(self):
        privacy = build_site.privacy_page(self.categories)
        page = Page(privacy)
        self.assertEqual(len([a for tag, a in page.tags if tag == 'h1']), 1)
        self.assertIn('プライバシーポリシー', privacy)
        self.assertIn('Google アナリティクス 4', privacy)
        self.assertIn('Cookie', privacy)
        self.assertIn('ローカルストレージ', privacy)
        self.assertIn('手持ち在庫は計算中だけ保持し、端末には保存しません', privacy)
        self.assertIn('ページを開き直すかサイズを切り替えると0枚に戻ります', privacy)
        self.assertNotIn('使用量、手持ち在庫、保存した商品の識別子', privacy)
        self.assertIn('アフィリエイト広告', privacy)
        self.assertIn('氏名・住所の入力は必要ありません', privacy)
        self.assertIn('手持ち在庫の具体的な数値は、サイト独自のGA4イベントには含めません', privacy)
        self.assertIn('https://policies.google.com/technologies/partner-sites?hl=ja', privacy)
        self.assertIn('https://tools.google.com/dlpage/gaoptout?hl=ja', privacy)
        self.assertIn('公開され', privacy)
        self.assertIn('WebPage', privacy)
        canonicals = [a['href'] for tag, a in page.tags if tag == 'link' and a.get('rel') == 'canonical']
        self.assertEqual(canonicals, [build_site.BASE_URL + 'privacy/'])
        self.assertEqual(page.with_attr('data-category-id')[0]['data-category-id'], '')
        home = build_site.homepage(self.categories, {}, '2026-11-21 07:00 JST')
        sheets = self.render([self.item])
        for source in (home, sheets):
            self.assertIn('href="' + build_site.BASE_URL + 'privacy/"', source)

    def test_food_play_index_links_are_visible_but_do_not_precede_priority_comparisons(self):
        page=build_site.homepage(self.categories, {}, '2026-11-04 08:00 JST')
        links=Page(page).with_attr('href')
        for category_id in ('dog-food','cat-food','dog-toys','cat-toys'):
            url=build_site.BASE_URL+'categories/'+category_id+'/'
            self.assertTrue(any(a.get('href')==url for a in links),url)
        self.assertIn('aria-label="犬猫のごはん・遊びの用品"',page)
        self.assertLess(page.index('id="categories"'),page.index('class="home-extra-categories"'))
        self.assertIn('デオトイレ',page)
        self.assertIn('各ページで確認してください',page)
        self.assertIn('min-height:44px',build_site.CSS)

    def test_monthly_purchase_guides_are_category_specific(self):
        pages = [build_site.category_page(c, [dict(self.item, group=c.get('default_group', 'regular'))],
                                         self.categories, '2026-11-02 07:00 JST')
                 for c in self.categories]
        self.assertIn('ペットシーツは1か月に何枚必要？', pages[0])
        self.assertIn('30日で<b>150枚</b>', pages[0])
        self.assertIn('購入するときは商品ごとの総枚数で切り上げます', pages[0])
        self.assertIn('30日分の購入セット数・商品代金を計算する', pages[0])
        litter, system = pages[1:]
        self.assertIn('猫砂は1か月に何袋必要？', litter)
        self.assertIn('6L×3袋セット', litter)
        self.assertIn('30日分の購入セット数', litter)
        self.assertIn('「1セット」は1袋ではありません', litter)
        self.assertNotIn('<section class="section monthly-sheet-guide"', system)
        for page in (litter, system):
            self.assertNotIn('購入するときは商品ごとの総枚数で切り上げます', page)

    def test_sheet_stock_example_is_crawlable_and_seo_specific(self):
        guide = build_site.monthly_pet_sheet_guide()
        self.assertIn('id="sheet-stock-example"', guide)
        self.assertIn('買い足しが必要なのは110枚', guide)
        self.assertIn('100枚入りの商品なら2セット購入', guide)
        self.assertIn('30日後は90枚残る', guide)
        page = self.render([self.item])
        self.assertIn('<title>ペットシーツの30日必要枚数・買い足し計算｜楽天・Yahoo!価格比較 | ', page)
        self.assertIn('単袋・まとめ買いの価格も比較できます', page)
        self.assertIn('手持ち在庫から計算', page)
        self.assertIn('rel="canonical" href="' + build_site.BASE_URL + 'categories/pet-sheets/"', page)
        self.assertIn('href="#comparison-conditions"', guide)
        for category in self.categories[1:]:
            other_page = build_site.category_page(category, [], self.categories, '2026-11-20 JST')
            self.assertNotIn('id="sheet-stock-example"', other_page)
            self.assertNotIn('ペットシーツの30日必要枚数・買い足し計算', other_page)

    def test_sheet_overview_separates_all_sizes_and_keeps_shipping_unknown(self):
        category = build_site.load_categories()[0]
        regular = dict(name='レギュラー 100枚', price=1000, quantity=100.0,
                       unit_price=10.0, group='regular', postage_flag=1)
        wide = dict(name='ワイド 20枚', price=600, quantity=20.0,
                    unit_price=30.0, group='wide', postage_flag=0)
        text = build_site.sheet_size_overview(category, [regular, wide])
        cards = text.split('data-size-summary=')[1:]
        self.assertEqual(len(cards), 3)
        self.assertIn('レギュラー 100枚', cards[0])
        self.assertNotIn('ワイド 20枚', cards[0])
        self.assertIn('ワイド 20枚', cards[1])
        self.assertIn('送料別', cards[0])
        self.assertIn('送料込み', cards[1])
        self.assertIn('掲載候補がありません', cards[2])
        self.assertNotIn('data-size-overview="super_wide"', cards[2])
        self.assertEqual(build_site.sheet_size_overview(build_site.load_categories()[1], []), '')

    def setUp(self):
        self.categories = build_site.load_categories()
        self.category = self.categories[0]
        self.item = dict(name='ペットシーツ レギュラー 200枚', price=2000,
                         url='https://hb.afl.rakuten.co.jp/example', shop='テストショップ',
                         image='https://example.com/item.jpg', postage_flag=0,
                         product_id='abc123', metric='per_sheet', metric_label='1枚',
                         quantity=200.0, quantity_evidence='200枚', group='regular', unit_price=10.0)

    def render(self, items):
        return build_site.category_page(self.category, items, self.categories, '2026-09-30 07:00 JST')

    def test_cat_litter_switch_cost_input_only_appears_for_cat_litter(self):
        litter = next(c for c in self.categories if c['id'] == 'cat-litter')
        page = build_site.category_page(litter, [], self.categories, '2026-11-22 00:00 JST')
        parsed = Page(page)
        inputs = parsed.with_attr('data-litter-current-unit-price')
        self.assertEqual(len(inputs), 1)
        self.assertEqual(inputs[0]['min'], '1')
        self.assertEqual(inputs[0]['max'], '1000000')
        self.assertEqual(len(parsed.with_attr('data-litter-switch-result')), 1)
        self.assertIn('30日分の購入セット数・支払商品代金・余剰量', page)
        self.assertIn('同じ用途・対応方式', page)
        self.assertFalse(Page(self.render([])).with_attr('data-litter-current-unit-price'))

    def test_cat_litter_current_pack_purchase_fields_are_optional_and_isolated(self):
        litter = next(c for c in self.categories if c['id'] == 'cat-litter')
        html = build_site.category_page(litter, [], self.categories, '2026-11-23 00:00 JST')
        parsed = Page(html)
        self.assertEqual(len(parsed.with_attr('data-litter-current-pack-liters')), 1)
        self.assertEqual(len(parsed.with_attr('data-litter-current-pack-price')), 1)
        self.assertIn('30日分の購入セット数・支払商品代金・余剰量', html)
        self.assertIn('同じ用途・対応方式', html)
        self.assertFalse(Page(self.render([])).with_attr('data-litter-current-pack-price'))

    def test_first_visit_requires_own_condition_with_honest_noscript_example(self):
        wide = dict(self.item, product_id='wide', group='wide', unit_price=5.0, price=1000)
        page = Page(self.render([wide, self.item]))
        rows = page.with_attr('data-product-row')
        self.assertIn('hidden', rows[0])
        self.assertNotIn('hidden', rows[1])
        self.assertEqual(rows[1]['data-item-id'], 'abc123')
        buttons = page.with_attr('data-group-button')
        self.assertEqual([b['data-group'] for b in buttons if b['aria-pressed'] == 'true'], [])
        self.assertEqual([b['data-group'] for b in buttons], ['regular', 'wide'])
        featured = [x for x in page.with_attr('data-affiliate-link') if x.get('data-conversion-source') == 'featured_product'][0]
        self.assertEqual(featured['data-item-id'], 'abc123')
        self.assertEqual(featured['href'], self.item['url'])
        self.assertIn('hidden', page.with_attr('data-comparison-results')[0])
        self.assertIn('レギュラーの比較例', self.render([wide, self.item]))

    def test_crawlable_category_guidance_and_related_links_preserve_affiliate_links(self):
        text = self.render([self.item])
        self.assertIn("ペットシーツを選ぶときの確認ポイント", text)
        self.assertIn("実際に使うサイズを選んでから1枚単価を比較", text)
        self.assertIn(build_site.BASE_URL + "categories/cat-litter/", text)
        self.assertEqual(len(Page(text).with_attr('data-affiliate-link')), 5)

    def test_even_median_and_reasons_use_current_condition(self):
        rows = [dict(self.item, product_id=str(i), unit_price=u, price=u * 200) for i, u in enumerate([4, 6, 10, 20])]
        self.assertEqual(build_site.comparison_stats(rows), {'min': 4, 'median': 8})
        badges = dict(build_site.reason_badges(rows[0], rows, 8))
        self.assertEqual(badges['median'], '中央値より50%安い')
        self.assertIn('unit', badges)
        self.assertIn('total', badges)
        self.assertIn('bulk', badges)
        self.assertNotIn('median', dict(build_site.reason_badges(rows[2], rows, 8)))

    def test_shipping_unknown_is_not_claimed_as_lowest_payable_total(self):
        postage_extra = dict(self.item, product_id='shipping-extra', postage_flag=1,
                             price=300, quantity=100.0, unit_price=3.0)
        included = dict(self.item, product_id='shipping-included', postage_flag=0,
                        price=400, quantity=100.0, unit_price=4.0)
        html = self.render([postage_extra, included])
        self.assertIn('掲載単価最小（送料未加算）', html)
        self.assertIn('支払総額の最安順位ではありません', html)
        self.assertIn('送料別・金額は楽天で確認', html)
        self.assertNotIn('支払総額が最小', html)
        self.assertIn('商品価格が最小', html)
        self.assertEqual(
            build_site.comparison_stats([postage_extra, included])['min'], 3.0)
        self.assertIn('掲載単価最小（送料込み）', self.render([included]))

    def test_empty_condition_has_no_product_advertisement(self):
        page = Page(self.render([]))
        self.assertIn('hidden', page.with_attr('data-featured-box')[0])
        self.assertEqual(page.with_attr('data-product-row'), [])
        self.assertNotIn('hidden', page.with_attr('data-empty-result')[0])

    def test_comparison_and_purchase_links_keep_tracking_and_seo(self):
        source = self.render([self.item])
        page = Page(source)
        links = [attrs for tag, attrs in page.tags if tag == 'a' and attrs.get('href', '').startswith('https://hb.afl.')]
        self.assertEqual(len(links), 5)  # First answer, selected-size answer, TOP3, selected angle, list
        self.assertEqual({x['data-conversion-source'] for x in links}, {'sheet_answer', 'featured_product', 'top3_snapshot', 'comparison_angle_unit', 'comparison_card'})
        for link in links:
            self.assertEqual(link['data-item-name'], self.item['name'])
            self.assertEqual(link['target'], '_blank')
            self.assertTrue({'nofollow', 'sponsored', 'noopener'} <= set(link['rel'].split()))
        canonicals = [a['href'] for tag, a in page.tags if tag == 'link' and a.get('rel') == 'canonical']
        self.assertEqual(canonicals, [build_site.BASE_URL + 'categories/pet-sheets/'])
        self.assertIn('BreadcrumbList', source)
        self.assertIn('Supported by Rakuten Developers', source)
        self.assertIn('prefers-reduced-motion', source)
        self.assertIn('aria-live="polite"', source)

    def test_promotions_trim_only_display_and_titles_are_escaped(self):
        item = dict(self.item, name='【ポイント10倍】<img src=x onerror=alert(1)> ペットシーツ 200枚')
        source = self.render([item])
        page = Page(source)
        row = page.with_attr('data-product-row')[0]
        self.assertEqual(row['data-item-name'], item['name'])
        self.assertNotIn('ポイント10倍', row['data-display-name'])
        self.assertIn('<img src=x', row['data-display-name'])
        self.assertNotIn('<img src=x onerror=', source)
        self.assertEqual(build_site.display_name('【厚型】ペットシーツ 200枚'), '【厚型】ペットシーツ 200枚')
        self.assertEqual(json.loads(build_site.schema_script({'name': '</script>'}).split('>', 1)[1].rsplit('<', 1)[0])['name'], '</script>')

    def test_home_price_difference_and_category_entry_are_one_link(self):
        summaries = {'pet-sheets': {'total_count': 23, 'default_count': 8, 'min': 5.5, 'median': 8.0,
                                   'deal_percent': 31, 'best': self.item, 'default_label': 'レギュラー'}}
        source = build_site.homepage([self.category], summaries, '2026-09-30 07:00 JST')
        page = Page(source)
        entries = page.with_attr('data-editorial-category')
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]['href'], build_site.BASE_URL + 'categories/pet-sheets/')
        self.assertEqual(entries[0]['data-gap-percent'], '31')
        self.assertIn('data-spotlight-link', entries[0])
        self.assertIn('この条件 8件', source)
        self.assertIn('掲載単価の最小値と中央値の差', source)
        self.assertIn('WebSite', source)
        self.assertLess(source.index('いつもの用品をすぐ比べる'), source.index('今日の価格差も見る'))
        self.assertIn('data-pet-category="pet-sheets"', source)
        self.assertNotIn('商品名から', source)

    def test_google_verification_file_and_assets_are_copied(self):
        original_site = build_site.SITE
        try:
            with tempfile.TemporaryDirectory() as tmp:
                build_site.SITE = Path(tmp)
                build_site.copy_static_verification_files()
                for source in ROOT.glob('google*.html'):
                    self.assertEqual((Path(tmp) / source.name).read_bytes(), source.read_bytes())
                for asset in ('pet-cost-logo.svg', 'favicon.svg', 'site.webmanifest', 'comparison.css', 'pet-home-morning.webp'):
                    self.assertTrue((Path(tmp) / 'assets' / asset).exists())
        finally:
            build_site.SITE = original_site

    def test_lifestyle_art_is_decorative_not_a_product_or_compatibility_claim(self):
        source = self.render([self.item])
        page = Page(source)
        self.assertIn('pet-living-1', source)
        self.assertEqual(page.with_attr('data-condition-progress')[0]['class'], 'condition-progress')
        self.assertEqual(len(page.with_attr('data-angle-card')), 3)
        svg = [a for tag, a in page.tags if tag == 'svg']
        self.assertTrue(svg)
        self.assertTrue(all(a.get('aria-hidden') == 'true' for a in svg))
        self.assertIn('数量・比較の根拠を見る', source)
        self.assertIn('品質やペットとの相性を保証するものではありません', source)
        self.assertIn('過去価格ではありません', source)
        self.assertLess((ROOT / 'assets/pet-home-morning.webp').stat().st_size, 300000)

    def test_empty_default_keeps_three_buying_choices_for_later_selection(self):
        page = Page(self.render([]))
        self.assertEqual([a['data-angle-role'] for a in page.with_attr('data-angle-card')], ['unit', 'total', 'bulk'])
        self.assertIn('hidden', page.with_attr('data-comparison-results')[0])

    def test_editorial_assets_are_real_files_with_reserved_geometry(self):
        manifest = json.loads((ROOT / 'assets/illustrations/manifest.json').read_text())
        self.assertEqual(len(manifest['assets']), 18)
        self.assertLess(sum(a['bytes'] for a in manifest['assets']), 400000)
        for asset in manifest['assets']:
            path = ROOT / 'assets/illustrations' / asset['file']
            data = path.read_bytes()
            self.assertEqual(data[:4], b'RIFF')
            self.assertEqual(data[8:12], b'WEBP')
            self.assertEqual(len(data), asset['bytes'])
            self.assertGreater(len(data), 1000)
            self.assertLess(len(data), 40000)
            self.assertEqual(asset['width'] / asset['height'], 4 / 3)
        for category in self.categories:
            for group in ('', *category['groups']):
                image = Page(build_site.care_art(category['id'], group)).tags[0]
                self.assertEqual(image[0], 'img')
                attrs = image[1]
                self.assertEqual(attrs['alt'], '')
                self.assertEqual(attrs['aria-hidden'], 'true')
                self.assertIn('width', attrs)
                self.assertIn('height', attrs)
                self.assertTrue((ROOT / attrs['src'].removeprefix(build_site.BASE_URL)).is_file())

    def test_home_and_category_use_distinct_editorial_compositions(self):
        for category in self.categories:
            home = build_site.care_art(category['id'])
            header = build_site.care_art(category['id'], role='category')
            self.assertIn('/assets/living/', home)
            self.assertIn('/header-', header)
            self.assertNotEqual(home, header)
            self.assertNotIn('<svg', home + header)
            self.assertIn('<svg', build_site.icon(category['id']))


if __name__ == '__main__':
    unittest.main()
