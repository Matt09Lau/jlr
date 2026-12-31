# -*- coding: utf-8 -*-
"""3.3.1.2 计算实例（W1Qf4l）：补 3/6/12 个月月均销量与过去1年加权月均销量实例。"""
import json, subprocess

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
TOKEN = 'AQxos6Hd9hQhYvtJfuscuorSnyc'
SHEET = 'W1Qf4l'


def cli(a, stdin=None):
    r = subprocess.run([NODE, RUNJS] + a, input=stdin, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=r'D:/数策/捷豹路虎项目/PRD迭代3/report')
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:500], 'err': r.stderr[:300]}


def L(n):
    s = ''
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


NCOL = 14  # A..N


def row_of(pairs):
    row = [{} for _ in range(NCOL)]
    for col, v in pairs:
        idx = 0
        for ch in col:
            idx = idx * 26 + ord(ch) - 64
        row[idx - 1] = v if isinstance(v, dict) else {'value': v}
    return row


HDR = ['配件号', '过去3个月销量', '过去6个月销量', '过去12个月销量',
       '过去3个月月均销量', '过去6个月月均销量', '过去12个月月均销量',
       '过去1年加权月均销量', '预期库存数量', '可用库存数量',
       '预期库存月数', '预期库存天数', '可用月数', '可用天数']

rows = [row_of([(L(i + 1), h) for i, h in enumerate(HDR)])]

# 数据：配件号, 3个月销量, 6个月销量, 12个月销量, 预期库存数量, 可用库存数量
DATA = [
    ('LR062541', 30, 54, 96, 100, 50),
    ('LR062542', 45, 84, 156, 165, 100),
    ('LR062543', 12, 24, 48, 40, 20),
    ('LR062544', 0, 0, 0, 10, 10),
]
for k, (code, s3, s6, s12, exp_qty, avail_qty) in enumerate(DATA):
    r = k + 2  # 起始第2行
    rows.append(row_of([
        ('A', code),
        ('B', s3), ('C', s6), ('D', s12),
        ('E', {'formula': '=B%d/3' % r}),
        ('F', {'formula': '=C%d/6' % r}),
        ('G', {'formula': '=D%d/12' % r}),
        ('H', {'formula': '=ROUND(0.5*E%d+0.3*F%d+0.2*G%d,2)' % (r, r, r)}),
        ('I', exp_qty), ('J', avail_qty),
        ('K', {'formula': '=IFERROR(ROUND(I%d/H%d,2),999)' % (r, r)}),
        ('L', {'formula': '=IFERROR(ROUND(I%d/H%d*30,2),29970)' % (r, r)}),
        ('M', {'formula': '=IFERROR(ROUND(J%d/H%d,2),999)' % (r, r)}),
        ('N', {'formula': '=IFERROR(ROUND(J%d/H%d*30,2),29970)' % (r, r)}),
    ]))

# 清空旧区域
d = cli(['sheets', '+cells-clear', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'A1:R8', '--scope', 'all', '--yes', '--as', 'user'])
print('clear', d.get('ok'), str(d)[:160])

# 写入新表
d = cli(['sheets', '+cells-set', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'A1:N5', '--cells', '-', '--as', 'user'],
        stdin=json.dumps(rows, ensure_ascii=False))
print('write', d.get('ok'), str(d)[:300])
assert d.get('ok'), d

# 样式
styles = {'styles': [{
    'name': SHEET,
    'cell_styles': [
        {'range': 'A1:N1', 'background_color': '#D9EAD3', 'font_weight': 'bold',
         'font_size': 10, 'vertical_alignment': 'middle', 'horizontal_alignment': 'center'},
        {'range': 'A2:D5', 'background_color': '#FFF2CC', 'font_size': 10, 'vertical_alignment': 'middle'},
        {'range': 'I2:J5', 'background_color': '#FFF2CC', 'font_size': 10, 'vertical_alignment': 'middle'},
        {'range': 'E2:H5', 'background_color': '#D9E2F3', 'font_size': 10, 'vertical_alignment': 'middle',
         'number_format': '0.00'},
        {'range': 'K2:N5', 'background_color': '#D9E2F3', 'font_size': 10, 'vertical_alignment': 'middle',
         'number_format': '0.00'},
    ],
    'freeze': {'rows': 1, 'cols': 1},
    'col_sizes': [
        {'range': 'A:A', 'size': 110},
        {'range': 'B:N', 'size': 120},
    ],
}]}
d = cli(['sheets', '+styles-put', '--spreadsheet-token', TOKEN, '--styles', '-', '--as', 'user'],
        stdin=json.dumps(styles, ensure_ascii=False))
print('styles', d.get('ok'), str(d)[:200])

# 校验
d = cli(['sheets', '+formula-verify', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'A1:N5', '--as', 'user'])
print('verify', d.get('ok'), d.get('data', {}).get('status'), 'errors=', d.get('data', {}).get('total_errors'))

d = cli(['sheets', '+cells-get', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'A1:N5', '--include', 'value,formula', '--max-chars', '0', '--as', 'user'])
rg = d['data']['ranges'][0]
for i, row in enumerate(rg['cells']):
    print('R%d' % rg['row_indices'][i], ['%s' % (c.get('value') if c.get('value') is not None else '') for c in row])
print('DONE')
