# -*- coding: utf-8 -*-
"""V6 库存深度双案例（计算日期提前至 2026/07/04，当年 6 个月常规预测 + 未来 9 年长周期预测）。

每案 21 行，中间空一行；4 个输出结果紧跟对应案例，无末尾汇总对照表。
"""
import calendar

D = 4  # 计算日期 2026/07/04 的 DAY
MONTHS = [(2026, m) for m in range(7, 13)]
FC_MONTH = [24, 18, 30, 15, 21, 20]
YEARS = list(range(2027, 2036))
FC_YEAR = 120
PERIODS = (['%d.%02d（常规预测）' % (y, m) for y, m in MONTHS]
           + ['%d（%d年预测）' % (y, k) for k, y in enumerate(YEARS, 1)])
FORECAST = FC_MONTH + [FC_YEAR] * 9
DAYS = [calendar.monthrange(y, m)[1] for y, m in MONTHS] + [366 if calendar.isleap(y) else 365 for y in YEARS]
N = len(PERIODS)
LAST_COL = chr(ord('A') + N)  # P (16 列)
LAST_ROW1 = 43


def col(i):
    return chr(ord('A') + i)


def EOM(y, m):
    return '=DATE(%d,%d+1,0)' % (y, m)


def case_rows(start, title, avail_stock, exp_stock):
    """返回从 start 行开始的 21 行列表；每行为 dict{0:'...'}（列索引->值/公式）。"""
    rows = []
    add = lambda *vals: rows.append({i: v for i, v in enumerate(vals) if v is not None})
    add(title)
    add('计算日期', '=DATE(2026,7,4)')
    add('全网可用库存数量', avail_stock)
    add('全网预期库存数量', exp_stock)
    add('期间', *PERIODS)
    add('预测数值', *FORECAST)
    add('当月/当年天数', *DAYS)
    add('单日使用量', *['=%s%d/%s%d' % (col(i + 1), start + 5, col(i + 1), start + 6) for i in range(N)])
    add('')  # 预测区与扣减区之间空一行
    # 期间末日
    ends = []
    for i, (y, m) in enumerate(MONTHS):
        ends.append(EOM(y, m))
    for y in YEARS:
        ends.append('=DATE(%d,12,31)' % y)
    add('期间末日', *ends)
    # 最大可用天数：首月 = 当月天数 − DAY(计算日期)；其余 = 当月/当年天数
    maxd = ['=DAY(%s%d)-DAY($B$%d)' % (col(i + 1), start + 9, start + 1) if i == 0
            else '=%s%d' % (col(i + 1), start + 6) for i in range(N)]
    add('最大可用天数', *maxd)
    # 可用期初 / 使用数量 / 实际天数 / 期末
    av_open = ['=$B$%d' % (start + 2)] + ['=%s%d' % (col(i), start + 14) for i in range(1, N)]
    add('可用期初', *av_open)
    add('可用使用数量', *['=MIN(%s%d,%s%d*%s%d)' % (col(i + 1), start + 11, col(i + 1), start + 7, col(i + 1), start + 10)
                    for i in range(N)])
    add('可用实际可用天数', *['=IF(%s%d=0,0,MIN(%s%d,%s%d/%s%d))' % (
        col(i + 1), start + 7, col(i + 1), start + 10, col(i + 1), start + 11, col(i + 1), start + 7)
        for i in range(N)])
    add('可用期末', *['=%s%d-%s%d' % (col(i + 1), start + 11, col(i + 1), start + 12) for i in range(N)])
    # 预期期初 / 使用数量 / 实际天数 / 期末
    ex_open = ['=$B$%d' % (start + 3)] + ['=%s%d' % (col(i), start + 18) for i in range(1, N)]
    add('预期期初', *ex_open)
    add('预期使用数量', *['=MIN(%s%d,%s%d*%s%d)' % (col(i + 1), start + 15, col(i + 1), start + 7, col(i + 1), start + 10)
                    for i in range(N)])
    add('预期实际可用天数', *['=IF(%s%d=0,0,MIN(%s%d,%s%d/%s%d))' % (
        col(i + 1), start + 7, col(i + 1), start + 10, col(i + 1), start + 15, col(i + 1), start + 7)
        for i in range(N)])
    add('预期期末', *['=%s%d-%s%d' % (col(i + 1), start + 15, col(i + 1), start + 16) for i in range(N)])
    add('可用天数', '=SUM(B%d:%s%d)' % (start + 13, LAST_COL, start + 13), '可用月数', '=B%d/30' % (start + 19))
    add('预期库存天数', '=SUM(B%d:%s%d)' % (start + 17, LAST_COL, start + 17), '预期库存月数', '=B%d/30' % (start + 20))
    assert len(rows) == 21
    return rows


rows1 = (
    case_rows(1, '【案例一：当年用光】仓网 CJDC；计算日期 2026/07/04；当年7~12月常规预测 24/18/30/15/21/20，长周期1~9年预测均120；黄底=输入，蓝底=公式，绿底=结果', 10, 15)
    + [{}]
    + case_rows(23, '【案例二：跨多年用光】仓网 CJDC；计算日期 2026/07/04；当年7~12月常规预测 24/18/30/15/21/20，长周期1~9年预测均120；黄底=输入，蓝底=公式，绿底=结果', 460, 540)
)
assert len(rows1) == LAST_ROW1
