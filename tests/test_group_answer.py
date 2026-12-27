"""Size and material pages answer with their own postage-included offers."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import build_site


def offer(key, group, price, quantity, postage, metric):
    return {'name': f'商品 {key}', 'price': price, 'quantity': quantity, 'group': group,
            'unit_price': price / quantity, 'postage_flag': postage, 'product_id': key,
            'metric': metric, 'url': f'https://hb.afl.rakuten.co.jp/{key}'}


class GroupAnswerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.categories = {c['id']: c for c in build_site.load_categories()}

    def test_unit_price_and_total_are_separate_choices(self):
        html = build_site.group_answer(self.categories['pet-sheets'], [
            offer('excluded', 'wide', 100, 400, 1, 'per_sheet'), offer('other', 'regular', 100, 400, 0, 'per_sheet'),
            offer('bulk', 'wide', 4000, 400, 0, 'per_sheet'), offer('small', 'wide', 1500, 100, 0, 'per_sheet')], 'wide')
        self.assertEqual(html.count('rel="nofollow sponsored noopener"'), 2)
        self.assertLess(html.index('data-item-id="bulk"'), html.index('data-item-id="small"'))
        self.assertNotIn('data-item-id="excluded"', html)
        self.assertNotIn('data-item-id="other"', html)
        self.assertIn('約80日分', html)
        self.assertIn('PR', html)

    def test_one_best_offer_is_shown_once(self):
        html = build_site.group_answer(self.categories['cat-litter'], [
            offer('only', 'paper', 700, 10, 0, 'per_liter')], 'paper')
        self.assertEqual(html.count('data-group-answer='), 1)
        self.assertIn('約30日分', html)
        self.assertIn('お使いのトイレに合うか', html)

    def test_hidden_without_offers_or_outside_dedicated_pages(self):
        sheets = self.categories['pet-sheets']
        item = offer('x', 'wide', 1000, 100, 0, 'per_sheet')
        self.assertEqual(build_site.group_answer(sheets, [item], None), '')
        self.assertEqual(build_site.group_answer(sheets, [item], 'regular'), '')
        self.assertEqual(build_site.group_answer(self.categories['system-toilet-sheets'], [item], 'wide'), '')


if __name__ == '__main__':
    unittest.main()
