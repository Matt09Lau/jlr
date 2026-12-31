# -*- coding: utf-8 -*-
"""阶段2：3.4 输出字段新增「36个月内新件」「一次性买断」两列(65->67)；
   4.2 查询条件新增这2项 + 更新标签说明枚举为组合标签。表格插新+删旧，评论保护。"""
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
    doc = d['data']['document']
    io.open('_wiki_refmap.json', 'w', encoding='utf-8').write(
        json.dumps(doc.get('reference_map', {}), ensure_ascii=False, indent=2))
    return doc


def op(cmd, content='', bid=None, refmap=False):
    a = ['docs', '+update', '--doc', DOC, '--command', cmd,
         '--doc-format', 'xml', '--content', content, '--as', 'user']
    if bid:
        a += ['--block-id', bid]
    if refmap:
        a += ['--reference-map', '@_wiki_refmap.json']
    d = cli(a)
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print('  ', cmd, (bid or '')[:14], '->', ok, '' if ok else str(d)[:300])
    assert ok
    return d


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


def parse_table(frag):
    tb = ET.fromstring(frag)
    rows = []
    for tr in tb.iter('tr'):
        vals = [''.join(p.itertext()).strip() for p in tr.findall('td/p')]
        if vals:
            rows.append(vals)
    return rows


def get_table(c, marker_a, marker_b=None):
    i = c.find('seq-marker="' + marker_a + '"')
    j = c.find('seq-marker="' + marker_b + '"') if marker_b else len(c)
    m = re.search(r'<table id="([^"]+)"', c[i:j])
    assert m, 'no table after ' + marker_a
    tid = m.group(1)
    ts = i + m.start()
    te = c.find('</table>', ts) + len('</table>')
    return tid, c[ts:te]


doc = fetch()
c = doc['content']
print('START REV', doc.get('revision_id'))

# ===== 3.4 标题 65 -> 67（幂等）=====
m = re.search(r'<h2 id="([^"]+)"[^>]*seq-marker="3.4">计算输出（(?:65|67) 个）</h2>', c)
assert m, '3.4 title not found'
h2id = m.group(1)
if '计算输出（65 个）' in c:
    op('block_replace', '<h2 seq="auto" seq-level="auto" seq-marker="3.4">计算输出（67 个）</h2>',
       bid=h2id, refmap=True)
else:
    print('  3.4 title already 67, skip')

# ===== 3.4 表格新增2行 =====
doc = fetch()
c = doc['content']
t34, frag34 = get_table(c, '3.4', '3.5')
rows34 = parse_table(frag34)
print('3.4 table', t34, 'rows', len(rows34), 'last', rows34[-1][:2])
if any(r[1] == '36个月内新件' for r in rows34):
    print('  3.4 already has 2 fields, skip')
else:
    assert rows34[0][0] == '1' and rows34[-1][0] == '65'
    rows34.append(['66', '36个月内新件',
                   'open PO.delivery_date（交货日期）最早值距计算日期 ＜ 36 个月 → 是，否则 → 否', '是'])
    rows34.append(['67', '一次性买断',
                   '配件主数据.is_all_time_buy（是否一次买断）＝ 是 → 是，否则 → 否', '否'])
    new34 = table(['序号', '字段名', '取值逻辑', '示例值'], rows34, [50, 175, 400, 109])
    op('block_insert_after', new34, bid=t34)

    doc = fetch()
    c = doc['content']
    i = c.find('seq-marker="3.4"')
    tabs = re.findall(r'<table id="([^"]+)"', c[i:c.find('seq-marker="3.5"')])
    print('  3.4 tables after insert', tabs)
    assert len(tabs) == 2 and t34 in tabs
    op('block_delete', '', bid=t34)

# ===== 4.2 查询条件表：新增2项 + 更新标签说明枚举 =====
doc = fetch()
c = doc['content']
t42, frag42 = get_table(c, '4.2')
rows42 = parse_table(frag42)
print('4.2 table', t42, 'rows', len(rows42), 'last', rows42[-1][:2])
assert rows42[0][0] == '销售组织'
# 更新标签说明枚举为组合标签
LABEL_DESC = ('全部 / 被替代,过去36个月无需求 / 被替代,过去36个月有需求 / '
              '过去36个月无需求 / 过去36个月有需求 / 过去12个月无需求 / '
              '曾经有活动,过去12个月无需求 / 库存深度超过36个月（组合规则见 3.3.2.4）')
for r in rows42:
    if r[0] == '标签说明':
        r[2] = LABEL_DESC
assert any(r[0] == '标签说明' for r in rows42)
assert not any(r[0] == '36个月内新件' for r in rows42)
rows42.append(['36个月内新件', '下拉，单选，可清空', '全部 / 是 / 否'])
rows42.append(['一次性买断', '下拉，单选，可清空', '全部 / 是 / 否'])
new42 = table(['筛选项', '类型', '说明'], rows42, [150, 150, 410])
op('block_insert_after', new42, bid=t42)

doc = fetch()
c = doc['content']
i = c.find('seq-marker="4.2"')
tabs = re.findall(r'<table id="([^"]+)"', c[i:])
print('  4.2 tables after insert', tabs)
assert len(tabs) == 2 and t42 in tabs
newt42 = [t for t in tabs if t != t42][0]
op('block_delete', '', bid=t42)

# ===== 终检 =====
doc = fetch()
c = doc['content']
rm = doc.get('reference_map', {})
io.open('_wiki_combo_2_after.xml', 'w', encoding='utf-8').write(c)
print('AFTER REV', doc.get('revision_id'))
print('COMMENTS', list(rm.get('comments', {}).keys()))
assert set(rm.get('comments', {}).keys()) == {'c1', 'c2', 'c3', 'c4', 'c5'}, 'COMMENT LOST'
for k, v in rm['comments'].items():
    m2 = re.search(r'block-id="([^"]+)"', v.get('data', ''))
    bid = m2.group(1) if m2 else '?'
    print('  ', k, 'anchor', bid[:14], 'present', bid in c)
    assert bid in c, 'anchor missing ' + k

s34 = c[c.find('seq-marker="3.4"'):c.find('seq-marker="3.5"')]
s42 = c[c.find('seq-marker="4.2"'):]
print('  3.4 title 67', '计算输出（67 个）' in s34)
assert '计算输出（67 个）' in s34
rows34b = parse_table(re.search(r'<table id="[^"]+".*?</table>', s34, re.S).group(0))
print('  3.4 rows', len(rows34b), 'last2', [r[1] for r in rows34b[-2:]])
assert len(rows34b) == 67 and rows34b[-2][1] == '36个月内新件' and rows34b[-1][1] == '一次性买断'
rows42b = parse_table(re.search(r'<table id="[^"]+".*?</table>', s42, re.S).group(0))
print('  4.2 rows', len(rows42b), 'has new', [r[0] for r in rows42b if r[0] in ('36个月内新件','一次性买断')])
assert any(r[0] == '36个月内新件' for r in rows42b) and any(r[0] == '一次性买断' for r in rows42b)
for r in rows42b:
    if r[0] == '标签说明':
        print('  4.2 标签说明', r[2][:80], '| combo', '被替代,过去36个月无需求' in r[2])
        assert '被替代,过去36个月无需求' in r[2]
print('STAGE2 DONE')
