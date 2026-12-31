# -*- coding: utf-8 -*-
"""3.4 计算输出表：用户重新编辑后 16/17/18 与 27/28 的原始表链接再次丢失 → 补回 5 条链接（整表重建）。"""
import io, re, json, subprocess
from html import escape

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
BASE = 'https://rv5ng7gbiu.feishu.cn/wiki/KhRtweL2viSQu3kvHzRcdnL8n1b?sheet='
SHEET_METRIC = 'b5B2g9'
SHEET_SALES = '2gVfdJ'
WD = r'D:/数策/捷豹路虎项目/PRD迭代3/report'


def cli(args):
    r = subprocess.run([NODE, RUNJS] + args, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=WD)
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
tid, frag = get_34(doc)
rows = parse(frag)
print('REV', doc.get('revision_id'), 'TID', tid, 'ROWS', len(rows), 'links', frag.count('<a href='))
assert len(rows) == 56, len(rows)

fixed = []
n = 0
for seq, name, logic, sample in rows:
    nm = plain(name)
    nl = logic
    if nm in ('过去3个月月均销量', '过去6个月月均销量', '过去12个月月均销量') and '<a href' not in logic:
        assert logic.startswith('「过去 N 月销量'), logic
        nl = link('指标宽表', SHEET_METRIC) + logic
        n += 1
    elif nm in ('过去12个月需求', '过去36个月需求') and '<a href' not in logic:
        assert logic.startswith('汇总近'), logic
        nl = link('替代后历史销量表', SHEET_SALES) + ' ' + logic
        n += 1
    fixed.append((seq, name, nl, sample))
print('added links', n)
assert n == 5, n

out = [(str(k), name, logic, sample) for k, (seq, name, logic, sample) in enumerate(fixed, start=1)]
new_tbl = build(out)

r = cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after',
         '--doc-format', 'xml', '--content', new_tbl, '--block-id', tid, '--as', 'user'])
print('INSERT', r.get('ok'), json.dumps(r, ensure_ascii=False)[:200])
assert r.get('ok') and (r.get('data') or {}).get('result') in ('success', 'partial_success')

doc = fetch()
c = doc['content']
seg = c[c.find('seq-marker="3.4"'):c.find('seq-marker="3.5"')]
tabs = re.findall(r'<table id="([^"]+)"', seg)
print('tabs after insert', tabs)
assert len(tabs) == 2

r = cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
         '--doc-format', 'xml', '--content', '', '--block-id', tid, '--as', 'user'])
print('DELETE', r.get('ok'), json.dumps(r, ensure_ascii=False)[:200])
assert r.get('ok')

doc = fetch()
c = doc['content']
tid2, frag2 = get_34(doc)
rows2 = parse(frag2)
seqs = [plain(x[0]) for x in rows2]
print('AFTER REV', doc.get('revision_id'), 'ROWS', len(rows2), 'links', frag2.count('<a href='))
assert seqs == [str(i) for i in range(1, 57)], seqs
assert frag2.count('<a href=') == 42, frag2.count('<a href=')
io.open('_m_now4.xml', 'w', encoding='utf-8').write(c)
print('DONE')
