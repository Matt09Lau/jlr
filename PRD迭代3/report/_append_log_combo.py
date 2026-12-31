import io
p = r'D:/数策/捷豹路虎项目/.workbuddy/memory/2026-12-22.md'
s = io.open(p, encoding='utf-8').read()
entry = '''

## 2026-12-22（再续3）库存预警PRD 组合标签 + 2字段独立（wiki Xj16...Un1c）
- 需求：①36个月内新件、一次性买断 从「标签说明」里独立为输出字段(3.4)+查询条件(4.2)；②3.3.2.4 标签说明由互斥单标签改为组合标签（截图：被替代,过去36个月无需求 / 被替代,过去36个月有需求 / 过去36个月无需求）。
- 改动（rev 806→821）：3.2 首段（带 c2）改为「独立输出字段+查询条件、不再写入标签说明」；3.3.2.4 两段引言重写为组合口径 + 维度表(6行:替代/需求三选一/活动/深度) + 组合规则段 + 组合示例表(5行)；3.4 标题 65→67，表尾加字段66/67，字段38标签说明示例值 正常→过去36个月有需求，并把历史残留的多余空 td 规范为每行4列；4.2 加「36个月内新件/一次性买断」两筛选项，标签说明枚举改为组合标签。
- 评论保护：c1~c5 全程 5 处评论与锚点块均在；带评论段落用 --reference-map @_wiki_refmap.json + 保留 comment-refs 标记。
- 坑：①parse_table 用 tr.findall('td/p') 会把表头 th 跳过，首行即数据行「1」/「销售组织」，断言别写「序号」；②历史表格某行残留空 td 致列数不齐，重建时统一 vals[:4] 规范化；③脚本要做幂等保护（标题/字段已存在则跳过），因中途断言失败会留下部分写入。
- 脚本：_wiki_probe2*.py、_wiki_apply_combo_1.py、_wiki_apply_combo_2.py、_wiki_fix_tag_sample.py、_wiki_fix_34_cells.py、_wiki_combo_final_check.py。
'''
io.open(p, 'w', encoding='utf-8').write(s + entry)
print('appended', len(entry))
