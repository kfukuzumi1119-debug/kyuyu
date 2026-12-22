# 今週は給油の買い時？（kyuyu.hibitool.com）の更新手順

資源エネルギー庁は毎週月曜の価格を **水曜14時** に公表する。サイトは機械からのアクセスを止めている（AWS WAF）ので、**ダウンロードはユーザー本人が押す**。Claude はすり抜けを試さない。

## 毎週
1. 水曜15時ごろ、Claude が Chrome で https://www.enecho.meti.go.jp/statistics/petroleum_and_lpgas/pl007/results.html を開いてタブを残し、ユーザーに「【週次ファイル】のリンクを押して」と伝える。
2. ユーザーが押すと `C:\Users\fukud\Downloads\000008124*.xlsx`（約2.1MB）ができる。
3. 取り込み（kyuyu フォルダで）:
   ```
   python import_xlsx.py "C:\Users\fukud\Downloads\000008124 (1).xlsx"   ← 実際のファイル名
   python build.py
   git add -A && git commit -m "M/D 調査分" && git push
   ```
   最新の調査日が前回と同じなら（まだ公表前のファイル）、何もしない。
4. **取り込んだら Downloads のファイルを消す**（ユーザーの希望）。Excel で開いていて消せなければ、閉じてから消すよう伝える。
5. 開いたままの資源エネルギー庁のタブを閉じる。

## ときどき（月1回くらい）
- スタンドの位置（OpenStreetMap）を取り直す：Overpass（https://overpass-api.de/api/interpreter）で
  `[out:json][timeout:300];area["ISO3166-1"="JP"][admin_level=2]->.jp;nwr["amenity"="fuel"](area.jp);out center tags;`
  を取って `data/osm_fuel.json` に保存 → `python stations.py` → `python build.py` → push。osm_fuel.json は git に入れない。

## 決めごと
- ★は「その県のこの1年（最大52週）で、今より高かった週の割合」。税（ガソリン税・軽油引取税）が今と違う週は比べない。
- お店ごとの価格は扱わない。gogo.gs・e燃費・Google マップの口コミなどは規約で集めて使えないので使わない。
- 出典：資源エネルギー庁「石油製品価格調査」を加工して作成（公共データ利用規約 PDL1.0）。地図は © OpenStreetMap contributors。
- 手元で確認するときは `KYUYU_NOADS=1 python build.py`（広告のスクリプトが localhost で止まるため）。公開前は普通に `python build.py`。
