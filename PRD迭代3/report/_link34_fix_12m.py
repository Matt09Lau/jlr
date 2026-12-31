# -*- coding: utf-8 -*-
"""统一3.3.2.4口径为12个月，删除重复组合示例表，保留评论c4。"""
import io
import re
import json
import subprocess
import xml.etree.ElementTree as ET
from html import escape

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'


def cli(args):
    r = subprocess.run([NODE, RUNJS] + args, capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:400]}


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids',
             '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), d
    return d['data']['document']


def txt(t):
    return escape(str(t), quote=False)


def colgroup(widths):
    return '<colgroup>' + ''.join('<col width="%d"/>' % w for w in widths) + '</colgroup>'


def make_table(headers, rows, widths):
    th = '<thead><tr>' + ''.join('<th vertical-align="top"><p><b>%s</b></p></th>' % txt(x) for x in headers) + '</tr></thead>'
    trs = ''.join('<tr>' + ''.join('<td vertical-align="top"><p>%s</p></td>' % txt(x) for x in r) + '</tr>' for r in rows)
    return '<table>%s%s<tbody>%s</tbody></table>' % (colgroup(widths), th, trs)


def parse_table(frag):
    tb = ET.fromstring(frag)
    headers = [''.join(th.itertext()).strip() for th in tb.iter('th')]
    rows = []
    for tr in tb.iter('tr'):
        tds = tr.findall('td')
        if tds:
            rows.append([''.join(td.itertext()).strip() for td in tds])
    return headers, rows


def get_tables(doc):
    c = doc['content']
    i = c.find('seq-marker="3.3.2.4"'); j = c.find('seq-marker="3.3.3"')
    s = c[i:j]
    out = []
    for m in re.finditer(r'<table id="([^"]+)"', s):
        st = m.start(); en = s.find('</table>', st) + len('</table>')
        out.append((m.group(1), s[st:en], st, en))
    return s, out


doc = fetch()
print('REV', doc['revision_id'], 'COMMENTS', sorted(doc.get('reference_map', {}).get('comments', {}).keys()))
rmpath = '_link34_refmap.json'
io.open(rmpath, 'w', encoding='utf-8').write(json.dumps(doc.get('reference_map', {}), ensure_ascii=False))

s, tabs = get_tables(doc)
print('TABLES', [t[0] for t in tabs])
assert len(tabs) == 4

t1_id, t1_frag, _, _ = tabs[0]
t2_id, t2_frag, _, _ = tabs[1]
t3_id, t3_frag, _, _ = tabs[2]

# ===== 表1 维度表：判断逻辑与正常行 36 -> 12 =====
h1, r1 = parse_table(t1_frag)
for r in r1:
    if r[2] == '库存深度超过12个月':
        r[3] = '本报表.过去12个月需求 ＞ 0 且 本报表.预期库存月数 ＞ 12'
    if r[2] == '正常':
        r[3] = '其余（过去12个月需求 ＞ 0 且 本报表.预期库存月数 ≤ 12）'
new_t1 = make_table(h1, r1, [50, 90, 160, 340, 200])

# ===== 表2 组合示例：36个月 -> 12个月 =====
h2, r2 = parse_table(t2_frag)
for r in r2:
    for k in range(len(r)):
        r[k] = r[k].replace('库存深度超过36个月', '库存深度超过12个月')
new_t2 = make_table(h2, r2, [110, 220, 220, 240])

# ===== 先重建表1（插新+删旧，用 refmap 保 c4）=====
r = cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after',
         '--doc-format', 'xml', '--content', new_t1, '--block-id', t1_id,
         '--reference-map', '@' + rmpath, '--as', 'user'])
print('INSERT T1', r.get('ok'))
assert r.get('ok'), r
doc = fetch()
_, now = get_tables(doc)
new1 = [t for t in now if t[0] not in (t1_id, t2_id, t3_id)]
print('after insert t1 tables', [t[0] for t in now])
# 删除紧邻 t1_id 之后的新表之外的旧表：按位置找 t1_id 之后的第一个表
idx = [t[0] for t in now].index(t1_id)
old_to_del = now[idx]  # t1_id 本身
r = cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
         '--doc-format', 'xml', '--content', '', '--block-id', t1_id, '--as', 'user'])
print('DELETE T1', r.get('ok'))
assert r.get('ok'), r

# ===== 重建表2 =====
doc = fetch()
_, now = get_tables(doc)
t2now = [t for t in now if t[0] == t2_id]
assert len(t2now) == 1, [t[0] for t in now]
r = cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after',
         '--doc-format', 'xml', '--content', new_t2, '--block-id', t2_id,
         '--reference-map', '@' + rmpath, '--as', 'user'])
print('INSERT T2', r.get('ok'))
assert r.get('ok'), r
r = cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
         '--doc-format', 'xml', '--content', '', '--block-id', t2_id, '--as', 'user'])
print('DELETE T2', r.get('ok'))
assert r.get('ok'), r

# ===== 删除重复表3（无评论，直接删）=====
doc = fetch()
_, now = get_tables(doc)
print('before del t3', [t[0] for t in now])
if t3_id in [t[0] for t in now]:
    r = cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
             '--doc-format', 'xml', '--content', '', '--block-id', t3_id, '--as', 'user'])
    print('DELETE T3', r.get('ok'))
    assert r.get('ok'), r

# ===== 终检 =====
doc = fetch()
c = doc['content']
print('FINAL REV', doc['revision_id'], 'COMMENTS', sorted(doc.get('reference_map', {}).get('comments', {}).keys()))
s, now = get_tables(doc)
print('3.3.2.4 tables', len(now))
print('36个月残留 in 3.3.2.4:', s.count('库存深度超过36个月'))
print('>36个月残留:', '预期库存月数 ＞ 36' in s, '≤36残留:', '预期库存月数 ≤ 36' in s)
print('>12存在:', '预期库存月数 ＞ 12' in s)
assert s.count('库存深度超过36个月') == 0
assert '预期库存月数 ＞ 36' not in s
io.open('_link34_final.xml', 'w', encoding='utf-8').write(c)
print('DONE')
