import re
import _review_lib as L

doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)

# 标题 67 -> 59
m = re.search(r'<h2 id="([^"]+)"[^>]*>计算输出（67 个）</h2>', c)
assert m
r = L.update('block_replace', '<h2 seq="auto" seq-level="auto" seq-marker="3.4">计算输出（59 个）</h2>',
             bid=m.group(1), rm=rm)
print('title ->', r['data']['result'])

doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)
t34, frag34 = L.get_table(c, '3.4', '3.5')
rows = L.parse_table(frag34)
print('old rows', len(rows))

# 保留评论锚点 span（当前 reference_map: c6=库存过量数量/过剩数量, c7=按最新替代件号, c8=最新件目标库存, c9=不要汇总到最新件）
R6 = '<span comment-refs="c6">过剩数量</span>'
R7 = '<span comment-refs="c7">替代后历史销量表</span>'
R8 = '<span comment-refs="c8">最新件目标库存</span>'
R9 = '<span comment-refs="c9">按配件实际销量，不汇总到最新替代件</span>'

base = [
    ['数据日期', '本次计算日期', '2026/12/04'],
    ['销售组织', '配件主数据.销售组织', 'CJLR'],
    ['配件号', '预期库存表.material_code', 'LR062541'],
    ['配件名称', '配件主数据.配件中文名称', ''],
    ['最新替代件号', '替换关系（替代链）.最新替代件号', 'LR062541'],
    ['车型', '配件主数据.车型', 'L550'],
    ['一级分类', '配件主数据.一级分类', ''],
    ['二级分类', '配件主数据.二级分类', ''],
    ['仓库', '预期库存表.warehouse_code', 'CJV1'],
    ['分仓ABC分类', '常规预测-配件仓库级结果.ABC分类', 'A'],
    ['open_po数量', '预期库存表.open_po_qty', '10'],
    ['可用库存数量', '预期库存表.available_qty', '50'],
    ['库间在途数量', '预期库存表.ship_qty', '50'],
    ['缺货数量', '预期库存表.bo_qty', '10'],
    ['预期库存数量', '预期库存表.pipeline_qty', '100'],
]
sales = [
    ['过去3个月月均销量', '指标宽表「过去 N 月销量（N＝3）」÷ 3；' + R9 + '；无数据记 0', '10.00'],
    ['过去6个月月均销量', '指标宽表「过去 N 月销量（N＝6）」÷ 6；' + R9 + '；无数据记 0', '10.00'],
    ['过去12个月月均销量', '指标宽表「过去 N 月销量（N＝12）」÷ 12；' + R9 + '；无数据记 0', '10.00'],
    ['过去1年加权月均销量', '0.5 × 过去3个月月均销量 ＋ 0.3 × 过去6个月月均销量 ＋ 0.2 × 过去12个月月均销量；结果保留 2 位小数', '10.00'],
]
months = [
    ['预期库存月数', '见 3.3 计算逻辑', '10.00'],
    ['预期库存天数', '见 3.3 计算逻辑', '300.00'],
    ['可用月数', '见 3.3 计算逻辑', '5.00'],
    ['可用天数', '见 3.3 计算逻辑', '150.00'],
]
arrival = [
    ['预计最快到货日期', '取 open PO.delivery_date（交货日期）最早的值', ''],
    ['预计最快到货数量', 'open PO.最早到货行的 open_po 数量', ''],
    ['pipeline_bo_forecast_date', '数据日期 ＋ ROUNDUP(预期库存天数, 0)（小数一律进位取整）', ''],
    ['bo_forecast_date', '数据日期 ＋ ROUNDUP(可用天数, 0)（小数一律进位取整）', ''],
]
demand = [
    ['过去12个月需求', R7 + ' 汇总近 12 个月 final_order_qty；不汇总到最新件', '20'],
    ['过去36个月需求', R7 + ' 汇总近 36 个月 final_order_qty；不汇总到最新件', '30'],
    ['预测数量（未来4周）', '常规预测-配件仓库级结果.第 1~4 周预测结果之和（有人工调整优先取调整值），按配件 + 仓库匹配；无数据记 0', '52'],
]
sto = [
    [R8, 'STO 建储结果.目标库存；有人工调整取调整后目标库存', '100'],
    ['订购点', 'STO 建储结果.再订购点；有人工调整取调整后再订购点', '75'],
    ['最高风控线', 'STO 建储结果.最高风控线；有人工调整取调整后最高风控线', '200'],
    ['最低风控线', 'STO 建储结果.最低风控线；有人工调整取调整后最低风控线', '150'],
    ['兜底值', 'STO 建储结果.调整后目标库存 / 调整后最低风控线（C 类配件兜底取值），无则空', ''],
    ['调整原因', 'STO 建储结果.调整原因（兜底或人工调整时记录）', ''],
]
flags = [
    ['是否有活动', '配件主数据.是否活动件', '否'],
    ['36个月内新件', 'open PO.delivery_date（交货日期）最早值距计算日期 ＜ 36 个月 → 是，否则 → 否', '是'],
    ['是否一次买断', '配件主数据.is_all_time_buy（是否一次买断）＝ 是 → 是，否则 → 否', '否'],
]
status = [
    ['是否呆滞', '见 3.3 计算逻辑', '否'],
    ['呆滞数量', 'IF(是否呆滞 ＝ 是, 可用库存数量, 0)', '0'],
    ['是否过剩', '见 3.3 计算逻辑', '否'],
    [R6, 'IF(是否过剩 ＝ 是, MAX(可用库存数量 − 过去12个月需求, 0), 0)', '0'],
    ['库存标签', '见 3.3 计算逻辑', '正常'],
    ['标签说明', '见 3.3 计算逻辑', '正常'],
]
warn = [
    ['预期库存预警', '见 3.3 计算逻辑', '低库存预警'],
    ['可用预警', '见 3.3 计算逻辑', '低库存预警'],
]
week_vals = [12, 14, 10, 16, 13, 15, 11, 12, 12, 14, 10, 16]
forecast = [['未来第%d周预测' % (i + 1),
             '常规预测-配件仓库级结果.第 %d 周预测结果（有人工调整优先取调整值），按配件 + 仓库匹配；无数据记 0' % (i + 1),
             str(v)] for i, v in enumerate(week_vals)]

allf = base + sales + months + arrival + demand + sto + flags + status + warn + forecast
assert len(allf) == 59, len(allf)
newrows = [[str(i + 1)] + r for i, r in enumerate(allf)]
new34 = L.table(['序号', '字段名', '取值逻辑', '示例值'], newrows, [50, 175, 400, 109])

r = L.update('block_insert_after', new34, bid=t34, rm=rm)
print('new table ->', r['data']['result'])

doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)
seg = c[c.find('seq-marker="3.4"'):c.find('seq-marker="3.5"')]
tabs = re.findall(r'<table id="([^"]+)"', seg)
print('tables', tabs)
assert len(tabs) == 2
r = L.update('block_delete', bid=tabs[0])
print('del old ->', r['data']['result'])

doc = L.fetch(); c = doc['content']
print('REV', doc['revision_id'])
t, frag = L.get_table(c, '3.4', '3.5')
rr = L.parse_table(frag)
print('rows', len(rr), 'first', rr[0], 'last', rr[-1])
assert len(rr) == 59 and rr[0][0] == '1' and rr[-1][0] == '59'
print('D34 DONE')
