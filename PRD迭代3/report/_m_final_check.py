# -*- coding: utf-8 -*-
"""全文一致性终检：3.4 字段 56 <-> 3.5 实例表 XSOyHe <-> 设计稿 saColumns；4.2 筛选项 <-> 设计稿筛选项。"""
import io, re, json, subprocess
import xml.etree.ElementTree as ET

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
TOKEN = 'AQxos6Hd9hQhYvtJfuscuorSnyc'
BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DESIGN = r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html'


def cli(a, stdin=None):
    r = subprocess.run([NODE, RUNJS] + a, input=stdin, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:400]}


# ---- 1) 文档 ----
d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'])
doc = d['data']['document']
c = doc['content']
io.open('_m_final.xml', 'w', encoding='utf-8').write(c)
print('DOC REV', doc.get('revision_id'))

i = c.find('seq-marker="3.4"'); j = c.find('seq-marker="3.5"')
seg = c[i:j]
frag = re.search(r'<table id="[^"]+".*?</table>', seg, re.S).group(0)
tb = ET.fromstring(frag)
rows = []
for tr in tb.iter('tr'):
    tds = tr.findall('td')
    if not tds:
        continue
    rows.append([''.join(td.itertext()).strip() for td in tds])
FIELDS = [r[1] for r in rows]
SEQ = [r[0] for r in rows]
print('3.4 rows', len(rows), 'seq ok', SEQ == [str(k) for k in range(1, 57)])
assert len(FIELDS) == 56 and len(set(FIELDS)) == 56

# ---- 2) XSOyHe ----
d = cli(['sheets', '+cells-get', '--spreadsheet-token', TOKEN, '--sheet-id', 'XSOyHe',
         '--range', 'A1:BD7', '--include', 'value', '--max-chars', '0', '--as', 'user'])
rg = d['data']['ranges'][0]
cells = rg['cells']
title = cells[0][0].get('value')
hdr = [x.get('value') for x in cells[1]]
print('XSOyHe title', title, '| cols', len(hdr), '| rows', len(cells))
if hdr != FIELDS:
    for k, (a, b) in enumerate(zip(hdr, FIELDS)):
        if a != b:
            print('  DIFF', k, repr(a), '<->', repr(b))
    assert len(hdr) == len(FIELDS)
assert hdr == FIELDS, 'XSOyHe header != 3.4 fields'
print('  XSOyHe = 3.4 fields OK')

# ---- 3) 设计稿 saColumns / saRows ----
h = io.open(DESIGN, encoding='utf-8-sig').read()
m = re.search(r'const saColumns = (\[.*?\]);', h, re.S)
coljs = m.group(1)
titles = re.findall(r'"title": "([^"]+)"', coljs)
didx = re.findall(r'"dataIndex": "([^"]+)"', coljs)
print('design cols', len(titles))
assert titles == FIELDS, [(k, a, b) for k, (a, b) in enumerate(zip(titles, FIELDS)) if a != b]
print('  design saColumns = 3.4 fields & order OK')
m = re.search(r'const saRows = (\[.*?\]);', h, re.S)
srows = json.loads(m.group(1))
KEYMAP = {
    'date': '数据日期', 'org': '销售组织', 'wh': '仓库', 'code': '配件号', 'name': '配件名称', 'latest': '最新替代件号',
    'veh': '车型', 'cat1': '一级分类', 'cat2': '二级分类', 'abc': '分仓ABC分类', 'openPo': 'open_po数量',
    'avail': '可用库存数量', 'inTransit': '库间在途数量', 'bo': '缺货数量', 'expStock': '预期库存数量',
    'avg3': '过去3个月月均销量', 'avg6': '过去6个月月均销量', 'avg12': '过去12个月月均销量',
    'weightedAvg': '过去1年加权月均销量', 'latestWeighted': '最新配件的过去1年加权月均销量',
}
print('design rows', len(srows), 'keys per row', len(srows[0]))
need = didx
missing = [k for r in srows for k in need if k not in r]
print('  missing keys', set(missing))
assert not missing
print('  design rows keys OK')

# ---- 4) 4.2 筛选项 vs 设计稿筛选项 ----
i = c.find('seq-marker="4.2"'); j = c.find('seq-marker="5')
seg2 = c[i:]
ft = re.search(r'<table id="[^"]+".*?</table>', seg2, re.S).group(0)
tb2 = ET.fromstring(ft)
F = []
for tr in tb2.iter('tr'):
    tds = tr.findall('td')
    if not tds:
        continue
    F.append([''.join(td.itertext()).strip() for td in tds])
print('4.2 filters', len(F))
for k, r in enumerate(F):
    print('  %2d' % (k + 1), r[0], '|', r[1], '|', r[2][:46])

# 设计稿筛选项
seg3 = h[h.find('<div class="filter-items" style="gap:10px 16px">'):]
seg3 = seg3[:seg3.find('<div class="filter-actions">')]
labels = re.findall(r'<span class="f-label">([^<]+)</span>', seg3)
labels = [re.sub(r'\s*≥\s*$', '', x.strip()) for x in labels]
print('design filters', len(labels), labels)
assert [r[0] for r in F] == labels, ([r[0] for r in F], labels)
print('  4.2 filters == design filters OK')

# ---- 5) 文案扫描 ----
for kw in ['59 个', '65 列', '59个', '65列', '过去3个月均值', '部分呆滞']:
    print('  scan %-12s doc:%d design:%d' % (kw, c.count(kw), h.count(kw)))
print('  design 65列:', h.count('65 列'), ' 56列:', h.count('56 列'))

# ---- 6) 评论实体 ----
d = cli(['drive', '+list-comments', '--token', DOC, '--type', 'wiki', '--as', 'user'])
print('COMMENTS ok', d.get('ok'))
data = d.get('data', {})
print('  count', data.get('count'), 'items', len(data.get('items') or []))
print('DONE')
