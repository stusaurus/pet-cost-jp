import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from common.system_sheet_marketplace import PRODUCTS
from system_sheet_marketplace_ui import select_pairs,render,inject,build_pairs

class Client:
    def affiliate_link(self,row):
        return row.get("url")

def fixture_rows():
    prices = [(1178,948),(1933,1708),(1933,1708),(1345,1243),(1345,1300)]
    from urllib.parse import urlencode
    for p,(rp,yp) in zip(PRODUCTS,prices):
        jan,group,count,multi,_,_=p
        name=f"{group} {count}枚"
        r={"name":name,"shop":"楽天QA","price":rp,"postage_flag":1,
           "url":"https://hb.afl.rakuten.co.jp/hgc/fixture/?"+urlencode({"pc":f"https://item.rakuten.co.jp/fixture/{jan}/"})}
        if not multi:
            r["image"] = f"https://thumbnail.image.rakuten.co.jp/@0_mall/fixture/{jan}.png"
        y={"name":name,"seller":{"name":"Yahoo QA"},"price":yp,
           "url":"https://ck.jp.ap.valuecommerce.com/servlet/referral?"+urlencode({"sid":"1","pid":"2","vc_url":f"https://store.shopping.yahoo.co.jp/fixture/{jan}.html"}),
           "shipping":{"code":2},"description":"離島別途送料"}
        yield p,[r],[y]

class SystemSheetUITests(unittest.TestCase):
    def test_render(self):
        pairs=select_pairs(list(fixture_rows()),Client())
        section=render(pairs,"QA")
        self.assertEqual(len(pairs),5)
        self.assertEqual(section.count('data-system-sheet-jan='),5)
        self.assertEqual(section.count('data-system-sheet-variant="multi"'),2)
        self.assertEqual(section.count('data-category-id="system-toilet-sheets"'),10)
        self.assertNotIn('data-category-id="pet-sheets"',section)
        self.assertEqual(section.count('data-system-sheet-series='),2)
        for v in ("標準 10枚","標準 20枚","複数ねこ用 16枚","標準 12枚","複数ねこ用 8枚",
                  "94.8円","85.4円","230円低い","送料差は未反映","購入総額：送料未確定"):
            self.assertIn(v,section)
        for p,_,_ in fixture_rows():
            self.assertIn(f'data-system-sheet-jan="{p[0]}"',section)
            self.assertEqual(section.count(f'data-item-id="{p[0]}"'),2)

    def test_missing_offer_and_api_failure(self):
        p,r,y=next(fixture_rows())
        self.assertEqual(select_pairs([(p,r,[])],Client()),[])
        self.assertEqual(select_pairs([(p,[],y)],Client()),[])
        with patch("system_sheet_marketplace_ui.YahooShopping",side_effect=RuntimeError("secret")):
            self.assertEqual(build_pairs({}),[])
        page='<head></head><nav aria-label="このページでできること" class="results-bridge"></nav><div class="condition-start" data-condition-start></div>'
        self.assertEqual(inject(page,""),page)
        self.assertIn('href="#system-sheet-marketplace"',inject(page,render(select_pairs([(p,r,y)],Client()),"QA")))

    def test_product_images_and_compatibility_hierarchy(self):
        section = render(select_pairs(list(fixture_rows()), Client()), "QA")
        self.assertEqual(section.count("data-system-product-image"), 3)
        self.assertEqual(section.count('class="system-series-heading"'), 2)
        self.assertIn("デオトイレ用 / 標準", section)
        self.assertIn("ニャンとも清潔トイレ用 / 複数ねこ用", section)
        self.assertIn('aria-label="1セットの総枚数 16枚">16', section)
        self.assertIn('loading="lazy" decoding="async"', section)
        self.assertIn('src="https://thumbnail.image.rakuten.co.jp/@0_mall/fixture/4520699613443.png"', section)
        p, r, y = next(fixture_rows())
        r[0]["image"] = "https://example.invalid/product.png"
        fallback = render(select_pairs([(p, r, y)], Client()), "QA")
        self.assertNotIn("data-system-product-image", fallback)
        self.assertEqual(fallback.count("data-affiliate-link"), 2)
