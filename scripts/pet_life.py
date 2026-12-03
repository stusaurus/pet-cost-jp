"""Small, source-checked editorial collection; no medical advice or product ranking."""
from html import escape

BASE = "https://stusaurus.github.io/pet-cost-jp/"
REVIEWED = "2026-12-02"
ARTICLES = (
    {
        "slug": "cat-cardboard-box", "species": "猫", "theme": "行動の豆知識", "art": "cat-cardboard-box",
        "title": "猫はなぜ段ボール箱に入りたがるの？",
        "lead": "届いた荷物を出した途端、空いた箱にすっぽり。猫にとって箱は、安心して休んだり遊んだりできる場所のひとつです。",
        "sections": [
            ("箱の中で、ひと休み", "周りから姿を隠せる場所は、猫が落ち着いて休むための選択肢になります。箱に入るのは、いつも不安だからというわけではありません。"),
            ("小さな探検基地", "見慣れない箱は探索の対象にもなります。隠れたところからおもちゃを狙うなど、遊びにも使えます。箱を選ぶかどうかは、その子に任せましょう。"),
            ("今日できる工夫", "清潔で安定した空箱を、出入りしやすく静かな場所に置きます。テープやひも、金具などは取り除き、食事やトイレとは離します。箱に無理に入れず、自由に出られるようにします。捨てる前には中に猫がいないか確認してください。"),
            ("いつもと違うとき", "急に隠れる時間が増えた場合は、ストレスや体調不良の可能性もあります。行動だけで原因を決めつけず、獣医師に相談してください。"),
        ],
        "sources": [("Cats Protection – Cats hiding", "https://www.cats.org.uk/help-and-advice/cat-behaviour/cats-hiding"), ("Cats Protection – Preparing your home for a cat", "https://www.cats.org.uk/adopt-a-cat/preparing-for-a-cat")],
        "related": "cat-toys", "related_label": "猫のおもちゃを遊び方から探す",
    },
    {
        "slug": "dog-find-toy", "species": "犬", "theme": "一緒に遊ぶ", "art": "dog-find-toy",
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
    {
        "slug": "cat-litter-room", "species": "猫", "theme": "暮らしの工夫", "art": "cat-litter-room",
        "title": "猫のトイレ、どこに置く？ 落ち着ける場所を考えよう",
        "lead": "部屋のすみ、廊下、洗面所。掃除しやすい場所が、猫にとっても心地よいとは限りません。今あるトイレから暮らしを見直してみましょう。",
        "sections": [
            ("静かな場所を選ぶ", "洗濯機の音や頻繁に人が通る場所を避け、猫がいつでも近づける落ち着いた場所を探しましょう。出入りを妨げるものがないかも確認します。"),
            ("食事と休息の場所から離す", "食器や水入れ、寝床とは場所を分けます。複数のトイレを用意するなら、横に並べるだけでなく別々の場所に置く方法も考えましょう。"),
            ("今あるトイレを気持ちよく", "排泄物をこまめに取り除き、用品の説明に沿って清潔に保ちます。トイレの種類を変えるときは、今のものを急に撤去せず、猫が選べるようにしましょう。"),
            ("いつもと違う様子は見逃さない", "急な排泄行動の変化、血尿、排尿時の痛みがあれば速やかに獣医師へ相談してください。尿が出ない、尿路閉塞が疑われる場合は緊急です。すぐに動物病院へ連絡し受診してください。環境の見直しは診察の代わりにはなりません。"),
        ],
        "checklist": [("静か", "大きな音や人の往来が少ない"), ("出入り自由", "猫が自分で近づき、離れられる"), ("場所を分ける", "食事・水・寝床から離れている"), ("清潔に", "排泄物をこまめに取り除ける")],
        "sources": [("Cats Protection – Cats & Toileting", "https://www.cats.org.uk/help-and-advice/cat-behaviour/toileting"), ("Cats Protection – Urinary Problems in Cats", "https://www.cats.org.uk/help-and-advice/health/urinary-problems")],
        "related": "cat-litter", "related_label": "いつもの猫砂の価格を比べる",
    },
    {
        "slug": "cat-slow-blink", "species": "猫", "theme": "行動の豆知識", "art": "cat-slow-blink", "reviewed": "2026-12-03",
        "title": "猫がゆっくりまばたきするのは、どんな気持ち？",
        "lead": "ふと目が合ったとき、ゆっくり目を細める猫。何気ない仕草に、猫と人とのコミュニケーションの手がかりが隠れています。",
        "sections": [
            ("小さな目の動きに注目", "目をゆっくり細めて開く仕草は、人と猫の穏やかなやり取りの一つかもしれません。2020年の研究では、人がゆっくりまばたきした場合に、猫も目を細める動きが増えました。"),
            ("まばたきだけで気持ちは決まらない", "リラックスしているときだけでなく、緊張している場面でも見られることがあります。耳や体の姿勢、周囲の状況も一緒に見ましょう。"),
            ("今日、そっと試してみる", "猫が落ち着いていて自分からこちらを見たら、目を優しく細めてから視線を外してみましょう。近づいたり、じっと見つめ続けたりせず、猫が離れる自由を残します。反応がなくても、信頼されていないと考える必要はありません。"),
            ("目の変化には気をつけて", "片目を閉じ続ける、まばたきが急に増えるなど、普段と異なる様子があれば獣医師に相談してください。気持ちを表す仕草だと決めつけないことが大切です。"),
        ],
        "sources": [("Humphrey et al. (2020), Scientific Reports", "https://www.nature.com/articles/s41598-020-73426-0"), ("Cats Protection – Why do cats slow blink?", "https://www.cats.org.uk/cats-blog/why-do-cats-slow-blink")],
    },
    {
        "slug": "dog-sniff-walk", "species": "犬", "theme": "行動の豆知識", "art": "dog-sniff-walk", "reviewed": "2026-12-03",
        "title": "犬が散歩で立ち止まるのはなぜ？ においを楽しむ散歩",
        "lead": "いつもの道なのに、同じ場所を何度もくんくん。犬にとって散歩は、足を動かすだけでなく、鼻で周りを探る時間でもあります。",
        "sections": [
            ("鼻で読む、いつもの道", "犬はにおいから周囲の情報を集めます。人には見慣れた風景でも、犬には嗅いで確かめたいものがあるかもしれません。"),
            ("急がない時間をつくる", "交通や周囲の人に注意しながら、安全な場所で犬が立ち止まり、自分のペースでにおいを嗅ぐ時間をとってみましょう。無理に興味を引き出す必要はありません。"),
            ("安全を守るのは飼い主", "リードをつけ、車道や危険物、拾い食いにつながるものには近づけないようにします。立入禁止の場所には入らず、ほかの人や犬にも配慮しましょう。"),
            ("その子に合った散歩を", "散歩の楽しみ方や運動量は個体や体調によって違います。におい嗅ぎだけで必要な運動を満たせるとは限りません。急に歩けなくなるなど体調に変化があれば獣医師へ相談してください。"),
        ],
        "sources": [("Blue Cross – Enrichment for dogs", "https://www.bluecross.org.uk/advice/dog/enrichment-for-dogs"), ("Blue Cross – Keeping walks on a lead fun", "https://www.bluecross.org.uk/advice/dog/behaviour-and-training/life-on-a-lead")],
    },
    {
        "slug": "cat-winter-rest", "species": "猫", "theme": "季節の暮らし", "art": "cat-winter-rest", "reviewed": "2026-12-03",
        "title": "冬の猫が丸くなる理由と、暖かい居場所づくり",
        "lead": "冷え込む朝、毛布の上で小さく丸くなる猫。冬の過ごし方を観察しながら、今ある寝床を見直してみませんか。",
        "sections": [
            ("丸くなって、ひと休み", "猫が寒いときに体を丸めるのは、体温を保つための行動の一つです。普段どおり元気に過ごしているか、ほかの様子も見守りましょう。"),
            ("風が通り抜けない寝床を", "乾いた毛布を敷いた寝床を、すきま風が当たりにくい場所に置きます。猫がいつでも出入りできるようにして、好みの場所を選べるようにしましょう。"),
            ("暖房との距離も大切", "熱い暖房器具に直接触れないようにし、暖かい場所から離れる自由を残します。子猫や高齢の猫、病気のある猫は寒さへの配慮が特に必要な場合があります。"),
            ("いつもと違う様子があれば", "震えやぐったりした様子などがあれば、寒さだけが原因と決めつけず、速やかに獣医師へ連絡してください。低体温が疑われる場合は緊急の受診が必要です。"),
        ],
        "sources": [("Cats Protection – Do cats feel cold?", "https://www.cats.org.uk/cats-blog/do-cats-feel-cold"), ("Cats Protection – How to keep cats safe in cold weather", "https://www.cats.org.uk/mediacentre/pressreleases/how-to-keep-cats-safe-in-cold-weather")],
    },
    {
        "slug": "dog-winter-walk", "species": "犬", "theme": "季節の暮らし", "art": "dog-winter-walk", "reviewed": "2026-12-03",
        "title": "寒い日の犬の散歩。出かける前と帰宅後の小さな工夫",
        "lead": "冬の散歩には、澄んだ空気やいつもと違う景色があります。寒さや路面の状況に合わせ、愛犬と無理なく楽しみましょう。",
        "sections": [
            ("その日の天気と愛犬の様子を見る", "寒さの感じ方には個体差があります。路面の凍結や強風などの危険を確認し、無理のない時間と道を選びましょう。短い毛の犬や高齢の犬などは寒さに弱い場合があります。"),
            ("明るく安全な道を選ぶ", "日が短い季節には、明るい時間帯や照明のある道を選び、リードを使用します。雪や氷で滑りやすい場所、凍った池には近づかないようにしましょう。"),
            ("帰ったら足元を確認", "雪や融雪剤が足に付着したときは、舐める前にやさしく拭き取ります。濡れた体はタオルで乾かし、落ち着いて休める場所へ。痛みがありそうなら無理に触らないでください。"),
            ("散歩を休む日も楽しむ", "危険な天候の日は安全を優先し、室内での遊びも選択肢にします。普段と違う歩き方や強い震え、体調の変化があれば散歩を中止し、獣医師に相談してください。"),
        ],
        "sources": [("Blue Cross – Dogs in winter", "https://www.bluecross.org.uk/advice/dog/dogs-in-winter"), ("Blue Cross – Do dogs get the winter blues?", "https://www.bluecross.org.uk/advice/dog/wellbeing-and-care/do-dogs-get-the-winter-blues")],
    },
    {
        "slug": "cat-self-grooming", "species": "猫", "theme": "お手入れ", "art": "cat-self-grooming", "reviewed": "2026-12-03",
        "title": "猫はなぜ毛づくろいをするの？ いつもの仕草を観察しよう",
        "lead": "窓辺で前足をなめている猫。何気ない日課には、被毛や皮膚を清潔に保つ役割があります。",
        "sections": [
            ("自分で身だしなみを整える", "猫は舌で被毛の汚れや抜けた毛を取り除きます。普段どんな場所で、どんなタイミングに毛づくろいをするか、そっと観察してみましょう。"),
            ("必要なときだけ手助けを", "長毛の猫や自分で体を整えにくくなった猫は、人によるブラッシングが必要な場合があります。毛の長さや好みに合わせ、嫌がるときは無理に続けないようにします。"),
            ("いつもの様子を知っておく", "急に毛づくろいの回数が増減したり、同じ場所ばかりなめたりする場合は、時間や場所、ほかの変化を記録しておくと相談の役に立ちます。"),
            ("気になる変化は相談を", "脱毛、赤み、傷があるときや、普段と異なる毛づくろいが見られるときは獣医師に相談してください。原因をストレスだけと決めつけず、自己判断で人用の薬を使わないようにしましょう。"),
        ],
        "sources": [("Cats Protection – Grooming your cat", "https://www.cats.org.uk/help-and-advice/caring-for-your-cat/grooming"), ("Cats Protection – Skin problems in cats", "https://www.cats.org.uk/help-and-advice/health/skin-problems-in-cats")],
    },
    {
        "slug": "dog-gentle-brushing", "species": "犬", "theme": "お手入れ", "art": "dog-gentle-brushing", "reviewed": "2026-12-03",
        "title": "犬と楽しむブラッシング。少しずつ慣れるお手入れ時間",
        "lead": "ブラシを見せるだけの日があっても大丈夫。愛犬のペースを尊重して、心地よい時間をつくりましょう。",
        "sections": [
            ("まずはブラシに慣れる", "落ち着ける場所でブラシを見せ、犬が自分から近づけるようにします。好きなごほうびと組み合わせ、無理に体に当てないところから始めましょう。"),
            ("短い時間から始める", "犬が落ち着いているときに、柔らかなブラシでやさしく触れることから始めます。嫌がったり離れようとしたりしたら中止し、次の機会に無理のない範囲で試しましょう。"),
            ("毛並みと皮膚を見守る", "ブラシの種類や頻度は被毛に合わせます。毛のもつれを強く引っ張らず、お手入れのついでに皮膚の赤みやしこりなど、普段との違いを確認しましょう。"),
            ("困ったら専門家へ", "痛みがありそうなとき、皮膚に異常があるとき、強い恐怖が続くときは獣医師に相談してください。難しい毛玉の処理は無理に家庭で行わず、専門家に任せましょう。"),
        ],
        "sources": [("Blue Cross – How to groom a dog", "https://www.bluecross.org.uk/advice/dog/how-to-groom-a-dog"), ("Blue Cross – Skin and ear care for dogs", "https://www.bluecross.org.uk/advice/dog/health-and-injuries/skin-and-ear-care-for-dogs")],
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
.pet-life-card .pet-life-card-copy small:last-child{font-weight:650}
.pet-life-card:hover{border-color:#82977a}
.pet-life-check{border:1px solid #c8d2c0;border-radius:16px;background:#f4f6ef;padding:clamp(14px,3vw,26px)}
.pet-life-check fieldset{border:0;padding:0;margin:12px 0;min-width:0}
.pet-life-check legend{font-weight:650;margin-bottom:8px}
.pet-life-check label{display:flex;gap:12px;align-items:center;min-height:56px;border-top:1px solid #d8dfd0;padding:10px 2px;cursor:pointer}
.pet-life-check label:has(input:checked){background:#e5eedf}
.pet-life-check input{width:22px;height:22px;flex:none;accent-color:#426553}
.pet-life-check label span{min-width:0;line-height:1.65}
.pet-life-check label small{display:block;color:#4b5b4c}
.pet-life-check button{min-height:44px;border:1px solid #68816b;border-radius:8px;padding:8px 16px;background:white;color:#334c40;font:inherit;cursor:pointer}
.pet-life-check :is(input,button):focus-visible{outline:3px solid #406a50;outline-offset:3px}
.pet-life-article .pet-life-hero.scene-art{max-width:640px;aspect-ratio:4/3}
@media(min-width:900px){.pet-life-index .pet-life-cards,.pet-life-section .pet-life-cards{grid-template-columns:repeat(3,minmax(0,1fr))}}
/* Editorial rhythm: generous headline, scene and comfortable text measure. */
.pet-life-index>h1{margin:5px 0 12px;letter-spacing:.025em}
.pet-life-index>p:not(.pet-life-kicker){max-width:38em;line-height:1.85;margin:0 0 24px}
.pet-life-index .pet-life-cards{gap:18px}
.pet-life-card .scene-art{object-fit:contain;background:#eee4d0}
.pet-life-card-copy strong{font-weight:700;letter-spacing:.015em}
.pet-life-article>.pet-life-kicker{margin-top:20px}
.pet-life-article>h1{max-width:19em;letter-spacing:.02em}
.pet-life-article>p:not(.pet-life-kicker){max-width:40em;font-size:17px;line-height:1.95;margin:18px 0}
.pet-life-article .pet-life-hero.scene-art{max-width:100%;width:100%;margin:24px auto 30px;object-fit:contain;aspect-ratio:4/3}
.pet-life-article>section:not(.pet-life-related):not(.pet-life-sources):not(.pet-life-check){margin:30px 0}
.pet-life-article>section p{max-width:43em}
.pet-life-index .pet-life-card-copy{padding:18px}
@media(max-width:560px){
 .pet-life-index .pet-life-cards{gap:14px}
 .pet-life-index .pet-life-card{display:block}
 .pet-life-index .pet-life-card img{width:100%;height:auto;aspect-ratio:4/3}
 .pet-life-index .pet-life-card-copy{padding:16px}
 .pet-life-index .pet-life-card-copy strong{font-size:18px}
 .pet-life-article>p:not(.pet-life-kicker){font-size:16px}
 .pet-life-article .pet-life-hero.scene-art{margin:18px auto 24px}
}
.pet-life-species{display:flex;flex-wrap:wrap;gap:12px;margin:8px 0 26px}
.pet-life-species a{display:inline-flex;align-items:center;min-height:44px;padding:8px 18px;border:1px solid #8ca28b;border-radius:22px;color:#334c40;background:#f3f6ee;text-decoration:none;font-weight:650}
.pet-life-species a:focus-visible{outline:3px solid #406a50;outline-offset:3px}
.pet-life-shelf{scroll-margin-top:100px;margin:26px 0 36px}
.pet-life-shelf h2{font-size:23px;color:#334c40;border-bottom:1px solid #d5ddce;padding-bottom:10px}
.pet-life-season{background:#f3f2e8;border:1px solid #d8dfd1;border-radius:18px;padding:clamp(14px,3vw,26px)}
.pet-life-season .pet-life-cards{grid-template-columns:repeat(2,minmax(0,1fr))}
@media(max-width:560px){.pet-life-season .pet-life-cards{grid-template-columns:1fr}}
"""
def e(value):
    return escape(str(value), quote=True)

def article_path(article):
    return "life/" + article["slug"] + "/"

def article_art(a, cls=""):
    return f'<img class="living-art scene-art {e(cls)}" src="{BASE}assets/living/{e(a["art"])}.svg" width="640" height="480" alt="" aria-hidden="true" decoding="async" loading="lazy">'

def checklist(a):
    if not a.get("checklist"):
        return ""
    labels = "".join(f'<label><input type="checkbox" autocomplete="off"><span><strong>{e(title)}</strong><small>{e(detail)}</small></span></label>' for title,detail in a["checklist"])
    return ('<section class="pet-life-check" aria-labelledby="life-check-heading"><h2 id="life-check-heading">うちの子のトイレ環境チェック</h2>'
            '<p>今の環境でできていることを確認しましょう。買い物も登録も不要です。</p>'
            '<form data-life-check><fieldset><legend>確認できた項目を選ぶ</legend>' + labels + '</fieldset>'
            '<button type="reset">チェックをクリア</button></form><p>チェックはこの画面だけで利用します。回答を保存・送信する機能はありません。健康の診断や安全性の保証ではありません。</p></section>')

def cards(exclude=None, species=None, limit=None, theme=None):
    selected = [a for a in ARTICLES if a["slug"] != exclude and (species is None or a["species"] == species) and (theme is None or a["theme"] == theme)]
    if limit is not None:
        selected = selected[-limit:][::-1]
    return '<div class="pet-life-cards">' + "".join(
        f'<a class="pet-life-card" href="{BASE}{article_path(a)}" data-life-article="{e(a["slug"])}">'
        + article_art(a) + f'<span class="pet-life-card-copy"><small>{e(a["species"])}との暮らし / {e(a["theme"])}</small>'
        f'<strong>{e(a["title"])}</strong><small>読み物を読む →</small></span></a>' for a in selected
    ) + '</div>'

def homepage_section():
    return ('<section class="pet-life-section" id="pet-life" aria-labelledby="pet-life-heading">'
            '<p class="pet-life-kicker">うちの子との毎日</p><h2 id="pet-life-heading">読む、知る、一緒に楽しむ。</h2>'
            '<p>買い物がない日にも。犬と猫の小さな発見を集めました。</p>'
            + cards(limit=3) + f'<a class="pet-life-link" href="{BASE}life/">暮らしの読み物をすべて見る →</a></section>')

def index_body():
    return ('<main id="main" class="main wrap"><div class="pet-life-index">'
            f'<a class="pet-life-link" href="{BASE}">ホームへ</a><p class="pet-life-kicker">犬と猫との暮らし</p>'
            '<h1>うちの子との毎日</h1><p>身近な行動の理由や、今日できる遊びを紹介します。</p>'
            + '<nav class="pet-life-species" aria-label="読み物をテーマや動物から探す"><a href="#life-season">季節の暮らし</a><a href="#life-care">お手入れ</a><a href="#life-cat">猫との暮らし</a><a href="#life-dog">犬との暮らし</a></nav>'
            + '<section id="life-season" class="pet-life-shelf pet-life-season"><p class="pet-life-kicker">季節の特集</p><h2>冬を心地よく過ごす</h2><p>寒い日の散歩と、室内の居場所づくり。</p>' + cards(theme="季節の暮らし") + '</section>'
            + '<section id="life-care" class="pet-life-shelf pet-life-season"><p class="pet-life-kicker">日常のお手入れ</p><h2>うちの子のペースで</h2><p>毎日の仕草を知り、無理なく触れ合う時間を。</p>' + cards(theme="お手入れ") + '</section>'
            + '<section id="life-cat" class="pet-life-shelf"><h2>猫との暮らし</h2>' + cards(species="猫") + '</section>'
            + '<section id="life-dog" class="pet-life-shelf"><h2>犬との暮らし</h2>' + cards(species="犬") + '</section>'
            + f'<a class="pet-life-link" href="{BASE}#categories">いつもの用品の価格比較へ →</a></div></main>')

def article_body(a):
    sources = "".join(f'<li><a href="{e(url)}" rel="noopener" target="_blank">{e(label)}</a></li>' for label,url in a["sources"])
    sections = "".join(f'<section><h2>{e(title)}</h2><p>{e(body)}</p></section>' for title,body in a["sections"])
    related = (f'<section class="pet-life-related"><h2>必要なときだけ、用品選びも</h2><p>新しく買う必要はありません。買い替えを検討する場合は、商品の安全条件・仕様を確認してください。</p><a class="pet-life-link" href="{BASE}categories/{e(a["related"])}/">{e(a["related_label"])} →</a></section>' if a.get("related") else "")
    return (f'<main id="main" class="main wrap"><article class="pet-life-article">'
            f'<a class="pet-life-link" href="{BASE}life/">暮らしの読み物一覧へ</a>'
            f'<p class="pet-life-kicker">{e(a["species"])}との暮らし / {e(a["theme"])}</p><h1>{e(a["title"])}</h1>'
            f'<p>{e(a["lead"])}</p>' + article_art(a,"pet-life-hero") + sections + checklist(a)
            + f'<section class="pet-life-sources"><h2>参考情報</h2><p>編集時の確認日：{e(a.get("reviewed", REVIEWED))}。一般的な情報であり、個別の診断や治療の助言ではありません。</p><ul>{sources}</ul></section>'
            + related + '<section><h2>ほかの暮らしの読み物</h2>' + cards(a['slug'],limit=3) + f'<a class="pet-life-link" href="{BASE}life/">すべての読み物へ →</a></section></article></main>')
