# -*- coding: utf-8 -*-
"""V5 交叉引用同步：用户已将 3.3.1 调整为库存深度、3.3.2 为库存标签与预警判断、3.3.3 为报表扩展信息新增字段。"""
import json, re, subprocess

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Se5pdO3HNomE5Axg54TciU3un6f'


def cli(args):
    r = subprocess.run([NODE, RUNJS] + [str(a) for a in args], capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:600]}


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--scope', 'full', '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), d
    return d['data']['document']['content']


def replace_in_p(old, new, tag):
    c = fetch()
    hits = 0
    for m in re.finditer(r'<p id="([^"]+)">([\s\S]*?)</p>', c):
        bid, inner = m.group(1), m.group(2)
        if old in inner:
            d = cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace', '--doc-format', 'xml',
                     '--content', '<p>' + inner.replace(old, new) + '</p>', '--block-id', bid, '--as', 'user'])
            ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
            print('OK  ' if ok else 'FAIL', tag, '#%d' % (hits + 1))
            assert ok, d
            hits += 1
    print('  total', hits)
    assert hits > 0, old


replace_in_p('详见 3.3.2.1 计算公式', '详见 3.3.1.1 计算公式', '3.3.1 intro')
replace_in_p('见 3.3.2 库存深度（预测扣减）', '见 3.3.1 库存深度', '3.4 depth refs')
replace_in_p('见 3.3.3 库存标签与预警判断逻辑', '见 3.3.2 库存标签与预警判断逻辑', '3.4 tag refs')
replace_in_p('无值按 3.3.3 系统判断', '无值按 3.3.2 系统判断', '3.3.3 ext fields ref')

c = fetch()
open('_net_v5_final.xml', 'w', encoding='utf-8').write(c)
print('OLD REFS', {k: c.count(k) for k in ['3.3.2.1 计算公式', '见 3.3.2 库存深度', '见 3.3.3 库存标签', '无值按 3.3.3']})
