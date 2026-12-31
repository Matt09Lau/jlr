# -*- coding: utf-8 -*-
"""对齐用户手改 PRD 口径：当前时间 − 替代时间 ＞ 365 天 → 是，否则 → 否"""
from pathlib import Path

P = Path(r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html')
s = P.read_text(encoding='utf-8-sig', newline='')
E = '\r\n'
old = """/* 替代是否超过一年：当前时间（设计稿演示基准日 CONTRACT_TODAY） − 替代时间 > 1 年 → 是，否则 → 否 */
function isReplaceOverOneYear(validFrom){
  if(!validFrom) return '否';
  const [y,m,d] = validFrom.split('-').map(Number);
  const anniversary = new Date(y, m-1, d); anniversary.setFullYear(y + 1);
  const [ty,tm,td] = CONTRACT_TODAY.split('-').map(Number);
  return anniversary < new Date(ty, tm-1, td) ? '是' : '否';
}""".replace('\n', E)
new = """/* 替代是否超过一年：当前时间（设计稿演示基准日 CONTRACT_TODAY） − 替代时间 ＞ 365 天 → 是，否则 → 否 */
function isReplaceOverOneYear(validFrom){
  if(!validFrom) return '';
  const [y,m,d] = validFrom.split('-').map(Number);
  const [ty,tm,td] = CONTRACT_TODAY.split('-').map(Number);
  return (new Date(ty, tm-1, td) - new Date(y, m-1, d)) > 365 * 86400000 ? '是' : '否';
}""".replace('\n', E)
assert s.count(old) == 1
s = s.replace(old, new, 1)
P.write_text(s, encoding='utf-8-sig', newline='')
print('OK')
