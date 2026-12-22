# OpenStreetMap のガソリンスタンド（amenity=fuel）を 0.5度ごとの小さなファイルにする（ODbL・出典表示が必要）
# 使い方: Overpass で日本の amenity=fuel を取った JSON を data/osm_fuel.json に置いて python stations.py
#  → data/st/<緯度>_<経度>.json（[緯度, 経度, 名前, ブランド, セルフ(1/0/null), 24時間(1/0)]）。build.py が docs にコピー
import io, os, json, math, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
src = json.load(io.open(os.path.join(HERE, 'data', 'osm_fuel.json'), encoding='utf-8'))
out = {}
for e in src['elements']:
    t = e.get('tags', {})
    la, lo = (e['lat'], e['lon']) if 'lat' in e else (e['center']['lat'], e['center']['lon'])
    if t.get('fuel:lpg') == 'yes' and t.get('fuel:octane_91') != 'yes' and 'LPG' in (t.get('name') or ''):
        continue  # タクシー向けの LPG スタンドだけのもの
    name = t.get('name:ja') or t.get('name') or ''
    brand = t.get('brand:ja') or t.get('brand') or t.get('operator') or ''
    ss = t.get('self_service')
    self_ = 1 if ss == 'yes' else 0 if ss == 'no' else None
    h24 = 1 if t.get('opening_hours') == '24/7' else 0
    k = f'{math.floor(la * 2) / 2:.1f}_{math.floor(lo * 2) / 2:.1f}'
    out.setdefault(k, []).append([round(la, 5), round(lo, 5), name, brand, self_, h24])
d = os.path.join(HERE, 'data', 'st')
shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
for k, v in out.items():
    io.open(os.path.join(d, k + '.json'), 'w', encoding='utf-8').write(json.dumps(v, ensure_ascii=False, separators=(',', ':')))
n = sum(len(v) for v in out.values())
print('ok', n, 'stations', len(out), 'files', 'self', sum(1 for v in out.values() for r in v if r[4] == 1), 'named', sum(1 for v in out.values() for r in v if r[2]))
