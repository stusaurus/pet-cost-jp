import json
import sys
import unittest
from pathlib import Path
from urllib.parse import quote
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from common.system_sheet_marketplace import PRODUCTS, identity, inspect
CATEGORY=next(c for c in json.loads((ROOT/"config/categories.json").read_text(encoding="utf-8")) if c["id"]=="system-toilet-sheets")

def row(name,path="/hc999/4520699613443",price=1200):
    return {"name":name,"price":price,"url":"https://hb.afl.rakuten.co.jp/hgc/test/?pc="+quote("https://item.rakuten.co.jp"+path+"/",safe="")}

class SystemSheetTests(unittest.TestCase):
    def test_exact_identity(self):
        names=["デオトイレ 消臭・抗菌シート 10枚","デオトイレ 消臭・抗菌シート 20枚",
               "デオトイレ 複数ねこ用 消臭・抗菌シート 16枚","ニャンとも清潔トイレ 脱臭・抗菌シート 12枚",
               "ニャンとも清潔トイレ 脱臭・抗菌シート 複数ねこ用 8枚"]
        for p,name in zip(PRODUCTS,names):
            self.assertTrue(identity(row(name),p,CATEGORY),name)
            self.assertTrue(identity(row(name+" 1袋"),p,CATEGORY),name)
            for bad in (name+"×2袋",name+" 2個",name+" まとめ買い",name+" 選べる",
                        name+" ナチュラルソープの香り",name+" 互換",name+" 旧品",
                        name+" "+next(x[0] for x in PRODUCTS if x!=p)):
                self.assertFalse(identity(row(bad),p,CATEGORY),bad)
        self.assertFalse(identity(row(names[0]+" 複数ねこ用"),PRODUCTS[0],CATEGORY))
        self.assertFalse(identity(row(names[2].replace("複数ねこ用","")),PRODUCTS[2],CATEGORY))
        self.assertFalse(identity(row(names[3].replace("ニャンとも清潔トイレ","デオトイレ")),PRODUCTS[3],CATEGORY))

    def test_probe_requires_evidence_and_stock(self):
        p=PRODUCTS[0]
        name="デオトイレ 消臭・抗菌シート 10枚"
        good=dict(row(name),janCode=p[0],inStock=True,condition="new",code="shop_good")
        class Client:
            def affiliate_link(self,hit):
                return hit["url"]
            def search(self,jan,results):
                return [good,dict(good,code="shop_bad",inStock=False),
                        dict(good,code="shop_wrong",janCode=PRODUCTS[1][0]),
                        dict(good,code="shop_bulk",name=name+"×2袋")]
        def fetch(query,pages,shop_code=""):
            return [row(name),row(name,"/unknown/123"),row(name+"×2袋"),
                    row(name+" "+p[0],"/unknown/456")]
        result=inspect(Client(),CATEGORY,fetch)[p[0]]
        self.assertTrue(result["matched"])
        self.assertEqual(result["rakuten_verified"],2)
        self.assertEqual(result["yahoo_verified"],1)
        self.assertFalse(result["checkout_total_verified"])

if __name__=="__main__":
    unittest.main()
