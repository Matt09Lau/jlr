import re
import _review_lib as L

doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)
t42, frag42 = L.get_table(c, '4.2', '3.5') if c.find('seq-marker="3.5"') > c.find('seq-marker="4.2"') else (None, None)
# 4.2 是最后一个章节，直接定位到表尾
i = c.find('seq-marker="4.2"')
m = re.search(r'<table id="([^"]+)"', c[i:])
t42 = m.group(1)
ts = i + m.start(); te = c.find('</table>', ts) + 8
frag42 = c[ts:te]
rows = L.parse_table(frag42)
print('old rows', len(rows))

newrows = []
for r in rows:
    name = r[0]
    if name == '库存标签':
        r = [name, r[1], '全部 / 正常 / 呆滞 / 过剩']
    elif name == '是否部分呆滞':
        r = ['是否过剩', r[1], '全部 / 是 / 否']
    elif name == '库存过量数量':
        r = ['过剩数量', r[1], '非负整数；仅保留过剩数量 ≥ 输入值的行；留空不限']
    elif name == '标签说明':
        r = [name, r[1], '全部 / 正常 / 过去36个月无需求 / 过去12个月无需求 / 库存深度超过12个月 / 被替代 / 被替代,正常 / 被替代,过去36个月无需求 / 被替代,过去12个月无需求 / 被替代,库存深度超过12个月']
    newrows.append(r)
# 新增呆滞数量筛选项（放在是否呆滞后）
out = []
for r in newrows:
    out.append(r)
    if r[0] == '是否呆滞':
        out.append(['呆滞数量', r[1], '非负整数；仅保留呆滞数量 ≥ 输入值的行；留空不限'])
print('new rows', len(out))

new42 = L.table(['筛选项', '录入方式', '取值范围'], out, [130, 250, 300])
r = L.update('block_insert_after', new42, bid=t42, rm=rm)
print('insert ->', r['data']['result'])

doc = L.fetch(); c = doc['content']; rm = L.refmap(doc)
i = c.find('seq-marker="4.2"')
tabs = re.findall(r'<table id="([^"]+)"', c[i:])
print('tables', tabs)
assert len(tabs) == 2
r = L.update('block_delete', bid=tabs[0])
print('del old ->', r['data']['result'])

doc = L.fetch(); c = doc['content']
i = c.find('seq-marker="4.2"')
m = re.search(r'<table id="([^"]+)"', c[i:]); ts = i+m.start(); te = c.find('</table>', ts)+8
rr = L.parse_table(c[ts:te])
print('rows', len(rr))
for x in rr:
    print(' ', x[0], '|', x[2][:80] if len(x)>2 else '')
assert any(x[0]=='是否过剩' for x in rr) and any(x[0]=='呆滞数量' for x in rr)
print('E42 DONE')
