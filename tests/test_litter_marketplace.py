import json
import sys
import unittest
from pathlib import Path
from urllib.parse import urlencode
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from common.litter_marketplace import PRODUCTS, CANDIDATE_PRODUCTS, identity, verified_rakuten, inspect, inspect_shipping, multipack_count, inspect_multipacks

CATEGORY = next(c for c in json.loads((ROOT/"config/categories.json").read_text()) if c["id"] == "cat-litter")


def row(name, target):
    return {"name": name, "price": 700, "url": "https://hb.afl.rakuten.co.jp/hgc/test/?" + urlencode({"pc": "https://item.rakuten.co.jp"+target+"/"})}


class LitterMarketplaceTests(unittest.TestCase):
    def test_registry_has_valid_unique_jans_and_seller_path_tuples(self):
        self.assertEqual(len({p[0] for p in PRODUCTS}), len(PRODUCTS))
        for jan, label, liters, material, marker, model, source, paths in PRODUCTS:
            with self.subTest(jan=jan):
                self.assertRegex(jan, r'^\d{13}$')
                self.assertEqual((sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(jan[:-1])) + int(jan[-1])) % 10, 0)
                self.assertIsInstance(paths, tuple)
                self.assertTrue(paths)
                self.assertGreater(liters, 0)
                self.assertTrue(source.startswith('https://'))
                for path in paths:
                    self.assertRegex(path, r'^/[\w-]+/[\w.-]+$')

    def test_single_bag_and_exact_evidence(self):
        p = PRODUCTS[0]
        r = row("アイリスオーヤマ 紙の猫砂 KMN-70N 7L", p[7][0])
        self.assertTrue(verified_rakuten(r,p,CATEGORY))
        self.assertFalse(verified_rakuten(row(r["name"],"/unknown/123"),p,CATEGORY))
        for suffix in ("×6袋", " 6袋", " 6個", " x2", " 14L", " 選べる", " おから", " 4905009714346", " システムトイレ", " ケース"):
            self.assertFalse(identity({"name":r["name"]+suffix},p,CATEGORY),suffix)
        self.assertFalse(identity({"name":r["name"].replace("KMN-70N","PKMN-70N")},p,CATEGORY))
        self.assertFalse(identity({"name":r["name"].replace("7L","7kg")},p,CATEGORY))

    def test_capacity_change_and_variant(self):
        p = PRODUCTS[4]
        r = row("クリーンミュウ 固まる流せる白い紙製の砂 12.5L",p[7][0])
        self.assertTrue(verified_rakuten(r,p,CATEGORY))
        self.assertTrue(verified_rakuten({**r,"name":r["name"]+" ※お一人様2個まで"},p,CATEGORY))
        self.assertFalse(verified_rakuten({**r,"name":r["name"]+" 2個"},p,CATEGORY))
        self.assertFalse(verified_rakuten({**r,"name":r["name"].replace("12.5L","13.5L")},p,CATEGORY))
        self.assertFalse(verified_rakuten({**r,"name":r["name"]+" 4袋"},p,CATEGORY))
        p = PRODUCTS[1]
        self.assertTrue(identity({"name":"お茶の猫砂 OCN-70 7L"},p,CATEGORY))
        self.assertFalse(identity({"name":"お茶の猫砂 OCN-80 7L"},p,CATEGORY))
        self.assertTrue(identity({"name":"お茶の猫砂 OCN-70N 7L"},p,CATEGORY))

    def test_probe_requires_both_malls_and_exact_yahoo_jan(self):
        p = PRODUCTS[0]
        r = row("アイリスオーヤマ 紙の猫砂 KMN-70N 7L",p[7][0])
        good = {"code":"s_a","name":r["name"],"janCode":p[0],"price":650,"condition":"new","inStock":True}
        class Client:
            def search(self,jan,results):
                return [good,good,{**good,"code":"s_b","name":r["name"]+" 6袋"},{**good,"code":"s_c","janCode":"4905009714346"},{**good,"code":"s_d","inStock":False}]
            def affiliate_link(self,hit):
                return "https://example.invalid/qa"
        def fetch(keyword,pages,shop_code=""):
            return [r,r]
        result=inspect(Client(),CATEGORY,fetch)
        self.assertEqual(result[p[0]]["rakuten_verified"],1)
        self.assertEqual(result[p[0]]["yahoo_verified"],1)
        self.assertTrue(result[p[0]]["matched"])
        self.assertFalse(result[PRODUCTS[1][0]]["matched"])


    def test_filtered_shipping_probe_does_not_claim_checkout_totals(self):
        p = PRODUCTS[0]
        r = row("アイリスオーヤマ 紙の猫砂 KMN-70N 7L", p[7][0])
        good = {"code":"s_a", "name":r["name"], "janCode":p[0], "price":650,
                "condition":"new", "inStock":True, "shipping":{"code":2}}
        class Client:
            def search(self, jan, results, shipping):
                assert shipping == "free"
                return [good, {**good,"code":"s_b","shipping":{"code":3}},
                        {**good,"code":"s_c","description":"北海道は別途送料"},
                        {**good,"code":"s_d","name":r["name"]+" 6袋"}]
            def affiliate_link(self, hit):
                return "https://example.invalid/qa"
        def fetch(keyword, pages, *, free_only):
            assert free_only is True
            return [{**r,"postage_flag":0},
                    {**row(r["name"]+" 北海道別途送料", "/unknown/"+p[0]), "name":r["name"]+" "+p[0]+" 北海道別途送料","postage_flag":0},
                    {**row(r["name"]+" "+p[0], "/other/"+p[0]), "postage_flag":1}]
        report = inspect_shipping(Client(),CATEGORY,fetch)
        first = report[p[0]]
        self.assertEqual(first["rakuten_free_flag"],2)
        self.assertEqual(first["yahoo_free_flag"],2)
        self.assertEqual(first["rakuten_no_caveat_in_title"],1)
        self.assertEqual(first["yahoo_no_caveat_in_text"],1)
        self.assertTrue(first["both_candidate"])
        self.assertFalse(first["checkout_total_verified"])
        self.assertFalse(report[PRODUCTS[1][0]]["both_candidate"])


    def test_multipack_requires_explicit_same_volume_and_bag_count(self):
        p = PRODUCTS[0]
        base = "アイリスオーヤマ 紙の猫砂 KMN-70N "
        for n in (2, 3, 6, 12):
            self.assertEqual(multipack_count({"name":base+f"7L×{n}袋"},p,CATEGORY),n)
        for title in ("7L", "7kg×3袋", "8L×3袋", "7L 3袋", "7L×13袋",
                      "7L×3袋 6袋", "7L×3袋 選べる", "7L×3袋 28L",
                      "7L×3袋 単品", "7L×3袋 4905009714346", "7L×3袋 システムトイレ"):
            self.assertIsNone(multipack_count({"name":base+title},p,CATEGORY),title)
        self.assertIsNone(multipack_count({"name":base.replace("KMN-70N","PKMN-70N")+"7L×3袋"},p,CATEGORY))

    def test_multipack_probe_matches_only_same_count_with_jan_evidence(self):
        p = PRODUCTS[0]
        base = "アイリスオーヤマ 紙の猫砂 KMN-70N 7L×"
        r = row(base+"3袋 "+p[0], "/shop/pack3")
        r6 = row(base+"6袋 "+p[0], "/shop/pack6")
        y = {"code":"shop_pack3","name":base+"3袋","janCode":p[0],"price":1800,
             "condition":"new","inStock":True}
        class Client:
            def search(self, query, results):
                return [y,y,{**y,"code":"shop_pack4","name":base+"4袋"},
                        {**y,"code":"bad_jan","janCode":PRODUCTS[1][0]},
                        {**y,"code":"bad_stock","inStock":False}]
            def affiliate_link(self,hit):
                return "https://example.invalid/qa"
        def fetch(keyword,pages,shop_code=""):
            return [r,r,r6,row(base+"4袋","/shop/nojan")]
        report = inspect_multipacks(Client(),CATEGORY,fetch)[p[0]]
        self.assertEqual(report["3"]["total_liters"],21)
        self.assertEqual(report["3"]["rakuten_verified"],1)
        self.assertEqual(report["3"]["yahoo_verified"],1)
        self.assertTrue(report["3"]["matched"])
        self.assertFalse(report["4"]["matched"])
        self.assertFalse(report["6"]["matched"])
        self.assertFalse(report["3"]["checkout_total_verified"])


    def test_reviewed_pack_path_requires_exact_count_and_rejects_conflicting_jan(self):
        p = PRODUCTS[2]
        base = "アイリスオーヤマ ひのきでつくった猫砂 HKT-70 7L×"
        good = row(base+"6袋 お一人様1点限り", "/chanet/266388")
        calls = []
        class Client:
            def search(self, query, results):
                return []
        def fetch(keyword, pages, shop_code=""):
            calls.append((keyword, shop_code))
            return [good, row(base+"3袋", "/chanet/266388"),
                    row(base+"6袋", "/chanet/238113"),
                    row(base+"6袋 "+PRODUCTS[0][0], "/chanet/266388")] if shop_code=="chanet" else []
        report = inspect_multipacks(Client(),CATEGORY,fetch)[p[0]]
        self.assertEqual(set(report), {"6"})
        self.assertEqual(report["6"]["rakuten_verified"], 1)
        self.assertIn(("ひのきでつくった猫砂 HKT-70 7L", "chanet"), calls)


    def test_candidate_jans_models_and_variant_exclusion(self):
        self.assertEqual(len(CANDIDATE_PRODUCTS), 6)
        self.assertEqual(len({p[0] for p in PRODUCTS+CANDIDATE_PRODUCTS}), 11)
        for p in CANDIDATE_PRODUCTS:
            jan, label, liters, group, marker, model, source, paths = p
            self.assertEqual((sum(int(d) * (1 if i % 2 == 0 else 3) for i,d in enumerate(jan[:-1])) + int(jan[-1])) % 10,0)
            title = f"猫砂 {label} {liters:g}L"
            self.assertTrue(identity({"name":title},p,CATEGORY),title)
            self.assertFalse(identity({"name":f"猫砂 {marker} {liters:g}L"},p,CATEGORY))
            self.assertFalse(identity({"name":title+" 2袋"},p,CATEGORY))
            self.assertFalse(identity({"name":title+" スタンド"},p,CATEGORY))
            self.assertFalse(verified_rakuten(row(title,"/unknown/123"),p,CATEGORY))
            self.assertTrue(verified_rakuten(row(title+" "+jan,"/unknown/123"),p,CATEGORY))
        p = CANDIDATE_PRODUCTS[0]
        self.assertFalse(identity({"name":"猫砂 ペーパーフレッシュ PFC-7LS 7L"},p,CATEGORY))
        self.assertFalse(identity({"name":"猫砂 脱臭ペーパーフレッシュ PFC-7L 7L"},p,CATEGORY))
        p = CANDIDATE_PRODUCTS[-1]
        self.assertFalse(identity({"name":"ガッチリ固まる猫砂 GN-8 KFAG-80 8L"},p,CATEGORY))


    def test_candidate_reviewed_paths_still_require_single_bag_and_correct_model(self):
        for p in CANDIDATE_PRODUCTS:
            title = f"猫砂 {p[1]} {p[2]:g}L"
            for path in p[7]:
                self.assertTrue(verified_rakuten(row(title,path),p,CATEGORY))
                for suffix in ("×2袋"," 2個セット"," 選べる"," "+PRODUCTS[0][0]):
                    self.assertFalse(verified_rakuten(row(title+suffix,path),p,CATEGORY))
        # A retailer URL containing a unit JAN can still sell two bags.
        p = next(x for x in CANDIDATE_PRODUCTS if x[0]=="4905009998449")
        self.assertFalse(verified_rakuten(row("ガッチリ固まる猫砂 Ag+ GN-7 7L×2袋 "+p[0],"/hc7/"+p[0]),p,CATEGORY))
