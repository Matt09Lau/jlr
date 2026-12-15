# -*- coding: utf-8 -*-
"""生成 库存短缺与过量预警 计算实例 xlsx（带真实 Excel 公式）。
4 个配件用例来自原始需求 3.6.2.2 的数据用例 sheet。
"""
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "计算实例"

headers = [
    "配件号", "open_po数量", "可用库存数量", "库间在途数量", "缺货数量",
    "过去3个月均值", "最高风控线", "最低风控线", "过去12月需求", "过去36月需求",
    "预期库存数量", "库存过量数量", "预期库存月数", "预期库存天数",
    "可用月数", "可用天数", "预期库存预警", "可用预警", "库存标签",
]
# 输入数据（黄底）：配件号 + B~J
data = [
    ["LR062541", 10, 50, 50, 10, 10,   200, 150, 20, 30],
    ["LR062542", 15, 100, 65, 15, 16.5, 130, 50,  20, 30],
    ["LR062543", 10, 20, 30, 20, 4,    50,  30,  0,  0],
    ["LR062544", 0,  10, 0,  0,  0,    0,   0,   0,  2],
]

# 表名行
ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=19)
t = ws.cell(1, 1, "库存短缺与过量预警 · 计算实例（黄底＝可改输入，蓝底＝公式，绿底＝结果）")
t.font = Font(bold=True, size=12, color="1F3864")
t.fill = PatternFill("solid", fgColor="D9E2F3")
t.alignment = Alignment(horizontal="left", vertical="center")
ws.row_dimensions[1].height = 22

# 样式
thin = Side(style="thin", color="BFBFBF")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
head_fill = PatternFill("solid", fgColor="1F4E79")
head_font = Font(bold=True, color="FFFFFF", size=10)
input_fill = PatternFill("solid", fgColor="FFF2CC")   # 输入 黄
calc_fill  = PatternFill("solid", fgColor="DDEBF7")   # 公式 蓝
result_fill= PatternFill("solid", fgColor="E2EFDA")   # 结果 绿
key_fill   = PatternFill("solid", fgColor="F2F2F2")   # 配件号 灰

# 表头行
for c, h in enumerate(headers, 1):
    cell = ws.cell(2, c, h)
    cell.fill = head_fill; cell.font = head_font
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border = border
ws.row_dimensions[2].height = 32

# 数据行 + 公式
for r, row in enumerate(data, 3):
    for c, v in enumerate(row, 1):
        cell = ws.cell(r, c, v)
        cell.fill = key_fill if c == 1 else input_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = border
    # 公式列 K~S (11~19)
    formulas = {
        11: f"=B{r}+C{r}+D{r}-E{r}",                                   # 预期库存数量
        12: f"=MAX(K{r}-G{r},0)",                                       # 库存过量数量
        13: f"=ROUND(IF(F{r}=0,999,K{r}/F{r}),2)",                      # 预期库存月数
        14: f"=ROUND(M{r}*30,0)",                                       # 预期库存天数
        15: f"=ROUND(IF(F{r}=0,999,C{r}/F{r}),2)",                      # 可用月数
        16: f"=ROUND(O{r}*30,0)",                                       # 可用天数
        17: f'=IF(K{r}>G{r},"高库存预警",IF(K{r}<H{r},"低库存预警","预期库存正常"))',
        18: f'=IF(C{r}>G{r},"高库存预警",IF(C{r}<H{r},"低库存预警","预期库存正常"))',
        19: f'=IF(I{r}=0,IF(J{r}=0,"呆滞","部分呆滞"),"正常")',
    }
    for c, f in formulas.items():
        cell = ws.cell(r, c, f)
        cell.fill = result_fill if c >= 17 else calc_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = border

# 列宽
widths = [13,11,12,12,9,13,11,11,12,12,12,12,12,12,10,10,14,14,12]
from openpyxl.utils import get_column_letter
for i, w in enumerate(widths, 1):
    ws.column_dimensions[get_column_letter(i)].width = w

# 冻结前两列
ws.freeze_panes = "B3"

wb.save("库存短缺与过量预警_计算实例.xlsx")
print("saved xlsx")

# 本地回读校验公式
wb2 = openpyxl.load_workbook("库存短缺与过量预警_计算实例.xlsx")
w = wb2.active
print("max_row", w.max_row, "max_col", w.max_column)
for r in range(3, 7):
    print("行%d"%r, "预期库存=", w.cell(r,11).value, "过量=", w.cell(r,12).value,
          "预期月数=", w.cell(r,13).value, "可用月数=", w.cell(r,15).value,
          "预期预警=", w.cell(r,17).value, "标签=", w.cell(r,19).value)
