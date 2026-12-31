# -*- coding: utf-8 -*-
"""在 VRCMdVT43oj0aWxkZGacSYIjnkc 中写入「订单满足率计算逻辑」单模块。"""
import html
import json
import subprocess

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'VRCMdVT43oj0aWxkZGacSYIjnkc'
DICT = 'https://rv5ng7gbiu.feishu.cn/wiki/KhRtweL2viSQu3kvHzRcdnL8n1b?sheet='


def E(s):
    return html.escape(str(s), quote=True)


def link(sid, label):
    return ('<a href="%s%s"><span text-color="rgb(100,37,208)">%s</span></a>'
            % (DICT, sid, E(label)))


def p(s):
    return '<p>%s</p>' % s


def h(level, marker, text):
    return '<h%d seq="auto" seq-level="auto" seq-marker="%s">%s</h%d>' % (
        level, E(marker), E(text), level)


def ol(items):
    return '<ol>' + ''.join('<li>%s</li>' % it for it in items) + '</ol>'


def ul(items):
    return '<ul>' + ''.join('<li>%s</li>' % it for it in items) + '</ul>'


def table(cols, rows):
    out = ['<table><colgroup>' + ''.join('<col width="%d"/>' % w for w in cols) + '</colgroup>']
    out.append('<thead><tr>' + ''.join('<th><p><b>%s</b></p></th>' % h for h in rows[0]) + '</tr></thead>')
    out.append('<tbody>')
    for r in rows[1:]:
        out.append('<tr>' + ''.join('<td>%s</td>' % p(c) for c in r) + '</tr>')
    out.append('</tbody></table>')
    return ''.join(out)


ORDER = lambda f: link('1lrytH', '历史订单') + '.' + E(f)
ORDER_EXT = lambda f: link('0EkPBH', '历史订单') + '.' + E(f)
BO = lambda f: link('11gvBF', 'BO表') + '.' + E(f)
MAT = lambda f: link('3qakMe', '配件主数据') + '.' + E(f)

parts = []
A = parts.append

A(h(1, '1.', '订单满足率计算逻辑'))

A(h(2, '1.1', '指标定义与计算公式'))
A(p('订单行满足率 = （1 − 有缺货的订单行数 ÷ 有效订单总行数）× 100%'))
A(ul([
    '有效订单行 = 排除取消行（' + ORDER('cancel_qty') + ' = ' + ORDER('order_qty')
    + ' 的行），即 ' + ORDER('cancel_qty') + ' < ' + ORDER('order_qty') + ' 的订单行；取消行不计入分母，也不计入分子。',
    '有缺货的订单行 = 有效订单行中关联到 ' + BO('Uncf qty') + ' > 0 的订单行（下单时刻总仓与分仓均无可用库存，即 network loss fill 行）。',
    '统计口径按「订单行」计数，不按订单数量或金额加权；汇总行须先汇总分子、分母再相除，不得对每日满足率取算术平均。',
]))
A(p('与蓝图指标对应关系：总订单行 ＝ 有效订单总行数（分母）；network loss fill 订单行 ＝ 有缺货的订单行数（分子）；loss fill 订单行 ＝ 首发仓不满足但全网调拨满足的订单行（单独展示，计入分母、不计入分子）。'))

A(h(2, '1.2', '基础字段（按分类维度引用原始表）'))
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
    ['配件分类维度', 'ABC分类', MAT('abc_classification'), '全国 ABC 分类；分仓 ABC 分类见蓝图 BO 底表【待确认】'],
    ['配件分类维度', 'XYZ分类', MAT('xyz_classification'), '按蓝图取值来源；当前数据字典未收录该字段【待确认】'],
    ['配件分类维度', '品牌', '按配件号开头 02、28 识别', '依据蓝图 3.6.2.6.1；具体品牌映射【待确认】'],
    ['配件分类维度', '车型代码', MAT('vehicle_code'), 'dashboard 车型维度；BO 表对应 ' + BO('Car Model')],
    ['配件分类维度', '一级分类 / 二级分类', MAT('tier1_category') + ' / ' + MAT('tier2_category'), '配件分类下钻'],
    ['时效维度', '订单日期', ORDER('order_date'), '与 BO 表 ' + BO('Document Date') + ' 关联；按天度 / 月度统计'],
    ['时效维度', '运输单创建时间', ORDER_EXT('deliver_no_createtime'), '订单处理时间 ＝ 运输单创建时间 − 订单日期'],
    ['时效维度', '发票单创建时间', ORDER_EXT('invoice_no_createtime'), '运输时间 ＝ 发票单创建时间 − 运输单创建时间'],
    ['时效维度', '快照日期', BO('Snapshot Date'), '每日快照缓存的日期键'],
    ['度量值', '订单数量', ORDER('order_qty') + ' / ' + BO('Order Quantity'), '用于整行取消判定与订单金额核对'],
    ['度量值', '取消数量', ORDER('cancel_qty'), '有效订单判定：cancel_qty = order_qty 为取消行'],
    ['度量值', '缺货数量', ORDER('lack_qty'), '订单侧缺货标记，与 BO 表 Uncf qty 交叉核验'],
    ['度量值', 'BO 缺货数量', BO('Uncf qty'), 'BO 侧缺货判据：> 0 记为有缺货的订单行'],
    ['度量值', '运输单数量 / 发票单数量', ORDER_EXT('deliver_no_quantity') + ' / ' + ORDER_EXT('invoice_no_quantity'), 'end-to-end 履约明细'],
    ['度量值', '订单金额', ORDER('net_value') + ' / ' + BO('Net value'), '不含税金额，辅助分析'],
]
A(table([105, 150, 275, 250], FIELDS))

A(h(2, '1.3', '逐行计算步骤（每行均引用原始表）'))
A(ol([
    '<b>逐行取订单明细</b>：按统计日期从 ' + ORDER('order_date') + ' 筛选，逐条读取 ' + ORDER('order_no')
    + '、' + ORDER('material_code') + '、' + ORDER('dealer_code') + '、' + ORDER('order_qty')
    + '、' + ORDER('cancel_qty') + '、' + ORDER('lack_qty') + '、' + ORDER('warehouse_code')
    + '、' + ORDER('old_warehouse_code') + '，并关联 ' + MAT('abc_classification') + '、'
    + MAT('vehicle_code') + ' 等分类维度字段。',
    '<b>有效订单判定</b>：逐行判断 ' + ORDER('cancel_qty') + ' < ' + ORDER('order_qty')
    + '；等于时为整行取消，剔除该行。其余行记「有效订单行数 +1」。',
    '<b>关联 BO 表判缺货</b>：按 ' + ORDER('order_no') + ' = ' + BO('Sales Document') + '、'
    + ORDER('material_code') + ' = ' + BO('Material') + '、' + ORDER('dealer_code') + ' = ' + BO('Dealer')
    + '、' + ORDER('order_date') + ' = ' + BO('Document Date')
    + ' 关联（订单行号按 ' + BO('Item (SD)') + ' 匹配【历史订单表行键待确认】）。关联到 ' + BO('Uncf qty')
    + ' > 0 的行记「有缺货的订单行数 +1」，同时标记 network loss fill；用 ' + ORDER('lack_qty')
    + ' > 0 交叉核验，两表不一致时标异常并以 BO 表为准【待确认】。',
    '<b>区分 facing fill / loss fill</b>：首发仓 ' + ORDER('old_warehouse_code')
    + ' 直接满足且无 BO 缺货的行记 facing fill；首发仓不满足但全网调拨满足的行记 loss fill（蓝图 BO 底表 is loss fill = 是、is network loss fill = 否，该底表需接入 CSPP），计入分母、不计入分子。',
    '<b>每日快照缓存</b>：T+1 日对 T 日订单行做快照保存（快照日期取 ' + BO('Snapshot Date')
    + '），记录每行的分类维度值、有效订单标记、缺货标记与 facing / network 标记；记录订单创建当天的满足率情况，后续取消、补货或 BO 关闭不回写历史快照。',
    '<b>周期汇总与分类聚合</b>：天度、月度及「上个月 / 本月 / 过去12个月每月」均按时间范围内每日快照行汇总；按配件、品牌、仓库、车型、ABC分类等维度分组，先分别求和「有效订单总行数」与「有缺货的订单行数」，再代入公式计算订单行满足率，汇总行同法重算。',
]))

A(h(2, '1.4', '计算输出字段'))
OUTPUT = [
    ['字段名称', '取值 / 计算逻辑'],
    ['统计周期', '天度 / 月度；上个月、本月、过去12个月每月（按每日快照日期归集）'],
    ['统计维度', '配件、品牌、仓库、车型、ABC分类（XYZ分类、一级/二级分类支持下钻）'],
    ['指标类型', 'facing fill / network fill（区分首发仓满足与全网满足）'],
    ['有效订单总行数', '范围内每日快照有效订单行求和（排除 ' + ORDER('cancel_qty') + ' = ' + ORDER('order_qty') + ' 的行）'],
    ['loss fill 订单行', '范围内首发仓不满足、全网满足的订单行数'],
    ['network loss fill 订单行', '范围内关联 ' + BO('Uncf qty') + ' > 0 的订单行数，即「有缺货的订单行数」'],
    ['订单行满足率', '（1 − network loss fill 订单行 ÷ 有效订单总行数）× 100%，保留 2 位小数'],
    ['目标满足率', '取自 ' + link('Memdlk', '目标满足率配置') + '.target_fill_rate，用于对标达成情况'],
]
A(table([190, 590], OUTPUT))

A(h(2, '1.5', '计算实例（订单行级，单表多场景）'))
EXAMPLE = [
    ['订单号', '订单数量', '取消数量', '缺货数量', 'BO Uncf qty', '有效订单', '有缺货', '计数说明'],
    ['SO-001', '10', '0', '0', '0', '是', '否', '首发仓满足（facing fill）：计入分母'],
    ['SO-002', '5', '5', '0', '无记录', '否', '否', '整行取消：分母、分子均排除'],
    ['SO-003', '20', '5', '0', '0', '是', '否', '部分取消仍为有效行；全网调拨满足（loss fill）：计入分母'],
    ['SO-004', '8', '0', '0', '0', '是', '否', '首发仓不满足但全网满足（loss fill）：计入分母'],
    ['SO-005', '12', '2', '10', '10', '是', '是', '全网无库存产生 BO（network loss fill）：计入分母与分子'],
]
A(table([90, 80, 80, 80, 100, 80, 70, 300], EXAMPLE))
A(p('有效订单总行数 = 4（SO-001、SO-003、SO-004、SO-005）；有缺货的订单行数 = 1（SO-005）；订单行满足率 = （1 − 1 ÷ 4）× 100% = 75.00%。其中 loss fill 订单行 = 2（SO-003、SO-004），单独展示但不扣减满足率。'))

xml = ''.join(parts)
open('_or_module.xml', 'w', encoding='utf-8').write(xml)
print('XML LEN', len(xml))

r = subprocess.run(
    [NODE, RUNJS, 'docs', '+update', '--doc', DOC, '--command', 'append',
     '--doc-format', 'xml', '--content', '@_or_module.xml', '--as', 'user'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
print('APPEND', r.stdout[:600], r.stderr[:400])
j = json.loads(r.stdout)
assert j.get('ok'), j

f = subprocess.run(
    [NODE, RUNJS, 'docs', '+fetch', '--doc', DOC, '--detail', 'with-ids',
     '--scope', 'full', '--doc-format', 'xml', '--as', 'user'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
fj = json.loads(f.stdout)
c = fj['data']['document']['content']
open('_or_module_check.xml', 'w', encoding='utf-8').write(c)
print('REV', fj['data']['document']['revision_id'], 'LEN', len(c),
      'TABLES', c.count('<table'), 'H', c.count('<h1 ') + c.count('<h2 '),
      'LINKS', c.count('<a href='))
for kw in ['订单行满足率', 'cancel_qty', 'Uncf qty', 'Snapshot Date', '75.00%', 'network loss fill', 'xyz_classification']:
    print('OK  ' if kw in c else 'MISS', kw)
