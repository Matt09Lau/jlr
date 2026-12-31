# -*- coding: utf-8 -*-
"""V7 全网级 PRD：销量口径改为「当前仓网下所有仓库销量之和」；过去10年需求拆为 10 个年度字段。"""
import sys
from xml.sax.saxutils import escape as E
sys.path.insert(0, r'D:/数策/捷豹路虎项目/PRD迭代3/report')
from _net_v3_content import ROWS as OLD_ROWS

DICT = 'https://rv5ng7gbiu.feishu.cn/wiki/KhRtweL2viSQu3kvHzRcdnL8n1b?sheet='


def link(name, sid):
    return '<a href="%s%s"><span text-color="rgb(100,37,208)">%s</span></a>' % (DICT, sid, E(name))


LINK_SALES = link('替代后历史销量表', '2gVfdJ')
LINK_WH = link('仓库主数据', '4RABEw')

# 计算日期 2026/07/04 → 过去第1年=2025，…，过去第10年=2016
YEARS = {i: 2026 - i for i in range(1, 11)}
ANNUAL_LR062541 = [118, 125, 120, 132, 115, 128, 121, 119, 112, 110]  # 合计 1200
assert sum(ANNUAL_LR062541) == 1200

SALES_DEF = (
    '销量取' + LINK_SALES + '中该配件在当前仓网下所有仓库的销量之和：'
    '按' + LINK_SALES + '.仓库编码限定当前仓网所包含的全部仓库（仓网归属以' + LINK_WH + '.仓库编码 为准），'
    '按 订单日期 取对应区间，汇总 处理后订单数量。销量按配件实际销量统计，不汇总到最新替代件；无数据记 0。'
)

RANGE_WAREHOUSE = (
    '仓库范围为仓网维度，取值 CJDC、GB09、CN00 共 3 个；本报表所称「全网」均指对应仓网内的全部仓库，'
    '库存与销量均取该仓网下全部仓库之和。仓库编码以 ' + LINK_WH + '.仓库编码 为准。'
)

TAGNOTE_NOTE = (
    '前12个月需求＝近第 13~24 个月当前仓网下全部仓库销量之和，销量口径同「报表取值范围」。'
)

DISPLAY_41 = (
    '列表按计算输出表的字段顺序展示，数据粒度为一行一配件 × 仓网（CJDC / GB09 / CN00）× 数据日期；'
    '库存深度、呆滞、过剩、库存标签与预警按计算实例结果展示；过去10年需求拆为「过去第1年需求」~'
    '「过去第10年需求」10 列逐年展示（过去第1年为计算日期所在年份的前一完整自然年，依次往前递推）。'
    '每行操作列提供「查看趋势图」按钮，点击弹窗以折线图展示该配件过去10年年度需求趋势（按年份升序）。'
)

OUT_NOTE = (
    '输出字段共 57 个。过去10年需求＝过去第1年需求～过去第10年需求之和；'
    '列表中逐年展示，并通过「查看趋势图」按钮在弹窗中查看该配件过去10年需求折线图。'
)


def annual_rows():
    out = []
    for i in range(1, 11):
        y = YEARS[i]
        base = (
            '「过去第%d年」为计算日期所在年份的前 %d 个完整自然年（本例 %d 年）；'
            '该自然年当前仓网下全部仓库销量之和；按@@替代后历史销量表@@.仓库编码 过滤当前仓网下所有仓库，'
            '按 订单日期 取该自然年，汇总 处理后订单数量；销量口径同「过去3个月月均销量」，无数据记 0'
        ) % (i, i, y)
        out.append(('过去第%d年需求' % i, base, str(ANNUAL_LR062541[i - 1])))
    return out


def build_rows():
    """57 字段单源定义：(字段名, 取值逻辑含@@链接@@占位, 示例值)。"""
    assert len(OLD_ROWS) == 48
    rows = list(OLD_ROWS)
    rows[11] = (
        '过去3个月月均销量',
        '近 3 个月当前仓网下全部仓库销量之和 ÷ 3（保留 2 位小数）；'
        '销量取@@替代后历史销量表@@中该配件在当前仓网下所有仓库的处理后订单数量之和'
        '（按 仓库编码 限定当前仓网下全部仓库，按 订单日期 取区间）；'
        '按配件实际销量统计，不汇总到最新替代件，无数据记 0',
        '10.00',
    )
    rows[12] = ('过去6个月月均销量', '近 6 个月当前仓网下全部仓库销量之和 ÷ 6（保留 2 位小数）；销量口径同「过去3个月月均销量」', '9.00')
    rows[13] = ('过去12个月月均销量', '近 12 个月当前仓网下全部仓库销量之和 ÷ 12（保留 2 位小数）；销量口径同「过去3个月月均销量」', '8.00')
    rows[17] = ('过去12个月需求', '近 12 个月当前仓网下全部仓库销量之和；销量口径同「过去3个月月均销量」', '120')
    rows[18] = ('过去36个月需求', '近 36 个月当前仓网下全部仓库销量之和；销量口径同「过去3个月月均销量」', '150')
    # 用 10 个年度需求字段替换原第 16 项「过去10年需求」
    rows = rows[:15] + annual_rows() + rows[16:]
    assert len(rows) == 57
    assert [r[0] for r in rows[:17]] == [
        '数据日期', '仓库', '采购组织', '配件号', '通用件号', '基础件号', '配件名称',
        '最新替代件号', '车型', '停产时间', '有效保有量',
        '过去3个月月均销量', '过去6个月月均销量', '过去12个月月均销量', '过去1年加权月均销量',
        '过去第1年需求', '过去第2年需求',
    ]
    assert rows[25][0] == '未来10年总需求' and rows[56][0] == '呆滞库存金额'
    return rows


ROWS = build_rows()
FIELDS = [r[0] for r in ROWS]
assert len(FIELDS) == 57 and len(set(FIELDS)) == 57


def linkify(text):
    """把 @@表名@@ 替换为紫色字典超链接。"""
    import re
    SID = {
        '配件主数据': '3qakMe', '预期库存表': '6JkGeU', '仓库主数据': '4RABEw',
        '替换关系': '5XYzoH', '替代后历史销量表': '2gVfdJ', '常规预测-配件级结果': '4VJOdu',
        '长周期预测结果': '9sXmoN', 'PO建储结果': '2nRzxj', '采购订单': '7sXtZr',
        '车型保有量': '14ywTw', '供应商物料表': '18gmln', '报表扩展信息': 'zIVASW',
    }
    return re.sub(r'@@([^@]+)@@', lambda m: link(m.group(1), SID[m.group(1)]), E(text))


def output_table_xml():
    trs = ['<tr>' + ''.join('<td vertical-align="top"><p><b>%s</b></p></td>' % E(h)
                           for h in ['序号', '字段名', '取值逻辑', '示例值']) + '</tr>']
    for i, (name, logic, val) in enumerate(ROWS, 1):
        trs.append(
            '<tr>'
            '<td vertical-align="top"><p>%d</p></td>'
            '<td vertical-align="top"><p>%s</p></td>'
            '<td vertical-align="top"><p>%s</p></td>'
            '<td vertical-align="top"><p>%s</p></td>'
            '</tr>' % (i, E(name), linkify(logic), E(val))
        )
    return '<table>' + ''.join(trs) + '</table>'
