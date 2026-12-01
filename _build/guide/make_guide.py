"""健康経営 はじめの一歩ガイド（PDF）を作る。
2026-12-01 安部さん指示「運動に特化した健康経営だとダメ。ちゃんと課題に沿って施策をする PDF に変えて」
「HAKI pro オリジナルのアンケートはなし。協力会社のアンケート（無料）を受けてもらう」。
流れ：無料のアンケート → 課題が見える → 課題に合わせた施策 → 確かめる。協力会社の名前は書かない。

使い方：python3 _build/guide/make_guide.py 出力先.pdf
  ① HTML を作る ② Chromium（render.cjs）で PDF にする ③ PyMuPDF でチェック欄・記入欄（印刷しなくても入力できる）を付ける
"""
import sys, os, json
import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "assets/doc/haki-pro-kenko-keiei.pdf")
LOGO = "file://" + os.path.join(ROOT, "assets/img/logo-white.png")
LOGO_DARK = "file://" + os.path.join(ROOT, "assets/img/logo.png")
TITLE = "健康経営 はじめの一歩ガイド"
C6 = ["#e60312", "#b30281", "#1d2286", "#0881cb", "#42af38", "#e0b400"]

CHECKS = [
    "健康診断で「要再検査」「要精密検査」の人がいる", "肩こり・腰痛を訴える人が多い",
    "座りっぱなし・立ちっぱなしの仕事が多い", "食事が不規則・外食が多い社員が多いと思う",
    "「疲れが取れない」「眠れない」という声がある", "ストレスや気分の落ち込みで休む人がいた",
    "この1年で、体調を理由に辞めた人がいた", "社員の平均年齢が上がってきている",
    "採用の募集を出しても、人が集まりにくい", "健康づくりの担当者が決まっていない",
]
MEASURES = [
    ("肩こり・腰痛・運動不足", "出張運動指導", "月1回・60分。専門家が会社に伺い、テーマを変えて行います。年2回の体力測定つき。"),
    ("食事の乱れ・体重", "栄養調査", "入力した食事を大学の研究室が評価し、結果をお返しします（年4回）。"),
    ("ストレス・気分の落ち込み", "ストレスチェック", "疲れの度合いを、体・心・総合の3つで返します。リスクの高い方はご担当者に個別にお知らせします（年4回）。"),
    ("相談できる人がいない", "健康・メンタルヘルス LINE 相談窓口", "看護師・薬剤師・理学療法士・管理栄養士などが、LINE でお答えします。"),
    ("健康診断のあと、病院に行かない", "産業医の選任", "医師による職場の見回りと、健康に問題のある方への対応を、まとめてお引き受けします。"),
    ("健康のことを知らない", "健康セミナー", "運動と食事を中心に、すぐできる健康法を講義と実技で。ご家族にも伝えられる内容です。"),
    ("職場に活気がない", "覇氣セミナー", "元プロ野球選手の安部友裕が、結果が出ないときの乗り越え方と、体と心の整え方を話します。"),
]


def head(n, label, title, sub=""):
    return (f'<div class="kick"><i></i>{n}　{label}</div><h2>{title}</h2>' + (f'<p class="sub">{sub}</p>' if sub else ""))


def foot(no):
    return f'<div class="foot"><span>{TITLE}</span><span>{no}</span></div>'


def pages():
    P = []
    # 1 表紙
    P.append(f'''<section class="pg night cover"><div class="bar"></div><img class="logo" src="{LOGO}" alt="">
      <div class="kick light"><i></i>社内で検討・提案するための資料</div>
      <h1>健康経営<br>はじめの一歩ガイド</h1>
      <p class="lead">無料のアンケートで会社の課題を見つけ、<br>課題に合った施策を打つまで。</p>
      <p class="co">株式会社HAKI pro</p>
      <svg class="pulse" viewBox="0 0 420 200"><polyline points="0,100 110,100 125,88 140,100 160,100 172,10 186,150 198,100 225,100 245,84 262,100 420,100"/></svg></section>''')
    # 2 目次
    items = [("職場の健康<br>セルフチェック", "10問で、課題の目安をつかみます。", 3),
             ("健康経営の<br>進め方", "アンケートから施策まで、4つの段階。", 4),
             ("課題と施策の<br>組み合わせ", "見えた課題に、どの施策を当てるか。", 5),
             ("費用の<br>考え方", "人が1人辞めたときの費用と比べます。", 6),
             ("認定までの<br>カレンダー", "健康経営優良法人の申請と発表の時期。", 7),
             ("導入検討<br>シート", "課題・施策・時期を書き込めます。", 8)]
    cells = "".join(f'<div class="toc" style="--c:{C6[i]}"><b>0{i+1}</b><h3>{t}</h3><p>{d}</p><span>P.{p}</span></div>' for i, (t, d, p) in enumerate(items))
    P.append(f'''<section class="pg">{'<div class="bar"></div>'}{head("", "この資料でわかること", "課題を見つけて、課題に合った手を打つ")}
      <p class="sub">チェック欄と記入欄は、印刷しなくても、パソコンやスマホでそのまま入力できます。</p>
      <div class="tocs">{cells}</div>{foot(2)}</section>''')
    # 3 セルフチェック
    cb = "".join(f'<div class="ck"><span class="box" data-cb="c{i}"></span>{t}</div>' for i, t in enumerate(CHECKS))
    P.append(f'''<section class="pg"><div class="bar"></div>{head("01", "職場の健康セルフチェック", "当てはまるものに、チェックを入れてください", "四角を押すと、パソコンやスマホでそのままチェックできます。")}
      <div class="cks">{cb}</div>
      <div class="res">
        <div style="--c:#42af38"><b>0〜2個</b>今の良い状態を保つために、社員の声を一度確かめておきましょう。</div>
        <div style="--c:#e0a000"><b>3〜5個</b>課題が出始めています。どこに課題があるかを、アンケートで確かめましょう。</div>
        <div style="--c:#e60312"><b>6個以上</b>会社として取り組む時期です。アンケートの結果から、順番をつけて手を打ちましょう。</div>
      </div>{foot(3)}</section>''')
    # 4 進め方
    steps = [("無料のアンケート", "担当者が伺い、社員さまにアンケートに答えていただきます。"),
             ("課題が見える", "結果から、会社の健康の課題と、手をつける順番が分かります。"),
             ("課題に合わせた施策", "運動・食事・心の健康など、課題に合う施策を選んで行います。"),
             ("確かめて、次へ", "取り組みの記録と変化を確かめ、次の年の施策に生かします。")]
    st = "".join(f'<div class="st" style="--c:{C6[i]}"><b>0{i+1}</b><h3>{t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(steps))
    P.append(f'''<section class="pg"><div class="bar"></div>{head("02", "健康経営の進め方", "最初にするのは、社員の今を知ること。", "思いつきの施策は続きません。課題を確かめてから、打つ手を決めます。")}
      <div class="sts">{st}</div>
      <div class="band"><b>0<small>円</small></b><p><strong>アンケートは、無料です。</strong>お申し込みのあと、担当者からご連絡し、伺う日を決めます。</p></div>{foot(4)}</section>''')
    # 5 課題と施策
    rows = "".join(f'<tr><th>{a}</th><td class="ar">→</td><td><b>{b}</b><span>{c}</span></td></tr>' for a, b, c in MEASURES)
    P.append(f'''<section class="pg"><div class="bar"></div>{head("03", "課題と施策の組み合わせ", "見えた課題に、合う施策を当てる。", "施策は、アンケートの結果を見てから一緒に決めます。1つから始められます。体にさわる施術は行いません。")}
      <table class="mt"><tbody>{rows}</tbody></table>{foot(5)}</section>''')
    # 6 費用
    P.append(f'''<section class="pg"><div class="bar"></div>{head("04", "費用の考え方", "人が1人辞めると、採用だけで約31万円")}
      <div class="cost">
        <div class="big"><p>中途採用 1人あたりの採用費（目安）</p><b>約31<small>万円</small></b>
          <p class="s">中途採用にかかった費用は、1社あたり年間平均650.6万円。採用した人数は平均20.8人。割ると1人あたり約31万円です。<br>ここに、引き継ぎや教育の時間は入っていません。</p>
          <p class="src">出典：マイナビ「中途採用状況調査2025年版」（2024年の実績）をもとに試算</p></div>
        <div class="cl">
          <div><h3>アンケート</h3><p><b>無料</b>　担当者が伺います。</p></div>
          <div><h3>施策</h3><p>選ぶ施策と人数に合わせて、お見積りします。<br>例：月1回の運動指導は 月50,000円〜（〜20名・税別・交通費別）。</p></div>
          <div><h3>考え方の目安</h3><p>施策の1年分の費用と、体調を理由にした退職を1人防げたときの費用を比べてみてください。</p></div>
        </div></div>{foot(6)}</section>''')
    # 7 カレンダー
    months = "".join(f'<div class="m{" on" if m in (8, 9, 10) else ""}{" pub" if m == 3 else ""}"><b>{m}月</b><span>{"認定の発表" if m == 3 else "申請" if m in (8, 9, 10) else ""}</span></div>' for m in range(1, 13))
    P.append(f'''<section class="pg"><div class="bar"></div>{head("05", "認定までのカレンダー", "申請は年に1回、夏から秋。発表は翌年の3月。")}
      <div class="cal3">
        <div><h3>いつでも：健康宣言</h3><p>協会けんぽ広島支部の「ひろしま企業健康宣言」へのエントリー（無料）。申請の前提になります。</p></div>
        <div><h3>8月〜10月中旬：申請</h3><p>経済産業省の「ACTION！健康経営」から申請します。アンケートと施策の記録があると、申請書を書きやすくなります。</p></div>
        <div><h3>翌年3月：認定の発表</h3><p>認定されると、ホームページや名刺に認定マークを使えます。</p></div>
      </div>
      <div class="months">{months}</div>
      <p class="note">中小規模法人部門の場合。2026年は8月17日〜10月16日が申請期間でした（健康経営優良法人2027）。期間と要件は毎年見直されます。申請する年の内容は「ACTION！健康経営」で確認してください。</p>{foot(7)}</section>''')
    # 8 シート
    fields = [("目的", "例：体調を理由にした退職を減らす／健康経営優良法人の認定を目指す"),
              ("セルフチェックで当てはまった項目", "P.3 の結果"),
              ("アンケートで分かった課題", "アンケートの結果から書き写す"),
              ("優先して取り組む課題と施策", "P.5 の組み合わせから選ぶ"),
              ("対象の人数", "人数"),
              ("開始の時期", "申請は毎年8月〜10月中旬")]
    fs = "".join(f'<div class="fd"><h3>{a}</h3><div class="in" data-tf="f{i}"><span>{b}</span></div></div>' for i, (a, b) in enumerate(fields))
    P.append(f'''<section class="pg"><div class="bar"></div>{head("06", "導入検討シート", "書き込んで、社内の検討に。", "パソコンやスマホで、欄をそのまま入力できます。印刷して書き込むこともできます。")}
      <div class="fds">{fs}</div>{foot(8)}</section>''')
    # 9 申し込み
    P.append(f'''<section class="pg night end"><div class="bar"></div><img class="logo" src="{LOGO}" alt="">
      <div class="kick light"><i></i>お申し込み・お問い合わせ</div>
      <h1 class="h1s">まずは、無料のアンケートから。</h1>
      <p class="lead">お申し込みのあと、担当者からご連絡し、伺う日を決めます。<br>結果を見ながら、御社の課題に合う施策をご提案します。</p>
      <div class="ct"><div><span>お申し込み</span><b>haki-pro.com/health-management/survey</b></div>
        <div><span>メール</span><b>info@haki-pro.com</b></div></div>
      <p class="co">株式会社HAKI pro　〒733-0001 広島市西区大芝2丁目9-2</p></section>''')
    return P


CSS = """
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700;900&display=swap');
@page { size: 960px 540px; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: 'Noto Sans JP', sans-serif; color: #111; font-weight: 500; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.pg { width: 960px; height: 540px; position: relative; overflow: hidden; padding: 52px 60px 0; background: #f3f5f9; page-break-after: always; }
.bar { position: absolute; top: 0; left: 0; right: 0; height: 5px; background: linear-gradient(90deg,#e60312,#b30281,#1d2286,#0881cb,#42af38,#fee003); }
.night { background: radial-gradient(120% 120% at 80% 20%, #172036, #070a14 60%); color: #f4f5fa; }
.logo { height: 22px; position: absolute; top: 44px; left: 72px; }
.kick { display: flex; align-items: center; gap: 12px; font-size: 11px; font-weight: 700; letter-spacing: .16em; color: #222; }
.kick i { width: 28px; height: 2px; background: linear-gradient(90deg,#e60312,#b30281,#0881cb,#42af38); }
.kick.light { color: #c9cde0; }
h1 { font-weight: 900; font-size: 46px; line-height: 1.32; letter-spacing: .04em; margin-top: 22px; }
h2 { font-weight: 900; font-size: 28px; letter-spacing: .02em; margin-top: 14px; }
.sub { font-size: 12px; color: #333; margin-top: 10px; }
.cover, .end { padding: 150px 72px 0; }
.cover .lead, .end .lead { font-size: 15px; line-height: 1.9; color: #eceef5; margin-top: 26px; letter-spacing: 0; }
.co { position: absolute; bottom: 40px; left: 72px; font-size: 11px; color: #7d84a0; letter-spacing: .06em; }
.pulse { position: absolute; right: 0; top: 120px; width: 420px; }
.pulse polyline { fill: none; stroke: url(#g); stroke: #0881cb; stroke-width: 3; }
.foot { position: absolute; bottom: 18px; left: 60px; right: 60px; display: flex; justify-content: space-between; font-size: 9px; color: #666; letter-spacing: .08em; }
.tocs { display: grid; grid-template-columns: repeat(3, 1fr); gap: 26px 36px; margin-top: 30px; }
.toc { border-top: 2px solid var(--c); padding-top: 12px; position: relative; }
.toc b { font-size: 11px; color: var(--c); letter-spacing: .08em; }
.toc h3 { font-size: 17px; font-weight: 900; line-height: 1.4; margin-top: 6px; }
.toc p { font-size: 12px; color: #222; margin-top: 6px; line-height: 1.7; }
.toc span { position: absolute; top: 12px; right: 0; font-size: 10px; color: #666; }
.cks { display: grid; grid-template-columns: 1fr 1fr; gap: 0 40px; margin-top: 22px; }
.ck { display: flex; align-items: center; gap: 14px; font-size: 13.5px; font-weight: 500; padding: 8px 0; border-bottom: 1px solid #dde1ea; }
.box { width: 18px; height: 18px; border: 1.6px solid #222; border-radius: 2px; flex: none; background: #fff; }
.res { display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; margin-top: 18px; }
.res div { border-top: 3px solid var(--c); background: #fff; padding: 12px 16px; font-size: 11.5px; line-height: 1.7; color: #222; }
.res b { display: block; color: var(--c); font-size: 15px; font-weight: 900; margin-bottom: 4px; }
.sts { display: grid; grid-template-columns: repeat(4, 1fr); gap: 30px; margin-top: 34px; }
.st { border-top: 2px solid var(--c); padding-top: 14px; position: relative; }
.st:not(:last-child)::after { content: ""; position: absolute; top: -6px; right: -20px; width: 9px; height: 9px; border-top: 2px solid var(--c); border-right: 2px solid var(--c); transform: rotate(45deg); }
.st b { font-size: 12px; color: var(--c); letter-spacing: .08em; }
.st h3 { font-size: 18px; font-weight: 900; margin-top: 8px; }
.st p { font-size: 12.5px; color: #222; margin-top: 10px; line-height: 1.8; }
.band { position: absolute; left: 60px; right: 60px; bottom: 70px; display: flex; align-items: center; gap: 28px; border-top: 2px solid #0b1020; padding-top: 16px; }
.band > b { font-size: 60px; font-weight: 900; color: #e60312; line-height: 1; letter-spacing: -.02em; }
.band > b small { font-size: 24px; margin-left: 4px; }
.band p { font-size: 15px; line-height: 1.7; color: #111; }
.band strong { display: block; font-size: 22px; font-weight: 900; }
.mt { width: 100%; border-collapse: collapse; margin-top: 12px; }
.mt thead th, .mt thead td { font-size: 10.5px; color: #666; font-weight: 700; text-align: left; padding: 0 0 6px; letter-spacing: .08em; }
.mt tbody tr { border-top: 1px solid #dde1ea; }
.mt tbody th { width: 220px; text-align: left; font-size: 13px; font-weight: 700; padding: 6px 0; vertical-align: top; }
.mt .ar { width: 34px; color: #0881cb; font-weight: 900; padding-top: 6px; vertical-align: top; }
.mt tbody td b { display: block; font-size: 12.5px; font-weight: 900; padding-top: 6px; }
.mt tbody td span { display: block; font-size: 10px; color: #222; line-height: 1.5; padding: 1px 0 5px; }
.note { font-size: 10px; color: #444; margin-top: 10px; line-height: 1.7; }
.cost { display: grid; grid-template-columns: 1fr 1fr; gap: 40px; margin-top: 24px; }
.big { border-top: 2px solid #e60312; padding-top: 14px; }
.big p { font-size: 12px; color: #222; }
.big > b { display: block; font-size: 64px; font-weight: 900; color: #e60312; line-height: 1.2; margin-top: 8px; }
.big small { font-size: 22px; margin-left: 4px; }
.big .s { font-size: 11.5px; line-height: 1.8; margin-top: 10px; }
.big .src { font-size: 9.5px; color: #666; margin-top: 10px; }
.cl div { border-top: 1px solid #c9cede; padding: 12px 0 14px; }
.cl h3 { font-size: 14px; font-weight: 900; }
.cl p { font-size: 12px; color: #222; margin-top: 4px; line-height: 1.8; }
.cl p b { color: #e60312; font-size: 16px; }
.cal3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 30px; margin-top: 24px; }
.cal3 div { border-top: 2px solid #0881cb; padding-top: 12px; }
.cal3 h3 { font-size: 14px; font-weight: 900; }
.cal3 p { font-size: 11.5px; color: #222; margin-top: 6px; line-height: 1.8; }
.months { display: grid; grid-template-columns: repeat(12, 1fr); gap: 4px; margin-top: 28px; }
.months div { background: #fff; padding: 10px 6px; height: 64px; font-size: 11px; }
.months b { display: block; font-weight: 900; }
.months span { font-size: 10px; font-weight: 700; }
.months .on { background: #0881cb; color: #fff; }
.months .pub { background: #e60312; color: #fff; }
.fds { display: grid; grid-template-columns: 1fr 1fr; gap: 16px 36px; margin-top: 22px; }
.fd h3 { font-size: 13px; font-weight: 900; }
.in { height: 56px; background: #fff; border: 1px solid #c9cede; margin-top: 6px; padding: 8px 10px; font-size: 10.5px; color: #888; }
.h1s { font-size: 38px; }
.ct { display: flex; gap: 60px; margin-top: 40px; }
.ct span { display: block; font-size: 11px; color: #9aa0bb; letter-spacing: .1em; }
.ct b { display: block; font-size: 19px; font-weight: 700; margin-top: 6px; }

p, td span, .ck, .res div, .in { letter-spacing: 0; font-weight: 500; }
"""


def render(html_path, pdf_path):
    """Chromium（Node の playwright）で PDF にし、入力欄の位置を返す"""
    import subprocess
    out = subprocess.run(["node", os.path.join(HERE, "render.cjs"), html_path, pdf_path], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def main():
    html = f'<!doctype html><html lang="ja"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(pages())}</body></html>'
    tmp_html = os.path.join(os.path.dirname(os.path.abspath(OUT)), "_guide.html")
    tmp_pdf = OUT + ".tmp.pdf"
    open(tmp_html, "w", encoding="utf-8").write(html)
    boxes = render(tmp_html, tmp_pdf)
    doc = pymupdf.open(tmp_pdf)
    for bx in boxes:
        page = doc[bx["pg"]]
        s = page.rect.width / 960  # px → pt
        r = pymupdf.Rect(bx["x"] * s, bx["y"] * s, (bx["x"] + bx["w"]) * s, (bx["y"] + bx["h"]) * s)
        w = pymupdf.Widget()
        w.field_name = bx["name"]
        if bx["k"] == "cb":
            w.field_type = pymupdf.PDF_WIDGET_TYPE_CHECKBOX
            w.rect = r
        else:
            w.field_type = pymupdf.PDF_WIDGET_TYPE_TEXT
            w.field_flags = pymupdf.PDF_TX_FIELD_IS_MULTILINE
            w.rect = pymupdf.Rect(r.x0 + 1, r.y0 + 14 * s, r.x1 - 1, r.y1 - 1)
            w.text_fontsize = 9
        page.add_widget(w)
    doc.set_metadata({"title": TITLE, "author": "株式会社HAKI pro"})
    doc.save(OUT, garbage=3, deflate=True)
    os.remove(tmp_pdf); os.remove(tmp_html)
    print(OUT, doc.page_count, "pages", os.path.getsize(OUT) // 1024, "KB")


if __name__ == "__main__":
    main()
