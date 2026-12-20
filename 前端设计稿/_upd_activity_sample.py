# -*- coding: utf-8 -*-
"""活动期样例：按新规则不判库存过量，预期库存预警由「高库存预警」改为「预期库存正常」。"""
import json

P = 'JLR_主数据前端设计稿.html'
s = open(P, encoding='utf-8').read()

# 定位 LR071494 行（hasActivity=是、warn=高库存预警）
i = s.find('"code": "LR071494"')
assert i >= 0
j = s.find('}, {', i)
assert j > i
row = s[i:j]
assert '"hasActivity": "是"' in row
assert '"warn": "高库存预警"' in row
newrow = row.replace('"warn": "高库存预警"', '"warn": "预期库存正常"')
s = s[:i] + newrow + s[j:]
open(P, 'w', encoding='utf-8').write(s)
print('updated LR071494 warn -> 预期库存正常')

# 校验
s2 = open(P, encoding='utf-8').read()
i2 = s2.find('"code": "LR071494"'); j2 = s2.find('}, {', i2)
row2 = s2[i2:j2]
assert '"hasActivity": "是"' in row2 and '"warn": "预期库存正常"' in row2
assert '"warn": "高库存预警"' not in row2
print('verify OK; total 高库存预警 rows =', s2.count('"warn": "高库存预警"'))
