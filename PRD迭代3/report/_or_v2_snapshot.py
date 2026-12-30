# -*- coding: utf-8 -*-
"""目标文档 VRCMdVT...：统一 BO 动态口径并追加「订单行日快照底表设计」模块。"""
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
    out.append('<thead><tr>' + ''.join('<th><p><b>%s</b></p></th>' % x for x in rows[0]) + '</tr></thead>')
    out.append('<tbody>')
    for r in rows[1:]:
        out.append('<tr>' + ''.join('<td>%s</td>' % p(c) for c in r) + '</tr>')
    out.append('</tbody></table>')
    return ''.join(out)


ORDER = lambda f: link('1lrytH', '历史订单') + '.' + E(f)
ORDER_EXT = lambda f: link('0EkPBH', '历史订单') + '.' + E(f)
BO = lambda f: link('11gvBF', 'BO表') + '.' + E(f)
MAT = lambda f: link('3qakMe', '配件主数据') + '.' + E(f)


def cli(args):
    r = subprocess.run([NODE, RUNJS] + args, capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    j = json.loads(r.stdout)
    assert j.get('ok'), (args[:6], str(j)[:500])
    return j


def replace(bid, content):
    cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace',
         '--doc-format', 'xml', '--block-id', bid, '--content', content, '--as', 'user'])
    print('REPLACE', bid, content[:48].replace('\n', ' '))


# ---------- 一、口径同步：修正 1.1 / 1.3 / 1.4 中与动态 BO 冲突的表述 ----------
replace('doxcnu0AYaqdADb0o5MfphocSIB',
        '<li>有缺货的订单行 = 有效订单行在<b>订单创建日快照</b>中关联到 '
        + BO('Uncf qty') + ' > 0 的订单行（下单时刻总仓与分仓均无可用库存，即 network loss fill 行）；'
        'BO 后续消失不回写创建日快照。</li>')

replace('doxcn4HnpYObjGyIIgLxiyFSWTf',
        '<li seq-marker="5. "><b>每日快照缓存</b>：T+1 日对 T 日订单行做快照保存（快照日期取 '
        + BO('Snapshot Date') + '），按「订单行 × 快照日期」逐日固化分类维度值、有效订单标记、当日 BO 数量与状态、'
        'facing / network 标记；因 BO 是动态信息，当日产生的 BO 记在当日快照，后续 BO 消失只新增新快照，'
        '不回写历史快照，保证创建当天是 BO 的订单行永远记为 BO。</li>')

replace('doxcnRe5D6bjqLWO4AmCtbFEv3c',
        '<li seq-marker="6. "><b>周期汇总与分类聚合</b>：天度、月度及「上个月 / 本月 / 过去12个月每月」'
        '均按订单创建日期（' + ORDER('order_date') + '）归集，只取创建日快照中 is_denominator = 是 的行'
        '（每条订单行在周期内仅计 1 次，避免多日快照重复计数）；按配件、品牌、仓库、车型、ABC分类等维度分组，'
        '先分别求和「有效订单总行数」与「有缺货的订单行数」，再代入公式计算订单行满足率，汇总行同法重算。'
        '每日 BO 存量按快照日期单独统计，不用于订单行满足率。</li>')

replace('doxcneo4lC9SSRRLtwE9wu8AZcf',
        '天度 / 月度；上个月、本月、过去12个月每月（按订单创建日 ' + ORDER('order_date')
        + ' 归集，取创建日快照）')

replace('doxcnEwWxWgcSvpoJHHenkqM3BW',
        '范围内创建日快照 is_denominator = 是 的订单行数（排除 ' + ORDER('cancel_qty')
        + ' = ' + ORDER('order_qty') + ' 的取消行，每条订单行仅计 1 次）')

replace('doxcn1NG3iE7QH31axWUadpkCne',
        '范围内创建日快照 is_numerator = 是 的订单行数，即「有缺货的订单行数」（创建日 '
        + BO('Uncf qty') + ' > 0；后续 BO 消失不改历史）')

replace('doxcnUZUlsuqqV5uk8QZDodp3gb',
        '（1 − network loss fill 订单行 ÷ 有效订单总行数）× 100%，保留 2 位小数；'
        '先汇总分子、分母再相除，不对每日满足率取平均')

# ---------- 二、追加底表设计模块 ----------
parts = []
A = parts.append
A(h(1, '2.', '订单行日快照底表设计'))

A(h(2, '2.1', '设计目标与核心原则'))
A(p('BO 是动态信息：同一订单行可能下单即 BO、数日后 BO 关闭。订单满足率必须回答「订单创建当天是否满足」，因此不能直接用当前时点的 BO 表回算历史。'))
A(ul([
    '<b>按日固化</b>：每天把当日订单行与当日 BO 状态落成一条快照，当日 BO 产生记在当日；后续 BO 消失只影响后续快照，当日快照永久保留 is_bo = 是。',
    '<b>历史不可回写</b>：快照按日分区，只追加、不更新历史分区；订单后续取消、BO 关闭、配件分类调整均不修正历史快照，保证跨周期口径可比。',
    '<b>主指标去重</b>：订单行满足率只取创建日快照（snapshot_date = order_date）且 is_denominator = 是 的行，每条订单行在一个统计周期内仅计 1 次；每日轨迹快照仅用于 BO 存量、持续天数与原因分析。',
    '<b>单点标记</b>：底表固化 is_denominator、is_numerator 两个布尔标记，统计 SQL 直接按标记求和，不依赖易变文案或临时关联 BO 表。',
]))

A(h(2, '2.2', '底表粒度与生成规则'))
SNAP = [
    ['项目', '设计'],
    ['表名', 'dwd_order_line_daily_snapshot（订单行日快照底表）'],
    ['粒度 / 主键', '1 行 = 1 个订单行 × 1 个快照日期；主键 snapshot_date + order_no + order_line_no'],
    ['分区与写入', '按 snapshot_date 日分区；append-only，历史分区只读不回写'],
    ['生成时点', 'T+1 日仓库打单后（每日 10 点）跑批，采集 T 日 ' + ORDER('order_date')
     + ' 订单行与 T 日 ' + BO('Snapshot Date') + ' 的 BO 状态'],
    ['快照范围', 'T 日全部有效/已取消订单行 + T 日 BO 表中未关闭的订单行（含跨日未清 BO）；'
     '已关闭但仍需轨迹的订单行按 order_date 起至 BO 关闭日逐日补记'],
    ['创建日判定', 'is_create_day = 是，当且仅当 snapshot_date = ' + ORDER('order_date') + '；否则为 否'],
]
A(table([150, 630], SNAP))

A(h(2, '2.3', '底表字段设计（逐字段指向原始表）'))
COLS = [
    ['字段分组', '字段名称（英文）', '类型', '取值来源 / 计算规则'],
    ['快照与主键', 'snapshot_date 快照日期', 'date', BO('Snapshot Date') + '（分区键、日快照日期）'],
    ['快照与主键', 'order_date 订单日期', 'date', ORDER('order_date') + '（周期归属键，创建日快照识别）'],
    ['快照与主键', 'order_no 客户订单号', 'string', ORDER('order_no') + ' / ' + BO('Sales Document')],
    ['快照与主键', 'order_line_no 订单行号', 'string', BO('Item (SD)') + '【历史订单表行键待确认】'],
    ['快照与主键', 'is_create_day 是否创建日快照', '是/否', 'IF(snapshot_date = order_date, 是, 否)'],
    ['订单维度', 'material_code 配件号', 'string', ORDER('material_code') + ' / ' + BO('Material')],
    ['订单维度', 'new_material_code 最新替代件号', 'string', ORDER('new_material_code')],
    ['订单维度', 'dealer_code 经销商编码', 'string', ORDER('dealer_code') + ' / ' + BO('Dealer')],
    ['订单维度', 'sales_organization 销售组织', 'string', ORDER('sales_organization')],
    ['订单维度', 'order_type 订单类型', 'string', ORDER('order_type')],
    ['订单维度', 'order_qty 订单数量', 'bigint', ORDER('order_qty')],
    ['订单维度', 'cancel_qty 取消数量', 'int', ORDER('cancel_qty')],
    ['订单维度', 'net_value 订单金额', 'decimal', ORDER('net_value')],
    ['仓库维度', 'warehouse_code 实发仓库编码', 'string', ORDER('warehouse_code')],
    ['仓库维度', 'old_warehouse_code 首发仓库编码', 'string', ORDER('old_warehouse_code')],
    ['仓库维度', 'plant BO工厂/发货仓', 'string', BO('Plant')],
    ['分类维度', 'abc_classification ABC分类', 'string', MAT('abc_classification') + '（创建日固化；分仓 ABC【待确认】）'],
    ['分类维度', 'xyz_classification XYZ分类', 'string', MAT('xyz_classification') + '【字典未收录，待确认】'],
    ['分类维度', 'brand 品牌', 'string', '按配件号开头 02、28 识别【映射待确认】'],
    ['分类维度', 'vehicle_code 车型代码', 'string', MAT('vehicle_code') + ' / ' + BO('Car Model')],
    ['分类维度', 'tier1_category / tier2_category 一/二级分类', 'string', MAT('tier1_category') + ' / ' + MAT('tier2_category')],
    ['满足率标记', 'is_valid_order 是否有效订单', '是/否', 'IF(' + ORDER('cancel_qty') + ' < ' + ORDER('order_qty') + ', 是, 否)，创建日固化'],
    ['满足率标记', 'bo_uncf_qty 当日BO缺货数量', 'bigint', BO('Uncf qty') + '（当日无记录记 0）'],
    ['满足率标记', 'is_bo 当日是否BO', '是/否', 'IF(bo_uncf_qty > 0, 是, 否)，逐日固化不回写'],
    ['满足率标记', 'lack_qty 订单侧缺货数量', 'bigint', ORDER('lack_qty') + '（与 bo_uncf_qty 交叉核验）'],
    ['满足率标记', 'fill_type 满足类型', '枚举', 'FACING_FILL / LOSS_FILL / NETWORK_LOSS_FILL（当日状态）'],
    ['满足率标记', 'is_denominator 计入分母', '是/否', 'IF(is_create_day = 是 AND is_valid_order = 是, 是, 否)'],
    ['满足率标记', 'is_numerator 计入分子', '是/否', 'IF(is_denominator = 是 AND is_bo = 是, 是, 否)'],
    ['BO分析', 'bo_age_days 当日BO未清天数', 'int', BO('Pending Age (days)')],
    ['BO分析', 'bo_first_date / bo_close_date / bo_duration_days', 'date/date/int', '由每日快照轨迹回填至创建日快照，仅用于分析，不改 is_bo'],
    ['BO分析', 'bo_reason_sys / bo_reason_manual', 'string', '蓝图 BO 原因底表（系统自动推荐 / 业务手工维护，需接入 CSPP）'],
    ['时效', 'deliver_no_createtime / invoice_no_createtime', 'timestamp', ORDER_EXT('deliver_no_createtime') + ' / ' + ORDER_EXT('invoice_no_createtime')],
    ['时效', 'order_process_hours / transport_hours', 'decimal', '运输单创建时间 − 订单日期；发票单创建时间 − 运输单创建时间'],
]
A(table([90, 200, 70, 420], COLS))

A(h(2, '2.4', '不同维度、不同周期的统计规则'))
RULE = [
    ['统计场景', '筛选条件', '汇总方式'],
    ['订单行满足率（主指标）', 'order_date ∈ 统计周期 AND is_denominator = 是（即仅创建日快照）',
     '按维度分组，SUM(is_denominator) 得有效订单总行数，SUM(is_numerator) 得有缺货订单行数，代入公式；汇总行同法重算'],
    ['每日 BO 存量监控', 'snapshot_date ∈ 统计周期 AND is_bo = 是',
     '按 snapshot_date 与维度统计当日仍 BO 的订单行数；同一订单行跨日各计 1 次，不用于满足率'],
    ['BO 原因分析', 'order_date ∈ 统计周期 AND is_numerator = 是，关联 bo_reason_sys / bo_reason_manual',
     '按未满足原因、配件、仓库、车型、ABC分类分组统计缺货订单行数与占比'],
    ['end-to-end 时效', 'order_date ∈ 统计周期 AND is_create_day = 是',
     '统计订单处理时间、运输时间分段占比，超规定到达时间的订单行做原因分析'],
]
A(table([150, 260, 370], RULE))
A(p('支持的分类维度：配件、品牌、仓库（实发 / 首发）、车型、ABC分类、XYZ分类、一级/二级分类、销售组织、经销商；'
    '统计周期：天度、月度、上个月、本月、过去12个月每月。所有维度与周期共用同一套 is_denominator / is_numerator 标记，不另写计算口径。'))

A(h(2, '2.5', 'BO 动态变化实例（为什么必须按日固化）'))
DEMO = [
    ['snapshot_date', 'is_create_day', 'bo_uncf_qty', 'is_bo', 'is_denominator', 'is_numerator', '说明'],
    ['2026/12/01', '是', '10', '是', '是', '是', '订单行 SO-005 下单即 BO；创建日快照固化，12 月满足率记 1 条缺货订单行'],
    ['2026/12/02', '否', '10', '是', '否', '否', 'BO 持续，轨迹留痕，不重复计入满足率；当日 BO 存量含本行'],
    ['2026/12/03', '否', '0', '否', '否', '否', 'BO 关闭，仅新增当日快照；2026/12/01 快照不回写，该行在 12 月仍计为 BO'],
]
A(table([95, 95, 85, 60, 100, 95, 350], DEMO))
A(p('结论：若直接用当前 BO 表回算，12/03 之后 SO-005 会被误判为「未缺货」，12 月满足率虚高；'
    '按本底表取创建日快照，历史结果稳定可追溯，同时每日轨迹仍可还原 BO 持续 2 天、关闭于 12/03。'))

content = ''.join(parts)
open('_or_v2_module.xml', 'w', encoding='utf-8').write(content)
print('NEW MODULE XML LEN', len(content))
j = cli(['docs', '+update', '--doc', DOC, '--command', 'append',
         '--doc-format', 'xml', '--content', '@_or_v2_module.xml', '--as', 'user'])
print('APPEND REV', j['data']['document']['revision_id'])

f = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids',
         '--scope', 'full', '--doc-format', 'xml', '--as', 'user'])
c = f['data']['document']['content']
open('_or_v2_final.xml', 'w', encoding='utf-8').write(c)
print('FINAL REV', f['data']['document']['revision_id'], 'LEN', len(c),
      'TABLES', c.count('<table'), 'H', c.count('<h1 ') + c.count('<h2 '),
      'LINKS', c.count('<a href='))
for kw in ['dwd_order_line_daily_snapshot', 'is_denominator', 'is_numerator',
           '2026/12/01', '不回写', '每日 BO 存量监控', 'append-only']:
    print('OK  ' if kw in c else 'MISS', kw, c.count(kw))
print('HEADINGS', __import__('re').findall(r'<h[12][^>]*>[^<]*</h[12]>', c))
