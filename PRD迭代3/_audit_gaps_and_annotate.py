# -*- coding: utf-8 -*-
import subprocess, json, copy, html, re, collections, xml.etree.ElementTree as ET
import openpyxl

BASE = r'D:/数策/捷豹路虎项目'
DOC = 'Nne8dluccoGoQ7xpEEGcgbXgn3e'
LARK = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/lark-cli.cmd'

def run_cli(args, timeout=300):
    p = subprocess.run([LARK] + args, shell=True, cwd=BASE, capture_output=True, text=True, encoding='utf-8', timeout=timeout)
    j = json.loads(p.stdout or '{}')
    if not j.get('ok'):
        raise RuntimeError(json.dumps(j, ensure_ascii=False)[:2000])
    return j

def fetch():
    j = run_cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--scope', 'full', '--doc-format', 'xml'])
    return j['data']['document']['content'], j['data']['document'].get('revision_id')

# ---------- load raw sources ----------
wbk = openpyxl.load_workbook(BASE + r'\PRD迭代3\_ref_attachments\JLRS课题表 (2).xlsx', data_only=True)
wsk = wbk['需求跟踪表']
K = {}  # seq -> dict
for r in range(2, wsk.max_row + 1):
    s = str(wsk.cell(r, 1).value or '').strip()
    if not s: continue
    K[s] = {'row': r, 'status': str(wsk.cell(r, 7).value or '').strip() or '(空)',
            'prio': str(wsk.cell(r, 3).value or '').strip(),
            'desc': str(wsk.cell(r, 2).value or '').strip().replace('\n', ' / ')}

wbu = openpyxl.load_workbook(BASE + r'\PRD迭代3\_ref_attachments\CSPP UAT 问题跟踪表-1208.xlsx', data_only=True)
wsu = wbu['CSPP UAT问题跟踪表']
U = {}
for r in range(3, wsu.max_row + 1):
    s = str(wsu.cell(r, 1).value or '').strip()
    if not s: continue
    U[s] = {'row': r, 'status': str(wsu.cell(r, 13).value or '').strip() or '(空)',
            'mod': str(wsu.cell(r, 2).value or '').strip() + '/' + str(wsu.cell(r, 3).value or '').strip(),
            'desc': str(wsu.cell(r, 4).value or '').strip().replace('\n', ' / ')}

k_scope = {s for s, v in K.items() if v['status'] in ('未开始', '(空)')}
u_scope = {s for s, v in U.items() if v['status'] == '待处理'}
k_stats = collections.Counter(v['status'] for v in K.values())
u_stats = collections.Counter(v['status'] for v in U.values())
print('topic total', len(K), dict(k_stats), 'scope', len(k_scope))
print('uat total', len(U), dict(u_stats), 'scope', len(u_scope))

# ---------- fetch current doc ----------
xml0, rev0 = fetch()
print('before rev:', rev0)
root = ET.fromstring('<root>' + xml0 + '</root>')
tbls = root.findall('table')
t22 = [t for t in tbls if 'P11' in ''.join(t.itertext()) and '是否SoW要求' in ''.join(t.itertext())]
t23 = [t for t in tbls if 'P10' in ''.join(t.itertext()) and 'UAT#46' in ''.join(t.itertext())]
assert len(t22) == 1 and len(t23) == 1
t22, t23 = t22[0], t23[0]
old22_id, old23_id = t22.attrib['id'], t23.attrib['id']

def cell_lines(td):
    return [''.join(p.itertext()).strip() for p in td.findall('p') if ''.join(p.itertext()).strip()]

kref, uref = set(), set()
for t in (t22, t23):
    for tr in t.findall('.//tbody/tr'):
        src = ''.join(tr.findall('td')[5].itertext())
        kref |= set(re.findall(r'课题表R\d+\(序号(\d+)\)', src))
        uref |= set(re.findall(r'UAT#(\d+)\(R\d+\)', src))
k_missing = sorted(k_scope - kref, key=int)
u_missing = sorted(u_scope - uref, key=int)
print('missing topic:', k_missing)
print('missing uat:', u_missing)
assert k_missing == ['23','29','31','32','35','37','39','40'], k_missing
assert u_missing == ['61','67','70'], u_missing

# ---------- new rows spec (9 cols: 编号/优先级/类别/名称/要点/来源与合并备注/是否SoW要求/是否影响系统运行/SoW对照说明) ----------
def new_row(pid, prio, cat, name, points, src, sow, impact, sownote, bg='light-green', tag='【新增】'):
    vals = [[pid], [prio], [cat], [name], [points], [tag + src], [sow], [impact], [sownote]]
    attrs = f' background-color="{bg}"' if bg else ''
    return '<tr>' + ''.join(
        f'<td{attrs} vertical-align="top">' + ''.join(f'<p>{html.escape(x)}</p>' for x in v) + '</td>'
        for v in vals) + '</tr>'

# 课题表 8 条遗漏：序号23 已并入 2.1 P05 / 第三章排期 P01，不重复新增；其余 7 条新增
K_NEW = [
    ('P49', 'P3', '库存策略', '配件多分类风控线支持多选',
     K['29']['desc'], '课题表R30(序号29)', '否', '否', 'SoW 未约定多分类风控线多选'),
    ('P50', 'P1', '需求预测', '长周期审批后自动生成ATB计划并更新ATB标签',
     K['31']['desc'], '课题表R32(序号31)', '部分', '否',
     'S-F-22 / S-F-32 含长周期预测与审批版本管理；审批通过后自动更新 ATB 标签属新增'),
    ('P51', 'P1', '计划管理', '采购LT取值方式',
     '采购LT支持选择用系统默认还是分位数，无需人工维护具体数值',
     '课题表R33(序号32)', '部分', '否',
     'S-F-11（供应商交付提前期）、S-F-28（LT 及波动维护）；默认/分位数取值方式为新增（原 P26 曾被删除，本次补回）'),
    ('P52', 'P2', '基础数据', '车型保有量（carparc）口径梳理',
     K['35']['desc'], '课题表R36(序号35)', '部分', '否',
     'SoW 含保有量数据口径，但未细化发票/上报时间与 2017 年前后 DP/手工版来源'),
    ('P53', 'P2', '运维协同', '历史数据上传后自动同步ODS',
     K['37']['desc'], '课题表R38(序号37)', '否', '否', 'SoW 未约定上传后自动同步 ODS'),
    ('P54', 'P1', '基础数据', '无法行驶初始化取值方式',
     K['39']['desc'], '课题表R40(序号39)', '部分', '否',
     'SoW 含 potential_unit_down（无法行驶）逻辑；整条链/base 维度取值方式为补充'),
    ('P55', 'P2', '计划管理', '预计划登记日期与登记原因',
     K['40']['desc'], '课题表R41(序号40)', '否', '否', 'SoW 未约定预计划登记字段与全量生成'),
]
U_NEW = [
    ('P56', 'P2', '需求预测', 'ATB/BB计划生成入口合并',
     U['61']['desc'], 'UAT#61(R63)', '否', '否', 'SoW 未约定 ATB/BB 合并入口，属 UAT 交互优化'),
    ('P57', 'P3', '基础数据', '替代链可采购件数据口径核查',
     '替代链「为什么都没有可采购件」：约97.9%缺latest，约65%链尾是停售占位件无合同，其余规则只认Active计算链尾有效采购合同',
     'UAT#67(R69)', '是', '否',
     'S-F-5（替代关系生成替代链）、S-F-82（IPOS 主数据含替代关系）（原 P44 曾被删除，本次补回；按当前基线「是否影响系统运行」标否，建议复核）'),
    ('P58', 'P2', '基础数据', '配件全量的导入功能优化',
     U['70']['desc'], f'UAT#70(R{U["70"]["row"]})', '否', '否',
     'SoW 未约定配件全量导入优化；原并入 P23，rev 697 拆出后单列'),
]

def build_table(tbl, extra_rows):
    new_tbl = copy.deepcopy(tbl)
    new_tbl.attrib.pop('id', None)
    body = new_tbl.find('tbody')
    for r in extra_rows:
        body.append(ET.fromstring(r))
    return ET.tostring(new_tbl, encoding='unicode')

new22 = build_table(t22, [new_row(*x) for x in K_NEW])
new23 = build_table(t23, [new_row(*x) for x in U_NEW])
open(BASE + r'\PRD迭代3\_rc_22_31.xml', 'w', encoding='utf-8').write(new22)
open(BASE + r'\PRD迭代3\_rc_23_31.xml', 'w', encoding='utf-8').write(new23)

# ---------- build standalone audit table (chapter 4, deletable) ----------
def mk_table(widths, headers, rows, row_bgs=None):
    cols = ''.join(f'<col width="{w}"/>' for w in widths)
    thead = '<thead><tr>' + ''.join(
        f'<th background-color="light-gray" vertical-align="top"><p>{html.escape(h)}</p></th>' for h in headers) + '</tr></thead>'
    body = ''
    for i, r in enumerate(rows):
        bg = (row_bgs or {}).get(i, '')
        attr = f' background-color="{bg}"' if bg else ''
        body += '<tr>' + ''.join(
            f'<td{attr} vertical-align="top">' + ''.join(f'<p>{html.escape(str(x))}</p>' for x in (v if isinstance(v, list) else [v])) + '</td>'
            for v in r) + '</tr>'
    return f'<table><colgroup>{cols}</colgroup>{thead}<tbody>{body}</tbody></table>'

# A. counts
cnt_rows = [
    ['课题表（需求跟踪表）', len(K), f"已完成 {k_stats['已完成']}", f"进行中 {k_stats['进行中']}",
     f"未开始 {k_stats['未开始']} + 状态空 {k_stats['(空)']} = {len(k_scope)}", 19, 26, 7, 5],
    ['UAT问题跟踪表', len(U), f"验证通过关闭 {u_stats['验证通过关闭']}",
     f"处理中 {u_stats['处理中']} + 驳回 {u_stats['驳回']} + 已处理待验证 {u_stats['已处理待验证']}",
     f"待处理 {len(u_scope)}", 17, 20, 3, 9],
    ['合计', len(K)+len(U), '—', '—', len(k_scope)+len(u_scope), 36, 46, 10, 13],
]
tA = mk_table([110, 55, 95, 155, 150, 65, 65, 65, 60],
              ['原始文件', '原始条数', '已完成/已关闭', '原有口径排除（进行中/待验证/驳回）',
               '纳入核对的未完成范围', '文档补前条目', '文档补后条目', '本次新增', '合并组数'], cnt_rows)

# B. merges
merges = []
for t in (t22, t23):
    for tr in t.findall('.//tbody/tr'):
        c = [''.join(td.itertext()).strip() for td in tr.findall('td')]
        if '+' in c[5] or '合并' in c[5]:
            merges.append([c[0], c[3], c[5]])
tB = mk_table([50, 150, 520], ['文档编号', '文档需求/事项名称', '合并的原始需求（来源与合并备注原文）'], merges)

# C. added / changed / cross-table / excluded-by-original-scope
gap_rows = []
gap_bgs = {}
for x in K_NEW:
    gap_rows.append(['【新增】', '2.2 课题表', x[0], x[3], x[5], '课题表未开始/状态空，文档此前漏列'])
    gap_bgs[len(gap_rows)-1] = 'light-green'
for x in U_NEW:
    gap_rows.append(['【新增】', '2.3 UAT', x[0], x[3], x[5], 'UAT 待处理，文档此前漏列'])
    gap_bgs[len(gap_rows)-1] = 'light-green'
gap_rows.append(['【变更】', '2.1 报表 / 第三章排期', 'P05 / P01', 'end-to-end 报表增加交货单号等4字段',
                 '课题表R24(序号23)', '已并入 2.1 P05 与第三章排期 P01「需求要点」，不重复新增到 2.2'])
gap_bgs[len(gap_rows)-1] = 'light-blue'
gap_rows.append(['【变更】', '2.3 UAT', 'P23 / P58', '批量导入能力补齐 / 配件全量导入优化',
                 'UAT#70(R72)', 'rev 697 将 UAT#70 从 P23 来源拆出，本次以 P58 单列补齐'])
gap_bgs[len(gap_rows)-1] = 'light-blue'
gap_rows.append(['【变更】', '2.2 课题表', 'P51（原 P26）', '采购LT取值方式', '课题表R33(序号32)',
                 '此前被删除，本次按未完成原始需求补回'])
gap_bgs[len(gap_rows)-1] = 'light-blue'
gap_rows.append(['【变更】', '2.3 UAT', 'P57（原 P44）', '替代链可采购件数据口径核查', 'UAT#67(R69)',
                 '此前被删除，本次按未完成原始需求补回；「是否影响系统运行」按当前基线标否，请复核'])
gap_bgs[len(gap_rows)-1] = 'light-blue'
tC = mk_table([62, 100, 80, 190, 140, 260], ['标注', '归属小节', '文档编号', '需求/事项', '原始来源', '说明'], gap_rows, gap_bgs)

# D. original-scope exclusions (for user decision)
ex_rows = []
for s in sorted(K, key=int):
    if K[s]['status'] == '进行中':
        ex_rows.append(['课题表', f'序号{s}（R{K[s]["row"]}）', '进行中', K[s]['desc'][:120]])
for st in ('处理中', '驳回', '已处理待验证'):
    ex_rows.append(['UAT', f'状态={st}', str(u_stats[st]),
                    '沿用原筛选口径不计入待完成需求；如需扩大范围可另行纳入'])
tD = mk_table([70, 110, 70, 500], ['来源', '范围', '条数/状态', '说明/示例'], ex_rows)

audit_xml = f'''<h2>四、需求数量核对表（临时检查用，核对后可删除）</h2>
<p><span background-color="light-green">绿色＝本次新增到 2.2 / 2.3 的遗漏需求</span>；<span background-color="light-blue">蓝色＝变更/归属说明（跨表归属、此前删除后补回）</span>。以下核对表仅供检查，确认后可整章删除。</p>
<p><b>核对口径</b>：课题表「需求跟踪表」取未完成（未开始 + 状态空）；UAT 取「待处理」。已完成、进行中、已处理待验证、处理中、驳回按原筛选口径排除，见末尾说明。</p>
{tA}
<p><b>合并明细（共 {len(merges)} 组）</b></p>
{tB}
<p><b>遗漏补入与变更归属</b></p>
{tC}
<p><b>原有口径排除范围（未纳入文档，供确认是否需扩大）</b></p>
{tD}
'''
open(BASE + r'\PRD迭代3\_rc_audit_ch4.xml', 'w', encoding='utf-8').write(audit_xml)

# ---------- apply: replace 2.2, 2.3, then append chapter 4 ----------
def replace_table(old_id, fname):
    run_cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after',
             '--block-id', old_id, '--doc-format', 'xml', '--content', '@./PRD迭代3/' + fname])
    xml1, _ = fetch()
    r1 = ET.fromstring('<root>' + xml1 + '</root>')
    ids = [t.attrib['id'] for t in r1.findall('table') if old_id in xml1]
    assert old_id in xml1, 'old table missing'
    run_cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
             '--start-block-id', old_id, '--end-block-id', old_id])

replace_table(old22_id, '_rc_22_31.xml')
replace_table(old23_id, '_rc_23_31.xml')
run_cli(['docs', '+update', '--doc', DOC, '--command', 'append',
         '--doc-format', 'xml', '--content', '@./PRD迭代3/_rc_audit_ch4.xml'])
xml2, rev2 = fetch()
open(BASE + r'\PRD迭代3\_receipt_plan_v12_audit.xml', 'w', encoding='utf-8').write(xml2)
print('DONE final rev:', rev2)
