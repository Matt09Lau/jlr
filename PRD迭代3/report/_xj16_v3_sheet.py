# -*- coding: utf-8 -*-
"""Xj16 V3 续做：3.5 内嵌表 G:I 三列已插入，写入表头与示例值并校验"""
import json, subprocess

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
TK = 'AQxos6Hd9hQhYvtJfuscuorSnyc'
SID = 'XSOyHe'


def cli(args):
    r = subprocess.run([NODE, RUNJS] + [str(a) for a in args], capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    return json.loads(r.stdout)


rows = [
    ['替代时间', '替代是否超过一年', '替代链条展示'],
    ['', '', ''],
    ['', '', ''],
    ['', '', ''],
    ['', '', ''],
    ['2024/03/02', '是', 'LR095742 → LR095743'],
    ['', '', ''],
    ['', '', ''],
]
cells = [[{'value': v} for v in row] for row in rows]
d = cli(['sheets', '+cells-set', '--spreadsheet-token', TK, '--sheet-id', SID,
         '--range', 'G2:I9', '--cells', json.dumps(cells, ensure_ascii=False), '--as', 'user'])
print('WRITE', d.get('ok'), d.get('error') or (d.get('data') or {}).get('revision'))
assert d.get('ok')
c = cli(['sheets', '+csv-get', '--spreadsheet-token', TK, '--sheet-id', SID, '--as', 'user'])
csv = c['data']['annotated_csv']
lines = csv.splitlines()
print('HEADER', lines[1][:240])
print('ROW7', lines[6][:240])
assert '最新替代件号,替代时间,替代是否超过一年,替代链条展示,车型' in csv
assert lines[1].count(',') == 58, ('col_count', lines[1].count(','))
print('VERIFY OK')
