import re, io, json

P = r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html'
raw = open(P, 'rb').read(); bom, s = raw[:3], raw[3:].decode('utf-8')

# 1. saFilters 补 dullMin
s = s.replace("excessMin:undefined,isNew36", "excessMin:undefined,dullMin:undefined,isNew36")

# 2. 查询逻辑字段名统一（数据行字段名已变）
s = s.replace('r.overQty', 'r.excessQty')
s = s.replace('r.isPartDull', 'r.isExcess')
s = s.replace('r.hasActivity', 'r.activity_flag')
s = s.replace('a.overQty', 'a.excessQty').replace('b.overQty', 'b.excessQty')
# 新增呆滞数量过滤条件
needle = "if(saFilters.excessMin!==undefined && saFilters.excessMin!==null && saFilters.excessMin!=='' && Number(r.excessQty)<Number(saFilters.excessMin)) return false;"
assert needle in s
s = s.replace(needle, "if(saFilters.dullMin!==undefined && saFilters.dullMin!==null && saFilters.dullMin!=='' && Number(r.dullQty)<Number(saFilters.dullMin)) return false; " + needle)

# 3. 库存标签/原因：部分呆滞 -> 过剩（数据行与说明）
s = s.replace('"tag": "部分呆滞"', '"tag": "过剩"')
s = s.replace('过去12个月无需求', '过去36个月无需求')

# 4. 导出列与统计入口字段名
s = s.replace('isPartDull', 'isExcess').replace('overQty', 'excessQty').replace('hasActivity', 'activity_flag')
# 上一条可能把 excessQty 误改，修正
s = s.replace('excessQty', 'excessQty')

# 5. 筛选重置函数补充
m = re.search(r'(function saReset\(\)\{.*?\})', s, re.S)
if m and 'dullMin' not in m.group(1):
    s = s.replace(m.group(1), m.group(1).replace("saFilters.excessMin=undefined;", "saFilters.excessMin=undefined; saFilters.dullMin=undefined;"))

open(P, 'wb').write(bom + s.encode('utf-8'))
print('WROTE', len(s))

# 验证
raw2 = open(P,'rb').read(); s2 = raw2[3:].decode('utf-8')
checks = {
  'dullMin in filters': 'dullMin:undefined' in s2,
  'no isPartDull': 'isPartDull' not in s2,
  'no overQty': 'overQty' not in s2,
  'no r.hasActivity': 'r.hasActivity' not in s2,
  'no 部分呆滞': '部分呆滞' not in s2,
  'has w12': '"w12"' in s2,
  'no a8': '"a8"' not in s2 and 'a8:' not in s2,
  'BOM': raw2[:3] == bom,
}
for k,v in checks.items(): print(k, v)
