"""Fresh same-JAN cat litter comparison, independent of Rakuten ranking."""
import os
from common.litter_marketplace import collect_exact, collect_multipacks, PUBLIC_CANDIDATES
from common.rakuten import fetch_items
from common.yahoo_shopping import YahooShopping
from sheet_marketplace_ui import CSS, CREDIT, esc, offer

STYLE = CSS.replace("sheet-marketplace", "litter-marketplace").replace("</style>", """
#litter-marketplace{background:#faf6ee;border-color:#dfd4bf}
#litter-marketplace .sheet-spec-header{border-color:#e7ddce}
#litter-marketplace .sheet-spec-kind{color:#73583d}
#litter-marketplace .sheet-spec-quantity,#litter-marketplace .sheet-mall-offer p.sheet-mall-price{color:#56412e}
#litter-marketplace .sheet-mall-pair,#litter-marketplace .sheet-mall-offer{border-color:#e1d8ca}
#litter-marketplace .sheet-mall-offer{background:#fdfbf7}
#litter-marketplace .sheet-price-difference{background:#f5eddf;border-left-color:#967550}
#litter-marketplace [data-litter-shipping-panel]{margin:12px 0 0;border-top:1px solid #e1d8ca;padding-top:8px}
#litter-marketplace [data-litter-shipping-panel] summary{cursor:pointer;min-height:44px;align-content:center;font-weight:700;color:#56412e}
#litter-marketplace [data-litter-shipping-panel] input{min-height:44px}
#litter-marketplace .litter-discovery{margin:16px 0 20px;padding:12px;border:1px solid #e1d8ca;border-radius:12px;background:#fffdf9}
#litter-marketplace .litter-discovery h3{font-size:16px;margin:0 0 4px;color:#56412e}
#litter-marketplace .litter-discovery p{font-size:12px;line-height:1.5;margin:0 0 8px}
#litter-marketplace .litter-material-index{border:1px solid #e1d8ca;border-radius:8px;background:white;margin:6px 0}
#litter-marketplace .litter-material-index summary{cursor:pointer;display:flex;align-items:center;gap:8px;padding:8px 10px;min-height:48px;color:#56412e;box-sizing:border-box;list-style:none;font-size:14px}
#litter-marketplace .litter-material-index summary::-webkit-details-marker{display:none}
#litter-marketplace .litter-material-index summary span{margin-left:auto;font-size:12px;color:#73583d}
#litter-marketplace .litter-material-index summary::after{content:"+";font-size:18px;font-weight:500;line-height:1}
#litter-marketplace .litter-material-index[open] summary::after{content:"−"}
#litter-marketplace .litter-material-index summary:focus-visible{outline:2px solid #73583d;outline-offset:2px}
#litter-marketplace .litter-material-index[open] .litter-discovery-grid{padding:0 8px 8px}
#litter-marketplace .litter-discovery-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr));gap:6px}
#litter-marketplace .litter-discovery-link{display:flex;align-items:center;justify-content:space-between;gap:8px;min-height:52px;padding:8px 10px;border:1px solid #e1d8ca;border-radius:8px;color:#56412e;background:white;text-decoration:none;overflow-wrap:anywhere}
#litter-marketplace .litter-discovery-link:focus-visible{outline:2px solid #73583d;outline-offset:2px}
#litter-marketplace .litter-discovery-link strong{display:block;font-size:13px;line-height:1.4}
#litter-marketplace .litter-discovery-link small{display:block;font-size:11px;color:#73583d;line-height:1.5}
#litter-marketplace .litter-discovery-link span[aria-hidden]{flex:none;font-size:16px}
#litter-marketplace .sheet-mall-pair{scroll-margin-top:100px}
@media(max-width:399px){#litter-marketplace .litter-discovery{padding:8px}}
</style>""")
MATERIAL = {"paper": "紙系", "okara": "おから系", "wood": "木系", "mineral": "鉱物系"}


def select_pairs(rows, client):
    pairs = []
    for product, rakuten, yahoo in rows:
        jan, label, liters, group, _, _, source, _ = product[:8]
        packs = product[8] if len(product) == 9 else 1
        item_id = jan if packs == 1 else f'{jan}-{packs}pack'
        spec = (item_id, group, liters*packs, "", source)
        offers = [[o for row in source_rows if (o := offer(mall, row, spec, client))]
                  for mall, source_rows in (("rakuten", rakuten), ("yahoo", yahoo))]
        if all(offers):
            pairs.append((product, [min(items, key=lambda o: (o["price"], not o["free"], o["shop"], o["url"])) for items in offers]))
    return pairs


def render_offer(o):
    mall = o["mall"]
    label = "楽天市場" if mall == "rakuten" else "Yahoo!ショッピング"
    price, liters = o["price"], o["count"]
    shipping = "送料無料表示（地域条件は要確認）" if o["free"] else "送料・条件は販売店で確認"
    return (f'<div class="sheet-mall-offer" data-litter-mall-price="{price}"><h4>{label}</h4><p>{esc(o["shop"])}</p>'
            f'<p class="sheet-mall-price">{price:,}円</p><p>商品価格の1L単価 {price/liters:,.1f}円</p>'
            f'<p>送料：{shipping}</p><p data-litter-mall-total hidden></p>'
            f'<a data-affiliate-link data-merchant="{mall}" data-category-id="cat-litter" '
            f'data-item-id="{esc(o["jan"])}" data-item-name="{esc(o["name"])}" data-metric="per_liter" '
            f'data-unit-price="{price/liters:.4f}" data-position="1" data-conversion-source="marketplace_comparison" '
            f'href="{esc(o["url"])}" target="_blank" rel="nofollow sponsored noopener">{label}で確認</a></div>')


def render_litter_header(label, title, material, liters, packs, image):
    figure = ""
    if image:
        figure = (f'<figure class="sheet-spec-figure"><img data-litter-product-image src="{esc(image)}" '
                  'alt="楽天の掲載商品画像" width="128" height="128" loading="lazy" decoding="async">'
                  '<figcaption>楽天掲載画像<br>袋数は商品表記で確認</figcaption></figure>')
    kind = "1袋" if packs == 1 else f"まとめ買い・{packs}袋"
    volume = f"{liters*packs:g}"
    return (f'<header class="sheet-spec-header">{figure}<div class="sheet-spec-copy">'
            f'<p class="sheet-spec-kind">{esc(MATERIAL[material])} / {kind}</p>'
            f'<h3>{esc(label)} {esc(title)}</h3>'
            f'<p class="sheet-spec-quantity" aria-label="1セットの総容量 {volume}L">{volume}<small>L / 1セット</small></p>'
            '</div></header>')


def render(pairs, updated, group=None):
    cards = []
    jumps = {material: [] for material in MATERIAL}
    for product, offers in pairs:
        jan, label, liters, material, _, _, source, _ = product[:8]
        packs = product[8] if len(product) == 9 else 1
        key = jan if packs == 1 else f'{jan}-{packs}pack'
        title = f'{liters:g}L（{MATERIAL[material]}・1袋）' if packs == 1 else f'{liters:g}L×{packs}袋（{MATERIAL[material]}・計{liters*packs:g}L）'
        if group and group != material:
            continue
        a, b = offers
        diff = abs(a["price"] - b["price"])
        note = "商品価格は同額" if not diff else f'商品価格では{"楽天市場" if a["price"] < b["price"] else "Yahoo!ショッピング"}が{diff:,}円低い'
        card_id = f"litter-spec-{key}"
        detail = f"{MATERIAL[material]}・{liters:g}L" + ("・1袋" if packs == 1 else f"×{packs}袋・計{liters*packs:g}L")
        jumps[material].append(f'<a class="litter-discovery-link" data-litter-jump-group="{material}" href="#{card_id}">'
                     f'<span><strong>{esc(label)}</strong><small>{esc(detail)}</small></span><span aria-hidden="true">→</span></a>')
        cards.append(f'<article id="{card_id}" class="sheet-mall-pair" data-litter-marketplace-jan="{jan}" data-litter-mall-key="{key}" data-litter-mall-packs="{packs}" data-litter-mall-liters="{liters*packs:g}" data-litter-mall-group="{material}">'
                     + render_litter_header(label, title, material, liters, packs, a.get("image", ""))
                     + f'<p class="sheet-mall-note sheet-price-difference">{note}（送料差は未反映）</p><p data-litter-mall-plan hidden></p>'
                     '<div class="sheet-mall-offers">' + "".join(render_offer(o) for o in offers)
                     + '</div><details data-litter-shipping-panel hidden><summary>送料を含めて比較する（任意）</summary>'
                     '<p class="sheet-mall-note">上の必要購入数（袋またはセット）を注文した場合の、各販売店で確認した注文全体の送料を入力してください。送料無料を確認した場合は0円。未確認なら空欄のままにしてください。購入数が変わると入力をリセットします。</p>'
                     '<div class="sheet-mall-offers">'
                     '<label>楽天の注文送料（円）<input class="input" style="width:100%;min-width:0;box-sizing:border-box" type="text" inputmode="numeric" autocomplete="off" maxlength="7" data-litter-shipping="rakuten" placeholder="未確認"></label>'
                     '<label>Yahoo!の注文送料（円）<input class="input" style="width:100%;min-width:0;box-sizing:border-box" type="text" inputmode="numeric" autocomplete="off" maxlength="7" data-litter-shipping="yahoo" placeholder="未確認"></label>'
                     '</div><p class="sheet-mall-note" data-litter-shipping-result role="status" aria-live="polite"></p></details>'
                     + f'<p class="sheet-mall-note">単袋JAN {jan} · <a href="{esc(source)}" rel="noopener" target="_blank">メーカー規格</a></p></article>')
    if not cards:
        return ""
    index_groups = []
    for material, links in jumps.items():
        if not links:
            continue
        opened = " open" if group == material else ""
        index_groups.append(
            f'<details class="litter-material-index" data-litter-index-group="{material}"{opened}>'
            f'<summary><strong>{esc(MATERIAL[material])}</strong><span>{len(links)}規格</span></summary>'
            '<div class="litter-discovery-grid">' + "".join(links) + '</div></details>')
    return ('<section class="section" id="litter-marketplace" aria-labelledby="litter-marketplace-heading">'
            '<h2 id="litter-marketplace-heading">同じ猫砂を楽天・Yahoo!で比較</h2>'
            '<p>単袋JAN・1袋の容量・販売袋数を確認した同一販売規格ごとに、取得できた各モールの商品価格最小の販売店です。'
            '素材やトイレ方式が異なる商品への買い替えを推奨するものではありません。</p>'
            '<p class="sheet-mall-note"><a class="text-link" href="#litter-marketplace-usage">月間使用量を入力・変更</a>すると、各商品の30日分の必要袋数・セット数・余る量・商品代金も比較できます。</p>'
            '<p data-litter-marketplace-empty hidden>選んだ素材には現在、同一JANの両モール比較がありません。</p>'
            '<nav class="litter-discovery" data-litter-discovery aria-labelledby="litter-discovery-heading">'
            '<h3 id="litter-discovery-heading">いつもの猫砂を探す</h3>'
            '<p>素材を開くと、商品名・容量・袋数から価格比較へ移動できます。</p>'
            + "".join(index_groups) + '</nav>'
            + "".join(cards) + f'<p class="sheet-mall-note">取得日時：{esc(updated)}。広告リンクを含みます。'
            '表示の商品代金に送料・ポイント・クーポンは加算・反映していません。任意の送料入力による試算は、表示中の2販売店のみが対象です。'
            '複数袋注文時の送料・在庫・注文上限は販売店で確認してください。既存の楽天単価ランキングとは別の比較です。</p>'
            f'<p class="sheet-mall-note">{CREDIT}</p></section>')


def inject(page, section):
    if not section:
        return page
    anchor = '<div class="condition-start" data-condition-start>'
    nav = '<nav aria-label="このページでできること" class="results-bridge">'
    panel = '<details class="usage-panel" data-usage-panel hidden>'
    if any(page.count(x) != 1 for x in (anchor, nav, panel, "</head>")) or 'id="litter-marketplace"' in page:
        raise ValueError("litter marketplace anchors")
    page = page.replace(nav, nav + '<a class="text-link" href="#litter-marketplace">楽天・Yahoo!で同じ猫砂を比較 →</a>', 1)
    page = page.replace(panel, '<details class="usage-panel" id="litter-marketplace-usage" data-usage-panel open>', 1)
    page = page.replace("</head>", STYLE + "</head>", 1)
    return page.replace(anchor, section + anchor, 1)


def build_pairs(category):
    try:
        client = YahooShopping(os.getenv("YAHOO_APP_ID", ""), os.getenv("YAHOO_AFFILIATE_ID", ""))
        pairs = select_pairs(collect_exact(client, category, fetch_items), client)
    except Exception:
        print("Cat litter marketplace unavailable; Rakuten comparison preserved.")
        return []
    # Multipack retrieval failure must not remove the existing single-bag comparison.
    try:
        packs = collect_multipacks(client, category, fetch_items)
        pairs.extend(select_pairs([(p+(n,), r, y) for p,n,r,y in packs], client))
    except Exception:
        print("Cat litter multipack comparison unavailable; single-bag comparison preserved.")
    # The additional single-bag candidates are isolated from the established eight specs.
    try:
        pairs.extend(select_pairs(collect_exact(client, category, fetch_items, products=PUBLIC_CANDIDATES), client))
    except Exception:
        print("Additional cat litter comparison unavailable; existing comparison preserved.")
    print("Cat litter marketplace verified pairs:", len(pairs))
    return pairs
