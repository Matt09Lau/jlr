# -*- coding: utf-8 -*-
"""重建 3.3.2.4 标签说明表：两档无需求改互斥口径（与 3.3.2.1/3.3.2.2 一致）"""
import json, subprocess, io, re, html

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'


def cli(a):
    r = subprocess.run([NODE, RUNJS] + a, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:500], 'err': r.stderr[:300]}


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok')
    return d['data']['document']


def op(cmd, content='', bid=None):
    a = ['docs', '+update', '--doc', DOC, '--command', cmd,
         '--doc-format', 'xml', '--content', content, '--as', 'user']
    if bid:
        a += ['--block-id', bid]
    d = cli(a)
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print('  ', cmd, (bid or '')[:14], ok, '' if ok else str(d)[:200])
    assert ok


def esc(s):
    return html.escape(s, quote=False)


def cell(t):
    return '<td vertical-align="top"><p>%s</p></td>' % esc(t)


d = fetch()
c = d['content']
i = c.find('seq-marker="3.3.2.4"')
j = c.find('seq-marker="3.3.3"')
seg = c[i:j]
old = re.search(r'<table id="([^"]+)"', seg).group(1)
print('OLD TABLE', old)

rows = [
    ('1', '被替代', '本报表.最新替代件号 非空 且 ≠ 本报表.配件号', '该件已被替代，优先标记'),
    ('2', '36个月内新件', '取 open PO.delivery_date（交货日期）最早值作为首次到货日期，距计算日期 ＜ 36 个月', '历史销量不足；原「不统计新件」规则改为打标'),
    ('3', '一次性买断', '配件主数据.is_all_time_buy（是否一次买断）＝ 是', '由 ATB 监控报表单独覆盖；原「不统计」规则改为打标'),
    ('4', '曾经有活动', '本报表.是否有活动 ＝ 是（配件主数据.是否活动件，含历史活动登记）', '活动件不判高库存预警'),
    ('5', '过去36个月无需求', '本报表.过去36个月需求 ＝ 0', '呆滞'),
    ('6', '过去12个月无需求', '本报表.过去12个月需求 ＝ 0 且 本报表.过去36个月需求 ＞ 0', '部分呆滞'),
    ('7', '库存深度超过36个月', '本报表.过去12个月需求 ＞ 0 且 本报表.预期库存月数 ＞ 36', '库存深度过高'),
    ('8', '正常', '其余', '兜底'),
]
heads = ['序号', '标签', '判断逻辑', '说明']
tbl = ('<table><colgroup><col width="60"/><col width="150"/><col width="421"/><col width="220"/></colgroup>'
       '<thead><tr>' + ''.join('<th vertical-align="top"><p><b>%s</b></p></th>' % esc(h) for h in heads) + '</tr></thead>'
       '<tbody>' + ''.join('<tr>' + ''.join(cell(x) for x in r) + '</tr>' for r in rows) + '</tbody></table>')
op('block_insert_after', tbl, bid=old)

d2 = fetch()
seg2 = d2['content'][d2['content'].find('seq-marker="3.3.2.4"'):d2['content'].find('seq-marker="3.3.3"')]
tabs = re.findall(r'<table id="([^"]+)"', seg2)
print('  tables after insert', tabs)
assert len(tabs) == 2 and old in tabs
op('block_delete', '', bid=old)

d3 = fetch()
doc3 = d3['data']
c3 = doc3['content']
seg3 = c3[c3.find('seq-marker="3.3.2.4"'):c3.find('seq-marker="3.3.3"')]
io.open('_wiki_322_after.xml', 'w', encoding='utf-8').write(c3)
print('REV', doc3.get('revision_id'), 'COMMENTS', list(doc3.get('reference_map', {}).get('comments', {}).keys()))
assert set(doc3.get('reference_map', {}).get('comments', {}).keys()) == {'c1', 'c2', 'c3', 'c4', 'c5'}
for kw in ['过去36个月无需求', '过去12个月需求 ＝ 0 且 本报表.过去36个月需求 ＞ 0', '部分呆滞', '库存深度过高', '被替代', '曾经有活动']:
    print('  has', kw, kw in seg3)
    assert kw in seg3
print('DONE')
