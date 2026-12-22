import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from common.engine import choose_ranked

CATEGORY = {
    "id": "cat-litter", "parser": "volume_liter", "metric": "per_liter", "metric_label": "1L",
    "group_by": "litter_material", "include_any": ["猫砂"], "exclude_any": [],
    "backfill_groups": ["paper", "okara", "wood", "mineral"], "backfill_per_group": 3,
}


def row(name, price, i):
    return {"name": name, "price": price, "url": f"https://hb.afl.rakuten.co.jp/hgc/x/?pc=https%3A%2F%2Fitem.rakuten.co.jp%2Fs{i}%2Fi{i}%2F",
            "shop": f"s{i}", "review_count": 0, "review_average": 0}


def paper(n):
    return [row(f"猫砂 紙 7L 商品{i}", 300 + i, i) for i in range(n)]


def okara(n, start=100):
    return [row(f"猫砂 おから 7L 商品{start + i}", 700 + i, start + i) for i in range(n)]


class LitterBackfillTests(unittest.TestCase):
    def test_pricier_material_with_own_page_is_not_pushed_out(self):
        ranked = choose_ranked(paper(40) + okara(5), CATEGORY, limit=30)
        groups = [x["group"] for x in ranked]
        self.assertEqual(groups.count("paper"), 30)
        self.assertEqual(groups.count("okara"), 3)
        self.assertEqual([x["unit_price"] for x in ranked], sorted(x["unit_price"] for x in ranked))

    def test_no_backfill_when_material_already_listed(self):
        ranked = choose_ranked(paper(10) + okara(2), CATEGORY, limit=30)
        self.assertEqual(len(ranked), 12)

    def test_without_setting_ranking_is_unchanged(self):
        plain = {k: v for k, v in CATEGORY.items() if not k.startswith("backfill")}
        ranked = choose_ranked(paper(40) + okara(5), plain, limit=30)
        self.assertEqual({x["group"] for x in ranked}, {"paper"})
        self.assertEqual(len(ranked), 30)

    def test_material_with_no_offers_stays_absent(self):
        ranked = choose_ranked(paper(40), CATEGORY, limit=30)
        self.assertEqual(len(ranked), 30)


if __name__ == "__main__":
    unittest.main()
