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
import json, os, re, sys

SITE = "https://asoberu-otera-works.pages.dev"
TAKASHIMA = "https://asoberu-otera.pages.dev/"

# 全国版の公式LINEが出るまでは False（2026年11月19日・重いの188。全国版LINEは調整中＝11/17・11/18）。
# False のあいだ、LINEへのリンク27か所（メニューの右・ページの終わりの帯・トップの2か所・学ぶの1か所）は、お問い合わせへ向く。
# LINEが出たら True にして組み立て直すだけで、もとの形に戻る。_src では <!--line-->LINEの形<!--else-->出るまでの形<!--/line--> と書く
LINE_OPEN = False

# 遊べるお寺の見た目（2026年11月19日・重いの192。手本＝くまモンランドの見た目の部品・色とキャラは名刺から）。
# True のあいだ assets/asobi.css と丸い字を読み、左上に名刺のロゴを出す。False で、前の白地の見た目に戻る
THEME_ASOBI = True

LINKS = {
    "LINE": "/line?from=zenkoku",                # 全国版の公式LINE（回数を数えてから lin.ee/Z4hBJBe へ）
    "SUBSTACK": "/substack?from=zenkoku",         # Substackの登録（回数を数えてから）
    "TAKASHIMA": TAKASHIMA,                       # 高島のサイト（今のHP）
    "BRAIN_BANSO": "/brain/banso?from=zenkoku",   # 伴走の売る版1.0（Brain・1,980円・2026年11月29日に公開）。回数を数えてから、Brainの商品ページへ（functions/brain/[name].js）
    "SHOP": "",                                   # STORESの住所（お店を開けたら入れる。空のあいだはボタンが「準備中」）
    "SHOP_LINE": "",                              # STORESの「公式LINEの導入スキル」のアイテムの住所（11/19・売り始めたら入れる。空のあいだは「準備中」）
    "FORM_SOUDAN": "https://forms.gle/dgeZapgDKke5YiAk6",   # 個別相談のフォーム
    "FORM_OBOUSAN": "https://forms.gle/tbbjNfi5PgkwRNdHA",  # お坊さんへの相談（無料・匿名）のフォーム
    "KOE": TAKASHIMA + "takashimahjong/koe/",     # たかしまーじゃんの感想の入口。紙のQRと同じ住所（受け皿を変えるときは今のHPのこのページを直す）
}

# メニュー（2026年11月19日・重いの192：NOTの上の帯の形＝6つ＋右のボタン2つ［お問い合わせ］［参加する］）
NAV = [("toha/", "遊べるお寺とは"), ("#torikumi", "取り組み"), ("manabu/", "学ぶ・相談"),
       ("irai/", "ご依頼"), ("ouen/", "お店"), ("#news", "お知らせ")]

# 対象ごとの入口（コンサルの手順書の対象1〜5。1つのサイトの中の入口のページ＝04 10/29「変えるのは入口だけ」）
ENTRIES = [("for/kojin/", "自分の町で会を開きたい方へ"), ("for/chiiki/", "自治会・サロン・施設の方へ"),
           ("for/otera/", "お寺の方へ"), ("for/gyosei/", "行政・社協の方へ"), ("for/bukkyo/", "仏教に関心のある方へ")]

# 参加する4つ（2026年11月19日・NOTの③⑫）。上の帯の［参加する］で開く箱・トップの「参加する」の段・下のページの終わりの段の3か所に、同じものを出す
# （行き先, だれ向け, 名前, 上の帯の箱に出すキャラ）。説明の長い字（値段・回数）は行き先のページに置く
JOIN = [("/manabu/#bukkyo", "まず体感してみたい方向け", "会に来てみる", "jizo"),
        ("/manabu/#kouza", "順番に学びたい方向け", "学ぶ", "hotei"),
        ("/dougu/", "まず手を動かしたい方向け", "自分の町で開く", "kioni"),
        ("/ouen/", "続けて応援したい方向け", "応援する", "benzaiten")]


def join_links(faces=False):
    out = []
    for href, who, name, face in JOIN:
        img = f'<img src="/images/asobi/chara-{face}.png" alt="" width="56" height="56">' if faces else ""
        out.append(f'<a href="{href}">{img}<span class="for">{who}</span><b>{name}</b><span class="go" aria-hidden="true">→</span></a>')
    return "\n    ".join(out)


def sanka_section():
    # トップの「参加する」の段。下のページの終わりにも同じものを出す（NOTの⑫＝どのページも同じ段で終わる）
    return f"""<div class="section soft" id="sanka"><div class="wrap">
  <div class="sec-head">
    <span class="en">参加する</span>
    <h2>遊べるお寺プロジェクトに参加する</h2>
    <p>どこから始めても大丈夫です。</p>
  </div>
  <div class="join">
    {join_links()}
  </div>
</div></div>
"""


def uketoru_section():
    # 受け取る（トップと、下のページの終わり）。LINEは LINE_OPEN のときだけ
    return """<div class="section" id="uketoru"><div class="wrap">
  <div class="sec-head">
    <span class="en">受け取る</span>
    <h2>お知らせを受け取る</h2>
    <p>無料です。いつでもやめられます。</p>
  </div>
  <div class="receive">
    <!--line--><div><span class="for">聞きたいことがある方へ</span><h3>全国版の公式LINE</h3><p>こーせんAIに、地域活動のことをいつでも聞けます（無料・1日10回まで）。次の会のお知らせも、ここからお送りします。</p><a class="btn line" href="{{LINE}}" target="_blank" rel="noopener">友だち追加</a></div><!--else--><!--/line-->
    <div><span class="for">読みものが好きな方へ</span><h3>Substack（メール）</h3><p>活動の話や、新しい道具のお知らせを、メールでお届けします。ラジオの回もここに届きます。</p><a class="btn primary" href="{{SUBSTACK}}" target="_blank" rel="noopener">メールで受け取る（無料）</a></div>
  </div>
</div></div>
"""


# パンくず（NOTの⑬・11/19）：ページの頭に「トップ › 親 › このページ」。ここにないページは「トップ › このページ」
CRUMB_PARENT = {
    "takashimahjong": ("やり方と道具", "/dougu/"), "banso": ("やり方と道具", "/dougu/"),
    "jirei": ("各地の会", "/machi/"), "about": ("遊べるお寺とは", "/toha/"), "results": ("ご依頼", "/irai/"),
    "contact": ("ご依頼", "/irai/"), "thanks": ("お問い合わせ", "/contact/"), "tokushoho": ("お店・応援", "/ouen/"),
    "for_kojin": ("あなたの入口", "/#iriguchi"), "for_chiiki": ("あなたの入口", "/#iriguchi"), "for_otera": ("あなたの入口", "/#iriguchi"),
    "for_gyosei": ("あなたの入口", "/#iriguchi"), "for_bukkyo": ("あなたの入口", "/#iriguchi"),
}


def crumb(src, title):
    if src in ("index", "notfound"):
        return ""
    name = title.split("｜")[0]
    mid = ""
    if src in CRUMB_PARENT:
        l, h = CRUMB_PARENT[src]
        mid = f'<a href="{h}">{l}</a><span aria-hidden="true">›</span>'
    return f'<nav class="crumb" aria-label="現在地"><div class="wrap"><a href="/">トップ</a><span aria-hidden="true">›</span>{mid}<span aria-current="page">{name}</span></div></nav>\n'


# 右下に浮かぶ「まずは相談」（NOTの⑮・11/19）：団体・施設向けのページだけ。（_src の名前 → 行き先）
FLOAT_SOUDAN = {"irai": "#form", "for_chiiki": "/contact/", "for_otera": "/contact/", "for_gyosei": "/contact/"}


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

# 全国版LINEが出るまでの帯（LINE_OPEN が False のとき、上の line・hiraita の代わりに出る）
BANDS_NOLINE = {
    "line": ("まずは一言、どうぞ",
             "地域活動のこと、会の始め方、道具の使い方など、分からないことはお問い合わせからどうぞ。",
             "お問い合わせ", "/contact/", "primary"),
    "hiraita": ("開いたら、教えてください",
                "道具を使った集まりも、自分で開いた会も、お問い合わせから一言いただけるとうれしいです。",
                "お問い合わせ", "/contact/", "primary"),
}

# （_src のファイル, 書き出す場所, 題, 説明, メニューの場所, 帯）
PAGES = [
    ("index", "index.html", "遊べるお寺プロジェクト｜全国",
     "町で小さな会をひらく、やり方と道具を置いています。滋賀県高島市の会で実際に使っている道具と、会の始め方を、無料で置いています。", "", None),
    ("dougu", "dougu/index.html", "やり方と道具",
     "会の始め方と、高島の会で使っている道具。無料・登録なしで、印刷してそのまま使えます。", "dougu/", "hiraita"),
    ("takashimahjong", "takashimahjong/index.html", "たかしまーじゃん",
     "牌だけあればOK。3〜5人で遊べる、新しい麻雀。ルール資料とハンドブックは無料・登録なし。", "dougu/", "hiraita"),
    ("banso", "dougu/banso/index.html", "伴走｜イベントができて、続いていくまで",
     "地域の会・教室・イベントを開く人のための、AIの手引き。始める・チラシ・記録・相談の4つの場面で付き合います。", "dougu/", "hiraita"),
    ("machi", "machi/index.html", "各地の会",
     "やり方はここに置き、会はそれぞれの町で開きます。会費はありません。名のるのは開いた方です。", "machi/", "hiraita"),
    ("jirei", "machi/takashima/index.html", "高島の会の事例集",
     "滋賀県高島市で開いている8つの会の、やり方と、やってみてどうなったか。ほかの地域で開くときの一言つき。", "machi/", "hiraita"),
    ("manabu", "manabu/index.html", "学ぶ・相談する",
     "自分の町で会を開きたい方、活動していて手が回らなくなっている方へ。オンライン仏教カフェ・本・個別相談・講座。", "manabu/", "line"),
    ("irai", "irai/index.html", "ご依頼（団体・施設の方へ）",
     "人が集まらない、担い手がいない、毎年同じ企画になる。社協・市・公民館・施設の方へ。研修・講演・場づくりワークショップ・たかしまーじゃんの講習。", "irai/", ""),
    ("results", "results/index.html", "実績",
     "開いてきた場と、お受けした依頼の一覧です。", "irai/", "line"),
    ("ouen", "ouen/index.html", "お店・応援",
     "本・個別相談・講習と、準備中の道具。寄付の振込先も。この活動を応援していただける方へ。", "ouen/", "substack"),
    ("about", "about/index.html", "こーせんについて",
     "久我光聖（こーせん）。住職・社会福祉士・保育士。滋賀県高島市。", "toha/", "line"),
    ("toha", "toha/index.html", "遊べるお寺プロジェクトとは",
     "町で小さな会をひらくやり方と道具を置き、会はそれぞれの町で開く。滋賀県高島市から始まった、会費のない取り組みです。", "toha/", "line"),
    ("for_kojin", "for/kojin/index.html", "自分の町で会を開きたい方へ",
     "場所も人も、これからで大丈夫です。ひとりで小さく始めて、続けるかは1回やってから決める。道具・本・相談・講座。", "", "line"),
    ("for_chiiki", "for/chiiki/index.html", "自治会・サロン・施設の方へ",
     "すぐ使える遊びと対話の道具を、無料・登録なしで置いています。回す人を育てる講習と出前も。", "", "hiraita"),
    ("for_otera", "for/otera/index.html", "お寺の方へ",
     "お寺の時間を、まちに置く。仏教カフェ・写経会など、高島で開いている会のやり方と道具。", "", "line"),
    ("for_gyosei", "for/gyosei/index.html", "行政・社協の方へ",
     "人が集まらない、担い手がいない。研修・講演・チラ置き・たかしまーじゃんの講習。高島での実績つき。", "", ""),
    ("for_bukkyo", "for/bukkyo/index.html", "仏教に関心のある方へ",
     "仏教の話を、本ではなく人から。オンライン仏教カフェ・お坊さんへの相談・ことばみくじ・ラジオ。", "", "substack"),
    ("contact", "contact/index.html", "お問い合わせ",
     "遊べるお寺プロジェクト｜全国へのお問い合わせ。研修・講演・講習などのご依頼はこちらから。", "irai/", None),
    ("thanks", "contact/thanks/index.html", "送信しました", "お問い合わせを受け付けました。", "irai/", None),
    # 11/29 売り手の表記と、個人情報の扱い（重いの257）。どのページのフッターからも行ける
    ("tokushoho", "tokushoho/index.html", "特定商取引法に基づく表記",
     "このサイトから直接お申し込みいただく、個人の方向けの相談・講習についての、売り手・お支払い・キャンセルの表記です。", "ouen/", None),
    ("privacy", "privacy/index.html", "個人情報の扱い",
     "このサイトでお預かりするお名前・メールアドレスなどを、どう扱うか。", "", None),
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
""" + (THEME_ASOBI and """  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@500;800&display=swap">
  <link rel="stylesheet" href="/assets/asobi.css">
""" or "") + """</head>
<body>
"""


def header(nav, draft):
    bar = ('<div class="draftbar"><div class="wrap">公開していません（2026年11月19日の手元の版・NOTの構成で組み直し中）。'
           '<span class="tag">黄色い札</span>は、公開の前に決めるところです。</div></div>\n') if draft else ""
    items = []
    for href, label in NAV:
        cur = ' aria-current="page"' if href == nav else ""
        items.append(f'      <a href="/{href}"{cur}>{label}</a>')
    # 右のボタン2つ（NOTの［お問い合わせ］［参加する］の形・11/19 重いの192）。LINEはトップの「受け取る」の段に置く
    items.append('      <a class="cta dark" href="/contact/">お問い合わせ</a>')
    # ［参加する］は、押すとその場で4つの入口の箱が開く（NOTの③・11/19）。スクリプトが動かないときは、トップの「参加する」の段へ
    items.append('      <a class="cta sanka" href="/#sanka" aria-controls="sanka-panel" aria-expanded="false">参加する</a>')
    panel = f"""<div class="sanka-panel" id="sanka-panel" hidden><div class="wrap">
  <p class="sp-head"><b>遊べるお寺プロジェクトに参加する</b><button type="button" class="sp-close" aria-label="閉じる">×</button></p>
  <div class="sp-grid">
    {join_links(faces=True)}
  </div>
</div></div>
"""
    return bar + f"""<div class="topbar"><div class="wrap">
  <div class="switch" role="group" aria-label="サイトの切りかえ"><span>全国</span><a href="{{{{TAKASHIMA}}}}">高島</a></div>
</div></div>
<div class="hdr-wrap">
<header class="site-header"><div class="wrap">
  """ + (THEME_ASOBI and '<a class="logo" href="/"><img src="/images/asobi/logo.png" alt="遊べるお寺プロジェクト　遊びでつながり、豊かに学ぶ" width="680" height="140"><span class="zenkoku">全国</span></a>'
         or '<a class="logo" href="/"><b>遊べるお寺プロジェクト｜全国</b><small>町で小さな会をひらく、やり方と道具</small></a>') + """
  <nav class="nav" aria-label="メニュー">
""" + "\n".join(items) + """
  </nav>
</div>
""" + panel + """</header>
</div>
<main>
"""


def band(key):
    if not key:
        return ""
    h, p, label, href, kind = BANDS[key] if (LINE_OPEN or key not in BANDS_NOLINE) else BANDS_NOLINE[key]
    newtab = "" if href.startswith("/contact/") else ' target="_blank" rel="noopener"'
    return f"""<section class="band" aria-label="{h}"><div class="wrap">
  <h2>{h}</h2>
  <p>{p}</p>
  <div class="btns"><a class="btn {kind}" href="{href}"{newtab}>{label}</a></div>
</div></section>
"""


# 上の帯と［参加する］の動き（11/19・NOTの①③）。f文字列の外に置く
SCRIPT = """<script>
/* 11/19 NOTの①：下に送ると、細い帯が画面の上に出る ／ ③：［参加する］で4つの入口の箱を開く
   11/20：もとの帯の高さを .hdr-wrap に取っておき、帯が画面の外に出きってから細い帯を出す（前は帯が縮んでページが跳ね、上に戻されていた） */
(function(){
  var h = document.querySelector('.site-header'), w = document.querySelector('.hdr-wrap');
  if (h && w) {
    var fit = function(){ var st = h.classList.contains('is-stuck'); h.classList.remove('is-stuck'); w.style.minHeight = ''; w.style.minHeight = h.offsetHeight + 'px'; if (st) h.classList.add('is-stuck'); };
    var on = function(){ var lim = w.offsetTop + w.offsetHeight; var st = h.classList.contains('is-stuck'); var nx = window.scrollY > lim; if (nx !== st) h.classList.toggle('is-stuck', nx); };
    fit(); on();
    window.addEventListener('scroll', on, { passive: true });
    window.addEventListener('resize', function(){ fit(); on(); });
    window.addEventListener('load', function(){ fit(); on(); });
  }
  var b = h && h.querySelector('.cta.sanka'), p = document.getElementById('sanka-panel');
  if (!b || !p) return;
  function shut(){ p.hidden = true; b.setAttribute('aria-expanded', 'false'); }
  b.addEventListener('click', function(e){ e.preventDefault(); var open = p.hidden; p.hidden = !open; b.setAttribute('aria-expanded', open ? 'true' : 'false'); });
  p.querySelector('.sp-close').addEventListener('click', function(){ shut(); b.focus(); });
  document.addEventListener('keydown', function(e){ if (e.key === 'Escape' && !p.hidden) { shut(); b.focus(); } });
  document.addEventListener('click', function(e){ if (!p.hidden && !p.contains(e.target) && e.target !== b) shut(); });
})();
</script>
"""


# 見た数を数える（11/29・重いの257）。数だけ。だれが見たかは残さない。送り先は functions/pv.js
# 本番の住所のときだけ送る（手元・下見の住所では送らない）。自分の分を数えたくないときは、そのブラウザで1回 /?nopv=1 を開く（/?nopv=0 で戻す）
PV_SCRIPT = r"""<script>
/* 11/29 見た数を数える：このページの住所と、サイトに着いた最初の1ページのときだけ「どこから来たか」の種類を /pv へ送る。数だけで、だれが見たかは残さない */
(function(){
  try {
    if (location.hostname !== "__HOST__" || !navigator.sendBeacon) return;
    try {
      var m = location.search.match(/[?&]nopv=([01])/);
      if (m) { if (m[1] === "1") localStorage.setItem("nopv", "1"); else localStorage.removeItem("nopv"); }
      if (localStorage.getItem("nopv")) return;
    } catch (e) {}
    var first = false, src = "";
    try { if (!sessionStorage.getItem("pv")) { first = true; sessionStorage.setItem("pv", "1"); } } catch (e) {}
    if (first) {
      var h = "";
      try { h = document.referrer ? new URL(document.referrer).hostname : ""; } catch (e) {}
      src = !h ? "direct" : h === location.hostname ? "" :
        /(^|\.)(google|bing|yahoo|duckduckgo)\./.test(h) ? "search" :
        /(^|\.)(x\.com|t\.co|twitter\.com)$/.test(h) ? "x" :
        /(^|\.)threads\.(net|com)$/.test(h) ? "threads" :
        /(^|\.)instagram\.com$/.test(h) ? "insta" :
        /(^|\.)(facebook\.com|fb\.com|fb\.me)$/.test(h) ? "facebook" :
        /(^|\.)note\.com$/.test(h) ? "note" :
        /(^|\.)substack\.com$/.test(h) ? "substack" :
        /(^|\.)(youtube\.com|youtu\.be)$/.test(h) ? "youtube" :
        /(^|\.)(line\.me|lin\.ee)$/.test(h) ? "line" :
        h === "asoberu-otera.pages.dev" ? "takashima" : "other";
    }
    navigator.sendBeacon("/pv?p=" + encodeURIComponent(location.pathname) + (src ? "&s=" + src : ""));
  } catch (e) {}
})();
</script>
""".replace("__HOST__", SITE.split("//")[1])


def footer():
    entries = "\n".join(f'      <li><a href="/{h}">{l}</a></li>' for h, l in ENTRIES)
    return f"""<footer class="site-footer"><div class="wrap">
  <div class="fmap">
    <div><b>遊べるお寺プロジェクト｜全国</b><ul>
      <li><a href="/">トップ</a></li>
      <li><a href="/#news">お知らせ</a></li>
      <li><a href="/contact/">お問い合わせ</a></li>
      <li><a href="/tokushoho/">特定商取引法に基づく表記</a></li>
      <li><a href="/privacy/">個人情報の扱い</a></li>
    </ul></div>
    <div><b>遊べるお寺プロジェクトとは</b><ul>
      <li><a href="/toha/">遊べるお寺プロジェクトとは</a></li>
      <li><a href="/results/">実績</a></li>
      <li><a href="/about/">こーせんについて</a></li>
    </ul></div>
    <div><b>取り組み</b><ul>
      <li><a href="/dougu/"><small>自分の町で開く</small>やり方と道具</a></li>
      <li><a href="/takashimahjong/">たかしまーじゃん</a></li>
      <li><a href="/machi/">各地の会</a></li>
      <li><a href="/machi/takashima/">高島の会の事例集</a></li>
      <li><a href="/manabu/"><small>順番に学ぶ・聞いてみる</small>学ぶ・相談</a></li>
      <li><a href="/irai/"><small>団体・施設の方へ</small>ご依頼</a></li>
      <li><a href="/ouen/"><small>続けて応援したい方へ</small>応援する</a></li>
    </ul></div>
    <div><b>あなたの入口</b><ul>
{entries}
    </ul></div>
    <div><b>発信・受け取る</b><ul>
      <!--line--><li><a href="{{{{LINE}}}}" target="_blank" rel="noopener">公式LINE</a></li><!--else--><!--/line-->
      <li><a href="https://kosen3.substack.com/" target="_blank" rel="noopener">Substack</a></li>
      <li><a href="https://note.com/loyal_dill1011" target="_blank" rel="noopener">note</a></li>
      <li><a href="https://open.spotify.com/show/0341b4G5f3cORfWQrIJLD3" target="_blank" rel="noopener">ラジオ（Spotify）</a></li>
      <li><a href="https://www.youtube.com/@KosenCH" target="_blank" rel="noopener">YouTube</a></li>
      <li><a href="https://www.instagram.com/asoberu_otera/" target="_blank" rel="noopener">Instagram</a></li>
      <li><a href="{{{{TAKASHIMA}}}}">高島のサイト</a></li>
    </ul></div>
  </div>
  <p class="copy">© 2026 遊べるお寺プロジェクト</p>
</div></footer>
""" + SCRIPT + PV_SCRIPT + """</body>
</html>
"""


def fill(text, draft):
    # 全国版LINEが出るまでの切りかえ（LINE_OPEN）
    text = re.sub(r"<!--line-->(.*?)<!--else-->(.*?)<!--/line-->",
                  lambda m: m.group(1) if LINE_OPEN else m.group(2), text, flags=re.S)
    if draft:
        text = text.replace("<!--draft-->", "").replace("<!--/draft-->", "")
    else:
        text = re.sub(r"<!--draft-->.*?<!--/draft-->", "", text, flags=re.S)
    text = re.sub(r"\[\[本人が書く：(.+?)\]\]",
                  lambda m: f'<div class="kosen-box"><b>（本人が書く）</b>{m.group(1)}</div>', text)
    text = re.sub(r"\[\[(.+?)\]\]", lambda m: f'<span class="tag">{m.group(1)}</span>', text)
    # お店の住所が空のあいだは、押せない形にする（SHOP・SHOP_LINE など、SHOPで始まるもの全部）
    def shop_btn(m):
        url = LINKS.get(m.group(1), "")
        if url:
            return f'<a class="btn primary" href="{url}" target="_blank" rel="noopener">{m.group(2)}</a>'
        return f'<span class="btn wait">{m.group(2)}（お店は準備中）</span>'
    text = re.sub(r'<a class="btn primary" href="\{\{(SHOP[A-Z_]*)\}\}">(.+?)</a>', shop_btn, text)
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
        # トップの「参加する」「受け取る」の段は、ここで入れる（下のページの終わりと同じもの）
        body = body.replace("<!--SANKA-->", sanka_section()).replace("<!--UKETORU-->", uketoru_section())
        # 下のページの終わり（NOTの⑫・11/19）：そのページの帯（Substackの帯は「受け取る」と同じなので外す）→ 参加する → 受け取る
        end = "" if bnd is None else (("" if bnd == "substack" else band(bnd)) + sanka_section() + uketoru_section())
        fl = f'<a class="float-soudan" href="{FLOAT_SOUDAN[src]}">まずは<b>相談する</b></a>\n' if src in FLOAT_SOUDAN else ""
        html = head(title, desc, path) + header(nav, not public) + crumb(src, title) + body + fl + "</main>\n" + end + footer()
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
    # 11/29：検索向けのページの一覧（sitemap.xml）と、見た数を数える口（functions/pv.js）が知っているページの一覧を、PAGES から作る
    paths = ["/" + ("" if out == "index.html" else out.replace("index.html", "")) for src, out, *_ in PAGES if src not in ("thanks", "notfound")]
    sm = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>{SITE}{p}</loc></url>\n" for p in paths) + "</urlset>\n")
    open(os.path.join(root, "sitemap.xml"), "w", encoding="utf-8", newline="\n").write(sm)
    open(os.path.join(root, "functions", "pv-pages.js"), "w", encoding="utf-8", newline="\n").write(
        "// _build.py が作る（手で直さない）。見た数を数えるページの一覧\nexport const PAGES = "
        + json.dumps(paths + ["/contact/thanks/"], ensure_ascii=False) + ";\n"
        + "// ページの名前（/pv/count の表に出す）\nexport const NAMES = "
        + json.dumps({"/" + ("" if out == "index.html" else out.replace("index.html", "")): ("トップ" if src == "index" else title.split("｜")[0])
                      for src, out, title, *_ in PAGES if src != "notfound"}, ensure_ascii=False) + ";\n")
    print(f"{len(outs)}ページを書き出しました（札 {len(left)} 個）")


if __name__ == "__main__":
    main()
