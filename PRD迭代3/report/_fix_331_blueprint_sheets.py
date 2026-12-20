# -*- coding: utf-8 -*-
"""收尾：cells-clear 需 --yes；清空旧表格式后重写 3.3.1 案例表与 XSOyHe Y3:Y5。"""
import json, subprocess

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
TOKEN = 'AQxos6Hd9hQhYvtJfuscuorSnyc'


def cli(a, stdin=None):
    r = subprocess.run([NODE, RUNJS] + a, input=stdin, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:500], 'err': r.stderr[:300]}


print('=== [1] 清 XSOyHe Y3:Y5 残留 ===')
d = cli(['sheets', '+cells-clear', '--spreadsheet-token', TOKEN, '--sheet-id', 'XSOyHe',
         '--range', 'Y3:Y5', '--yes', '--as', 'user'])
print(' ', d.get('ok'), str(d)[:200] if not d.get('ok') else '')
assert d.get('ok')

print('=== [2] 3.3.1 案例表重建 ===')
hdr = ['配件号', '预期库存数量', '可用库存数量', '过去3个月均值', '预期库存月数', '预期库存天数', '可用月数', '可用天数', '说明']
data = [
    ['LR062541', 100, 50, 10, '=IFERROR(B3/D3,999)', '=E3*30', '=IFERROR(C3/D3,999)', '=G3*30', '过去3个月均值>0'],
    ['LR062542', 165, 100, 16.5, '=IFERROR(B4/D4,999)', '=E4*30', '=IFERROR(C4/D4,999)', '=G4*30', '过去3个月均值>0'],
    ['LR062543', 40, 20, 4, '=IFERROR(B5/D5,999)', '=E5*30', '=IFERROR(C5/D5,999)', '=G5*30', '过去3个月均值>0'],
    ['LR062544', 10, 10, 0, '=IFERROR(B6/D6,999)', '=E6*30', '=IFERROR(C6/D6,999)', '=G6*30', '均值为0→月数999、天数29970'],
]
grid = [
    [{'value': '【库存可用月数与天数 · 原始蓝图 Excel 公式案例】黄底=输入，蓝底=公式'}] + [{} for _ in range(8)],
    [{'value': h} for h in hdr],
]
for row in data:
    cells = []
    for v in row:
        if isinstance(v, str) and v.startswith('='):
            cells.append({'formula': v})
        else:
            cells.append({'value': v})
    grid.append(cells)
grid.append([{} for _ in range(9)])
grid.append([{'value': '说明：预期库存月数＝IFERROR(预期库存数量÷过去3个月均值,999)；预期库存天数＝预期库存月数×30；可用月数＝IFERROR(可用库存数量÷过去3个月均值,999)；可用天数＝可用月数×30。结果均保留 2 位小数；过去3个月均值＝0 时月数记 999，天数按 999×30 记 29970。'}] + [{} for _ in range(8)])

for sid in ['W1Qf4l', 'LCzrqi', 's8Gfc6']:
    d = cli(['sheets', '+cells-clear', '--spreadsheet-token', TOKEN, '--sheet-id', sid,
             '--range', 'A1:T28', '--scope', 'all', '--yes', '--as', 'user'])
    print(' ', sid, 'clear ->', d.get('ok'), str(d)[:200] if not d.get('ok') else '')
    assert d.get('ok')
    d = cli(['sheets', '+cells-set', '--spreadsheet-token', TOKEN, '--sheet-id', sid,
             '--range', 'A1:I8', '--cells', '-', '--as', 'user'], stdin=json.dumps(grid, ensure_ascii=False))
    print(' ', sid, 'set ->', d.get('ok'), str(d)[:250] if not d.get('ok') else '')
    assert d.get('ok')
    cell_styles = [
        {'range': 'A1:I1', 'bold': True, 'font_size': 11, 'background_color': '#D9EAD3', 'vertical_alignment': 'middle'},
        {'range': 'A2:I2', 'bold': True, 'font_size': 10, 'background_color': '#D9EAD3', 'vertical_alignment': 'middle'},
        {'range': 'A3:D6', 'font_size': 10, 'background_color': '#FFF2CC', 'vertical_alignment': 'middle'},
        {'range': 'E3:H6', 'font_size': 10, 'background_color': '#D9E2F3', 'vertical_alignment': 'middle', 'number_format': '0.00'},
        {'range': 'I3:I6', 'font_size': 10, 'vertical_alignment': 'middle'},
        {'range': 'A8:I8', 'font_size': 10, 'vertical_alignment': 'middle'},
    ]
    d = cli(['sheets', '+styles-put', '--spreadsheet-token', TOKEN, '--styles', '-', '--as', 'user'],
            stdin=json.dumps({'styles': [{'name': sid, 'cell_styles': cell_styles}]}, ensure_ascii=False))
    print(' ', sid, 'styles ->', d.get('ok'), str(d)[:200] if not d.get('ok') else '')
    v = cli(['sheets', '+formula-verify', '--spreadsheet-token', TOKEN, '--sheet-id', sid,
             '--range', 'A1:I8', '--as', 'user'])
    print(' ', sid, 'verify ->', v.get('ok'), (v.get('data') or {}).get('status'), 'errors=', (v.get('data') or {}).get('total_errors'))
    assert v.get('ok') and (v.get('data') or {}).get('total_errors') == 0
    d = cli(['sheets', '+cells-get', '--spreadsheet-token', TOKEN, '--sheet-id', sid,
             '--range', 'A2:H6', '--include', 'value,formula', '--max-chars', '0', '--as', 'user'])
    for row in d['data']['ranges'][0]['cells']:
        print('    ', [row[j].get('value') for j in range(8)])

print('=== [3] 回读 XSOyHe Y3:AH6 ===')
d = cli(['sheets', '+cells-get', '--spreadsheet-token', TOKEN, '--sheet-id', 'XSOyHe',
         '--range', 'Y3:AH6', '--include', 'value,formula', '--max-chars', '0', '--as', 'user'])
rng = d['data']['ranges'][0]
cols = ['Y', 'Z', 'AA', 'AB', 'AC', 'AD', 'AE', 'AF', 'AG', 'AH']
for i, row in enumerate(rng['cells']):
    print('  row', i + 3, {cols[j]: (row[j].get('formula') if j in (0,) else row[j].get('value')) for j in range(len(cols))})
v = cli(['sheets', '+formula-verify', '--spreadsheet-token', TOKEN, '--sheet-id', 'XSOyHe',
         '--range', 'A1:BM6', '--as', 'user'])
print('  verify XSOyHe ->', v.get('ok'), (v.get('data') or {}).get('status'), 'errors=', (v.get('data') or {}).get('total_errors'))
assert v.get('ok') and (v.get('data') or {}).get('total_errors') == 0
