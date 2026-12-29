# -*- coding: utf-8 -*-
"""V10 内嵌实例表 8DXFZl：按 3.4 新 59 字段重建，公式 0 错误校验。"""
import json, subprocess, re
from html import escape as E

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
TK = 'Wylcsw4jBhgOeYthbCucSxCpnLg'
S1, S2 = 'bct0eJ', '8DXFZl'

# 从 3.4 最终表提取 59 字段名（SSOT）
c = open(BASE + '/_net_v10_final.xml', encoding='utf-8').read()
i = c.find('<table id="doxcn2Bbr9BXKmYqxOtyq68poch"')
seg = c[i:c.find('</table>', i) + 8]
trs = re.findall(r'<tr>(.*?)</tr>', seg, re.S)
HEADERS = []
for tr in trs[1:]:
    tds = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
    HEADERS.append(re.sub(r'<[^>]+>', '', tds[1]).strip())
assert len(HEADERS) == 59 and HEADERS[1] == '仓网' and HEADERS[6] == '替代时间', (len(HEADERS), HEADERS[:10])

ANNUAL = [118, 125, 120, 132, 115, 128, 121, 119, 112, 110]


def cli(args, stdin=None):
    r = subprocess.run([NODE, RUNJS] + [str(a) for a in args], input=stdin, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:300]}


def Lcol(n):
    s = ''
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def idx2(col):
    idx = 0
    for ch in col:
        idx = idx * 26 + ord(ch) - 64
    return idx - 1


C = {h: Lcol(i + 1) for i, h in enumerate(HEADERS)}
LAST = Lcol(len(HEADERS))  # BG


def blank():
    return [{} for _ in range(len(HEADERS))]


def setc(row, name, v):
    row[idx2(C[name])] = ({'formula': v} if isinstance(v, str) and v.startswith('=') else {'value': v})


def tag_formula(r, inrow):
    rr, ir = str(r), str(inrow)
    p = C['库存标签'] + rr
    rep = C['最新替代件号'] + rr
    part = C['配件号'] + rr
    over = C['替代是否超过一年'] + rr
    q36 = C['过去36个月需求'] + rr
    moq = C['最小订购量'] + rr
    av = C['全网可用库存数量'] + rr
    q12, prev12 = 'E' + ir, 'F' + ir
    base = (
        f'=IF(AND({p}="呆滞",{rep}<>"",{rep}<>{part},{over}="是"),"被替代，替代超过1年",'
        f'IF(AND({p}="呆滞",{rep}<>"",{rep}<>{part},{over}="否"),"被替代，替代未超过1年",'
        f'IF(AND({p}="呆滞",OR({rep}="",{rep}={part})),"未被替代",'
        f'IF(AND({p}="过剩",{q36}>0,{rep}<>"",{rep}<>{part},{over}="是"),"被替代，替代超过1年",'
        f'IF(AND({p}="过剩",{q36}>0,{rep}<>"",{rep}<>{part},{over}="否"),"被替代，替代未超过1年",'
        f'IF(AND({p}="过剩",{prev12}>0,({prev12}-{q12})/{prev12}>=0.5),"需求下降",'
        f'IF(AND({p}="过剩",{moq}>{av}),"最小采购量限制",'
        f'IF(AND({p}="过剩",{q36}>0,OR({rep}="",{rep}={part})),"未被替代",'
        f'IF({p}="正常","正常","")))))))))'
    )
    return f'=IF(AND($A${ir}={part},$B${ir}<>"",$D${ir}={rr}),$B${ir},{base[1:]})'


def common_formulas(r):
    rr = str(r)
    p3, p6, p12m = C['过去3个月月均销量'], C['过去6个月月均销量'], C['过去12个月月均销量']
    opo, av, ship, bo = C['全网未交订单数量'], C['全网可用库存数量'], C['全网库间在途数量'], C['全网缺货数量']
    exp, fdate, ddate = C['全网预期库存数量'], C['预计最快到货日期'], C['数据日期']
    new36, dull, ex = C['36个月内新件'], C['是否呆滞'], C['是否过剩']
    buy, act, p36 = C['是否一次买断'], C['是否有活动'], C['过去36个月需求']
    return {
        '过去1年加权月均销量': '=ROUND(0.5*%s%s+0.3*%s%s+0.2*%s%s,2)' % (p3, rr, p6, rr, p12m, rr),
        '全网预期库存数量': '=%s%s+%s%s+%s%s-%s%s' % (opo, rr, av, rr, ship, rr, bo, rr),
        '36个月内新件': '=IF(AND(%s%s<>"",%s%s<%s%s+365*3),"是","否")' % (fdate, rr, fdate, rr, ddate, rr),
        '是否呆滞': '=IF(AND(%s%s=0,%s%s="否"),"是","否")' % (p36, rr, new36, rr),
        '呆滞数量': '=IF(%s%s="是",%s%s,0)' % (dull, rr, av, rr),
        '是否过剩': '=IF(AND(%s%s>0,%s%s>36,%s%s="否",%s%s="否"),"是","否")' % (
            p36, rr, C['可用月数'], rr, buy, rr, act, rr),
        '过剩数量': '=IF(%s%s="是",MAX(%s%s-%s%s,0),0)' % (ex, rr, av, rr, p36, rr),
        '库存标签': '=IF(%s%s="是","呆滞",IF(%s%s="是","过剩","正常"))' % (dull, rr, ex, rr),
        '建议行动': '=IF(%s%s="呆滞","促销、内售、报废",IF(%s%s="过剩","取消订单管控、PO review、采购计划复盘","无"))' % (C['库存标签'], rr, C['库存标签'], rr),
        '预期库存预警': '=IF(%s%s<%s%s,"低库存预警",IF(%s%s>%s%s,"高库存预警","预期库存正常"))' % (
            exp, rr, C['最新件订购点'], rr, exp, rr, C['最新件目标库存'], rr),
        '可用预警': '=IF(%s%s<%s%s,"低库存预警",IF(%s%s>%s%s,"高库存预警","预期库存正常"))' % (
            av, rr, C['最新件订购点'], rr, av, rr, C['最新件目标库存'], rr),
        '呆滞库存金额': '=ROUND(%s%s*%s%s,2)' % (C['入库单价'], rr, C['呆滞数量'], rr),
        '替代是否超过一年': '=IF(%s%s="","",IF(DAYS(%s%s,%s%s)>365,"是","否"))' % (
            C['替代时间'], rr, ddate, rr, C['替代时间'], rr),
    }


def make_row(vals):
    row = blank()
    for name, v in vals.items():
        setc(row, name, v)
    return row


def annual_vals(base):
    return {'过去第%d年需求' % i: (v if base else 0) for i, v in enumerate(ANNUAL, 1)}


V3 = {
    '数据日期': '=DATE(2026,7,4)', '仓网': 'CJLR', '采购组织': 'CJLR', '配件号': 'LR062541',
    '通用件号': 'W712632S300', '配件名称': '密封环',
    '替代时间': '=DATE(2024,3,2)', '替代链条展示': 'LR015276 → LR072618 → LR013995',
    '最新替代件号': 'LR062541', '车型': 'L550', '停产时间': '', '有效保有量': 1280,
    '过去3个月月均销量': 10.00, '过去6个月月均销量': 9.00, '过去12个月月均销量': 8.00,
    '未来10年总需求': 800, '过去36个月需求': 150,
    '全网未交订单数量': 40, '全网可用库存数量': "='%s'!$B$25" % S1,
    '全网库间在途数量': 50, '全网缺货数量': 10,
    '预期库存月数': "='%s'!$D$43" % S1, '预期库存天数': "='%s'!$B$43" % S1,
    '可用月数': "='%s'!$D$42" % S1, '可用天数': "='%s'!$B$42" % S1,
    '预计最快到货日期': '=DATE(2026,7,20)', '预计最快到货数量': '=%s3' % C['全网未交订单数量'],
    '最新件目标库存': 300, '最新件订购点': 200, '最新件最高风控线': 600, '最新件最低风控线': 100,
    '是否有活动': '否', '是否一次买断': '否', '最小订购量': 50, '入库单价': 0.45,
}
V3.update(annual_vals(True)); V3.update(common_formulas(3)); V3['标签说明'] = tag_formula(3, 7)

V4 = {
    '数据日期': '=DATE(2026,7,4)', '仓网': 'CJLR', '采购组织': 'CJLR', '配件号': 'LR071494',
    '通用件号': '5H2219G437CA', '配件名称': '车身密封贴片',
    '替代时间': '', '替代链条展示': '',
    '最新替代件号': 'LR071494', '车型': 'L538', '停产时间': '', '有效保有量': 640,
    '过去3个月月均销量': 0.00, '过去6个月月均销量': 0.00, '过去12个月月均销量': 0.00,
    '未来10年总需求': 0, '过去36个月需求': 0,
    '全网未交订单数量': 0, '全网可用库存数量': 100,
    '全网库间在途数量': 10, '全网缺货数量': 0,
    '预期库存月数': -1, '预期库存天数': -1, '可用月数': -1, '可用天数': -1,
    '预计最快到货日期': '', '预计最快到货数量': 0,
    '最新件目标库存': 300, '最新件订购点': 200, '最新件最高风控线': 600, '最新件最低风控线': 100,
    '是否有活动': '否', '是否一次买断': '否', '最小订购量': 50, '入库单价': 0.27,
}
V4.update(annual_vals(False)); V4.update(common_formulas(4))
V4['36个月内新件'] = '否'; V4['标签说明'] = tag_formula(4, 8)

V5 = dict(V3)
V5.update({
    '全网未交订单数量': 5, '全网可用库存数量': "='%s'!$B$3" % S1,
    '全网库间在途数量': 0, '全网缺货数量': 0,
    '预期库存月数': "='%s'!$D$21" % S1, '预期库存天数': "='%s'!$B$21" % S1,
    '可用月数': "='%s'!$D$20" % S1, '可用天数': "='%s'!$B$20" % S1,
    '预计最快到货数量': '=%s5' % C['全网未交订单数量'],
})
V5.update(common_formulas(5)); V5['标签说明'] = tag_formula(5, 9)

t1 = blank()
setc(t1, HEADERS[0], '【全网报表最终字段实例 · 59 列全中文】CJLR 仓网；计算日期 2026/07/04；'
                     '「过去10年需求」拆为过去第1年(2025)~过去第10年(2016)逐年展示，按该零件在仓网下原始销量统计；'
                     '第3行案例二（跨多年用光/过剩/未被替代），第4行呆滞（-1），第5行案例一（当年用光＋手工标签说明 X540未量产）')
t2 = blank()
for name in HEADERS:
    setc(t2, name, name)
t6 = blank(); setc(t6, HEADERS[0], '报表扩展信息手工维护输入（配件号 / 手工库存标签 / 入库单价 / 适用行号 / 近12个月需求 / 前12个月需求）')
def inprow(part, manual, price, rno, q12, prev12):
    row = blank()
    for j, v in enumerate([part, manual, price, rno, q12, prev12]):
        row[j] = {'value': v}
    return row
rows2 = [t1, t2, make_row(V3), make_row(V4), make_row(V5), t6,
         inprow('LR062541', '', 0.45, 3, 120, 150),
         inprow('LR071494', '', 0.27, 4, 0, 0),
         inprow('LR062541', 'X540未量产', 0.45, 5, 120, 300)]

info = cli(['sheets', '+sheet-info', '--spreadsheet-token', TK, '--sheet-id', S2, '--as', 'user'])
for mg in (info.get('data') or {}).get('merged_cells') or []:
    d = cli(['sheets', '+cells-unmerge', '--spreadsheet-token', TK, '--sheet-id', S2, '--range', mg['range'], '--yes'])
    assert d.get('ok'), (S2, 'unmerge', mg, d)

d = cli(['sheets', '+cells-clear', '--spreadsheet-token', TK, '--sheet-id', S2,
         '--range', 'A1:CZ60', '--scope', 'all', '--yes'])
assert d.get('ok'), ('clear', d)
d = cli(['sheets', '+cells-set', '--spreadsheet-token', TK, '--sheet-id', S2,
         '--range', 'A1:%s9' % LAST, '--cells', '-'], stdin=json.dumps(rows2, ensure_ascii=False))
assert d.get('ok'), ('write', d)
print('WRITE', 'A1:%s9' % LAST, 'OK', 'HEADERS', len(HEADERS))

styles = {'styles': [{'name': S2,
    'cell_merges': [{'range': 'A1:%s1' % LAST}, {'range': 'A6:%s6' % LAST}],
    'cell_styles': [
        {'range': 'A1:%s1' % LAST, 'background_color': '#1F4E79', 'font_color': '#FFFFFF',
         'font_weight': 'bold', 'font_size': 11, 'horizontal_alignment': 'left',
         'vertical_alignment': 'middle', 'word_wrap': 'overflow'},
        {'range': 'A2:%s2' % LAST, 'background_color': '#D9E1F2', 'font_weight': 'bold'},
        {'range': 'A3:%s5' % LAST, 'background_color': '#DDEBF7'},
        {'range': 'A6:%s9' % LAST, 'background_color': '#FFF2CC'},
        {'range': '%s3:%s5' % (C['数据日期'], C['数据日期']), 'number_format': 'yyyy/mm/dd'},
        {'range': '%s3:%s5' % (C['替代时间'], C['替代时间']), 'number_format': 'yyyy/mm/dd'},
        {'range': '%s3:%s5' % (C['预计最快到货日期'], C['预计最快到货日期']), 'number_format': 'yyyy/mm/dd'},
        {'range': '%s3:%s5' % (C['全网可用库存数量'], C['全网可用库存数量']), 'number_format': '0.00'},
        {'range': '%s3:%s5' % (C['预期库存月数'], C['可用天数']), 'number_format': '0.00'},
        {'range': '%s3:%s5' % (C['入库单价'], C['呆滞库存金额']), 'number_format': '0.00'},
    ],
    'row_sizes': [{'range': '1', 'size': 32}, {'range': '6', 'size': 28}],
    'col_sizes': [{'range': 'A:A', 'size': 130}, {'range': 'B:%s' % LAST, 'size': 110}]}]}
d = cli(['sheets', '+styles-put', '--spreadsheet-token', TK, '--styles', '-'], stdin=json.dumps(styles, ensure_ascii=False))
assert d.get('ok'), ('styles', d)
print('STYLES OK')

info = cli(['sheets', '+workbook-info', '--spreadsheet-token', TK, '--as', 'user'])
dims = {s['sheet_id']: (s['row_count'], s['column_count']) for s in info['data']['sheets']}
rc, cc = dims[S2]
if cc > len(HEADERS):
    d = cli(['sheets', '+dim-delete', '--spreadsheet-token', TK, '--sheet-id', S2,
             '--range', '%s:%s' % (Lcol(len(HEADERS) + 1), Lcol(cc)), '--yes'])
    assert d.get('ok'), ('dim-delete cols', d)
    print('DIM-DEL cols', '%s:%s' % (Lcol(len(HEADERS) + 1), Lcol(cc)))
if rc > 9:
    d = cli(['sheets', '+dim-delete', '--spreadsheet-token', TK, '--sheet-id', S2,
             '--range', '10:%d' % rc, '--yes'])
    assert d.get('ok'), ('dim-delete rows', d)
    print('DIM-DEL rows', '10:%d' % rc)

d = cli(['sheets', '+formula-verify', '--spreadsheet-token', TK, '--sheet-id', S2])
print('FORMULA-VERIFY', json.dumps(d.get('data') or d, ensure_ascii=False)[:600])
