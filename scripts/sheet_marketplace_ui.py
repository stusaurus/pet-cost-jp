"""Optional fresh two-mall section; never alter the Rakuten ranking."""
import html
import os
from urllib.parse import urlsplit
from common.sheet_marketplace import collect_exact, free_shipping, collect_multipacks, PRODUCTS, PUBLIC_MULTIPACKS
from common.rakuten import fetch_items
from common.yahoo_shopping import YahooShopping

SIZES = {"regular": "レギュラー", "wide": "ワイド", "super_wide": "スーパーワイド"}
CREDIT = '<a href="https://developer.yahoo.co.jp/sitemap/">Webサービス by Yahoo! JAPAN</a>'
CSS = """<style id="sheet-marketplace-style">
#sheet-marketplace{scroll-margin-top:90px;border:1px solid #c9dcd0;border-radius:16px;padding:clamp(14px,3vw,24px);background:#f4f8f5;margin:24px 0}
#sheet-marketplace h2{font-size:clamp(20px,4vw,26px);line-height:1.4;margin:0 0 8px}
.sheet-mall-pair{background:white;border:1px solid #d4e0d7;border-radius:12px;padding:12px;margin:12px 0}
.sheet-mall-pair{scroll-margin-top:100px}
.sheet-mall-jumps{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));gap:6px;margin:12px 0}
.sheet-mall-jump{display:flex;align-items:center;min-height:44px;padding:7px 10px;border:1px solid #c9dcd0;border-radius:8px;background:white;color:#234b38;font-size:13px;overflow-wrap:anywhere}
.sheet-mall-pair h3{font-size:17px;margin:0 0 8px}
#sheet-marketplace .sheet-mall-pair{padding:clamp(10px,3vw,20px);border-color:#c9dcd0}
.sheet-spec-header{display:flex;align-items:center;gap:clamp(10px,3vw,22px);padding:0 0 12px;border-bottom:1px solid #e4ebe5}
.sheet-spec-figure{flex:0 0 clamp(72px,25%,128px);margin:0;min-width:0;text-align:center}
.sheet-spec-figure img{display:block;width:100%;height:auto;aspect-ratio:1;object-fit:contain;background:white;border:1px solid #e4ebe5;border-radius:10px}
.sheet-spec-image-unavailable{display:grid;place-items:center;box-sizing:border-box;aspect-ratio:1;margin:0;padding:6px;border:1px solid #e4ebe5;border-radius:10px;background:#f7f8f6;color:#52625a;font-size:11px;line-height:1.4;overflow-wrap:anywhere}
.sheet-spec-figure figcaption{font-size:10px;line-height:1.4;color:#52625a;margin-top:3px}
.sheet-spec-copy{flex:1;min-width:0;overflow-wrap:anywhere}
.sheet-spec-copy h3{font-size:clamp(15px,3.7vw,21px);line-height:1.45;margin:4px 0 6px}
.sheet-spec-kind{font-size:12px;color:#426553;font-weight:700;letter-spacing:.04em;margin:0}
.sheet-spec-quantity{font-size:clamp(20px,5vw,32px);line-height:1.2;font-weight:750;color:#234b38;margin:4px 0}
.sheet-spec-quantity small{font-size:12px;font-weight:600;margin-left:6px}
#sheet-marketplace .sheet-mall-offer{display:flex;flex-direction:column;gap:2px;background:#fafbf9}
#sheet-marketplace .sheet-mall-offer a{margin-top:auto;background:#fff}
#sheet-marketplace .sheet-mall-offer p.sheet-mall-price{color:#234b38;font-size:clamp(19px,5vw,30px);font-weight:750;line-height:1.25;font-variant-numeric:tabular-nums;margin:6px 0}
#sheet-marketplace .sheet-mall-offer p{line-height:1.45;margin:3px 0}
#sheet-marketplace .sheet-mall-offer a{text-decoration:none;line-height:1.4}
#sheet-marketplace .sheet-mall-offer h4{font-size:13px;overflow-wrap:anywhere}
@media(max-width:399px){#sheet-marketplace .sheet-mall-offer{padding:8px;gap:0}#sheet-marketplace .sheet-mall-offer p:not(.sheet-mall-price){font-size:12px}#sheet-marketplace .sheet-spec-figure{flex-basis:64px}}
#sheet-marketplace .sheet-mall-offer h4{line-height:1.4;min-height:2.8em;display:flex;align-items:center}
#sheet-marketplace .sheet-price-difference{margin:10px 0;padding:8px 10px;background:#edf4ee;border-left:3px solid #426553;border-radius:4px;font-weight:650}
@media(min-width:600px){#sheet-marketplace .sheet-mall-offer h4{min-height:0}}
.sheet-mall-offers{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.sheet-mall-offer{min-width:0;border:1px solid #d4e0d7;border-radius:8px;padding:10px;overflow-wrap:anywhere}
.sheet-mall-offer h4{margin:0;font-size:14px}
.sheet-mall-price{font-size:clamp(18px,4vw,25px);font-weight:750;margin:6px 0}
.sheet-mall-offer p{font-size:13px;margin:5px 0}
.sheet-mall-offer a{display:flex;align-items:center;justify-content:center;min-height:48px;box-sizing:border-box;border:1px solid #426553;border-radius:8px;text-align:center;padding:5px;font-size:13px;font-weight:700;color:#234b38}
.sheet-mall-nav{display:inline-flex;min-height:44px;align-items:center;color:#234b38;font-weight:700}
.sheet-mall-note{font-size:13px;line-height:1.65}
.sheet-mall-plan{border-top:1px solid #d4e0d7;margin-top:10px;padding-top:8px;font-size:14px;line-height:1.6}
.sheet-mall-plan [data-sheet-mall-monthly]{font-weight:700}
#sheet-marketplace [data-sheet-mall-plan][hidden],#sheet-marketplace [data-sheet-mall-monthly][hidden]{display:none}
#sheet-marketplace [data-sheet-mall-summary]{background:#fff;border-radius:8px;padding:10px;line-height:1.6}
#sheet-marketplace [data-sheet-mall-summary][hidden]{display:none}
#sheet-marketplace [data-sheet-shipping-panel]{margin:12px 0 0;border-top:1px solid #d4e0d7;padding-top:8px}
#sheet-marketplace [data-sheet-shipping-panel][hidden]{display:none}
#sheet-marketplace [data-sheet-shipping-panel] summary{cursor:pointer;min-height:44px;align-content:center;font-weight:700;color:#234b38}
.sheet-shipping-fields{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.sheet-shipping-fields label{min-width:0;font-size:13px;overflow-wrap:anywhere}
.sheet-shipping-fields input{display:block;box-sizing:border-box;width:100%;min-width:0;min-height:44px;margin-top:4px;padding:6px;border:1px solid #426553;border-radius:6px;background:white;color:#234b38;font:inherit}
.sheet-shipping-fields input[aria-invalid="true"]{border-color:#b3261e}
.sheet-shipping-result{font-size:14px;line-height:1.6;overflow-wrap:anywhere}
</style>"""


def esc(value):
    return html.escape(str(value), quote=True)


def rakuten_product_image(value):
    # Use only the selected listing's API-returned Rakuten product image.
    # Never infer a product image from JAN, substitute a different listing, or fetch it server-side.
    if not isinstance(value, str) or not value:
        return ""
    try:
        url = urlsplit(value)
    except ValueError:
        return ""
    if (url.scheme != "https" or url.netloc not in {"thumbnail.image.rakuten.co.jp", "image.rakuten.co.jp"}
            or not url.path or url.fragment or any(ch.isspace() for ch in value)):
        return ""
    return value


def offer(mall, row, product, client):
    jan, group, count, family, _ = product[:5]
    packs = product[5] if len(product) == 6 else 1
    count *= packs
    item_id = jan if packs == 1 else f"{jan}-{packs}pack"
    price = row["price"]
    if mall == "rakuten":
        name, shop, url = row["name"], row.get("shop"), row["url"]
        free = type(row.get("postage_flag")) is int and row["postage_flag"] == 0 and free_shipping(name)
    else:
        name, url = row["name"], client.affiliate_link(row)
        seller = row.get("seller")
        shop = seller.get("name") if isinstance(seller, dict) else None
        shipping = row.get("shipping")
        terms = " ".join(str(row.get(k) or "") for k in ("name", "description", "headline"))
        free = isinstance(shipping, dict) and shipping.get("code") == 2 and free_shipping(terms)
    if not url or not isinstance(shop, str) or not shop.strip() or type(price) is not int or not .5 <= price / count <= 10000:
        return None
    return {"mall": mall, "name": name, "shop": shop, "price": price, "url": url,
            "free": free, "jan": item_id, "count": count,
            "image": rakuten_product_image(row.get("image")) if mall == "rakuten" else ""}


def select_pairs(rows, client):
    pairs = []
    for product, rakuten, yahoo in rows:
        offers = [[o for row in source if (o := offer(mall, row, product, client))]
                  for mall, source in (("rakuten", rakuten), ("yahoo", yahoo))]
        if all(offers):
            pairs.append((product, [min(items, key=lambda o: (o["price"], not o["free"], o["shop"], o["url"])) for items in offers]))
    return pairs


def render_offer(o, category_id='pet-sheets'):
    mall = o["mall"]
    label = "楽天市場" if mall == "rakuten" else "Yahoo!ショッピング"
    price, count = o["price"], o["count"]
    shipping = "送料無料表示（地域条件は要確認）" if o["free"] else "送料・条件は販売店で確認"
    total = f'{price:,}円（送料無料表示の場合）' if o["free"] else "送料未確定"
    return (f'<div class="sheet-mall-offer" data-sheet-mall-price="{price}"><h4>{label}</h4><p>{esc(o["shop"])}</p>'
            f'<p class="sheet-mall-price">{price:,}円</p><p>商品価格の1枚単価 {price/count:,.1f}円</p>'
            f'<p>送料：{shipping}</p><p>購入総額：{total}</p><p data-sheet-mall-monthly hidden></p>'
            f'<a data-affiliate-link data-merchant="{mall}" data-category-id="{esc(category_id)}" '
            f'data-item-id="{esc(o["jan"])}" data-item-name="{esc(o["name"])}" data-metric="per_sheet" '
            f'data-unit-price="{price/count:.4f}" data-position="1" data-conversion-source="marketplace_comparison" '
            f'href="{esc(o["url"])}" target="_blank" rel="nofollow sponsored noopener">{label}で確認</a></div>')


def render_shipping_panel(key):
    return (
        f'<details data-sheet-shipping-panel hidden><summary>注文送料を入力して支払総額を比べる</summary>'
        f'<p class="sheet-mall-note" id="sheet-shipping-help-{key}">上記の購入セット数すべてを注文したときの送料合計（税込・円）を販売店で確認してください。送料無料と確認した場合は0円を入力。未入力は未確定です。数量が変わると入力をリセットします。</p>'
        '<div class="sheet-shipping-fields">'
        + "".join(
            f'<label>{label}の注文送料（円）<input type="text" inputmode="numeric" autocomplete="off" maxlength="7" data-sheet-shipping="{mall}" aria-describedby="sheet-shipping-help-{key}" placeholder="未入力"></label>'
            for mall, label in (("rakuten", "楽天市場"), ("yahoo", "Yahoo!ショッピング"))
        )
        + '</div><p class="sheet-shipping-result" data-sheet-shipping-result role="status"></p></details>'
    )


def render_spec_header(name, size, quantity, count, packs, image):
    figure = ""
    if image:
        figure = (f'<figure class="sheet-spec-figure"><img data-sheet-product-image src="{esc(image)}" '
                  'alt="楽天の掲載商品画像" width="128" height="128" loading="lazy" decoding="async">'
                  '<figcaption>楽天掲載画像<br>入数は商品表記で確認</figcaption></figure>')
    kind = "単袋" if packs == 1 else f"まとめ買い・{packs}パック"
    return (f'<header class="sheet-spec-header">{figure}<div class="sheet-spec-copy">'
            f'<p class="sheet-spec-kind">{esc(SIZES[size])} / {kind}</p>'
            f'<h3>{esc(name)} {esc(SIZES[size])} {esc(quantity)}</h3>'
            f'<p class="sheet-spec-quantity" aria-label="1セットの総枚数 {count*packs}枚">{count*packs}<small>枚 / 1セット</small></p>'
            '</div></header>')


def render(pairs, updated, group=None):
    cards = []
    jumps = []
    for product, offers in pairs:
        jan, size, count, family, source = product[:5]
        packs = product[5] if len(product) == 6 else 1
        key = jan if packs == 1 else f'{jan}-{packs}pack'
        quantity = f'{count}枚' if packs == 1 else f'{count}枚×{packs}パック（計{count*packs}枚）'
        if group and group != size:
            continue
        name = "デオシート しっかり超吸収 無香消臭" if family == "deo" else "ネオシーツ FX 薄型"
        a, b = offers
        diff = abs(a["price"] - b["price"])
        if diff:
            cheaper = "楽天市場" if a["price"] < b["price"] else "Yahoo!ショッピング"
            note = f"商品価格では{cheaper}が{diff:,}円低い"
        else:
            note = "商品価格は同額"
        card_id = f"sheet-spec-{key}"
        jumps.append(f'<a class="sheet-mall-jump" href="#{card_id}">{esc(name)} {esc(SIZES[size])} {esc(quantity)}</a>')
        cards.append(f'<article id="{card_id}" class="sheet-mall-pair" data-sheet-marketplace-jan="{jan}" data-sheet-mall-key="{key}" data-sheet-mall-packs="{packs}" data-sheet-mall-count="{count*packs}" data-sheet-mall-group="{size}">'
                     + render_spec_header(name, size, quantity, count, packs, a.get("image", ""))
                     + f'<p class="sheet-mall-note sheet-price-difference">{note}（送料差は未反映）</p><div class="sheet-mall-offers">'
                     + "".join(render_offer(o) for o in offers)
                     + '</div><p class="sheet-mall-plan" data-sheet-mall-plan hidden></p>'
                     + render_shipping_panel(key)
                     + f'<p class="sheet-mall-note">単袋JAN {jan} · <a href="{esc(source)}" rel="noopener" target="_blank">メーカー規格</a></p></article>')
    if not cards:
        return ""
    return (CSS + '<section class="section" id="sheet-marketplace" aria-labelledby="sheet-marketplace-heading">'
            '<h2 id="sheet-marketplace-heading">ペットシーツの商品別価格比較｜楽天・Yahoo!の単袋・まとめ買い</h2>'
            '<p>単袋JAN・サイズ・1パックの枚数・パック数を確認した同一販売規格のうち、取得できた各モールの商品価格最小の販売店を掲載します。</p>'
            '<p class="sheet-mall-note"><a href="#comparison-conditions">サイズ・1日の使用枚数・手持ち在庫を設定する</a>と、同じ商品で単袋とまとめ買いの30日分の購入代金・余りを比較できます。商品代金の比較に送料は含みません。各規格で両店舗の注文送料を入力すると、支払総額の試算もできます。</p>'
            '<nav aria-label="商品名・枚数別の比較へ移動" class="sheet-mall-jumps">'
            + "".join(jumps) + '</nav><div data-sheet-mall-summary hidden></div>'
            + "".join(cards) + f'<p class="sheet-mall-note">取得日時：{esc(updated)}。広告リンクを含みます。'
            '送料・配送地域・在庫・ポイント・クーポンは購入先で確認してください。送料が未確定の場合、支払総額の最安値は判定しません。既存の楽天単価ランキングとは別の比較です。</p>'
            f'<p class="sheet-mall-note">{CREDIT}</p></section>')


def inject(page, section):
    if not section:
        return page
    anchor = '<div class="condition-start" data-condition-start>'
    if page.count(anchor) != 1 or 'id="sheet-marketplace"' in page:
        raise ValueError("marketplace section anchor")
    # The ranking sits in a hidden-until-size-selection container. Keep this
    # separate comparison visible on arrival and make its deep link usable.
    nav = '<nav aria-label="このページでできること" class="results-bridge">'
    if page.count(nav) != 1 or page.count("</head>") != 1:
        raise ValueError("marketplace navigation anchor")
    page = page.replace(nav, nav + '<a class="text-link" href="#sheet-marketplace">楽天・Yahoo!で同じ商品を比較 →</a>', 1)
    page = page.replace("</head>", CSS + "</head>", 1)
    return page.replace(anchor, section.removeprefix(CSS) + anchor, 1)


def build_pairs(category):
    try:
        client = YahooShopping(os.getenv("YAHOO_APP_ID", ""), os.getenv("YAHOO_AFFILIATE_ID", ""))
        pairs = select_pairs(collect_exact(client, category, fetch_items), client)
    except Exception:
        # Network errors may include credentials. Never print them or reuse stale prices.
        print("Sheet marketplace unavailable; Rakuten comparison preserved.")
        return []
    try:
        products = tuple(p for p in PRODUCTS if any(jan == p[0] for jan, _ in PUBLIC_MULTIPACKS))
        packs = collect_multipacks(client, category, fetch_items, products=products)
        pairs.extend(select_pairs([(p+(n,), r, y) for p,n,r,y in packs
                                   if (p[0],n) in PUBLIC_MULTIPACKS], client))
    except Exception:
        print("Sheet multipack comparison unavailable; single-pack comparison preserved.")
    print("Sheet marketplace verified pairs:", len(pairs))
    return pairs
