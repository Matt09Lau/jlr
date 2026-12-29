# -*- coding: utf-8 -*-
"""替代链：将「替代时间」「替代是否超过一年」两列移到「更新时间」前"""
from pathlib import Path

P = Path(r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html')
s = P.read_text(encoding='utf-8-sig', newline='')
E = '\r\n'

NEW_COLS = """    {title:'替代时间', key:'valid_from', dataIndex:'valid_from', width:130, sorter:(a,b)=>String(a.valid_from).localeCompare(String(b.valid_from))},
    {title:'替代是否超过一年', key:'is_over_one_year', dataIndex:'is_over_one_year', width:150, render:'tag', colorMap:{'是':'orange','否':'default'}, sorter:(a,b)=>String(a.is_over_one_year).localeCompare(String(b.is_over_one_year))},""".replace('\n', E)
MANUAL = """    {title:'人工调整可采购件', key:'manual_purchasable_material_code', dataIndex:'manual_purchasable_material_code', width:165},""".replace('\n', E)
UPDATE = """    {title:'更新时间', key:'update_time', dataIndex:'update_time', width:165, sorter:(a,b)=>a.update_time.localeCompare(b.update_time)},""".replace('\n', E)

assert s.count(NEW_COLS + E) == 1
assert s.count(MANUAL + E + UPDATE) == 1
s = s.replace(NEW_COLS + E, '', 1)
s = s.replace(MANUAL + E + UPDATE, MANUAL + E + NEW_COLS + E + UPDATE, 1)
P.write_text(s, encoding='utf-8-sig', newline='')
print('OK')
