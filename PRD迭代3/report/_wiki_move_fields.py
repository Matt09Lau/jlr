# -*- coding: utf-8 -*-
"""把 3.4 表尾的「36个月内新件」「是否一次买断」移到「未来第1周预测」前，重排序号 1..67。
   表格插新+删旧；评论(refmap)保护。"""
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


def cell(t):
    return '<td vertical-align="top"><p>%s</p></td>' % esc(t)


def table(heads, rows, widths):
    return ('<table><colgroup>' + ''.join('<col width="%d"/>' % w for w in widths) + '</colgroup>'
            '<thead><tr>' + ''.join('<th vertical-align="top"><p><b>%s</b></p></th>' % esc(h) for h in heads)
            + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(cell(x) for x in r) + '</tr>' for r in rows)
            + '</tbody></table>')


doc = fetch()
c = doc['content']
i = c.find('seq-marker="3.4"'); j = c.find('seq-marker="3.5"')
m = re.search(r'<table id="([^"]+)"', c[i:j])
t34 = m.group(1); ts = i + m.start(); te = c.find('</table>', ts) + 8
tb = ET.fromstring(c[ts:te])
rows = []
for tr in tb.iter('tr'):
    vals = [''.join(p.itertext()).strip() for p in tr.findall('td/p')]
    if vals:
        vals = (vals + [''] * 4)[:4]
        rows.append(vals)
print('START REV', doc.get('revision_id'), 'rows', len(rows))

# 取出两字段（按字段名匹配，兼容“一次性买断”/“是否一次买断”）
new_fields = [r for r in rows if r[1] in ('36个月内新件', '一次性买断', '是否一次买断')]
print('  found fields', [(r[0], r[1]) for r in new_fields])
assert len(new_fields) == 2
# 统一字段名为 PRD 口径
f_new = next(r for r in new_fields if '新件' in r[1]); f_new = [f_new[0], '36个月内新件', f_new[2], f_new[3]]
f_atb = next(r for r in new_fields if '买断' in r[1]); f_atb = [f_atb[0], '是否一次买断', f_atb[2], f_atb[3]]

# 去掉两字段，剩余65行
rest = [r for r in rows if r not in new_fields]
assert len(rest) == 65
# 找「未来第1周预测」位置
idx = next(k for k, r in enumerate(rest) if r[1] == '未来第1周预测')
print('  未来第1周预测 at index', idx, 'old seq', rest[idx][0])
# 插入
merged = rest[:idx] + [f_new, f_atb] + rest[idx:]
# 重排序号
for k, r in enumerate(merged):
    r[0] = str(k + 1)
print('  total', len(merged), 'around:', [(r[0], r[1]) for r in merged[idx-1:idx+4]])
assert len(merged) == 67
assert merged[idx][1] == '36个月内新件' and merged[idx+1][1] == '是否一次买断'
assert merged[idx+2][1] == '未来第1周预测'

newtbl = table(['序号', '字段名', '取值逻辑', '示例值'], merged, [50, 175, 400, 109])
op('block_insert_after', newtbl, bid=t34)

doc = fetch(); c = doc['content']
i = c.find('seq-marker="3.4"'); j = c.find('seq-marker="3.5"')
tabs = re.findall(r'<table id="([^"]+)"', c[i:j])
print('  tables after insert', tabs)
assert len(tabs) == 2 and t34 in tabs
op('block_delete', '', bid=t34)

# 终检
doc = fetch(); c = doc['content']
rm = doc.get('reference_map', {}).get('comments', {})
print('REV', doc.get('revision_id'), 'COMMENTS', list(rm.keys()))
io.open('_wiki_move_fields_after.xml', 'w', encoding='utf-8').write(c)
for k, v in rm.items():
    mm = re.search(r'block-id="([^"]+)"', v.get('data', ''))
    bid = mm.group(1) if mm else '?'
    print('  ', k, 'anchor', bid[:14], 'present', bid in c); assert bid in c
i = c.find('seq-marker="3.4"'); j = c.find('seq-marker="3.5"')
m = re.search(r'<table id="[^"]+"[^>]*>.*?</table>', c[i:j], re.S)
tb = ET.fromstring(m.group(0))
rows2 = []
for tr in tb.iter('tr'):
    vals = [''.join(p.itertext()).strip() for p in tr.findall('td/p')]
    if vals: rows2.append(vals)
print('  final rows', len(rows2), 'seqs ok', [r[0] for r in rows2] == [str(x) for x in range(1, 68)])
assert len(rows2) == 67 and [r[0] for r in rows2] == [str(x) for x in range(1, 68)]
names = [r[1] for r in rows2]
k = names.index('未来第1周预测')
print('  around 未来第1周预测', names[k-2:k+2])
assert names[k-2:k] == ['36个月内新件', '是否一次买断']
cnt = {}
for tr in tb.iter('tr'):
    n = len(tr.findall('td'))
    if n: cnt[n] = cnt.get(n, 0) + 1
print('  td counts', cnt); assert cnt == {4: 67}
print('MOVE DONE')
