# -*- coding: utf-8 -*-
"""V2 内嵌实例表：双预测源（当年常规＋跨年长周期）、48 列同序、删掉空白行列。"""
import json, subprocess, sys
sys.path.insert(0, r'D:/数策/捷豹路虎项目/PRD迭代3/report')
from _net_v2_content import ROWS

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
TK = 'Wylcsw4jBhgOeYthbCucSxCpnLg'
S1, S2 = 'bct0eJ', '8DXFZl'
HEADERS = [r[0] for r in ROWS]
assert len(HEADERS) == 48


def cli(args, stdin=None):
    r = subprocess.run([NODE, RUNJS] + [str(a) for a in args], input=stdin, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:300]}


def L(n):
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


C = {h: L(i + 1) for i, h in enumerate(HEADERS)}
LAST = L(len(HEADERS))


# ================== Sheet1: 库存深度预测扣减实例（A:M，26 行） ==================
NC = 13


def blank():
    return [{} for _ in range(NC)]


def sv(row, col, v):
    row[idx2(col)] = {'value': v}


def sf(row, col, f):
    row[idx2(col)] = {'formula': f}


r1 = blank(); sv(r1, 'A', '【全网库存深度 · 预测逐月扣减实例（仓网 CJDC，当年常规＋跨年长周期）】黄底=输入，蓝底=公式，绿底=结果；预测合计为 0 时四项记 -1')
r2 = blank()
for col, v in [('A', '配件号'), ('B', 'LR062541'), ('C', '计算日期'), ('D', '=DATE(2026,12,4)'),
               ('E', '全网可用库存数量'), ('F', 200), ('G', '全网预期库存数量'), ('H', 280),
               ('I', '预测来源'), ('J', '常规预测（当年）＋长周期预测（跨年）'), ('K', '仓网'), ('L', 'CJDC')]:
    (sf if isinstance(v, str) and v.startswith('=') else sv)(r2, col, v)
r3 = blank()
sv(r3, 'A', '当年12月常规预测'); sv(r3, 'B', 20)
sv(r3, 'C', '长周期1年预测'); sv(r3, 'D', 132)
sv(r3, 'E', '跨年段月均预测'); sf(r3, 'F', '=D3/12')
sv(r3, 'G', '取数口径'); sv(r3, 'H', '当年取常规预测-配件级结果，跨年取长周期预测结果「1年预测」÷12（人工调整优先）')
r4 = blank(); sv(r4, 'A', '项目')
for k in range(12):
    c = L(2 + k)
    y, mo = (2026, 12 + k) if 12 + k <= 12 else (2027, k)
    sf(r4, c, '=DATE(%d,%d,1)' % (y, mo))
r5 = blank(); sv(r5, 'A', '当月自然天数')
r6 = blank(); sv(r6, 'A', '当月可扣天数')
r7 = blank(); sv(r7, 'A', '全网月度预测')
r8 = blank(); sv(r8, 'A', '单日消耗')
r9 = blank(); sv(r9, 'A', '可用-当月消耗量')
r10 = blank(); sv(r10, 'A', '可用-月末剩余')
r11 = blank(); sv(r11, 'A', '可用-当月实际天数')
r12 = blank(); sv(r12, 'A', '预期-当月消耗量')
r13 = blank(); sv(r13, 'A', '预期-月末剩余')
r14 = blank(); sv(r14, 'A', '预期-当月实际天数')
for k in range(12):
    c = L(2 + k); prev = L(1 + k)
    sf(r5, c, '=DAY(EOMONTH(%s4,0))' % c)
    sf(r6, c, '=B5-DAY($D$2)+1' if k == 0 else '=%s5' % c)
    sf(r7, c, '=IF(%s4<=DATE(YEAR($D$2),12,31),$B$3,$F$3)' % c)
    sf(r8, c, '=IF(%s7=0,0,%s7/%s5)' % (c, c, c))
    sf(r9, c, '=IF($F$2<=0,0,MIN($F$2,B8*B6))' if k == 0 else '=IF(%s10<=0,0,MIN(%s10,%s8*%s6))' % (prev, prev, c, c))
    sf(r10, c, '=$F$2-B9' if k == 0 else '=%s10-%s9' % (prev, c))
    sf(r11, c, '=IF(B8=0,0,IF($F$2<=B8*B6,$F$2/B8,B6))' if k == 0 else '=IF(%s8=0,0,IF(%s10<=%s8*%s6,%s10/%s8,%s6))' % (c, prev, c, c, prev, c, c))
    sf(r12, c, '=IF($H$2<=0,0,MIN($H$2,B8*B6))' if k == 0 else '=IF(%s13<=0,0,MIN(%s13,%s8*%s6))' % (prev, prev, c, c))
    sf(r13, c, '=$H$2-B12' if k == 0 else '=%s13-%s12' % (prev, c))
    sf(r14, c, '=IF(B8=0,0,IF($H$2<=B8*B6,$H$2/B8,B6))' if k == 0 else '=IF(%s8=0,0,IF(%s13<=%s8*%s6,%s13/%s8,%s6))' % (c, prev, c, c, prev, c, c))
r15 = blank()
r16 = blank(); sv(r16, 'A', '汇总'); sv(r16, 'B', '数值'); sv(r16, 'C', '说明')
SUMROWS = [
    ('12个月预测合计', '=SUM(B7:M7)', '为 0 时四项记 -1'),
    ('可用-12月末剩余', '=M10', ''),
    ('预期-12月末剩余', '=M13', ''),
    ('延续月预测', '=IF(B17=0,0,IFERROR(LOOKUP(2,1/(B7:M7>0),B7:M7),0))', '沿用跨年段月均预测'),
    ('可用-延续扣减天数', '=IF(B17=0,0,IF(B18<=0,0,IF(B20<=0,0,B18/(B20/30))))', '12月末剩余 ÷（延续月预测÷30）'),
    ('预期-延续扣减天数', '=IF(B17=0,0,IF(B19<=0,0,IF(B20<=0,0,B19/(B20/30))))', ''),
    ('可用天数', '=IF(B17=0,-1,ROUND(SUM(B11:M11)+B21,2))', '保留2位小数'),
    ('可用月数', '=IF(B23=-1,-1,ROUND(B23/30,2))', '天数÷30，保留2位小数'),
    ('预期库存天数', '=IF(B17=0,-1,ROUND(SUM(B14:M14)+B22,2))', '保留2位小数'),
    ('预期库存月数', '=IF(B25=-1,-1,ROUND(B25/30,2))', '天数÷30，保留2位小数'),
]
rows1 = [r1, r2, r3, r4, r5, r6, r7, r8, r9, r10, r11, r12, r13, r14, r15, r16]
for label, f, note in SUMROWS:
    r = blank(); sv(r, 'A', label); sf(r, 'B', f); sv(r, 'C', note); rows1.append(r)
assert len(rows1) == 26

# ================== Sheet2: 全网报表字段实例（48 列 × 4 行） ==================
def blank2():
    return [{} for _ in range(len(HEADERS))]


def set2(row, name, v, isf=False):
    row[idx2(C[name])] = ({'formula': v} if isf else {'value': v})


def g(name):
    return C[name]


t1 = blank2()
set2(t1, HEADERS[0],
     '【全网报表最终字段实例 · 48 列】黄底=输入，蓝底=公式；仓网 CJDC；案例1 LR062541（当年常规＋跨年长周期预测），案例2 LR071494（12个月预测合计为0，库存深度四项记-1）')
t2 = blank2()
for name in HEADERS:
    set2(t2, name, name)


def tag_formula(row_no, prev12):
    r = str(row_no)
    p = g('库存标签') + r
    rep = g('最新替代件号') + r
    part = g('配件号') + r
    q36 = g('过去36个月需求') + r
    q12 = g('过去12个月需求') + r
    moq = g('MOQ') + r
    av = g('全网可用库存数量') + r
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
    p12 = g('过去12个月需求'); p36 = g('过去36个月需求')
    p3 = g('过去3个月月均销量'); p6 = g('过去6个月月均销量'); p12m = g('过去12个月月均销量')
    opo = g('全网open_po数量'); av = g('全网可用库存数量'); ship = g('全网库间在途数量'); bo = g('全网缺货数量')
    exp = g('全网预期库存数量'); fdate = g('预计最快到货日期'); ddate = g('数据日期')
    new36 = g('36个月内新件'); dull = g('是否呆滞'); ex = g('是否过剩')
    act = g('是否有活动'); buy = g('是否一次买断')
    return {
        '过去1年加权月均销量': '=ROUND(0.5*%s%s+0.3*%s%s+0.2*%s%s,2)' % (p3, r, p6, r, p12m, r),
        '全网预期库存数量': '=%s%s+%s%s+%s%s-%s%s' % (opo, r, av, r, ship, r, bo, r),
        '36个月内新件': '=IF(AND(%s%s<>"",%s%s<%s%s+365*3),"是","否")' % (fdate, r, fdate, r, ddate, r),
        '是否呆滞': '=IF(AND(%s%s=0,%s%s="否"),"是","否")' % (p36, r, new36, r),
        '呆滞数量': '=IF(%s%s="是",%s%s,0)' % (dull, r, av, r),
        '是否过剩': '=IF(AND(%s%s>0,%s%s>12,%s%s="否",%s%s="否"),"是","否")' % (
            p12, r, g('可用月数'), r, buy, r, act, r),
        '过剩数量': '=IF(%s%s="是",MAX(%s%s-%s%s,0),0)' % (ex, r, av, r, p12, r),
        '库存标签': '=IF(%s%s="是","呆滞",IF(%s%s="是","过剩","正常"))' % (dull, r, ex, r),
        '预期库存预警': '=IF(%s%s<%s%s,"低库存预警",IF(%s%s>%s%s,"高库存预警","预期库存正常"))' % (
            exp, r, g('最新件订购点'), r, exp, r, g('最新件目标库存'), r),
        '可用预警': '=IF(%s%s<%s%s,"低库存预警",IF(%s%s>%s%s,"高库存预警","预期库存正常"))' % (
            av, r, g('最新件订购点'), r, av, r, g('最新件目标库存'), r),
        'Total Obs Value': '=ROUND(%s%s*%s%s,2)' % (g('入库单价（Cost）'), r, g('呆滞数量'), r),
    }


def make_row(no, vals):
    row = blank2()
    for name, v in vals.items():
        set2(row, name, v, isinstance(v, str) and v.startswith('='))
    return row


V3 = {
    '数据日期': '=DATE(2026,12,4)', '仓库': 'CJDC', '采购组织': 'CJLR', '配件号': 'LR062541',
    '通用件号': 'W712632S300', 'BASE': '(W712632', '配件名称': '密封环',
    '最新替代件号': 'LR062541', '车型': 'L550', '停产时间': '', '有效carparc': 1280,
    '过去3个月月均销量': 10.00, '过去6个月月均销量': 9.00, '过去12个月月均销量': 8.00,
    '过去10年需求': 1200, '未来10年总需求': 800, '过去12个月需求': 120, '过去36个月需求': 300,
    '全网open_po数量': 40, '全网可用库存数量': "='%s'!$F$2" % S1,
    '全网库间在途数量': 50, '全网缺货数量': 10,
    '预期库存月数': "='%s'!$B$26" % S1, '预期库存天数': "='%s'!$B$25" % S1,
    '可用月数': "='%s'!$B$24" % S1, '可用天数': "='%s'!$B$23" % S1,
    '预计最快到货日期': '=DATE(2026,12,20)', '预计最快到货数量': '=%s3' % g('全网open_po数量'),
    '最新件目标库存': 300, '最新件订购点': 200, '最新件最高风控线': 600, '最新件最低风控线': 100,
    '是否有活动': '否', '是否一次买断': '否', 'MOQ': 50, '入库单价（Cost）': 0.45,
}
V3.update(common_formulas(3))
V3['标签说明'] = tag_formula(3, 150)

V4 = {
    '数据日期': '=DATE(2026,12,4)', '仓库': 'CJDC', '采购组织': 'CJLR', '配件号': 'LR071494',
    '通用件号': '5H2219G437CA', 'BASE': '(19G437', '配件名称': '车身密封贴片',
    '最新替代件号': 'LR071494', '车型': 'L538', '停产时间': '', '有效carparc': 640,
    '过去3个月月均销量': 0.00, '过去6个月月均销量': 0.00, '过去12个月月均销量': 0.00,
    '过去10年需求': 0, '未来10年总需求': 0, '过去12个月需求': 0, '过去36个月需求': 0,
    '全网open_po数量': 0, '全网可用库存数量': 100,
    '全网库间在途数量': 10, '全网缺货数量': 0,
    '预期库存月数': -1, '预期库存天数': -1, '可用月数': -1, '可用天数': -1,
    '预计最快到货日期': '', '预计最快到货数量': 0,
    '最新件目标库存': 300, '最新件订购点': 200, '最新件最高风控线': 600, '最新件最低风控线': 100,
    '是否有活动': '否', '是否一次买断': '否', 'MOQ': 50, '入库单价（Cost）': 0.27,
}
V4.update(common_formulas(4))
V4['36个月内新件'] = '否'
V4['标签说明'] = tag_formula(4, 0)

rows2 = [t1, t2, make_row(3, V3), make_row(4, V4)]

for sid, rng, data, tag in [(S1, 'A1:M26', rows1, 'S1'), (S2, 'A1:%s4' % LAST, rows2, 'S2')]:
    d = cli(['sheets', '+cells-clear', '--spreadsheet-token', TK, '--sheet-id', sid,
             '--range', 'A1:CZ60', '--scope', 'all', '--yes'])
    assert d.get('ok'), (tag, 'clear', d)
    d = cli(['sheets', '+cells-set', '--spreadsheet-token', TK, '--sheet-id', sid,
             '--range', rng, '--cells', '-'], stdin=json.dumps(data, ensure_ascii=False))
    assert d.get('ok'), (tag, 'write', d)
    print(tag, 'clear+write OK')

s1_styles = {'styles': [{'name': S1, 'cell_styles': [
    {'range': 'A1:M1', 'background_color': '#1F4E79', 'font_color': '#FFFFFF', 'font_weight': 'bold', 'font_size': 12},
    {'range': 'A2:L2', 'background_color': '#F2F2F2', 'font_weight': 'bold'},
    {'range': 'A3:H3', 'background_color': '#FFF2CC'},
    {'range': 'B3', 'background_color': '#FFF2CC'}, {'range': 'D3', 'background_color': '#FFF2CC'},
    {'range': 'F3', 'background_color': '#DDEBF7'},
    {'range': 'A4:M6', 'background_color': '#D9E1F2', 'font_weight': 'bold'},
    {'range': 'B2', 'background_color': '#FFF2CC'}, {'range': 'F2', 'background_color': '#FFF2CC'},
    {'range': 'H2', 'background_color': '#FFF2CC'}, {'range': 'L2', 'background_color': '#FFF2CC'},
    {'range': 'B7:M7', 'background_color': '#FFF2CC'},
    {'range': 'B4:M4', 'number_format': 'yyyy"年"m"月"'},
    {'range': 'B5:M6', 'number_format': '0'},
    {'range': 'B8:M14', 'background_color': '#DDEBF7'},
    {'range': 'A16:C16', 'background_color': '#D9E1F2', 'font_weight': 'bold'},
    {'range': 'B17:B26', 'background_color': '#DDEBF7'},
    {'range': 'B23:B26', 'background_color': '#E2EFDA', 'font_weight': 'bold'},
    {'range': 'D2', 'number_format': 'yyyy/mm/dd'},
    {'range': 'B17:B26', 'number_format': '0.00'},
    {'range': 'B7:M14', 'number_format': '0.00'},
], 'col_sizes': [{'range': 'A:A', 'size': 170}, {'range': 'B:M', 'size': 92}]}]}
s2_styles = {'styles': [{'name': S2, 'cell_styles': [
    {'range': 'A1:%s1' % LAST, 'background_color': '#1F4E79', 'font_color': '#FFFFFF', 'font_weight': 'bold', 'font_size': 12},
    {'range': 'A2:%s2' % LAST, 'background_color': '#D9E1F2', 'font_weight': 'bold'},
    {'range': 'A3:%s4' % LAST, 'background_color': '#DDEBF7'},
    {'range': '%s3:%s4' % (g('数据日期'), g('数据日期')), 'number_format': 'yyyy/mm/dd'},
    {'range': '%s3:%s4' % (g('预计最快到货日期'), g('预计最快到货日期')), 'number_format': 'yyyy/mm/dd'},
    {'range': '%s3:%s4' % (g('预期库存月数'), g('可用天数')), 'number_format': '0.00'},
    {'range': '%s3:%s4' % (g('入库单价（Cost）'), g('Total Obs Value')), 'number_format': '0.00'},
], 'col_sizes': [{'range': 'A:A', 'size': 130}, {'range': 'B:%s' % LAST, 'size': 110}]}]}
for st in [s1_styles, s2_styles]:
    d = cli(['sheets', '+styles-put', '--spreadsheet-token', TK, '--styles', '-'],
            stdin=json.dumps(st, ensure_ascii=False))
    assert d.get('ok'), (st['styles'][0]['name'], d)
    print('STYLES', st['styles'][0]['name'], 'OK')

# 裁掉多余空白行列（末行数据+0、末列数据+0）
info = cli(['sheets', '+workbook-info', '--spreadsheet-token', TK, '--as', 'user'])
dims = {s['sheet_id']: (s['row_count'], s['column_count']) for s in info['data']['sheets']}
print('BEFORE DIMS', dims)
plan = [(S1, 26, 13), (S2, 4, 48)]
for sid, last_row, last_col in plan:
    rc, cc = dims[sid]
    if rc > last_row:
        d = cli(['sheets', '+dim-delete', '--spreadsheet-token', TK, '--sheet-id', sid,
                 '--range', '%d:%d' % (last_row + 1, rc), '--yes'])
        assert d.get('ok'), (sid, 'rows', d)
        print('DIM-DEL', sid, 'rows', '%d:%d' % (last_row + 1, rc))
    if cc > last_col:
        d = cli(['sheets', '+dim-delete', '--spreadsheet-token', TK, '--sheet-id', sid,
                 '--range', '%s:%s' % (L(last_col + 1), L(cc)), '--yes'])
        assert d.get('ok'), (sid, 'cols', d)
        print('DIM-DEL', sid, 'cols', '%s:%s' % (L(last_col + 1), L(cc)))
info = cli(['sheets', '+workbook-info', '--spreadsheet-token', TK, '--as', 'user'])
print('AFTER DIMS', [(s['sheet_id'], s['row_count'], s['column_count']) for s in info['data']['sheets']])

# 公式校验 + 回读
for sid, rng, tag in [(S1, 'A1:M26', 'S1'), (S2, 'A1:%s4' % LAST, 'S2')]:
    d = cli(['sheets', '+formula-verify', '--spreadsheet-token', TK, '--sheet-id', sid, '--range', rng])
    print(tag, 'VERIFY', d.get('ok'), d.get('data', {}).get('status'),
          'errors=', d.get('data', {}).get('total_errors'), str(d.get('data', {}).get('error_summary', ''))[:300])
    assert d.get('ok') and d.get('data', {}).get('total_errors') == 0, d

d = cli(['sheets', '+cells-get', '--spreadsheet-token', TK, '--sheet-id', S1, '--range', 'A17:B26',
         '--include', 'value', '--max-chars', '0'])
for row in d['data']['ranges'][0]['cells']:
    print('  S1', row[0].get('value'), '=', row[1].get('value'))
d = cli(['sheets', '+cells-get', '--spreadsheet-token', TK, '--sheet-id', S2, '--range', 'A3:%s4' % LAST,
         '--include', 'value', '--max-chars', '0'])
picks = ['仓库', '配件号', '预期库存月数', '预期库存天数', '可用月数', '可用天数',
         '是否呆滞', '呆滞数量', '是否过剩', '过剩数量', '库存标签', '标签说明', 'Total Obs Value']
for ri, row in enumerate(d['data']['ranges'][0]['cells']):
    print('  S2 R%d' % (ri + 3), {k: row[idx2(C[k])].get('value') for k in picks})
