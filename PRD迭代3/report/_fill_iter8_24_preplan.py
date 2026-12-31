# -*- coding: utf-8 -*-
"""向迭代8需求文档写入 2.4 预计划功能优化。"""
import json, subprocess, re, html

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'LLMadLKAIodFwtxcUhBc3iw3nnc'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
H2_ID = 'BcqZdLWyMoZEURxD405cOegynLe'


def cli(a, stdin=None):
    r = subprocess.run([NODE, RUNJS] + a, input=stdin, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:500], 'err': r.stderr[:300]}


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), str(d)[:400]
    return d['data']['document']['content']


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
        print('  ERR', str(d)[:600])
    return ok


def esc(s):
    return html.escape(str(s), quote=False)


def table(headers, rows, widths):
    out = ['<table><colgroup>']
    for w in widths:
        out.append('<col width="%d"/>' % w)
    out.append('</colgroup><thead><tr>')
    for h in headers:
        out.append('<th vertical-align="top"><p><b>%s</b></p></th>' % esc(h))
    out.append('</tr></thead><tbody>')
    for r in rows:
        out.append('<tr>')
        for cell in r:
            out.append('<td vertical-align="top"><p>%s</p></td>' % esc(cell))
        out.append('</tr>')
    out.append('</tbody></table>')
    return ''.join(out)


def h3(t):
    return '<h3 seq="auto" seq-level="auto">%s</h3>' % esc(t)


def h4(t):
    return '<h4 seq="auto" seq-level="auto">%s</h4>' % esc(t)


def ol(items):
    return '<ol>' + ''.join('<li>%s</li>' % esc(x) for x in items) + '</ol>'


# ---------------- 内容 ----------------
parts = []
parts.append('<p>本次预计划功能优化包括登记信息、批量圆整范围、查询条件与生成拦截处理四部分，涉及页面：长周期预测报表（待审批 / 已审批页签）、预计划。</p>')

# 2.4.1
parts.append(h3('登记日期与登记原因'))
parts.append('<p>预计划列表新增人工登记信息，支持行内录入与按登记日期范围查询。</p>')
parts.append(table(['序号', '字段', '字段说明', '录入 / 查询方式', '备注'], [
    ['1', '登记日期', '预计划的人工登记日期', '点击行操作「登记」在弹窗中选择日期，必填；查询区支持日期范围查询（开始日期 ~ 结束日期）', '默认当天、可修改；列表展示；按日期闭区间过滤'],
    ['2', '登记原因', '本次登记的原因说明', '行内「登记」弹窗文本录入，选填；最多 20 个字', '超出 20 个字不可继续输入；列表展示；不参与查询'],
], [50, 80, 150, 320, 220]))
parts.append(ol([
    '列表新增「登记日期」「登记原因」两列，位于「计算策略」之后；未登记时为空。',
    '操作列新增「登记」：点击弹出「登记 · 预计划」弹窗，只读展示配件号、配件名称，可维护登记日期与登记原因；保存后回写当前行并提示成功，取消不保存。',
    '登记日期查询：查询区新增「登记日期」范围选择，按登记日期闭区间过滤；只选开始日期按 ≥ 开始日期过滤，只选结束日期按 ≤ 结束日期过滤；清空后恢复全部；未登记（登记日期为空）的记录不命中任何日期范围。',
    '登记信息仅作为人工备注留痕，不改变预计划数量、计算逻辑与生成链路；重复登记覆盖原值。',
]))

# 2.4.2
parts.append(h3('批量圆整范围调整'))
parts.append(ol([
    '长周期预测报表「批量圆整」按钮不再要求先勾选零件：有勾选时仅对勾选零件圆整，未勾选时对当前查询条件下全部零件圆整。',
    '范围判定：① 列表中存在勾选零件 → 仅对勾选的零件执行批量圆整；② 无勾选零件 → 对当前查询条件下全部零件执行批量圆整。',
    '「当前查询条件下全部零件」指当前页签（待审批 / 已审批）+ 当前查询条件（配件号、配件名称、ABC 分类、采购组织、是否调整、是否取整等）过滤后的全部记录，不受分页与当前页影响；以点击按钮时的查询结果为准。',
    '按钮与确认弹窗展示本次范围及数量：有勾选时显示「已选 N 个零件」，未勾选时显示「当前查询条件下共 M 个零件」；弹窗内选择圆整策略（如稀疏件圆整策略）、填写调整原因与调整有效期后统一执行；当前查询条件下无数据时按钮置灰并提示「当前查询条件下无可圆整零件」。',
    '圆整策略、调整原因 / 有效期校验、仅对含小数配件圆整的校验沿用现有规则，仅调整可执行范围；执行完成后统一回写圆整结果与是否取整，并提示成功数量。',
]))

# 2.4.3
parts.append(h3('新增「采购组织」查询条件'))
parts.append(ol([
    '长周期预测报表（待审批 / 已审批页签）与预计划页面的查询区均新增「采购组织」筛选条件：下拉单选，可清空，默认「全部」。',
    '选项取「配件主数据.采购组织」的去重值（如 CJLR、JLRC 等），与配件主数据维护值保持一致。',
    '筛选口径：选择后仅展示配件主数据.采购组织等于所选值的记录；与其他查询条件、页签条件按 AND 组合；对列表、导出以及未勾选零件时的批量圆整范围同步生效；清空后恢复全部。',
]))

# 2.4.4
parts.append(h3('生成预计划无视拦截条件'))
parts.append('<p>生成预计划不再受采购计划业务拦截条件限制：除「仅已审批通过的配件可生成」外，命中的拦截条件一律不阻断生成，按 2.4.4.1 的兜底方案处理后正常计算预计划。</p>')
parts.append(ol([
    '唯一前置条件：仅「已审批」页签、审批通过的配件可生成预计划；「生成预计划」须勾选、「全量生成预计划」无需勾选，入口与生成范围保持不变。原采购计划拦截条件不再作为生成预计划的前置校验，不因命中拦截而置灰按钮或弹出拦截提示。',
    '拦截信息提示：生成预计划弹窗按配件展示命中的拦截条件及采用的兜底方案（未命中显示「—」）；命中拦截的配件默认参与生成，不影响生成按钮可用。',
    '先生成后留痕：命中拦截的配件按 2.4.4.1 处理后代入 4.1 预计划计算逻辑，正常算出计划数量与第 1～10 年预计划预测值；预计划行「计算策略」或详情弹窗补充兜底说明（如「MOQ 未维护，按 1 处理」「预期库存缺失，按 0 扣减」），便于核对。',
    '兜底规则仅作用于预计划生成，不改变采购计划原有拦截规则与采购计划生成结果。',
]))
parts.append(h4('拦截条件与处理方案'))
parts.append(table(['序号', '拦截条件（原采购计划口径）', '判定口径', '预计划处理方案'], [
    ['1', '采购组织≠CJLR', '配件主数据.采购组织≠CJLR', '不拦截；采购组织取配件主数据原值，按预计划公式正常计算并生成'],
    ['2', '非计划日', '当天不是该配件的计划日', '预计划与计划日无关，不判断、不拦截，正常生成'],
    ['3', '库存充足', '全网预期库存 ≥ 调整后再订购点', '不拦截；按「扣减后合计＝MAX(预测合计−预期库存数量, 0)」计算；扣减后合计为 0 时计划数量＝0、10 年预计划预测值均为 0，仍保留该行'],
    ['4', '零件取消', '判断链尾配件号 0000 0000 00 开头，且替换关系.人工调整可采购件为空', '不拦截；按配件号原样生成，不做替代链合并或剔除'],
    ['5', '零件无计划员', '配件主数据.计划员为空', '不拦截；计划员空值展示「—」，照常计算'],
    ['6', '无可采购件 / 无有效采购合同', '无最新可采购件且人工调整可采购件为空', '不拦截；不依赖合同或最新可采购件取参数，MOQ 取配件主数据.MOQ（为空按 1 处理），供应商取配件默认供应商（为空展示「—」）'],
    ['7', '多供应商', '同一配件有多个有效合同，且存在供应商配件关系表.是否默认供应商为空', '不拦截；默认供应商为空时供应商展示「—」或「多供应商待指定」，MOQ 取配件主数据.MOQ，照常计算'],
    ['8', '联合 MOQ 凑单超量', '联合 MOQ 组内存在凑 MOQ 量 ＞ 最大可凑量', '预计划不做联合 MOQ 凑单，不判断、不拦截；计划数量只按本配件 MOQ 向上取整'],
    ['9', '成套采购组无有效合同', '成套采购组内有零件无最新可采购件且人工调整可采购件为空', '预计划不做成套采购配平，不判断、不拦截；按单件独立计算'],
    ['10', '成套采购组凑单超量', '成套采购组凑单后超过目标库存', '不拦截；按单件独立计算'],
    ['11', '一次买断件', '配件主数据.是否一次买断＝是', '不拦截；是否一次买断不影响预计划，按预测值正常计算'],
    ['12', '直供件', '配件主数据.采购类别＝直供', '不拦截；按预测值正常计算'],
    ['13', '活动零件', '配件主数据.是否活动件＝是', '不拦截；活动标记不影响预计划，按预测值正常计算'],
    ['14', '手工下单', '手工创建的订单', '预计划不涉及手工单，不判断、不拦截，正常生成'],
    ['15', '未圆整（预测值含小数）', '是否取整＝否，存在含小数的年份预测值', '不拦截；生成时对含小数的年份预测值按四舍五入取整后，再代入预计划计算'],
    ['16', '缺预期库存数据', '预期库存表无该配件记录，或库存相关字段为空', '不拦截；预期库存数量、可用库存数量、欠交数量、供应商在途数量、库间在途数量、缺货数量均按 0 处理，扣减后合计＝预测合计，照常计算'],
    ['17', 'MOQ 未维护', '配件主数据.MOQ 为空或 ≤ 0', '不拦截；按 MOQ＝1 处理，计划数量＝ROUNDUP(扣减后合计, 0)，差异分摊照常'],
    ['18', '停产时间未维护', '按 EOP 年份模式生成时，配件未维护停产时间', '不拦截；买断区间按「生成当年 ~ 生成当年+9」兜底，停产时间展示「—」，计算说明标注按 10 年全周期处理'],
    ['19', '供应商未维护', '配件默认供应商为空', '不拦截；供应商展示「—」，MOQ 按配件主数据取值，照常计算'],
    ['20', '预测合计或扣减后合计为 0', '第 1～10 年预测值合计为 0，或扣除预期库存后合计为 0', '不拦截；计划数量＝0，第 1～10 年预计划预测值均为 0，仍保留该行'],
], [45, 150, 220, 380]))
parts.append('<p><b>说明</b>：审批状态仍是唯一硬前置条件——仅「已审批」页签且审批通过的配件可生成预计划；未审批配件、或「生成预计划」入口下未勾选的配件不生成，不属于可无视的拦截。第 1～14 项为采购计划原拦截规则在预计划中的兼容处理，第 15～20 项为预计划计算所需数据的兜底规则。</p>')

content = ''.join(parts)
print('content len', len(content))

c = fetch()
if '登记日期与登记原因' in c and '批量圆整范围调整' in c:
    print('SKIP: 2.4 already filled')
else:
    assert H2_ID in c, 'h2 not found'
    assert update('block_insert_after', content, block_id=H2_ID), 'insert failed'

# 校验
c2 = fetch()
i = c2.find('seq-marker="2.4"')
seg = c2[i:]
txt = html.unescape(re.sub('<[^>]+>', '', seg))
print('\n=== CHECK ===')
for kw in ['2.4', '登记日期与登记原因', '批量圆整范围调整', '新增「采购组织」查询条件', '生成预计划无视拦截条件', '拦截条件与处理方案', '最多 20 个字', '未勾选时对当前查询条件下全部零件圆整', 'MOQ＝1', 'ROUNDUP']:
    print(' ', kw, kw in txt or kw in seg)
print(' h3 count', seg.count('<h3'), 'h4 count', seg.count('<h4'), 'tables', seg.count('<table'), 'ol', seg.count('<ol>'))
print(' headings:', [html.unescape(re.sub('<[^>]+>', '', m.group(2))) for m in re.finditer(r'<h([3-4])[^>]*seq-marker="([^"]*)"[^>]*>(.*?)</h\1>', seg, re.S)] if False else re.findall(r'seq-marker="(2\.4(?:\.\d+)*)"', seg))
print('\n--- preview ---')
print(txt[:1500])
