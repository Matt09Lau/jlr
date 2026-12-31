import re
import _review_lib as L

doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)
seg = c[c.find('seq-marker="3.3.4"'):c.find('seq-marker="3.4"')]

# c9(现c6) 未来第 t 周预测 -> 12 周
m = re.search(r'<li id="([^"]+)"[^>]*>.*?未来第 t 周预测.*?</li>', seg, re.S)
assert m
new_first = ('<li><b><span comment-refs="c6">未来第 t 周预测</span></b>：取'
             '<a href="https://rv5ng7gbiu.feishu.cn/wiki/KhRtweL2viSQu3kvHzRcdnL8n1b?sheet=U4c8ZW">常规预测-配件仓库级结果</a>'
             '中「第 t 周预测结果」，按配件 + 仓库匹配；存在人工调整结果时优先取人工调整值。'
             '本次按周滚动输出未来第 1～12 周预测值（t＝1～12）。</li>')
r = L.update('block_replace', new_first, bid=m.group(1), rm=rm)
print('forecast li ->', r['data']['result'])

doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)
seg = c[c.find('seq-marker="3.3.4"'):c.find('seq-marker="3.4"')]
m = re.search(r'<li id="([^"]+)"[^>]*>.*?未来第 t 周到货.*?</li>', seg, re.S)
assert m
new_second = ('<li><b><span comment-refs="c7">未来第 t 周到货</span></b>、未来第 t 周库存：'
              '本次评审确认移除，不再计算与输出；仅保留未来 12 周预测值。</li>')
r = L.update('block_replace', new_second, bid=m.group(1), rm=rm)
print('arrival li ->', r['data']['result'])

# 删除剩余 li（无评论锚点）
for kw in ['原来只计算了未来1周的调拨计划', 'week k 的调拨计划数量', '未来第 t 周库存 ＝上期库存']:
    doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)
    seg = c[c.find('seq-marker="3.3.4"'):c.find('seq-marker="3.4"')]
    m = re.search(r'<li id="([^"]+)"[^>]*>.*?' + re.escape(kw) + r'.*?</li>', seg, re.S)
    if m:
        r = L.update('block_delete', bid=m.group(1))
        print('del', kw[:10], '->', r['data']['result'])

doc = L.fetch(); L.check_comments(doc)
s = doc['content']
seg = s[s.find('seq-marker="3.3.4"'):s.find('seq-marker="3.4"')]
import html as H
t = H.unescape(re.sub('<[^>]+>', ' ', seg)); t = re.sub(r'\s+', ' ', t)
print('3.3.4 TEXT:', t[:900])
print('C2 DONE')
