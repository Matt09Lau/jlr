# -*- coding: utf-8 -*-
"""3.3.1 库存可用月数与天数：由预测逐周扣减改为原始蓝图 Excel 公式。
- 3.3.1 正文 4 个字段改为 库存÷过去3个月均值（IFERROR 999），天数=月数×30（999→29970）
- 3.4 字段 27~30 示例值同步：10.00 / 300.00 / 5.00 / 150.00
- 3.3.1 内嵌案例表 W1Qf4l（及副本 LCzrqi、s8Gfc6）重建为蓝图 4 行公式案例
- 3.5 实例表 XSOyHe 的 AA~AD 列改为蓝图公式，清理 Y3:Y5 残留 =N/10
"""
import json, subprocess, re, html

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Ipehd5LAUo6s6Rx8q0wceDIDn2c'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
TOKEN = 'AQxos6Hd9hQhYvtJfuscuorSnyc'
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
    return d['data']['document']


def update(cmd, content=None, **kw):
    a = ['docs', '+update', '--doc', DOC, '--command', cmd, '--doc-format', 'xml', '--as', 'user']
    if content is not None:
        a += ['--content', content]
    for k, v in kw.items():
        a += ['--' + k.replace('_', '-'), str(v)]
    d = cli(a)
    ok = d.get('ok') and d.get('data', {}).get('result') in ('success', 'partial_success')
    print('  update', cmd, kw.get('block_id', '')[:14], '->', ok, '' if ok else str(d)[:300])
    assert ok


def link(label, sheet):
    return '<a href="%s?sheet=%s"><span text-color="rgb(100,37,208)">%s</span></a>' % (
        WIKI, sheet, html.escape(label))


def esc(s):
    return html.escape(str(s), quote=False)


doc = fetch()
c = doc['content']
open('_i9_pre331.xml', 'w', encoding='utf-8').write(c)
print('PRE REV', doc.get('revision_id'), 'LEN', len(c))

print('=== [1] 3.3.1 正文 ===')
intro = (
    '本模块计算 <b>4 个字段</b>：预期库存天数、预期库存月数、可用天数、可用月数。'
    '四个字段按原始蓝图 Excel（3.6.2.2.5「输出示例」）的公式计算，以「过去3个月均值」作为月均消耗，不使用预测数据。'
    '预期库存取 ' + link('预期库存表', '6JkGeU') + '.pipeline_qty（管道库存），可用库存取 '
    + link('预期库存表', '6JkGeU') + '.available_qty；过去3个月均值取 '
    + link('指标宽表', 'b5B2g9') + ' 的过去3个月均值（「过去 N 月销量（N＝3）」÷ 3，见 3.4 字段 26）。'
    '共用公式如下，四个字段仅库存分子不同。'
)
update('block_replace', '<p>%s</p>' % intro, block_id='doxcn8iGRVHHt4Vya2riWWu7bab')

update('block_replace', '<p><b>共用计算规则</b>（原始蓝图 Excel 公式，预期库存与可用两套同构）：</p>',
       block_id='doxcnQfFttxT3nzSUSatauwAndP')

rules = [
    '<li><b>预期库存月数</b>：预期库存月数 ＝ IFERROR(预期库存数量 ÷ 过去3个月均值, 999)，结果保留 2 位小数；过去3个月均值 ＝ 0（或空）时记 999。</li>',
    '<li><b>预期库存天数</b>：预期库存天数 ＝ 预期库存月数 × 30（按未取整的月数计算），结果保留 2 位小数；预期库存月数 ＝ 999 时记 29970。</li>',
    '<li><b>可用月数</b>：可用月数 ＝ IFERROR(可用库存数量 ÷ 过去3个月均值, 999)，结果保留 2 位小数；过去3个月均值 ＝ 0（或空）时记 999。</li>',
    '<li><b>可用天数</b>：可用天数 ＝ 可用月数 × 30（按未取整的月数计算），结果保留 2 位小数；可用月数 ＝ 999 时记 29970。</li>',
]
for bid, content in zip([
    'doxcnQV8yfY9wEdw85W7YLcbVEd',
    'doxcntiBr3OqSEMu3yKxqYHezuQ',
    'doxcnlJlNlMmupJjUudn9dk3Wze',
    'doxcnbfoWr0mxTkDR4ekj6LoVxh',
], rules):
    update('block_replace', content, block_id=bid)

print('=== [2] 3.3.1.1~3.3.1.4 ===')
# 3.3.1.1 预期库存天数
update('block_replace', '<p><b>输出字段</b>：预期库存天数（保留 2 位小数；预期库存月数 ＝ 999 时记 29970）。</p>',
       block_id='doxcn63D8cA01JKWowhYIRipRwh')
update('block_replace', '<li>取 3.3.1.2 预期库存月数。</li>', block_id='doxcnNpwWdQYUxx0V4GNrEt5vte')
update('block_replace', '<li>预期库存天数 ＝ 预期库存月数 × 30，保留 2 位小数。</li>', block_id='doxcnluJLSY3YaL4s61WfiKMXkb')

# 3.3.1.2 预期库存月数
update('block_replace', '<p><b>输出字段</b>：预期库存月数（保留 2 位小数；过去3个月均值 ＝ 0 时记 999）。</p>',
       block_id='doxcnGTGTodKdHrREiZ9PbsCV2g')
update('block_replace',
       '<li>分子取 本报表.预期库存数量（' + link('预期库存表', '6JkGeU') + '.pipeline_qty）；分母取 本报表.过去3个月均值（'
       + link('指标宽表', 'b5B2g9') + '「过去 N 月销量（N＝3）」÷ 3）。</li>',
       block_id='doxcnwaWWV9wFnbjXqUGMjPh6ld')
update('block_replace', '<li>预期库存月数 ＝ IFERROR(预期库存数量 ÷ 过去3个月均值, 999)，保留 2 位小数。</li>',
       block_id='doxcnrZJA9uwBTCxFK2fcu0XHEf')

# 3.3.1.3 可用天数
update('block_replace', '<p><b>输出字段</b>：可用天数（保留 2 位小数；可用月数 ＝ 999 时记 29970）。</p>',
       block_id='doxcniaBmTcBdvwuZJHS9ynEUIb')
update('block_replace', '<li>取 3.3.1.4 可用月数。</li>', block_id='doxcndhvhZtLm5nzQ1lGaPfEw9d')
update('block_replace', '<li>可用天数 ＝ 可用月数 × 30，保留 2 位小数。</li>', block_id='doxcnELACdIzNhdNg0mcVHL8PYf')

# 3.3.1.4 可用月数
update('block_replace', '<p><b>输出字段</b>：可用月数（保留 2 位小数；过去3个月均值 ＝ 0 时记 999）。</p>',
       block_id='doxcnb3Kb5aKJOAsqgoNLwiwRLf')
update('block_replace',
       '<li>分子取 本报表.可用库存数量（' + link('预期库存表', '6JkGeU') + '.available_qty）；分母取 本报表.过去3个月均值（'
       + link('指标宽表', 'b5B2g9') + '「过去 N 月销量（N＝3）」÷ 3）。</li>',
       block_id='doxcn7jlfqApxglsw1CXXu7c33e')
update('block_replace', '<li>可用月数 ＝ IFERROR(可用库存数量 ÷ 过去3个月均值, 999)，保留 2 位小数。</li>',
       block_id='doxcnpCrqLEAuJnJBLF5lKtC20e')

# 计算实例说明与结论
ex_intro = (
    '<b>计算实例</b>（原始蓝图 3.6.2.2.5「输出示例」4 个配件：LR062541～LR062544；预期库存数量取 '
    + link('预期库存表', '6JkGeU') + '.pipeline_qty，可用库存取 ' + link('预期库存表', '6JkGeU')
    + '.available_qty，过去3个月均值取 ' + link('指标宽表', 'b5B2g9')
    + '）：下表逐行演示 4 个字段的 Excel 公式与结果（含过去3个月均值为 0 时记 999 的兜底）；黄底为输入、蓝底为公式。'
)
ex_sum = (
    '由表可得：LR062541 预期库存月数 ＝ 100 ÷ 10 ＝ 10.00，预期库存天数 ＝ 10 × 30 ＝ 300.00；'
    '可用月数 ＝ 50 ÷ 10 ＝ 5.00，可用天数 ＝ 5 × 30 ＝ 150.00。'
    'LR062542 过去3个月均值 16.5：预期库存 165 ÷ 16.5 ＝ 10.00 个月、300.00 天；可用库存 100 ÷ 16.5 ＝ 6.06 个月、181.82 天。'
    'LR062544 过去3个月均值 ＝ 0：预期库存月数、可用月数均记 999，天数 ＝ 999 × 30 ＝ 29970。4 个字段结果均保留 2 位小数。'
)
update('block_replace', '<p>%s</p>' % ex_intro, block_id='doxcnpp0LXIbY4YmhUOZJrtVkUd')
update('block_replace', '<p>%s</p>' % ex_sum, block_id='doxcnS0hwEQUMZTN4FiLLjAs1Bg')

print('=== [3] 3.3.2 字段名对齐 + 3.4 示例值 ===')
# 3.3.2 引用字段名对齐为 预期库存月数
m = re.search(r'<p id="doxcnHewckurJVzUzSwmIaxJ9Mb"[^>]*>(.*?)</p>', c, re.S)
assert m
old_txt = m.group(1).replace('预期库存可用月数', '预期库存月数')
update('block_replace', '<p>%s</p>' % old_txt, block_id='doxcnHewckurJVzUzSwmIaxJ9Mb')
update('block_replace', '<p>本报表.过去12个月需求 &gt; 0 且 本报表.预期库存月数 &gt; 36</p>',
       block_id='doxcnDZESW7bikUekufKKvcGIDh')

for bid, val in [
    ('doxcn2z3lDN2xMwf12mOSEVhIRf', '10.00'),
    ('doxcn89JMZB8T7yQcvKPdW0SJ9c', '300.00'),
    ('doxcnbNNLcuZRRQJzEBiNP0vXbg', '5.00'),
    ('doxcncZRjVI5qoqwyYDYZ6R1IUb', '150.00'),
]:
    update('block_replace', '<p>%s</p>' % val, block_id=bid)

print('=== [4] 3.5 实例表 XSOyHe 月数天数改蓝图公式 ===')
# 清掉 Y3:Y5 残留 =N/10（调整原因应为空）
d = cli(['sheets', '+cells-clear', '--spreadsheet-token', TOKEN, '--sheet-id', 'XSOyHe',
         '--range', 'Y3:Y5', '--as', 'user'])
print('  clear Y3:Y5 ->', d.get('ok'), str(d)[:200] if not d.get('ok') else '')

rows = []
for r in range(3, 7):
    rows.append([
        {'formula': '=IFERROR(O%d/Z%d,999)' % (r, r)},
        {'formula': '=AA%d*30' % r},
        {'formula': '=IFERROR(L%d/Z%d,999)' % (r, r)},
        {'formula': '=AC%d*30' % r},
    ])
d = cli(['sheets', '+cells-set', '--spreadsheet-token', TOKEN, '--sheet-id', 'XSOyHe',
         '--range', 'AA3:AD6', '--cells', '-', '--as', 'user'], stdin=json.dumps(rows, ensure_ascii=False))
print('  set AA3:AD6 ->', d.get('ok'), str(d)[:300] if not d.get('ok') else '')
assert d.get('ok')
d = cli(['sheets', '+styles-put', '--spreadsheet-token', TOKEN, '--styles', '-', '--as', 'user'],
        stdin=json.dumps({'styles': [{'name': 'XSOyHe', 'cell_styles': [
            {'range': 'AA3:AD6', 'number_format': '0.00', 'background_color': '#D9E2F3', 'font_size': 10, 'vertical_alignment': 'middle'}
        ]}]}, ensure_ascii=False))
print('  styles AA3:AD6 ->', d.get('ok'), str(d)[:200] if not d.get('ok') else '')

v = cli(['sheets', '+formula-verify', '--spreadsheet-token', TOKEN, '--sheet-id', 'XSOyHe',
         '--range', 'A1:BM6', '--as', 'user'])
print('  verify XSOyHe ->', v.get('ok'), (v.get('data') or {}).get('status'), 'errors=', (v.get('data') or {}).get('total_errors'))
assert v.get('ok') and (v.get('data') or {}).get('total_errors') == 0

d = cli(['sheets', '+cells-get', '--spreadsheet-token', TOKEN, '--sheet-id', 'XSOyHe',
         '--range', 'Y3:AH6', '--include', 'value,formula', '--max-chars', '0', '--as', 'user'])
rng = d['data']['ranges'][0]
cols = ['Y', 'Z', 'AA', 'AB', 'AC', 'AD', 'AE', 'AF', 'AG', 'AH']
for i, row in enumerate(rng['cells']):
    print('  row', i + 3, {cols[j]: (row[j].get('formula') or row[j].get('value')) for j in range(len(cols))})

print('=== [5] 3.3.1 内嵌案例表重写 W1Qf4l / LCzrqi / s8Gfc6 ===')
hdr = ['配件号', '预期库存数量', '可用库存数量', '过去3个月均值', '预期库存月数', '预期库存天数', '可用月数', '可用天数', '说明']
data = [
    ['LR062541', 100, 50, 10, '=IFERROR(B3/D3,999)', '=E3*30', '=IFERROR(C3/D3,999)', '=G3*30', '过去3个月均值>0'],
    ['LR062542', 165, 100, 16.5, '=IFERROR(B4/D4,999)', '=E4*30', '=IFERROR(C4/D4,999)', '=G4*30', '过去3个月均值>0'],
    ['LR062543', 40, 20, 4, '=IFERROR(B5/D5,999)', '=E5*30', '=IFERROR(C5/D5,999)', '=G5*30', '过去3个月均值>0'],
    ['LR062544', 10, 10, 0, '=IFERROR(B6/D6,999)', '=E6*30', '=IFERROR(C6/D6,999)', '=G6*30', '均值为0→月数999、天数29970'],
]
grid = [
    [{'value': '【库存可用月数与天数 · 原始蓝图 Excel 公式案例】黄底=输入，蓝底=公式'}] + [{} for _ in range(8)],
    [{'value': h} for h in hdr],
]
for row in data:
    cells = []
    for v in row:
        if isinstance(v, str) and v.startswith('='):
            cells.append({'formula': v})
        else:
            cells.append({'value': v})
    grid.append(cells)
grid.append([{} for _ in range(9)])
grid.append([{'value': '说明：预期库存月数＝IFERROR(预期库存数量÷过去3个月均值,999)；预期库存天数＝预期库存月数×30；可用月数＝IFERROR(可用库存数量÷过去3个月均值,999)；可用天数＝可用月数×30。结果均保留 2 位小数；过去3个月均值＝0 时月数记 999，天数按 999×30 记 29970。'}] + [{} for _ in range(8)])

for sid in ['W1Qf4l', 'LCzrqi', 's8Gfc6']:
    d = cli(['sheets', '+cells-clear', '--spreadsheet-token', TOKEN, '--sheet-id', sid,
             '--range', 'A1:T28', '--as', 'user'])
    print(' ', sid, 'clear ->', d.get('ok'), str(d)[:150] if not d.get('ok') else '')
    d = cli(['sheets', '+cells-set', '--spreadsheet-token', TOKEN, '--sheet-id', sid,
             '--range', 'A1:I8', '--cells', '-', '--as', 'user'], stdin=json.dumps(grid, ensure_ascii=False))
    print(' ', sid, 'set ->', d.get('ok'), str(d)[:250] if not d.get('ok') else '')
    assert d.get('ok')
    cell_styles = [
        {'range': 'A1:I1', 'bold': True, 'font_size': 11, 'background_color': '#D9EAD3', 'vertical_alignment': 'middle'},
        {'range': 'A2:I2', 'bold': True, 'font_size': 10, 'background_color': '#D9EAD3', 'vertical_alignment': 'middle'},
        {'range': 'A3:D6', 'font_size': 10, 'background_color': '#FFF2CC', 'vertical_alignment': 'middle'},
        {'range': 'E3:H6', 'font_size': 10, 'background_color': '#D9E2F3', 'vertical_alignment': 'middle', 'number_format': '0.00'},
        {'range': 'I3:I6', 'font_size': 10, 'vertical_alignment': 'middle'},
        {'range': 'A8:I8', 'font_size': 10, 'vertical_alignment': 'middle'},
    ]
    d = cli(['sheets', '+styles-put', '--spreadsheet-token', TOKEN, '--styles', '-', '--as', 'user'],
            stdin=json.dumps({'styles': [{'name': sid, 'cell_styles': cell_styles}]}, ensure_ascii=False))
    print(' ', sid, 'styles ->', d.get('ok'), str(d)[:200] if not d.get('ok') else '')
    v = cli(['sheets', '+formula-verify', '--spreadsheet-token', TOKEN, '--sheet-id', sid,
             '--range', 'A1:I8', '--as', 'user'])
    print(' ', sid, 'verify ->', v.get('ok'), (v.get('data') or {}).get('status'), 'errors=', (v.get('data') or {}).get('total_errors'))
    assert v.get('ok') and (v.get('data') or {}).get('total_errors') == 0
    d = cli(['sheets', '+cells-get', '--spreadsheet-token', TOKEN, '--sheet-id', sid,
             '--range', 'A2:H6', '--include', 'value,formula', '--max-chars', '0', '--as', 'user'])
    rng = d['data']['ranges'][0]
    for row in rng['cells']:
        print('    ', [row[j].get('value') for j in range(8)])

print('=== [6] 终检 ===')
doc2 = fetch()
c2 = doc2['content']
open('_i9_post331.xml', 'w', encoding='utf-8').write(c2)
print('POST REV', doc2.get('revision_id'), 'LEN', len(c2))
i = c2.find('seq-marker="3.3.1"'); j = c2.find('seq-marker="3.3.2"')
seg = c2[i:j]
txt = html.unescape(re.sub('<[^>]+>', '', seg))
for kw in ['逐周', '12 周', '9999', '预测']:
    print('  stale 3.3.1 kw', kw, '=', txt.count(kw))
for kw in ['IFERROR', '999', '29970', '300.00', '过去3个月均值']:
    print('  new 3.3.1 kw', kw, '=', txt.count(kw))
print('  sheet tags:', re.findall(r'<sheet[^>]*sheet-id="([^"]+)"', c2))
print('  3.3.1.1..4 markers:', re.findall(r'seq-marker="(3\.3\.1\.\d)"', c2))
for n in ['27', '28', '29', '30']:
    pass
m = re.search(r'预期库存可用月数', c2)
print('  stale 预期库存可用月数 count:', c2.count('预期库存可用月数'))
print('--- 3.3.1 text ---')
print(txt[:2600])
