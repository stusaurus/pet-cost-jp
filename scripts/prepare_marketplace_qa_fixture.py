"""Offline QA fixture: never used by the production generator."""
from pathlib import Path
from common.sheet_marketplace import PRODUCTS
from sheet_marketplace_ui import render, inject, select_pairs

ROOT = Path(__file__).resolve().parents[1]


class FixtureClient:
    def affiliate_link(self, row):
        return row["url"]


def main():
    pairs = []
    for index, product in enumerate(PRODUCTS):
        jan, group, count, family, source = product
        size = {"regular":"レギュラー","wide":"ワイド","super_wide":"スーパーワイド"}[group]
        series = "デオシート しっかり超吸収 無香消臭" if family == "deo" else "ネオシーツ FX 薄型"
        name = f"{series} {size} {count}枚"
        from urllib.parse import urlencode
        r = {"name": name, "shop": "検証専用・楽天店舗", "price": 1692 if index == 1 else 1982,
             "url": "https://hb.afl.rakuten.co.jp/hgc/fixture/?" + urlencode({"pc": "https://item.rakuten.co.jp/fixture/item"+str(index)+"/"}),
             "postage_flag": 1}
        if index % 2 == 0:
            r["image"] = f"https://thumbnail.image.rakuten.co.jp/@0_mall/fixture/item{index}.png"
        y = {"name": name, "seller": {"name": "検証専用・Yahoo店舗"}, "price": 1692 if index == 1 else 1936,
             "url": "https://ck.jp.ap.valuecommerce.com/servlet/referral?" + urlencode({"sid": "1", "pid": "2", "vc_url": "https://store.shopping.yahoo.co.jp/fixture/item"+str(index)+".html"}),
             "shipping": {"code": 2}, "description": "沖縄別途送料"}
        pairs.append((product, [r], [y]))
        pack_prices = {0: [(4,7647,7198)], 1: [(2,4980,4980),(4,10731,7198)], 2: [(4,7414,7271)]}
        for n,rp,yp in pack_prices.get(index,[]):
            pairs.append((product+(n,), [dict(r,name=f"{name}×{n}パック",price=rp)], [dict(y,name=f"{name}×{n}パック",price=yp)]))
    selected = select_pairs(pairs, FixtureClient())
    assert len(selected) == 10
    directory = ROOT / "site/categories/pet-sheets"
    for slug, group in (("", None), ("regular", "regular"), ("wide", "wide"), ("super-wide", "super_wide")):
        file = directory / slug / "index.html"
        file.write_text(inject(file.read_text(encoding="utf-8"), render(selected, "QA fixture (not live prices)", group)), encoding="utf-8")


if __name__ == "__main__":
    main()
