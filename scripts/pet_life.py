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
    {
        "slug": "dog-head-tilt", "species": "犬", "theme": "行動の豆知識", "art": "dog-head-tilt", "reviewed": "2026-12-03",
        "title": "犬はなぜ首をかしげるの？ 名前を聞いたときの不思議な仕草",
        "lead": "話しかけると、きょとんと首を傾ける愛犬。何を考えているのでしょうか。おもちゃの名前を使った研究から、その理由を探ってみます。",
        "sections": [
            ("おもちゃの名前を聞いた犬たち", "2021年にオンライン公開された研究では、家庭犬40頭がおもちゃの名前を聞いて取りに行く課題に参加しました。名前をよく覚えられる7頭のグループでは、首をかしげる行動が試行の43％、ほかの33頭では2％に見られました。"),
            ("聞き取った情報に注意を向けている？", "研究者は、意味のある音声への注意や情報処理と関係する可能性を考えています。ただし、この結果は特定の課題におけるもので、首をかしげる理由がすべて解明されたわけではありません。知能を判定する方法でもありません。"),
            ("いつもの会話を楽しむ", "おもちゃを出すときや名前を呼ぶとき、自然にどんな反応が見られるか観察しましょう。大きな音や苦手な音で反応を引き出す必要はありません。反応しなくても心配する必要はありません。"),
            ("いつもと違う傾きには注意", "会話などと関係なく頭が傾いたままになる、急にふらつくといった変化があれば、かわいい仕草と決めつけず、速やかに獣医師に相談してください。"),
        ],
        "sources": [("Sommese et al. – An exploratory analysis of head-tilting in dogs (Animal Cognition)", "https://link.springer.com/article/10.1007/s10071-021-01571-8"), ("VCA Animal Hospitals – Vestibular Disease in Dogs", "https://vcahospitals.com/know-your-pet/vestibular-disease-in-dogs")],
    },
    {
        "slug": "cat-high-places", "species": "猫", "theme": "行動の豆知識", "art": "cat-high-places", "reviewed": "2026-12-03",
        "title": "猫はなぜ高い場所が好きなの？ うちの子の小さな展望台",
        "lead": "気がつくと棚の上からこちらを見ている猫。高い居場所は、周りを見渡したり、落ち着いて休んだりするための選択肢になります。",
        "sections": [
            ("上から眺める楽しみ", "猫は登る、探索する、周囲を観察するなどの行動を自然に行います。床とは違う視点から家の中を眺められる場所があると、過ごし方の幅が広がります。"),
            ("ひとりになれる場所", "人やほかの動物と距離をとれる場所を選ぶ猫もいます。高い場所を好むかどうかには個体差があるため、低い寝床や隠れ場所も用意し、自分で選べるようにしましょう。"),
            ("安全に上り下りできるか", "安定していて滑りにくく、体を休められる広さのある場所を確認します。家具の転倒対策、開いた窓、落下しそうな物にも注意し、無理なジャンプをさせないようにしましょう。"),
            ("うちの子の変化を見守る", "年齢や体調に合わせ、低い場所も選べるようにします。以前は登っていた場所を急に避ける、動くと痛そうにするなどの変化があれば、獣医師に相談してください。"),
        ],
        "sources": [("RSPCA – Cat care advice: health, behaviour and more", "https://www.rspca.org.uk/en/adviceandwelfare/pets/cats"), ("Zoetis Petcare – Why Do Cats Like High Places?", "https://www.zoetispetcare.com/blog/article/why-cats-like-high-places")],
    },
    {
        "slug": "dog-bedtime-circles", "species": "犬", "theme": "犬猫あるある", "art": "dog-bedtime-circles", "reviewed": "2026-12-03",
        "title": "犬はなぜ寝る前にくるくる回るの？",
        "lead": "寝床に着いたと思ったら、くるり、もう一周。愛犬の小さな就寝前の儀式には、どんな理由が考えられるのでしょうか。",
        "sections": [
            ("寝る前のひと仕事", "横になる前にその場で回る犬がいます。毛布の上でも見られるこの動きは、寝る位置や体の向きを整える行動と考えられています。"),
            ("昔の暮らしの名残かも", "野外で草などを踏みならし、休む場所を整えていた行動が残っているという説もあります。ただし、家庭犬が回る理由を一つに決めることはできません。"),
            ("うちの子の寝る準備を観察", "回ったあとにどんな姿勢で落ち着くか、寝床によって違いがあるかをそっと見てみましょう。滑りにくく、自由に出入りできる静かな休息場所があると安心です。"),
            ("なかなか落ち着けないとき", "急に回る行動が増えたり、何度も立ち上がって横になれなかったりする場合には、痛みなどの可能性もあります。いつもと違う様子が続く場合は獣医師に相談しましょう。"),
        ],
        "sources": [("Vetstreet – Why Does My Dog Walk in a Circle Before Lying Down?", "https://www.vetstreet.com/our-pet-experts/why-does-my-dog-walk-in-a-circle-before-lying-down"), ("Indiana Public Media – Why Dogs Turn In Circles Before Lying Down", "https://www.ipm.org/show/amomentofscience/2019-09-13/turning-circles-lying")],
    },
    {
        "slug": "cat-keyboard-moments", "species": "猫", "theme": "犬猫あるある", "art": "cat-keyboard-moments", "reviewed": "2026-12-03",
        "title": "猫がパソコンの上に乗ってくるのはなぜ？",
        "lead": "さあ仕事を始めよう、と思ったらキーボードに猫がどっしり。困ってしまうけれど、思わず笑ってしまう日常の一場面です。",
        "sections": [
            ("そこが気になる理由", "パソコンの温かさや、飼い主の近くで過ごせることが魅力になっている可能性があります。いつも同じ理由で乗ってくるとは限りません。"),
            ("邪魔をするつもりとは限らない", "人の注意を引く行動や、なじみのあるにおいのする物を選ぶ行動も考えられます。人間と同じような意図があると決めつけず、猫の様子を見てみましょう。"),
            ("隣に小さな指定席を", "机の近くに安定した寝床を用意し、作業前に短い遊び時間をつくってみましょう。熱くなる機器やコードには注意し、猫が自分から安全な場所へ移れるようにします。"),
            ("いつもと違うときは", "急に鳴き続けたり、食欲や活動量にも変化が出たりした場合は、甘えだけと考えず獣医師に相談してください。叱るのではなく、普段の様子との違いを見守りましょう。"),
        ],
        "sources": [("UC Davis – 6 Common Cat Behaviors Explained", "https://www.ucdavis.edu/magazine/6-common-cat-behaviors-explained"), ("VCA – Working from home? Why your cat loves your keyboard", "https://vcahospitals.com/resources/behavior-cat/working-from-home-why-your-cat-loves-your-keyboard")],
    },
    {
        "slug": "dog-color-vision", "species": "犬", "theme": "感覚の科学", "art": "dog-color-vision", "reviewed": "2026-12-06",
        "title": "犬には何色が見える？ 愛犬の色覚のひみつ",
        "lead": "赤いボールと青いボール。私たちには違う色に見えても、犬の目は色をどう区別しているのでしょうか。",
        "sections": [
            ("白黒だけの世界ではない", "1989年の家庭犬3頭を対象にした色の識別実験では、犬に色を見分ける能力があることが示されました。犬の網膜には、色覚に関わる錐体（すいたい）の視物質が2種類あり、一般的な人の3種類とは異なります。"),
            ("赤と緑は区別しにくい", "2017年の行動研究でも、犬は人の赤緑色覚特性に似た反応を示しました。赤と緑の区別には制約がありますが、犬が体験する色そのものを人が直接確かめることはできません。色だけでなく明るさの違いも手がかりになります。"),
            ("遊びの中でそっと観察", "今あるおもちゃで遊ぶとき、背景との明暗差や形、動きにも目を向けてみましょう。色覚の研究だけでその犬の好きな色は分かりません。おもちゃの選び方にはにおいや素材なども影響しうるため、無理に色当てをさせる必要はありません。"),
            ("普段の見え方を大切に", "ものにぶつかるなど、日常の様子が急に変わったら色覚の違いと決めつけず、獣医師に相談してください。"),
        ],
        "sources": [("Neitz et al. (1989) – Color vision in the dog", "https://pubmed.ncbi.nlm.nih.gov/2487095/"), ("Siniscalchi et al. (2017) – Are dogs red-green colour blind?", "https://pubmed.ncbi.nlm.nih.gov/29291080/")],
    },
    {
        "slug": "cat-whiskers", "species": "猫", "theme": "感覚の科学", "art": "cat-whiskers", "reviewed": "2026-12-06",
        "title": "猫のひげは何のため？ 顔にある小さな感覚センサー",
        "lead": "猫が顔を近づけると、長いひげがふわりと動きます。かわいらしいひげには、周りの世界を感じ取る働きがあります。",
        "sections": [
            ("ひげは特別な触覚毛", "猫のひげは普通の被毛より深く皮膚に根を張る特殊な毛です。ひげが何かに触れて曲がったり振動したりすると、毛根付近の感覚受容器が刺激を受け、周囲の情報を脳へ伝える助けになります。"),
            ("触れる前にも手がかりがある", "ひげは物体との接触だけでなく、空気の動きによるわずかな振動にも反応します。顔の近くの物体や動きを知る手がかりとなり、薄暗い場所でも周囲を探るのに役立ちます。"),
            ("自然な動きを観察しよう", "猫が自分から探索したり休んだりする場面で、ひげの向きや動きをそっと見てみましょう。耳や体の姿勢も合わせて観察すると、日常の様子を知るきっかけになります。無理にひげを触ったり、風を当てたりする必要はありません。"),
            ("大切な感覚を守る", "ひげを切ったり引っ張ったりせず、自然な状態を保ちましょう。ひげの周りに傷や痛みがあるなど、普段と異なる様子が気になるときは獣医師へ相談してください。"),
        ],
        "sources": [("Cats Protection – Why do cats have whiskers?", "https://www.cats.org.uk/cats-blog/why-do-cats-have-whiskers"), ("VCA Animal Hospitals – Functions of Cat & Dog Whiskers", "https://vcahospitals.com/resources/lifestyle-cat/whiskers-radar-sensors-and-more")],
    },
    {
        "slug": "dog-nose-science", "species": "犬", "theme": "感覚の科学", "art": "dog-nose-science", "reviewed": "2026-12-06",
        "title": "犬の鼻はなぜにおいに敏感？ 鼻の奥にある仕組み",
        "lead": "散歩中、少し離れた場所からでも気になるにおいを見つける犬。鼻の奥では、空気の流れまで嗅覚を支えています。",
        "sections": [
            ("鼻の奥にあるにおいのセンサー", "犬の鼻の奥には、ひだ状に入り組んだ構造があり、その表面の嗅上皮（きゅうじょうひ）にはにおいを感じる神経細胞が多数あります。空気中のにおい分子がここに届くことが、嗅覚の第一歩です。"),
            ("空気の流れにも工夫がある", "犬の鼻腔の形と嗅いでいるときの空気の流れを調べた研究では、鼻の奥の嗅覚領域へにおい分子を運びやすい流れが生じることが示されました。センサーの多さだけでなく、そこへ空気を届ける仕組みも大切なのです。"),
            ("クンクンと嗅ぐ動きを見てみよう", "コヨーテの鼻腔を使ったシミュレーション研究でも、静かな呼吸と比べて、嗅ぐ動作で嗅覚領域へ空気が多く運ばれる結果が得られています。愛犬が自然に何かを嗅ぐ場面で、鼻や呼吸の動きをそっと観察してみましょう。"),
            ("犬のペースを大切に", "強い香りを鼻に近づけたり、刺激物で試したりする必要はありません。においへの反応や呼吸の様子が急に変わった場合には、獣医師に相談してください。"),
        ],
        "sources": [("Craven et al. (2010) – The fluid dynamics of canine olfaction", "https://pubmed.ncbi.nlm.nih.gov/20007171/"), ("The Influence of Sniffing on Airflow and Odorant Deposition in the Canine Nasal Cavity", "https://pubmed.ncbi.nlm.nih.gov/28981825/")],
    },
    {
        "slug": "cat-low-light-vision", "species": "猫", "theme": "感覚の科学", "art": "cat-low-light-vision", "reviewed": "2026-12-06",
        "title": "猫は暗いところでなぜよく見える？ 光る目のひみつ",
        "lead": "夕暮れの部屋で、猫がすっと歩いていく姿。少ない光を上手に利用する目の仕組みをのぞいてみましょう。",
        "sections": [
            ("少ない光を集める目", "猫の瞳孔は暗い場所で大きく開き、目に入る光が増えます。網膜には弱い光を感じ取る桿体（かんたい）という細胞が多く、薄暗い場所でも視覚を使いやすくなっています。"),
            ("目が光って見える理由", "猫の網膜の奥にはタペタム（輝板）と呼ばれる光を反射する構造があります。網膜を通過した光を反射して再び光を感じる細胞に届かせ、少ない光を利用する助けになります。外から光が当たると目が光って見えるのもこの仕組みです。"),
            ("真っ暗でも見えるわけではない", "猫の目にも光が必要です。光が全くない場所では視覚で周囲を確認できません。暗いときもひげや耳など別の感覚を使って周りの情報を得ています。"),
            ("いつもの暮らしで観察しよう", "明るい部屋と夕暮れ時など、自然な光の変化で瞳孔の大きさをそっと見比べてみましょう。目に強い光を当てたり、真っ暗な場所へ入れたりしないでください。ものにぶつかるなど普段と異なる様子があれば獣医師に相談しましょう。"),
        ],
        "sources": [("Cats Protection – Can cats see in the dark?", "https://www.cats.org.uk/cats-blog/cat-eyesight-facts"), ("Merck Veterinary Manual – Eye Structure and Function in Cats", "https://www.merckvetmanual.com/cat-owners/eye-disorders-of-cats/eye-structure-and-function-in-cats")],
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
.pet-life-index [hidden]{display:none!important}
.pet-life-feature{background:#eef1e6;border:1px solid #cfd9c8;border-radius:18px;padding:20px;margin:20px 0}
.pet-life-feature h2{font-size:22px;color:#334c40;margin:4px 0 8px}
.pet-life-feature p{margin:0;line-height:1.7}
.pet-life-filters{margin:20px 0 12px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.pet-life-filters label{display:grid;gap:6px;font-weight:650;color:#334c40;min-width:0}
.pet-life-filters select,.pet-life-filter-button{min-height:44px;max-width:100%;border:1px solid #879b82;border-radius:10px;background:#fff;color:#334c40;font:inherit;padding:8px;cursor:pointer}
.pet-life-filter-button{padding:8px 18px}
.pet-life-filters #life-reset{grid-column:1/-1;justify-self:start}
.pet-life-filters :focus-visible,.pet-life-filter-button:focus-visible{outline:3px solid #406a50;outline-offset:3px}
.pet-life-results{margin:16px 0;color:#50634e;font-size:14px}
.pet-life-magazine .pet-life-card[data-life-theme="季節の暮らし"]{border-color:#a2b49a}
.pet-life-magazine .pet-life-card[data-life-theme="季節の暮らし"] .pet-life-card-copy small:first-child{color:#335b43;font-weight:700}
.pet-life-magazine .pet-life-card-copy strong{overflow-wrap:anywhere;line-break:strict}
.pet-life-magazine .pet-life-more{display:block;width:100%;margin:20px 0}
@media(max-width:560px){
 .pet-life-index .pet-life-magazine .pet-life-cards{grid-template-columns:1fr;gap:10px}
 .pet-life-index .pet-life-magazine .pet-life-card{display:grid;grid-template-columns:minmax(92px,32%) minmax(0,1fr);align-items:center}
 .pet-life-index .pet-life-magazine .pet-life-card img{width:100%;height:auto;min-height:0;aspect-ratio:4/3;object-fit:contain}
 .pet-life-index .pet-life-magazine .pet-life-card-copy{padding:10px}
 .pet-life-index .pet-life-magazine .pet-life-card-copy strong{font-size:16px;line-height:1.5;margin:5px 0}
 .pet-life-feature{padding:15px}
}

.pet-quiz{margin:18px 0;padding:14px 18px;background:#f2f5eb;border:1px solid #bccdb8;border-radius:16px;color:#334c40}
.pet-quiz summary{cursor:pointer;font-weight:700;min-height:44px;line-height:1.6;padding:8px 0}
.pet-quiz h3{font-size:20px;line-height:1.55;overflow-wrap:anywhere}
.pet-quiz-art{display:block;width:min(100%,320px);height:auto;margin:12px auto;border-radius:12px}
.pet-quiz-options{display:grid;gap:8px}
.pet-quiz button{font:inherit;line-height:1.55;min-height:44px;max-width:100%;padding:10px 14px;border:1px solid #839b80;border-radius:10px;background:#fff;color:#334c40;text-align:left;cursor:pointer;overflow-wrap:anywhere}
.pet-quiz button:disabled{cursor:default;opacity:1}
.pet-quiz button[data-result="correct"]{background:#e0eedb;border:2px solid #426553}
.pet-quiz button[data-result="incorrect"]{background:#f1e9df;border:2px dashed #8d7764}
.pet-quiz button:focus-visible,.pet-quiz summary:focus-visible{outline:3px solid #406a50;outline-offset:3px}
.pet-quiz-feedback{padding:12px;background:#fff;border-radius:12px;margin:12px 0;line-height:1.75}
.pet-quiz-verdict{font-weight:700}
.pet-quiz #quiz-next,.pet-quiz #quiz-reset{margin:8px 8px 0 0}
.pet-quiz [hidden]{display:none!important}
.quiz-entry{margin:18px 0;display:flex;align-items:center;flex-wrap:wrap;justify-content:space-between;gap:12px;padding:16px 20px;background:#e9f0e3;border:1px solid #bdcdb5;border-radius:18px}
.quiz-entry h2{margin:4px 0;font-size:20px}.quiz-entry p{margin:4px 0}
.quiz-entry-link{display:inline-flex;align-items:center;min-height:44px;padding:8px 18px;border-radius:30px;background:#426553;color:#fff!important;text-decoration:none;font-weight:700}
.quiz-page{max-width:820px!important;padding-bottom:100px}
.quiz-heading{text-align:center;padding:20px 0 10px}
.quiz-heading h1{font-size:clamp(25px,5vw,38px);line-height:1.3;letter-spacing:.02em;margin:8px 0}
.quiz-heading p{margin:8px 0}
.quiz-eyebrow{font-size:12px;letter-spacing:.16em;font-weight:700;color:#54705d}
.quiz-studio{scroll-margin-top:100px;padding:clamp(12px,3vw,28px);background:linear-gradient(155deg,#edf3e7,#f7f0e3);border-color:#d0d8c7;box-shadow:0 12px 30px #4c655b12}
.quiz-studio #quiz-course-panel{display:block}
.quiz-daily{display:grid;grid-template-columns:minmax(0,1fr) 140px;gap:12px;align-items:center;background:linear-gradient(120deg,#fff8e7,#f2e8c8);border:1px solid #d7c494;border-radius:16px;padding:16px;margin:0 0 20px}
.quiz-daily h2{font-size:23px;line-height:1.35;margin:4px 0;color:#425c48}
.quiz-daily p{margin:5px 0}
.quiz-daily #quiz-daily-date{font-size:13px;font-weight:700}
.quiz-daily #quiz-daily-start{background:#426553;color:white;min-height:48px;text-align:center;font-weight:700;width:100%;margin-top:8px}
.quiz-daily-mascot{width:100%;height:auto}
.quiz-studio .pet-quiz-feedback #quiz-next{margin:10px 0;min-height:48px}
.quiz-studio .pet-quiz-feedback{scroll-margin-top:90px;scroll-margin-bottom:100px}
@media(max-width:560px){.quiz-daily{grid-template-columns:minmax(0,1fr) 80px;padding:12px;gap:8px}.quiz-daily h2{font-size:19px}.quiz-daily #quiz-daily-start{font-size:14px}.quiz-daily p{font-size:13px}}
.quiz-studio fieldset{border:0;padding:0;min-width:0;margin:0}
.quiz-studio legend{font-weight:700;font-size:22px;margin:0 0 12px}
.quiz-course-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.quiz-course-card{cursor:pointer;position:relative;display:grid;gap:9px;padding:10px;border-radius:15px;background:#fff;border:2px solid #d2dccb;min-width:0}
.quiz-course-card:has(input:checked){border-color:#426553;background:#eef5e9;box-shadow:0 3px 12px #42655322}
.quiz-course-card:has(input:focus-visible){outline:3px solid #426553;outline-offset:3px}
.quiz-course-card input{position:absolute;top:14px;left:14px;width:20px;height:20px;accent-color:#426553;z-index:1}
.quiz-course-scenes{display:flex;gap:4px;align-items:center;min-width:0}
.quiz-course-scenes img{width:100%;min-width:0;height:auto;border-radius:9px;aspect-ratio:4/3;object-fit:cover}
.quiz-course-scenes img:first-child:nth-last-child(2),.quiz-course-scenes img:nth-child(2){width:calc(50% - 2px)}
.quiz-course-card strong,.quiz-course-card small{display:block;overflow-wrap:anywhere}
.quiz-course-card small{color:#52675a;font-size:12px;margin-top:4px}
.quiz-studio #quiz-start,.quiz-studio #quiz-next,.quiz-studio #quiz-reset{display:block;width:100%;min-height:50px;margin:12px 0 0;text-align:center;font-weight:700}
.quiz-studio #quiz-play-top{display:flex;align-items:center;justify-content:space-between;gap:8px;font-weight:700}
.quiz-studio #quiz-back{font-size:12px;padding:8px}
.quiz-studio .pet-quiz-question{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:12px;align-items:start;padding:16px}
.quiz-studio .pet-quiz-progress,.quiz-studio h3,.quiz-studio .pet-quiz-feedback{grid-column:1/-1;margin:0}
.quiz-studio .pet-quiz-art{width:100%;max-width:280px;margin:0 auto}
.quiz-studio .pet-quiz-question h3{grid-column:2;grid-row:2;font-size:20px;align-self:center}
.quiz-studio .pet-quiz-options{grid-column:1/-1}
.quiz-studio .pet-quiz-option{min-height:48px;width:100%;text-align:left}
.quiz-studio .pet-quiz-feedback{background:#f4f4e9;padding:12px}
.quiz-studio .pet-quiz-feedback[data-outcome="correct"]{background:#e7f2df;animation:quiz-reveal .22s ease-out}
.quiz-studio #quiz-finish{text-align:center;padding:30px 8px;background:#fff;border-radius:16px}
.quiz-studio #quiz-stars{font-size:clamp(23px,6vw,42px);letter-spacing:.09em;color:#996d27}
.quiz-studio #quiz-score{font-size:24px;font-weight:700}
@keyframes quiz-reveal{from{opacity:.5;transform:translateY(4px)}to{opacity:1;transform:translateY(0)}}
@media(max-width:560px){
 .quiz-heading{padding:10px 0 6px}.quiz-course-grid{grid-template-columns:1fr;gap:8px}
 .quiz-course-card{grid-template-columns:100px minmax(0,1fr);align-items:center}
 .quiz-course-card input{top:12px;left:12px}.quiz-studio .pet-quiz-question{gap:9px;padding:12px;grid-template-columns:90px minmax(0,1fr)}
 .quiz-studio .pet-quiz-question h3{font-size:17px}.quiz-studio .pet-quiz-art{align-self:center}
 .quiz-studio .pet-quiz-option{padding:10px;font-size:15px}
}
@media(prefers-reduced-motion:reduce){.quiz-studio *{animation:none!important;scroll-behavior:auto!important}}

.pet-quiz #quiz-course-panel{display:block;margin:12px 0}
.pet-quiz progress{display:block;width:100%;height:10px;margin:16px 0;accent-color:#52775b}
.pet-quiz-question{background:#fff;border-radius:16px;padding:clamp(12px,3vw,24px);margin:10px 0}
.pet-quiz #quiz-start,.pet-quiz #quiz-next{background:#426553;color:#fff;text-align:center;font-weight:700}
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

def cards(exclude=None, species=None, limit=None, theme=None, magazine=False):
    selected = [a for a in ARTICLES if a["slug"] != exclude and (species is None or a["species"] == species) and (theme is None or a["theme"] == theme)]
    if limit is not None:
        selected = selected[-limit:][::-1]
    if magazine:
        selected.reverse()
        selected.sort(key=lambda a: a["theme"] != "季節の暮らし")
    return '<div class="pet-life-cards">' + "".join(
        f'<a class="pet-life-card" href="{BASE}{article_path(a)}" data-life-article="{e(a["slug"])}" data-life-species="{e(a["species"])}" data-life-theme="{e(a["theme"])}">'
        + article_art(a) + f'<span class="pet-life-card-copy"><small>{e(a["species"])}との暮らし / {e(a["theme"])}</small>'
        f'<strong>{e(a["title"])}</strong><small>読み物を読む →</small></span></a>' for a in selected
    ) + '</div>'

def living_routes():
    routes = (
        ("cat-winter-rest", "cat-adult", "季節の暮らし", "冬の猫の居場所づくり"),
        ("dog-find-toy", "play-hide", "室内の遊び", "雨の日のおもちゃ探し"),
        ("cat-litter-room", "litter", "トイレの悩み", "猫のトイレ、どこに置く？"),
    )
    links = "".join(
        f'<a href="{BASE}life/{slug}/"><img src="{BASE}assets/living/{art}.webp" '
        f'width="160" height="120" alt="" loading="lazy"><span><small>{topic}</small>'
        f'<strong>{title}</strong></span><b aria-hidden="true">↗</b></a>'
        for slug, art, topic, title in routes
    )
    return f'<nav class="living-routes" aria-label="暮らしの場面から探す">{links}</nav>'


def homepage_section():
    return ('<section class="pet-life-section" id="pet-life" aria-labelledby="pet-life-heading">'
            '<p class="pet-life-kicker">うちの子との毎日</p><h2 id="pet-life-heading">読む、知る、一緒に楽しむ。</h2>'
            '<p>買い物がない日にも。犬と猫の小さな発見を集めました。</p>'
            + cards(limit=3) + f'<a class="pet-life-link" href="{BASE}life/">暮らしの読み物をすべて見る →</a>' + quiz_entry() + '</section>')

MAGAZINE_SCRIPT = """
<script>
(function(){
 const root=document.querySelector('.pet-life-magazine');
 if(!root)return;
 const filters=root.querySelector('.pet-life-filters');
 const species=root.querySelector('#life-filter-species'),theme=root.querySelector('#life-filter-theme');
 const items=Array.from(root.querySelectorAll('[data-life-article]'));
 const status=root.querySelector('#life-result-count'),more=root.querySelector('#life-more'),reset=root.querySelector('#life-reset');
 const empty=root.querySelector('#life-empty');
 const batch=6;
 let limit=batch;
 function update(){
   const matches=items.filter(a=>(!species.value||a.dataset.lifeSpecies===species.value)&&(!theme.value||a.dataset.lifeTheme===theme.value));
   const visible=new Set(matches.slice(0,limit));
   items.forEach(a=>{a.hidden=!visible.has(a)});
   status.textContent=matches.length+'件中 '+visible.size+'件を表示';
   empty.hidden=matches.length!==0;
   more.hidden=visible.size>=matches.length;
   reset.disabled=!species.value&&!theme.value;
 }
 function resetLimit(){limit=batch;update()}
 species.addEventListener('change',resetLimit);
 theme.addEventListener('change',resetLimit);
 reset.addEventListener('click',()=>{species.value='';theme.value='';resetLimit();species.focus()});
 more.addEventListener('click',()=>{
   const firstNew=items.filter(a=>(!species.value||a.dataset.lifeSpecies===species.value)&&(!theme.value||a.dataset.lifeTheme===theme.value))[limit];
   limit+=batch;update();if(firstNew)firstNew.focus();
 });
 const legacy={'#life-cat':['猫',''],'#life-dog':['犬',''],'#life-season':['','季節の暮らし'],'#life-care':['','お手入れ']};
 if(legacy[location.hash]){const values=legacy[location.hash];species.value=values[0];theme.value=values[1]}
 filters.hidden=false;status.hidden=false;update();
})();
</script>
"""


QUIZ_QUESTIONS = (
    ("cat-cardboard-box", "猫が箱に入る理由の一つは？", ("安心して隠れられるから", "箱の色で性格が決まるから", "箱に入ると必ず空腹になるから"), 0, "箱は落ち着いて休む場所の一つ。猫が自分で出入りできることも大切です。"),
    ("dog-sniff-walk", "犬が散歩でにおいを嗅ぐのはなぜ？", ("歩数を数えるため", "周囲の情報を集めるため", "道の色を変えるため"), 1, "犬は鼻で周囲を探索します。安全な場所では、その子のペースを尊重しましょう。"),
    ("cat-slow-blink", "猫のゆっくりしたまばたきについて、適切な説明は？", ("必ず空腹の合図", "反応しない猫は人を嫌っている", "穏やかなやり取りの一つかもしれない"), 2, "研究では人のまばたきに猫が目を細める反応が見られました。気持ちは仕草一つで決めつけません。"),
    ("dog-head-tilt", "犬の首かしげの研究から言えることは？", ("意味のある音声への注意と関係する可能性がある", "すべての犬が同じ理由で首をかしげる", "首かしげだけで知能が測れる"), 0, "特定の課題で見られた研究結果です。すべての犬に一般化したり知能を判定したりはできません。"),
    ("cat-high-places", "猫の高い居場所で大切なのは？", ("高さだけを優先する", "安全に上り下りでき、低い場所も選べること", "いつも同じ場所に乗せること"), 1, "安定した場所と自由な選択が大切。好みや体調に合わせましょう。"),
    ("dog-bedtime-circles", "犬が寝る前に回る行動の説明として適切なのは？", ("必ず夢を見ている", "すべての犬が同じ回数だけ回る", "寝る位置を整える行動という考えがある"), 2, "休む場所を整える習性との関係が考えられますが、理由は一つに決められません。"),
    ("cat-cardboard-box", "空いた段ボール箱を猫に使ってもらう前に確認したいことは？", ("テープや金具などを取り除く", "入口を狭くして逃げにくくする", "猫が入ったらふたを閉じる"), 0, "安全な空箱を使い、猫が自分で出入りできるようにしましょう。"),
    ("cat-cardboard-box", "猫が用意した箱に入らないときは？", ("中に入れて慣れさせる", "その子が選ぶのを待つ", "寝床をすべて箱に変える"), 1, "箱を使うかどうかは個体差があります。無理に入れる必要はありません。"),
    ("cat-litter-room", "猫のトイレを置く場所として適しているのは？", ("人が頻繁に行き来する場所", "食器のすぐ隣", "静かで自由に出入りできる場所"), 2, "音や人の往来が少なく、食事や休息の場所と分けられる環境が適しています。"),
    ("cat-litter-room", "猫のトイレの種類を変えるときの工夫は？", ("今のものも残し、猫が選べるようにする", "古いものをすぐ全部撤去する", "新しいトイレを使うまで出入りを制限する"), 0, "急な環境変化を避け、選択できるようにしましょう。"),
    ("cat-slow-blink", "猫の気持ちを考えるとき、目の動き以外に見たいのは？", ("毛の色だけ", "耳や体の姿勢、周囲の状況", "飼い主の予想だけ"), 1, "目の動きだけで気持ちを断定せず、全身や状況を合わせて見ます。"),
    ("cat-slow-blink", "猫と穏やかにまばたきを交わすなら？", ("じっと見つめ続ける", "顔を近づけて反応を待つ", "落ち着いた猫に目を細め、視線を外す"), 2, "猫が離れる自由を残し、反応を強制しないことが大切です。"),
    ("cat-winter-rest", "冬に猫が体を丸める理由の一つは？", ("体温を保つため", "部屋の広さを測るため", "毛の色を変えるため"), 0, "寒いときに体を丸めることは体温を保つための行動の一つです。"),
    ("cat-winter-rest", "冬の猫の居場所で大切な工夫は？", ("暖房器具から離れられないようにする", "すきま風を避け、暖かい場所から離れる自由も残す", "寝床を一か所だけに限定する"), 1, "暖かさと安全性の両方を確保し、猫が好みの場所を選べるようにします。"),
    ("cat-self-grooming", "猫の毛づくろいにはどんな役割がある？", ("毛の長さを自由に変える", "水を飲む代わりにする", "被毛の汚れや抜けた毛を取り除く"), 2, "毛づくろいは身だしなみを整える行動です。"),
    ("cat-self-grooming", "猫がブラッシングを嫌がったら？", ("無理に続けず、好みに合わせる", "一度にすべて終わらせる", "強く押し当てて慣れさせる"), 0, "毛の長さや体調、好みに合わせ、嫌がるときには中止します。"),
    ("cat-high-places", "猫が高い場所を選ぶ理由として考えられるのは？", ("必ず空腹だから", "周囲を観察したり距離を取ったりできるから", "どの猫も高所だけを好むから"), 1, "高い場所は観察や休息の選択肢です。低い居場所も用意しましょう。"),
    ("cat-keyboard-moments", "作業中にパソコンに乗る猫には、どんな工夫ができる？", ("熱い機器の上に誘導する", "猫を机から離れられなくする", "近くに安全で安定した寝床を用意する"), 2, "温かさや飼い主の近くにいたいことが関係する可能性があります。安全な選択肢を増やしましょう。"),
    ("dog-find-toy", "おもちゃ探しを初めて遊ぶ犬には？", ("見える安全な場所から始める", "最初から難しい場所に隠す", "見つけるまで休憩させない"), 0, "簡単に成功できるところから始め、犬の興味に合わせます。"),
    ("dog-find-toy", "おもちゃ探しで犬が興味を失ったら？", ("もっと難しい場所に隠す", "遊びを終えて休めるようにする", "必ず見つけるまで続ける"), 1, "遊びは強制せず、疲れたり興味を失ったりしたら終えます。"),
    ("dog-find-toy", "室内のおもちゃ探しで適した環境は？", ("滑りやすい床", "誤飲しやすい物のそば", "滑りにくい床と安全なおもちゃ"), 2, "体格に合う傷みのないおもちゃを使い、飼い主が見守ります。"),
    ("dog-sniff-walk", "散歩でにおいを嗅ぐ時間を作るなら？", ("交通などに注意し、安全な場所で立ち止まる", "車道で自由に嗅がせる", "必ずリードを外す"), 0, "安全を守りながら、その子のペースで探索できる時間を作ります。"),
    ("dog-sniff-walk", "においを楽しむ散歩について適切なのは？", ("におい嗅ぎだけで全ての犬の運動が足りる", "体調や個体差に合わせて運動も考える", "長く嗅ぐほど必ず健康になる"), 1, "必要な運動量は個体や健康状態により違います。"),
    ("dog-winter-walk", "冬の散歩コースを選ぶときは？", ("凍った池に近づく", "暗く滑りやすい道を優先する", "明るく路面が安全な道を選ぶ"), 2, "凍結や交通などに注意し、無理のないコースを選びましょう。"),
    ("dog-winter-walk", "散歩から帰り、足に融雪剤が付いていたら？", ("舐める前にやさしく拭き取る", "そのまま舐めさせる", "強くこすって落とす"), 0, "付着したものをやさしく取り除き、痛みがありそうなら無理に触らないようにします。"),
    ("dog-gentle-brushing", "ブラシに慣れていない犬には？", ("最初から長時間ブラッシングする", "ブラシを見せるところから始める", "逃げられない状態で始める"), 1, "短い時間で、犬が落ち着いて自分から近づけるようにします。"),
    ("dog-gentle-brushing", "被毛のお手入れで適切なのは？", ("毛玉を強く引っ張る", "どの犬にも同じブラシを使う", "被毛や好みに合わせてやさしく行う"), 2, "被毛の種類や犬の様子に合わせ、無理をしないことが大切です。"),
    ("dog-head-tilt", "犬の首かしげを観察したいときは？", ("普段の会話や遊びで自然な反応を見る", "苦手な大きな音を鳴らす", "首をかしげるまで繰り返す"), 0, "反応を無理に引き出す必要はなく、首をかしげない犬もいます。"),
    ("dog-bedtime-circles", "犬の寝床づくりで大切なのは？", ("毎回同じ回数だけ回らせる", "静かで自由に出入りできる場所にする", "寝床から離れられないようにする"), 1, "滑りにくく静かな休息場所を用意し、自分で選べるようにしましょう。"),
    ("dog-winter-walk", "寒さの感じ方について適切なのは？", ("すべての犬で同じ", "毛の色だけで決まる", "年齢や被毛、体調などによって違う"), 2, "個体差を考慮し、危険な天候では無理をしないことが大切です。"),
    ("cat-cardboard-box", "段ボール箱が猫の遊び場にもなるのは、どんな行動につながるから？", ("隠れた場所からおもちゃを狙う", "箱の上でのみ食事をする", "箱の中で毛の色を変える"), 0, "箱は休息場所だけでなく、探索や隠れて獲物を狙うような遊びにも使われます。"),
    ("cat-cardboard-box", "猫がよく使う空箱を片づける直前に、何を確かめる？", ("箱が届いた曜日", "中に猫が入っていないこと", "箱の印刷の色"), 1, "見えないところで休んでいる場合があるため、中を確認してから片づけましょう。"),
    ("cat-litter-room", "猫用トイレを複数設置するとき、横に並べる以外の工夫は？", ("食器の周りに集める", "すべて洗濯機の横に置く", "別々の落ち着いた場所にも置く"), 2, "離れた場所にも用意すると、猫が状況に応じて使う場所を選べます。"),
    ("cat-litter-room", "猫のトイレを清潔に保つための日常の工夫は？", ("排泄物をこまめに取り除く", "砂がいっぱいになるまで放置する", "排泄物を取り除かず砂だけを足す"), 0, "排泄物をこまめに取り除き、用品の説明に沿って清潔に保ちます。"),
    ("cat-slow-blink", "2020年の猫のまばたき研究では、人がゆっくりまばたきすると何が観察された？", ("猫が必ず鳴き始めた", "猫が目を細める動きが増えた", "猫が必ず眠りについた"), 1, "人のゆっくりしたまばたきに対し、猫の目を細める動きが増えたと報告されています。"),
    ("cat-slow-blink", "猫のゆっくりしたまばたきは、リラックスしているときにしか見られない？", ("眠っているときだけ見られる", "人の前でしか見られない", "緊張した場面でも見られることがある"), 2, "目の動きは周囲の状況や全身の姿勢と合わせて考える必要があります。"),
    ("cat-self-grooming", "自分で毛づくろいをする猫でも、人のブラッシングが役立つ場合は？", ("長毛などで自分だけでは被毛を整えにくいとき", "毛の色が白いときに限る", "人が近づくたびに必ず必要"), 0, "長毛の猫や体を整えにくい猫では、人によるお手入れが必要な場合があります。"),
    ("cat-self-grooming", "毛づくろいの様子が以前と変わったとき、獣医師に伝えるため役立つ記録は？", ("毛の色の好み", "いつ・どこをなめるか、ほかの変化", "猫の名前の文字数"), 1, "いつもと違う行動の時間や場所、ほかの変化を記録すると相談に役立ちます。"),
    ("cat-high-places", "猫用の高い居場所をつくる際、棚の周辺で確認したいことは？", ("棚の色が揃っているか", "棚の高さが天井まであるか", "家具の転倒・窓・落ちそうな物の安全性"), 2, "高い場所では足場だけでなく、家具の安定性や窓、落下物にも注意します。"),
    ("cat-keyboard-moments", "猫がパソコンに乗る理由について、考えられていることは？", ("機器の温かさや人の近くで過ごせること", "人の仕事の内容を理解していること", "すべての猫が画面の光を好むこと"), 0, "温かさや飼い主の近くにいたいこと、注意を引く行動などが考えられ、理由は一つではありません。"),
    ("dog-find-toy", "おもちゃ探しで犬がなかなか見つけられないときの工夫は？", ("何も変えずに待ち続ける", "ヒントを出して簡単な場所に戻す", "見つからないたびに難しくする"), 1, "犬が成功しやすいように難易度を調節すると、無理なく遊びを続けられます。"),
    ("dog-find-toy", "犬がおもちゃに自分から近づいたとき、最初の遊びで適切なのは？", ("すぐに別のおもちゃへ交換する", "必ず口から取り上げる", "穏やかに褒める"), 2, "無理に取らせたり取り上げたりせず、自然な探索を穏やかに見守ります。"),
    ("dog-find-toy", "おもちゃの隠し場所を少し難しくするとき、どこが適している？", ("手が届く家具の手前", "家具の奥の狭い隙間", "犬が跳ばなければ届かない高所"), 0, "安全に近づけて、少し探せば見つけられる場所を選びます。"),
    ("dog-sniff-walk", "人には見慣れた散歩道でも、犬が立ち止まって嗅ぐことがある理由は？", ("道順を必ず忘れているから", "見た目だけでは分からない情報を嗅いで確かめるため", "同じ道では歩くことができないから"), 1, "人が視覚で見慣れた風景でも、犬にはにおいから得られる情報があります。"),
    ("dog-winter-walk", "冬の散歩で体が濡れた犬が帰宅したら？", ("暖房器具に直接押しつける", "濡れたまま外で待たせる", "タオルで乾かして落ち着ける場所へ"), 2, "濡れた体をやさしく乾かし、休める環境を整えましょう。"),
    ("dog-winter-walk", "強風や凍結で散歩が危険な日は、どう過ごす？", ("安全を優先し、室内遊びも考える", "普段と同じ道を必ず歩く", "運動のために凍った池を渡る"), 0, "危険な天候の日は無理に外へ出ず、その子に合った室内での過ごし方も選べます。"),
    ("dog-gentle-brushing", "ブラッシングのついでに観察しておきたいのは？", ("毛の色が好みかどうか", "皮膚の赤みやしこりなど普段との違い", "毎回同じ本数だけ毛が抜けるか"), 1, "お手入れの時間は被毛や皮膚の変化に気づく機会にもなります。"),
    ("dog-gentle-brushing", "家庭で処理しにくい毛玉ができた場合は？", ("毛玉を力いっぱい引く", "無理に一度で解く", "専門家に相談して処理を任せる"), 2, "難しい毛玉は無理に家庭で処理せず、専門家に任せましょう。"),
    ("dog-head-tilt", "犬の首かしげを調べた2021年公開の研究では、犬はどんな課題に取り組んだ？", ("名前を聞いておもちゃを取りに行く", "鏡に映った自分を探す", "人と同じ速度で走る"), 0, "おもちゃの名前を聞く課題での首かしげを観察した研究で、日常のすべての首かしげを調べたものではありません。"),
    ("dog-bedtime-circles", "寝る前に回る行動は、昔のどんな暮らしと関係するという説がある？", ("水を飲む場所を探す行動", "草を踏みならして休む場所を整える行動", "仲間に遠くから吠える行動"), 1, "野外で休息場所を整える行動の名残という説がありますが、すべての犬の理由が確定したわけではありません。"),
    ("dog-color-vision", "犬に色を見分ける能力はある？", ("ある", "白と黒しか見えない", "色はにおいだけで分かる"), 0, "犬にも色覚があります。ただし、一般的な人とは色の区別の仕方が異なります。"),
    ("cat-whiskers", "猫のひげが周囲の情報を得るとき、主に関わる感覚は？", ("味覚", "触覚", "聴覚"), 1, "ひげは特殊な触覚毛で、物体との接触などを感じ取る助けになります。"),
    ("dog-color-vision", "犬の網膜にある、色覚に関わる錐体の視物質は何種類？", ("1種類", "3種類", "2種類"), 2, "犬の錐体視物質は2種類です。一般的な人の3種類とは異なります。"),
    ("cat-whiskers", "猫のひげが曲がったとき、刺激を受け取る感覚受容器があるのは？", ("毛根の周り", "ひげの先端だけ", "爪の内側"), 0, "ひげの曲がりや振動が毛根付近の感覚受容器を刺激します。"),
    ("dog-color-vision", "一般的な人と比べ、犬が色だけで区別しにくい組み合わせは？", ("青と黄", "赤と緑", "白と黒"), 1, "犬の色覚には赤と緑の区別に制約があります。明るさなども識別の手がかりになります。"),
    ("cat-whiskers", "物体に直接触れる以外に、猫のひげが反応することがあるのは？", ("部屋の色", "食べ物の味", "空気の動き"), 2, "空気の動きによって生じる小さな振動も、周囲を探る手がかりになります。"),
    ("dog-color-vision", "犬の色覚の研究から、愛犬の好きな色まで断定できる？", ("できない", "青が必ず一番好きと分かる", "黄色だけを好むと分かる"), 0, "色の識別能力と好みは別です。遊びでは形や動き、明暗差などにも注目しましょう。"),
    ("cat-whiskers", "猫のひげの働きを知るために適した観察方法は？", ("ひげを引っ張って反応を見る", "自然な探索や休息時の動きをそっと見る", "ひげを切って変化を調べる"), 1, "大切な感覚を守るため、ひげを切ったり引っ張ったりせず、自然な動きを見守ります。"),
    ("dog-nose-science", "犬の鼻の奥でにおいを感じる神経細胞が多くある場所は？", ("舌の表面", "嗅上皮", "耳の奥"), 1, "鼻の奥の入り組んだ構造を覆う嗅上皮には、においを感じ取る神経細胞が多くあります。"),
    ("cat-low-light-vision", "猫の瞳孔は薄暗い場所で一般にどう変化する？", ("大きく開く", "小さくなる", "変化しない"), 0, "瞳孔が開くと目に入る光が増え、暗い場所で光を利用しやすくなります。"),
    ("dog-nose-science", "犬の鼻の中の空気の流れは、嗅覚にどう関わる？", ("においの色を変える", "鼻の奥を完全に閉じる", "におい分子を感覚の領域に運ぶ"), 2, "犬の鼻腔には、嗅ぐときににおい分子を嗅覚領域へ運びやすい空気の流れが生じます。"),
    ("cat-low-light-vision", "猫の目で弱い光を感じ取る細胞は？", ("赤血球", "桿体", "筋肉の細胞"), 1, "桿体は弱い光を感じるのに適した網膜の細胞です。"),
    ("dog-nose-science", "コヨーテの鼻のシミュレーションで、静かな呼吸より嗅覚領域に空気が多く届いたのは？", ("クンクンと嗅ぐ動作", "息を止める動作", "あくびだけ"), 0, "コヨーテの鼻腔モデルでは、嗅ぐ動作が静かな呼吸より多くの空気を嗅覚領域に運ぶ結果が示されました。"),
    ("cat-low-light-vision", "猫の目が暗がりで光って見える仕組みは？", ("目が自力で発光する", "耳から光が出る", "目の奥の組織が光を反射する"), 2, "タペタムと呼ばれる反射構造が光を返すため、外から光が当たったときに目が光って見えます。"),
    ("dog-nose-science", "犬の嗅ぐ動きを観察するならどんな方法が適切？", ("刺激物を鼻へ近づける", "自然に嗅ぐ動きをそっと見守る", "鼻をふさいで反応を試す"), 1, "自然な行動を観察しましょう。強い香りや刺激物を使う必要はありません。"),
    ("cat-low-light-vision", "猫は光が全くない場所でも目で物を見分けられる？", ("見分けられない", "昼間と同じように見える", "目が光を作り出して見える"), 0, "猫は薄暗い場所で光を利用するのが得意ですが、光が全くなければ視覚は使えません。"),
)

def quiz_section():
    by_slug = {a["slug"]: a for a in ARTICLES}
    questions = []
    for i, (slug, prompt, options, correct, explanation) in enumerate(QUIZ_QUESTIONS):
        a = by_slug[slug]
        buttons = "".join(f'<button type="button" class="pet-quiz-option" data-answer="{j}">{e(option)}</button>' for j, option in enumerate(options))
        questions.append(
            f'<section class="pet-quiz-question" data-question="{i}" data-quiz-species="{e(a["species"])}" data-correct="{correct}" hidden>'
            f'<p class="pet-quiz-progress">第1問 / 6問</p>'
            + article_art(a, "pet-quiz-art")
            + f'<h3 tabindex="-1">{e(prompt)}</h3><div class="pet-quiz-options">{buttons}</div>'
            + f'<div class="pet-quiz-feedback" hidden><p role="status" class="pet-quiz-verdict"></p><p>{e(explanation)}</p>'
            + f'<a class="pet-life-link" href="{BASE}{article_path(a)}">関連する読み物へ →</a></div></section>'
        )
    course_cards = []
    for value, title, detail, slug in [
        ("mixed", "犬猫ミックス", "犬3問・猫3問", "dog-head-tilt"),
        ("犬", "犬コース", "犬の問題から6問", "dog-find-toy"),
        ("猫", "猫コース", "猫の問題から6問", "cat-cardboard-box"),
    ]:
        checked = " checked" if value == "mixed" else ""
        art = article_art(by_slug[slug], "quiz-course-art")
        if value == "mixed":
            art += article_art(by_slug["cat-slow-blink"], "quiz-course-art")
        course_cards.append(f'<label class="quiz-course-card"><input type="radio" name="quiz-course" value="{e(value)}"{checked}><span class="quiz-course-scenes">{art}</span><span><strong>{e(title)}</strong><small>{e(detail)}</small></span></label>')
    return ('<section id="life-quiz" class="pet-quiz quiz-studio" aria-label="クイズ">'
            '<div id="quiz-course-panel" hidden><section class="quiz-daily"><div class="quiz-daily-copy"><p class="quiz-eyebrow">DAILY DISCOVERY</p><h2>今日の犬猫クイズ</h2><p id="quiz-daily-date"></p><p>犬3問・猫3問。毎日、新しい発見。</p><button type="button" id="quiz-daily-start">今日の6問に挑戦 →</button></div><svg class="quiz-daily-mascot" viewBox="0 0 160 120" aria-hidden="true" focusable="false"><circle cx="80" cy="58" r="54" fill="#f3e6b6"/><g stroke="#725b48" stroke-width="2.5" stroke-linejoin="round"><path d="M10 51q-8-32 18-27l13 13m26 0 12-13q24-4 16 26l-15 17" fill="#c28a61"/><path d="M24 41q28-20 53 0 17 16 5 38-10 18-31 16T20 78q-10-22 4-37" fill="#e6ba89"/><path d="M29 68q24-14 44 0 4 21-23 21T29 68" fill="#f7e5ce" stroke="none"/><path d="M91 45l-1-25 20 15q12-4 23 0l18-15-1 31q13 28-8 41-19 11-38 0-21-13-13-47" fill="#d8c2a1"/><path d="M94 30l10 9-9 4m51-13-9 10 9 3" fill="#d9a491" stroke="none"/><path d="M105 65q6 5 11 0m13 0q6 5 11 0M36 58q4-4 8 0m17 0q4-4 8 0" fill="none" stroke-linecap="round"/><path d="m46 69 11 0-5 6z m72 2 9 0-4 5z" fill="#725b48"/><path d="M52 76q-5 7-11 2m11-2q5 7 11 2m60-1q-5 7-10 3m10-3q5 7 10 3" fill="none" stroke-linecap="round"/></g><path d="M80 8l3 8 8 3-8 3-3 8-3-8-8-3 8-3z" fill="#c68d38"/></svg></section><p class="quiz-eyebrow">SELECT YOUR COURSE</p><fieldset><legend>今日はどのコース？</legend><div class="quiz-course-grid">'
            + "".join(course_cards) + '</div></fieldset><p>全66問から毎回6問。時間制限はありません。</p></div>'
            '<div id="quiz-play-top" hidden><span id="quiz-course-name"></span><button id="quiz-back" type="button">コース選択に戻る</button></div>'
            '<progress id="quiz-progress" max="6" value="0" aria-label="クイズの進行状況" hidden></progress>'
            '<noscript><p>クイズにはJavaScriptが必要です。上のリンクから読み物を楽しめます。</p></noscript>'
            '<button type="button" id="quiz-start" hidden>クイズを始める</button>'
            + "".join(questions)
            + '<button type="button" id="quiz-next" hidden>次の問題</button>'
            '<div id="quiz-finish" hidden><p class="quiz-eyebrow">ROUND COMPLETE</p><h3 tabindex="-1">6問おつかれさまでした！</h3><div id="quiz-stars" aria-hidden="true"></div><p id="quiz-score" role="status"></p>'
            '<p>新しく知ったことを、いつもの暮らしで見つけてみましょう。</p>'
            f'<a class="pet-life-link" href="{BASE}life/">暮らしの読み物へ →</a></div>'
            '<button type="button" id="quiz-reset" hidden>新しい問題で遊ぶ</button></section>')

QUIZ_SCRIPT = """
<script>
(function(){
 const root=document.querySelector('#life-quiz');
 if(!root)return;
 const qs=[...root.querySelectorAll('[data-question]')];
 const start=root.querySelector('#quiz-start'),next=root.querySelector('#quiz-next'),reset=root.querySelector('#quiz-reset');
 const finish=root.querySelector('#quiz-finish'),scoreText=root.querySelector('#quiz-score');
 const panel=root.querySelector('#quiz-course-panel'),progress=root.querySelector('#quiz-progress');
 const playTop=root.querySelector('#quiz-play-top'),back=root.querySelector('#quiz-back'),courseName=root.querySelector('#quiz-course-name');
 const course=()=>root.querySelector('input[name="quiz-course"]:checked').value;
 const titles={'mixed':'犬猫ミックス','犬':'犬コース','猫':'猫コース'};
 const size=6;
 const dailyStart=root.querySelector('#quiz-daily-start'),dateLabel=root.querySelector('#quiz-daily-date');
 let round=[],previous=[],previousCourse='',index=0,score=0,answered=false,dailyMode=false,dailyKey=0;
 function japanDay(){
   const parts=new Intl.DateTimeFormat('ja-JP',{timeZone:'Asia/Tokyo',year:'numeric',month:'numeric',day:'numeric'}).formatToParts(new Date());
   const part=kind=>Number(parts.find(p=>p.type===kind).value);
   const y=part('year'),m=part('month'),d=part('day');
   dateLabel.textContent=y+'年'+m+'月'+d+'日（日本時間）';
   return Math.floor(Date.UTC(y,m-1,d)/86400000);
 }
 function dailyRound(key){
   const pick=(kind,offset)=>{
     const pool=qs.filter(q=>q.dataset.quizSpecies===kind);
     const start=((offset%pool.length)+pool.length)%pool.length;
     return [0,1,2].map(i=>pool[(start+i)%pool.length]);
   };
   // Move by a full three-question block per species: no consecutive-day overlap.
   const dogs=pick('犬',key*3),cats=pick('猫',key*3+11);
   return dogs.flatMap((q,i)=>[q,cats[i]]);
 }
 japanDay();
 document.addEventListener('visibilitychange',()=>{if(!document.hidden&&!panel.hidden)japanDay()});
 function shuffle(items){
   const a=items.slice();
   for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}
   return a;
 }
 function selectRound(){
   const pool=kind=>qs.filter(q=>q.dataset.quizSpecies===kind);
   const chosen=course()==='mixed'?shuffle([...shuffle(pool('犬')).slice(0,3),...shuffle(pool('猫')).slice(0,3)]):shuffle(pool(course())).slice(0,size);
   if(course()===previousCourse&&chosen.length===previous.length&&chosen.every(q=>previous.includes(q))){
     const alternative=pool(chosen[0].dataset.quizSpecies).find(q=>!chosen.includes(q));
     if(alternative)chosen[0]=alternative;
   }
   previous=chosen.slice();previousCourse=course();return chosen;
 }
 function show(){
   root.insertBefore(next,finish);
   qs.forEach(q=>{q.hidden=q!==round[index];q.querySelector('.pet-quiz-feedback').hidden=true;
     q.querySelectorAll('button').forEach(b=>{b.disabled=false;b.removeAttribute('data-result')})});
   const q=round[index];
   q.querySelector('.pet-quiz-progress').textContent='第'+(index+1)+'問 / '+round.length+'問';
   const options=q.querySelector('.pet-quiz-options');
   const buttons=[...options.querySelectorAll('button')];
   if(dailyMode){
     buttons.sort((a,b)=>Number(a.dataset.answer)-Number(b.dataset.answer));
     const shift=((dailyKey+Number(q.dataset.question))%3+3)%3;
     buttons.push(...buttons.splice(0,shift));
     buttons.forEach(b=>options.appendChild(b));
   }else shuffle(buttons).forEach(b=>options.appendChild(b));
   progress.value=index;progress.hidden=false;
   answered=false;next.hidden=true;finish.hidden=true;reset.hidden=true;start.hidden=true;
   panel.hidden=true;playTop.hidden=false;courseName.textContent=dailyMode?'今日の犬猫クイズ':titles[course()];
   q.querySelector('h3').focus({preventScroll:true});root.scrollIntoView({block:'start'});
 }
 function begin(isDaily=false){
   dailyMode=isDaily;
   if(dailyMode)dailyKey=japanDay();
   round=dailyMode?dailyRound(dailyKey):selectRound();index=0;score=0;show();
 }
 panel.hidden=false;start.hidden=false;
 start.addEventListener('click',()=>begin(false));
 dailyStart.addEventListener('click',()=>begin(true));
 reset.addEventListener('click',()=>begin(dailyMode));
 back.addEventListener('click',()=>{
   root.insertBefore(next,finish);
   qs.forEach(q=>q.hidden=true);next.hidden=true;finish.hidden=true;reset.hidden=true;progress.hidden=true;
   round=[];answered=false;dailyMode=false;start.hidden=false;panel.hidden=false;playTop.hidden=true;japanDay();
   root.querySelector('input[name="quiz-course"]:checked').focus({preventScroll:true});root.scrollIntoView({block:'start'});
 });
 qs.forEach(q=>q.querySelectorAll('button[data-answer]').forEach(b=>b.addEventListener('click',()=>{
   if(q!==round[index]||answered)return;
   answered=true;
   const correct=b.dataset.answer===q.dataset.correct;
   if(correct)score++;
   q.querySelectorAll('button').forEach(option=>{
     option.disabled=true;
     if(option.dataset.answer===q.dataset.correct)option.dataset.result='correct';
     else if(option===b)option.dataset.result='incorrect';
   });
   const feedback=q.querySelector('.pet-quiz-feedback');
   feedback.querySelector('.pet-quiz-verdict').textContent=correct?'正解！':'正解は「'+q.querySelector('[data-answer="'+q.dataset.correct+'"]').textContent+'」です。';
   feedback.hidden=false;progress.value=index+1;
   feedback.dataset.outcome=correct?'correct':'incorrect';
   feedback.tabIndex=-1;
   next.textContent=index===round.length-1?'結果を見る':'次の問題';next.hidden=false;
   feedback.insertBefore(next,feedback.querySelector('a'));
   feedback.focus({preventScroll:true});feedback.scrollIntoView({block:'center'});
 })));
 next.addEventListener('click',()=>{
   if(!answered)return;
   if(index<round.length-1){index++;show();return}
   round[index].hidden=true;next.hidden=true;finish.hidden=false;answered=false;
   scoreText.textContent=round.length+'問中 '+score+'問正解。';
   root.querySelector('#quiz-stars').textContent='★'.repeat(score)+'☆'.repeat(round.length-score);
   reset.textContent=dailyMode?'今日の6問をもう一度':'新しい問題で遊ぶ';
   reset.hidden=false;finish.querySelector('h3').focus({preventScroll:true});root.scrollIntoView({block:'start'});
 });
})();
</script>
"""


def quiz_entry():
    return (f'<section id="life-quiz" class="quiz-entry"><div><p class="pet-life-kicker">ちょっとひと休み</p><h2>犬猫ものしりクイズ</h2><p>犬・猫・混合の3コース。今日の6問や、66問からのランダム出題に挑戦。</p></div><a class="quiz-entry-link" href="{BASE}life/quiz/">クイズで遊ぶ →</a></section>')

def quiz_body():
    return (f'<main id="main" class="main wrap quiz-page"><a class="pet-life-link" href="{BASE}life/">← 暮らしの読み物</a>'
            '<header class="quiz-heading"><p class="quiz-eyebrow">PET DISCOVERY STUDIO</p><h1>犬猫ものしりクイズ</h1><p>いつもの仕草に、新しい発見。</p></header>'
            + quiz_section() + '</main>' + QUIZ_SCRIPT)

def index_body():
    themes = list(dict.fromkeys(a["theme"] for a in ARTICLES))
    options = "".join(f'<option value="{e(theme)}">{e(theme)}</option>' for theme in themes)
    return ('<main id="main" class="main wrap"><div class="pet-life-index">'
            f'<a class="pet-life-link" href="{BASE}">ホームへ</a><p class="pet-life-kicker">犬と猫との暮らし</p>'
            '<h1>うちの子との毎日</h1><p>身近な行動の理由や、今日できる遊びを紹介します。</p>'
            '<section class="pet-life-feature"><div><p class="pet-life-kicker">季節のおすすめ</p><h2>冬を心地よく過ごす</h2><p>寒い日の散歩と、猫がくつろげる部屋づくり。</p></div>'
            f'<a href="{BASE}life/dog-winter-walk/"><img src="{BASE}assets/living/dog-winter-walk.svg" width="128" height="96" alt="">冬の犬の散歩 →</a>'
            f'<a href="{BASE}life/cat-winter-rest/"><img src="{BASE}assets/living/cat-winter-rest.svg" width="128" height="96" alt="">猫の居場所づくり →</a></section>'
            + quiz_entry()
            + '<section class="pet-life-magazine" aria-labelledby="life-magazine-heading"><h2 id="life-magazine-heading">読み物を探す</h2>'
            '<div class="pet-life-filters" hidden><label for="life-filter-species">動物<select id="life-filter-species"><option value="">すべて</option><option value="猫">猫</option><option value="犬">犬</option></select></label>'
            '<label for="life-filter-theme">テーマ<select id="life-filter-theme"><option value="">すべて</option>' + options + '</select></label>'
            '<button id="life-reset" class="pet-life-filter-button" type="button">絞り込みを解除</button></div>'
            '<p id="life-result-count" class="pet-life-results" role="status" aria-live="polite" hidden></p>'
            '<p id="life-empty" hidden>この組み合わせの読み物はまだありません。条件を変えてみてください。</p>'
            + cards(magazine=True)
            + '<button id="life-more" class="pet-life-filter-button pet-life-more" type="button" hidden>もっと読む</button></section>'
            + f'<a class="pet-life-link" href="{BASE}#categories">いつもの用品の価格比較へ →</a></div></main>'
            + MAGAZINE_SCRIPT)

def article_body(a):
    sources = "".join(f'<li><a href="{e(url)}" rel="noopener" target="_blank">{e(label)}</a></li>' for label,url in a["sources"])
    sections = "".join(f'<section><h2>{e(title)}</h2><p>{e(body)}</p></section>' for title,body in a["sections"])
    related = (f'<section class="pet-life-related"><h2>必要なときだけ、用品選びも</h2><p>新しく買う必要はありません。買い替えを検討する場合は、商品の安全条件・仕様を確認してください。</p><a class="related-supply" href="{BASE}categories/{e(a["related"])}/"><img src="{BASE}assets/living/{e("litter" if a["related"] == "cat-litter" else a["related"])}.webp" width="120" height="90" alt="" loading="lazy"><strong>{e(a["related_label"])} →</strong></a></section>' if a.get("related") else "")
    return (f'<main id="main" class="main wrap"><article class="pet-life-article">'
            f'<a class="pet-life-link" href="{BASE}life/">暮らしの読み物一覧へ</a>'
            f'<p class="pet-life-kicker">{e(a["species"])}との暮らし / {e(a["theme"])}</p><h1>{e(a["title"])}</h1>'
            f'<p>{e(a["lead"])}</p>' + article_art(a,"pet-life-hero") + sections + checklist(a)
            + f'<section class="pet-life-sources"><h2>参考情報</h2><p>編集時の確認日：{e(a.get("reviewed", REVIEWED))}。一般的な情報であり、個別の診断や治療の助言ではありません。</p><ul>{sources}</ul></section>'
            + (quiz_entry() if a["theme"] == "感覚の科学" else "")
            + related + '<section><h2>ほかの暮らしの読み物</h2>' + cards(a['slug'],limit=3) + f'<a class="pet-life-link" href="{BASE}life/">すべての読み物へ →</a></section></article></main>')
