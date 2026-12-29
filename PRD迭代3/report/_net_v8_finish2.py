# -*- coding: utf-8 -*-
"""V8 续2：插入完整字段表（需 <p>+<table> 组合），清理试插表，补查询条件与配图"""
import json, subprocess
from html import escape as E

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Se5pdO3HNomE5Axg54TciU3un6f'
SUB = 'doxcnTieikFeWBVZS6ThLOBHlKe'
OLD_TBL = 'doxcnIvLp1Xle7vgK8Q7jisp56b'
P2 = 'Ai8CdKywno3iJgxlr94cl31xnSf'
P3 = 'H88DdmFMRoeKbrxBkvDcNM3qnXg'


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


def ins_after(bid, content, tag):
    check(cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after', '--doc-format', 'xml',
               '--content', content, '--block-id', bid, '--as', 'user']), tag)


def dele(bid, tag):
    check(cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
               '--block-id', bid, '--as', 'user']), tag)


def rep(bid, content, tag):
    check(cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace', '--doc-format', 'xml',
               '--content', content, '--block-id', bid, '--as', 'user']), tag)


def link(sid, label):
    return ('<a href="https://rv5ng7gbiu.feishu.cn/wiki/KhRtweL2viSQu3kvHzRcdnL8n1b?sheet=%s">'
            '<span text-color="rgb(100,37,208)">%s</span></a>') % (sid, E(label))


HEAD = ['序号', '字段名', '取值逻辑', '示例值']
ROWS = [
    ('1', '替代时间',
     link('5XYzoH', '替换关系') + '.生效日期（Supersession.Valid From）；无对应替代关系记录时为空',
     '2024-03-02'),
    ('2', '替代是否超过一年',
     '当前时间 − 替代时间 ＞ 1 年 → 是，否则 → 否（不含恰好 1 年整）；替代时间为空时记「否」【待确认】',
     '是'),
]
trs = ['<tr>' + ''.join('<td vertical-align="top"><p><b>%s</b></p></td>' % E(h) for h in HEAD) + '</tr>']
for no, name, logic, val in ROWS:
    trs.append('<tr><td vertical-align="top"><p>%s</p></td><td vertical-align="top"><p>%s</p></td>'
               '<td vertical-align="top"><p>%s</p></td><td vertical-align="top"><p>%s</p></td></tr>'
               % (E(no), E(name), logic, E(val)))
ins_after(SUB, '<p>TBLPAD</p><table>' + ''.join(trs) + '</table>', '5. 完整新增字段表')

# 删除 TBLPAD 与试插表
c = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--scope', 'full', '--doc-format', 'xml', '--as', 'user'])
assert c.get('ok'), c
xml = c['data']['document']['content']
import re
m = re.search(r'<p id="([^"]+)">TBLPAD</p>', xml)
assert m, 'TBLPAD not found'
dele(m.group(1), '5. 删除 TBLPAD')
dele(OLD_TBL, '5. 删除试插表')

# 查询条件
rep(P2, '<p>查询条件新增「替代是否超过一年」下拉筛选，单选、可清空，选项：全部 / 是 / 否；按本页「替代是否超过一年」字段精确匹配。</p>',
    '5. 查询条件')

# 配图
imgs = ('<img path="@./replace_chain_20261229.png" width="760" caption="替代链页面（新增替代时间、替代是否超过一年列与查询条件）"/>'
        '<img path="@./replace_chain_filter_20261229.png" width="760" caption="替代是否超过一年下拉筛选（全部 / 是 / 否）"/>')
ins_after(P3, imgs, '5. 插入替代链配图')
dele(P3, '5. 删除占位空段')

c = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--scope', 'full', '--doc-format', 'xml', '--as', 'user'])
assert c.get('ok'), c
xml = c['data']['document']['content']
open('_net_v8_check.xml', 'w', encoding='utf-8').write(xml)
print('REV', c['data']['document']['revision_id'])
i = xml.find('替代链功能调整')
print('SECTION5:', xml[i-60:i+3200].replace('><', '>\n<'))
