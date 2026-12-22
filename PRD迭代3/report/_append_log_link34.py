# -*- coding: utf-8 -*-
import io
p = r'D:/数策/捷豹路虎项目/.workbuddy/memory/2026-12-22.md'
s = io.open(p, encoding='utf-8').read()
entry = '''

## 2026-12-22（再续4）库存预警PRD 3.4补回原始报表链接 + 全文一致性（Xj16...Un1c）
- 需求：3.4 计算输出（59个）很多字段丢了原始报表链接，要能链接到原始输入报表的表+字段；全文前后保持一致（图、字段顺序等）。
- 现状：当前 3.4 表格 0 链接（重构59字段时丢失），历史版本 _wiki_probe2.xml 有27个链接；正文3.1有10张原始表链接可作映射源。
- 改动（REV 1088→1095）：
  1) 重建 3.4 表格，为43个引用原始表的字段补回<a href>链接（原始表名带rgb(100,37,208)色），映射：配件主数据3qakMe/预期库存表6JkGeU/open PO 7sXtZr/替代后历史销量表2gVfdJ/替代链5XYzoH/常规预测U4c8ZW/指标宽表b5B2g9/STO建储0HWzeU；插新表+删旧表，内容0差异。
  2) 全文一致性：3.4字段59列与设计稿saColumns逐位一致（0差异）；4.1配图为评审后最新 stock_alert_review_20261222.png。
  3) 口径统一（用户确认选12个月）：3.3.2.4维度表判断逻辑 >36改>12、正常行≤36改≤12；组合示例表"超过36个月"→"超过12个月"；删重复的组合示例表（3张表→2张内容表+1原因码表）。
- 评论：reference_map 删表后 c4 掉出映射，但 drive +list-comments 核验14条评论实体全在（含c4"改成12个月"772205441420）——再次验证 reference_map 会误判、须用 list-comments 为准。
- 脚本：`PRD迭代3/report/_link34_apply.py`、`_link34_check.py`、`_link34_fix_12m.py`、`_link34_final_check.py`。
'''
io.open(p, 'w', encoding='utf-8').write(s + entry)
print('appended', len(entry))
