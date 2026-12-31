import re
import _review_lib as L

doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)

# ===== 3.3.2.4 末尾追加「原因代码（待讨论）」小节 + RC 表 =====
# 锚点：3.3.2.4 末尾最后一个块
seg = c[c.find('seq-marker="3.3.2.4"'):c.find('seq-marker="3.3.3"')]
blocks = re.findall(r'<(?:p|h[1-4]|li|table|sheet)\b[^>]*id="([^"]+)"', seg)
print('3.3.2.4 last blocks', blocks[-4:])
assert '原因代码' not in seg, 'already added'
anchor = blocks[-1]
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
print('3.3.2.4 RC ->', r['data']['result'])

# ===== 3.3.4 精简：仅保留未来 12 周预测 =====
doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)
# 标题
m = re.search(r'<h3 id="([^"]+)"[^>]*>未来 8 周预测、到货与库存</h3>', c)
assert m, '3.3.4 title'
r = L.update('block_replace', '<h3 seq="auto" seq-level="auto" seq-marker="3.3.4">未来 12 周预测</h3>',
             bid=m.group(1), rm=rm)
print('3.3.4 title ->', r['data']['result'])

doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)
seg = c[c.find('seq-marker="3.3.4"'):c.find('seq-marker="3.4"')]
lis = re.findall(r'<li id="([^"]+)"', seg)
print('3.3.4 li ids', lis)
# c9 锚点在第一条 li（未来第 t 周预测），改写成 12 周；c10 锚点在第二 li（未来第 t 周到货），需保留评论 span
first = re.search(r'<li id="([^"]+)"[^>]*>(<b><span comment-refs="c9">未来第 t 周预测</span>.*?)</li>', seg, re.S)
assert first, 'c9 li not found'
new_first = ('<li><b><span comment-refs="c9">未来第 t 周预测</span></b>：取'
             '<a href="https://rv5ng7gbiu.feishu.cn/wiki/KhRtweL2viSQu3kvHzRcdnL8n1b?sheet=U4c8ZW">常规预测-配件仓库级结果</a>'
             '中「第 t 周预测结果」，按配件 + 仓库匹配；存在人工调整结果时优先取人工调整值。'
             '本次按周滚动输出未来第 1～12 周预测值（t＝1～12）。</li>')
r = L.update('block_replace', new_first, bid=first.group(1), rm=rm)
print('c9 li ->', r['data']['result'])

doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)
seg = c[c.find('seq-marker="3.3.4"'):c.find('seq-marker="3.4"')]
# 第二条 li（c10 锚点）改为一句话说明已移除，保留 comment-refs="c10"
second = re.search(r'<li id="([^"]+)"[^>]*>.*?<span comment-refs="c10">未来第 t 周到货</span>.*?</li>', seg, re.S)
assert second, 'c10 li not found'
new_second = ('<li><b><span comment-refs="c10">未来第 t 周到货</span></b>、未来第 t 周库存：'
              '本次评审确认移除，不再计算与输出；仅保留未来 12 周预测值。</li>')
r = L.update('block_replace', new_second, bid=second.group(1), rm=rm)
print('c10 li ->', r['data']['result'])

doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)
seg = c[c.find('seq-marker="3.3.4"'):c.find('seq-marker="3.4"')]
# 删除剩余 li：滚动8周说明、week k、库存公式
for kw in ['原来只计算了未来1周的调拨计划', 'week k 的调拨计划数量', '未来第 t 周库存 ＝上期库存']:
    m = re.search(r'<li id="([^"]+)"[^>]*>[^<]*(?:<[^>]+>[^<]*)*' + re.escape(kw), seg)
    if not m:
        m = re.search(r'<li id="([^"]+)"[^>]*>.*?' + re.escape(kw) + r'.*?</li>', seg, re.S)
    if m:
        r = L.update('block_delete', bid=m.group(1))
        print('del li', kw[:12], '->', r['data']['result'])
        doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)
        seg = c[c.find('seq-marker="3.3.4"'):c.find('seq-marker="3.4"')]

# 3.3.4.1/3.3.4.2 小节标题精简
for old, new in [('计算过程', '计算口径'), ('计算实例', '计算实例')]:
    pass

doc = L.fetch()
L.check_comments(doc)
s = doc['content']
seg = s[s.find('seq-marker="3.3.4"'):s.find('seq-marker="3.4"')]
import html as H
t = H.unescape(re.sub('<[^>]+>', ' ', seg)); t = re.sub(r'\s+', ' ', t)
print('3.3.4 TEXT:', t[:900])
print('C FORECAST DONE')
