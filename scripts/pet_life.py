"""Small, source-checked editorial collection; no medical advice or product ranking."""
from html import escape
from discovery import art

BASE = "https://stusaurus.github.io/pet-cost-jp/"
REVIEWED = "2026-12-02"
ARTICLES = (
    {
        "slug": "cat-cardboard-box", "species": "猫", "theme": "行動の豆知識", "art": "entry-cat",
        "title": "猫はなぜ段ボール箱に入りたがるの？",
        "lead": "届いた荷物を出した途端、空いた箱にすっぽり。猫にとって箱は、安心して休んだり遊んだりできる場所のひとつです。",
        "sections": [
            ("箱の中で、ひと休み", "周りから姿を隠せる場所は、猫が落ち着いて休むための選択肢になります。箱に入るのは、いつも不安だからというわけではありません。"),
            ("小さな探検基地", "見慣れない箱は探索の対象にもなります。隠れたところからおもちゃを狙うなど、遊びにも使えます。箱を選ぶかどうかは、その子に任せましょう。"),
            ("今日できる工夫", "清潔で安定した空箱を、出入りしやすく静かな場所に置きます。テープやひも、金具などは取り除き、食事やトイレとは離します。箱に無理に入れず、自由に出られるようにします。捨てる前には中に猫がいないか確認してください。"),
            ("いつもと違うとき", "急に隠れる時間が増えた場合は、ストレスや体調不良の可能性もあります。行動だけで原因を決めつけず、獣医師に相談してください。"),
        ],
        "sources": [("Cats Protection – Cats hiding", "https://www.cats.org.uk/help-and-advice/cat-behaviour/cats-hiding"), ("Cats Protection – Preparing your home for a cat", "https://www.cats.org.uk/help-and-advice/getting-a-cat/preparing-for-a-cat")],
        "related": "cat-toys", "related_label": "猫のおもちゃを遊び方から探す",
    },
    {
        "slug": "dog-find-toy", "species": "犬", "theme": "一緒に遊ぶ", "art": "entry-dog",
        "title": "雨の日は、おもちゃ探し。犬と楽しむ室内遊び",
        "lead": "お気に入りのおもちゃがひとつあれば、おうちでも小さな探検ができます。見つけたときの反応を楽しむ遊びです。",
        "sections": [
            ("見えるところから始めよう", "普段から好きなおもちゃを見せて、手が届く安全な場所に置きます。犬が自分で近づいたら、穏やかに褒めます。無理に取らせたり、取り上げたりしません。"),
            ("少しだけ難しくする", "楽しそうなら、家具の手前など、簡単に見つけられる場所へ少しずつ変えます。狭い隙間や高い場所、誤飲のおそれがあるものの近くには隠しません。見つからなければ、すぐにヒントを出して簡単に戻します。"),
            ("安全に楽しむために", "滑りにくい床で、体格に合った傷みのないおもちゃを使い、飼い主が見守ります。犬が疲れたり興味を失ったりしたら終了。痛みや体調の変化があるときは遊びを強制せず、必要に応じて獣医師へ相談してください。"),
            ("遊びの後は、のんびり", "室内遊びは、犬の年齢や健康状態に合った普段の運動や休息を置き換えるものではありません。遊びを終えたら自由に休める時間を作ります。"),
        ],
        "sources": [("Blue Cross – Indoor games for dogs", "https://www.bluecross.org.uk/advice/dog/indoor-games-for-dogs"), ("Blue Cross – Scent work for dogs", "https://www.bluecross.org.uk/advice/dog/behaviour-and-training/scent-work-for-dogs")],
        "related": "dog-toys", "related_label": "犬のおもちゃを遊び方から探す",
    },
)
STYLE = """
.pet-life-section{min-width:0;max-width:100%;margin:28px 0;padding:22px;border:1px solid #deddd0;border-radius:20px;background:#faf8f1}
.pet-life-section h2,.pet-life-article h1,.pet-life-index h1{color:#334c40}
.pet-life-kicker{font-size:12px;font-weight:700;letter-spacing:.08em;color:#53654b;margin:0 0 8px}
.pet-life-cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.pet-life-card{min-width:0;display:block;background:white;color:#304737;border:1px solid #e0e2d8;border-radius:14px;overflow:hidden;text-decoration:none}
.pet-life-card img{min-width:0;max-width:100%;width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;display:block}
.pet-life-card-copy{min-width:0;padding:14px;display:block;overflow-wrap:anywhere}
.pet-life-card-copy strong{display:block;font-size:18px;line-height:1.55;margin:8px 0}
.pet-life-card-copy small{display:block;color:#576859;font-size:12px;line-height:1.65}
.pet-life-link{display:inline-flex;align-items:center;min-height:44px;color:#304d3c;text-decoration:underline;text-underline-offset:4px}
.pet-life-card:focus-visible,.pet-life-link:focus-visible{outline:3px solid #406a50;outline-offset:3px}
.pet-life-article,.pet-life-index{min-width:0;max-width:850px;margin:20px auto 40px}
.pet-life-article h1,.pet-life-index h1{font-size:clamp(25px,4.3vw,40px);line-height:1.4;overflow-wrap:anywhere}
.pet-life-article .pet-life-hero{display:block;width:100%;max-width:420px;height:auto;margin:20px auto;border-radius:20px}
.pet-life-article p{line-height:1.95;overflow-wrap:anywhere}
.pet-life-article section{margin:26px 0}
.pet-life-article h2{font-size:21px;line-height:1.5;color:#344e3e;border-left:4px solid #93aa8f;padding-left:12px}
.pet-life-sources{padding:16px;background:#f4f4ee;border-radius:12px}
.pet-life-sources a{overflow-wrap:anywhere}
.pet-life-article .pet-life-related{padding:18px;background:#f4f0e3;border-radius:14px}
@media(max-width:560px){.pet-life-section{padding:14px}.pet-life-cards{grid-template-columns:1fr}.pet-life-card{display:grid;grid-template-columns:100px minmax(0,1fr);align-items:center}.pet-life-card img{height:100%;min-height:100px;aspect-ratio:auto}.pet-life-card-copy{padding:10px}.pet-life-card-copy strong{font-size:15px}}
"""
def e(value):
    return escape(str(value), quote=True)

def article_path(article):
    return "life/" + article["slug"] + "/"

def cards(exclude=None):
    return '<div class="pet-life-cards">' + "".join(
        f'<a class="pet-life-card" href="{BASE}{article_path(a)}" data-life-article="{e(a["slug"])}">'
        + art(a["art"]) + f'<span class="pet-life-card-copy"><small>{e(a["species"])}との暮らし / {e(a["theme"])}</small>'
        f'<strong>{e(a["title"])}</strong><small>読み物を読む →</small></span></a>' for a in ARTICLES if a['slug'] != exclude
    ) + '</div>'

def homepage_section():
    return ('<section class="pet-life-section" id="pet-life" aria-labelledby="pet-life-heading">'
            '<p class="pet-life-kicker">うちの子との毎日</p><h2 id="pet-life-heading">読む、知る、一緒に楽しむ。</h2>'
            '<p>買い物がない日にも。犬と猫の小さな発見を集めました。</p>'
            + cards() + f'<a class="pet-life-link" href="{BASE}life/">暮らしの読み物をすべて見る →</a></section>')

def index_body():
    return ('<main id="main" class="main wrap"><div class="pet-life-index">'
            f'<a class="pet-life-link" href="{BASE}">ホームへ</a><p class="pet-life-kicker">犬と猫との暮らし</p>'
            '<h1>うちの子との毎日</h1><p>身近な行動の理由や、今日できる遊びを紹介します。</p>'
            + cards() + f'<a class="pet-life-link" href="{BASE}#categories">いつもの用品の価格比較へ →</a></div></main>')

def article_body(a):
    sources = "".join(f'<li><a href="{e(url)}" rel="noopener" target="_blank">{e(label)}</a></li>' for label,url in a["sources"])
    sections = "".join(f'<section><h2>{e(title)}</h2><p>{e(body)}</p></section>' for title,body in a["sections"])
    return (f'<main id="main" class="main wrap"><article class="pet-life-article">'
            f'<a class="pet-life-link" href="{BASE}life/">暮らしの読み物一覧へ</a>'
            f'<p class="pet-life-kicker">{e(a["species"])}との暮らし / {e(a["theme"])}</p><h1>{e(a["title"])}</h1>'
            f'<p>{e(a["lead"])}</p>' + art(a["art"],"pet-life-hero") + sections
            + f'<section class="pet-life-sources"><h2>参考情報</h2><p>編集時の確認日：{REVIEWED}。一般的な情報であり、個別の診断や治療の助言ではありません。</p><ul>{sources}</ul></section>'
            f'<section class="pet-life-related"><h2>必要なときだけ、用品選びも</h2><p>新しく買う必要はありません。買い替えを検討する場合は、商品の安全条件・仕様を確認してください。</p><a class="pet-life-link" href="{BASE}categories/{e(a["related"])}/">{e(a["related_label"])} →</a></section>'
            '<section><h2>ほかの暮らしの読み物</h2>' + cards(a['slug']) + '</section></article></main>')
