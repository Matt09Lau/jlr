# -*- coding: utf-8 -*-
"""V4 3.3.3 库存标签与预警判断逻辑：完全对齐分仓版（Xj16）写作风格与表格样式。"""
import html as H


def esc(s):
    return H.escape(s, quote=False)


def h(level, marker, title):
    return '<h%d seq="auto" seq-level="auto" seq-marker="%s">%s</h%d>' % (level, marker, title, level)


def p(text):
    return '<p>' + text + '</p>'


def simple_table(widths, headers, rows):
    """分仓版风格：colgroup + thead(th b) + tbody(td vertical-align=top)。"""
    cg = '<colgroup>' + ''.join('<col width="%d"/>' % w for w in widths) + '</colgroup>'
    th = '<thead><tr>' + ''.join('<th vertical-align="top"><p><b>%s</b></p></th>' % esc(x) for x in headers) + '</tr></thead>'
    body = []
    for row in rows:
        tds = []
        for j, cell in enumerate(row):
            ps = cell if isinstance(cell, list) else [cell]
            inner = ''.join('<p>%s</p>' % esc(t) for t in ps)
            tds.append('<td vertical-align="top">%s</td>' % inner)
        body.append('<tr>' + ''.join(tds) + '</tr>')
    return '<table>' + cg + th + '<tbody>' + ''.join(body) + '</tbody></table>'


def tag_note_table():
    """7 行标签说明表，库存标签列按分仓版合并单元格。"""
    cg = '<colgroup><col width="50"/><col width="96"/><col width="210"/><col width="480"/></colgroup>'
    th = ('<thead><tr><th vertical-align="top"><p><b>序号</b></p></th>'
          '<th vertical-align="top"><p><b>库存标签</b></p></th>'
          '<th vertical-align="top"><p><b>标签说明（字段取值）</b></p></th>'
          '<th vertical-align="top"><p><b>判断逻辑</b></p></th></tr></thead>')
    data = [
        ('1', '呆滞', 2, '被替代,过去36个月无需求',
         ['库存标签 = 呆滞 且 被替代', '被替代的判断逻辑：最新替代件号 非空 且 ≠ 配件号']),
        ('2', None, None, '过去36个月无需求',
         ['库存标签 = 呆滞 且 未被替代']),
        ('3', '过剩', 4, '被替代,过去36个月有需求',
         ['库存标签 = 过剩 且 过去36个月需求 ＞ 0 且 被替代']),
        ('4', None, None, '需求下降',
         ['库存标签 = 过剩 且 过去12个月需求环比下降超50%；',
          '（近第 13~24 个月-前12个月需求）/近第 13~24 个月≥50%']),
        ('5', None, None, '最小采购量限制',
         ['库存标签 = 过剩 且 最小订购量 ＞ 全网可用库存数量']),
        ('6', None, None, '过去36个月有需求',
         ['库存标签 = 过剩 且 过去36个月需求 ＞ 0 且 未被替代']),
        ('7', '正常', 1, '正常',
         ['库存标签 = 正常']),
    ]
    body = []
    for no, tag, rowspan, note, logic in data:
        tds = ['<td vertical-align="middle"><p align="center">%s</p></td>' % no]
        if tag is not None:
            rs = ' rowspan="%d"' % rowspan if rowspan > 1 else ''
            align = ' align="center"' if tag == '正常' else ''
            tds.append('<td%s vertical-align="middle"><p%s>%s</p></td>' % (rs, align, esc(tag)))
        tds.append('<td vertical-align="middle"><p>%s</p></td>' % esc(note))
        tds.append('<td vertical-align="top">' + ''.join('<p>%s</p>' % esc(x) for x in logic) + '</td>')
        body.append('<tr>' + ''.join(tds) + '</tr>')
    return '<table>' + cg + th + '<tbody>' + ''.join(body) + '</tbody></table>'


def tag_logic_section_v4():
    """3.3.3 库存标签与预警判断逻辑，逐块对齐分仓版 3.3.2 / 3.3.3 写法。"""
    out = []

    out.append(h(4, '3.3.3.1', '呆滞判断'))
    out.append(p('输出字段：是否呆滞（是 / 否）、呆滞数量。'))
    out.append(p('呆滞数量 ＝ IF(是否呆滞 ＝ 是, 全网可用库存数量, 0)。'))
    out.append(p('判断逻辑：'))
    out.append(simple_table([60, 420, 120], ['序号', '判断逻辑', '输出值'], [
        ['1', '本报表.过去36个月需求 ＝ 0 且 本报表.36个月内新件 ＝ 否', '是'],
        ['2', '其余（过去36个月需求 ＞ 0，或 36个月内新件 ＝ 是）', '否'],
    ]))

    out.append(h(4, '3.3.3.2', '过剩判断'))
    out.append(p('输出字段：是否过剩（是 / 否）、过剩数量。'))
    out.append(p('过剩数量 ＝ IF(是否过剩 ＝ 是, MAX(全网可用库存数量 − 本报表.过去36个月需求, 0), 0)。'))
    out.append(p('判断逻辑：'))
    out.append(simple_table([60, 420, 120], ['序号', '判断逻辑', '输出值'], [
        ['1', '本报表.过去36个月需求 ＞ 0 且 可用月数 ＞ 12个月，且 是否一次买断 ＝ 否 且 是否有活动 ＝ 否', '是'],
        ['2', '其余情形', '否'],
    ]))

    out.append(h(4, '3.3.3.3', '库存标签'))
    out.append(p('输出字段：库存标签（呆滞 / 过剩 / 正常）。'))
    out.append(p('报表扩展信息.手工库存标签有值时，本报表.库存标签直接取该值（如「X540未量产」），标签说明记「手工维护」，不再执行下方系统判断。'))
    out.append(p('判断逻辑：'))
    out.append(simple_table([60, 420, 120], ['序号', '判断逻辑', '输出值'], [
        ['1', '是否呆滞 ＝ 是', '呆滞'],
        ['2', '是否呆滞 ＝ 否 且 是否过剩 ＝ 是', '过剩'],
        ['3', '其余', '正常'],
    ]))

    out.append(h(4, '3.3.3.4', '标签说明'))
    out.append(p('每个库存标签内的标签说明，按照下表的顺序命中后即停止。'))
    out.append(tag_note_table())
    out.append(p('前12个月需求＝近第 13~24 个月全网销量合计，全网销量口径同 3.2 报表取值范围。'))

    out.append(h(4, '3.3.3.5', '预期库存预警'))
    out.append(p('输出字段：预期库存预警（高库存预警 / 低库存预警 / 预期库存正常）'))
    out.append(p('判断逻辑：'))
    out.append(simple_table([60, 330, 130], ['序号', '库存数量判定（本报表.全网预期库存数量）', '输出值'], [
        ['1', '< 本报表.最新件订购点', '低库存预警'],
        ['2', '> 本报表.最新件目标库存', '高库存预警'],
        ['3', '本报表.最新件最低风控线 ≤ 本报表.全网预期库存数量 ≤ 本报表.最新件最高风控线', '预期库存正常'],
    ]))

    out.append(h(4, '3.3.3.6', '可用预警'))
    out.append(p('输出字段：可用预警（高库存预警 / 低库存预警 / 预期库存正常）'))
    out.append(p('判断逻辑：'))
    out.append(simple_table([60, 330, 130], ['序号', '库存数量判定（本报表.全网可用库存数量）', '输出值'], [
        ['1', '< 本报表.最新件订购点', '低库存预警'],
        ['2', '> 本报表.最新件目标库存', '高库存预警'],
        ['3', '本报表.最新件最低风控线 ≤ 本报表.全网可用库存数量 ≤ 本报表.最新件最高风控线', '预期库存正常'],
    ]))
    return ''.join(out)
