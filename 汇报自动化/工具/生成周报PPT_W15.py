# -*- coding: utf-8 -*-
"""基于飞书最新版 W14 正式版（12 页，用户手改稿）生成 W15 周报 PPTX。

相对 12 页脚本的差异：
- 默认模板为 素材/JLRS第十四周周报_1217_飞书最新版.pptx（保留用户 12/24 更新的主计划、风险与决策）
- 新增 move_timeline_marker()：把 P2「项目主计划」甘特图里的当前周标记
  （组合75 → Group 37：蓝色倒三角 AutoShape 39 + 竖线 Connector 38）右移到本周节点
- 不调用 normalize_text_format()：避免把 P2 顶部红色说明文字改黑
- 决策表允许 21+ 条，按 10 条/页拆分到 P10/P11
- 分类列单元格按分组正确纵向合并（rowSpan 起始于分组首行），边框统一 #999999，
  清除模板残留的红色 endParaRPr（E60012），字体/字号沿用模板保持一致
"""
import json
import os
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from pptx.util import Pt

from 生成周报PPT import (
    resize, clear_merge, replace_cover, blank_screenshots,
    fit_table_height, fit_risk_table,
)

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, '..', '素材', 'JLRS第十四周周报_1217_飞书最新版.pptx')
WEEK_STEP_IN = 0.293  # W13→W14 实测步长（约 1 周 = 0.293 英寸）
BORDER_COLOR = '999999'


def set_cell_plain(cell, value, font_pt, font_name=None):
    """重写单元格文本，显式统一黑色、字号与字体，避免继承模板首 run 的红色/大字号。"""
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
        if font_name:
            run.font.name = font_name
    # 同步清理段落末尾属性，防止空单元格/后续编辑继承红色 E60012
    for p in tf.paragraphs:
        end = p._p.find(qn('a:endParaRPr'))
        if end is not None:
            for clr in end.findall(qn('a:solidFill')):
                end.remove(clr)
            sf = end.makeelement(qn('a:solidFill'), {})
            sc = sf.makeelement(qn('a:srgbClr'), {'val': '000000'})
            sf.append(sc)
            end.insert(0, sf)
            end.set('sz', str(int(round(font_pt * 100))))
            if font_name:
                for tag in ('a:latin', 'a:ea'):
                    el = end.find(qn(tag))
                    if el is None:
                        el = end.makeelement(qn(tag), {})
                        end.append(el)
                    el.set('typeface', font_name)


def detect_cell_font(table, row_idx, col_idx):
    """从模板首行读取字体名与字号，保证生成后与模板格式一致。"""
    cell = table.cell(row_idx, col_idx)
    for p in cell.text_frame.paragraphs:
        for run in p.runs:
            sz = run.font.size.pt if run.font.size else None
            name = run.font.name
            if sz or name:
                return sz, name
    return None, None


def _set_border(tc_pr, tag, present):
    el = tc_pr.find(qn(tag))
    if not present:
        if el is not None:
            tc_pr.remove(el)
        return
    if el is None:
        el = tc_pr.makeelement(qn(tag), {'w': '12700'})
        # 按 OOXML 顺序：lnL, lnR, lnT, lnB
        order = ['a:lnL', 'a:lnR', 'a:lnT', 'a:lnB']
        idx = order.index(tag)
        pos = len(tc_pr)
        for later in order[idx + 1:]:
            found = tc_pr.find(qn(later))
            if found is not None:
                pos = list(tc_pr).index(found)
                break
        tc_pr.insert(pos, el)
    el.set('w', '12700')
    for child in list(el):
        el.remove(child)
    sf = el.makeelement(qn('a:solidFill'), {})
    sc = sf.makeelement(qn('a:srgbClr'), {'val': BORDER_COLOR})
    alpha = sc.makeelement(qn('a:alpha'), {'val': '100000'})
    sc.append(alpha)
    sf.append(sc)
    el.append(sf)


def normalize_group_borders(table, group_col, start_row, n):
    """统一合并分组的列边框：仅外框，无内部横线，颜色 #999999，垂直居中。"""
    for k in range(n):
        cell = table.cell(start_row + k, group_col)
        tc = cell._tc
        tc_pr = tc.find(qn('a:tcPr'))
        if tc_pr is None:
            tc_pr = tc.makeelement(qn('a:tcPr'), {})
            tc.append(tc_pr)
        tc_pr.set('anchor', 'ctr')
        _set_border(tc_pr, 'a:lnL', True)
        _set_border(tc_pr, 'a:lnR', True)
        _set_border(tc_pr, 'a:lnT', k == 0)
        _set_border(tc_pr, 'a:lnB', k == n - 1)


def ensure_non_group_borders(table, group_col, header_rows):
    """非合并列补齐左右灰边，避免 PowerPoint 对未定义共享边回退主题红。"""
    for r in range(header_rows, len(table.rows)):
        for c in range(len(table.columns)):
            if c == group_col:
                continue
            tc = table.cell(r, c)._tc
            tc_pr = tc.find(qn('a:tcPr'))
            if tc_pr is None:
                tc_pr = tc.makeelement(qn('a:tcPr'), {})
                tc.append(tc_pr)
            _set_border(tc_pr, 'a:lnL', True)
            _set_border(tc_pr, 'a:lnR', True)


def sanitize_red_text(table):
    """清理表格中残留的红色字体/段落末尾属性（保留页面装饰色）。"""
    for row in table.rows:
        for cell in row.cells:
            for el in cell._tc.iter():
                if el.tag in (qn('a:rPr'), qn('a:endParaRPr'), qn('a:defRPr')):
                    for sf in el.findall(qn('a:solidFill')):
                        for clr in sf.findall(qn('a:srgbClr')):
                            if clr.get('val', '').upper() == 'E60012':
                                clr.set('val', '000000')


def fill_table_plain(slide, data_rows, header_rows=2, group_col=None, font_pt=None, font_name=None):
    tables = [sh.table for sh in slide.shapes if sh.has_table]
    if not tables:
        raise RuntimeError('该页没有表格')
    table = tables[0]
    if font_pt is None or font_name is None:
        t_pt, t_name = detect_cell_font(table, header_rows, 1)
        font_pt = font_pt or t_pt or 10
        font_name = font_name or t_name or 'Microsoft YaHei'
    # 从 PPT 提取的合并单元格后续行是空字符串，按前一行分类向前填充
    rows = [list(r) for r in data_rows]
    if group_col is not None:
        last_cat = ''
        for row in rows:
            cat = row[group_col].strip() if group_col < len(row) and row[group_col] else ''
            if cat:
                last_cat = cat
            else:
                row[group_col] = last_cat
    resize(table, header_rows + len(rows))
    if group_col is not None:
        for r in range(header_rows, len(table.rows)):
            clear_merge(table.cell(r, group_col))
    for i, row in enumerate(rows):
        r = header_rows + i
        for c, val in enumerate(row):
            if c >= len(table.columns):
                break
            set_cell_plain(table.cell(r, c), val, font_pt, font_name)
    if group_col is not None and rows:
        start = 0
        for i in range(1, len(rows) + 1):
            if i == len(rows) or rows[i][group_col] != rows[start][group_col]:
                n = i - start
                first = header_rows + start
                if n > 1:
                    table.cell(first, group_col)._tc.set('rowSpan', str(n))
                    for k in range(start + 1, i):
                        cell = table.cell(header_rows + k, group_col)
                        cell._tc.set('vMerge', '1')
                        set_cell_plain(cell, '', font_pt, font_name)
                normalize_group_borders(table, group_col, first, n)
                # 分类首格居中
                p = table.cell(first, group_col).text_frame.paragraphs[0]
                p._p.get_or_add_pPr().set('algn', 'ctr')
                start = i
    if group_col is not None:
        ensure_non_group_borders(table, group_col, header_rows)
    sanitize_red_text(table)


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
    prs = Presentation(template)
    if len(prs.slides) != 12:
        raise RuntimeError('模板页数不是 12，请确认使用飞书最新版 W14 正式版')

    replace_cover(prs.slides[0], data.get('week', 'W15'), data.get('date', ''))
    moved = move_timeline_marker(prs, marker_step)
    print('timeline marker moved:', moved)

    if 'this_week' in data:
        fill_table_plain(prs.slides[2], data['this_week'], 2, 0)
        fit_table_height(prs.slides[2], prs.slide_height, 2, 0.72)
    if 'next_week' in data:
        fill_table_plain(prs.slides[3], data['next_week'], 2, 0)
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
