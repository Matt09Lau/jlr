# -*- coding: utf-8 -*-
"""分仓前缀：PRD 正文/表格定点替换（只加「分仓」「分仓级」，不动其他）"""
import json, subprocess, re
from html import escape

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
WD = r'D:/数策/捷豹路虎项目/PRD迭代3/report'

# (旧纯文本, 新纯文本, 是否加粗前缀)
ITEMS = [
    ('库存短缺与过量预警', '分仓级库存短缺与过量预警', False),
    ('输出字段：库存标签（呆滞 / 过剩 / 正常）。', '输出字段：库存标签（分仓呆滞 / 分仓过剩 / 正常）。', True),
    ('呆滞', '分仓呆滞', False),
    ('库存标签 = 呆滞 且 被替代', '库存标签 = 分仓呆滞 且 被替代', False),
    ('库存标签 = 呆滞 且 未被替代', '库存标签 = 分仓呆滞 且 未被替代', False),
    ('过剩', '分仓过剩', False),
    ('库存标签 = 过剩 且 过去36个月需求 ＞ 0 且 被替代', '库存标签 = 分仓过剩 且 过去36个月需求 ＞ 0 且 被替代', False),
    ('库存标签 = 过剩 且 过去12个月需求环比下降超50%；', '库存标签 = 分仓过剩 且 过去12个月需求环比下降超50%；', False),
    ('库存标签 = 过剩 且 MOQ ＞ 可用库存数量', '库存标签 = 分仓过剩 且 MOQ ＞ 可用库存数量', False),
    ('库存标签 = 过剩 且 过去36个月需求 ＞ 0 且 未被替代', '库存标签 = 分仓过剩 且 过去36个月需求 ＞ 0 且 未被替代', False),
    ('全部 / 正常 / 呆滞 / 过剩', '全部 / 正常 / 分仓呆滞 / 分仓过剩', False),
]


def cli(a):
    r = subprocess.run([NODE, RUNJS] + a, capture_output=True,
                       text=True, encoding='utf-8', errors='replace', cwd=WD)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:500], 'err': r.stderr[:300]}


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids',
             '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), d
    return d['data']['document']['content']


done = []
for old, new, bold in ITEMS:
    c = fetch()
    # 精确匹配 <p id="...">old</p> 或 <p id="..."><b>输出字段</b>：...</p>
    if bold:
        head, rest = old.split('：', 1)
        new_head, new_rest = new.split('：', 1)
        pattern = r'<p id="([^"]+)"><b>' + re.escape(head) + r'</b>：' + re.escape(rest) + r'</p>'
        repl = '<p><b>' + escape(new_head) + '</b>：' + escape(new_rest) + '</p>'
    else:
        pattern = r'<p id="([^"]+)"([^>]*)>' + re.escape(old) + r'</p>'
        repl = '<p>'
    m = re.search(pattern, c)
    assert m, f'not found: {old}'
    bid = m.group(1)
    if not bold:
        repl += escape(new) + '</p>'
    d = cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace',
             '--doc-format', 'xml', '--content', repl,
             '--block-id', bid, '--as', 'user'])
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print(('OK ' if ok else 'FAIL ') + bid + ' | ' + old + ' -> ' + new + (' | ' + str(d)[:200] if not ok else ''))
    assert ok, d
    done.append((bid, old, new))
print('TOTAL', len(done))
