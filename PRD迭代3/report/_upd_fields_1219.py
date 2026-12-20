# -*- coding: utf-8 -*-
"""PRD 字段与筛选项调整（2026-12-20）：
1) 3.4 计算输出表：配件名称/预测数量（下个自然月）→（未来4周），取值改分仓预测前4周合计，示例值 0→52；
2) 3.4 计算输出表：配件名称取值逻辑 配件主数据.配件中文名称 → 配件名称（en）→ 配件名称（保持字段名），说明明确取中文名；
3) 3.5 实例表 XSOyHe：表头改名 + 第19列值改 0→52；
4) 4.2 查询表：配件号说明去掉“或最新替代件号”；新增 最新替代件号 / 是否呆滞 / 是否部分呆滞 3 行。
"""
import json, subprocess, sys, re, html, string

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Ipehd5LAUo6s6Rx8q0wceDIDn2c'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
TOKEN = 'AQxos6Hd9hQhYvtJfuscuorSnyc'; SHEET = 'XSOyHe'
WIKI = 'https://rv5ng7gbiu.feishu.cn/wiki/KhRtweL2viSQu3kvHzRcdnL8n1b'

def cli(a, stdin=None):
    r = subprocess.run([NODE, RUNJS] + a, input=stdin, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:500], 'err': r.stderr[:300]}

def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), str(d)[:500]
    return d['data']['document']['content']

def update(cmd, content=None, **kw):
    a = ['docs', '+update', '--doc', DOC, '--command', cmd, '--doc-format', 'xml', '--as', 'user']
    if content is not None:
        a += ['--content', content]
    for k, v in kw.items():
        a += ['--' + k.replace('_', '-'), v]
    d = cli(a)
    ok = d.get('ok') and d.get('data', {}).get('result') in ('success', 'partial_success')
    print(' ', cmd, kw.get('block_id') or (kw.get('start_block_id','')+'..'+kw.get('end_block_id','')), '->', ok)
    if not ok:
        print('   ERR', str(d)[:500])
    return ok

def link(label, sheet=''):
    url = WIKI + ('?sheet=' + sheet if sheet else '')
    return '<a href="%s"><span text-color="rgb(100,37,208)">%s</span></a>' % (url, label)

def cn(i):
    s = ''
    while i >= 0:
        s = string.ascii_uppercase[i % 26] + s
        i = i // 26 - 1
    return s

c = fetch()
print('initial len', len(c))

# ---------- [1] 3.4 计算输出表：改名 + 取值逻辑 + 示例值 ----------
print('[1] 3.4 fields')
i = c.find('seq-marker="3.4"'); j = c.find('seq-marker="3.5"')
seg = c[i:j]
# 预测数量（下个自然月）行：整行 block_replace
m = re.search(r'<tr><td vertical-align="top"><p id="[^"]+">19</p></td>.*?</tr>', seg, re.S)
assert m, 'row19 not found'
oldrow = m.group(0)
assert '预测数量（下个自然月）' in oldrow
# 名称单元格 id / 示例 id
nm = re.search(r'<p id="([^"]+)">预测数量（下个自然月）</p>', oldrow)
lom = re.search(r'<p id="([^"]+)"[^>]*>(<a href.*?</p>)', oldrow, re.S)
exm = re.search(r'<td vertical-align="top"><p id="([^"]+)">0</p></td></tr>$', oldrow)
assert nm and exm
name_id, ex_id = nm.group(1), exm.group(1)
# 名称
assert update('block_replace', '<p>预测数量（未来4周）</p>', block_id=name_id)
# 取值逻辑（紫色链接指向配件仓库级结果）
logic = ('<p>' + link('常规预测-配件仓库级结果', 'U4c8ZW') +
         '.第1~4周预测结果之和（有人工调整结果时优先取调整值），按配件 + 仓库匹配；无数据记 0</p>')
# 找取值逻辑 p id
lm = re.search(r'<p id="([^"]+)"[^>]*><a href.*?无数据记 0</p>', oldrow, re.S)
assert lm, 'logic p not found'
assert update('block_replace', logic, block_id=lm.group(1))
# 示例值 0 -> 52
assert update('block_replace', '<p>52</p>', block_id=ex_id)

c = fetch()
# 配件名称取值逻辑：配件主数据.配件中文名称 -> 配件主数据.配件名称（去 en 强调中文名）
print('[1b] 配件名称 logic')
i = c.find('seq-marker="3.4"'); j = c.find('seq-marker="3.5"')
pm = re.search(r'<p id="([^"]+)"[^>]*>(<a href="[^"]*sheet=3qakMe".*?</a>)\.配件中文名称</p>', c[i:j], re.S)
assert pm, 'part name logic not found'
assert update('block_replace', '<p>' + pm.group(2) + '.配件名称（中文）</p>', block_id=pm.group(1))

# ---------- [2] 3.5 实例表 XSOyHe ----------
print('[2] instance sheet XSOyHe')
d = cli(['sheets', '+cells-get', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'A1:BM6', '--include', 'value,formula', '--max-chars', '0', '--as', 'user'])
assert d.get('ok'), str(d)[:400]
cells = d['data']['ranges'][0]['cells']
assert len(cells) == 6 and len(cells[1]) == 65
# 表头：D(3) 配件名称（en）-> 配件名称；S(18) 预测数量（下个自然月）-> 预测数量（未来4周）
assert cells[1][3].get('value') == '配件名称（en）', cells[1][3]
assert cells[1][18].get('value') == '预测数量（下个自然月）', cells[1][18]
# 第19列 0 -> 52（未来第1~4周预测 12+14+10+16=52）
for ri in range(2, 6):
    assert str(cells[ri][18].get('value')) == '0', (ri, cells[ri][18])
# 写表头两格 + 4 行示例值
def setv(rng, val):
    return cli(['sheets', '+cells-set', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
                '--range', rng, '--cells', '-', '--as', 'user'],
               stdin=json.dumps([[{'value': val}]], ensure_ascii=False))
for rng, val in [('D2', '配件名称'), ('S2', '预测数量（未来4周）')]:
    r = setv(rng, val); print('  set', rng, '->', r.get('ok'))
    assert r.get('ok'), str(r)[:300]
payload = [[{'value': 52}] for _ in range(4)]
r = cli(['sheets', '+cells-set', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'S3:S6', '--cells', '-', '--as', 'user'], stdin=json.dumps(payload, ensure_ascii=False))
print('  set S3:S6 ->', r.get('ok')); assert r.get('ok'), str(r)[:300]
for sh, rng in [(SHEET, 'A1:BM6'), ('OZFxzG', 'A1:J28')]:
    v = cli(['sheets', '+formula-verify', '--spreadsheet-token', TOKEN, '--sheet-id', sh, '--range', rng, '--as', 'user'])
    print('  verify', sh, 'errors=', v.get('data', {}).get('total_errors'))

# ---------- [3] 4.2 查询表：配件号说明 + 新增 3 行 ----------
print('[3] 4.2 query table')
c = fetch()
i = c.find('seq-marker="4.2"')
tm = re.search(r'<table id="([^"]+)".*?</table>', c[i:], re.S)
assert tm
oldtable = tm.group(0); tid = tm.group(1)
# 配件号说明去掉“或最新替代件号”
pm2 = re.search(r'<p id="([^"]+)"[^>]*>支持换行、中英文逗号、中英文分号、Tab 分隔；按配件号或最新替代件号精确匹配；录入后显示已录入数量</p>', oldtable)
assert pm2
assert update('block_replace',
              '<p>支持换行、中英文逗号、中英文分号、Tab 分隔；按配件号精确匹配；录入后显示已录入数量</p>',
              block_id=pm2.group(1))

# 重建 4.2 表：在配件号行后插入“最新替代件号”，在库存标签行后插入“是否呆滞”“是否部分呆滞”
c = fetch()
i = c.find('seq-marker="4.2"')
tm = re.search(r'<table id="([^"]+)".*?</table>', c[i:], re.S)
oldtable = tm.group(0); tid = tm.group(1)
head = re.match(r'(<table[^>]*>.*?<thead>.*?</thead>)', oldtable, re.S).group(1)
trs = re.findall(r'<tr[^>]*>.*?</tr>', oldtable, re.S)
body = trs[1:]  # 跳过 thead
def mkrow(label, typ, desc):
    return '<tr><td vertical-align="top"><p>%s</p></td><td vertical-align="top"><p>%s</p></td><td vertical-align="top"><p>%s</p></td></tr>' % (label, typ, desc)
newbody = []
for tr in body:
    txt = html.unescape(re.sub('<[^>]+>', '', tr))
    newbody.append(tr)
    if txt.startswith('配件号'):
        newbody.append(mkrow('最新替代件号', '批量录入（多行文本框）',
                             '支持换行、中英文逗号、中英文分号、Tab 分隔；按最新替代件号精确匹配；录入后显示已录入数量'))
    if txt.startswith('库存标签'):
        newbody.append(mkrow('是否呆滞', '下拉，单选，可清空', '全部 / 是 / 否'))
        newbody.append(mkrow('是否部分呆滞', '下拉，单选，可清空', '全部 / 是 / 否'))
assert sum('最新替代件号' in html.unescape(re.sub('<[^>]+>','', t)) for t in newbody) == 1
newtable = head + '<tbody>' + ''.join(newbody) + '</tbody></table>'
assert update('block_replace', newtable, block_id=tid)

# ---------- [4] 终检 ----------
print('[4] verify')
c = fetch()
open('_now_after.xml', 'w', encoding='utf-8').write(c)
txt = html.unescape(re.sub('<[^>]+>', '', c))
for kw, cnt in [('预测数量（未来4周）', 1), ('预测数量（下个自然月）', 0),
                ('配件名称（en）', 0), ('最新替代件号', None), ('是否呆滞', None), ('是否部分呆滞', None)]:
    print('  KW', kw, '=', txt.count(kw), '(expect', cnt, ')')
    if cnt is not None:
        assert txt.count(kw) == cnt, kw
# 章节完整性
markers = re.findall(r'seq-marker="([0-9]+(?:\.[0-9]+)*)"', c)
print('  markers', markers[:5], '...', markers[-5:], 'total', len(markers))
# 4.2 表行数
i = c.find('seq-marker="4.2"')
tm = re.search(r'<table id="([^"]+)".*?</table>', c[i:], re.S)
print('  4.2 rows', len(re.findall(r'<tr', tm.group(0))))
print('DONE')
