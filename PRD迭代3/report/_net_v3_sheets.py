# -*- coding: utf-8 -*-
"""V3 内嵌实例表：3.3.2 双案例分段库存深度（bct0eJ）＋ 3.6 48列全中文报表实例（8DXFZl），无空白行列。"""
import json, subprocess, sys
sys.path.insert(0, r'D:/数策/捷豹路虎项目/PRD迭代3/report')
from _net_v3_content import ROWS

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
LAST = Lcol(len(HEADERS))

# ============== Sheet1: 双案例分段库存深度（A:M，38 行 × 13 列） ==============
NC = 13


def blank(n=NC):
    return [{} for _ in range(n)]


def sv(row, col, v):
    row[idx2(col)] = {'value': v}


def sf(row, col, f):
    row[idx2(col)] = {'formula': f}


rows1 = []
r1 = blank(); sv(r1, 'A', '【全网库存深度 · 当年＋未来9年分段扣减实例】仓网 CJDC，计算日期 2026/12/04；黄底=输入，蓝底=公式，绿底=结果')
rows1.append(r1)

r2 = blank()
for col, v in [('A', '案例一（当年用光）'), ('B', 'LR062541'), ('C', '=DATE(2026,12,4)'),
               ('D', 10), ('E', 15), ('F', 20), ('G', 'CJDC'),
               ('H', '长周期1~9年预测见 C4:C12；案例一当年段即用光')]:
    (sf if isinstance(v, str) and v.startswith('=') else sv)(r2, col, v)
rows1.append(r2)

r3 = blank()
for col, v in [('A', '案例二（跨多年用光）'), ('B', 'LR062541'), ('C', '=DATE(2026,12,4)'),
               ('D', 200), ('E', 280), ('F', 20), ('G', 'CJDC'),
               ('H', '长周期1~9年预测见 C4:C12；案例二跨 2026/2027/2028 年用光（可用）')]:
    (sf if isinstance(v, str) and v.startswith('=') else sv)(r3, col, v)
rows1.append(r3)

r4 = blank(); sv(r4, 'A', '未来年序'); sv(r4, 'B', '年份'); sv(r4, 'C', '长周期年预测'); sv(r4, 'D', '月均预测'); sv(r4, 'E', '当年自然天数'); sv(r4, 'F', '单日消耗量')
rows1.append(r4)
for k in range(1, 10):
    rr = blank()
    sv(rr, 'A', k); sv(rr, 'B', 2026 + k); sv(rr, 'C', 120)
    sf(rr, 'D', '=C%d/12' % (4 + k))
    sf(rr, 'E', '=DATE(B%d+1,1,1)-DATE(B%d,1,1)' % (4 + k, 4 + k))
    sf(rr, 'F', '=IF(E%d=0,0,C%d/E%d)' % (4 + k, 4 + k, 4 + k))
    rows1.append(rr)  # rows 5..13

SEG_HDR = ['库存段', '年份', '段预测', '段可扣天数', '单日消耗', '可用期初', '可用消耗', '可用实际天数',
           '可用期末', '预期期初', '预期消耗', '预期实际天数', '预期期末']


def seg_rows(start_row, param_row, title):
    """生成 10 个段（当年剩余＋未来 9 年）的完整扣减行。"""
    hd = blank()
    for i, h in enumerate(SEG_HDR):
        sv(hd, Lcol(i + 1), h)
    out = [hd]
    # 当年段
    r = blank()
    sv(r, 'A', '当年剩余（2026/12 常规预测）'); sv(r, 'B', 2026)
    sf(r, 'C', '=$F$%d' % param_row)
    sf(r, 'D', '=DAY(EOMONTH(DATE(YEAR($C$%d),MONTH($C$%d),1),0))-DAY($C$%d)+1' % (param_row, param_row, param_row))
    sf(r, 'E', '=IF(D%d=0,0,C%d/DAY(EOMONTH(DATE(YEAR($C$%d),MONTH($C$%d),1),0)))' % (start_row, start_row, param_row, param_row))
    sf(r, 'F', '=$D$%d' % param_row)
    for col in ['G', 'H', 'I', 'J', 'K', 'L', 'M']:
        pass
    sf(r, 'G', '=IF(F%d<=0,0,MIN(F%d,E%d*D%d))' % (start_row, start_row, start_row, start_row))
    sf(r, 'H', '=IF(E%d=0,0,IF(F%d<=E%d*D%d,F%d/E%d,D%d))' % (start_row, start_row, start_row, start_row, start_row, start_row, start_row))
    sf(r, 'I', '=F%d-G%d' % (start_row, start_row))
    sf(r, 'J', '=$E$%d' % param_row)
    sf(r, 'K', '=IF(J%d<=0,0,MIN(J%d,E%d*D%d))' % (start_row, start_row, start_row, start_row))
    sf(r, 'L', '=IF(E%d=0,0,IF(J%d<=E%d*D%d,J%d/E%d,D%d))' % (start_row, start_row, start_row, start_row, start_row, start_row, start_row))
    sf(r, 'M', '=J%d-K%d' % (start_row, start_row))
    out.append(r)
    # 未来 9 年段
    for k in range(1, 10):
        cur = start_row + k
        prev = cur - 1
        lr = 3 + k  # 长周期预测行 4..12 在 1-based 中为 4+k => 索引 3+k
        rr = blank()
        sv(rr, 'A', '未来第%d年（%d年预测）' % (k, 2026 + k)); sv(rr, 'B', 2026 + k)
        sf(rr, 'C', '=$C$%d' % (lr + 1))
        sf(rr, 'D', '=$E$%d' % (lr + 1))
        sf(rr, 'E', '=$F$%d' % (lr + 1))
        sf(rr, 'F', '=I%d' % prev)
        sf(rr, 'G', '=IF(F%d<=0,0,MIN(F%d,E%d*D%d))' % (cur, cur, cur, cur))
        sf(rr, 'H', '=IF(E%d=0,0,IF(F%d<=E%d*D%d,F%d/E%d,D%d))' % (cur, cur, cur, cur, cur, cur, cur))
        sf(rr, 'I', '=F%d-G%d' % (cur, cur))
        sf(rr, 'J', '=M%d' % prev)
        sf(rr, 'K', '=IF(J%d<=0,0,MIN(J%d,E%d*D%d))' % (cur, cur, cur, cur))
        sf(rr, 'L', '=IF(E%d=0,0,IF(J%d<=E%d*D%d,J%d/E%d,D%d))' % (cur, cur, cur, cur, cur, cur, cur))
        sf(rr, 'M', '=J%d-K%d' % (cur, cur))
        out.append(rr)
    assert len(out) == 11
    return out


# 案例一分段表：表头 row14, 段 15..24
for r in seg_rows(15, 2, '案例一'):
    rows1.append(r)
# 案例二分段表：表头 row25, 段 26..35
for r in seg_rows(26, 3, '案例二'):
    rows1.append(r)

r36 = blank(); sv(r36, 'A', '汇总'); sv(r36, 'B', '可用天数'); sv(r36, 'C', '可用月数'); sv(r36, 'D', '预期库存天数'); sv(r36, 'E', '预期库存月数'); sv(r36, 'F', '说明'); rows1.append(r36)
r37 = blank()
sv(r37, 'A', '案例一（当年用光）')
sf(r37, 'B', '=ROUND(SUM(H15:H24),2)'); sf(r37, 'C', '=ROUND(B37/30,2)')
sf(r37, 'D', '=ROUND(SUM(L15:L24),2)'); sf(r37, 'E', '=ROUND(D37/30,2)')
sv(r37, 'F', '当年12月段即用光')
rows1.append(r37)
r38 = blank()
sv(r38, 'A', '案例二（跨多年用光）')
sf(r38, 'B', '=ROUND(SUM(H26:H35),2)'); sf(r38, 'C', '=ROUND(B38/30,2)')
sf(r38, 'D', '=ROUND(SUM(L26:L35),2)'); sf(r38, 'E', '=ROUND(D38/30,2)')
sv(r38, 'F', '可用跨至2028年、预期跨至2029年')
rows1.append(r38)
assert len(rows1) == 38

# ============== Sheet2: 48 列全中文报表实例（48 列 × 7 行） ==============
def blank2():
    return [{} for _ in range(len(HEADERS))]


def set2(row, name, v):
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
    p12 = C['过去12个月需求']; p36 = C['过去36个月需求']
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
        '是否过剩': '=IF(AND(%s%s>0,%s%s>12,%s%s="否",%s%s="否"),"是","否")' % (
            p36, r, C['可用月数'], r, buy, r, act, r),
        '过剩数量': '=IF(%s%s="是",MAX(%s%s-%s%s,0),0)' % (ex, r, av, r, p36, r),
        '库存标签': ('=IF(AND($A$7=%s%s,$B$7<>"",$D$7=%s),$B$7,IF(%s%s="是","呆滞",IF(%s%s="是","过剩","正常")))' % (
            C['配件号'], r, r, dull, r, ex, r)),
        '预期库存预警': '=IF(%s%s<%s%s,"低库存预警",IF(%s%s>%s%s,"高库存预警","预期库存正常"))' % (
            exp, r, C['最新件订购点'], r, exp, r, C['最新件目标库存'], r),
        '可用预警': '=IF(%s%s<%s%s,"低库存预警",IF(%s%s>%s%s,"高库存预警","预期库存正常"))' % (
            av, r, C['最新件订购点'], r, av, r, C['最新件目标库存'], r),
        '呆滞库存金额': '=ROUND(%s%s*%s%s,2)' % (C['入库单价'], r, C['呆滞数量'], r),
    }


def make_row(no, vals):
    row = blank2()
    for name, v in vals.items():
        set2(row, name, v)
    return row


# 案例二 LR062541（跨多年用光、过剩）
V3 = {
    '数据日期': '=DATE(2026,12,4)', '仓库': 'CJDC', '采购组织': 'CJLR', '配件号': 'LR062541',
    '通用件号': 'W712632S300', '基础件号': '(W712632', '配件名称': '密封环',
    '最新替代件号': 'LR062541', '车型': 'L550', '停产时间': '', '有效保有量': 1280,
    '过去3个月月均销量': 10.00, '过去6个月月均销量': 9.00, '过去12个月月均销量': 8.00,
    '过去10年需求': 1200, '未来10年总需求': 800, '过去12个月需求': 120, '过去36个月需求': 150,
    '全网未交订单数量': 40, '全网可用库存数量': "='%s'!$D$3" % S1,
    '全网库间在途数量': 50, '全网缺货数量': 10,
    '预期库存月数': "='%s'!$E$38" % S1, '预期库存天数': "='%s'!$D$38" % S1,
    '可用月数': "='%s'!$C$38" % S1, '可用天数': "='%s'!$B$38" % S1,
    '预计最快到货日期': '=DATE(2026,12,20)', '预计最快到货数量': '=%s3' % C['全网未交订单数量'],
    '最新件目标库存': 300, '最新件订购点': 200, '最新件最高风控线': 600, '最新件最低风控线': 100,
    '是否有活动': '否', '是否一次买断': '否', '最小订购量': 50, '入库单价': 0.45,
}
V3.update(common_formulas(3))
V3['标签说明'] = '=IF(AND($A$7=%s3,$B$7<>"",$D$7=3),"手工维护",%s)' % (C['配件号'], tag_formula(3, 30)[1:])

# 案例 LR071494（呆滞，预测合计＝0，四项 -1）
V4 = {
    '数据日期': '=DATE(2026,12,4)', '仓库': 'CJDC', '采购组织': 'CJLR', '配件号': 'LR071494',
    '通用件号': '5H2219G437CA', '基础件号': '(19G437', '配件名称': '车身密封贴片',
    '最新替代件号': 'LR071494', '车型': 'L538', '停产时间': '', '有效保有量': 640,
    '过去3个月月均销量': 0.00, '过去6个月月均销量': 0.00, '过去12个月月均销量': 0.00,
    '过去10年需求': 0, '未来10年总需求': 0, '过去12个月需求': 0, '过去36个月需求': 0,
    '全网未交订单数量': 0, '全网可用库存数量': 100,
    '全网库间在途数量': 10, '全网缺货数量': 0,
    '预期库存月数': -1, '预期库存天数': -1, '可用月数': -1, '可用天数': -1,
    '预计最快到货日期': '', '预计最快到货数量': 0,
    '最新件目标库存': 300, '最新件订购点': 200, '最新件最高风控线': 600, '最新件最低风控线': 100,
    '是否有活动': '否', '是否一次买断': '否', '最小订购量': 50, '入库单价': 0.27,
}
V4.update(common_formulas(4))
V4['36个月内新件'] = '否'
V4['标签说明'] = '=IF(AND($A$7=%s4,$B$7<>"",$D$7=4),"手工维护",%s)' % (C['配件号'], tag_formula(4, 0)[1:])

# 案例一 LR062541（当年用光＋手工库存标签覆盖系统标签）
V5 = {
    '数据日期': '=DATE(2026,12,4)', '仓库': 'CJDC', '采购组织': 'CJLR', '配件号': 'LR062541',
    '通用件号': 'W712632S300', '基础件号': '(W712632', '配件名称': '密封环',
    '最新替代件号': 'LR062541', '车型': 'L550', '停产时间': '', '有效保有量': 1280,
    '过去3个月月均销量': 10.00, '过去6个月月均销量': 9.00, '过去12个月月均销量': 8.00,
    '过去10年需求': 1200, '未来10年总需求': 800, '过去12个月需求': 120, '过去36个月需求': 150,
    '全网未交订单数量': 5, '全网可用库存数量': "='%s'!$D$2" % S1,
    '全网库间在途数量': 0, '全网缺货数量': 0,
    '预期库存月数': "='%s'!$E$37" % S1, '预期库存天数': "='%s'!$D$37" % S1,
    '可用月数': "='%s'!$C$37" % S1, '可用天数': "='%s'!$B$37" % S1,
    '预计最快到货日期': '=DATE(2026,12,20)', '预计最快到货数量': '=%s5' % C['全网未交订单数量'],
    '最新件目标库存': 300, '最新件订购点': 200, '最新件最高风控线': 600, '最新件最低风控线': 100,
    '是否有活动': '否', '是否一次买断': '否', '最小订购量': 50, '入库单价': 0.45,
}
V5.update(common_formulas(5))
V5['标签说明'] = '=IF(AND($A$7=%s5,$B$7<>"",$D$7=5),"手工维护",%s)' % (C['配件号'], tag_formula(5, 30)[1:])

t1 = blank2(); set2(t1, HEADERS[0], '【全网报表最终字段实例 · 48 列全中文】仓网 CJDC；第3行案例二（跨多年用光/过剩/过去36个月需求），第4行呆滞（-1），第5行案例一（当年用光＋手工库存标签 X540未量产）')
t2 = blank2()
for name in HEADERS:
    set2(t2, name, name)
t6 = blank2(); set2(t6, '数据日期', '报表扩展信息手工维护输入（配件号 / 手工库存标签 / 入库单价 / 适用行号）')
t7 = blank2()
set2(t7, '数据日期', 'LR062541'); set2(t7, '仓库', 'X540未量产'); set2(t7, '采购组织', 0.45); set2(t7, '配件号', 5)
rows2 = [t1, t2, make_row(3, V3), make_row(4, V4), make_row(5, V5), t6, t7]

for sid, rng, data, tag in [(S1, 'A1:M38', rows1, 'S1'), (S2, 'A1:%s7' % LAST, rows2, 'S2')]:
    d = cli(['sheets', '+cells-clear', '--spreadsheet-token', TK, '--sheet-id', sid,
             '--range', 'A1:CZ60', '--scope', 'all', '--yes'])
    assert d.get('ok'), (tag, 'clear', d)
    d = cli(['sheets', '+cells-set', '--spreadsheet-token', TK, '--sheet-id', sid,
             '--range', rng, '--cells', '-'], stdin=json.dumps(data, ensure_ascii=False))
    assert d.get('ok'), (tag, 'write', d)
    print(tag, 'clear+write OK')

s1_styles = {'styles': [{'name': S1, 'cell_styles': [
    {'range': 'A1:M1', 'background_color': '#1F4E79', 'font_color': '#FFFFFF', 'font_weight': 'bold', 'font_size': 12},
    {'range': 'A2:H3', 'background_color': '#FFF2CC'},
    {'range': 'D2:E3', 'background_color': '#FFF2CC'}, {'range': 'F2:F3', 'background_color': '#FFF2CC'},
    {'range': 'A4:F4', 'background_color': '#D9E1F2', 'font_weight': 'bold'},
    {'range': 'A14:M14', 'background_color': '#D9E1F2', 'font_weight': 'bold'},
    {'range': 'A25:M25', 'background_color': '#D9E1F2', 'font_weight': 'bold'},
    {'range': 'C5:F13', 'background_color': '#FFF2CC'},
    {'range': 'C15:M24', 'background_color': '#DDEBF7'},
    {'range': 'C26:M35', 'background_color': '#DDEBF7'},
    {'range': 'A36:F36', 'background_color': '#D9E1F2', 'font_weight': 'bold'},
    {'range': 'B37:E38', 'background_color': '#E2EFDA', 'font_weight': 'bold'},
    {'range': 'C2:C3', 'number_format': 'yyyy/mm/dd'},
    {'range': 'C5:F13', 'number_format': '0.000000'},
    {'range': 'C15:M24', 'number_format': '0.00'},
    {'range': 'C26:M35', 'number_format': '0.00'},
    {'range': 'B37:E38', 'number_format': '0.00'},
], 'col_sizes': [{'range': 'A:A', 'size': 200}, {'range': 'B:M', 'size': 105}]}]}
s2_styles = {'styles': [{'name': S2, 'cell_styles': [
    {'range': 'A1:%s1' % LAST, 'background_color': '#1F4E79', 'font_color': '#FFFFFF', 'font_weight': 'bold', 'font_size': 12},
    {'range': 'A2:%s2' % LAST, 'background_color': '#D9E1F2', 'font_weight': 'bold'},
    {'range': 'A3:%s5' % LAST, 'background_color': '#DDEBF7'},
    {'range': 'A6:%s7' % LAST, 'background_color': '#FFF2CC'},
    {'range': '%s3:%s5' % (C['数据日期'], C['数据日期']), 'number_format': 'yyyy/mm/dd'},
    {'range': '%s3:%s5' % (C['预计最快到货日期'], C['预计最快到货日期']), 'number_format': 'yyyy/mm/dd'},
    {'range': '%s3:%s5' % (C['预期库存月数'], C['可用天数']), 'number_format': '0.00'},
    {'range': '%s3:%s5' % (C['入库单价'], C['呆滞库存金额']), 'number_format': '0.00'},
], 'col_sizes': [{'range': 'A:A', 'size': 130}, {'range': 'B:%s' % LAST, 'size': 110}]}]}
for st in [s1_styles, s2_styles]:
    d = cli(['sheets', '+styles-put', '--spreadsheet-token', TK, '--styles', '-'],
            stdin=json.dumps(st, ensure_ascii=False))
    assert d.get('ok'), (st['styles'][0]['name'], d)
    print('STYLES', st['styles'][0]['name'], 'OK')

info = cli(['sheets', '+workbook-info', '--spreadsheet-token', TK, '--as', 'user'])
dims = {s['sheet_id']: (s['row_count'], s['column_count']) for s in info['data']['sheets']}
print('BEFORE DIMS', dims)
plan = [(S1, 38, 13), (S2, 7, 48)]
for sid, last_row, last_col in plan:
    rc, cc = dims[sid]
    if rc > last_row:
        d = cli(['sheets', '+dim-delete', '--spreadsheet-token', TK, '--sheet-id', sid,
                 '--range', '%d:%d' % (last_row + 1, rc), '--yes'])
        assert d.get('ok'), (sid, 'rows', d)
        print('DIM-DEL', sid, 'rows', '%d:%d' % (last_row + 1, rc))
    if cc > last_col:
        d = cli(['sheets', '+dim-delete', '--spreadsheet-token', TK, '--sheet-id', sid,
                 '--range', '%s:%s' % (Lcol(last_col + 1), Lcol(cc)), '--yes'])
        assert d.get('ok'), (sid, 'cols', d)
        print('DIM-DEL', sid, 'cols', '%s:%s' % (Lcol(last_col + 1), Lcol(cc)))
info = cli(['sheets', '+workbook-info', '--spreadsheet-token', TK, '--as', 'user'])
print('AFTER DIMS', [(s['sheet_id'], s['row_count'], s['column_count']) for s in info['data']['sheets']])

for sid, rng, tag in [(S1, 'A1:M38', 'S1'), (S2, 'A1:%s7' % LAST, 'S2')]:
    d = cli(['sheets', '+formula-verify', '--spreadsheet-token', TK, '--sheet-id', sid, '--range', rng])
    print(tag, 'VERIFY', d.get('ok'), d.get('data', {}).get('status'),
          'errors=', d.get('data', {}).get('total_errors'), str(d.get('data', {}).get('error_summary', ''))[:300])
    assert d.get('ok') and d.get('data', {}).get('total_errors') == 0, d

d = cli(['sheets', '+cells-get', '--spreadsheet-token', TK, '--sheet-id', S1, '--range', 'A36:F38',
         '--include', 'value', '--max-chars', '0'])
for row in d['data']['ranges'][0]['cells']:
    print('  S1', [c.get('value') for c in row[:6]])
d = cli(['sheets', '+cells-get', '--spreadsheet-token', TK, '--sheet-id', S2, '--range', 'A3:%s5' % LAST,
         '--include', 'value', '--max-chars', '0'])
picks = ['配件号', '全网可用库存数量', '全网预期库存数量', '预期库存月数', '预期库存天数', '可用月数', '可用天数',
         '过去36个月需求', '是否呆滞', '呆滞数量', '是否过剩', '过剩数量', '库存标签', '标签说明', '入库单价', '呆滞库存金额']
for ri, row in enumerate(d['data']['ranges'][0]['cells']):
    print('  S2 R%d' % (ri + 3), {k: row[idx2(C[k])].get('value') for k in picks})
