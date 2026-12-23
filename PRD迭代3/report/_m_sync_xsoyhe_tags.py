# -*- coding: utf-8 -*-
"""3.5 计算实例 XSOyHe：标签说明列公式对齐最新 7 行标签口径，并补 2 行新增标签案例（需求下降/最小采购量限制）。"""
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
    s = ''; i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


# 1) AP3:AP7 公式对齐 7 行标签（呆滞2 / 过剩优先级3,4 / 正常）
cells = []
for r in range(3, 8):
    f = ('=IF(AO{r}="呆滞",IF(AND(F{r}<>"",F{r}<>D{r}),"被替代,过去36个月无需求","过去36个月无需求"),'
         'IF(AO{r}="正常","正常",'
         'IF(AND(F{r}<>"",F{r}<>D{r}),"被替代,过去36个月有需求","过去36个月有需求")))').format(r=r)
    cells.append([{'formula': f}])
d = cli(['sheets', '+cells-set', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'AP3:AP7', '--cells', '-', '--as', 'user'], stdin=json.dumps(cells, ensure_ascii=False))
print('AP3:AP7', d.get('ok'))
assert d.get('ok'), d

# 2) 新增 2 行案例（与 3.3.2.4 案例表 1/2 一致）
CASES = [
    # wh, code, name, latest, veh, cat1, cat2, abc, openPo, avail, inTransit, bo,
    # avg3/6/12, latestW, fastDate, fastQty, d12, d36, tgt, op, maxL, minL, act, new36, atb, tagNote, weeks
    ('CJV1', 'LR011123', '机油滤清器总成', 'LR011124', 'L462', '发动机', '滤清器', 'A', 40, 600, 30, 20,
     10, 10, 10, 10, '2026/12/12', 80, 120, 440, 220, 150, 400, 120, '否', '否', '否', '需求下降', [10]*12),
    ('CJV2', 'LR098763', '雨刮片总成', 'LR098763', 'L551', '车身', '雨刮', 'B', 0, 200, 0, 0,
     8, 8, 8, 8, '2026/12/10', 0, 96, 266, 140, 90, 250, 70, '否', '否', '否', '最小采购量限制', [8]*12),
]
rows = []
CUR_R = 8
for c in CASES:
    (wh, code, name, latest, veh, cat1, cat2, abc, openPo, avail, inTransit, bo,
     p3, p6, p12, latestW, fastDate, fastQty, d12, d36, tgt, op, maxL, minL,
     act, new36, atb, tagNote, weeks) = c
    cells = [{} for _ in range(56)]
    def sv(i, v): cells[i] = {'value': v}
    def sf(i, f): cells[i] = {'formula': f.format(r=CUR_R)}
    sv(0, '2026/12/04'); sv(1, 'CJLR'); sv(2, wh); sv(3, code); sv(4, name); sv(5, latest)
    sv(6, veh); sv(7, cat1); sv(8, cat2); sv(9, abc)
    sv(10, openPo); sv(11, avail); sv(12, inTransit); sv(13, bo)
    sf(14, '=K{r}+L{r}+M{r}-N{r}')
    sv(15, p3); sv(16, p6); sv(17, p12)
    sf(18, '=ROUND(0.5*P{r}+0.3*Q{r}+0.2*R{r},2)')
    sv(19, latestW)
    sf(20, '=IFERROR(ROUND(O{r}/S{r},2),-1)')
    sf(21, '=IF(U{r}=-1,-1,IFERROR(ROUND(O{r}/S{r}*30,2),-1))')
    sf(22, '=IFERROR(ROUND(L{r}/S{r},2),-1)')
    sf(23, '=IF(W{r}=-1,-1,IFERROR(ROUND(L{r}/S{r}*30,2),-1))')
    sv(24, fastDate); sv(25, fastQty)
    sv(26, d12); sv(27, d36)
    sv(28, tgt); sv(29, op); sv(30, maxL); sv(31, minL); sv(32, '')
    sv(33, act); sv(34, new36); sv(35, atb)
    sf(36, '=IF(AND(AB{r}=0,AI{r}="否"),"是","否")')
    sf(37, '=IF(AK{r}="是",L{r},0)')
    sf(38, '=IF(AND(AA{r}>0,W{r}>12,AJ{r}="否",AH{r}="否"),"是","否")')
    sf(39, '=IF(AM{r}="是",MAX(L{r}-AA{r},0),0)')
    sf(40, '=IF(AK{r}="是","呆滞",IF(AM{r}="是","过剩","正常"))')
    # 两个新增原因标签需外部输入（前12个月需求/MOQ），实例中直接给结果，计算过程见 3.3.2.4 计算案例表
    sv(41, tagNote)
    sf(42, '=IF(O{r}<AD{r},"低库存预警",IF(O{r}>AC{r},"高库存预警","预期库存正常"))')
    sf(43, '=IF(L{r}<AD{r},"低库存预警",IF(L{r}>AC{r},"高库存预警","预期库存正常"))')
    for i, wv in enumerate(weeks):
        sv(44 + i, wv)
    rows.append(cells)
    CUR_R += 1

d = cli(['sheets', '+cells-set', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'A8:BD9', '--cells', '-', '--as', 'user'], stdin=json.dumps(rows, ensure_ascii=False))
print('A8:BD9', d.get('ok'), str(d)[:200])
assert d.get('ok'), d

# 3) 样式（与 3~7 行一致）
styles = []
for k in range(2):
    r = 8 + k
    for i in range(56):
        isf = bool(rows[k][i].get('formula'))
        styles.append({'range': '%s%d' % (cn(i), r),
                       'background_color': '#D9E2F3' if isf else '#FFF2CC',
                       'font_size': 10, 'vertical_alignment': 'middle'})
d = cli(['sheets', '+styles-put', '--spreadsheet-token', TOKEN, '--styles', '-', '--as', 'user'],
        stdin=json.dumps({'styles': [{'name': SHEET, 'cell_styles': styles}]}, ensure_ascii=False))
print('styles', d.get('ok'), str(d)[:160])

# 4) 校验
d = cli(['sheets', '+formula-verify', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'A1:BD9', '--as', 'user'])
print('verify', d.get('ok'), d.get('data', {}).get('status'), 'errors=', d.get('data', {}).get('total_errors'))

d = cli(['sheets', '+cells-get', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'AA3:AP9', '--include', 'value', '--max-chars', '0', '--as', 'user'])
for i, row in enumerate(d['data']['ranges'][0]['cells']):
    vals = [str(c.get('value', '')) for c in row]
    print('R%d' % (3 + i), 'd12=%s d36=%s | dull=%s excess=%s tag=%s tagNote=%s' % (
        vals[0], vals[1], vals[10], vals[12], vals[14], vals[15]))
print('DONE')
