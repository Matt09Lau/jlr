# -*- coding: utf-8 -*-
"""阶段B：同步 4.2 标签说明枚举 + 3.4 字段38 示例值 -> 正常。表格插新+删旧，评论保护。"""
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


def table(heads, rows, widths):
    return ('<table><colgroup>' + ''.join('<col width="%d"/>' % w for w in widths) + '</colgroup>'
            '<thead><tr>' + ''.join('<th vertical-align="top"><p><b>%s</b></p></th>' % esc(h) for h in heads)
            + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(cell(x) for x in r) + '</tr>' for r in rows)
            + '</tbody></table>')


def repl_table(c, marker_a, marker_b, tid, newtbl, ncol):
    """插新表+删旧表，返回最新 content"""
    op('block_insert_after', newtbl, bid=tid)
    doc = fetch()
    i = doc['content'].find('seq-marker="' + marker_a + '"')
    j = doc['content'].find('seq-marker="' + marker_b + '"') if marker_b else len(doc['content'])
    tabs = re.findall(r'<table id="([^"]+)"', doc['content'][i:j])
    print('  tables after insert', tabs)
    assert len(tabs) == 2 and tid in tabs, 'unexpected table count'
    op('block_delete', '', bid=tid)
    return fetch()['content']


# ===== 4.2 标签说明枚举 =====
LABEL_DESC = ('全部 / 正常 / 过去36个月无需求 / 过去12个月无需求 / 库存深度超过36个月 / '
              '被替代 / 被替代,正常 / 被替代,过去36个月无需求 / 被替代,过去12个月无需求 / '
              '被替代,库存深度超过36个月（组合规则见 3.3.2.4）')
doc = fetch(); c = doc['content']
i = c.find('seq-marker="4.2"')
m = re.search(r'<table id="([^"]+)"', c[i:])
t42 = m.group(1); ts = i + m.start(); te = c.find('</table>', ts) + 8
tb = ET.fromstring(c[ts:te])
rows42 = []
for tr in tb.iter('tr'):
    vals = [''.join(p.itertext()).strip() for p in tr.findall('td/p')]
    if vals:
        vals = (vals + [''] * 3)[:3]
        rows42.append(vals)
print('4.2 rows', len(rows42))
found = False
for r in rows42:
    if r[0] == '标签说明':
        r[2] = LABEL_DESC; found = True
assert found
new42 = table(['筛选项', '类型', '说明'], rows42, [150, 150, 410])
c = repl_table(c, '4.2', None, t42, new42, 3)

# ===== 3.4 字段38 示例值 -> 正常 =====
i = c.find('seq-marker="3.4"'); j = c.find('seq-marker="3.5"')
m = re.search(r'<table id="([^"]+)"', c[i:j])
t34 = m.group(1); ts = i + m.start(); te = c.find('</table>', ts) + 8
tb = ET.fromstring(c[ts:te])
rows34 = []
for tr in tb.iter('tr'):
    vals = [''.join(p.itertext()).strip() for p in tr.findall('td/p')]
    if vals:
        vals = (vals + [''] * 4)[:4]
        rows34.append(vals)
print('3.4 rows', len(rows34))
r38 = [r for r in rows34 if r[0] == '38']
print('r38 before', r38)
assert len(r38) == 1
r38[0][3] = '正常'
new34 = table(['序号', '字段名', '取值逻辑', '示例值'], rows34, [50, 175, 400, 109])
c = repl_table(c, '3.4', '3.5', t34, new34, 4)

# ===== 终检 =====
doc = fetch(); c = doc['content']
rm = doc.get('reference_map', {}).get('comments', {})
print('REV', doc.get('revision_id'), 'COMMENTS', list(rm.keys()))
io.open('_wiki_status_combo_final2.xml', 'w', encoding='utf-8').write(c)
for k, v in rm.items():
    m = re.search(r'block-id="([^"]+)"', v.get('data', ''))
    bid = m.group(1) if m else '?'
    print('  ', k, 'anchor', bid[:14], 'present', bid in c); assert bid in c
# 4.2
i = c.find('seq-marker="4.2"')
m = re.search(r'<table id="[^"]+"[^>]*>.*?</table>', c[i:], re.S)
tb = ET.fromstring(m.group(0))
r = [''.join(p.itertext()).strip() for tr in tb.iter('tr') for p in tr.findall('td/p')]
lbl = [[''.join(p.itertext()).strip() for p in tr.findall('td/p')] for tr in tb.iter('tr')]
lbl = [x for x in lbl if x and x[0] == '标签说明'][0]
print('  4.2 标签说明', lbl[2][:120])
assert '被替代,库存深度超过36个月' in lbl[2] and '正常' in lbl[2]
# 3.4
i = c.find('seq-marker="3.4"'); j = c.find('seq-marker="3.5"')
m = re.search(r'<table id="[^"]+"[^>]*>.*?</table>', c[i:j], re.S)
tb = ET.fromstring(m.group(0))
rows = [[''.join(p.itertext()).strip() for p in tr.findall('td/p')] for tr in tb.iter('tr')]
rows = [x for x in rows if x]
print('  3.4 rows', len(rows), 'r38', [x for x in rows if x[0] == '38'])
assert len(rows) == 67 and [x for x in rows if x[0] == '38'][0][3] == '正常'
cnt = {}
for tr in tb.iter('tr'):
    n = len(tr.findall('td'))
    if n: cnt[n] = cnt.get(n, 0) + 1
print('  3.4 td counts', cnt); assert cnt == {4: 67}
print('STAGE B DONE')
