# -*- coding: utf-8 -*-
"""本轮终检：-1 口径、7 行标签、3.4 56 字段/链接、内嵌表、设计稿、评论。"""
import io, re, json, subprocess

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
TOKEN = 'AQxos6Hd9hQhYvtJfuscuorSnyc'
WD = r'D:/数策/捷豹路虎项目/PRD迭代3/report'


def cli(a, stdin=None):
    r = subprocess.run([NODE, RUNJS] + a, input=stdin, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=WD)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:400]}


def txt(x):
    return re.sub(r'<[^>]+>', '', x).strip()


doc = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'])['data']['document']
c = doc['content']
io.open('_m_final3.xml', 'w', encoding='utf-8').write(c)
print('REV', doc.get('revision_id'))

# 1) -1 口径
print('== -1 口径 ==')
print('3.3.1.1 记 -1 次数', c[c.find('seq-marker="3.3.1.1"'):c.find('seq-marker="3.3.1.2"')].count('记 -1'))
print('全文 999/29970', c.count('999'), c.count('29970'))
assert c.count('29970') == 0
seg3312 = c[c.find('seq-marker="3.3.1.2"'):c.find('seq-marker="3.3.2"')]
print('3.3.1.2 说明含 -1', '均记 -1' in seg3312)

# 2) 3.3.2.4
print('== 3.3.2.4 ==')
seg = c[c.find('seq-marker="3.3.2.4"'):c.find('seq-marker="3.3.3"')]
tabs = re.findall(r'<table\b.*?</table>', seg, re.S)
assert len(tabs) == 3, len(tabs)
main, cases, rc = tabs
trs = re.findall(r'<tr[^>]*>(.*?)</tr>', main, re.S)
print('主表 tr', len(trs), 'links', main.count('<a href='))
assert len(trs) == 8 and main.count('<a href=') == 2
vals = []
for tr in trs[1:]:
    tds = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
    # 物理列：有 rowspan 时首行 4 格，后续行 3 格；正常行 4 格
    if len(tds) == 4 and txt(tds[0]).isdigit():
        vals.append(txt(tds[2]))
    else:
        vals.append(txt(tds[1]))
print('主表取值', vals)
EXPECT = ['过去36个月无需求', '被替代,过去36个月无需求', '需求下降', '最小采购量限制',
          '被替代,过去36个月有需求', '过去36个月有需求', '正常']
assert vals == EXPECT, vals
print('案例表 tr', len(re.findall(r'<tr', cases)), '原因代码表 tr', len(re.findall(r'<tr', rc)))
assert len(re.findall(r'<tr', cases)) == 4 and len(re.findall(r'<tr', rc)) == 9

# 3) 4.2 枚举
m = re.search(r'全部 / 过去36个月无需求[^<]*', c)
print('4.2 枚举', m.group(0) if m else None)
assert m and all(x in m.group(0) for x in EXPECT)
for old in ['过去12个月无需求', '库存深度超过12个月', '被替代,正常']:
    print('  旧标签残留', old, c.count(old))
    assert c.count(old) == 0

# 4) 3.4
i = c.find('seq-marker="3.4"'); j = c.find('seq-marker="3.5"')
s34 = c[i:j]
m34 = re.search(r'<table\b.*?</table>', s34, re.S).group(0)
rows34 = []
for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', m34, re.S):
    tds = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
    if tds:
        rows34.append([txt(t) for t in tds])
print('3.4 行数', len(rows34), '序号1..56', [r[0] for r in rows34] == [str(k) for k in range(1, 57)], 'links', m34.count('<a href='))
assert len(rows34) == 56 and [r[0] for r in rows34] == [str(k) for k in range(1, 57)]
assert m34.count('<a href=') == 42
fields34 = [r[1] for r in rows34]

# 5) 内嵌表
d = cli(['sheets', '+cells-get', '--spreadsheet-token', TOKEN, '--sheet-id', 'XSOyHe',
         '--range', 'A1:BD9', '--include', 'value', '--max-chars', '0', '--as', 'user'])
rr = [[str(x.get('value') or '') for x in row] for row in d['data']['ranges'][0]['cells']]
print('XSOyHe 表头==3.4', rr[1] == fields34, '行数', len(rr) - 2)
assert rr[1] == fields34
print('XSOyHe -1 行', [r[3] for r in rr[2:] if r[20] == '-1'])
print('XSOyHe 标签说明', [r[41] for r in rr[2:]])
d = cli(['sheets', '+formula-verify', '--spreadsheet-token', TOKEN, '--sheet-id', 'XSOyHe',
         '--range', 'A1:BD9', '--as', 'user'])
print('XSOyHe formula errors', d.get('data', {}).get('total_errors'))
d = cli(['sheets', '+formula-verify', '--spreadsheet-token', TOKEN, '--sheet-id', 'W1Qf4l',
         '--range', 'A1:N6', '--as', 'user'])
print('W1Qf4l formula errors', d.get('data', {}).get('total_errors'))

# 6) 设计稿
h = io.open(r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html', encoding='utf-8-sig').read()
m = re.search(r'const saColumns = (\[.*?\]);', h, re.S)
titles = re.findall(r'"title": "([^"]+)"', m.group(1))
print('设计稿列数', len(titles), '顺序==3.4', titles == fields34)
assert titles == fields34
print('设计稿 29970', h.count('29970'), '旧标签', [h.count(x) for x in ['过去12个月无需求', '库存深度超过12个月', '被替代,正常']])
assert h.count('29970') == 0
for x in EXPECT:
    assert ("{value:'%s'" % x) in h, x
print('4.1 配图', re.search(r'<img[^>]*name="([^"]+)"', c[c.find('seq-marker="4.1"'):c.find('seq-marker="4.2"')]).group(1))

# 7) 评论
r = cli(['drive', '+list-comments', '--token', DOC, '--type', 'wiki', '--as', 'user'])
print('COMMENTS', r.get('data', {}).get('count'))
assert r.get('data', {}).get('count') == 12
print('ALL CHECKS PASSED')
