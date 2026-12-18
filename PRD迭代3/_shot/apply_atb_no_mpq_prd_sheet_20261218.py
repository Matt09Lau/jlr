# -*- coding: utf-8 -*-
"""补写迭代7 PRD ATB 计算实例表：去 MPQ，案例A按 MOQ 重算。"""
import io, json, os, subprocess

DOC = 'KezDd4cgLo1N3BxmGaCc5qvnnXe'
SPREADSHEET = 'UJWWsS8NZhzudotX5GYc30R6n0c'
SHEET = 'uXoXld'
LK = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/lark-cli.cmd'
CWD = os.path.dirname(os.path.abspath(__file__))

def run(args):
    p = subprocess.run('"%s" %s' % (LK, args), shell=True, cwd=CWD,
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    try:
        j = json.loads(p.stdout)
    except Exception:
        j = {}
    return j, (p.stdout or '') + (p.stderr or '')

writes = [
    {'sheet_id': SHEET, 'range': 'A1', 'cells': [[{'value': '案例A · JX9A5K019AB｜停产 2020｜买断 2026~2029（4 年）｜差额 +186 轮询 4 年'}]]},
    {'sheet_id': SHEET, 'range': 'E3:F3', 'cells': [[{'value': ''}, {'value': ''}]]},
    {'sheet_id': SHEET, 'range': 'D4', 'cells': [[{'value': 1400}]]},
    {'sheet_id': SHEET, 'range': 'F4', 'cells': [[{'value': 186}]]},
    {'sheet_id': SHEET, 'range': 'B8:F8', 'cells': [[{'value': v} for v in (47, 47, 46, 46, 186)]]},
    {'sheet_id': SHEET, 'range': 'B9:F9', 'cells': [[{'value': v} for v in (318, 464, 370, 248, 1400)]]},
    {'sheet_id': SHEET, 'range': 'E12:F12', 'cells': [[{'value': ''}, {'value': ''}]]},
]
io.open(os.path.join(CWD, '_prd7_no_mpq_writes.json'), 'w', encoding='utf-8').write(
    json.dumps(writes, ensure_ascii=False))
j, out = run('sheets +cells-set --spreadsheet-token %s --sheet-id %s --writes "@_prd7_no_mpq_writes.json"' % (SPREADSHEET, SHEET))
print(('OK  ' if j.get('ok') else 'FAIL'), 'sheet writes', '' if j.get('ok') else out[:800])
if not j.get('ok'):
    raise SystemExit(1)

j, out = run('docs +fetch --detail with-ids --scope full --doc-format markdown --doc %s' % DOC)
md = j['data']['document']['content']
io.open(os.path.join(CWD, '_prd7_no_mpq_after.md'), 'w', encoding='utf-8').write(md)
for kw in ['MPQ', 'mpqfree_atb_list_20261218.png', 'mpqfree_atb_detail_20261218.png',
           'mpqfree_atb_detail_box_20261218.png', 'Prasb3K0QoFa89xo6a0czmimnqd',
           'FqDgbM7fLoWkZaxg60UcY1BPnPf', 'MVGHbySPyoMfEmxHXtGcOEw3nUY']:
    print('MD', kw, md.count(kw))

j, out = run('sheets +csv-get --spreadsheet-token %s --sheet-id %s' % (SPREADSHEET, SHEET))
csv = j['data']['annotated_csv']
io.open(os.path.join(CWD, '_prd7_no_mpq_sheet_after.txt'), 'w', encoding='utf-8').write(csv)
print('SHEET MPQ count', csv.count('MPQ'))
print(csv[:2200])
print('PRD_NO_MPQ_DONE')
