import re
import _review_lib as L

doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)

# 删除误插在 3.3.3 下的三块（h4/p/table）
for bid in ['doxcn5gADI7XG6fordyDMoYdbAg', 'doxcncJQDfBX2uSWYfMNILdVCtc', 'doxcnTwkyUPenpl6C5F9ZsPB54c']:
    assert bid in c, bid
    r = L.update('block_delete', bid=bid)
    print('del', bid[:12], r['data']['result'])

doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)
# 3.3.2.4 内最后一个 table 作为锚点
seg = c[c.find('seq-marker="3.3.2.4"'):c.find('seq-marker="3.3.3"')]
tabs = re.findall(r'<table id="([^"]+)"', seg)
print('324 tables', tabs)
anchor = tabs[-1]

rc_rows = [
    ['RC01', 'Demand Decline', '实际需求持续下降'],
    ['RC02', 'Forecast Overestimation', '需求预测高估'],
    ['RC03', 'MOQ / Pack Size Constraint', '最小采购量或包装倍数限制'],
    ['RC04', 'Excessive Safety Stock', '安全库存设置过高'],
    ['RC05', 'Long Lead Time / Supply Risk', '长交期或供应风险导致提前备货'],
    ['RC06', 'Last Time Buy / Phase-out', '最后一次采购或产品生命周期结束'],
    ['RC07', 'Part Supersession / Engineering Change', '零件替代或工程变更'],
    ['RC08', 'Order Cancellation / Demand Change', '订单取消或一次性需求变化'],
]
content = ('<h4 seq="auto" seq-level="auto">原因代码（待讨论）</h4>'
           '<p>以下为评审收集的原因代码与中文说明，本次先列出，具体判断逻辑待讨论；'
           '暂不参与标签说明计算，不改变上方现有计算逻辑。</p>'
           + L.table(['原因代码', 'Root Cause', '中文说明'], rc_rows, [80, 260, 360]))
r = L.update('block_insert_after', content, bid=anchor, rm=rm)
print('insert ->', r['data']['result'])

doc = L.fetch(); c = doc['content']
s = c[c.find('seq-marker="3.3.2.4"'):c.find('seq-marker="3.3.3"')]
assert '原因代码（待讨论）' in s and 'RC08' in s
print('OK RC POS')
