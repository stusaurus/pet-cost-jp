import json
import sys
import unittest
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from common.sheet_marketplace import PRODUCTS, multipack_count, inspect_multipacks, reviewed_multipack_count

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
        def fetch(query,pages,shop_code=""):
            return [row(title+" "+p[0]),row(title.replace("4袋","6袋"))]
        report = inspect_multipacks(Client(),CATEGORY,fetch)[p[0]]
        self.assertTrue(report["4"]["matched"])
        self.assertEqual(report["4"]["total_sheets"],448)
        self.assertEqual(report["4"]["rakuten_verified"],1)
        self.assertEqual(report["4"]["yahoo_verified"],1)
        self.assertFalse(report["4"]["checkout_total_verified"])
        self.assertFalse(report["2"]["matched"])
        self.assertNotIn("6",report)

    def test_reviewed_retailer_titles(self):
        examples = [
            (PRODUCTS[0], "デオシート しっかり吸収 無香消臭タイプ レギュラー 112枚 ×4個入【まとめ買い】", "/petgo/4520699669433",4),
            (PRODUCTS[1], "【2個】 デオシート ワイド 無香消臭 108枚 (54枚×2) しっかり超吸収無香消臭タイプ 2袋 4520699672143 まとめ買い", "/manosyoten/10000466",2),
            (PRODUCTS[2], "デオシート しっかり超吸収 無香消臭タイプ スーパーワイド(23枚入*4袋セット)【デオシート】", "/rakuten24/19149",4),
        ]
        for p,title,path,n in examples:
            self.assertEqual(reviewed_multipack_count(row(title),p,CATEGORY,path),n,title)
            self.assertIsNone(reviewed_multipack_count(row(title),p,CATEGORY,"/unknown/123"))
            self.assertIsNone(reviewed_multipack_count(row(title+" 選べる"),p,CATEGORY,path))
            self.assertIsNone(reviewed_multipack_count(row(title+" 旧パッケージ"),p,CATEGORY,path))
            wrong_jan = next(x[0] for x in PRODUCTS if x[0] != p[0])
            self.assertIsNone(reviewed_multipack_count(row(title+" "+wrong_jan),p,CATEGORY,path))
        p,title,path,n = examples[0]
        self.assertIsNone(reviewed_multipack_count(row(title.replace("4個","2個")),p,CATEGORY,path))
        self.assertIsNone(reviewed_multipack_count(row(title+" 448枚 3袋"),p,CATEGORY,path))
        p,title,path,n = examples[1]
        self.assertIsNone(reviewed_multipack_count(row(title.replace("108枚","100枚")),p,CATEGORY,path))

    def test_reviewed_path_targeted_probe_requires_live_offer(self):
        p = PRODUCTS[0]
        title = "デオシート しっかり吸収 無香消臭タイプ レギュラー 112枚 ×4個入【まとめ買い】"
        good = dict(row(title), url="https://hb.afl.rakuten.co.jp/hgc/test/?pc="+quote("https://item.rakuten.co.jp/petgo/4520699669433/",safe=""))
        calls = []
        class Client:
            def affiliate_link(self,hit):
                return hit["url"]
            def search(self,query,results):
                return [dict(row("デオシート しっかり超吸収 無香消臭 レギュラー 112枚×4袋"),janCode=p[0],condition="new",inStock=True,code="shop_good")]
        def fetch(query,pages,shop_code=""):
            calls.append((query,shop_code))
            return [good] if shop_code=="petgo" else []
        report = inspect_multipacks(Client(),CATEGORY,fetch)[p[0]]
        self.assertTrue(report["4"]["matched"])
        self.assertEqual(report["4"]["rakuten_verified"],1)
        self.assertTrue(any(shop=="petgo" for _,shop in calls))

if __name__ == "__main__":
    unittest.main()
