# 資源エネルギー庁「給油所小売価格調査」の週次ファイル（Excel）を data/prices.json にする
# 使い方: python import_xlsx.py <Excel のパス>   （省略時は raw/weekly.xlsx）
# ・都道府県の値がそろう 2004-06-14 以降だけ残す。北海道局→北海道、沖縄局→沖縄
# ・ガソリンは「うちガソリン税」、軽油は「うち軽油引取税」の列も残す（税が変わった週をまたいで比べないため）
import io, os, sys, json, datetime as dt
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'raw', 'weekly.xlsx')
FUELS = [('regular', 'レギュラー'), ('premium', 'ハイオク'), ('diesel', '軽油'), ('kerosene', '灯油店頭')]
START = dt.date(2004, 6, 14)
RENAME = {'全国': '全国', '北海道局': '北海道', '沖縄局': '沖縄'}

def clean(s):
    return str(s or '').replace(' ', '').replace('　', '').strip()

wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
dates = None
out = {'source': '資源エネルギー庁「石油製品価格調査」給油所小売価格調査（週次）', 'fuels': {}, 'tax': {}}
for key, sheet in FUELS:
    rows = list(wb[sheet].iter_rows(values_only=True))
    head = [clean(c) for c in rows[0]]
    cols = {}
    for i, h in enumerate(head):
        if i < 2 or not h or h == 'None': continue
        if h.endswith('局') and h not in RENAME: continue  # 地方局の平均は使わない
        if 'うち' in h or '税' in h: continue
        cols[RENAME.get(h, h)] = i
    taxcol = next((i for i, h in enumerate(head) if 'うち' in h), None)
    ds, series, tax = [], {k: [] for k in cols}, []
    for r in rows[1:]:
        d = r[1]
        if not isinstance(d, dt.datetime) or d.date() < START: continue
        ds.append(d.date().isoformat())
        for k, i in cols.items():
            v = r[i]
            series[k].append(round(float(v), 1) if isinstance(v, (int, float)) else None)
        tax.append(r[taxcol] if taxcol is not None and isinstance(r[taxcol], (int, float)) else None)
    if dates is None: dates = ds
    assert ds == dates, sheet + ' の日付が他とずれている'
    out['fuels'][key] = series
    if taxcol is not None: out['tax'][key] = tax
out['dates'] = dates
assert len(out['fuels']['regular']) == 48, sorted(out['fuels']['regular'])
os.makedirs(os.path.join(HERE, 'data'), exist_ok=True)
io.open(os.path.join(HERE, 'data', 'prices.json'), 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
print('ok', dates[0], '〜', dates[-1], len(dates), '週', len(out['fuels']['regular']), '地域')
