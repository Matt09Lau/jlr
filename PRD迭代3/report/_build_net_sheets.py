# -*- coding: utf-8 -*-
"""创建《全网级库存短缺与过量预警》计算实例源工作簿（2 张带公式子表）。"""
import io, re, json, subprocess, datetime

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
S1 = '库存深度预测扣减实例'
S2 = '全网报表字段实例'

def cli(args, stdin=None):
    r = subprocess.run([NODE, RUNJS] + [str(a) for a in args], input=stdin, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try: return json.loads(r.stdout)
    except Exception: return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:300]}

def L(n):
    s = ''
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s

def colmap(headers):
    return {h: L(i + 1) for i, h in enumerate(headers)}

# ---- 从 3.4 表读取 51 字段顺序 ----
xml = io.open('_net_prd.xml', encoding='utf-8').read()
i = xml.find('输出字段共')
seg = xml[:i]
m = re.findall(r'<table>(.*?)</table>', seg, re.S)[-1]
rows = re.findall(r'<tr>(.*?)</tr>', m, re.S)
HEADERS = []
for tr in rows[1:]:
    tds = re.findall(r'<td><p>(?:<b>)?(.*?)(?:</b>)?</p></td>', tr, re.S)
    if len(tds) >= 2:
        HEADERS.append(re.sub(r'<[^>]+>', '', tds[1]).strip())
assert len(HEADERS) == 51, len(HEADERS)
C = colmap(HEADERS)
print('headers', len(HEADERS), 'last', L(len(HEADERS)), HEADERS[0], HEADERS[-1])

# ---- 创建工作簿（若已有 token 文件则复用） ----
if io.open('_net_sheet_token.txt', encoding='utf-8').read().strip():
    TK = io.open('_net_sheet_token.txt', encoding='utf-8').read().strip().split('\n')[0]
else:
    d = cli(['sheets', '+workbook-create', '--title', '全网级库存短缺与过量预警-计算实例', '--as', 'user'])
    assert d.get('ok'), d
    TK = d['data']['spreadsheet']['spreadsheet_token']
print('TOKEN', TK)
info = cli(['sheets', '+workbook-info', '--spreadsheet-token', TK, '--as', 'user'])
print('sheets', [(s['sheet_id'], s.get('title')) for s in info['data']['sheets']])
sid0 = info['data']['sheets'][0]['sheet_id']
d = cli(['sheets', '+sheet-rename', '--spreadsheet-token', TK, '--sheet-id', sid0, '--title', S1, '--as', 'user'])
print('rename', d.get('ok'))
d = cli(['sheets', '+sheet-create', '--spreadsheet-token', TK, '--title', S2, '--row-count', 40, '--col-count', 60, '--as', 'user'])
print('create S2', d.get('ok'), str(d)[:200])
sid2 = d['data'].get('sheet_id') or (d['data'].get('sheet', {}) or {}).get('sheet_id')
if not sid2:
    info = cli(['sheets', '+workbook-info', '--spreadsheet-token', TK, '--as', 'user'])
    sid2 = [s['sheet_id'] for s in info['data']['sheets'] if s.get('title') == S2][0]
print('SID1', sid0, 'SID2', sid2)
io.open('_net_sheet_token.txt', 'w', encoding='utf-8').write(TK + '\n' + sid0 + '\n' + sid2 + '\n')

# ============ Sheet1: 库存深度预测扣减实例 ============
NC = 13
def blank(): return [{} for _ in range(NC)]
def sv(row, col, v):
    idx = 0
    for ch in col: idx = idx * 26 + ord(ch) - 64
    row[idx - 1] = {'value': v}
def sf(row, col, f):
    idx = 0
    for ch in col: idx = idx * 26 + ord(ch) - 64
    row[idx - 1] = {'formula': f}

r1 = blank(); sv(r1, 'A', '【全网库存深度 · 预测逐月扣减实例】黄底=输入，蓝底=公式，绿底=结果；预测合计为 0 时四项记 -1')
r2 = blank()
for col, v in [('A', '配件号'), ('B', 'LR062541'), ('C', '计算日期'), ('D', '=DATE(2026,12,4)'),
               ('E', '全网可用库存数量'), ('F', 200), ('G', '全网预期库存数量'), ('H', 280),
               ('I', '预测来源'), ('J', '常规预测-配件级结果（全网）')]:
    (sv if isinstance(v, str) and not v.startswith('=') else (sf if isinstance(v, str) else sv))(r2, col, v)
r3 = blank()
r4 = blank(); sv(r4, 'A', '项目')
for k in range(12):
    c = L(2 + k); y, mo = (2026, 12 + k) if 12 + k <= 12 else (2027, k)
    sf(r4, c, '=DATE(%d,%d,1)' % (y, mo))
r5 = blank(); sv(r5, 'A', '当月自然天数')
r6 = blank(); sv(r6, 'A', '当月可扣天数')
FORECAST = [20, 22, 25, 20, 18, 15, 15, 12, 10, 10, 8, 8]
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
    sv(r7, c, FORECAST[k])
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
    ('延续月预测', '=IF(B17=0,0,IFERROR(LOOKUP(2,1/(B7:M7>0),B7:M7),0))', '第12月为0取最后一个非零月预测'),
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
r = blank(); sv(r, 'A', '说明：首月从计算日期扣至月末，后续按整月扣减；单日消耗＝月预测÷当月自然天数；12个月预测合计为0时四项记-1；12个月后仍有剩余则沿用最后一个非零月预测继续扣减。')
rows1.append(r)
assert len(rows1) == 27

# ============ Sheet2: 全网报表字段实例（51 列） ============
N2 = len(HEADERS)
def blank2(): return [{} for _ in range(N2)]
def idx2(col):
    idx = 0
    for ch in col: idx = idx * 26 + ord(ch) - 64
    return idx - 1
def set2(row, name, v, isf=False):
    col = C[name]; idx = 0
    for ch in col: idx = idx * 26 + ord(ch) - 64
    row[idx - 1] = ({'formula': v} if isf else {'value': v})

t1 = blank2(); set2(t1, HEADERS[0], '【全网报表最终字段实例 · 51 列】黄底=输入，蓝底=公式；案例1 LR062541（预测可耗尽），案例2 LR071494（12个月预测合计为0，库存深度四项记-1）')
t2 = blank2()
for name in HEADERS: set2(t2, name, name)

def g(name): return C[name]
R3 = '3'
row3 = blank2()
V3 = {
    '数据日期': ('=DATE(2026,12,4)', True),
    '采购组织': ('CJLR', False),
    '配件号': ('LR062541', False),
    '通用件号（EPN）': ('W712632S300', False),
    'BASE': ('(W712632', False),
    '配件名称': ('密封环', False),
    '下级替代件号': ('28LR003177', False),
    '最新替代件号': ('LR062541', False),
    '车型': ('L550', False),
    '停产时间': ('', False),
    '有效carparc': (1280, False),
    '3个月加权MAD': (12.00, False),
    '3个月trader加权MAD': (8.00, False),
    '6个月加权MAD': (11.00, False),
    '6个月trader加权MAD': (7.00, False),
    '12个月平均MAD': (10.00, False),
    '过去10年需求': (1200, False),
    '未来10年总需求': (800, False),
    '过去12个月需求': (120, False),
    '过去36个月需求': (300, False),
    '过去1年加权月均销量': ('=ROUND(0.5*%s3+0.3*%s3+0.2*%s3,2)' % (g('3个月加权MAD'), g('6个月加权MAD'), g('12个月平均MAD')), True),
    '全网open_po数量': (40, False),
    '全网可用库存数量': ("='%s'!$F$2" % S1, True),
    '全网库间在途数量': (50, False),
    '全网缺货数量': (10, False),
    '全网预期库存数量': ('=%s3+%s3+%s3-%s3' % (g('全网open_po数量'), g('全网可用库存数量'), g('全网库间在途数量'), g('全网缺货数量')), True),
    '预期库存月数': ("='%s'!$B$26" % S1, True),
    '预期库存天数': ("='%s'!$B$25" % S1, True),
    '可用月数': ("='%s'!$B$24" % S1, True),
    '可用天数': ("='%s'!$B$23" % S1, True),
    '预计最快到货日期': ('=DATE(2026,12,20)', True),
    '预计最快到货数量': ('=%s3' % g('全网open_po数量'), True),
    '最新件目标库存': (300, False),
    '最新件订购点': (200, False),
    '最新件最高风控线': (600, False),
    '最新件最低风控线': (100, False),
    '是否有活动': ('否', False),
    '36个月内新件': ('=IF(%s3<%s3+365*3,"是","否")' % (g('预计最快到货日期'), g('数据日期')), True),
    '是否一次买断': ('否', False),
    'MOQ': (50, False),
    '是否呆滞': ('=IF(AND(%s3=0,%s3="否"),"是","否")' % (g('过去36个月需求'), g('36个月内新件')), True),
    '呆滞数量': ('=IF(%s3="是",%s3,0)' % (g('是否呆滞'), g('全网可用库存数量')), True),
    '是否过剩': ('=IF(AND(%s3>0,%s3>12,%s3="否",%s3="否"),"是","否")' % (
        g('过去12个月需求'), g('可用月数'), g('是否一次买断'), g('是否有活动')), True),
    '过剩数量': ('=IF(%s3="是",MAX(%s3-%s3,0),0)' % (g('是否过剩'), g('全网可用库存数量'), g('过去12个月需求')), True),
    '库存标签': ('=IF(%s3="是","呆滞",IF(%s3="是","过剩","正常"))' % (g('是否呆滞'), g('是否过剩')), True),
    '标签说明': ('=IF(%s3="呆滞",IF(AND(%s3<>"",%s3<>%s3),"被替代,过去36个月无需求","过去36个月无需求"),'
                'IF(%s3="过剩",IF(%s3>%s3,"最小采购量限制",IF(AND(%s3<>"",%s3<>%s3),"被替代,过去36个月有需求","过去36个月有需求")),"正常"))' % (
        g('库存标签'), g('最新替代件号'), g('最新替代件号'), g('配件号'),
        g('库存标签'), g('MOQ'), g('全网可用库存数量'), g('最新替代件号'), g('最新替代件号'), g('配件号')), True),
    '预期库存预警': ('=IF(%s3<%s3,"低库存预警",IF(%s3>%s3,"高库存预警","预期库存正常"))' % (
        g('全网预期库存数量'), g('最新件订购点'), g('全网预期库存数量'), g('最新件目标库存')), True),
    '可用预警': ('=IF(%s3<%s3,"低库存预警",IF(%s3>%s3,"高库存预警","预期库存正常"))' % (
        g('全网可用库存数量'), g('最新件订购点'), g('全网可用库存数量'), g('最新件目标库存')), True),
    '入库单价（Cost）': (0.45, False),
    'Total Obs Value': ('=IF(%s3>0,%s3*%s3,0)' % (g('呆滞数量'), g('入库单价（Cost）'), g('呆滞数量')), True),
    '备注（remark）': ('', False),
}
for name in HEADERS:
    v, isf = V3[name]; set2(row3, name, v, isf)

row4 = blank2()
V4 = {
    '数据日期': ('=DATE(2026,12,4)', True), '采购组织': ('CJLR', False), '配件号': ('LR071494', False),
    '通用件号（EPN）': ('5H2219G437CA', False), 'BASE': ('(19G437', False), '配件名称': ('车身密封贴片', False),
    '下级替代件号': ('', False), '最新替代件号': ('LR071494', False), '车型': ('L538', False), '停产时间': ('', False),
    '有效carparc': (640, False), '3个月加权MAD': (0, False), '3个月trader加权MAD': (0, False),
    '6个月加权MAD': (0, False), '6个月trader加权MAD': (0, False), '12个月平均MAD': (0, False),
    '过去10年需求': (0, False), '未来10年总需求': (0, False), '过去12个月需求': (0, False), '过去36个月需求': (0, False),
    '过去1年加权月均销量': ('=ROUND(0.5*%s4+0.3*%s4+0.2*%s4,2)' % (g('3个月加权MAD'), g('6个月加权MAD'), g('12个月平均MAD')), True),
    '全网open_po数量': (0, False), '全网可用库存数量': (100, False), '全网库间在途数量': (10, False), '全网缺货数量': (0, False),
    '全网预期库存数量': ('=%s4+%s4+%s4-%s4' % (g('全网open_po数量'), g('全网可用库存数量'), g('全网库间在途数量'), g('全网缺货数量')), True),
    '预期库存月数': (-1, False), '预期库存天数': (-1, False), '可用月数': (-1, False), '可用天数': (-1, False),
    '预计最快到货日期': ('', False), '预计最快到货数量': (0, False),
    '最新件目标库存': (300, False), '最新件订购点': (200, False), '最新件最高风控线': (600, False), '最新件最低风控线': (100, False),
    '是否有活动': ('否', False), '36个月内新件': ('否', False), '是否一次买断': ('否', False), 'MOQ': (50, False),
    '是否呆滞': ('=IF(AND(%s4=0,%s4="否"),"是","否")' % (g('过去36个月需求'), g('36个月内新件')), True),
    '呆滞数量': ('=IF(%s4="是",%s4,0)' % (g('是否呆滞'), g('全网可用库存数量')), True),
    '是否过剩': ('=IF(AND(%s4>0,%s4>12,%s4="否",%s4="否"),"是","否")' % (
        g('过去12个月需求'), g('可用月数'), g('是否一次买断'), g('是否有活动')), True),
    '过剩数量': ('=IF(%s4="是",MAX(%s4-%s4,0),0)' % (g('是否过剩'), g('全网可用库存数量'), g('过去12个月需求')), True),
    '库存标签': ('=IF(%s4="是","呆滞",IF(%s4="是","过剩","正常"))' % (g('是否呆滞'), g('是否过剩')), True),
    '标签说明': ('=IF(%s4="呆滞",IF(AND(%s4<>"",%s4<>%s4),"被替代,过去36个月无需求","过去36个月无需求"),'
                'IF(%s4="过剩",IF(%s4>%s4,"最小采购量限制",IF(AND(%s4<>"",%s4<>%s4),"被替代,过去36个月有需求","过去36个月有需求")),"正常"))' % (
        g('库存标签'), g('最新替代件号'), g('最新替代件号'), g('配件号'),
        g('库存标签'), g('MOQ'), g('全网可用库存数量'), g('最新替代件号'), g('最新替代件号'), g('配件号')), True),
    '预期库存预警': ('=IF(%s4<%s4,"低库存预警",IF(%s4>%s4,"高库存预警","预期库存正常"))' % (
        g('全网预期库存数量'), g('最新件订购点'), g('全网预期库存数量'), g('最新件目标库存')), True),
    '可用预警': ('=IF(%s4<%s4,"低库存预警",IF(%s4>%s4,"高库存预警","预期库存正常"))' % (
        g('全网可用库存数量'), g('最新件订购点'), g('全网可用库存数量'), g('最新件目标库存')), True),
    '入库单价（Cost）': (0.27, False),
    'Total Obs Value': ('=IF(%s4>0,%s4*%s4,0)' % (g('呆滞数量'), g('入库单价（Cost）'), g('呆滞数量')), True),
    '备注（remark）': ('过去36个月无需求', False),
}
for name in HEADERS:
    v, isf = V4[name]; set2(row4, name, v, isf)

rows2 = [t1, t2, row3, row4]

# ---- 写入源表 ----
for sid, rng, data, tag in [(sid0, 'A1:M27', rows1, 'S1'), (sid2, 'A1:%s4' % L(N2), rows2, 'S2')]:
    d = cli(['sheets', '+cells-clear', '--spreadsheet-token', TK, '--sheet-id', sid,
             '--range', 'A1:CZ60', '--scope', 'all', '--yes'])
    print(tag, 'clear', d.get('ok'))
    d = cli(['sheets', '+cells-set', '--spreadsheet-token', TK, '--sheet-id', sid,
             '--range', rng, '--cells', '-'], stdin=json.dumps(data, ensure_ascii=False))
    print(tag, 'write', d.get('ok'), str(d)[:220])

# ---- 样式 ----
s1_styles = {'styles': [{'name': S1, 'cell_styles': [
    {'range': 'A1:M1', 'background_color': '#1F4E79', 'font_color': '#FFFFFF', 'font_weight': 'bold', 'font_size': 12},
    {'range': 'A2', 'background_color': '#F2F2F2', 'font_weight': 'bold'},
    {'range': 'A4:M6', 'background_color': '#D9E1F2', 'font_weight': 'bold'},
    {'range': 'B2', 'background_color': '#FFF2CC'}, {'range': 'F2', 'background_color': '#FFF2CC'}, {'range': 'H2', 'background_color': '#FFF2CC'},
    {'range': 'B7:M7', 'background_color': '#FFF2CC'},
    {'range': 'B4:M6', 'number_format': 'yyyy"年"m"月"'},
    {'range': 'B8:M14', 'background_color': '#DDEBF7'},
    {'range': 'A16:C16', 'background_color': '#D9E1F2', 'font_weight': 'bold'},
    {'range': 'B17:B26', 'background_color': '#DDEBF7'},
    {'range': 'B23:B26', 'background_color': '#E2EFDA', 'font_weight': 'bold'},
    {'range': 'D2', 'number_format': 'yyyy/mm/dd'},
    {'range': 'B17:B26', 'number_format': '0.00'},
    {'range': 'B7:M14', 'number_format': '0.00'},
], 'col_sizes': [{'range': 'A:A', 'size': 170}, {'range': 'B:M', 'size': 92}]}]}
s2_styles = {'styles': [{'name': S2, 'cell_styles': [
    {'range': 'A1:%s1' % L(N2), 'background_color': '#1F4E79', 'font_color': '#FFFFFF', 'font_weight': 'bold', 'font_size': 12},
    {'range': 'A2:%s2' % L(N2), 'background_color': '#D9E1F2', 'font_weight': 'bold'},
    {'range': 'A3:%s4' % L(N2), 'background_color': '#DDEBF7'},
    {'range': '%s3:%s4' % (g('数据日期'), g('数据日期')), 'number_format': 'yyyy/mm/dd'},
    {'range': '%s3:%s4' % (g('预计最快到货日期'), g('预计最快到货日期')), 'number_format': 'yyyy/mm/dd'},
    {'range': '%s3:%s4' % (g('预期库存月数'), g('可用天数')), 'number_format': '0.00'},
    {'range': '%s3:%s4' % (g('入库单价（Cost）'), g('Total Obs Value')), 'number_format': '0.00'},
], 'col_sizes': [{'range': 'A:A', 'size': 130}, {'range': 'B:%s' % L(N2), 'size': 110}]}]}
for st in [s1_styles, s2_styles]:
    d = cli(['sheets', '+styles-put', '--spreadsheet-token', TK, '--styles', '-'], stdin=json.dumps(st, ensure_ascii=False))
    print('styles', st['styles'][0]['name'], d.get('ok'), str(d)[:200])

# ---- 公式校验 + 回读关键值 ----
for sid, rng, tag in [(sid0, 'A1:M27', 'S1'), (sid2, 'A1:%s4' % L(N2), 'S2')]:
    d = cli(['sheets', '+formula-verify', '--spreadsheet-token', TK, '--sheet-id', sid, '--range', rng])
    print(tag, 'verify', d.get('ok'), d.get('data', {}).get('status'), d.get('data', {}).get('total_errors'), str(d.get('data', {}).get('error_summary', ''))[:200])
d = cli(['sheets', '+cells-get', '--spreadsheet-token', TK, '--sheet-id', sid0, '--range', 'A17:B26', '--include', 'value', '--max-chars', '0'])
for row in d['data']['ranges'][0]['cells']:
    print('  S1', row[0].get('value'), '=', row[1].get('value'))
d = cli(['sheets', '+cells-get', '--spreadsheet-token', TK, '--sheet-id', sid2, '--range', 'A3:%s4' % L(N2), '--include', 'value', '--max-chars', '0'])
for ri, row in enumerate(d['data']['ranges'][0]['cells']):
    picks = ['配件号', '全网预期库存数量', '预期库存月数', '预期库存天数', '可用月数', '可用天数', '是否呆滞', '呆滞数量', '是否过剩', '库存标签', '标签说明', '预期库存预警', '可用预警', 'Total Obs Value']
    print('  S2 R%d' % (ri + 3), {k: row[idx2(C[k])].get('value') for k in picks})
