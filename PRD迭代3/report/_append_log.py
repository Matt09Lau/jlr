# -*- coding: utf-8 -*-
import io
p = r'D:/数策/捷豹路虎项目/.workbuddy/memory/2026-12-22.md'
s = io.open(p, encoding='utf-8').read()
entry = '''

## 2026-12-22（再续2）库存预警PRD 3.2打标 + 3.3.2.4标签说明扩展（wiki Xj16...Un1c）
- 需求：3.2 报表取值范围从过滤改为打标（一次性买断/36个月新件不再剔除，作为标签可在查询筛选）；3.3.2.4 标签说明增加被替代、曾经有活动等类型、优先级与组合逻辑，最终打一个标签；评论必须保留。
- 关键经验：带评论块替换须传 --reference-map @file，content 里保留 <span comment-refs="cN"> 包裹；实测 block_replace 后 comment-id 与 block-id 均保留（c2 锚点会漂移，以 re-fetch 的 reference_map 为准）。表格 block_replace 对 td 内 p 报 1011，只能「插新表 + 删旧表」。insert/delete 后 block id 漂移，每次操作前 re-fetch。
- 改动（rev 794→805）：3.2 首段改打标口径并保留 c2、删过滤规则表；3.3.2.4 两段引言改写 + 表格重建为 8 标签×4 列（被替代/36个月内新件/一次性买断/曾经有活动/过去36个月无需求/过去12个月无需求/库存深度超过36个月/正常），两档无需求改互斥与 3.3.2.1/3.3.2.2 口径一致；4.2 查询表追加「标签说明」筛选项。
- 终检：c1~c5 评论全在且锚点 block 均存在；旧过滤文案 0 残留；标签表 1 张；4.2 表 1 张。
- 脚本：PRD迭代3/report/_wiki_probe.py / _wiki_test_comment.py / _wiki_apply_322.py / _wiki_apply_42.py / _wiki_rebuild_324.py（本地未提交）。
'''
io.open(p, 'w', encoding='utf-8').write(s + entry)
print('appended', len(entry))
