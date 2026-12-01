"""Read-only pilot for exact single-bag cat litter offers; no public prices."""
import re
from urllib.parse import urlsplit, parse_qs
from common.engine import category_matches
from common.quantity import normalize_text, parse_liters
from common.sheet_marketplace import rakuten_link, free_shipping

IRIS = "https://www.irisohyama.co.jp/products/pet-supplies-pet-food/cat-sand/"
# Manufacturer JAN, title, nominal contents in liters, material, name/model, source,
# and independently reviewed *single bag* seller paths. Never infer volume from kg.
PRODUCTS = (
    ("4905009714353", "紙の猫砂 KMN-70N", 7, "paper", "紙の猫砂", "kmn-70n",
     IRIS+"kamisuna/paper-cat-sand", ("/matsukiyo/4905009714353",)),
    ("4905009714346", "お茶の猫砂 OCN-70N", 7, "okara", "お茶の猫砂", "ocn-70n",
     IRIS+"okara-cypress-sand/cat-sand-of-tea", ("/nishimutapetslove/4905009714346",)),
    ("4905009778515", "ひのきでつくった猫砂 HKT-70", 7, "wood", "ひのきでつくった猫砂", "hkt-70",
     IRIS+"okara-cypress-sand/cat-sand-made-with-cypress", ("/chanet/238113", "/chanet3980/238113")),
    ("4905009869466", "クリーン＆フレッシュ Ag+ KFAG-80", 8, "mineral", "クリーン", "kfag-80",
     IRIS+"mineral-sand/clean-fresh", ("/nishimutapetslove/4905009869466",)),
    ("4990968215744", "クリーンミュウ 白い紙製の砂", 12.5, "paper", "クリーンミュウ", "",
     "https://www.cs-jp.net/pet/cat/product20.html", ("/dogworld01/csihtt5744", "/plantz/4990968215744", "/chanet3980/247589")),
)


# Manufacturer-confirmed candidate JANs; diagnostic only until both malls are verified.
# Reviewed single-bag paths are scoped to the exact product; API availability is checked afresh.
CANDIDATE_PRODUCTS = (
    ("4967576469753", "ペーパーフレッシュ PFC-7L", 7, "paper", "ペーパーフレッシュ", "pfc-7l",
     IRIS+"kamisuna/paper-fresh", ("/ec-current/4967576469753", "/kurashikenkou/283209")),
    ("4967576469760", "ペーパーフレッシュ PFC-14L", 14, "paper", "ペーパーフレッシュ", "pfc-14l",
     IRIS+"kamisuna/paper-fresh", ("/emedama/4967576469760", "/lock110/283210")),
    ("4967576469777", "ペーパーフレッシュ PFC-18L", 18, "paper", "ペーパーフレッシュ", "pfc-18l",
     IRIS+"kamisuna/paper-fresh", ("/petworldone/283211",)),
    ("4905009373529", "脱臭ペーパーフレッシュ DPF-70", 7, "paper", "脱臭ペーパーフレッシュ", "dpf-70",
     IRIS+"kamisuna/deodorizing-paper-fresh", ("/chanet3980/254213", "/chanet/254213")),
    ("4905009998449", "ガッチリ固まる猫砂Ag+ GN-7", 7, "mineral", "ガッチリ固まる猫砂", "gn-7",
     IRIS+"mineral-sand/gacchirikatamaru-cat-sand", ()),
    ("4905009776115", "ガッチリ固まる猫砂Ag+ GN-8", 8, "mineral", "ガッチリ固まる猫砂", "gn-8",
     IRIS+"mineral-sand/gacchirikatamaru-cat-sand", ("/chanet/254210",)),
)


# Only candidates verified on both malls by the 2026-12-01 live diagnostic.
PUBLIC_CANDIDATES = tuple(p for p in CANDIDATE_PRODUCTS if p[0] in {
    "4967576469753", "4967576469760", "4967576469777",
})


def identity(row, product, category):
    jan, _, liters, group, marker, model, _, _ = product
    title = normalize_text(row.get("name", ""))
    # All candidates already have independently verified JAN evidence.
    # Retain general exclusion rules, even if a brand alias replaces the generic noun.
    if not category_matches(title, {**category, "include_any": [*category["include_any"], marker]}):
        return False
    if re.search(r"セット|まとめ買い|まとめ売り|ケース|箱売り|選べ|選択|アソート|お試し|おまけ|旧品|旧パッケージ|システムトイレ|デオトイレ|ニャンとも|固まらない", title):
        return False
    title = re.sub(r"(?:お一人様|おひとり様|お1人様)\s*\d+\s*(?:個|点|袋)\s*(?:まで|限り)", "", title)
    # Reject multipacks even when the title also repeats the single-bag volume.
    if re.search(r"\d+(?:\.\d+)?\s*l\s*(?:入り|入)?\s*x\s*\d+|(?<!\d)[2-9]\d*\s*(?:袋|個|パック|箱)|(?<!\d)1\d+\s*(?:袋|個|パック|箱)", title):
        return False
    codes = set(re.findall(r"(?<!\d)\d{13}(?!\d)", title))
    if codes and codes != {jan}:
        return False
    # Explicit single-bag quantity and separately worded per-customer limit are not a multipack.
    # Explicit "1袋" is compatible with a single bag. Strip only that exact count.
    qty = parse_liters(re.sub(r"(?<!\d)1\s*袋", "", title))
    if not qty or qty["quantity"] != liters or qty["confidence"] < .9:
        return False
    models = set(re.findall(r"(?<![a-z0-9])(?:p?kmn|ocn|hkt|kfag|pfc|dpf|gn)-\d+[a-z]*(?![a-z0-9])", title))
    allowed_models = {model, "ocn-70"} if jan == "4905009714346" else {model}
    if models and not models <= allowed_models:
        return False
    if marker not in title:
        return False
    if product in CANDIDATE_PRODUCTS:
        if model not in models or "スタンド" in title:
            return False
        if model.startswith("pfc-") and "脱臭ペーパーフレッシュ" in title:
            return False
    if group == "mineral" and model == "kfag-80" and not (model in models or ("フレッシュ" in title and ("ag+" in title or "銀イオン" in title))):
        return False
    if group == "paper" and any(x in title for x in ("おから", "ベントナイト", "木製", "シリカ")):
        return False
    if group == "paper" and not model and ("白" not in title or "紙" not in title):
        return False
    return True


def verified_rakuten(row, product, category):
    if not rakuten_link(row) or not identity(row, product, category):
        return False
    target = urlsplit(parse_qs(urlsplit(row["url"]).query)["pc"][0]).path.rstrip("/")
    codes = set(re.findall(r"(?<!\d)\d{13}(?!\d)", normalize_text(row["name"])))
    return product[0] in codes or target in product[7]


def collect_exact(client, category, fetch_items, *, free_only=False, products=PRODUCTS):
    pairs = []
    for product in products:
        jan, label, liters, group, _, _, _, paths = product
        if free_only:
            raw = fetch_items(jan, pages=1, free_only=True)
        else:
            raw = fetch_items(jan, pages=1)
            for shop in sorted({p.split("/")[1] for p in paths}):
                raw += fetch_items(f"{label} {liters:g}L", pages=1, shop_code=shop)
        rakuten = {}
        for row in raw:
            if type(row.get("price")) is int and 5 <= row["price"]/liters <= 10000 and verified_rakuten(row, product, category):
                target = urlsplit(parse_qs(urlsplit(row["url"]).query)["pc"][0]).path.rstrip("/")
                rakuten[target] = row
        yahoo = {}
        hits = client.search(jan=jan, results=50, shipping="free") if free_only else client.search(jan=jan, results=50)
        for hit in hits:
            code, price, name = hit.get("code"), hit.get("price"), hit.get("name")
            if (hit.get("janCode") != jan or hit.get("inStock") is not True
                    or hit.get("condition") != "new" or not isinstance(code, str)
                    or type(price) is not int or not 5 <= price/liters <= 10000 or not isinstance(name, str)):
                continue
            url = client.affiliate_link(hit)
            if url and identity({"name": name}, product, category):
                yahoo[code] = hit
        pairs.append((product, list(rakuten.values()), list(yahoo.values())))
    return pairs


def inspect(client, category, fetch_items, *, products=PRODUCTS):
    report = {}
    for product, rakuten, yahoo in collect_exact(client, category, fetch_items, products=products):
        jan, _, liters, group, *_ = product
        report[jan] = {"material": group, "liters": liters, "rakuten_verified": len(rakuten),
                       "yahoo_verified": len(yahoo), "matched": bool(rakuten and yahoo),
                       "rakuten_min_item_price": min((row["price"] for row in rakuten), default=None),
                       "yahoo_min_item_price": min((hit["price"] for hit in yahoo), default=None)}
    return report


def inspect_shipping(client, category, fetch_items):
    """Read-only filtered search; flags are not address-specific checkout quotes."""
    report = {}
    for product, rakuten, yahoo in collect_exact(client, category, fetch_items, free_only=True):
        r = [x for x in rakuten if type(x.get("postage_flag")) is int and x["postage_flag"] == 0]
        y = [x for x in yahoo if isinstance(x.get("shipping"), dict)
             and type(x["shipping"].get("code")) is int and x["shipping"]["code"] == 2]
        r_safe = [x for x in r if free_shipping(x["name"])]
        y_safe = [x for x in y if free_shipping(" ".join(str(x.get(k) or "") for k in ("name", "description", "headline")))]
        report[product[0]] = {
            "rakuten_exact": len(rakuten), "yahoo_exact": len(yahoo),
            "rakuten_free_flag": len(r), "yahoo_free_flag": len(y),
            "rakuten_no_caveat_in_title": len(r_safe), "yahoo_no_caveat_in_text": len(y_safe),
            "rakuten_min_free_flag_price": min((x["price"] for x in r), default=None),
            "yahoo_min_free_flag_price": min((x["price"] for x in y), default=None),
            "rakuten_min_candidate_price": min((x["price"] for x in r_safe), default=None),
            "yahoo_min_candidate_price": min((x["price"] for x in y_safe), default=None),
            "both_candidate": bool(r_safe and y_safe),
            "checkout_total_verified": False,
        }
    return report


def multipack_count(row, product, category):
    """Explicit per-bag volume and pack count; reject ambiguous or selectable bundles."""
    title = normalize_text(row.get("name", ""))
    if re.search(r"単品|ばら売り|選べ|選択|アソート|おまけ|お試し|混合|組み合わせ|旧品|旧パッケージ", title):
        return None
    pattern = r"(?<![\d.])(\d+(?:\.\d+)?)\s*l\s*(?:入り|入)?\s*x\s*([2-9]|1[0-2])\s*袋(?:セット)?"
    matches = list(re.finditer(pattern, title))
    if len(matches) != 1:
        return None
    m = matches[0]
    liters, count = float(m.group(1)), int(m.group(2))
    if liters != product[2]:
        return None
    parsed = parse_liters(title)
    if not parsed or parsed["quantity"] != liters * count or parsed["confidence"] < .9:
        return None
    # Only remove the one explicit pack expression, not other quantity claims.
    single = title[:m.start()] + f"{liters:g}l" + title[m.end():]
    if not identity({"name": single}, product, category):
        return None
    return count


# Independently checked seller page: exact unit JAN, manufacturer/model and pack count.
# The path is valid only for this JAN and pack count, never for a single bag.
REVIEWED_MULTIPACK_TARGETS = {
    ("4905009778515", 6): ("/chanet/266388",),
    ("4905009869466", 2): ("/chanet3980/285115",),
    ("4990968215744", 4): ("/chanet/266417",),
}


def collect_multipacks(client, category, fetch_items):
    """Fresh verified offers grouped by unit JAN and explicit bag count."""
    groups = []
    for product in PRODUCTS:
        jan, label, liters, *_ = product
        r = {}
        y = {}
        raw = fetch_items(f"{label} {liters:g}L セット", pages=1)
        shops = sorted({path.split("/")[1] for (j, n), paths in REVIEWED_MULTIPACK_TARGETS.items()
                        if j == jan for path in paths})
        for shop in shops:
            raw += fetch_items(f"{label} {liters:g}L", pages=1, shop_code=shop)
        for row in raw:
            name = normalize_text(row.get("name", ""))
            codes = set(re.findall(r"(?<!\d)\d{13}(?!\d)", name))
            count = multipack_count(row, product, category)
            price = row.get("price")
            # Neither a search keyword nor a single-bag path is multipack evidence.
            if not count or (codes and codes != {jan}) or not rakuten_link(row) or type(price) is not int or not 5 <= price/(liters*count) <= 10000:
                continue
            target = urlsplit(parse_qs(urlsplit(row["url"]).query)["pc"][0]).path.rstrip("/")
            if codes != {jan} and target not in REVIEWED_MULTIPACK_TARGETS.get((jan, count), ()):
                continue
            r[target] = (count, row)
        for hit in client.search(query=f"{label} {liters:g}L セット", results=50):
            count = multipack_count(hit, product, category)
            code, price = hit.get("code"), hit.get("price")
            if (not count or hit.get("janCode") != jan or not isinstance(code, str)
                    or hit.get("condition") != "new" or hit.get("inStock") is not True
                    or type(price) is not int or not 5 <= price/(liters*count) <= 10000
                    or not client.affiliate_link(hit)):
                continue
            y[code] = (count, hit)
        sizes = sorted({n for n, _ in r.values()} | {n for n, _ in y.values()})
        for n in sizes:
            groups.append((product, n, [row for count, row in r.values() if count == n],
                           [hit for count, hit in y.values() if count == n]))
    return groups


def inspect_multipacks(client, category, fetch_items):
    """Read-only diagnostics from the same verified offers used by the UI."""
    report = {p[0]: {} for p in PRODUCTS}
    for product, n, r, y in collect_multipacks(client, category, fetch_items):
        jan, _, liters, *_ = product
        rp = [row["price"] for row in r]
        yp = [hit["price"] for hit in y]
        report[jan][str(n)] = {
            "total_liters": liters*n, "rakuten_verified": len(rp), "yahoo_verified": len(yp),
            "rakuten_min_item_price": min(rp, default=None),
            "yahoo_min_item_price": min(yp, default=None), "matched": bool(rp and yp),
            "checkout_total_verified": False,
        }
    return report
