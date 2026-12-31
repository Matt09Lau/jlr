import io
p = r'D:/数策/捷豹路虎项目/.workbuddy/memory/2026-12-22.md'
s = io.open(p, encoding='utf-8').read()
entry = '''

## 2026-12-22（再续5）两字段前移 + 设计稿同步 + 回嵌PRD配图（wiki Xj16...Un1c）
- 需求：36个月内新件、是否一次买断 前移到「未来第1周预测」前；设计稿加这2列与2个查询条件；更新PRD里的图。
- 改动（rev 875→884）：PRD 3.4 两字段从表尾66/67移到「未来第1周预测」前成为42/43，后续序号顺延、总67字段、序号1..67连续；4.2「一次性买断」改名为「是否一次买断」与设计稿一致；设计稿 saColumns 在「可用预警」后插2列(67列)、saRows 8行补 isNew36/isAtb、saFilters+模板2下拉+查询/重置逻辑；4.1 配图换为新截图 stock_alert_newfields_20261222.png（新 token）。
- 验证：Playwright 探针 67列/新列idx41-42在w1前/筛选17项含2新项/筛"是"命中2行/重置8行/0错误；PRD终检 3.4 67字段、4.2 两项齐全、配图 name 正确、评论 c1 保留。
- 坑：①线上文档 rev 821→875 多次被他人编辑，字段67名已被改为「是否一次买断」、评论仅剩c1，需 fetch 最新再改；②&#xA; 是飞书XML换行转义，caption 显示正常，不要当瑕疵剔除；③4.2旧名「一次性买断」与3.4「是否一次买断」不一致，需统一。
- 脚本：_probe_move_fields.py、_wiki_move_fields.py、_wiki_rename_42_field.py、_apply_mockup_newfields.py、_shot/probe_stock_alert_newfields_20261222.mjs、_apply_41_image.py、_final_check_move.py。
'''
io.open(p, 'w', encoding='utf-8').write(s + entry)
print('appended', len(entry))
