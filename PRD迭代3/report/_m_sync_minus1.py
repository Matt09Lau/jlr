# -*- coding: utf-8 -*-
"""3.3.1.1 用户已把过去1年加权月均销量=0场景的月数/天数兜底改为 -1：
同步 3.3.1.2 说明段、W1Qf4l 四列公式、XSOyHe 四列公式。"""
import json, subprocess, io, re
from html import escape

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
TOKEN = 'AQxos6Hd9hQhYvtJfuscuorSnyc'
WD = r'D:/数策/捷豹路虎项目/PRD迭代3/report'


def cli(a, stdin=None):
    r = subprocess.run([NODE, RUNJS] + a, input=stdin, capture_output=True,
                       text=True, encoding='utf-8', errors='replace', cwd=WD)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:500], 'err': r.stderr[:300]}


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids',
             '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), d
    return d['data']['document']


# 1) 3.3.1.2 说明段
doc = fetch()
c = doc['content']
m = re.search(r'<p id="([^"]+)">([^<]*月数记 999[^<]*)</p>', c)
assert m, '3.3.1.2 intro p not found'
new_txt = ('下表以 4 个配件展示：过去 3 / 6 / 12 个月销量 → 过去 3 / 6 / 12 个月月均销量 → '
           '过去1年加权月均销量（0.5 × 3个月 ＋ 0.3 × 6个月 ＋ 0.2 × 12个月）→ '
           '预期库存月数 / 预期库存天数、可用月数 / 可用天数；'
           '第 4 行为过去1年加权月均销量 ＝ 0 的兜底取值（预期库存月数、预期库存天数、可用月数、可用天数均记 -1）。')
d = cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace',
         '--doc-format', 'xml', '--content', '<p>%s</p>' % escape(new_txt),
         '--block-id', m.group(1), '--as', 'user'])
print('3.3.1.2 intro:', d.get('ok'), (d.get('data') or {}).get('result'))
assert d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success'), d

# 2) W1Qf4l：K/N 列兜底 -1
cells = []
for r in range(2, 6):
    cells.append([
        {'formula': '=IFERROR(ROUND(I%d/H%d,2),-1)' % (r, r)},
        {'formula': '=IF(K%d=-1,-1,IFERROR(ROUND(I%d/H%d*30,2),-1))' % (r, r, r)},
        {'formula': '=IFERROR(ROUND(J%d/H%d,2),-1)' % (r, r)},
        {'formula': '=IF(M%d=-1,-1,IFERROR(ROUND(J%d/H%d*30,2),-1))' % (r, r, r)},
    ])
d = cli(['sheets', '+cells-set', '--spreadsheet-token', TOKEN, '--sheet-id', 'W1Qf4l',
         '--range', 'K2:N5', '--cells', '-', '--as', 'user'],
        stdin=json.dumps(cells, ensure_ascii=False))
print('W1Qf4l set:', d.get('ok'), str(d)[:160])
assert d.get('ok'), d
d = cli(['sheets', '+formula-verify', '--spreadsheet-token', TOKEN, '--sheet-id', 'W1Qf4l',
         '--range', 'A1:N6', '--as', 'user'])
print('W1Qf4l verify:', d.get('ok'), d.get('data', {}).get('status'), 'errors=', d.get('data', {}).get('total_errors'))

# 3) XSOyHe：U/V/W/X 列兜底 -1
cells = []
for r in range(3, 8):
    cells.append([
        {'formula': '=IFERROR(ROUND(O%d/S%d,2),-1)' % (r, r)},
        {'formula': '=IF(U%d=-1,-1,IFERROR(ROUND(O%d/S%d*30,2),-1))' % (r, r, r)},
        {'formula': '=IFERROR(ROUND(L%d/S%d,2),-1)' % (r, r)},
        {'formula': '=IF(W%d=-1,-1,IFERROR(ROUND(L%d/S%d*30,2),-1))' % (r, r, r)},
    ])
d = cli(['sheets', '+cells-set', '--spreadsheet-token', TOKEN, '--sheet-id', 'XSOyHe',
         '--range', 'U3:X7', '--cells', '-', '--as', 'user'],
        stdin=json.dumps(cells, ensure_ascii=False))
print('XSOyHe set:', d.get('ok'), str(d)[:160])
assert d.get('ok'), d
d = cli(['sheets', '+formula-verify', '--spreadsheet-token', TOKEN, '--sheet-id', 'XSOyHe',
         '--range', 'A1:BD7', '--as', 'user'])
print('XSOyHe verify:', d.get('ok'), d.get('data', {}).get('status'), 'errors=', d.get('data', {}).get('total_errors'))

# 回读确认
for sheet, rng in [('W1Qf4l', 'K2:N5'), ('XSOyHe', 'U3:X7')]:
    d = cli(['sheets', '+cells-get', '--spreadsheet-token', TOKEN, '--sheet-id', sheet,
             '--range', rng, '--include', 'value', '--max-chars', '0', '--as', 'user'])
    print('==', sheet)
    for row in d['data']['ranges'][0]['cells']:
        print('  ', [c.get('value') for c in row])
print('DONE')
