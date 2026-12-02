import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from sheet_marketplace_ui import select_pairs, render, inject, build_pairs
from common.sheet_marketplace import PRODUCTS, PUBLIC_MULTIPACKS


class Client:
    def affiliate_link(self, row):
        return row.get("url")


class MarketplaceUITests(unittest.TestCase):
    def setUp(self):
        self.r = {"name": "同じ商品", "shop": "楽天店舗", "price": 1982,
                  "url": "https://hb.afl.rakuten.co.jp/hgc/test/", "postage_flag": 1}
        self.y = {"name": "同じ商品", "seller": {"name": "Yahoo店舗"}, "price": 1936,
                  "url": "https://ck.jp.ap.valuecommerce.com/servlet/referral?sid=1&pid=2", "shipping": {"code": 2},
                  "description": "沖縄別途送料"}
        self.product = PRODUCTS[3]

    def test_price_and_shipping(self):
        pairs = select_pairs([(self.product, [self.r], [self.y])], Client())
        section = render(pairs, "2026-11-27 JST")
        for expected in ("1,982円", "1,936円", "46円低い", "55.1円", "53.8円", 'data-merchant="rakuten"',
                         'data-merchant="yahoo"', "送料未確定", "Webサービス by Yahoo! JAPAN"):
            self.assertIn(expected, section)
        self.assertNotIn("送料無料表示（地域条件は要確認）", section)
        self.assertEqual(render(pairs, "now", "wide"), "")
        page = '<head></head><nav aria-label="このページでできること" class="results-bridge"></nav><div class="condition-start" data-condition-start></div><div data-comparison-results hidden><section id="product-ranking"></section></div>'
        injected = inject(page, section)
        self.assertLess(injected.index('id="sheet-marketplace"'), injected.index('data-comparison-results hidden'))
        self.assertIn('href="#sheet-marketplace"', injected)
        self.assertLess(injected.index('id="sheet-marketplace-style"'), injected.index('</head>'))
        self.assertEqual(inject(page, ""), page)

    def test_free_shipping_only_if_no_conditions(self):
        r = dict(self.r, postage_flag=0)
        y = dict(self.y, description="")
        section = render(select_pairs([(self.product, [r], [y])], Client()), "now")
        self.assertEqual(section.count("送料無料表示（地域条件は要確認）"), 2)

    def test_missing_mall_and_failure_preserve_ranking(self):
        self.assertEqual(select_pairs([(self.product, [self.r], [])], Client()), [])
        self.assertEqual(select_pairs([(self.product, [self.r], [dict(self.y, url=None)])], Client()), [])
        with patch("sheet_marketplace_ui.YahooShopping", side_effect=RuntimeError("secret")):
            self.assertEqual(build_pairs({}), [])

    def test_escape_external_strings(self):
        r = dict(self.r, shop='<script>alert(1)</script>')
        section = render(select_pairs([(self.product, [r], [self.y])], Client()), "now")
        self.assertNotIn("<script>", section)
        self.assertIn("&lt;script&gt;", section)


    def test_multipack_quantity_and_distinct_id(self):
        product = PRODUCTS[1]
        self.assertEqual(PUBLIC_MULTIPACKS,{(PRODUCTS[0][0],4),(product[0],2),(product[0],4),(PRODUCTS[2][0],4)})
        selected = select_pairs([(product,[self.r],[self.y]),
                                 (product+(4,),[dict(self.r,price=10731)],[dict(self.y,price=7198)])],Client())
        self.assertEqual(len(selected),2)
        section = render(selected,"QA","wide")
        self.assertIn('54枚×4パック（計216枚）',section)
        self.assertIn('data-sheet-mall-key="4520699672143-4pack"',section)
        self.assertIn('data-sheet-mall-packs="4" data-sheet-mall-count="216"',section)
        self.assertIn('3,533円低い',section)
        self.assertIn('49.7円',section)
        self.assertIn('33.3円',section)
        self.assertEqual(section.count('data-item-id="4520699672143-4pack"'),2)
        self.assertEqual(render(selected,"QA","regular"),"")

    def test_multipack_failure_keeps_single_pack(self):
        with patch("sheet_marketplace_ui.YahooShopping",return_value=Client()), \
             patch("sheet_marketplace_ui.collect_exact",return_value=[(self.product,[self.r],[self.y])]), \
             patch("sheet_marketplace_ui.collect_multipacks",side_effect=RuntimeError("secret")):
            self.assertEqual(len(build_pairs({})),1)

    def test_public_multipacks_only_allow_approved_size(self):
        p = PRODUCTS[1]
        with patch("sheet_marketplace_ui.YahooShopping",return_value=Client()), \
             patch("sheet_marketplace_ui.collect_exact",return_value=[]), \
             patch("sheet_marketplace_ui.collect_multipacks",return_value=[
                 (p,4,[self.r],[self.y]),(p,2,[self.r],[self.y]),(PRODUCTS[0],4,[self.r],[self.y]),
                 (PRODUCTS[2],4,[self.r],[self.y]),(PRODUCTS[0],2,[self.r],[self.y]),
                 (PRODUCTS[3],4,[self.r],[self.y]),(p,6,[self.r],[])]):
            pairs = build_pairs({})
            self.assertEqual([product for product,_ in pairs],[p+(4,),p+(2,),PRODUCTS[0]+(4,),PRODUCTS[2]+(4,)])


    def test_all_four_multipacks_render_exact_quantities(self):
        rows = [(PRODUCTS[0],4,7647,7198),(PRODUCTS[1],2,4980,4980),
                (PRODUCTS[1],4,10731,7198),(PRODUCTS[2],4,7414,7271)]
        selected = select_pairs([(p+(n,),[dict(self.r,price=r)],[dict(self.y,price=y)])
                                 for p,n,r,y in rows],Client())
        self.assertEqual(len(selected),4)
        for p,n,r,y in rows:
            section = render([(spec,offers) for spec,offers in selected if spec==p+(n,)],"QA",p[1])
            self.assertIn(f'{p[2]}枚×{n}パック（計{p[2]*n}枚）',section)
            self.assertIn(f'data-sheet-mall-key="{p[0]}-{n}pack"',section)
            self.assertIn(f'{r/(p[2]*n):.1f}円',section)
            self.assertIn(f'{y/(p[2]*n):.1f}円',section)
            self.assertEqual(section.count(f'data-item-id="{p[0]}-{n}pack"'),2)


    def test_spec_navigation_only_links_available_cards_in_selected_size(self):
        p, q = PRODUCTS[0], PRODUCTS[1]
        pairs = select_pairs([(p,[self.r],[self.y]),(p+(4,),[self.r],[self.y]),
                              (q,[self.r],[self.y]),(q+(2,),[self.r],[])],Client())
        section = render(pairs,"QA","regular")
        for key in (p[0],p[0]+"-4pack"):
            self.assertEqual(section.count(f'id="sheet-spec-{key}"'),1)
            self.assertEqual(section.count(f'href="#sheet-spec-{key}"'),1)
        self.assertNotIn(f"sheet-spec-{q[0]}",section)
        self.assertIn("デオシート しっかり超吸収 無香消臭 レギュラー 112枚×4パック（計448枚）",section)
        self.assertEqual(render([],"QA"),"")

    def test_selected_listing_image_and_quantity_hierarchy(self):
        p = PRODUCTS[0]
        url = "https://thumbnail.image.rakuten.co.jp/@0_mall/fixture/product.jpg?_ex=128x128"
        higher = dict(self.r, price=3000, image="https://thumbnail.image.rakuten.co.jp/wrong.jpg")
        pairs = select_pairs([(p+(4,), [higher, dict(self.r, image=url)], [self.y])], Client())
        section = render(pairs, "QA", "regular")
        self.assertIn(f'src="{url}"', section)
        self.assertNotIn("wrong.jpg", section)
        self.assertIn('loading="lazy" decoding="async"', section)
        self.assertIn("楽天掲載画像", section)
        self.assertIn("まとめ買い・4パック", section)
        self.assertIn('aria-label="1セットの総枚数 448枚">448', section)
        for bad in ("javascript:alert(1)", "https://thumbnail.image.rakuten.co.jp.evil.test/a.jpg",
                    "https://evil.test/a.jpg", "https://evil.test@thumbnail.image.rakuten.co.jp/a.jpg", "", None):
            section = render(select_pairs([(p, [dict(self.r, image=bad)], [self.y])], Client()), "QA")
            self.assertNotIn('data-sheet-product-image src=', section)
            self.assertIn('aria-label="1セットの総枚数 112枚">112', section)
            self.assertEqual(section.count('data-affiliate-link'), 2)
