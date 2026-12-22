import io
p = r'D:/数策/捷豹路虎项目/.workbuddy/memory/2026-12-22.md'
s = io.open(p, encoding='utf-8').read()
entry = '''

## 2026-12-22（再续3）库存预警PRD评审大改（wiki Xj16...Un1c）
- 需求：①3.3.1 分母由「过去3个月均销量值」改为「过去1年加权月均销量」=0.5*3mad+0.3*6mad+0.2*12mad，过程/结果字段入 3.4 且聚在一起；②3.3.2.1 呆滞判断调整、3.3.2.2 部分呆滞改过剩并调整逻辑，新增呆滞数量/过剩数量；③库存标签部分呆滞改过剩；④3.3.2.4 保留现逻辑并列出 RC01~RC08 原因代码待讨论；⑤3.3.4 仅保留未来12周预测、去掉到货/库存；⑥3.4 输出表重构。所有评论必须保留。
- 关键经验（重要）：飞书 `docs +fetch` 的 `reference_map` 只反映「锚点块仍存在」的评论；`block_delete` 删表格后，锚定在表内 p 的评论会从 reference_map 消失，但**评论实体仍在**。必须用 `drive +list-comments --token <wikiToken> --type wiki --as user` 核验实体数量（本轮 14 条全程保留），不能只看 reference_map 数量就误判丢评论。
- 表格重建保评论：插新表+删旧表时，`--reference-map` 传入并保留 `comment-refs` span；但删除时锚点仍可能失效，靠 drive API 兜底核验。
- 改动（rev 1038→1068）：3.4 从 67 字段重构为 59（新增3个销量过程+加权结果、呆滞数量/过剩数量，删8周到货+8周库存，预测扩到12周）；4.2 19项；设计稿 59列/18筛选项；4.1 配图替换为 stock_alert_review_20261222.png。
- 探针：probe_stock_alert_review_20261222.mjs 验证 59 列、新字段位置、12周预测、无到货/周库存、筛「是否过剩=是」命中2行、重置8行、0 控制台错误。
- 脚本：`_probe_review1222*.py`、`_rev_lib.py`、`_rev_a331.py`、`_rev_b_status.py`、`_rev_b2_status.py`、`_rev_c_reason_forecast.py`、`_rev_c2_forecast.py`、`_rev_d_34.py`、`_rev_e_42.py`、`_rev_fix_rc_pos.py`、`_rev_final_check.py`、`_apply_mockup_review.py`、`_fix_mockup_review.py`。
'''
io.open(p, 'w', encoding='utf-8').write(s + entry)
print('appended', len(entry))
