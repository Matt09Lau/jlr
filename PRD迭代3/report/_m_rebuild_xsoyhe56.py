# -*- coding: utf-8 -*-
"""3.5 计算实例（XSOyHe）按新的 56 字段重建（顺序与 3.4 表一致）。"""
import json, subprocess

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
TOKEN = 'AQxos6Hd9hQhYvtJfuscuorSnyc'
SHEET = 'XSOyHe'


def cli(a, stdin=None):
    r = subprocess.run([NODE, RUNJS] + a, input=stdin, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=r'D:/数策/捷豹路虎项目/PRD迭代3/report')
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:500], 'err': r.stderr[:300]}


def cn(i):
    """0-based col index -> letters"""
    s = ''
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


# 56 个字段（顺序与 3.4 计算输出表一致）
HDR = [
    '数据日期', '销售组织', '仓库', '配件号', '配件名称', '最新替代件号', '车型', '一级分类', '二级分类',
    '分仓ABC分类', 'open_po数量', '可用库存数量', '库间在途数量', '缺货数量', '预期库存数量',
    '过去3个月月均销量', '过去6个月月均销量', '过去12个月月均销量', '过去1年加权月均销量',
    '最新配件的过去1年加权月均销量', '预期库存月数', '预期库存天数', '可用月数', '可用天数',
    '预计最快到货日期', '预计最快到货数量', '过去12个月需求', '过去36个月需求',
    '最新件目标库存', '最新件订购点', '最新件最高风控线', '最新件最低风控线', '调整原因',
    '是否有活动', '36个月内新件', '是否一次买断',
    '是否呆滞', '呆滞数量', '是否过剩', '过剩数量', '库存标签', '标签说明', '预期库存预警', '可用预警',
] + ['未来第%d周预测' % i for i in range(1, 13)]
assert len(HDR) == 56

# 每行：前 14 个基础输入 + 25~26 + 27~36；其余由公式产生
DATA = [
    # wh, code, name, latest, veh, cat1, cat2, abc, openPo, avail, inTransit, bo, P,Q,R, T, fastDate, fastQty, d12, d36, tgt, op, maxL, minL, adj, act, new36, atb, weeks
    ('CJV1', 'LR062541', '前制动摩擦片', 'LR062541', 'L550', '制动系统', '摩擦片', 'A', 10, 50, 50, 10, 10, 9, 8, 9.30,
     '2026/12/18', 60, 96, 300, 100, 75, 200, 150, '', '否', '否', '否', [12, 14, 10, 16, 13, 15, 11, 12, 12, 14, 10, 16]),
    ('CJV2', 'LR062542', '前制动片总成', 'LR062542', 'L550', '制动系统', '摩擦片', 'A', 15, 100, 65, 15, 15, 14, 13, 14.30,
     '2026/12/20', 100, 156, 400, 200, 140, 300, 120, '', '是', '否', '否', [14, 15, 12, 18, 14, 16, 12, 13, 13, 15, 11, 17]),
    ('CJV2', 'LR062543', '后制动摩擦片', 'LR062543', 'L462', '制动系统', '摩擦片', 'B', 10, 20, 30, 20, 4, 4, 4, 4.00,
     '2026/12/16', 25, 48, 120, 60, 40, 80, 50, '', '否', '否', '否', [5, 6, 4, 7, 5, 6, 4, 5, 5, 6, 4, 6]),
    ('CN00', 'LR062544', '火花塞（单支）', 'LR062544', 'X760', '发动机', '点火', 'C', 0, 10, 0, 0, 0, 0, 0, 0.00,
     '2108/10/18', 0, 0, 0, 5, 3, 8, 4, '', '否', '否', '否', [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]),
    ('CJV0', 'LR095742', '燃油泵总成', 'LR095743', 'X760', '燃油', '泵', 'B', 20, 600, 10, 5, 30, 30, 30, 35.00,
     '2026/12/25', 30, 210, 300, 450, 300, 500, 350, '', '否', '否', '否', [32, 34, 30, 36, 33, 35, 31, 32, 32, 34, 30, 36]),
]

# 列索引（0-based）
C = {name: i for i, name in enumerate(HDR)}
cO, cP, cQ, cR, cS = C['预期库存数量'], C['过去3个月月均销量'], C['过去6个月月均销量'], C['过去12个月月均销量'], C['过去1年加权月均销量']
cT, cU, cV, cW, cX = C['最新配件的过去1年加权月均销量'], C['预期库存月数'], C['预期库存天数'], C['可用月数'], C['可用天数']
cAA, cAB = C['过去12个月需求'], C['过去36个月需求']
cAC, cAD, cAE, cAF = C['最新件目标库存'], C['最新件订购点'], C['最新件最高风控线'], C['最新件最低风控线']
cAH, cAI, cAJ = C['是否有活动'], C['36个月内新件'], C['是否一次买断']
cAK, cAL, cAM, cAN = C['是否呆滞'], C['呆滞数量'], C['是否过剩'], C['过剩数量']
cAO, cAP, cAQ, cAR = C['库存标签'], C['标签说明'], C['预期库存预警'], C['可用预警']
cK, cL = C['open_po数量'], C['可用库存数量']

rows = []
# 第 1 行：标题
title = [''] * 56
title[0] = '【报表最终字段 · 56 列】'
rows.append([{'value': v} if v else {} for v in title])
# 第 2 行：表头
rows.append([{'value': h} for h in HDR])
# 第 3~7 行：数据
for k, d in enumerate(DATA):
    r = 3 + k
    (wh, code, name, latest, veh, cat1, cat2, abc, openPo, avail, inTransit, bo, p3, p6, p12, latestW,
     fastDate, fastQty, d12, d36, tgt, op, maxL, minL, adj, act, new36, atb, weeks) = d
    cells = [{} for _ in range(56)]

    def sv(idx, v):
        cells[idx] = {'value': v}

    def sf(idx, f):
        cells[idx] = {'formula': f}

    sv(0, '2026/12/04')
    sv(1, 'CJLR')
    sv(2, wh); sv(3, code); sv(4, name); sv(5, latest); sv(6, veh); sv(7, cat1); sv(8, cat2); sv(9, abc)
    sv(10, openPo); sv(11, avail); sv(12, inTransit); sv(13, bo)
    sf(14, '=K%d+L%d+M%d-N%d' % (r, r, r, r))
    sv(15, p3); sv(16, p6); sv(17, p12)
    sf(18, '=ROUND(0.5*P%d+0.3*Q%d+0.2*R%d,2)' % (r, r, r))
    sv(19, latestW)
    sf(20, '=IFERROR(ROUND(O%d/S%d,2),999)' % (r, r))
    sf(21, '=IFERROR(ROUND(O%d/S%d*30,2),29970)' % (r, r))
    sf(22, '=IFERROR(ROUND(L%d/S%d,2),999)' % (r, r))
    sf(23, '=IFERROR(ROUND(L%d/S%d*30,2),29970)' % (r, r))
    sv(24, fastDate); sv(25, fastQty)
    sv(26, d12); sv(27, d36)
    sv(28, tgt); sv(29, op); sv(30, maxL); sv(31, minL); sv(32, adj)
    sv(33, act); sv(34, new36); sv(35, atb)
    sf(36, '=IF(AND(AB%d=0,AI%d="否"),"是","否")' % (r, r))
    sf(37, '=IF(AK%d="是",L%d,0)' % (r, r))
    sf(38, '=IF(AND(AA%d>0,W%d>12,AJ%d="否",AH%d="否"),"是","否")' % (r, r, r, r))
    sf(39, '=IF(AM%d="是",MAX(L%d-AA%d,0),0)' % (r, r, r))
    sf(40, '=IF(AK%d="是","呆滞",IF(AM%d="是","过剩","正常"))' % (r, r))
    sf(41, '=IF(AND(F%d<>"",F%d<>D%d),"被替代,","")&IF(AB%d=0,"过去36个月无需求",IF(AA%d=0,"过去12个月无需求",IF(U%d>12,"库存深度超过12个月","正常")))'
        % (r, r, r, r, r, r))
    sf(42, '=IF(O%d<AD%d,"低库存预警",IF(O%d>AC%d,"高库存预警","预期库存正常"))' % (r, r, r, r))
    sf(43, '=IF(L%d<AD%d,"低库存预警",IF(L%d>AC%d,"高库存预警","预期库存正常"))' % (r, r, r, r))
    for i, wv in enumerate(weeks):
        sv(44 + i, wv)
    rows.append(cells)

LAST = cn(55)  # BD
print('LAST COL', LAST)

# 1) 解除旧合并、清空旧区域
d = cli(['sheets', '+cells-unmerge', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'A1:%s1' % cn(64), '--as', 'user'])
print('unmerge', d.get('ok'), str(d)[:120])
d = cli(['sheets', '+cells-clear', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'A1:%s10' % cn(64), '--scope', 'all', '--yes', '--as', 'user'])
print('clear', d.get('ok'), str(d)[:160])

# 2) 写入
d = cli(['sheets', '+cells-set', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'A1:%s%d' % (LAST, 2 + len(DATA)), '--cells', '-', '--as', 'user'],
        stdin=json.dumps(rows, ensure_ascii=False))
print('write', d.get('ok'), str(d)[:300])
assert d.get('ok'), d

# 3) 合并标题行
d = cli(['sheets', '+cells-merge', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'A1:%s1' % LAST, '--as', 'user'])
print('merge', d.get('ok'), str(d)[:120])

# 4) 样式
styles = [{'range': 'A1:%s1' % LAST, 'font_weight': 'bold', 'font_size': 12,
           'background_color': '#1F4E79', 'font_color': '#FFFFFF', 'horizontal_alignment': 'left'}]
for i in range(56):
    styles.append({'range': '%s2' % cn(i), 'background_color': '#D9EAD3', 'font_size': 10,
                   'vertical_alignment': 'middle', 'horizontal_alignment': 'center'})
for k in range(len(DATA)):
    r = 3 + k
    for i in range(56):
        isf = bool(rows[2 + k][i].get('formula'))
        styles.append({'range': '%s%d' % (cn(i), r),
                       'background_color': '#D9E2F3' if isf else '#FFF2CC',
                       'font_size': 10, 'vertical_alignment': 'middle'})
payload = {'styles': [{'name': SHEET, 'cell_styles': styles, 'freeze': {'rows': 2, 'cols': 3}}]}
d = cli(['sheets', '+styles-put', '--spreadsheet-token', TOKEN, '--styles', '-', '--as', 'user'],
        stdin=json.dumps(payload, ensure_ascii=False))
print('styles', d.get('ok'), str(d)[:200])

# 5) 列宽
widths = {}
for i in range(56):
    h = HDR[i]
    if h in ('配件名称', '调整原因'):
        w = 140
    elif h in ('标签说明',):
        w = 210
    elif h in ('数据日期', '预计最快到货日期', '最新替代件号'):
        w = 110
    elif h in ('预期库存预警', '可用预警'):
        w = 110
    elif h.startswith('未来第'):
        w = 96
    else:
        w = 92
    widths[cn(i)] = w
d = cli(['sheets', '+cols-resize', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--widths', json.dumps(widths, ensure_ascii=False), '--as', 'user'])
print('colsize', d.get('ok'), str(d)[:160])

# 6) 校验
d = cli(['sheets', '+formula-verify', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'A1:%s%d' % (LAST, 2 + len(DATA)), '--as', 'user'])
print('verify', d.get('ok'), d.get('data', {}).get('status'), 'errors=', d.get('data', {}).get('total_errors'))

d = cli(['sheets', '+cells-get', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'A1:%s%d' % (LAST, 2 + len(DATA)), '--include', 'value', '--max-chars', '0', '--as', 'user'])
rg = d['data']['ranges'][0]
for i, row in enumerate(rg['cells']):
    vals = [str(c.get('value')) if c.get('value') is not None else '' for c in row]
    print('R%d' % rg['row_indices'][i], len(vals), '|', ' | '.join(vals[:10]))
    print('     ', ' | '.join(vals[14:44]))
print('DONE')
