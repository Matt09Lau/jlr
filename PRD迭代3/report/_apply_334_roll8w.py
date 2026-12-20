# -*- coding: utf-8 -*-
"""2026-12-20 迭代9 3.3.4 未来8周：补充报表生成日期/week0 口径，到货改为取迭代5第7章给仓库的预计调拨计划数量，并重建 HYASII 案例表。"""
import json, subprocess, re, html, io, datetime

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Ipehd5LAUo6s6Rx8q0wceDIDn2c'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
TOKEN = 'AQxos6Hd9hQhYvtJfuscuorSnyc'
IT5 = 'https://rv5ng7gbiu.feishu.cn/wiki/TG98w9gyUiwLjGk4OKYcHfTynA6'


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
    return d['data']['document']['content'], d['data']['document'].get('revision_id')


def update(cmd, content=None, **kw):
    a = ['docs', '+update', '--doc', DOC, '--command', cmd, '--doc-format', 'xml', '--as', 'user']
    if content is not None:
        a += ['--content', content]
    for k, v in kw.items():
        a += ['--' + k.replace('_', '-'), str(v)]
    d = cli(a)
    ok = d.get('ok') and d.get('data', {}).get('result') in ('success', 'partial_success')
    print('  update', cmd, kw.get('block_id', '')[:12], '->', ok)
    if not ok:
        print('  ERR', str(d)[:700])
    assert ok
    return d


def esc(s):
    return html.escape(str(s), quote=False)


print('=== [1] 拉取当前文档 ===')
c, rev = fetch()
print('  rev', rev, 'len', len(c))
io.open('_i9_pre334.xml', 'w', encoding='utf-8').write(c)

intro_id = 'doxcnDkTG9LKmPmJGdrwrHXtTFe'
li1_id = 'doxcnGOR8vSXy4GVuBxqxQz906d'
li2_id = 'doxcnXv4SJtBVH53BgjnfTkc83g'
li3_id = 'doxcnb0vsFh1a8fR19onpU6P4Fg'
case_id = 'doxcnJJLx0k1ITK30kw63rom1kf'
for bid in [intro_id, li1_id, li2_id, li3_id, case_id]:
    assert ('id="%s"' % bid) in c, 'missing block ' + bid
seg = c[c.find('seq-marker="3.3.4"'):c.find('seq-marker="3.4"')]
assert 'HYASII' in seg

print('=== [2] 替换 3.3.4 引言/第2条/第3条/案例引言 ===')
new_intro = (
    '<p>报表展示未来 8 周（week1 ~ week8）每周的预测、到货与库存。周次按自然周（周一至周日）划分：'
    '报表生成日期（本报表 数据日期）所在周为 week0（当周），未来第 1 周为 week0 的下一周，'
    '依次顺延至未来第 8 周；week0 不展示预测、到货与库存，仅作为到货来源的基准周。'
    '其中预测取周度预测结果，到货取「给仓库的预计调拨计划」的调拨计划数量，'
    '库存为本模块新增的递推计算（预期库存_t ＝ 预期库存_{t-1} − 预测_t + 到货_t）。</p>'
)
update('block_replace', new_intro, block_id=intro_id)

new_li2 = (
    '<li><b>未来第 t 周到货</b>：取迭代5《计划模块》第7章'
    '<a href="%s"><span text-color="rgb(100,37,208)">给仓库的预计调拨计划</span></a>的调拨计划数量'
    '（推荐计划数量（凑 MPQ 后））。按周滚动计算 8 期计划（week0 ~ week7）：'
    'week k 的给仓库预计调拨计划于 week k 周日运行、预排 week k+1，按迭代5第7章口径'
    '（以 week k+1 的周度预测、下周建储结果、总仓可分配库存与预计采购到货等为输入）'
    '计算各配件 + 收货仓的调拨计划数量；week k 的调拨计划数量即未来第 k+1 周到货，'
    '即 week1 到货 ＝ week0 的调拨计划数量，week2 到货 ＝ week1 的调拨计划数量，依次类推，'
    'week8 到货 ＝ week7 的调拨计划数量。按配件 + 收货仓匹配，该周无计划或计划数量为 0 时记 0。</li>' % IT5
)
update('block_replace', new_li2, block_id=li2_id)

new_li3 = (
    '<li><b>未来第 t 周库存</b>＝上期库存 − 未来第 t 周预测 + 未来第 t 周到货；'
    't ＝ 1 时上期库存取「预期库存数量」（报表生成日期快照），t ≥ 2 时取「未来第 (t−1) 周库存」。'
    '逐周滚动 8 次，结果可为负（代表该周预计缺口）。</li>'
)
update('block_replace', new_li3, block_id=li3_id)

new_case = (
    '<p><b>计算实例</b>（配件 LR062541，报表生成日期 2026/11/08（周日，week0 末日），期初预期库存 100）：'
    '下表增加 week0 列，并展示 week0 ~ week7 的给仓库预计调拨计划数量 → week1 ~ week8 的到货，'
    '以及未来第 1 ~ 8 周预测、到货、库存的逐周递推；黄底为输入、蓝底为公式。</p>'
)
update('block_replace', new_case, block_id=case_id)

print('=== [3] 重建 HYASII 案例表 ===')
clear = cli(['sheets', '+cells-clear', '--spreadsheet-token', TOKEN, '--sheet-id', 'HYASII',
             '--range', 'A1:Z28', '--scope', 'all', '--yes', '--as', 'user'])
print('  clear ->', clear.get('ok'), '' if clear.get('ok') else str(clear)[:300])
assert clear.get('ok')

start = datetime.date(2026, 11, 2)  # week0 Monday
weeks = ['week%d' % i for i in range(9)]
mondays = [(start + datetime.timedelta(days=7 * i)).strftime('%Y/%m/%d') for i in range(9)]
plans = [0, 20, 0, 0, 30, 0, 10, 0]  # week0..week7 给仓库预计调拨计划数量
fc = [12, 14, 10, 16, 13, 15, 11, 12]  # week1..week8 预测


def cell(v):
    if isinstance(v, str) and v.startswith('='):
        return {'formula': v}
    if v is None or v == '':
        return {}
    return {'value': v}


row1 = ['参数'] + [''] * 9
row2 = ['配件号', 'LR062541', '报表生成日期（数据日期）', '2026/11/08（周日）', '期初预期库存', 100, 'week0 周一', '2026/11/02', '', '']
row3 = [''] * 10
row4 = ['周次'] + weeks
row5 = ['周一日期'] + mondays
row6 = ['给仓库的预计调拨计划数量（week k 生成）'] + plans + ['—']
row7 = ['未来第 t 周到货（= week t−1 调拨计划数量）', '—'] + ['=%s6' % chr(ord('B') + i) for i in range(8)]
row8 = ['未来第 t 周预测', '—'] + fc
row9 = ['未来第 t 周库存', '—', '=$F$2-C8+C7']
for i in range(1, 8):
    prev_col = chr(ord('C') + i - 1)
    cur_col = chr(ord('C') + i)
    row9.append('=%s9-%s8+%s7' % (prev_col, cur_col, cur_col))
note = ('说明：报表生成日期 2026/11/08 位于 week0（2026/11/02 ~ 2026/11/08），未来第1周从次周 2026/11/09 起，至 week8（2026/12/28 ~ 2027/01/03）；'
        'week0 不展示预测/到货/库存，仅作为到货来源基准周。week1 到货 = week0 的调拨计划数量，week2 到货 = week1 的调拨计划数量，依次类推，'
        'week8 到货 = week7 的调拨计划数量（共滚动计算 week0 ~ week7 共 8 期给仓库的预计调拨计划）。'
        '库存递推：未来第 t 周库存 = 上期库存 − 未来第 t 周预测 + 未来第 t 周到货；t = 1 时上期库存取期初预期库存 100。')
row10 = [note] + [''] * 9
grid = [[cell(v) for v in r] for r in [row1, row2, row3, row4, row5, row6, row7, row8, row9, row10]]

d = cli(['sheets', '+cells-set', '--spreadsheet-token', TOKEN, '--sheet-id', 'HYASII',
         '--range', 'A1:J10', '--cells', '-', '--as', 'user'], stdin=json.dumps(grid, ensure_ascii=False))
print('  cells-set ->', d.get('ok'), '' if d.get('ok') else str(d)[:400])
assert d.get('ok')

cell_styles = [
    {'range': 'A1:J1', 'bold': True, 'font_size': 11, 'background_color': '#D9EAD3', 'vertical_alignment': 'middle'},
    {'range': 'A2:H2', 'font_size': 10, 'background_color': '#FFF2CC', 'vertical_alignment': 'middle'},
    {'range': 'A4:J4', 'bold': True, 'font_size': 10, 'background_color': '#D9EAD3', 'vertical_alignment': 'middle', 'horizontal_alignment': 'center'},
    {'range': 'A5:J5', 'font_size': 10, 'vertical_alignment': 'middle', 'horizontal_alignment': 'center'},
    {'range': 'B6:I6', 'font_size': 10, 'background_color': '#FFF2CC', 'vertical_alignment': 'middle', 'horizontal_alignment': 'center'},
    {'range': 'B7:J7', 'font_size': 10, 'background_color': '#D9E2F3', 'vertical_alignment': 'middle', 'horizontal_alignment': 'center'},
    {'range': 'C8:J8', 'font_size': 10, 'background_color': '#FFF2CC', 'vertical_alignment': 'middle', 'horizontal_alignment': 'center'},
    {'range': 'C9:J9', 'font_size': 10, 'background_color': '#D9E2F3', 'vertical_alignment': 'middle', 'horizontal_alignment': 'center'},
    {'range': 'A6:J10', 'font_size': 10, 'vertical_alignment': 'middle'},
    {'range': 'A10:J10', 'font_size': 9, 'vertical_alignment': 'middle', 'wrap': True},
]
sd = cli(['sheets', '+styles-put', '--spreadsheet-token', TOKEN, '--styles', '-', '--as', 'user'],
         stdin=json.dumps({'styles': [{'name': 'HYASII', 'cell_styles': cell_styles}]}, ensure_ascii=False))
print('  styles ->', sd.get('ok'), '' if sd.get('ok') else str(sd)[:400])
# 样式不是硬失败点，继续校验公式

v = cli(['sheets', '+formula-verify', '--spreadsheet-token', TOKEN, '--sheet-id', 'HYASII',
         '--range', 'A1:J10', '--as', 'user'])
print('  verify ->', v.get('ok'), (v.get('data') or {}).get('status'), 'errors=', (v.get('data') or {}).get('total_errors'))
assert v.get('ok') and (v.get('data') or {}).get('total_errors') == 0

print('=== [4] 回读 HYASII ===')
g = cli(['sheets', '+cells-get', '--spreadsheet-token', TOKEN, '--sheet-id', 'HYASII',
         '--range', 'A1:J10', '--include', 'value,formula', '--max-chars', '0', '--as', 'user'])
rows = g['data']['ranges'][0]['cells']
for ri, row in enumerate(rows):
    print(ri + 1, [((str(x.get('value')) if x.get('value') is not None else '') + (' {=' + x['formula'] + '}' if x.get('formula') else ''))[:34] for x in row])

print('=== [5] 回读文档终检 ===')
c2, rev2 = fetch()
print('  rev', rev2)
io.open('_i9_post334.xml', 'w', encoding='utf-8').write(c2)
seg2 = c2[c2.find('seq-marker="3.3.4"'):c2.find('seq-marker="3.4"')]
plain = html.unescape(re.sub('<[^>]+>', '', seg2))
for kw in ['报表生成日期', 'week0', 'week7', '给仓库的预计调拨计划', '凑 MPQ 后', 'open PO', '采购在途 ASN']:
    print('  ', kw, plain.count(kw))
print('  ', plain[:1200])
assert 'open PO' not in plain and '采购在途 ASN' not in plain
assert '报表生成日期' in plain and 'week0' in plain and '给仓库的预计调拨计划' in plain
print('DONE')
