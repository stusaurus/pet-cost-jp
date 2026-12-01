"""Read-only exact single-pack comparison probe for cat system toilet sheets."""
import re
from urllib.parse import urlsplit, parse_qs
from common.quantity import normalize_text, parse_count
from common.sheet_marketplace import rakuten_link
from common.engine import normalize_item

# JAN, compatibility, count, multi-cat variant, manufacturer specification,
# independently verified single-pack retailer paths.
PRODUCTS = (
    ("4520699613443","deotoilet",10,False,"https://www.d-unicharm.jp/item/200813.html",
     ("/hc999/4520699613443","/hc888/4520699613443")),
    ("4520699677919","deotoilet",20,False,"https://www.d-unicharm.jp/item/200815.html",
     ("/rakuten24/4520699677919",)),
    ("4520699632291","deotoilet",16,True,"https://www.d-unicharm.jp/item/200825.html",()),
    ("4901070575152","nyantomo",12,False,"https://products.st-c.co.jp/detail/16149/",
     ("/petgo/4901070575152","/rakuten24/4901070575152","/nishimutapetslove/4901070575152")),
    ("4901070575176","nyantomo",8,True,"https://products.st-c.co.jp/detail/16148/",
     ("/hc888/4901070575176",)),
)


def identity(row, product, category):
    jan, group, count, multi, _, _ = product
    title = normalize_text(row.get("name") or "")
    if re.search(r"選べ|選択|各種|よりどり|アソート|セット|ケース|まとめ買い|まとめ売り|箱売り|おまけ|旧品|旧パッケージ|お試し|香り|香る|香り付き|プロフェッショナル|消臭力|リーフ|ソープ|ガーデン|ボタニカル|ref[fｆ]|互換|共通|共用|犬用|猫砂|チップ|サンド|マット|トイレ本体", title):
        return False
    title = re.sub(r"(?:お一人様|おひとり様|お1人様)\s*\d+\s*(?:個|点|袋)\s*(?:まで|限り)", "", title)
    if re.search(r"枚(?:入り|入)?\s*x\s*\d+|(?<!\d)(?:[2-9]\d*|1\d+)\s*(?:袋|個|パック|箱|点)", title):
        return False
    if bool(re.search(r"複数(?:ねこ|猫)|多頭", title)) != multi:
        return False
    if group == "deotoilet":
        if "デオトイレ" not in title or "ニャンとも" in title or "にゃんとも" in title or "消臭" not in title:
            return False
    elif not ("ニャンとも" in title or "にゃんとも" in title) or "デオトイレ" in title or "脱臭" not in title:
        return False
    if "抗菌" not in title or "シート" not in title:
        return False
    codes = set(re.findall(r"(?<!\d)\d{13}(?!\d)", title))
    if codes and codes != {jan}:
        return False
    title = re.sub(r"(?<!\d)1\s*(?:袋|個|パック)", "", title)
    parsed = parse_count(title)
    if not parsed or parsed["quantity"] != count or parsed["confidence"] < .9:
        return False
    item = normalize_item({**row,"name":title},category)
    return bool(item and item["group"] == group and item["quantity"] == count)


def collect_exact(client, category, fetch_items):
    pairs = []
    for product in PRODUCTS:
        jan, group, count, multi, _, paths = product
        label = "デオトイレ" if group == "deotoilet" else "ニャンとも清潔トイレ"
        query = f"{label} {'複数ねこ用 ' if multi else ''}シート {count}枚"
        raw = fetch_items(jan,pages=1)
        for shop in sorted({path.split("/")[1] for path in paths}):
            raw += fetch_items(query,pages=1,shop_code=shop)
        r, y = {}, {}
        for row in raw:
            price = row.get("price")
            if not rakuten_link(row) or type(price) is not int or not 1 <= price/count <= 10000 or not identity(row,product,category):
                continue
            target = urlsplit(parse_qs(urlsplit(row["url"]).query)["pc"][0]).path.rstrip("/")
            codes = set(re.findall(r"(?<!\d)\d{13}(?!\d)",normalize_text(row["name"])))
            if codes == {jan} or target in paths:
                r[target] = row
        for hit in client.search(jan=jan,results=50):
            price, code = hit.get("price"), hit.get("code")
            if (hit.get("janCode") != jan or hit.get("inStock") is not True
                    or hit.get("condition") != "new" or not isinstance(code,str)
                    or type(price) is not int or not 1 <= price/count <= 10000):
                continue
            link = client.affiliate_link(hit)
            if link and identity({**hit,"url":link},product,category):
                y[code] = hit
        pairs.append((product,list(r.values()),list(y.values())))
    return pairs


def inspect(client,category,fetch_items):
    report = {}
    for product,r,y in collect_exact(client,category,fetch_items):
        jan,group,count,multi,_,_ = product
        report[jan] = {"compatibility":group,"sheets":count,"multi_cat":multi,
                       "rakuten_verified":len(r),"yahoo_verified":len(y),
                       "rakuten_min_item_price":min((x["price"] for x in r),default=None),
                       "yahoo_min_item_price":min((x["price"] for x in y),default=None),
                       "matched":bool(r and y),"checkout_total_verified":False}
    return report
