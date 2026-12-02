"""Fresh system toilet sheet comparison; keep compatibility and variant labels distinct."""
import os
from common.system_sheet_marketplace import collect_exact
from common.rakuten import fetch_items
from common.yahoo_shopping import YahooShopping
from sheet_marketplace_ui import CSS, CREDIT, esc, offer, render_offer

CATEGORY_ID = "system-toilet-sheets"
GROUPS = {"deotoilet": "デオトイレ", "nyantomo": "ニャンとも清潔トイレ"}
STYLE = CSS.replace("sheet-marketplace", "system-sheet-marketplace").replace("</style>", """
#system-sheet-marketplace{background:#eff6f5;border-color:#c4dad8}
#system-sheet-marketplace [data-system-sheet-series]{margin-top:18px}
#system-sheet-marketplace .system-series-heading{font-size:18px;line-height:1.5;color:#285b58;border-bottom:2px solid #afcfca;padding:8px 0}
#system-sheet-marketplace .sheet-spec-header{border-color:#dbe9e7}
#system-sheet-marketplace .sheet-spec-kind{color:#326763}
#system-sheet-marketplace .sheet-spec-quantity,#system-sheet-marketplace .sheet-mall-offer p.sheet-mall-price{color:#214f4c}
#system-sheet-marketplace .sheet-mall-pair,#system-sheet-marketplace .sheet-mall-offer{border-color:#d1e2df}
#system-sheet-marketplace .sheet-mall-offer{background:#f7fbfa}
#system-sheet-marketplace .sheet-price-difference{background:#e6f1ee;border-left-color:#50847e}
</style>""")


def select_pairs(rows, client):
    pairs = []
    for product, r, y in rows:
        jan, group, count, multi, source, _ = product
        # Shared offer renderer needs a five-field single-pack spec.
        spec = (jan, group, count, "system", source)
        offers = [[o for row in source_rows if (o := offer(mall, row, spec, client))]
                  for mall, source_rows in (("rakuten", r), ("yahoo", y))]
        if all(offers):
            pairs.append((product, [min(items, key=lambda o: (o["price"], not o["free"], o["shop"], o["url"])) for items in offers]))
    return pairs


def render_system_header(label, series, variant, count, image):
    figure = ""
    if image:
        figure = (f'<figure class="sheet-spec-figure"><img data-system-product-image src="{esc(image)}" '
                  'alt="楽天の掲載商品画像" width="128" height="128" loading="lazy" decoding="async">'
                  '<figcaption>楽天掲載画像<br>対応・枚数は商品表記で確認</figcaption></figure>')
    return (f'<header class="sheet-spec-header">{figure}<div class="sheet-spec-copy">'
            f'<p class="sheet-spec-kind">{esc(label)}用 / {esc(variant)}</p>'
            f'<h3>{esc(label)} {esc(series)} {esc(variant)} {count}枚</h3>'
            f'<p class="sheet-spec-quantity" aria-label="1セットの総枚数 {count}枚">{count}<small>枚 / 1セット</small></p>'
            '</div></header>')


def render(pairs, updated):
    if not pairs:
        return ""
    sections = []
    for group, label in GROUPS.items():
        cards = []
        for product, offers in pairs:
            jan, compatible, count, multi, source, _ = product
            if compatible != group:
                continue
            variant = "複数ねこ用" if multi else "標準"
            a, b = offers
            diff = abs(a["price"] - b["price"])
            cheaper = "楽天市場" if a["price"] < b["price"] else "Yahoo!ショッピング"
            note = f"商品価格では{cheaper}が{diff:,}円低い" if diff else "商品価格は同額"
            series = "消臭・抗菌シート" if group == "deotoilet" else "脱臭・抗菌シート"
            cards.append(
                f'<article class="sheet-mall-pair" data-system-sheet-jan="{jan}" data-system-sheet-group="{group}" '
                f'data-system-sheet-count="{count}" data-system-sheet-variant="{"multi" if multi else "standard"}">'
                + render_system_header(label, series, variant, count, a.get("image", ""))
                + f'<p class="sheet-mall-note sheet-price-difference">{note}（送料差は未反映）</p><div class="sheet-mall-offers">'
                + "".join(render_offer(o, CATEGORY_ID) for o in offers)
                + f'</div><p class="sheet-mall-note">JAN {jan} · <a href="{esc(source)}" rel="noopener" target="_blank">メーカー規格</a></p></article>')
        if cards:
            sections.append(f'<section aria-label="{label}" data-system-sheet-series="{group}"><h3 class="system-series-heading">{label}用の比較</h3>'
                            + "".join(cards) + '</section>')
    if not sections:
        return ""
    return (STYLE + '<section class="section" id="system-sheet-marketplace" aria-labelledby="system-sheet-marketplace-heading">'
            '<h2 id="system-sheet-marketplace-heading">猫用システムトイレシートを楽天・Yahoo!で比較</h2>'
            '<p>本体に対応するシリーズを先に確認してください。標準と複数ねこ用は別の規格です。'
            '同一JAN・同一枚数の純正シートについて、取得できた各モールの商品価格最小の販売店を掲載します。'
            '交換頻度や吸収性能が異なる商品の優劣は判定しません。</p>'
            + "".join(sections) + f'<p class="sheet-mall-note">取得日時：{esc(updated)}。広告リンクを含みます。'
            '配送先別送料・在庫・ポイント・クーポンは販売店で確認してください。支払総額の最安値は未判定です。</p>'
            f'<p class="sheet-mall-note">{CREDIT}</p></section>')


def inject(page, section):
    if not section:
        return page
    anchor = '<div class="condition-start" data-condition-start>'
    nav = '<nav aria-label="このページでできること" class="results-bridge">'
    if page.count(anchor) != 1 or page.count(nav) != 1 or page.count("</head>") != 1 or 'id="system-sheet-marketplace"' in page:
        raise ValueError("system sheet marketplace anchors")
    page = page.replace(nav, nav + '<a class="text-link" href="#system-sheet-marketplace">楽天・Yahoo!で同じシートを比較 →</a>', 1)
    return page.replace("</head>", STYLE + "</head>", 1).replace(anchor, section.removeprefix(STYLE) + anchor, 1)


def build_pairs(category):
    try:
        client = YahooShopping(os.getenv("YAHOO_APP_ID", ""), os.getenv("YAHOO_AFFILIATE_ID", ""))
        pairs = select_pairs(collect_exact(client, category, fetch_items), client)
    except Exception:
        print("System sheet marketplace unavailable; existing ranking preserved.")
        return []
    print("System sheet marketplace verified pairs:", len(pairs))
    return pairs
