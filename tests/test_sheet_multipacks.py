import json
import sys
import unittest
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from common.sheet_marketplace import PRODUCTS, multipack_count, inspect_multipacks

CATEGORY = next(c for c in json.loads((ROOT / "config/categories.json").read_text()) if c["id"] == "pet-sheets")

def row(name, price=4000):
    return {"name": name, "price": price, "url": "https://hb.afl.rakuten.co.jp/hgc/test/?pc="+quote("https://item.rakuten.co.jp/test/123/",safe="")}

class MultipackTests(unittest.TestCase):
    def test_count_and_identity(self):
        p = PRODUCTS[0]
        title = "デオシート しっかり超吸収 無香消臭 レギュラー 112枚×4袋"
        self.assertEqual(multipack_count(row(title),p,CATEGORY),4)
        for bad in (title.replace("112枚","110枚"), title.replace("レギュラー","ワイド"),
                    title+" 選べる", title+" 香り付き", title+" 112枚×2袋",
                    title+" "+PRODUCTS[1][0], title.replace("112枚×4袋","448枚"),
                    title.replace("112枚×4袋","112枚 4袋"), title+" おまけ"):
            self.assertIsNone(multipack_count(row(bad),p,CATEGORY),bad)

    def test_probe_requires_same_jan_and_pack_count(self):
        p = PRODUCTS[0]
        title = "デオシート しっかり超吸収 無香消臭 レギュラー 112枚×4袋"
        good = dict(row(title),janCode=p[0],condition="new",inStock=True,code="shop_good")
        class Client:
            def affiliate_link(self,hit):
                return hit["url"]
            def search(self,query,results):
                return [good,dict(good,code="shop_wrong",janCode=PRODUCTS[1][0]),
                        dict(good,code="shop_out",inStock=False),
                        dict(good,code="shop_other_pack",name=title.replace("4袋","2袋"))]
        def fetch(query,pages):
            return [row(title+" "+p[0]),row(title.replace("4袋","6袋"))]
        report = inspect_multipacks(Client(),CATEGORY,fetch)[p[0]]
        self.assertTrue(report["4"]["matched"])
        self.assertEqual(report["4"]["total_sheets"],448)
        self.assertEqual(report["4"]["rakuten_verified"],1)
        self.assertEqual(report["4"]["yahoo_verified"],1)
        self.assertFalse(report["4"]["checkout_total_verified"])
        self.assertFalse(report["2"]["matched"])
        self.assertNotIn("6",report)

if __name__ == "__main__":
    unittest.main()
