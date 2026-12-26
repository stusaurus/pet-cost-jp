"""The litter answer compares like materials and only postage-included offers."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import build_site


def offer(key, group, price, quantity, postage):
    return {'name': f'猫砂 {key}', 'price': price, 'quantity': quantity, 'group': group,
            'unit_price': price / quantity, 'postage_flag': postage, 'product_id': key,
            'metric': 'per_liter', 'url': f'https://hb.afl.rakuten.co.jp/{key}'}


class CatLitterAnswerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.category = next(c for c in build_site.load_categories() if c['id'] == 'cat-litter')

    def test_only_postage_included_offers_answer(self):
        html = build_site.cat_litter_answer(self.category, [
            offer('excluded', 'paper', 1000, 60, 1), offer('unknown', 'paper', 1000, 60, None),
            offer('included', 'paper', 4200, 60, 0), offer('small', 'wood', 900, 6, 0)])
        self.assertIn('紙で1L¥70', html)
        self.assertIn('data-item-id="included"', html)
        self.assertNotIn('data-item-id="excluded"', html)
        self.assertNotIn('data-item-id="unknown"', html)
        self.assertIn('約6か月分', html)
        self.assertNotIn('約0か月分', html)
        self.assertIn('categories/cat-litter/okara/', html)
        self.assertEqual(html.count('rel="nofollow sponsored noopener"'), 2)

    def test_hidden_without_a_confirmed_offer_and_elsewhere(self):
        self.assertEqual(build_site.cat_litter_answer(self.category, [offer('x', 'paper', 1000, 60, 1)]), '')
        sheets = next(c for c in build_site.load_categories() if c['id'] == 'pet-sheets')
        self.assertEqual(build_site.cat_litter_answer(sheets, [offer('x', 'paper', 1000, 60, 0)]), '')


if __name__ == '__main__':
    unittest.main()
