# -*- coding: utf-8 -*-
"""基于 W13 正式版（12 页）生成新一周周报 PPTX。

W13 正式版页位（用户手改过，删掉了 13 页版的「外部系统推进」页）：
  P1  封面
  P2  项目主计划（甘特图）
  P3  本周计划及交付内容（表 6 列，表头 2 行）
  P4  下周计划及交付内容（表 5 列，表头 2 行）
  P5  风险管理-1（表 9 列，表头 1 行，risk_open1）
  P6  风险管理-2（表 9 列，表头 1 行，risk_open2）
  P7  风险管理-已关闭（表 9 列，表头 1 行，risk_closed）
  P8/P9 待办事项（截图页，清空换空白占位框，用户自贴）
  P10/P11 关键决策（表 4 列，表头 1 行，各 10 行）
  P12 尾页（图片保留）
"""
import io
import json
import os
import sys

from pptx import Presentation

from 生成周报PPT import (
    fill_table, replace_cover, blank_screenshots,
    fit_table_height, fit_risk_table,
)
from 生成周报PPT_13页 import normalize_text_format, normalize_plan_table_fonts

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, '..', '周报', 'JLRS第十三周周报_1210.pptx')
PICTURE = 13


def build(data, out_path=None, template=TEMPLATE):
    prs = Presentation(template)
    if len(prs.slides) != 12:
        raise RuntimeError('模板页数不是 12，请确认使用 W13 正式版（12 页）')
    replace_cover(prs.slides[0], data.get('week', 'W14'), data.get('date', ''))

    # P3 本周 / P4 下周
    if 'this_week' in data:
        fill_table(prs.slides[2], data['this_week'], 2, 0)
        fit_table_height(prs.slides[2], prs.slide_height, 2, 0.72)
    if 'next_week' in data:
        fill_table(prs.slides[3], data['next_week'], 2, 0)
        fit_table_height(prs.slides[3], prs.slide_height, 2, 0.50)

    # P5/P6 风险-open，P7 已关闭
    for idx, key in ((4, 'risk_open1'), (5, 'risk_open2'), (6, 'risk_closed')):
        if key in data:
            fill_table(prs.slides[idx], data[key], 1, None)
            fit_risk_table(prs.slides[idx], prs.slide_height,
                           data.get('risk_font_pt', 9))

    # P8/P9 待办事项截图页留空占位（用户自贴）
    for idx in (7, 8):
        blank_screenshots(prs.slides[idx])

    # P10/P11 关键决策（各 10 行）
    if 'decisions' in data:
        rows = data['decisions']
        if len(rows) > 20:
            raise RuntimeError('关键决策超过 20 条，需人工增设续页')
        fill_table(prs.slides[9], rows[:10], 1, None)
        fill_table(prs.slides[10], rows[10:20], 1, None)

    normalize_text_format(prs)
    normalize_plan_table_fonts(prs)
    if out_path:
        prs.save(out_path)
    else:
        buf = io.BytesIO()
        prs.save(buf)
        return len(buf.getvalue())


if __name__ == '__main__':
    if len(sys.argv) >= 3:
        template = TEMPLATE
        args = list(sys.argv[1:])
        if '--template' in args:
            i = args.index('--template')
            template = args[i + 1]
            del args[i:i + 2]
        with open(args[0], encoding='utf-8') as f:
            data = json.load(f)
        build(data, args[1], template)
        print('generated:', args[1], '| template:', os.path.basename(template))
    else:
        print(__doc__)
