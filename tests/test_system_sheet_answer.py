"""The system toilet answer stays inside each toilet series."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import build_site


def offer(key, group, price, quantity, postage):
    return {'name': f'システムトイレ シート {key}', 'price': price, 'quantity': quantity, 'group': group,
            'unit_price': price / quantity, 'postage_flag': postage, 'product_id': key,
            'metric': 'per_sheet', 'url': f'https://hb.afl.rakuten.co.jp/{key}'}


class SystemSheetAnswerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.category = next(c for c in build_site.load_categories() if c['id'] == 'system-toilet-sheets')

    def test_each_series_is_answered_from_its_own_included_offers(self):
        html = build_site.system_sheet_answer(self.category, [
            offer('excluded', 'deotoilet', 1000, 20, 1), offer('deo', 'deotoilet', 2000, 20, 0),
            offer('nyan', 'nyantomo', 700, 4, 1), offer('common', 'universal', 4800, 120, 0)])
        self.assertIn('デオトイレ系は1枚¥100', html)
        self.assertNotIn('data-item-id="excluded"', html)
        self.assertIn('data-system-answer="nyantomo"', html)
        self.assertNotIn('data-item-id="nyan"', html)
        self.assertNotIn('data-system-answer="iris"', html)
        self.assertIn('約120週間分', html)
        self.assertIn('PR', html)
        self.assertEqual(html.count('rel="nofollow sponsored noopener"'), 2)

    def test_hidden_without_a_confirmed_offer_and_elsewhere(self):
        self.assertEqual(build_site.system_sheet_answer(self.category, [offer('x', 'deotoilet', 1000, 20, 1)]), '')
        litter = next(c for c in build_site.load_categories() if c['id'] == 'cat-litter')
        self.assertEqual(build_site.system_sheet_answer(litter, [offer('x', 'paper', 1000, 20, 0)]), '')


if __name__ == '__main__':
    unittest.main()
