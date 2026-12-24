# -*- coding: utf-8 -*-
"""同步 XSOyHe 内嵌实例表的库存标签公式：呆滞/过剩 → 分仓呆滞/分仓过剩"""
import json, subprocess

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
TOKEN = 'AQxos6Hd9hQhYvtJfuscuorSnyc'
SHEET = 'XSOyHe'
WD = r'D:/数策/捷豹路虎项目/PRD迭代3/report'


def cli(a, stdin=None):
    r = subprocess.run([NODE, RUNJS] + a, input=stdin, capture_output=True,
                       text=True, encoding='utf-8', errors='replace', cwd=WD)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:500], 'err': r.stderr[:300]}


# AO3:AO9 库存标签
cells = [[{'formula': '=IF(AK%d="是","分仓呆滞",IF(AM%d="是","分仓过剩","正常"))' % (r, r)}]
         for r in range(3, 10)]
d = cli(['sheets', '+cells-set', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'AO3:AO9', '--cells', '-', '--as', 'user'],
        stdin=json.dumps(cells, ensure_ascii=False))
print('AO set:', d.get('ok'), str(d)[:180])
assert d.get('ok'), d

# AP3:AP7 标签说明公式中引用的标签值
cells = [[{'formula': '=IF(AO%d="分仓呆滞",IF(AND(F%d<>"",F%d<>D%d),"被替代,过去36个月无需求","过去36个月无需求"),IF(AO%d="正常","正常",IF(AND(F%d<>"",F%d<>D%d),"被替代,过去36个月有需求","过去36个月有需求")))'
          % (r, r, r, r, r, r, r, r)}]
         for r in range(3, 8)]
d = cli(['sheets', '+cells-set', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'AP3:AP7', '--cells', '-', '--as', 'user'],
        stdin=json.dumps(cells, ensure_ascii=False))
print('AP set:', d.get('ok'), str(d)[:180])
assert d.get('ok'), d

d = cli(['sheets', '+formula-verify', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'A1:BD9', '--as', 'user'])
print('formula verify:', d.get('ok'), (d.get('data') or {}).get('status'),
      'errors=', (d.get('data') or {}).get('total_errors'))
assert d.get('ok') and (d.get('data') or {}).get('total_errors') == 0, d

d = cli(['sheets', '+cells-get', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'AO2:AP9', '--include', 'value', '--as', 'user'])
for row in d['data']['ranges'][0]['cells']:
    print([c.get('value', '') for c in row])
