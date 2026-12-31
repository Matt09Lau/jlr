import re
import _review_lib as L

doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)

# 3.3.2.2 输出字段（标题已是「过剩判断」）
m = re.search(r'<p id="([^"]+)"[^>]*><b>输出字段</b>：是否部分呆滞（是 / 否）。</p>', c)
assert m, '3.3.2.2 output paragraph'
r = L.update('block_replace',
             '<p><b>输出字段</b>：是否过剩（是 / 否）、过剩数量（非负整数）。</p>'
             '<p><b>过剩数量</b> ＝ IF(是否过剩 ＝ 是, MAX(可用库存数量 − 本报表.过去12个月需求, 0), 0)。</p>',
             bid=m.group(1), rm=rm)
print('3.3.2.2 输出字段 ->', r['data']['result'])

doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)
t2, f2 = L.get_table(c, '3.3.2.2', '3.3.2.3')
rows2 = [
    ['1', '本报表.过去12个月需求 ＞ 0 且 <span comment-refs="c4 c5">可用月数 ＞ 12个月</span>，'
          '且 是否一次买断 ＝ 否、是否有活动 ＝ 否', '是'],
    ['2', '<span comment-refs="c5">是否一次买断 ＝ 是，或 是否有活动 ＝ 是，或 其余情形</span>', '否'],
]
new2 = L.table(['序号', '判断逻辑', '输出值'], rows2, [60, 420, 120])
r = L.update('block_insert_after', new2, bid=t2, rm=rm)
print('3.3.2.2 new table ->', r['data']['result'])

doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)
seg2 = c[c.find('seq-marker="3.3.2.2"'):c.find('seq-marker="3.3.2.3"')]
tabs2 = re.findall(r'<table id="([^"]+)"', seg2)
print('3.3.2.2 tables', tabs2)
assert len(tabs2) == 2
r = L.update('block_delete', bid=tabs2[0])
print('3.3.2.2 del old ->', r['data']['result'])

# 3.3.2.3 库存标签
doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)
m = re.search(r'<p id="([^"]+)"[^>]*><b>输出字段</b>：库存标签（.*?）</p>', c[c.find('seq-marker="3.3.2.3"'):])
assert m
bid = m.group(1)
r = L.update('block_replace',
             '<p><b>输出字段</b>：库存标签（呆滞 / <span comment-refs="c6">过剩</span> / 正常）。</p>',
             bid=bid, rm=rm)
print('3.3.2.3 输出字段 ->', r['data']['result'])

doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)
t3, f3 = L.get_table(c, '3.3.2.3', '3.3.2.4')
rows3 = [
    ['1', '是否呆滞 ＝ 是', '呆滞'],
    ['2', '是否呆滞 ＝ 否 且 是否过剩 ＝ 是', '过剩'],
    ['3', '其余', '正常'],
]
new3 = L.table(['序号', '判断逻辑', '输出值'], rows3, [60, 400, 140])
r = L.update('block_insert_after', new3, bid=t3, rm=rm)
print('3.3.2.3 new table ->', r['data']['result'])

doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)
seg3 = c[c.find('seq-marker="3.3.2.3"'):c.find('seq-marker="3.3.2.4"')]
tabs3 = re.findall(r'<table id="([^"]+)"', seg3)
print('3.3.2.3 tables', tabs3)
assert len(tabs3) == 2
r = L.update('block_delete', bid=tabs3[0])
print('3.3.2.3 del old ->', r['data']['result'])

doc = L.fetch()
cms = L.check_comments(doc)
assert len(cms) == 14, 'comments lost!'
s = doc['content']
for sec, nxt, kws in [('3.3.2.2', '3.3.2.3', ['是否过剩', '过剩数量', '可用月数 ＞ 12个月']),
                      ('3.3.2.3', '3.3.2.4', ['过剩', '是否过剩 ＝ 是'])]:
    seg = s[s.find('seq-marker="' + sec + '"'):s.find('seq-marker="' + nxt + '"')]
    for kw in kws:
        assert kw in seg, (sec, kw)
print('B2 STATUS DONE')
