import re
import _review_lib as L

doc = L.fetch('_rev_a331_before.xml')
c = doc['content']
rm = L.refmap(doc)

# ---- 3.3.1.1：新增「过去1年加权月均销量」，替换原「过去3个月均销量值」口径 ----
old_first = ('<li id="doxcnIkweC2jwC5cQRDf5gMdebb" seq="1" seq-marker="1. "><b>预期库存月数</b>：'
             '预期库存月数 ＝ IFERROR(预期库存数量 ÷ <span comment-refs="c1">过去3个月均</span>'
             '<span comment-refs="c1">销量</span><span comment-refs="c1">值</span>, 999)，结果保留 2 位小数；'
             '过去3个月均值 ＝ 0（或空）时记 999。</li>')
if old_first in c:
    new_first = ('<li><b>过去1年加权月均销量</b>：<span comment-refs="c1">过去1年加权月均销量</span> ＝ '
                 '0.5 × 过去3个月月均销量 ＋ 0.3 × 过去6个月月均销量 ＋ 0.2 × 过去12个月月均销量；'
                 '其中过去 N 个月月均销量 ＝ 指标宽表「过去 N 月销量（N＝3/6/12）」÷ N，'
                 '按配件实际销量（不汇总到最新替代件），无数据记 0；结果保留 2 位小数。</li>')
    r = L.update('block_replace', new_first, bid='doxcnIkweC2jwC5cQRDf5gMdebb', rm=rm)
    print('first li ->', r.get('data', {}).get('result'))
    doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)
else:
    print('first li already changed')

# 预期库存月数（若已改则跳过）
if '预期库存数量 ÷ 过去3个月均' in c:
    m = re.search(r'<li id="([^"]+)"[^>]*>(<b>预期库存月数</b>：.*?)</li>', c)
    assert m, 'expected months li'
    r = L.update('block_replace',
                 '<li><b>预期库存月数</b>：预期库存月数 ＝ IFERROR(预期库存数量 ÷ 过去1年加权月均销量, 999)，'
                 '结果保留 2 位小数；过去1年加权月均销量 ＝ 0（或空）时记 999。</li>', bid=m.group(1), rm=rm)
    print('months li ->', r.get('data', {}).get('result'))
    doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)

# 可用月数
if '可用库存数量 ÷ 过去3个月均' in c:
    m = re.search(r'<li id="([^"]+)"[^>]*>(<b>可用月数</b>：.*?)</li>', c)
    assert m, 'available months li'
    r = L.update('block_replace',
                 '<li><b>可用月数</b>：可用月数 ＝ IFERROR(可用库存数量 ÷ 过去1年加权月均销量, 999)，'
                 '结果保留 2 位小数；过去1年加权月均销量 ＝ 0（或空）时记 999。</li>', bid=m.group(1), rm=rm)
    print('available months ->', r.get('data', {}).get('result'))
    doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)

cms = L.check_comments(doc)
assert len(cms) == 14, 'comments lost!'
seg = c[c.find('seq-marker="3.3.1.1"'):c.find('seq-marker="3.3.1.2"')]
assert '过去1年加权月均销量' in seg and '0.5 × 过去3个月月均销量' in seg
assert '过去3个月均销量值' not in seg
print('A331 DONE')
