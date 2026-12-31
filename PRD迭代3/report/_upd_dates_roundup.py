# -*- coding: utf-8 -*-
"""pipeline_bo_forecast_date / bo_forecast_date：日期加天数由 ROUNDDOWN 改为 ROUNDUP（向上取整）。
同步：3.4 字段33/34 计算公式、3.3.1 月数999→天数 29970 修正、3.5 实例主表 XSOyHe AG/AH 公式。
"""
import json, subprocess

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Ipehd5LAUo6s6Rx8q0wceDIDn2c'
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


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'])
    return d['data']['document']


def upd(content, bid):
    d = cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace', '--doc-format', 'xml',
             '--content', content, '--block-id', bid, '--as', 'user'])
    print(' ', bid[:16], d.get('ok'), (d.get('data') or {}).get('result'))
    assert d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success'), str(d)[:300]


print('=== [1] 3.4 字段33/34 计算公式 ROUNDDOWN -> ROUNDUP ===')
upd('<p>数据日期 ＋ ROUNDUP(预期库存天数, 0)：预期库存天数保留 2 位小数，加天数时不舍去小数、小数部分一律进位向上取整为整天（例：3.25 天按 4 天计；2026/12/04 ＋ 300 天 → 2027/09/30）</p>',
    'doxcn5wYnoTFf4BtIQJOWXlTSuc')
upd('<p>数据日期 ＋ ROUNDUP(可用天数, 0)：可用天数保留 2 位小数，加天数时不舍去小数、小数部分一律进位向上取整为整天（例：3.25 天按 4 天计；2026/12/04 ＋ 150 天 → 2027/05/03）</p>',
    'doxcnRyOZn8Pfnwf4nUxq1ZrGNh')

print('=== [2] 3.3.1 月数 999 时天数 9999 -> 29970 ===')
upd('<li><b>预期库存天数</b>：预期库存天数 ＝ 预期库存月数 × 30（按未取整的月数计算），结果保留 2 位小数；预期库存月数 ＝ 999 时记 29970。</li>',
    'doxcn32H41dG1CyaiN4bCKnN0uf')
upd('<li><b>可用天数</b>：可用天数 ＝ 可用月数 × 30（按未取整的月数计算），结果保留 2 位小数；可用月数 ＝ 999 时记 29970。</li>',
    'doxcn1b8FKw4JpelVuvW0tp3E1e')

print('=== [3] XSOyHe AG/AH 公式改 ROUNDUP ===')
rows = []
for r in range(3, 7):
    rows.append([{'formula': '=A%d+ROUNDUP(AB%d,0)' % (r, r)},
                 {'formula': '=A%d+ROUNDUP(AD%d,0)' % (r, r)}])
d = cli(['sheets', '+cells-set', '--spreadsheet-token', TOKEN, '--sheet-id', 'XSOyHe',
         '--range', 'AG3:AH6', '--cells', '-', '--as', 'user'], stdin=json.dumps(rows, ensure_ascii=False))
print('  set AG3:AH6 ->', d.get('ok'), str(d)[:300] if not d.get('ok') else '')
assert d.get('ok')
v = cli(['sheets', '+formula-verify', '--spreadsheet-token', TOKEN, '--sheet-id', 'XSOyHe',
         '--range', 'A1:BM6', '--as', 'user'])
print('  verify XSOyHe ->', v.get('ok'), (v.get('data') or {}).get('status'), 'errors=', (v.get('data') or {}).get('total_errors'))
assert v.get('ok') and (v.get('data') or {}).get('total_errors') == 0
d = cli(['sheets', '+cells-get', '--spreadsheet-token', TOKEN, '--sheet-id', 'XSOyHe',
         '--range', 'A3:AH6', '--include', 'value,formula', '--max-chars', '0', '--as', 'user'])
for i, row in enumerate(d['data']['ranges'][0]['cells']):
    print('  row', i + 3, 'A=', row[0].get('value'), 'AB=', row[27].get('value'), 'AD=', row[29].get('value'),
          'AG=', row[32].get('formula') or row[32].get('value'), '|', row[32].get('value'),
          'AH=', row[33].get('formula') or row[33].get('value'), '|', row[33].get('value'))

print('=== [4] 回读校验 ===')
doc = fetch()
c = doc['content']
open('_i9_post_date.xml', 'w', encoding='utf-8').write(c)
print('REV', doc.get('revision_id'), 'LEN', len(c))
for kw in ['ROUNDDOWN', 'ROUNDUP', '9999', '29970', '3.25 天按 4 天计']:
    print('  ', kw, c.count(kw))
