# -*- coding: utf-8 -*-
"""3.4 计算输出表：序号对齐 1~56；补 16/17/18 与 27/28 的原始表链接；同步 59->56 文案。"""
import io, re, json, subprocess, string
from html import escape

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
BASE = 'https://rv5ng7gbiu.feishu.cn/wiki/KhRtweL2viSQu3kvHzRcdnL8n1b?sheet='
SHEET_METRIC = 'b5B2g9'   # 指标宽表
SHEET_SALES = '2gVfdJ'    # 替代后历史销量表


def cli(args):
    r = subprocess.run([NODE, RUNJS] + args, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=r'D:/数策/捷豹路虎项目/PRD迭代3/report')
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:400]}


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids',
             '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), d
    return d['data']['document']


def link(name, sid):
    return '<a href="%s%s"><span text-color="rgb(100,37,208)">%s</span></a>' % (
        BASE, sid, escape(name))


def get_34(doc):
    c = doc['content']
    i = c.find('seq-marker="3.4"')
    j = c.find('seq-marker="3.5"')
    m = re.search(r'<table id="([^"]+)"', c[i:j])
    assert m, '3.4 table not found'
    tid = m.group(1)
    ts = i + m.start()
    te = c.find('</table>', ts) + len('</table>')
    return tid, c[ts:te]


def parse(frag):
    rows = []
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', frag, re.S):
        tds = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
        if not tds:
            continue
        cells = []
        for td in tds:
            mp = re.search(r'<p[^>]*>(.*?)</p>', td, re.S)
            inner = mp.group(1) if mp else td
            cells.append(inner.strip())
        rows.append((cells + [''] * 4)[:4])
    return rows


def plain(h):
    return re.sub(r'<[^>]+>', '', h).strip()


def build(rows):
    cols = ('<colgroup><col width="50"/><col width="175"/>'
            '<col width="400"/><col width="109"/></colgroup>')
    th = ('<thead><tr>'
          '<th vertical-align="top"><p><b>序号</b></p></th>'
          '<th vertical-align="top"><p><b>字段名</b></p></th>'
          '<th vertical-align="top"><p><b>取值逻辑</b></p></th>'
          '<th vertical-align="top"><p><b>示例值</b></p></th>'
          '</tr></thead>')
    trs = []
    for seq, name, logic, sample in rows:
        trs.append('<tr>'
                   '<td vertical-align="top"><p>%s</p></td>' % escape(str(seq))
                   + '<td vertical-align="top"><p>%s</p></td>' % escape(name)
                   + '<td vertical-align="top"><p>%s</p></td>' % logic
                   + '<td vertical-align="top"><p>%s</p></td>' % escape(plain(sample))
                   + '</tr>')
    return '<table>%s%s<tbody>%s</tbody></table>' % (cols, th, ''.join(trs))


doc = fetch()
rev0 = doc.get('revision_id')
tid, frag = get_34(doc)
rows = parse(frag)
print('REV', rev0, 'TID', tid, 'ROWS', len(rows))
assert len(rows) == 56, len(rows)

names = [plain(r[1]) for r in rows]
print('names ok', names[0], names[-1])

# ---- 1) 补链：保留用户当前措辞，仅前置原始表名链接 ----
fixed = []
n_link = 0
for seq, name, logic, sample in rows:
    n = plain(name)
    new_logic = logic
    if n in ('过去3个月月均销量', '过去6个月月均销量', '过去12个月月均销量') and '<a href' not in logic:
        # 「过去 N 月销量（N＝3）」-> 指标宽表「过去 N 月销量（N＝3）」
        assert logic.startswith('「过去 N 月销量'), logic
        new_logic = link('指标宽表', SHEET_METRIC) + logic
        n_link += 1
    elif n in ('过去12个月需求', '过去36个月需求') and '<a href' not in logic:
        assert logic.startswith('汇总近'), logic
        new_logic = link('替代后历史销量表', SHEET_SALES) + ' ' + logic
        n_link += 1
    fixed.append((seq, name, new_logic, sample))
print('added links', n_link)
assert n_link == 5

# ---- 2) 序号重排 1..56 ----
out = []
for k, (seq, name, logic, sample) in enumerate(fixed, start=1):
    out.append((str(k), name, logic, sample))

old_seq = [plain(r[0]) for r in rows]
print('old seq:', ','.join(old_seq))
print('old rows with empty seq at positions:', [i + 1 for i, s in enumerate(old_seq) if not s])

new_tbl = build(out)
rmpath = '_m_34_refmap.json'
io.open(rmpath, 'w', encoding='utf-8').write(
    json.dumps(doc.get('reference_map', {}), ensure_ascii=False))

r = cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after',
         '--doc-format', 'xml', '--content', new_tbl, '--block-id', tid,
         '--reference-map', '@' + rmpath, '--as', 'user'])
print('INSERT', json.dumps(r, ensure_ascii=False)[:260])
assert r.get('ok'), r

doc = fetch()
tabs = re.findall(r'<table id="([^"]+)"',
                  doc['content'][doc['content'].find('seq-marker="3.4"'):doc['content'].find('seq-marker="3.5"')])
print('tabs after insert', tabs)
assert len(tabs) == 2 and tid in tabs

r = cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
         '--doc-format', 'xml', '--content', '', '--block-id', tid, '--as', 'user'])
print('DELETE', json.dumps(r, ensure_ascii=False)[:260])
assert r.get('ok'), r

# ---- 3) 文案：3.4 标题 59 -> 56；3.5 「65 列」->「56 列」 ----
doc = fetch()
c = doc['content']
h24 = re.search(r'<h2 id="([^"]+)"[^>]*seq-marker="3\.4"[^>]*>(.*?)</h2>', c)
print('h2 3.4', h24.group(1), plain(h24.group(2)))
if '59' in plain(h24.group(2)):
    r = cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace',
             '--doc-format', 'xml', '--content', '<h2>计算输出（56 个）</h2>',
             '--block-id', h24.group(1), '--as', 'user'])
    print('h2 3.4 ->', json.dumps(r, ensure_ascii=False)[:200])
    assert r.get('ok'), r

doc = fetch()
c = doc['content']
p35 = re.search(r'<p id="([^"]+)">下表为报表最终字段实例（(\d+) 列）</p>', c)
print('p 3.5', p35.group(1) if p35 else None, p35.group(2) if p35 else None)
if p35 and p35.group(2) != '56':
    r = cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace',
             '--doc-format', 'xml', '--content', '<p>下表为报表最终字段实例（56 列）</p>',
             '--block-id', p35.group(1), '--as', 'user'])
    print('p 3.5 ->', json.dumps(r, ensure_ascii=False)[:200])
    assert r.get('ok'), r

# ---- 校验 ----
doc = fetch()
c = doc['content']
tid2, frag2 = get_34(doc)
rows2 = parse(frag2)
seqs = [plain(r[0]) for r in rows2]
print('REV', doc.get('revision_id'), 'ROWS', len(rows2))
assert seqs == [str(i) for i in range(1, 57)], seqs
assert frag2.count('<a href=') == 42, frag2.count('<a href=')
print('links', frag2.count('<a href='))
print('59 count doc:', c.count('59'), '65 count doc:', c.count('65'))
print('COMMENTS', list(doc.get('reference_map', {}).get('comments', {}).keys()))
io.open('_m_34_after.xml', 'w', encoding='utf-8').write(c)
print('DONE')
