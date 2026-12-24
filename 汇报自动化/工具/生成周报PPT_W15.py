# -*- coding: utf-8 -*-
"""基于飞书最新版 W14 正式版（12 页，用户手改稿）生成 W15 周报 PPTX。

相对 12 页脚本的差异：
- 默认模板为 素材/JLRS第十四周周报_1217_飞书最新版.pptx（保留用户 12/24 更新的主计划、风险与决策）
- 新增 move_timeline_marker()：把 P2「项目主计划」甘特图里的当前周标记
  （组合75 → Group 37：蓝色倒三角 AutoShape 39 + 竖线 Connector 38）右移到本周节点
- 不调用 normalize_text_format()：避免把 P2 顶部红色说明文字改黑
- 决策表允许 21+ 条，按 10 条/页拆分到 P10/P11
"""
import copy
import json
import os
import sys

from pptx.dml.color import RGBColor
from pptx.util import Pt

from 生成周报PPT import (
    resize, clear_merge, replace_cover, blank_screenshots,
    fit_table_height, fit_risk_table,
)

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, '..', '素材', 'JLRS第十四周周报_1217_飞书最新版.pptx')
WEEK_STEP_IN = 0.293  # W13→W14 实测步长（约 1 周 = 0.293 英寸）


def set_cell_plain(cell, value, font_pt):
    """重写单元格文本，显式统一黑色与字号，避免继承模板首 run 的红色/大字号。"""
    tf = cell.text_frame
    lines = str(value if value is not None else '').split('\n')
    for p in list(tf.paragraphs)[1:]:
        p._element.getparent().remove(p._element)
    p0 = tf.paragraphs[0]
    for r in list(p0.runs):
        r._r.getparent().remove(r._r)
    for idx, line in enumerate(lines):
        p = p0 if idx == 0 else tf.add_paragraph()
        run = p.add_run()
        run.text = line
        run.font.size = Pt(font_pt)
        run.font.color.rgb = RGBColor(0, 0, 0)
        run.font.name = '微软雅黑'


def fill_table_plain(slide, data_rows, header_rows=2, group_col=None, font_pt=9.5):
    tables = [sh.table for sh in slide.shapes if sh.has_table]
    if not tables:
        raise RuntimeError('该页没有表格')
    table = tables[0]
    resize(table, header_rows + len(data_rows))
    if group_col is not None:
        for r in range(header_rows, len(table.rows)):
            clear_merge(table.cell(r, group_col))
    for i, row in enumerate(data_rows):
        r = header_rows + i
        for c, val in enumerate(row):
            if c >= len(table.columns):
                break
            set_cell_plain(table.cell(r, c), val, font_pt)
    if group_col is not None and data_rows:
        start = 0
        for i in range(1, len(data_rows) + 1):
            if i == len(data_rows) or data_rows[i][group_col] != data_rows[start][group_col]:
                n = i - start
                if n > 1:
                    table.cell(header_rows + start, group_col)._tc.set('rowSpan', str(n))
                    for k in range(start + 1, i):
                        table.cell(header_rows + k, group_col)._tc.set('vMerge', '1')
                        set_cell_plain(table.cell(header_rows + k, group_col), '', font_pt)
                start = i


def move_timeline_marker(prs, delta_in=WEEK_STEP_IN):
    slide = prs.slides[1]
    groups = [sh for sh in slide.shapes if sh.shape_type == 6]
    if not groups:
        raise RuntimeError('P2 未找到甘特图组合')
    parent = groups[0]
    marker = next((c for c in parent.shapes
                   if c.shape_type == 6 and c.name == 'Group 37'), None)
    if marker is None:
        raise RuntimeError('P2 未找到当前周标记 Group 37')
    delta = int(round(delta_in * 914400))
    for child in marker.shapes:
        child.left += delta
    return [(c.name, round(c.left / 914400, 3)) for c in marker.shapes]


def build(data, out_path, template=TEMPLATE, marker_step=WEEK_STEP_IN):
    from pptx import Presentation
    prs = Presentation(template)
    if len(prs.slides) != 12:
        raise RuntimeError('模板页数不是 12，请确认使用飞书最新版 W14 正式版')

    replace_cover(prs.slides[0], data.get('week', 'W15'), data.get('date', ''))
    moved = move_timeline_marker(prs, marker_step)
    print('timeline marker moved:', moved)

    if 'this_week' in data:
        fill_table_plain(prs.slides[2], data['this_week'], 2, 0, 9.5)
        fit_table_height(prs.slides[2], prs.slide_height, 2, 0.72)
    if 'next_week' in data:
        fill_table_plain(prs.slides[3], data['next_week'], 2, 0, 10)
        fit_table_height(prs.slides[3], prs.slide_height, 2, 0.50)

    risk_pt = data.get('risk_font_pt', 8)
    for idx, key in ((4, 'risk_open1'), (5, 'risk_open2'), (6, 'risk_closed')):
        if key in data:
            fill_table_plain(prs.slides[idx], data[key], 1, None, risk_pt)
            fit_risk_table(prs.slides[idx], prs.slide_height, risk_pt)

    for idx in (7, 8):
        blank_screenshots(prs.slides[idx])

    if 'decisions' in data:
        rows = data['decisions']
        if len(rows) > 22:
            raise RuntimeError('关键决策超过 22 条，需人工增设续页')
        fill_table_plain(prs.slides[9], rows[:10], 1, None, 10.5)
        fill_table_plain(prs.slides[10], rows[10:], 1, None, 10.5)
        fit_table_height(prs.slides[9], prs.slide_height, 1, 0.30)
        fit_table_height(prs.slides[10], prs.slide_height, 1, 0.30)

    prs.save(out_path)
    return out_path


if __name__ == '__main__':
    if len(sys.argv) >= 3:
        template = TEMPLATE
        args = list(sys.argv[1:])
        if '--template' in args:
            i = args.index('--template')
            template = args[i + 1]
            del args[i:i + 2]
        step = WEEK_STEP_IN
        if '--step' in args:
            i = args.index('--step')
            step = float(args[i + 1])
            del args[i:i + 2]
        with open(args[0], encoding='utf-8') as f:
            data = json.load(f)
        build(data, args[1], template, step)
        print('generated:', args[1], '| template:', os.path.basename(template))
    else:
        print(__doc__)
