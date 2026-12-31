# -*- coding: utf-8 -*-
"""以 rev273 当前 3.4 表为唯一基线，生成 V7 的 57 字段表 XML 与字段清单。"""
import json, re, sys
from xml.sax.saxutils import escape as E
sys.path.insert(0, r'D:/数策/捷豹路虎项目/PRD迭代3/report')
from _net_v7_content import LINK_SALES, YEARS, ANNUAL_LR062541

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
c = open(BASE + '/_se5_content.xml', encoding='utf-8').read()
i = c.find('<table id="doxcnqdf5fYBQ3cvHoZ7grvMnlf"')
seg = c[i:c.find('</table>', i)]
trs = re.findall(r'<tr>(.*?)</tr>', seg, re.S)
assert len(trs) == 49, len(trs)


def inner_p(td):
    m = re.search(r'<p\b[^>]*>(.*?)</p>', td, re.S)
    assert m, td[:200]
    return m.group(1)


def plain(s):
    return re.sub(r'\s+', '', re.sub(r'<[^>]+>', '', s))


base_rows = []
for tr in trs[1:]:
    tds = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
    assert len(tds) == 4
    name, logic, val = inner_p(tds[1]), inner_p(tds[2]), inner_p(tds[3])
    base_rows.append([name, logic, val])
assert len(base_rows) == 48
assert plain(base_rows[11][0]) == '过去3个月月均销量'
assert plain(base_rows[15][0]) == '过去10年需求'

# 仅替换销量口径相关 6 行；其余 42 行原样保留（含所有紫色字典链接与最新章节引用）
base_rows[11][1] = (
    '近 3 个月当前仓网下全部仓库销量之和 ÷ 3（保留 2 位小数）；'
    '销量取' + LINK_SALES + '中该配件在当前仓网下所有仓库的处理后订单数量之和'
    '（按 仓库编码 限定当前仓网下全部仓库，按 订单日期 取区间）；'
    '按配件实际销量统计，不汇总到最新替代件，无数据记 0'
)
for idx, n in [(12, 6), (13, 12)]:
    base_rows[idx][1] = '近 %d 个月当前仓网下全部仓库销量之和 ÷ %d（保留 2 位小数）；销量口径同「过去3个月月均销量」' % (n, n)
for idx, n in [(17, 12), (18, 36)]:
    base_rows[idx][1] = '近 %d 个月当前仓网下全部仓库销量之和；销量口径同「过去3个月月均销量」' % n

annual = []
for k in range(1, 11):
    y = YEARS[k]
    logic = (
        '「过去第%d年」为计算日期所在年份的前 %d 个完整自然年（本例 %d 年）；'
        '该自然年当前仓网下全部仓库销量之和；按' + LINK_SALES + '.仓库编码 过滤当前仓网下所有仓库，'
        '按 订单日期 取该自然年，汇总 处理后订单数量；销量口径同「过去3个月月均销量」，无数据记 0'
    ) % (k, k, y)
    annual.append(['过去第%d年需求' % k, logic, str(ANNUAL_LR062541[k - 1])])

rows = base_rows[:15] + annual + base_rows[16:]
assert len(rows) == 57

tr_xml = ['<tr>' + ''.join('<td vertical-align="top"><p><b>%s</b></p></td>' % E(h)
                           for h in ['序号', '字段名', '取值逻辑', '示例值']) + '</tr>']
for n, (name, logic, val) in enumerate(rows, 1):
    tr_xml.append(
        '<tr>'
        '<td vertical-align="top"><p>%d</p></td>'
        '<td vertical-align="top"><p>%s</p></td>'
        '<td vertical-align="top"><p>%s</p></td>'
        '<td vertical-align="top"><p>%s</p></td>'
        '</tr>' % (n, name, logic, val)
    )
out = '<table>' + ''.join(tr_xml) + '</table>'
open(BASE + '/_net_v7_table.xml', 'w', encoding='utf-8').write(out)
json.dump([[plain(n), plain(g), plain(v)] for n, g, v in rows],
          open(BASE + '/_net_v7_rows.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ROWS', len(rows), 'TABLE_BYTES', len(out), 'LINKS', out.count('?sheet='),
      '| 全网销量', out.count('全网销量'))
