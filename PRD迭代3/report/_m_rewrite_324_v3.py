# -*- coding: utf-8 -*-
"""3.3.2.4 标签说明：严格按用户给的 7 行表格输出（只补 4/6 行空白），删除表外文字；
4.2「标签说明」枚举同步为 7 行表的取值集合。"""
import io, re, json, subprocess
from html import escape

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'


def cli(args):
    r = subprocess.run([NODE, RUNJS] + args, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:400]}


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids',
             '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), d
    return d['data']['document']


def esc(t):
    return escape(t, quote=False)


def op(command, content, bid):
    a = ['docs', '+update', '--doc', DOC, '--command', command,
         '--doc-format', 'xml', '--content', content, '--block-id', bid, '--as', 'user']
    d = cli(a)
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print('  ', command, bid[:14], '->', ok, '' if ok else str(d)[:300])
    assert ok, d


# 严格按用户给的 7 行（1/2/3/5/7 行文字照抄；4/6 行为用户原表空白，按 3/5 行同构补齐）
ROWS = [
    ['1', '呆滞', '过去36个月无需求',
     '库存标签 = 呆滞（是否呆滞 = 是）且 未被替代',
     '36个月无销量、被判呆滞，且未被替代'],
    ['2', '呆滞', '被替代,过去36个月无需求',
     '库存标签 = 呆滞 且 被替代（最新替代件号 非空 且 ≠ 配件号）',
     '36个月无销量、被判呆滞，且已被替代'],
    ['3', '过剩', '被替代,过去36个月无需求',
     '库存标签 = 正常 且 过去36个月需求 = 0 且 36个月内新件 = 是 且 被替代',
     '36个月内新件尚无销量，不判呆滞，且已被替代'],
    ['4', '过剩', '被替代,过去36个月有需求',
     '库存标签 = 正常 且 过去36个月需求 ＞ 0 且 被替代',
     '36个月内有需求，且已被替代'],
    ['5', '过剩', '过去36个月无需求',
     '库存标签 = 正常 且 过去36个月需求 = 0 且 36个月内新件 = 是 且 未被替代',
     '36个月内新件尚无销量，不判呆滞'],
    ['6', '过剩', '过去36个月有需求',
     '库存标签 = 正常 且 过去36个月需求 ＞ 0 且 未被替代',
     '36个月内有需求'],
    ['7', '正常', '正常',
     '库存标签 = 正常 且 过去12个月需求 ＞ 0 且 预期库存月数 ≤ 12 且 未被替代',
     '需求与库存匹配，未判呆滞、过剩'],
]
SPAN = {'呆滞': 2, '过剩': 4}


def build_table():
    cols = ('<colgroup><col width="50"/><col width="70"/><col width="190"/>'
            '<col width="360"/><col width="250"/></colgroup>')
    th = ''.join('<th vertical-align="top"><p><b>%s</b></p></th>' % esc(x) for x in
                 ['序号', '库存标签', '标签说明（字段取值）', '判断逻辑（达到该取值的条件）', '说明'])
    trs = []
    seen = set()
    for seq, g, val, cond, note in ROWS:
        if g in SPAN and g not in seen:
            seen.add(g)
            trs.append('<tr>'
                       '<td vertical-align="top"><p>%s</p></td>' % esc(seq) +
                       '<td rowspan="%d" vertical-align="middle"><p>%s</p></td>' % (SPAN[g], esc(g)) +
                       '<td vertical-align="top"><p>%s</p></td>' % esc(val) +
                       '<td vertical-align="top"><p>%s</p></td>' % esc(cond) +
                       '<td vertical-align="top"><p>%s</p></td>' % esc(note) +
                       '</tr>')
        elif g in SPAN:
            trs.append('<tr>'
                       '<td vertical-align="top"><p>%s</p></td>' % esc(seq) +
                       '<td vertical-align="top"><p>%s</p></td>' % esc(val) +
                       '<td vertical-align="top"><p>%s</p></td>' % esc(cond) +
                       '<td vertical-align="top"><p>%s</p></td>' % esc(note) +
                       '</tr>')
        else:
            trs.append('<tr>'
                       '<td vertical-align="top"><p>%s</p></td>' % esc(seq) +
                       '<td vertical-align="top"><p>%s</p></td>' % esc(g) +
                       '<td vertical-align="top"><p>%s</p></td>' % esc(val) +
                       '<td vertical-align="top"><p>%s</p></td>' % esc(cond) +
                       '<td vertical-align="top"><p>%s</p></td>' % esc(note) +
                       '</tr>')
    return ('<table>%s<thead><tr>%s</tr></thead><tbody>%s</tbody></table>'
            % (cols, th, ''.join(trs)))


doc = fetch()
c = doc['content']
print('REV', doc.get('revision_id'))
m = re.search(r'<h4 id="([^"]+)"[^>]*seq-marker="3\.3\.2\.4"', c)
assert m
H = m.group(1)
i = c.find('seq-marker="3.3.2.4"'); j = c.find('seq-marker="3.3.2.5"')
seg = c[i:j]
mt = re.search(r'<table id="([^"]+)"', seg)
TID = mt.group(1)
print('h4', H, 'old table', TID)

# 1) h4 后插入 7 行新表（表外不放任何文字）
op('block_insert_after', build_table(), H)

# 2) 删除旧引导段与旧表
doc = fetch(); c = doc['content']
for bid in ['doxcngOqE7xvWlZAL2bLFPNB3Db', TID]:
    if ('id="%s"' % bid) in c:
        op('block_delete', '', bid)

# 3) 4.2 标签说明枚举同步（7 行表取值集合）
doc = fetch(); c = doc['content']
m = re.search(r'<p id="([^"]+)"[^>]*>([^<]*全部 / 正常 / 过去36个月无需求[^<]*)</p>', c)
assert m, '4.2 enum p not found'
ENUM_ID = m.group(1)
ENUM_NEW = ('全部 / 正常 / 过去36个月无需求 / 过去36个月有需求 / '
            '被替代（含所有以「被替代,」开头的取值） / '
            '被替代,过去36个月无需求 / 被替代,过去36个月有需求')
op('block_replace', '<p>%s</p>' % esc(ENUM_NEW), ENUM_ID)

# 4) 校验
doc = fetch(); c = doc['content']
i = c.find('seq-marker="3.3.2.4"'); j = c.find('seq-marker="3.3.2.5"')
seg = c[i:j]
te = seg.find('</table>') + len('</table>')
print('AFTER REV', doc.get('revision_id'))
print('after table tail:', repr(seg[te:te+80]))
print('before table:', repr(seg[seg.find('</h4>') + 5:seg.find('<table')]))
trs = re.findall(r'<tr[^>]*>(.*?)</tr>', seg, re.S)
print('trs', len(trs))


def txt(x):
    return re.sub(r'<[^>]+>', '', x).strip()


vals = []
for tr in trs[1:]:
    tds = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
    print('  ', [txt(t) for t in tds])
    vals.append(txt(tds[2]) if len(tds) == 5 else txt(tds[1]))
print('values:', vals)
assert len(trs) == 8 and len(vals) == 7
for kw in ['过去12个月无需求', '库存深度超过12个月', '被替代,正常']:
    print('  old-value counts in 3.3.2.4:', kw, seg.count(kw))
m2 = re.search(r'全部 / 正常 / 过去36个月无需求[^<]*', c)
print('4.2 enum now:', m2.group(0))
io.open('_m_now7.xml', 'w', encoding='utf-8').write(c)
print('DONE')
