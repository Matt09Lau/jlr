# -*- coding: utf-8 -*-
"""把 4.2 查询条件「一次性买断」改名为「是否一次买断」，与 3.4/设计稿一致。"""
import json, subprocess, re, html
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
    assert d.get('ok')
    return d['data']['document']


def op(cmd, content='', bid=None):
    a = ['docs', '+update', '--doc', DOC, '--command', cmd,
         '--doc-format', 'xml', '--content', content, '--as', 'user']
    if bid:
        a += ['--block-id', bid]
    d = cli(a)
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print('  ', cmd, (bid or '')[:14], '->', ok, '' if ok else str(d)[:300]); assert ok


def esc(s):
    return html.escape(s, quote=False)


def cell(t):
    return '<td vertical-align="top"><p>%s</p></td>' % esc(t)


doc = fetch(); c = doc['content']
i = c.find('seq-marker="4.2"')
m = re.search(r'<table id="([^"]+)"', c[i:])
t42 = m.group(1); ts = i + m.start(); te = c.find('</table>', ts) + 8
tb = ET.fromstring(c[ts:te])
rows = []
for tr in tb.iter('tr'):
    vals = [''.join(p.itertext()).strip() for p in tr.findall('td/p')]
    if vals:
        vals = (vals + [''] * 3)[:3]
        rows.append(vals)
hit = [r for r in rows if r[0] == '一次性买断']
print('  found', hit)
assert len(hit) == 1
hit[0][0] = '是否一次买断'
tbl = ('<table><colgroup><col width="150"/><col width="150"/><col width="410"/></colgroup>'
       '<thead><tr>' + ''.join('<th vertical-align="top"><p><b>%s</b></p></th>' % esc(h)
                               for h in ['筛选项', '类型', '说明']) + '</tr></thead><tbody>'
       + ''.join('<tr>' + ''.join(cell(x) for x in r) + '</tr>' for r in rows)
       + '</tbody></table>')
op('block_insert_after', tbl, bid=t42)
doc = fetch(); c = doc['content']
i = c.find('seq-marker="4.2"')
tabs = re.findall(r'<table id="([^"]+)"', c[i:])
print('  tables', tabs); assert len(tabs) == 2 and t42 in tabs
op('block_delete', '', bid=t42)

doc = fetch(); c = doc['content']
print('REV', doc.get('revision_id'), 'COMMENTS', list(doc.get('reference_map', {}).get('comments', {}).keys()))
i = c.find('seq-marker="4.2"')
m = re.search(r'<table id="[^"]+"[^>]*>.*?</table>', c[i:], re.S)
tb = ET.fromstring(m.group(0))
rows = [[''.join(p.itertext()).strip() for p in tr.findall('td/p')] for tr in tb.iter('tr')]
rows = [x for x in rows if x]
print('  last3', [x[0] for x in rows[-3:]])
assert [x[0] for x in rows[-3:]] == ['标签说明', '36个月内新件', '是否一次买断']
print('RENAME DONE')
