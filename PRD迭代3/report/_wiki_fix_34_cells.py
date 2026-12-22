# -*- coding: utf-8 -*-
"""规范化 3.4 表：每行统一为 4 列（去掉历史残留的空 td），保留第38行新示例值。"""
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
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids',
             '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok')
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


def cell(t):
    return '<td vertical-align="top"><p>%s</p></td>' % esc(t)


doc = fetch()
c = doc['content']
i = c.find('seq-marker="3.4"')
j = c.find('seq-marker="3.5"')
m = re.search(r'<table id="([^"]+)"', c[i:j])
t34 = m.group(1)
ts = i + m.start()
te = c.find('</table>', ts) + len('</table>')
tb = ET.fromstring(c[ts:te])
rows = []
for tr in tb.iter('tr'):
    vals = [''.join(p.itertext()).strip() for p in tr.findall('td/p')]
    if not vals:
        continue
    # 只保留前4列，丢弃历史残留空 td
    vals = (vals + [''] * 4)[:4]
    rows.append(vals)
bad = [(r[0], len(r)) for r in []]
print('rows', len(rows), 'r38', [r for r in rows if r[0] == '38'])
assert len(rows) == 67 and rows[-1][0] == '67'

tbl = ('<table><colgroup><col width="50"/><col width="175"/><col width="400"/><col width="109"/></colgroup>'
       '<thead><tr>' + ''.join('<th vertical-align="top"><p><b>%s</b></p></th>' % esc(h)
                               for h in ['序号', '字段名', '取值逻辑', '示例值']) + '</tr></thead><tbody>'
       + ''.join('<tr>' + ''.join(cell(x) for x in r) + '</tr>' for r in rows)
       + '</tbody></table>')
op('block_insert_after', tbl, bid=t34)

doc = fetch()
c = doc['content']
i = c.find('seq-marker="3.4"')
tabs = re.findall(r'<table id="([^"]+)"', c[i:c.find('seq-marker="3.5"')])
assert len(tabs) == 2 and t34 in tabs
op('block_delete', '', bid=t34)

doc = fetch()
c = doc['content']
rm = doc.get('reference_map', {})
print('REV', doc.get('revision_id'), 'COMMENTS', list(rm.get('comments', {}).keys()))
assert set(rm.get('comments', {}).keys()) == {'c1', 'c2', 'c3', 'c4', 'c5'}
i = c.find('seq-marker="3.4"')
j = c.find('seq-marker="3.5"')
mm = re.search(r'<table id="[^"]+".*?</table>', c[i:j], re.S)
tb2 = ET.fromstring(mm.group(0))
counts = {}
for tr in tb2.iter('tr'):
    n = len(tr.findall('td'))
    if n:
        counts[n] = counts.get(n, 0) + 1
print('td counts per row', counts)
assert counts == {4: 67}, 'not all rows 4 cols'
r38 = [[''.join(p.itertext()).strip() for p in tr.findall('td/p')] for tr in tb2.iter('tr')]
r38 = [r for r in r38 if r and r[0] == '38'][0]
print('r38', r38)
assert r38[3] == '过去36个月有需求'
print('DONE')
