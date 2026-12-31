# -*- coding: utf-8 -*-
"""V7 内嵌实例表 8DXFZl：由 48 列扩为 57 列（过去10年需求拆 10 年），公式全量重建并 0 错误校验。"""
import json, subprocess, sys
sys.path.insert(0, r'D:/数策/捷豹路虎项目/PRD迭代3/report')
from _net_v7_content import ANNUAL_LR062541

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
TK = 'Wylcsw4jBhgOeYthbCucSxCpnLg'
S1, S2 = 'bct0eJ', '8DXFZl'

ROWS57 = json.load(open(BASE + '/_net_v7_rows.json', encoding='utf-8'))
HEADERS = [r[0] for r in ROWS57]
assert len(HEADERS) == 57 and HEADERS[15] == '过去第1年需求' and HEADERS[24] == '过去第10年需求'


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
LAST = Lcol(len(HEADERS))  # BE


def blank():
    return [{} for _ in range(len(HEADERS))]


def setc(row, name, v):
    row[idx2(C[name])] = ({'formula': v} if isinstance(v, str) and v.startswith('=') else {'value': v})


def tag_formula(row_no, prev12):
    r = str(row_no)
    p = C['库存标签'] + r
    rep = C['最新替代件号'] + r
    part = C['配件号'] + r
    q36 = C['过去36个月需求'] + r
    q12 = C['过去12个月需求'] + r
    moq = C['最小订购量'] + r
    av = C['全网可用库存数量'] + r
    return (
        f'=IF(AND({p}="呆滞",{rep}<>"",{rep}<>{part}),"被替代,过去36个月无需求",'
        f'IF({p}="呆滞","过去36个月无需求",'
        f'IF(AND({p}="过剩",{q36}>0,{rep}<>"",{rep}<>{part}),"被替代,过去36个月有需求",'
        f'IF(AND({p}="过剩",{prev12}>0,{q12}<={prev12}*0.5),"需求下降",'
        f'IF(AND({p}="过剩",{moq}>{av}),"最小采购量限制",'
        f'IF(AND({p}="过剩",{q36}>0),"过去36个月有需求",'
        f'IF({p}="正常","正常","")))))))'
    )


def common_formulas(no):
    r = str(no)
    p36 = C['过去36个月需求']; p12 = C['过去12个月需求']
    p3 = C['过去3个月月均销量']; p6 = C['过去6个月月均销量']; p12m = C['过去12个月月均销量']
    opo = C['全网未交订单数量']; av = C['全网可用库存数量']; ship = C['全网库间在途数量']; bo = C['全网缺货数量']
    exp = C['全网预期库存数量']; fdate = C['预计最快到货日期']; ddate = C['数据日期']
    new36 = C['36个月内新件']; dull = C['是否呆滞']; ex = C['是否过剩']
    act = C['是否有活动']; buy = C['是否一次买断']
    return {
        '过去1年加权月均销量': '=ROUND(0.5*%s%s+0.3*%s%s+0.2*%s%s,2)' % (p3, r, p6, r, p12m, r),
        '全网预期库存数量': '=%s%s+%s%s+%s%s-%s%s' % (opo, r, av, r, ship, r, bo, r),
        '36个月内新件': '=IF(AND(%s%s<>"",%s%s<%s%s+365*3),"是","否")' % (fdate, r, fdate, r, ddate, r),
        '是否呆滞': '=IF(AND(%s%s=0,%s%s="否"),"是","否")' % (p36, r, new36, r),
        '呆滞数量': '=IF(%s%s="是",%s%s,0)' % (dull, r, av, r),
        '是否过剩': '=IF(AND(%s%s>0,%s%s>36,%s%s="否",%s%s="否"),"是","否")' % (
            p36, r, C['可用月数'], r, buy, r, act, r),
        '过剩数量': '=IF(%s%s="是",MAX(%s%s-%s%s,0),0)' % (ex, r, av, r, p36, r),
        '库存标签': '=IF(%s%s="是","呆滞",IF(%s%s="是","过剩","正常"))' % (dull, r, ex, r),
        '预期库存预警': '=IF(%s%s<%s%s,"低库存预警",IF(%s%s>%s%s,"高库存预警","预期库存正常"))' % (
            exp, r, C['最新件订购点'], r, exp, r, C['最新件目标库存'], r),
        '可用预警': '=IF(%s%s<%s%s,"低库存预警",IF(%s%s>%s%s,"高库存预警","预期库存正常"))' % (
            av, r, C['最新件订购点'], r, av, r, C['最新件目标库存'], r),
        '呆滞库存金额': '=ROUND(%s%s*%s%s,2)' % (C['入库单价'], r, C['呆滞数量'], r),
    }


def make_row(vals):
    row = blank()
    for name, v in vals.items():
        setc(row, name, v)
    return row


def annual_vals(base):
    return {'过去第%d年需求' % i: (v if base else 0) for i, v in enumerate(ANNUAL_LR062541, 1)}


V3 = {
    '数据日期': '=DATE(2026,7,4)', '仓库': 'CJDC', '采购组织': 'CJLR', '配件号': 'LR062541',
    '通用件号': 'W712632S300', '基础件号': '(W712632', '配件名称': '密封环',
    '最新替代件号': 'LR062541', '车型': 'L550', '停产时间': '', '有效保有量': 1280,
    '过去3个月月均销量': 10.00, '过去6个月月均销量': 9.00, '过去12个月月均销量': 8.00,
    '未来10年总需求': 800, '过去12个月需求': 120, '过去36个月需求': 150,
    '全网未交订单数量': 40, '全网可用库存数量': "='%s'!$B$25" % S1,
    '全网库间在途数量': 50, '全网缺货数量': 10,
    '预期库存月数': "='%s'!$D$43" % S1, '预期库存天数': "='%s'!$B$43" % S1,
    '可用月数': "='%s'!$D$42" % S1, '可用天数': "='%s'!$B$42" % S1,
    '预计最快到货日期': '=DATE(2026,7,20)', '预计最快到货数量': '=%s3' % C['全网未交订单数量'],
    '最新件目标库存': 300, '最新件订购点': 200, '最新件最高风控线': 600, '最新件最低风控线': 100,
    '是否有活动': '否', '是否一次买断': '否', '最小订购量': 50, '入库单价': 0.45,
}
V3.update(annual_vals(True))
V3.update(common_formulas(3))
V3['标签说明'] = '=IF(AND($A$7=%s3,$B$7<>"",$D$7=3),$B$7,%s)' % (C['配件号'], tag_formula(3, 30)[1:])

V4 = {
    '数据日期': '=DATE(2026,7,4)', '仓库': 'CJDC', '采购组织': 'CJLR', '配件号': 'LR071494',
    '通用件号': '5H2219G437CA', '基础件号': '(19G437', '配件名称': '车身密封贴片',
    '最新替代件号': 'LR071494', '车型': 'L538', '停产时间': '', '有效保有量': 640,
    '过去3个月月均销量': 0.00, '过去6个月月均销量': 0.00, '过去12个月月均销量': 0.00,
    '未来10年总需求': 0, '过去12个月需求': 0, '过去36个月需求': 0,
    '全网未交订单数量': 0, '全网可用库存数量': 100,
    '全网库间在途数量': 10, '全网缺货数量': 0,
    '预期库存月数': -1, '预期库存天数': -1, '可用月数': -1, '可用天数': -1,
    '预计最快到货日期': '', '预计最快到货数量': 0,
    '最新件目标库存': 300, '最新件订购点': 200, '最新件最高风控线': 600, '最新件最低风控线': 100,
    '是否有活动': '否', '是否一次买断': '否', '最小订购量': 50, '入库单价': 0.27,
}
V4.update(annual_vals(False))
V4.update(common_formulas(4))
V4['36个月内新件'] = '否'
V4['标签说明'] = '=IF(AND($A$7=%s4,$B$7<>"",$D$7=4),$B$7,%s)' % (C['配件号'], tag_formula(4, 0)[1:])

V5 = {
    '数据日期': '=DATE(2026,7,4)', '仓库': 'CJDC', '采购组织': 'CJLR', '配件号': 'LR062541',
    '通用件号': 'W712632S300', '基础件号': '(W712632', '配件名称': '密封环',
    '最新替代件号': 'LR062541', '车型': 'L550', '停产时间': '', '有效保有量': 1280,
    '过去3个月月均销量': 10.00, '过去6个月月均销量': 9.00, '过去12个月月均销量': 8.00,
    '未来10年总需求': 800, '过去12个月需求': 120, '过去36个月需求': 150,
    '全网未交订单数量': 5, '全网可用库存数量': "='%s'!$B$3" % S1,
    '全网库间在途数量': 0, '全网缺货数量': 0,
    '预期库存月数': "='%s'!$D$21" % S1, '预期库存天数': "='%s'!$B$21" % S1,
    '可用月数': "='%s'!$D$20" % S1, '可用天数': "='%s'!$B$20" % S1,
    '预计最快到货日期': '=DATE(2026,7,20)', '预计最快到货数量': '=%s5' % C['全网未交订单数量'],
    '最新件目标库存': 300, '最新件订购点': 200, '最新件最高风控线': 600, '最新件最低风控线': 100,
    '是否有活动': '否', '是否一次买断': '否', '最小订购量': 50, '入库单价': 0.45,
}
V5.update(annual_vals(True))
V5.update(common_formulas(5))
V5['标签说明'] = '=IF(AND($A$7=%s5,$B$7<>"",$D$7=5),$B$7,%s)' % (C['配件号'], tag_formula(5, 30)[1:])

t1 = blank(); setc(t1, HEADERS[0], '【全网报表最终字段实例 · 57 列全中文】仓网 CJDC；计算日期 2026/07/04；'
                   '「过去10年需求」拆为过去第1年(2025)~过去第10年(2016)逐年展示；第3行案例二（跨多年用光/过剩/过去36个月有需求），'
                   '第4行呆滞（-1），第5行案例一（当年用光＋手工标签说明 X540未量产）')
t2 = blank()
for name in HEADERS:
    setc(t2, name, name)
t6 = blank(); setc(t6, HEADERS[0], '报表扩展信息手工维护输入（配件号 / 手工库存标签 / 入库单价 / 适用行号）')
t7 = blank()
setc(t7, HEADERS[0], 'LR062541'); setc(t7, HEADERS[1], 'X540未量产'); setc(t7, HEADERS[2], 0.45); setc(t7, HEADERS[3], 5)
rows2 = [t1, t2, make_row(V3), make_row(V4), make_row(V5), t6, t7]

# 解合并
info = cli(['sheets', '+sheet-info', '--spreadsheet-token', TK, '--sheet-id', S2, '--as', 'user'])
for mg in (info.get('data') or {}).get('merged_cells') or []:
    d = cli(['sheets', '+cells-unmerge', '--spreadsheet-token', TK, '--sheet-id', S2, '--range', mg['range'], '--yes'])
    assert d.get('ok'), (S2, 'unmerge', mg, d)
    print('UNMERGE', mg['range'])

d = cli(['sheets', '+cells-clear', '--spreadsheet-token', TK, '--sheet-id', S2,
         '--range', 'A1:CZ60', '--scope', 'all', '--yes'])
assert d.get('ok'), ('clear', d)
d = cli(['sheets', '+cells-set', '--spreadsheet-token', TK, '--sheet-id', S2,
         '--range', 'A1:%s7' % LAST, '--cells', '-'], stdin=json.dumps(rows2, ensure_ascii=False))
assert d.get('ok'), ('write', d)
print('WRITE', 'A1:%s7' % LAST, 'OK')

styles = {'styles': [{'name': S2,
                      'cell_merges': [{'range': 'A1:%s1' % LAST}, {'range': 'A6:%s6' % LAST}],
                      'cell_styles': [
                          {'range': 'A1:%s1' % LAST, 'background_color': '#1F4E79', 'font_color': '#FFFFFF',
                           'font_weight': 'bold', 'font_size': 11, 'horizontal_alignment': 'left',
                           'vertical_alignment': 'middle', 'word_wrap': 'overflow'},
                          {'range': 'A2:%s2' % LAST, 'background_color': '#D9E1F2', 'font_weight': 'bold'},
                          {'range': 'A3:%s5' % LAST, 'background_color': '#DDEBF7'},
                          {'range': 'A6:%s7' % LAST, 'background_color': '#FFF2CC'},
                          {'range': '%s3:%s5' % (C['数据日期'], C['数据日期']), 'number_format': 'yyyy/mm/dd'},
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
if cc > 57:
    d = cli(['sheets', '+dim-delete', '--spreadsheet-token', TK, '--sheet-id', S2,
             '--range', '%s:%s' % (Lcol(58), Lcol(cc)), '--yes'])
    assert d.get('ok'), ('dim-delete cols', d)
    print('DIM-DEL', S2, 'cols', '%s:%s' % (Lcol(58), Lcol(cc)))
if rc > 7:
    d = cli(['sheets', '+dim-delete', '--spreadsheet-token', TK, '--sheet-id', S2,
             '--range', '8:%d' % rc, '--yes'])
    assert d.get('ok'), ('dim-delete rows', d)
    print('DIM-DEL', S2, 'rows', '8:%d' % rc)

d = cli(['sheets', '+formula-verify', '--spreadsheet-token', TK, '--sheet-id', S2])
print('FORMULA-VERIFY', json.dumps(d.get('data') or d, ensure_ascii=False)[:600])
