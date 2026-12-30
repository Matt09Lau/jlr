# -*- coding: utf-8 -*-
"""Xj16 V3：同步用户新增3字段（替代时间/替代是否超过一年/替代链条展示）到 3.3.2.4、4.2、3.5 内嵌表"""
import json, re, subprocess

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
TK = 'AQxos6Hd9hQhYvtJfuscuorSnyc'
SID = 'XSOyHe'


def cli(args):
    r = subprocess.run([NODE, RUNJS] + [str(a) for a in args], capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:300]}


def ck(d, tag):
    ok = d.get('ok') and ((d.get('data') or {}).get('result') in ('success', 'partial_success')
                          or 'revision' in (d.get('data') or {}) or 'annotated_csv' in (d.get('data') or {}))
    print(('OK   ' if ok else 'FAIL ') + tag + ('' if ok else ' | ' + str(d.get('error') or d.get('data'))[:300]))
    assert ok, (tag, d)


def fetch(name):
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--scope', 'full', '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), d
    doc = d['data']['document']
    open(BASE + '/' + name, 'w', encoding='utf-8').write(doc['content'])
    print('FETCH rev', doc['revision_id'], '->', name)
    return doc['content']


def E(x):
    return x.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def td(text):
    return '<td vertical-align="top"><p>%s</p></td>' % E(text)


xml = fetch('_xj16_v3_before.xml')

# 1) 3.3.2.4 判断逻辑锚定到本报表新字段，保留 365 天口径
OLD_DEF = ('替代是否超过一年 ＝ 当前时间 − 替代时间（<a href="https://rv5ng7gbiu.feishu.cn/wiki/'
           'KhRtweL2viSQu3kvHzRcdnL8n1b?sheet=5XYzoH"><span text-color="rgb(100,37,208)">替换关系</span>'
           '</a>.生效日期，即 Supersession.Valid From）＞ 365天 → 是，否则 → 否')
NEW_DEF = ('替代是否超过一年 ＝ 本报表.替代是否超过一年（当前时间 − 本报表.替代时间 ＞ 365天 → 是，否则 → 否；'
           '替代时间取 <a href="https://rv5ng7gbiu.feishu.cn/wiki/'
           'KhRtweL2viSQu3kvHzRcdnL8n1b?sheet=5XYzoH"><span text-color="rgb(100,37,208)">替换关系</span>'
           '</a>.生效日期，即 Supersession.Valid From）')
assert xml.count(OLD_DEF) == 1, ('OLD_DEF', xml.count(OLD_DEF))
ck(cli(['docs', '+update', '--doc', DOC, '--command', 'str_replace',
        '--pattern', OLD_DEF, '--content', NEW_DEF, '--as', 'user']), '3.3.2.4 锚定本报表新字段')
xml = fetch('_xj16_v3_step1.xml')

# 2) 4.2 查询表末尾新增「替代是否超过一年」下拉（同总仓）
m = re.search(r'<table id="([^"]+)"><colgroup><col width="130"/><col width="250"/><col width="300"/></colgroup>'
              r'<thead><tr><th[^>]*><p[^>]*>筛选项</p>', xml[xml.find('seq-marker="4.2"'):])
assert m, '4.2 表未找到'
OLD_TBL = m.group(1)
seg = xml[xml.find('seq-marker="4.2"'):xml.find('seq-marker="5."')]
old_tbl_xml = re.search(r'<table id="' + OLD_TBL + r'">.*?</table>', seg, re.S).group(0)
new_row = '<tr>' + td('替代是否超过一年') + td('下拉，单选，可清空') + td('全部 / 是 / 否') + '</tr>'
new_tbl_xml = old_tbl_xml.replace('</tbody></table>', new_row + '</tbody></table>')
assert new_tbl_xml != old_tbl_xml
ck(cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after', '--doc-format', 'xml',
        '--content', '<p>PAD_XJ16V3</p>' + new_tbl_xml, '--block-id', OLD_TBL, '--as', 'user']), '插入含新筛选项的 4.2 表')
xml = fetch('_xj16_v3_step2.xml')

seg = xml[xml.find('seq-marker="4.2"'):xml.find('seq-marker="5."')]
pads = re.findall(r'<p id="([^"]+)">PAD_XJ16V3</p>', seg)
assert len(pads) == 1, ('PAD', pads)
ck(cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
        '--block-id', pads[0], '--as', 'user']), '删除 4.2 PAD')
ck(cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
        '--block-id', OLD_TBL, '--as', 'user']), '删除旧 4.2 表')
xml = fetch('_xj16_v3_step3.xml')

# 3) 3.5 内嵌表 XSOyHe：在 G 列前插入 3 列（继承 F 列样式），写表头与示例值
ck(cli(['sheets', '+dim-insert', '--spreadsheet-token', TK, '--sheet-id', SID,
        '--position', 'G', '--count', '3', '--inherit-style', 'before', '--as', 'user']), '3.5 表插入 G:I 三列')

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
ck(cli(['sheets', '+cells-set', '--spreadsheet-token', TK, '--sheet-id', SID,
        '--range', 'G2:I9', '--cells', json.dumps(cells, ensure_ascii=False), '--as', 'user']), '3.5 表写 3 列值')
d = cli(['sheets', '+csv-get', '--spreadsheet-token', TK, '--sheet-id', SID, '--as', 'user'])
csv = d['data']['annotated_csv']
print('3.5 HEADER', csv.splitlines()[1][:220])
print('3.5 ROW7', csv.splitlines()[6][:220])
assert '替代时间,替代是否超过一年,替代链条展示,最新替代件号' in csv
print('VERIFY OK')
