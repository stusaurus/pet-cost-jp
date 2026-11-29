import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from common.litter_marketplace import PRODUCTS
from litter_marketplace_ui import select_pairs, render, inject, build_pairs
from unittest.mock import patch


class Client:
    def affiliate_link(self, row):
        return row["url"]


def fixture_pairs():
    pairs = []
    for product in PRODUCTS:
        r = {"name": product[1], "shop": "楽天QA", "price": 1190,
             "url": "https://hb.afl.rakuten.co.jp/hgc/fixture/?pc=https%3A%2F%2Fitem.rakuten.co.jp%2Ffixture%2Fproduct%2F", "postage_flag": 1}
        y = {"name": product[1], "seller": {"name": "Yahoo QA"}, "price": 960,
             "url": "https://ck.jp.ap.valuecommerce.com/servlet/referral?sid=1&pid=2&vc_url=https%3A%2F%2Fstore.shopping.yahoo.co.jp%2Ffixture%2Fproduct.html"}
        pairs.append((product, [r], [y]))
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
