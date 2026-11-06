# 遊べるお寺プロジェクト｜全国 のページを組み立てる（2026年11月6日）
# 中身は _src/ の .html（ヘッダー・フッター・帯をつけて、公開する場所へ書き出す）
#
# 使い方
#   python _build.py           手元で見る形（公開前の帯・札・枠が出る）
#   python _build.py --public  公開する形。札が1つでも残っていたら、書き出さずに一覧を出して止まる
#
# _src の中で使える書き方
#   [[仮]] など               黄色い札（公開の前に全部なくす）
#   [[本人が書く：○○]]       本人が書く欄
#   <!--draft--> … <!--/draft-->  手元でだけ出すかたまり（--public では消える）
#   {{LINE}} {{SUBSTACK}} {{SHOP}} など  住所。下の LINKS で1か所にまとめてある
import os, re, sys

SITE = "https://asoberu-otera-works.pages.dev"
TAKASHIMA = "https://asoberu-otera.pages.dev/"

LINKS = {
    "LINE": "/line?from=zenkoku",                 # 全国版の公式LINE（回数を数えてから lin.ee/Z4hBJBe へ）
    "SUBSTACK": "/substack?from=zenkoku",         # Substackの登録（回数を数えてから）
    "TAKASHIMA": TAKASHIMA,                       # 高島のサイト（今のHP）
    "SHOP": "",                                   # STORESの住所（お店を開けたら入れる。空のあいだはボタンが「準備中」）
    "FORM_SOUDAN": "https://forms.gle/dgeZapgDKke5YiAk6",   # 個別相談のフォーム
    "FORM_OBOUSAN": "https://forms.gle/tbbjNfi5PgkwRNdHA",  # お坊さんへの相談（無料・匿名）のフォーム
    "KOE": TAKASHIMA + "takashimahjong/koe/",     # たかしまーじゃんの感想の入口。紙のQRと同じ住所（受け皿を変えるときは今のHPのこのページを直す）
}

NAV = [("dougu/", "やり方と道具"), ("machi/", "各地の会"), ("manabu/", "学ぶ・相談"),
       ("irai/", "ご依頼"), ("ouen/", "応援・本"), ("about/", "こーせん")]

# 帯（ページの終わり）。押すものは1つ
BANDS = {
    "line": ("まずは一言、どうぞ",
             "全国版の公式LINEで、こーせんAIに、地域活動のことをいつでも聞けます（無料・1日10回まで）。次の会のお知らせも、ここからお送りします。",
             "全国版の公式LINEを友だち追加", "{{LINE}}", "line"),
    "hiraita": ("開いたら、「開いたよ」と送ってください",
                "道具を使った集まりも、自分で開いた会も、同じ一言です。全国版の公式LINEのトークに「開いたよ」と送るだけ。お名前は要りません。",
                "全国版の公式LINEを開く", "{{LINE}}", "line"),
    "substack": ("読みものを受け取る",
                 "活動の話や、新しい道具のお知らせを、Substack（メール・無料）でお届けします。読んでいただけることも、大きな応援です。",
                 "メールで受け取る（無料）", "{{SUBSTACK}}", "primary"),
}

# （_src のファイル, 書き出す場所, 題, 説明, メニューの場所, 帯）
PAGES = [
    ("index", "index.html", "遊べるお寺プロジェクト｜全国",
     "町で小さな会をひらく、やり方と道具を置いています。滋賀県高島市の会で実際に使っている道具と、会の始め方を、無料で置いています。", "", "line"),
    ("dougu", "dougu/index.html", "やり方と道具",
     "会の始め方と、高島の会で使っている道具。無料・登録なしで、印刷してそのまま使えます。", "dougu/", "hiraita"),
    ("takashimahjong", "takashimahjong/index.html", "たかしまーじゃん",
     "牌だけあればOK。3〜5人で遊べる、新しい麻雀。ルール資料とハンドブックは無料・登録なし。", "dougu/", "hiraita"),
    ("banso", "dougu/banso/index.html", "伴走｜イベントができて、続いていくまで",
     "地域の会・教室・イベントを開く人のための、AIの手引き。試作版を無料で配っています。", "dougu/", "hiraita"),
    ("machi", "machi/index.html", "各地の会",
     "やり方はここに置き、会はそれぞれの町で開きます。会費はありません。名のるのは開いた方です。", "machi/", "hiraita"),
    ("jirei", "machi/takashima/index.html", "高島の会の事例集",
     "滋賀県高島市で開いている8つの会の、やり方と、やってみてどうなったか。ほかの地域で開くときの一言つき。", "machi/", "hiraita"),
    ("manabu", "manabu/index.html", "学ぶ・相談する",
     "自分の町で会を開きたい方、活動していて手が回らなくなっている方へ。オンライン仏教カフェ・本・個別相談・講座。", "manabu/", "line"),
    ("irai", "irai/index.html", "ご依頼（団体・施設の方へ）",
     "人が集まらない、担い手がいない、毎年同じ企画になる。社協・市・公民館・施設の方へ。研修・講演・場づくりワークショップ・たかしまーじゃんの講習。", "irai/", "line"),
    ("results", "results/index.html", "実績",
     "開いてきた場と、お受けした依頼の一覧です。", "irai/", "line"),
    ("ouen", "ouen/index.html", "応援・本",
     "本・開く人の道具・講習・寄付・グッズ。この活動を応援していただける方へ。", "ouen/", "substack"),
    ("about", "about/index.html", "こーせんについて",
     "久我光聖（こーせん）。住職・社会福祉士・保育士。滋賀県高島市。", "about/", "line"),
    ("contact", "contact/index.html", "お問い合わせ",
     "遊べるお寺プロジェクト｜全国へのお問い合わせ。研修・講演・講習などのご依頼はこちらから。", "irai/", None),
    ("thanks", "contact/thanks/index.html", "送信しました", "お問い合わせを受け付けました。", "irai/", None),
    ("notfound", "404.html", "ページが見つかりません", "ページが見つかりませんでした。", "", None),
]


def head(title, desc, path):
    full = title if title.startswith("遊べるお寺") else f"{title}｜遊べるお寺プロジェクト｜全国"
    url = f"{SITE}/{path}"
    return f"""<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <script>/* 古い住所（github.io/works）で開かれたら、今の住所の同じページへ移す */if(/\\.github\\.io$/.test(location.hostname)){{location.replace("{SITE}"+location.pathname.replace(/^\\/works/,"")+location.search+location.hash);}}</script>
  <title>{full}</title>
  <link rel="canonical" href="{url}">
  <meta name="description" content="{desc}">
  <meta property="og:title" content="{full}">
  <meta property="og:description" content="{desc}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}/images/request/mahjong-lesson.jpg">
  <link rel="stylesheet" href="/assets/style.css">
</head>
<body>
"""


def header(nav, draft):
    bar = ('<div class="draftbar"><div class="wrap">公開していません（2026年11月6日の手元の版）。'
           '<span class="tag">黄色い札</span>は、公開の前に決めるところです。</div></div>\n') if draft else ""
    items = []
    for href, label in NAV:
        cur = ' aria-current="page"' if href == nav else ""
        items.append(f'      <a href="/{href}"{cur}>{label}</a>')
    items.append('      <a class="cta" href="{{LINE}}" target="_blank" rel="noopener">LINEで聞く</a>')
    return bar + f"""<div class="topbar"><div class="wrap">
  <div class="switch" role="group" aria-label="サイトの切りかえ"><span>全国</span><a href="{{{{TAKASHIMA}}}}">高島</a></div>
</div></div>
<header class="site-header"><div class="wrap">
  <a class="logo" href="/"><b>遊べるお寺プロジェクト｜全国</b><small>町で小さな会をひらく、やり方と道具</small></a>
  <nav class="nav" aria-label="メニュー">
""" + "\n".join(items) + """
  </nav>
</div></header>
<main>
"""


def band(key):
    if not key:
        return ""
    h, p, label, href, kind = BANDS[key]
    return f"""<section class="band" aria-label="{h}"><div class="wrap">
  <h2>{h}</h2>
  <p>{p}</p>
  <div class="btns"><a class="btn {kind}" href="{href}" target="_blank" rel="noopener">{label}</a></div>
</div></section>
"""


def footer():
    links = "\n".join(f'    <li><a href="/{h}">{l}</a></li>' for h, l in NAV)
    return f"""<footer class="site-footer"><div class="wrap">
  <ul>
{links}
    <li><a href="/results/">実績</a></li>
    <li><a href="/contact/">お問い合わせ</a></li>
  </ul>
  <ul>
    <li><a href="https://kosen3.substack.com/" target="_blank" rel="noopener">Substack</a></li>
    <li><a href="https://note.com/loyal_dill1011" target="_blank" rel="noopener">note</a></li>
    <li><a href="https://www.youtube.com/@KosenCH" target="_blank" rel="noopener">YouTube</a></li>
    <li><a href="{{{{TAKASHIMA}}}}">高島のサイト</a></li>
  </ul>
  <p class="copy">© 2026 遊べるお寺プロジェクト</p>
</div></footer>
</body>
</html>
"""


def fill(text, draft):
    if draft:
        text = text.replace("<!--draft-->", "").replace("<!--/draft-->", "")
    else:
        text = re.sub(r"<!--draft-->.*?<!--/draft-->", "", text, flags=re.S)
    text = re.sub(r"\[\[本人が書く：(.+?)\]\]",
                  lambda m: f'<div class="kosen-box"><b>（本人が書く）</b>{m.group(1)}</div>', text)
    text = re.sub(r"\[\[(.+?)\]\]", lambda m: f'<span class="tag">{m.group(1)}</span>', text)
    # お店の住所が空のあいだは、押せない形にする
    shop = LINKS["SHOP"]
    text = re.sub(r'<a class="btn primary" href="\{\{SHOP\}\}">(.+?)</a>',
                  (lambda m: f'<a class="btn primary" href="{shop}" target="_blank" rel="noopener">{m.group(1)}</a>') if shop
                  else (lambda m: f'<span class="btn wait">{m.group(1)}（お店は準備中）</span>'), text)
    for k, v in LINKS.items():
        text = text.replace("{{" + k + "}}", v)
    return text


def main():
    public = "--public" in sys.argv
    root = os.path.dirname(os.path.abspath(__file__))
    outs, left = [], []
    for src, out, title, desc, nav, bnd in PAGES:
        body = open(os.path.join(root, "_src", src + ".html"), encoding="utf-8").read()
        path = "" if out == "index.html" else out.replace("index.html", "")
        html = head(title, desc, path) + header(nav, not public) + body + "</main>\n" + band(bnd) + footer()
        html = fill(html, not public)
        tags = [t for t in re.findall(r'class="(?:tag|kosen-box)">(?:<b>[^<]*</b>)?([^<]*)', html) if t != "黄色い札"]
        left += [(out, t) for t in tags]
        outs.append((os.path.join(root, out), html))
    if public and left:
        print("札が残っています。公開の形には書き出しません：")
        for o, t in left:
            print(f"  {o}：{t[:40]}")
        sys.exit(1)
    for p, html in outs:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8", newline="\n").write(html)
    print(f"{len(outs)}ページを書き出しました（札 {len(left)} 個）")


if __name__ == "__main__":
    main()
