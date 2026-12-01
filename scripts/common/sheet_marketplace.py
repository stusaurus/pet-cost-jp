"""Manufacturer-backed single-pack sheet comparison."""
import re
from urllib.parse import urlsplit, parse_qs
from common.engine import normalize_item
from common.quantity import normalize_text, parse_count

# Single-pack JANs and quantities from manufacturer product pages.
PRODUCTS = (
    ("4520699667989", "regular", 112, "deo", "https://www.d-unicharm.jp/item/200690.html"),
    ("4520699672143", "wide", 54, "deo", "https://www.d-unicharm.jp/item/200692.html"),
    ("4520699676066", "super_wide", 23, "deo", "https://www.d-unicharm.jp/item/200694.html"),
    ("4972316207571", "super_wide", 36, "neo", "https://www.kohcho.co.jp/products/neo-loo-life/neosheet/20.html"),
    ("4972316207557", "regular", 180, "neo", "https://www.kohcho.co.jp/products/neo-loo-life/neosheet/16.html"),
    ("4972316208264", "wide", 50, "neo", "https://www.kohcho.co.jp/products/neo-loo-life/neosheet/19.html"),
)


def identity(row, product, category, *, exact_evidence=False):
    jan, group, count, family, _ = product
    title = normalize_text(row["name"])
    # Only independently verified JAN/retailer evidence permits a series-name
    # alias in place of the generic category noun. All other guards stay active.
    if exact_evidence:
        category = {**category, "include_any": [*category.get("include_any", []),
                                                "デオシート" if family == "deo" else "ネオシーツ"]}
    item = normalize_item(row, category)
    if not item or item["group"] != group or item["quantity"] != count:
        return False
    if re.search(r"おまけ|セット|選べ|選択|アソート|旧品|旧パッケージ|香り付き|フレグランス|プレミアム|フローラル|グリーンの香り|まとめ買い|ケース販売|箱売り|ホワイト|テープ付き|クエン酸", title):
        return False
    codes = set(re.findall(r"(?<!\d)\d{13}(?!\d)", title))
    if codes and codes != {jan}:
        return False
    # Require explicit single-pack sheet quantity; never infer pack count from JAN alone.
    if not re.search(r"(?<!\d)" + str(count) + r"\s*枚(?!\s*[×x*]\s*[2-9])", title):
        return False
    if family == "deo":
        marker = ("しっかり超吸収" in title or (exact_evidence and ("超吸収" in title or "しっかり吸収" in title)))
        return marker and all(x in title for x in ("デオシート", "無香消臭"))
    return bool(re.search(r"ネオシーツ\s*fx", title)) and ("薄型" in title or exact_evidence) and not re.search(r"dx|厚型|中厚|炭入り", title)


def rakuten_link(row):
    try:
        url = urlsplit(row["url"])
        targets = parse_qs(url.query).get("pc", [])
        if url.scheme != "https" or url.netloc != "hb.afl.rakuten.co.jp" or len(targets) != 1:
            return False
        target = urlsplit(targets[0])
        return target.scheme == "https" and target.netloc == "item.rakuten.co.jp" and bool(re.fullmatch(r"/[\w-]+/[\w.-]+/?", target.path))
    except (KeyError, ValueError, TypeError):
        return False


def free_shipping(text):
    return not re.search(r"送料|配送|離島|沖縄|北海道|一部地域|別途|条件", normalize_text(text).replace("送料無料", ""))


def totals_known(row, hit):
    # Free-shipping flags are not proof of an actual address-specific checkout total.
    terms = " ".join(str(hit.get(k) or "") for k in ("name", "description", "headline"))
    shipping = hit.get("shipping")
    return (type(row.get("postage_flag")) is int and row.get("postage_flag") == 0 and free_shipping(row["name"])
            and isinstance(shipping, dict) and shipping.get("code") == 2 and free_shipping(terms))


def inspect(rows, client, category):
    report = {}
    for product in PRODUCTS:
        jan = product[0]
        r = [row for row in rows if rakuten_link(row) and identity(row, product, category)]
        hits = client.search(jan=jan, results=50)
        y = {}
        for hit in hits:
            code, price, name = hit.get("code"), hit.get("price"), hit.get("name")
            if (hit.get("janCode") != jan or hit.get("inStock") is not True
                    or hit.get("condition") != "new" or not isinstance(code, str)
                    or type(price) is not int or price <= 0 or not isinstance(name, str)):
                continue
            link = client.affiliate_link(hit)
            if link and identity({"name": name, "price": price, "url": link}, product, category, exact_evidence=True):
                y[code] = hit
        report[jan] = {"size": product[1], "sheets": product[2], "rakuten_candidates": len(r),
                       "yahoo_candidates": len(y), "matched_candidate": bool(r and y),
                       "both_free_shipping_flags": any(totals_known(a,b) for a in r for b in y.values())}
    return report


# Exact seller pages independently checked for their single-pack JAN and specification.
VERIFIED_TARGETS = {
    "4520699667989": {"/petgo/4520699667989", "/r-kojima/4520699667989", "/rakuten24/e448566h"},
    "4520699676066": {"/gooddoglife/4520699676066", "/petgo/4520699676066", "/rakuten24/e448570h"},
    "4972316207557": {"/nyanzaq/4972316207557", "/kohnan-eshop/4972316207557", "/a-price/4972316207557"},
    "4972316208264": {"/petforest/pf-4972316208264", "/marquee/50371"},
    "4520699672143": {"/chanet/246764", "/petgo/4520699672143", "/cocoterrace/icn-rps-00000072"},
    "4972316207571": {"/chanet/202320", "/mapet/4972316207571", "/edenki/ed2910549"},
}


# Shop-specific queries prevent low-price or bulk listings from crowding out singles.
REVIEWED_LOOKUPS = {
    "4520699667989": ("rakuten24", "r-kojima"),
    "4520699672143": ("chanet",),
    "4520699676066": ("rakuten24", "gooddoglife"),
    "4972316207571": ("chanet",),
    "4972316207557": ("nyanzaq", "a-price"),
    "4972316208264": ("petforest", "marquee"),
}


def verified_rakuten(row, product, category):
    if not rakuten_link(row):
        return False
    target = urlsplit(parse_qs(urlsplit(row["url"]).query)["pc"][0])
    jan = product[0]
    # A keyword search by JAN is not itself evidence that a returned listing is exact.
    title = normalize_text(row["name"])
    codes = set(re.findall(r"(?<!\d)\d{13}(?!\d)", title))
    if codes and codes != {jan}:
        return False
    evidence = jan in codes or target.path.rstrip("/") in VERIFIED_TARGETS.get(jan, set())
    return evidence and identity(row, product, category, exact_evidence=True)


def collect_exact(client, category, fetch_items):
    """Fresh, targeted retrieval independent of the unit-price ranking."""
    pairs = []
    for product in PRODUCTS:
        jan = product[0]
        rows = fetch_items(jan, pages=1)
        # A separately verified shop listing may not surface on the JAN query.
        shops = REVIEWED_LOOKUPS.get(jan, ())
        size = {"regular": "レギュラー", "wide": "ワイド", "super_wide": "スーパーワイド"}[product[1]]
        series = "デオシート" if product[3] == "deo" else "ネオシーツ FX"
        query = f"{series} {size} {product[2]}枚"
        for shop in shops:
            rows += fetch_items(query, pages=1, shop_code=shop)
        rows = {parse_qs(urlsplit(row["url"]).query)["pc"][0]: row
                for row in rows if verified_rakuten(row, product, category)}
        r = list(rows.values())
        y = {}
        for hit in client.search(jan=jan, results=50):
            code, price, name = hit.get("code"), hit.get("price"), hit.get("name")
            if (hit.get("janCode") != jan or hit.get("inStock") is not True
                    or hit.get("condition") != "new" or not isinstance(code, str)
                    or type(price) is not int or price <= 0 or not isinstance(name, str)):
                continue
            link = client.affiliate_link(hit)
            if link and identity({"name": name, "price": price, "url": link}, product, category, exact_evidence=True):
                y[code] = hit
        pairs.append((product, r, list(y.values())))
    return pairs


def inspect_exact(client, category, fetch_items):
    report = {}
    for product, r, y in collect_exact(client, category, fetch_items):
        report[product[0]] = {"size": product[1], "sheets": product[2],
                       "rakuten_verified": len(r), "yahoo_verified": len(y),
                       "rakuten_min_item_price": min((row["price"] for row in r), default=None),
                       "yahoo_min_item_price": min((hit["price"] for hit in y), default=None),
                       "both_free_shipping_flags": any(totals_known(a,b) for a in r for b in y)}
    return report


def multipack_count(row, product, category):
    """Require one explicit per-pack sheet count and pack count, not a case total alone."""
    title = normalize_text(row.get("name") or "")
    if re.search(r"選べ|選択|アソート|おまけ|お試し|単品|ばら売り|組み合わせ|混合|旧品|旧パッケージ", title):
        return None
    pattern = r"(?<!\d)(\d{1,5})\s*枚(?:入り|入)?\s*x\s*([2-9]|1[0-2])\s*(?:袋|個|パック)(?:セット)?"
    matches = list(re.finditer(pattern, title))
    if len(matches) != 1:
        return None
    m = matches[0]
    each, packs = int(m.group(1)), int(m.group(2))
    parsed = parse_count(title)
    if each != product[2] or not parsed or parsed["quantity"] != each*packs or parsed["confidence"] < .9:
        return None
    # Remove only the explicit pack expression; remaining variant/quantity claims
    # must still pass the established single-pack identity guards.
    single = title[:m.start()] + f"{each}枚" + title[m.end():]
    if not identity({**row, "name": single}, product, category, exact_evidence=True):
        return None
    return packs


# Reviewed retailer evidence is scoped to the exact unit JAN AND pack count.
# A case barcode or a single-pack retailer path is never substitute evidence.
REVIEWED_MULTIPACK_TARGETS = {
    ("4520699667989", 4): ("/rakuten24/19145", "/petgo/4520699669433"),
    ("4520699672143", 2): ("/manosyoten/10000466",),
    ("4520699676066", 4): ("/rakuten24/19149", "/nyanzaq/19149"),
}


def reviewed_multipack_count(row, product, category, target):
    """Recognize documented retailer title forms, still checking exact quantities."""
    approved = {n for (jan, n), paths in REVIEWED_MULTIPACK_TARGETS.items()
                if jan == product[0] and target in paths}
    if not approved:
        return None
    title = normalize_text(row.get("name") or "")
    if re.search(r"選べ|選択|各種|よりどり|アソート|おまけ|お試し|単品|ばら売り|組み合わせ|混合|旧品|旧パッケージ", title):
        return None
    pattern = r"(?<!\d)(\d{1,5})\s*枚(?:入り|入)?\s*x\s*([2-9]|1[0-2])(?![\d.])\s*(?:(?:袋|個|パック)(?:入り|入)?(?:セット)?)?"
    matches = list(re.finditer(pattern, title))
    if len(matches) != 1:
        return None
    m = matches[0]
    each, packs = int(m.group(1)), int(m.group(2))
    if each != product[2] or packs not in approved:
        return None
    parsed = parse_count(title)
    if not parsed or parsed["quantity"] != each*packs or parsed["confidence"] < .99:
        return None
    # Remove redundant explicit statements of this verified bundle only.
    single = title[:m.start()] + f"{each}枚" + title[m.end():]
    single = re.sub(r"(?<!\d)" + str(each*packs) + r"\s*枚(?:入り|入)?", "", single)
    single = re.sub(r"(?<!\d)" + str(packs) + r"\s*(?:袋|個|パック)(?:入り|入)?(?:セット)?", "", single)
    single = single.replace("まとめ買い", "")
    if not identity({**row, "name": single}, product, category, exact_evidence=True):
        return None
    return packs


# Live diagnostics 46619757133 and 46630095039 verified these exact sale specifications.
PUBLIC_MULTIPACKS = {
    ("4520699667989", 4),
    ("4520699672143", 2),
    ("4520699672143", 4),
    ("4520699676066", 4),
}


def collect_multipacks(client, category, fetch_items, *, products=PRODUCTS):
    """Fresh exact unit JAN and explicit package-count offers."""
    groups = []
    sizes = {"regular": "レギュラー", "wide": "ワイド", "super_wide": "スーパーワイド"}
    for product in products:
        jan, group, sheets, family, _ = product
        series = "デオシート 無香消臭" if family == "deo" else "ネオシーツ FX"
        query = f"{series} {sizes[group]} {sheets}枚 セット"
        r, y = {}, {}
        raw = fetch_items(query, pages=1)
        shops = sorted({path.split("/")[1] for (j, n), paths in REVIEWED_MULTIPACK_TARGETS.items()
                        if j == jan for path in paths})
        for shop in shops:
            raw += fetch_items(f"{series} {sizes[group]} {sheets}枚", pages=1, shop_code=shop)
        for row in raw:
            price = row.get("price")
            codes = set(re.findall(r"(?<!\d)\d{13}(?!\d)", normalize_text(row.get("name") or "")))
            if (codes and codes != {jan}) or not rakuten_link(row) or type(price) is not int or price <= 0:
                continue
            key = urlsplit(parse_qs(urlsplit(row["url"]).query)["pc"][0]).path.rstrip("/")
            count = (multipack_count(row, product, category) if codes == {jan} else None)
            if not count:
                count = reviewed_multipack_count(row, product, category, key)
            if not count or not .5 <= price/(sheets*count) <= 10000:
                continue
            r[key] = (count, row)
        for hit in client.search(query=query, results=50):
            price, code = hit.get("price"), hit.get("code")
            if (hit.get("janCode") != jan or hit.get("inStock") is not True
                    or hit.get("condition") != "new" or not isinstance(code, str)
                    or type(price) is not int or price <= 0):
                continue
            link = client.affiliate_link(hit)
            count = multipack_count({**hit, "url": link}, product, category) if link else None
            if count:
                y[code] = (count, hit)
        for n in sorted({n for n, _ in r.values()} | {n for n, _ in y.values()}):
            groups.append((product, n, [row for k, row in r.values() if k == n],
                           [hit for k, hit in y.values() if k == n]))
    return groups


def inspect_multipacks(client, category, fetch_items):
    """Read-only diagnostics; no checkout claims."""
    report = {p[0]: {} for p in PRODUCTS}
    for product, n, r, y in collect_multipacks(client, category, fetch_items):
        jan, group, sheets, _, _ = product
        rp, yp = [row["price"] for row in r], [hit["price"] for hit in y]
        report[jan][str(n)] = {"size": group, "total_sheets": sheets*n,
            "rakuten_verified": len(rp), "yahoo_verified": len(yp),
            "rakuten_min_item_price": min(rp, default=None),
            "yahoo_min_item_price": min(yp, default=None),
            "matched": bool(rp and yp), "checkout_total_verified": False}
    return report
