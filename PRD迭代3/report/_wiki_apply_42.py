# -*- coding: utf-8 -*-
"""续接：4.2 查询表新增「标签说明」筛选项 + 全量终检（评论保护）"""
import json, subprocess, io, re, html
import xml.etree.ElementTree as ET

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
    assert d.get('ok'), str(d)[:400]
    return d['data']['document']


def op(cmd, content='', bid=None):
    a = ['docs', '+update', '--doc', DOC, '--command', cmd,
         '--doc-format', 'xml', '--content', content, '--as', 'user']
    if bid:
        a += ['--block-id', bid]
    d = cli(a)
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print('  ', cmd, (bid or '')[:14], '->', ok, '' if ok else str(d)[:300])
    assert ok


def esc(s):
    return html.escape(s, quote=False)


def cell(txt):
    return '<td vertical-align="top"><p>%s</p></td>' % esc(txt)


doc = fetch()
c = doc['content']
print('START REV', doc.get('revision_id'))

# 从 h2 4.2 之后取第一个完整 table
i = c.find('seq-marker="4.2"')
m = re.search(r'<table id="([^"]+)"', c[i:])
assert m
t42 = m.group(1)
ts = i + m.start()
te = c.find('</table>', ts) + len('</table>')
frag = c[ts:te]
print('4.2 table id', t42, 'frag len', len(frag))

tb = ET.fromstring(frag)
rows = []
for tr in tb.iter('tr'):
    vals = [''.join(p.itertext()).strip() for p in tr.findall('td/p')]
    if vals:
        rows.append(vals)
print('  rows parsed', len(rows), '| first', rows[0][0], '| last', rows[-1][0])
assert rows[0][0] == '销售组织' and rows[-1][0] == '库存过量数量'
assert not any(r[0] == '标签说明' for r in rows), 'already added'
rows.append(['标签说明', '下拉，单选，可清空',
             '全部 / 被替代 / 36个月内新件 / 一次性买断 / 曾经有活动 / 过去12个月无需求 / 过去36个月无需求 / 库存深度超过36个月 / 正常'])

heads = ['筛选项', '类型', '说明']
new_tbl = ('<table><colgroup><col width="150"/><col width="150"/><col width="410"/></colgroup>'
           '<thead><tr>' + ''.join('<th vertical-align="top"><p><b>%s</b></p></th>' % esc(h) for h in heads)
           + '</tr></thead><tbody>'
           + ''.join('<tr>' + ''.join(cell(x) for x in r) + '</tr>' for r in rows)
           + '</tbody></table>')
op('block_insert_after', new_tbl, bid=t42)

d2 = fetch()
c2 = d2['content']
i2 = c2.find('seq-marker="4.2"')
t42s = re.findall(r'<table id="([^"]+)"', c2[i2:])
print('  tables after insert', t42s)
assert len(t42s) == 2 and t42 in t42s
op('block_delete', '', bid=t42)

# ===== 终检 =====
d3 = fetch()
c3 = d3['content']
rm3 = d3.get('reference_map', {})
io.open('_wiki_322_after.xml', 'w', encoding='utf-8').write(c3)
print('AFTER REV', d3.get('revision_id'))
print('COMMENTS', list(rm3.get('comments', {}).keys()))
assert set(rm3.get('comments', {}).keys()) == {'c1', 'c2', 'c3', 'c4', 'c5'}, 'COMMENT LOST'
for k, v in rm3['comments'].items():
    m2 = re.search(r'block-id="([^"]+)"', v['data'])
    bid = m2.group(1) if m2 else '?'
    print('  ', k, 'anchor', bid, 'present', bid in c3)
    assert bid in c3, 'comment anchor missing: ' + k

s32 = c3[c3.find('seq-marker="3.2"'):c3.find('seq-marker="3.3"')]
s324 = c3[c3.find('seq-marker="3.3.2.4"'):c3.find('seq-marker="3.3.3"')]
s42 = c3[c3.find('seq-marker="4.2"'):]
t32 = html.unescape(re.sub('<[^>]+>', '', s32))
t324 = html.unescape(re.sub('<[^>]+>', '', s324))
t42 = html.unescape(re.sub('<[^>]+>', '', s42))
print('--- 3.2 ---', t32[:420])
print('--- 3.3.2.4 ---', t324[:1000])
print('--- checks ---')
for kw in ['不再过滤', '打标', '可在查询条件中筛选']:
    print('  3.2', kw, kw in t32)
for kw in ['被替代', '36个月内新件', '一次性买断', '曾经有活动', '过去12个月无需求', '过去36个月无需求', '库存深度超过36个月', '优先级', '最终仅输出一个标签']:
    print('  3.3.2.4', kw, kw in t324)
for kw in ['不统计all time by', '不统计36', '剔除、不进入报表']:
    print('  3.2 removed', kw, kw not in t32)
print('  4.2 标签说明', '标签说明' in t42, '| 4.2 tables', len(re.findall(r'<table id=', s42)))
print('DONE')
