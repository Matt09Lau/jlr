# -*- coding: utf-8 -*-
"""重建《服务水平达成报表-订单满足率达成》：先订单行底表，再基于底表的计算公式。"""
import html

DICT = 'https://rv5ng7gbiu.feishu.cn/wiki/KhRtweL2viSQu3kvHzRcdnL8n1b?sheet='


def E(s):
    return html.escape(str(s), quote=True)


def link(sid, label):
    return '<a href="%s%s"><span text-color="rgb(100,37,208)">%s</span></a>' % (DICT, sid, E(label))


def p(s):
    return '<p>%s</p>' % s


def h(level, marker, text):
    return '<h%d seq="auto" seq-level="auto" seq-marker="%s">%s</h%d>' % (level, E(marker), E(text), level)


def ol(items):
    return '<ol>' + ''.join('<li>%s</li>' % it for it in items) + '</ol>'


def ul(items):
    return '<ul>' + ''.join('<li>%s</li>' % it for it in items) + '</ul>'


def table(cols, rows):
    out = ['<table><colgroup>' + ''.join('<col width="%d"/>' % w for w in cols) + '</colgroup>']
    out.append('<thead><tr>' + ''.join('<th><p><b>%s</b></p></th>' % c for c in rows[0]) + '</tr></thead>')
    out.append('<tbody>')
    for r in rows[1:]:
        out.append('<tr>' + ''.join('<td>%s</td>' % p(c) for c in r) + '</tr>')
    out.append('</tbody></table>')
    return ''.join(out)


ORDER = lambda f: link('1lrytH', '历史订单') + '.' + E(f)
ORDER_EXT = lambda f: link('0EkPBH', '历史订单') + '.' + E(f)
BO = lambda f: link('11gvBF', 'BO表') + '.' + E(f)
MAT = lambda f: link('3qakMe', '配件主数据') + '.' + E(f)
CONF = lambda f: link('Memdlk', '目标满足率配置') + '.' + E(f)

parts = []
A = parts.append

# ======================= 第一章：底表 =======================
A(h(1, '1.', '订单行底表构造'))

A(h(2, '1.1', '底表粒度与核心机制'))
A(p('底表表名：<b>dwd_order_line_fillrate（订单行满足率底表）</b>；一行 = 一个订单行，主键为 '
    + ORDER('order_no') + ' + 订单行标识（' + BO('Item (SD)') + '，历史订单表行键【待确认】）。'
    '订单行全生命周期只保留一条记录，不按日期拆行、不存每日快照。'))
A(ul([
    '<b>BO 有延迟且动态</b>：订单行产生 BO 往往晚于下单日期，且 BO 会随补货、调拨在后续日期消失；'
    '因此不能用「统计当天的最新 BO 表」直接回算历史订单是否缺货。',
    '<b>每日打标、一次固化</b>：每天跑批取<b>当日最新的 ' + BO('Snapshot Date') + ' 分区</b>（最新 BO 表），'
    '与底表订单行匹配，命中的订单行打上「是否BO ＝ 是」标签，同时记录打标日期；'
    '标签一旦打上即固化，<b>不随后续 BO 表数据消除而消除</b>，已为「是」的行不再重判。',
    '<b>打标规则只做单向流转</b>：是否BO 只允许「否 → 是」，禁止「是 → 否」；'
    '未命中最新 BO 表的行保持原标签，历史打标结果不回写、不删除。',
]))

A(h(2, '1.2', '基础字段（按蓝图分类维度引用原始表）'))
FIELDS = [
    ['分类维度', '字段名称', '取值来源（原始表.字段）', '用途 / 口径'],
    ['订单维度', '订单号', ORDER('order_no'), '与 BO 表 ' + BO('Sales Document') + ' 关联的主键'],
    ['订单维度', '订单行标识', BO('Item (SD)'), '与订单行一一对应；历史订单表行键【待确认】'],
    ['订单维度', '配件号', ORDER('material_code'), '与 BO 表 ' + BO('Material') + '、配件主数据关联'],
    ['订单维度', '最新替代件号', ORDER('new_material_code'), '替代链归并口径'],
    ['订单维度', '经销商编码', ORDER('dealer_code'), '与 BO 表 ' + BO('Dealer') + ' 关联；区分经销商 / trader'],
    ['订单维度', '订单类型', ORDER('order_type'), '区分常规 / 紧急订单'],
    ['订单维度', '销售组织', ORDER('sales_organization'), '区分 CJLR / JLR / JLRC'],
    ['仓库维度', '仓库编码（实发仓库）', ORDER('warehouse_code'), 'dashboard 仓库维度；与 BO 表 ' + BO('Plant') + ' 对应'],
    ['仓库维度', '仓库编码（首发仓库）', ORDER('old_warehouse_code'), '判定 facing fill / loss fill 的首发仓'],
    ['配件分类维度', 'ABC分类', MAT('abc_classification'), '全国 ABC 分类；分仓 ABC 分类【待确认】'],
    ['配件分类维度', 'XYZ分类', MAT('xyz_classification'), '按蓝图取值来源；当前数据字典未收录该字段【待确认】'],
    ['配件分类维度', '品牌', '按配件号开头 02、28 识别', '依据蓝图 3.6.2.6.1；具体品牌映射【待确认】'],
    ['配件分类维度', '车型代码', MAT('vehicle_code'), 'dashboard 车型维度；BO 表对应 ' + BO('Car Model')],
    ['配件分类维度', '一级分类 / 二级分类', MAT('tier1_category') + ' / ' + MAT('tier2_category'), '配件分类下钻'],
    ['时效维度', '订单日期', ORDER('order_date'), '与 BO 表 ' + BO('Document Date') + ' 关联；满足率周期归属键'],
    ['时效维度', '运输单创建时间', ORDER_EXT('deliver_no_createtime'), '订单处理时间 ＝ 运输单创建时间 − 订单日期'],
    ['时效维度', '发票单创建时间', ORDER_EXT('invoice_no_createtime'), '运输时间 ＝ 发票单创建时间 − 运输单创建时间'],
    ['度量值', '订单数量', ORDER('order_qty') + ' / ' + BO('Order Quantity'), '用于有效订单判定与订单金额核对'],
    ['度量值', '取消数量', ORDER('cancel_qty'), '有效订单判定：cancel_qty = order_qty 为整行取消'],
    ['度量值', '缺货数量', ORDER('lack_qty'), '订单侧缺货标记，与 BO 表交叉核验'],
    ['度量值', 'BO 缺货数量', BO('Uncf qty'), '打标判据：当日最新 BO 表中 &gt; 0 即打「是否BO ＝ 是」'],
    ['度量值', '运输单数量 / 发票单数量', ORDER_EXT('deliver_no_quantity') + ' / ' + ORDER_EXT('invoice_no_quantity'), 'end-to-end 履约明细'],
    ['度量值', '订单金额', ORDER('net_value') + ' / ' + BO('Net value'), '不含税金额，辅助分析'],
]
A(table([105, 150, 275, 250], FIELDS))

A(h(2, '1.3', '打标字段与固化规则'))
TAG = [
    ['字段名称', '取值 / 计算逻辑', '来源', '固化规则'],
    ['是否有效订单行', '是 / 否：' + ORDER('cancel_qty') + ' &lt; ' + ORDER('order_qty') + ' 为是，等于为否',
     ORDER('cancel_qty') + '、' + ORDER('order_qty'), '订单行创建时确定，取消行不进入满足率分子分母'],
    ['是否BO', '是 / 否：初始为否；每日与最新 BO 表匹配且 ' + BO('Uncf qty') + ' &gt; 0 时置「是」',
     BO('Snapshot Date') + '、' + BO('Uncf qty'), '只做「否 → 是」；一旦为是永久固化，BO 后续消除也不改回否'],
    ['BO打标日期', '首次置「是否BO ＝ 是」当日所取 ' + BO('Snapshot Date') + '；未命中为空',
     BO('Snapshot Date'), '首次打标时写入，之后不更新'],
    ['BO延迟天数', 'BO打标日期 − ' + ORDER('order_date') + '（天）；未打标为空',
     '本底表两字段', '用于分析 BO 产生延迟，不参与满足率计算'],
    ['facing / loss fill', '首发仓 ' + ORDER('old_warehouse_code') + ' 满足为 facing fill；首发仓不满足但全网满足为 loss fill',
     ORDER('old_warehouse_code') + '、本底表.是否BO', '单独展示；loss fill 计入分母、不扣分子'],
]
A(table([110, 260, 190, 220], TAG))
A(p('两表缺货判定交叉核验：' + ORDER('lack_qty') + ' &gt; 0 与 ' + BO('Uncf qty')
   + ' &gt; 0 不一致时标异常，打标以最新 BO 表为准【待确认】。'))

A(h(2, '1.4', '每日构造步骤'))
A(ol([
    '<b>订单行初始化</b>：按 ' + ORDER('order_date') + ' 增量读取 ' + ORDER('order_no') + '、'
    + ORDER('material_code') + '、' + ORDER('dealer_code') + '、' + ORDER('order_qty') + '、'
    + ORDER('cancel_qty') + '、' + ORDER('warehouse_code') + '、' + ORDER('old_warehouse_code')
    + '，关联 ' + MAT('abc_classification') + '、' + MAT('vehicle_code') + '、'
    + ORDER_EXT('deliver_no_createtime') + ' 等，一行一订单行写入底表；'
    + ORDER('cancel_qty') + ' = ' + ORDER('order_qty') + ' 的行记「是否有效订单行 ＝ 否」。',
    '<b>取当日最新 BO 表</b>：按 ' + BO('Snapshot Date') + ' 取当日最新分区，作为当天打标依据；'
    '历史 BO 分区仅用于回溯 BO 存量，不再参与打标。',
    '<b>订单行匹配</b>：按 ' + ORDER('order_no') + ' = ' + BO('Sales Document') + '、'
    + ORDER('material_code') + ' = ' + BO('Material') + '、' + ORDER('dealer_code') + ' = ' + BO('Dealer')
    + '、' + ORDER('order_date') + ' = ' + BO('Document Date')
    + ' 及订单行标识（' + BO('Item (SD)') + '，订单表行键【待确认】）逐行关联。',
    '<b>固化打标</b>：仅对「是否BO ＝ 否」的订单行执行——若最新 BO 表该行 ' + BO('Uncf qty')
    + ' &gt; 0，则置「是否BO ＝ 是」并写入「BO打标日期 ＝ 当日 ' + BO('Snapshot Date')
    + '」；已为「是」的行跳过重判，BO 后续消除也不清标签。',
]))

A(h(2, '1.5', '构造实例（BO 延迟与固化）'))
A(p('以订单行 SO-005 为例，订单日期 2026/12/01；每日均取当天最新 BO 表给该行打标：'))
CASE = [
    ['跑批日期（最新 BO 表 Snapshot Date）', '最新 BO 表该行 Uncf qty', '底表「是否BO」', 'BO打标日期', '说明'],
    ['2026/12/01', '无记录', '否', '空', '下单当天 BO 尚未产生（BO 延迟），不打标'],
    ['2026/12/02', '10', '是', '2026/12/02', '首次命中最新 BO 表，打标并固化；BO延迟天数 = 1'],
    ['2026/12/03', '0（BO 已消除）', '是', '2026/12/02', '标签不随 BO 消除而消除，不回写、不清空'],
]
A(table([190, 145, 105, 115, 225], CASE))
A(p('结论：底表最终只保留 SO-005 一行记录，「是否BO ＝ 是」永久固化；'
    '对 12 月订单满足率统计时该行始终计为有缺货订单行，避免了用 12/03 及之后 BO 表回算导致的满足率虚高。'))

# ======================= 第二章：计算公式 =======================
A(h(1, '2.', '基于底表的订单满足率计算公式'))

A(h(2, '2.1', '计算公式与口径'))
A(p('<b>订单行满足率 = （1 − 有BO标签的有效订单行数 ÷ 有效订单总行数）× 100%</b>'))
A(ul([
    '<b>有效订单总行数（分母）</b>：底表中「是否有效订单行 ＝ 是」的订单行数，即 ' + ORDER('cancel_qty')
    + ' &lt; ' + ORDER('order_qty') + ' 的行；整行取消不计入分母。',
    '<b>有BO标签的有效订单行数（分子）</b>：底表中「是否有效订单行 ＝ 是 且 是否BO ＝ 是」的订单行数，'
    '即已固化 BO 标签的行，对应蓝图 network loss fill 订单行。',
    '<b>周期归属</b>：按底表 ' + ORDER('order_date') + ' 归集到天度 / 月度 / 上个月 / 本月 / 过去12个月每月，'
    '不按「BO打标日期」归集；BO 延迟打标后重算对应订单日期所在周期即可，底表标签不回退。',
    '<b>聚合口径</b>：按订单行计数，不按数量或金额加权；汇总时先汇总分子、分母再相除，不得对日率取算术平均。',
    '<b>与蓝图对应</b>：总订单行 ＝ 有效订单总行数；network loss fill 订单行 ＝ 有BO标签的有效订单行数；'
    'loss fill 订单行（首发仓不满足、全网调拨满足）单独展示，计入分母、不扣分子。',
]))

A(h(2, '2.2', '计算步骤'))
A(ol([
    '<b>筛选统计周期</b>：按 ' + ORDER('order_date') + ' ∈ 统计周期过滤 ' + E('dwd_order_line_fillrate')
    + '（如本月、上月、过去12个月每月）。',
    '<b>按维度分组</b>：按配件、品牌、仓库（实发 / 首发）、车型、ABC分类、XYZ分类、销售组织、经销商等'
    '底表分类维度字段分组；各维度取值均可回溯 1.2 所列原始表。',
    '<b>计算分母</b>：每组 COUNT(是否有效订单行 ＝ 是)。',
    '<b>计算分子</b>：每组 COUNT(是否有效订单行 ＝ 是 且 是否BO ＝ 是)，直接取底层固化的「是否BO」标签，'
    '不再回关联 ' + BO('Uncf qty') + '。',
    '<b>代入公式</b>：（1 − 分子 ÷ 分母）× 100%，保留 2 位小数；与 ' + CONF('target_fill_rate')
    + ' 对标达成情况。',
]))

A(h(2, '2.3', '计算输出字段'))
OUT = [
    ['字段名称', '取值 / 计算逻辑'],
    ['统计周期', '天度 / 月度；上个月、本月、过去12个月每月（按 ' + ORDER('order_date') + ' 归集）'],
    ['统计维度', '配件、品牌、仓库、车型、ABC分类（XYZ分类、一级/二级分类支持下钻）'],
    ['指标类型', 'facing fill / network fill（区分首发仓满足与全网满足）'],
    ['有效订单总行数', 'COUNT(是否有效订单行 ＝ 是)'],
    ['loss fill 订单行', '首发仓不满足、全网调拨满足的订单行数，单独展示'],
    ['network loss fill 订单行', 'COUNT(是否有效订单行 ＝ 是 且 是否BO ＝ 是)'],
    ['订单行满足率', '（1 − network loss fill 订单行 ÷ 有效订单总行数）× 100%，保留 2 位小数'],
    ['目标满足率', '取自 ' + CONF('target_fill_rate') + '，用于对标达成情况'],
]
A(table([190, 590], OUT))

A(h(2, '2.4', '计算实例（基于底表，单表多场景）'))
EX = [
    ['订单号', '订单数量', '取消数量', '是否有效订单行', '是否BO（固化）', '计数说明'],
    ['SO-001', '10', '0', '是', '否', '首发仓满足（facing fill）：计入分母'],
    ['SO-002', '5', '5', '否', '否', '整行取消：分子分母均排除'],
    ['SO-003', '20', '5', '是', '否', '部分取消仍为有效行；全网调拨满足（loss fill）：计入分母'],
    ['SO-004', '8', '0', '是', '否', '首发仓不满足但全网满足（loss fill）：计入分母'],
    ['SO-005', '12', '2', '是', '是', '12/02 打标固化，12/03 BO 消除后仍为是：计入分母与分子'],
]
A(table([100, 90, 90, 130, 130, 240], EX))
A(p('有效订单总行数 = 4（SO-001、SO-003、SO-004、SO-005）；'
    '有BO标签的有效订单行数 = 1（SO-005）；'
    '订单行满足率 = （1 − 1 ÷ 4）× 100% = <b>75.00%</b>。'
    '其中 loss fill 订单行 = 2（SO-003、SO-004），单独展示但不扣减满足率。'))

xml = ''.join(parts)
open('_or_v3_new.xml', 'w', encoding='utf-8').write(xml)
print('XML LEN', len(xml), 'BLOCKS', len(parts))
