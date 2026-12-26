"""The answer block recommends only offers whose postage is included."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import build_site


def offer(key, group, price, quantity, postage):
    return {'name': f'シーツ {key}', 'price': price, 'quantity': quantity, 'group': group,
            'unit_price': price / quantity, 'postage_flag': postage, 'product_id': key,
            'metric': 'per_sheet', 'url': f'https://hb.afl.rakuten.co.jp/{key}'}


class PetSheetAnswerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.category = next(c for c in build_site.load_categories() if c['id'] == 'pet-sheets')

    def test_cheaper_unit_price_without_postage_is_not_the_answer(self):
        html = build_site.pet_sheet_answer(self.category, [
            offer('excluded', 'regular', 3280, 800, 1),
            offer('unknown', 'regular', 3000, 800, None),
            offer('included', 'regular', 3600, 800, 0),
            offer('wide', 'wide', 4000, 400, 0)])
        self.assertIn('レギュラーで1枚¥4.50から', html)
        self.assertIn('data-item-id="included"', html)
        self.assertNotIn('data-item-id="excluded"', html)
        self.assertNotIn('data-item-id="unknown"', html)
        self.assertIn('約160日分', html)
        self.assertIn('categories/pet-sheets/super-wide/', html)
        self.assertIn('PR', html)
        self.assertEqual(html.count('rel="nofollow sponsored noopener"'), 2)

    def test_no_confirmed_offer_shows_no_answer(self):
        self.assertEqual(build_site.pet_sheet_answer(
            self.category, [offer('excluded', 'regular', 3280, 800, 1)]), '')

    def test_other_categories_are_unchanged(self):
        other = next(c for c in build_site.load_categories() if c['id'] == 'cat-litter')
        self.assertEqual(build_site.pet_sheet_answer(other, [offer('x', 'regular', 1, 1, 0)]), '')


if __name__ == '__main__':
    unittest.main()
