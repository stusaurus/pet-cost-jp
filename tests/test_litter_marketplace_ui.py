import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from common.litter_marketplace import PRODUCTS, PUBLIC_CANDIDATES
from litter_marketplace_ui import select_pairs, render, inject, build_pairs
from unittest.mock import patch


class Client:
    def affiliate_link(self, row):
        return row["url"]


def fixture_pairs(include_packs=False, include_candidates=False):
    pairs = []
    for product in PRODUCTS + (PUBLIC_CANDIDATES if include_candidates else ()):
        r = {"name": product[1], "shop": "楽天QA", "price": 1190,
             "url": "https://hb.afl.rakuten.co.jp/hgc/fixture/?pc=https%3A%2F%2Fitem.rakuten.co.jp%2Ffixture%2Fproduct%2F", "postage_flag": 1}
        if product[3] != "okara":
            r["image"] = f"https://thumbnail.image.rakuten.co.jp/@0_mall/fixture/{product[0]}.png"
        y = {"name": product[1], "seller": {"name": "Yahoo QA"}, "price": 960,
             "url": "https://ck.jp.ap.valuecommerce.com/servlet/referral?sid=1&pid=2&vc_url=https%3A%2F%2Fstore.shopping.yahoo.co.jp%2Ffixture%2Fproduct.html"}
        pairs.append((product, [r], [y]))
        n = {PRODUCTS[2][0]:6, PRODUCTS[3][0]:2, PRODUCTS[4][0]:4}.get(product[0])
        if include_packs and n:
            pairs.append((product+(n,), [{**r, "price":1190*n}], [{**y, "price":960*n}]))
    return select_pairs(pairs, Client())


class LitterUITests(unittest.TestCase):
    def test_pairs_and_materials(self):
        pairs = fixture_pairs()
        self.assertEqual(len(pairs), 5)
        self.assertEqual(render(pairs, "QA").count("data-litter-marketplace-jan="), 5)
        self.assertEqual(render(pairs, "QA", "paper").count("data-litter-marketplace-jan="), 2)
        self.assertEqual(render(pairs, "QA", "system"), "")
        self.assertEqual(render(pairs, "QA", "mineral").count('data-category-id="cat-litter"'), 2)
        section = render(pairs, "QA", "paper")
        for value in ("12.5L", "95.2円", "76.8円", "230円低い", "送料差は未反映", 'data-metric="per_liter"'):
            self.assertIn(value, section)
        self.assertNotIn("購入総額の最安", section)

    def test_inject_and_fallback(self):
        page = '<head></head><nav aria-label="このページでできること" class="results-bridge"></nav><details class="usage-panel" data-usage-panel hidden></details><div class="condition-start" data-condition-start></div><div data-comparison-results hidden></div>'
        result = inject(page, render(fixture_pairs(), "QA"))
        self.assertIn('href="#litter-marketplace"', result)
        self.assertIn('id="litter-marketplace-usage" data-usage-panel open', result)
        self.assertLess(result.index('id="litter-marketplace"'), result.index('data-comparison-results hidden'))
        self.assertEqual(inject(page, ""), page)
        with patch("litter_marketplace_ui.YahooShopping", side_effect=RuntimeError("secret")):
            self.assertEqual(build_pairs({}), [])

    def test_missing_valid_offer(self):
        product = PRODUCTS[0]
        self.assertEqual(select_pairs([(product, [], [])], Client()), [])


    def test_multipacks_distinct_spec_and_total_volume(self):
        pairs = fixture_pairs(include_packs=True)
        self.assertEqual(len(pairs), 8)
        section = render(pairs, "QA")
        self.assertEqual(section.count("data-litter-marketplace-jan="), 8)
        self.assertIn('data-litter-mall-key="4905009778515-6pack"', section)
        self.assertIn('data-litter-mall-packs="6" data-litter-mall-liters="42"', section)
        self.assertIn('7L×6袋（木系・計42L）', section)
        self.assertEqual(section.count('data-item-id="4905009778515-6pack"'), 2)
        self.assertIn('12.5L×4袋（紙系・計50L）', section)
        self.assertEqual(render(pairs,"QA","paper").count("data-litter-marketplace-jan="),3)

    def test_multipack_api_failure_keeps_single_bag_pairs(self):
        p = PRODUCTS[0]
        r = {"name":p[1],"shop":"楽天QA","price":1190,"url":"https://example.invalid/r"}
        y = {"name":p[1],"seller":{"name":"Yahoo QA"},"price":960,"url":"https://example.invalid/y"}
        with patch("litter_marketplace_ui.YahooShopping",return_value=Client()), \
             patch("litter_marketplace_ui.collect_exact",side_effect=[[(p,[r],[y])], []]), \
             patch("litter_marketplace_ui.collect_multipacks",side_effect=RuntimeError("secret")):
            self.assertEqual(len(build_pairs({})),1)


    def test_new_public_candidates_are_exactly_three_paper_specs(self):
        self.assertEqual({p[0] for p in PUBLIC_CANDIDATES}, {"4967576469753","4967576469760","4967576469777"})
        pairs = fixture_pairs(include_packs=True,include_candidates=True)
        self.assertEqual(len(pairs),11)
        paper = render(pairs,"QA","paper")
        self.assertEqual(paper.count("data-litter-marketplace-jan="),6)
        for p in PUBLIC_CANDIDATES:
            self.assertIn('data-litter-mall-key="'+p[0]+'"',paper)
            self.assertIn(f'{p[2]:g}L（紙系・1袋）',paper)

    def test_candidate_failure_preserves_previous_pairs(self):
        p = PRODUCTS[0]
        r = {"name":p[1],"shop":"楽天QA","price":1190,"url":"https://example.invalid/r"}
        y = {"name":p[1],"seller":{"name":"Yahoo QA"},"price":960,"url":"https://example.invalid/y"}
        with patch("litter_marketplace_ui.YahooShopping",return_value=Client()), \
             patch("litter_marketplace_ui.collect_exact",side_effect=[[(p,[r],[y])],RuntimeError("secret")]), \
             patch("litter_marketplace_ui.collect_multipacks",return_value=[]):
            self.assertEqual(len(build_pairs({})),1)

    def test_product_header_image_and_total_volume(self):
        pairs = fixture_pairs(include_packs=True, include_candidates=True)
        page = render(pairs, "QA")
        self.assertIn('aria-label="1セットの総容量 42L">42', page)
        self.assertIn('aria-label="1セットの総容量 12.5L">12.5', page)
        self.assertIn("木系 / まとめ買い・6袋", page)
        self.assertIn('loading="lazy" decoding="async"', page)
        self.assertIn('src="https://thumbnail.image.rakuten.co.jp/@0_mall/fixture/4905009778515.png"', page)
        self.assertNotIn('data-litter-product-image', render(pairs, "QA", "okara"))
        self.assertEqual(page.count('data-litter-product-image'), 10)
        self.assertEqual(page.count('data-affiliate-link'), 22)

    def test_discovery_index_exact_spec_links(self):
        import re
        pairs = fixture_pairs(include_packs=True, include_candidates=True)
        for group in (None, "paper", "okara", "wood", "mineral"):
            page = render(pairs, "QA", group)
            ids = re.findall(r'id="(litter-spec-[^"]+)"', page)
            targets = re.findall(r'href="#(litter-spec-[^"]+)"', page)
            self.assertCountEqual(targets, ids)
            self.assertEqual(len(set(ids)), len(ids))
            self.assertEqual(page.count('data-litter-jump-group='), len(ids))
            self.assertEqual(page.count('data-litter-marketplace-jan='), len(ids))
        self.assertIn('href="#litter-spec-4905009778515-6pack"', render(pairs, "QA", "wood"))
        self.assertIn("木系・7L×6袋・計42L", render(pairs, "QA", "wood"))

    def test_discovery_material_disclosures(self):
        pairs = fixture_pairs(include_packs=True, include_candidates=True)
        page = render(pairs, "QA")
        self.assertEqual(page.count('data-litter-index-group='), 4)
        self.assertIn('data-litter-index-group="paper"><summary><strong>紙系</strong><span>6規格', page)
        self.assertIn('data-litter-index-group="wood"><summary><strong>木系</strong><span>2規格', page)
        self.assertNotIn('data-litter-index-group="paper" open', page)
        wood = render(pairs, "QA", "wood")
        self.assertEqual(wood.count('data-litter-index-group='), 1)
        self.assertIn('data-litter-index-group="wood" open', wood)
