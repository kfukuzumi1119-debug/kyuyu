# 今週は給油の買い時？（kyuyu.hibitool.com）を作る
# 使い方: python build.py   → docs/ に全ページ（GitHub Pages は main ブランチの /docs を公開）
# データは data/prices.json だけ（import_xlsx.py が資源エネルギー庁の週次 Excel から作る）
import io, os, json, shutil, html, datetime as dt
from prefs import PREFS

HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(HERE, 'docs')
SITE = 'https://kyuyu.hibitool.com/'
H = html.escape
SRC_URL = 'https://www.enecho.meti.go.jp/statistics/petroleum_and_lpgas/pl007/results.html'
FUELS = [('regular', 'レギュラー'), ('premium', 'ハイオク'), ('diesel', '軽油'), ('kerosene', '灯油（店頭）')]
FNAME = dict(FUELS)
UNIT = {'regular': '円/L', 'premium': '円/L', 'diesel': '円/L', 'kerosene': '円/18L'}
LABEL = {5: 'かなり安い・買い時', 4: '安め', 3: 'ふつう', 2: '高め', 1: '高い・急がないなら様子見'}
ADS = ('<meta name="google-adsense-account" content="ca-pub-3965836277553422">\n'
       '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-3965836277553422" crossorigin="anonymous"></script>\n')

if os.environ.get('KYUYU_NOADS'): ADS = ''  # 手元の確認用
D = json.load(io.open(os.path.join(HERE, 'data', 'prices.json'), encoding='utf-8'))
DATES = D['dates']
LAST = len(DATES) - 1
LD = dt.date.fromisoformat(DATES[LAST])
WD = '月火水木金土日'
def jd(s):
    d = dt.date.fromisoformat(s); return f'{d.year}年{d.month}月{d.day}日'
def md(s):
    d = dt.date.fromisoformat(s); return f'{d.month}/{d.day}'

def rate(fuel, name):
    """この1年（税が今と同じ週だけ）の中で、今の価格がどれくらい安いか → 星1〜5"""
    a = D['fuels'][fuel][name]
    tax = D['tax'].get(fuel)
    cur = a[LAST]
    if cur is None: return None
    win = [i for i in range(max(0, LAST - 51), LAST + 1) if a[i] is not None and (tax is None or tax[i] == tax[LAST])]
    n = len(win)
    cheaper = sum(1 for i in win if a[i] > cur)  # 今より高かった週
    share = cheaper / (n - 1) if n > 1 else 0.5
    s = 5 if share >= .8 else 4 if share >= .6 else 3 if share >= .4 else 2 if share >= .2 else 1
    prev = a[LAST - 1]
    p4 = a[LAST - 4] if LAST >= 4 else None
    vals = [a[i] for i in win]
    nat = D['fuels'][fuel]['全国'][LAST]
    return dict(p=cur, d=None if prev is None else round(cur - prev, 1), d4=None if p4 is None else round(cur - p4, 1),
                s=s, share=round(share, 2), n=n, lo=min(vals), hi=max(vals), nd=None if nat is None else round(cur - nat, 1),
                since=DATES[win[0]])

R = {f: {name: rate(f, name) for name in D['fuels'][f]} for f, _ in FUELS}

def stars(s):
    return '★' * s + '☆' * (5 - s)
def sign(v, unit='円'):
    if v is None: return '—'
    if abs(v) < 0.05: return '±0' + unit
    return ('+' if v > 0 else '−') + f'{abs(v):.1f}{unit}'
def yen(v, fuel='regular'):
    if v is None: return '—'
    return f'{v:,.0f}' if fuel == 'kerosene' else f'{v:.1f}'

def write(rel, s):
    p = os.path.join(PUB, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)

def ld(x): return '<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>\n'

def crumb_ld(name, url):   # 画面のパンくずと同じ内容
    return ld({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': '今週は給油の買い時？', 'item': SITE}, {'@type': 'ListItem', 'position': 2, 'name': name, 'item': url}]})

def page(rel, title, desc, body, depth, extra_head=''):
    up = '../' * depth
    url = SITE + rel.replace('index.html', '')
    return f'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{H(title)}</title>
<meta name="description" content="{H(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{H(title)}">
<meta property="og:description" content="{H(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}og-image.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{up}icon-180.png">
<link rel="stylesheet" href="{up}style.css?v={DATES[LAST]}">
{'<meta name="robots" content="noindex,follow">' + chr(10) if rel.startswith('p/') else ADS}{extra_head}</head>
<body>
<header class="top"><div class="in">
  <a class="logo" href="{up}"><span class="mark">⛽</span><span><b>今週は給油の買い時？</b><small>都道府県別ガソリン価格の5段階評価</small></span></a>
  <nav><a href="{up}#all">全国</a><a href="{up}#map">近くのスタンド</a><a href="{up}about/">見方・出典</a></nav>
</div></header>
<main class="in">
{body}
</main>
<footer><div class="in">
  <p>価格は都道府県の平均です。お店ごとの価格ではありません。出典：資源エネルギー庁「石油製品価格調査」（<a href="{SRC_URL}">{SRC_URL}</a>）を加工して作成。{jd(DATES[LAST])}（月）時点の調査。</p>
  <p>スタンドの地図：© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors</p>
  <p><a href="https://hibitool.com/">ひびツール</a> ・ <a href="{up}about/">このサイトについて</a> ・ <a href="https://hibitool.com/yomimono/">読み物</a> ・ <a href="https://hibitool.com/about.html">運営者情報</a> ・ <a href="https://hibitool.com/contact.html">お問い合わせ</a> ・ <a href="https://hibitool.com/privacy.html">プライバシーポリシー</a></p>
</div></footer>
<script src="{up}app.js?v={DATES[LAST]}"></script>
</body>
</html>
'''

def card_html(name, label):
    """都道府県のカード（JS が無くても読める中身。JS は燃料の切り替えとグラフを足す）"""
    r = R['regular'][name]
    rows = ''.join(f'<tr><th>{FNAME[f]}</th><td class="num">{yen(R[f][name]["p"], f)}<small>{UNIT[f]}</small></td><td class="st s{R[f][name]["s"]}">{stars(R[f][name]["s"])}</td><td>{sign(R[f][name]["d"])}</td></tr>'
                   for f, _ in FUELS if R[f].get(name))
    return f'''<section class="card" id="card" data-pref="{H(name)}">
  <div class="card-head"><h2><span id="c-name">{H(label)}</span>の{md(DATES[LAST])}時点</h2>
    <div class="tabs" id="fuel-tabs">{''.join(f'<button data-f="{f}"' + (' class="on"' if f == 'regular' else '') + f'>{n}</button>' for f, n in FUELS)}</div></div>
  <div class="verdict s{r["s"]}" id="c-verdict">
    <div class="big"><span class="stars">{stars(r["s"])}</span><b id="c-label">{LABEL[r["s"]]}</b></div>
    <div class="price"><span id="c-fuel">レギュラー</span> <b id="c-price">{yen(r["p"])}</b><small id="c-unit">円/L</small></div>
    <ul class="facts">
      <li>先週より <b id="c-d">{sign(r["d"])}</b></li>
      <li>4週前より <b id="c-d4">{sign(r["d4"])}</b></li>
      <li>全国平均より <b id="c-nd">{sign(r["nd"])}</b></li>
    </ul>
    <p class="why" id="c-why">この1年（{md(r["since"])}〜）の{r["n"]}週のうち、今より高かった週が{round(r["share"] * 100)}%。最安{yen(r["lo"])}円・最高{yen(r["hi"])}円。</p>
  </div>
  <div class="chart-box">
    <div class="chart-head"><h3>価格の推移</h3><div class="tabs small" id="range-tabs"><button data-r="52" class="on">1年</button><button data-r="156">3年</button><button data-r="520">10年</button><button data-r="0">全期間</button></div></div>
    <div id="chart" class="chart" aria-label="価格の推移グラフ"></div>
  </div>
  <table class="mini"><caption>4種類の今週の価格</caption><tr><th>種類</th><th>価格</th><th>評価</th><th>先週比</th></tr>{rows}</table>
</section>'''

def all_table(depth):
    up = '../' * depth
    rows = []
    for name, full, slug, *_ in PREFS:
        r = R['regular'][name]
        rows.append(f'<tr data-pref="{name}"><th><a href="{up}p/{slug}/">{full}</a></th><td class="num">{yen(r["p"])}</td><td class="st s{r["s"]}">{stars(r["s"])}</td><td>{sign(r["d"])}</td><td>{sign(r["nd"])}</td></tr>')
    return f'''<section id="all" class="block">
  <div class="chart-head"><h2>全国の今週の買い時</h2><div class="tabs small" id="all-tabs">{''.join(f'<button data-f="{f}"' + (' class="on"' if f == 'regular' else '') + f'>{n}</button>' for f, n in FUELS)}</div></div>
  <p class="small">★が多いほど、その県のこの1年の中で今が安い（買い時）という意味です。県どうしの安さの比べではありません。見出しを押すと並べ替えできます。</p>
  <div class="tbl"><table id="all-table"><thead><tr><th data-k="i">都道府県</th><th data-k="p">価格（円/L）</th><th data-k="s">買い時</th><th data-k="d">先週比</th><th data-k="nd">全国比</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
</section>'''

MAP = '''<section id="map" class="block">
  <h2>近くのガソリンスタンド</h2>
  <p class="small">現在地の近く（約5km）のスタンドを地図に出します。セルフかどうか・ブランドは OpenStreetMap の登録情報で、すべてのお店が載っているわけではありません。価格は出していません。</p>
  <button class="btn" id="map-btn">近くのスタンドを地図で見る</button> <span class="small" id="map-msg"></span>
  <div id="map-area" class="map" hidden></div>
  <ul id="map-list" class="stlist"></ul>
</section>'''

def nearest_note():
    return '<p class="small" id="loc-note">都道府県は下の一覧から選ぶか、<button class="link" id="geo-btn">現在地から選ぶ</button>。前に選んだ県を覚えます。</p>'

def pref_select(cur=None):
    return '<label class="sel">都道府県 <select id="pref-sel">' + ''.join(f'<option value="{n}"' + (' selected' if n == cur else '') + f'>{f}</option>' for n, f, *_ in PREFS) + '</select></label>'

# ---------------- データ（JS 用） ----------------
if os.path.isdir(PUB):
    for fn in os.listdir(PUB):
        if fn in ('CNAME',): continue
        p = os.path.join(PUB, fn)
        if os.path.isdir(p): shutil.rmtree(p, ignore_errors=True)
        else: os.remove(p)
os.makedirs(PUB, exist_ok=True)
latest = {'date': DATES[LAST], 'label': LABEL, 'unit': UNIT, 'fuels': {f: R[f] for f, _ in FUELS},
          'prefs': [[n, f, s, la, lo] for n, f, s, la, lo in PREFS]}
write('data/latest.json', json.dumps(latest, ensure_ascii=False, separators=(',', ':')))
nat = {f: D['fuels'][f]['全国'] for f, _ in FUELS}
for name, full, slug, *_ in PREFS + [('全国', '全国', 'zenkoku', 0, 0)]:
    write(f'data/p/{slug}.json', json.dumps({'dates': DATES, 'fuels': {f: D['fuels'][f][name] for f, _ in FUELS}, 'nat': nat,
                                             'tax': {k: [DATES[i] for i in range(1, len(v)) if v[i] != v[i - 1]] for k, v in D['tax'].items()}},
                                            separators=(',', ':')))

# ---------------- トップ ----------------
rn = R['regular']['全国']
cheap = sorted([p for p in PREFS], key=lambda p: R['regular'][p[0]]['p'])[:5]
best = [p for p in PREFS if R['regular'][p[0]]['s'] >= 4]
intro = (f'<section class="hero"><h1>今週は給油の買い時？</h1>'
         f'<p class="lead">{jd(DATES[LAST])}（月）時点の全国平均はレギュラー<b>{yen(rn["p"])}円</b>（先週より{sign(rn["d"])}）。'
         f'都道府県ごとに、今の価格がこの1年の中で安いか高いかを5段階で表示します。'
         + (f'いま買い時（★4以上）は{len(best)}都道府県です。</p>' if best else 'いまは★4以上（買い時）の都道府県はなく、全体にこの1年で高めの時期です。</p>')
         + f'<div class="pick">{pref_select("神奈川")}{nearest_note()}</div></section>')
TOP_QA = [('★はどうやって付けていますか？', 'この1年の各週の価格と今の価格を比べ、今より高かった週の割合で決めています。たとえば52週のうち42週が今より高ければ約81%で★5です。税の額が変わったときは、変わったあとの週だけで比べます。'),
       ('★が多い県は、ほかの県より安いのですか？', '違います。★はその県の中での比べ方です。もともと高い県でも、この1年の中で安ければ★は多くなります。県どうしの安さは価格の列で比べてください。'),
       ('近所のお店の価格と違うのはなぜ？', '載せているのは都道府県の平均だからです。お店の価格は、立地や会員割引で平均より上にも下にもなります。'),
       ('価格はいつ更新されますか？', '資源エネルギー庁が毎週月曜に調べた価格を、水曜の公表後に反映します。月曜から水曜のあいだは、前の週の価格が出ています。'),
       ('来週の価格は分かりますか？', '予想は出していません。推移のグラフと「先週より」「4週前より」の数字から、上がっているか下がっているかを見てください。')]
HOWTO = '''
<section class="block tsukaikata"><h2>このページの使い方</h2>
<ol>
  <li>都道府県を選ぶか、「現在地から選ぶ」を押します。選んだ県は次に開いたときも残っています。</li>
  <li>レギュラー・ハイオク・軽油・灯油から、入れる燃料を選びます。</li>
  <li>★の数を見ます。★4以上ならこの1年の中では安い時期、★2以下なら高い時期です。</li>
  <li>「価格の推移」のグラフで、下がっている途中か、上がり始めたところかを確かめます。</li>
</ol></section>
<section class="block tsukaikata"><h2>こんなときに便利</h2>
<ul>
  <li><b>満タンにするか、必要な分だけ入れるか</b>：★が多い週は満タンに、★が少なく価格が下がり続けている週は半分だけ入れて翌週を待つ、という使い分けができます。1Lあたり5円の差は、40L入れると200円です。</li>
  <li><b>遠出や帰省の前</b>：通り道の県を一覧で見比べると、出発前に入れるか、途中の県で入れるかの参考になります。</li>
  <li><b>冬の灯油の買い置き</b>：灯油は18Lあたりの価格で出しています。寒くなる前から推移を見ておくと、買い足す時期を決めやすくなります。</li>
</ul></section>
<section class="block tsukaikata"><h2>よくある質問</h2><dl>''' + ''.join(f'<dt>{H(q)}</dt><dd>{H(a)}</dd>' for q, a in TOP_QA) + '</dl></section>'
body = intro + card_html('神奈川', '神奈川県') + all_table(0) + MAP + f'''
<section class="block"><h2>レギュラーが安い都道府県（今週）</h2><ol class="rank">{''.join(f'<li><a href="p/{p[2]}/">{p[1]}</a> {yen(R["regular"][p[0]]["p"])}円</li>' for p in cheap)}</ol>
<p class="small">都道府県ごとのページでは、2004年からの価格の推移を見られます。</p></section>''' + HOWTO
write('index.html', page('index.html', f'今週は給油の買い時？｜都道府県別ガソリン価格（{md(DATES[LAST])}時点）の5段階評価',
                         f'{jd(DATES[LAST])}時点の全国平均はレギュラー{yen(rn["p"])}円。都道府県ごとに、今のガソリン・軽油・灯油の価格がこの1年で安いか高いかを★5段階で表示。推移グラフと近くのスタンドの地図つき。',
                         body, 0, ld({'@context': 'https://schema.org', '@type': 'WebApplication', 'name': '今週は給油の買い時？', 'url': SITE,
                                      'description': '都道府県ごとに、今のガソリン・軽油・灯油の価格がこの1年で安いか高いかを5段階で表示するツール',
                                      'applicationCategory': 'UtilitiesApplication', 'operatingSystem': 'Web', 'inLanguage': 'ja',
                                      'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'JPY'}})
                         + ld({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in TOP_QA]})))

# ---------------- 都道府県ページ ----------------
for name, full, slug, la, lo in PREFS:
    r = R['regular'][name]
    others = ''.join(f'<li><a href="../{s}/">{f}</a></li>' for n, f, s, *_ in PREFS if s != slug)
    recent = ''.join(f'<tr><th>{md(DATES[i])}</th>' + ''.join(f'<td class="num">{yen(D["fuels"][f][name][i], f)}</td>' for f, _ in FUELS) + '</tr>' for i in range(LAST, max(-1, LAST - 8), -1))
    body = (f'<p class="crumb"><a href="../../">今週は給油の買い時？</a> ＞ {full}</p>'
            f'<section class="hero"><h1>{full}のガソリン価格｜今週は買い時？</h1>'
            f'<p class="lead">{full}の{jd(DATES[LAST])}（月）時点のレギュラーは<b>{yen(r["p"])}円</b>（先週より{sign(r["d"])}、全国平均より{sign(r["nd"])}）。'
            f'この1年の中では<b>「{LABEL[r["s"]]}」（{stars(r["s"])}）</b>です。'
            f'ハイオク{yen(R["premium"][name]["p"])}円、軽油{yen(R["diesel"][name]["p"])}円、灯油は18Lで{yen(R["kerosene"][name]["p"], "kerosene")}円。</p>'
            f'<div class="pick">{pref_select(name)}</div></section>'
            + card_html(name, full) +
            f'<section class="block"><h2>{full}の最近8週の価格（円）</h2><div class="tbl"><table><tr><th>調査日</th>' + ''.join(f'<th>{n}</th>' for _, n in FUELS) + f'</tr>{recent}</table></div>'
            f'<p class="small">灯油は店頭で18Lを買うときの価格。毎週月曜の調査で、水曜に公表されます。</p></section>'
            + MAP + f'<section class="block"><h2>ほかの都道府県</h2><ul class="prefs">{others}</ul></section>')
    write(f'p/{slug}/index.html', page(f'p/{slug}/index.html', f'{full}のガソリン価格 {md(DATES[LAST])}時点 レギュラー{yen(r["p"])}円｜今週は買い時？',
                                       f'{full}の{jd(DATES[LAST])}時点のガソリン価格はレギュラー{yen(r["p"])}円（先週より{sign(r["d"])}）。この1年の中で「{LABEL[r["s"]]}」。ハイオク・軽油・灯油の価格と2004年からの推移グラフ、近くのスタンドの地図。',
                                       body, 2, f'<script>window.PREF="{name}";</script>\n' + crumb_ld(full, SITE + f'p/{slug}/')))

# ---------------- 見方・出典 ----------------
about = f'''<p class="crumb"><a href="../">今週は給油の買い時？</a> ＞ このサイトについて</p>
<section class="block prose"><h1>見方・計算方法・出典</h1>
<h2>「買い時」の星の付け方</h2>
<p>その都道府県の、この1年（最大52週）の毎週の価格を並べて、今週の価格より高かった週がどれくらいあるかで決めます。</p>
<table><tr><th>★5 かなり安い・買い時</th><td>この1年で、今より高かった週が8割以上</td></tr><tr><th>★4 安め</th><td>6割以上</td></tr><tr><th>★3 ふつう</th><td>4割以上</td></tr><tr><th>★2 高め</th><td>2割以上</td></tr><tr><th>★1 高い</th><td>2割未満（この1年で高い方）</td></tr></table>
<p>ガソリンは2026年1月にガソリン税（暫定税率）がなくなり、軽油も2026年4月に軽油引取税が下がりました。税の額が違う週どうしを比べると「安い」と出すぎるので、<b>今と同じ税の週だけ</b>で比べています。</p>
<p>★は「その県の中で、今が安い時期かどうか」です。県どうしの安さを比べるときは「全国比」を見てください。</p>
<h2>来週の値段は？</h2>
<p>このサイトは予想はしません。先週比・4週前比の向きで、上がっている途中か下がっている途中かの目安にしてください。</p>
<h2>データの出典</h2>
<p>価格：資源エネルギー庁「石油製品価格調査」給油所小売価格調査（<a href="{SRC_URL}">{SRC_URL}</a>）を加工して作成。毎週月曜時点の価格を、水曜14時に公表しています。消費税込み、現金で買うときの都道府県の平均です。灯油は店頭で18Lを買うときの価格です。</p>
<p>スタンドの地図：© OpenStreetMap contributors（<a href="https://www.openstreetmap.org/copyright">ODbL</a>）。セルフ・ブランドは登録している人の情報で、抜けや古い情報があることがあります。</p>
<p>お店ごとの価格は扱っていません。価格比較サイトの情報や地図サービスの口コミを集めて使うことはしていません。</p>
<h2>更新</h2>
<p>毎週、資源エネルギー庁の公表のあとに更新します（{jd(DATES[LAST])}時点のデータまで）。</p>
</section>'''
write('about/index.html', page('about/index.html', '見方・計算方法・出典｜今週は給油の買い時？', '★5段階の付け方、税が変わった週の扱い、データの出典（資源エネルギー庁「石油製品価格調査」・OpenStreetMap）。', about, 1, crumb_ld('このサイトについて', SITE + 'about/')))

# ---------------- その他 ----------------
for fn in ('style.css', 'app.js', 'favicon.svg', 'icon-180.png', 'og-image.png'):
    p = os.path.join(HERE, 'src', fn)
    if os.path.exists(p): shutil.copyfile(p, os.path.join(PUB, fn))
shutil.copytree(os.path.join(HERE, 'data', 'st'), os.path.join(PUB, 'data', 'st'), dirs_exist_ok=True)  # スタンドの位置（stations.py が作る）
write('CNAME', 'kyuyu.hibitool.com\n')
write('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n')
# AdSense 対策（2026-12-23）：県別ページは文面がほぼ同じなので noindex・広告なし・サイトマップ外
urls = [SITE, SITE + 'about/']
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + ''.join(f'  <url><loc>{u}</loc><lastmod>{DATES[LAST]}</lastmod></url>\n' for u in urls) + '</urlset>\n')
print('ok', DATES[LAST], len(urls), 'pages', '全国レギュラー', rn['p'], stars(rn['s']))
