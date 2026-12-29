# -*- coding: utf-8 -*-
"""替换 PRD 第5章两张替代链截图（列序调整后 v2）"""
import json, subprocess

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Se5pdO3HNomE5Axg54TciU3un6f'
OLD1 = 'doxcnMliqcH14A8IKaWpCmHdpOe'
OLD2 = 'doxcnm1Td2A2yMjTspAxFIW7FQb'


def cli(args):
    r = subprocess.run([NODE, RUNJS] + [str(a) for a in args], capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:300]}


def check(d, tag):
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print(('OK   ' if ok else 'FAIL ') + tag + ('' if ok else ' | ' + str(d.get('error') or str(d)[:250])))
    assert ok, (tag, d)


imgs = ('<img path="@./replace_chain_20261229_v2.png" width="760" caption="替代链页面（新增替代时间、替代是否超过一年列与查询条件）"/>'
        '<img path="@./replace_chain_filter_20261229_v2.png" width="760" caption="替代是否超过一年下拉筛选（全部 / 是 / 否）"/>')
check(cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after', '--doc-format', 'xml',
           '--content', imgs, '--block-id', OLD2, '--as', 'user']), '5. 插入 v2 截图')
for bid, tag in [(OLD1, '删除旧列表图'), (OLD2, '删除旧下拉图')]:
    check(cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
               '--block-id', bid, '--as', 'user']), '5. ' + tag)

c = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--scope', 'full', '--doc-format', 'xml', '--as', 'user'])
assert c.get('ok'), c
xml = c['data']['document']['content']
open('_net_v9_check.xml', 'w', encoding='utf-8').write(xml)
print('REV', c['data']['document']['revision_id'])
import re
print('IMGS', re.findall(r'<img[^>]+name="([^"]+)"', xml))
print('HEADINGS', len(re.findall(r'<h[1-5][^>]*seq-marker=', xml)), 'COMMENTS', xml.count('comment-refs'), 'SHEETS', len(re.findall(r'<sheet[^>]+>', xml)))
