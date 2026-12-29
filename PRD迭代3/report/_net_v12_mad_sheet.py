# -*- coding: utf-8 -*-
"""Se5pd V12：仿 Xj16 3.3.1.2 建 14 列「过去一年加权MAD实例」子表（仓网下全网销量口径）"""
import json, subprocess

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
TK = 'Wylcsw4jBhgOeYthbCucSxCpnLg'
TITLE = '加权MAD实例'


def cli(args, stdin=None):
    r = subprocess.run([NODE, RUNJS] + [str(a) for a in args], input=stdin, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:300]}


def ck(d, tag):
    assert d.get('ok'), (tag, d)
    print('OK  ', tag)
    return d


info = ck(cli(['sheets', '+workbook-info', '--spreadsheet-token', TK, '--as', 'user']), 'workbook-info')
hit = [s for s in info['data']['sheets'] if s.get('sheet_name') == TITLE]
if hit:
    SID = hit[0]['sheet_id']
    print('REUSE', SID)
else:
    d = ck(cli(['sheets', '+sheet-create', '--spreadsheet-token', TK, '--title', TITLE,
                '--row-count', 20, '--col-count', 14, '--as', 'user']), 'sheet-create')
    SID = d['data'].get('sheet_id') or (d['data'].get('sheet', {}) or {}).get('sheet_id')
    if not SID:
        info = cli(['sheets', '+workbook-info', '--spreadsheet-token', TK, '--as', 'user'])
        SID = [s['sheet_id'] for s in info['data']['sheets'] if s.get('sheet_name') == TITLE][0]
    print('CREATED', SID)

# 14 列，与 Xj16 W1Qf4l 同序；第 9/10 列用 Se5pd 全网字段口径
HEADERS = [
    '配件号', '过去3个月销量', '过去6个月销量', '过去12个月销量',
    '过去3个月月均销量', '过去6个月月均销量', '过去12个月月均销量', '过去1年加权月均销量',
    '全网预期库存数量', '全网可用库存数量',
    '预期库存月数', '预期库存天数', '可用月数', '可用天数',
]
# 案例一 LR031664 与原文字实例口径一致（7.00/6.50/6.00 → 6.65；258/240 → 38.80/1163.91、36.09/1082.71）
DATA = [
    ['LR031664', 21, 39, 72, 258, 240],
    ['LR062541', 30, 54, 96, 100, 50],
    ['LR062542', 45, 84, 156, 165, 100],
    ['LR062544', 0, 0, 0, 10, 10],
]


def cell(v):
    return {'formula': v} if isinstance(v, str) and v.startswith('=') else {'value': v}


def make_row(vals):
    return [cell(v) for v in vals]


rows = [make_row(HEADERS)]
for r, (part, q3, q6, q12, exp, av) in enumerate(DATA, start=2):
    rows.append(make_row([
        part, q3, q6, q12,
        '=ROUND(B%d/3,2)' % r,
        '=ROUND(C%d/6,2)' % r,
        '=ROUND(D%d/12,2)' % r,
        '=ROUND(0.5*E%d+0.3*F%d+0.2*G%d,2)' % (r, r, r),
        exp, av,
        '=IFERROR(ROUND(I%d/H%d,2),-1)' % (r, r),
        '=IF(K%d=-1,-1,ROUND(I%d/H%d*30,2))' % (r, r, r),
        '=IFERROR(ROUND(J%d/H%d,2),-1)' % (r, r),
        '=IF(M%d=-1,-1,ROUND(J%d/H%d*30,2))' % (r, r, r),
    ]))

ck(cli(['sheets', '+cells-clear', '--spreadsheet-token', TK, '--sheet-id', SID,
        '--range', 'A1:N20', '--scope', 'all', '--yes']), 'cells-clear')
ck(cli(['sheets', '+cells-set', '--spreadsheet-token', TK, '--sheet-id', SID,
        '--range', 'A1:N5', '--cells', '-'], stdin=json.dumps(rows, ensure_ascii=False)), 'cells-set')

styles = {'styles': [{'name': TITLE,
    'cell_styles': [
        {'range': 'A1:N1', 'background_color': '#D9EAD3', 'font_weight': 'bold', 'font_size': 10,
         'horizontal_alignment': 'center', 'vertical_alignment': 'middle'},
        {'range': 'A2:D5', 'background_color': '#FFF2CC', 'font_size': 10, 'vertical_alignment': 'middle'},
        {'range': 'I2:J5', 'background_color': '#FFF2CC', 'font_size': 10, 'vertical_alignment': 'middle'},
        {'range': 'E2:H5', 'background_color': '#D9E2F3', 'font_size': 10, 'number_format': '0.00',
         'vertical_alignment': 'middle'},
        {'range': 'K2:N5', 'background_color': '#D9E2F3', 'font_size': 10, 'number_format': '0.00',
         'vertical_alignment': 'middle'},
    ],
    'row_sizes': [{'range': '1', 'size': 34}],
    'col_sizes': [{'range': 'A:A', 'size': 110}, {'range': 'B:N', 'size': 118}]}]}
ck(cli(['sheets', '+styles-put', '--spreadsheet-token', TK, '--styles', '-'],
       stdin=json.dumps(styles, ensure_ascii=False)), 'styles-put')

info = cli(['sheets', '+workbook-info', '--spreadsheet-token', TK, '--as', 'user'])
dims = {s['sheet_id']: (s['row_count'], s['column_count']) for s in info['data']['sheets']}
rc, cc = dims[SID]
if cc > 14:
    ck(cli(['sheets', '+dim-delete', '--spreadsheet-token', TK, '--sheet-id', SID,
            '--range', 'O:%s' % chr(64 + cc), '--yes']), 'dim-delete cols')
if rc > 5:
    ck(cli(['sheets', '+dim-delete', '--spreadsheet-token', TK, '--sheet-id', SID,
            '--range', '6:%d' % rc, '--yes']), 'dim-delete rows')

v = cli(['sheets', '+formula-verify', '--spreadsheet-token', TK, '--sheet-id', SID])
print('FORMULA-VERIFY', json.dumps(v.get('data') or v, ensure_ascii=False)[:400])
csv = cli(['sheets', '+csv-get', '--spreadsheet-token', TK, '--sheet-id', SID, '--as', 'user'])
print(csv['data']['annotated_csv'])
open(BASE + '/_net_v12_mad_sid.txt', 'w', encoding='utf-8').write(SID + '\n')
