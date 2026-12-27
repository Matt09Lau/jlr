# -*- coding: utf-8 -*-
"""V5 Sheet1：库存深度双案例（参考 4.3.2.12 TaiEst 样式，当日逐月/跨年逐年，两案例空一行隔开）。"""
NC = 12  # A..L
COLS = [chr(65 + i) for i in range(NC)]
YEARS = list(range(2027, 2036))
YDAYS = [366 if y % 4 == 0 and (y % 100 != 0 or y % 400 == 0) else 365 for y in YEARS]


def blank():
    return [{} for _ in range(NC)]


def sv(row, col, v):
    row[ord(col) - 65] = {'value': v}


def sf(row, col, f):
    row[ord(col) - 65] = {'formula': f}


def case_block(start, title, avail, exp):
    """每个案例 21 行；start 为 1-based 标题行号，A(k) 返回块内第 k 行的绝对行号。"""
    b = [blank() for _ in range(21)]
    R = lambda k: b[k - 1]  # noqa: E731
    A = lambda k: start + k - 1  # noqa: E731

    sv(R(1), 'A', title)
    sv(R(2), 'A', '计算日期'); sf(R(2), 'B', '=DATE(2026,12,4)')
    sv(R(3), 'A', '全网可用库存数量'); sv(R(3), 'B', avail)
    sv(R(4), 'A', '全网预期库存数量'); sv(R(4), 'B', exp)
    sv(R(5), 'A', '期间'); sv(R(5), 'B', '2026.12（常规预测）')
    for i, y in enumerate(YEARS):
        sv(R(5), COLS[2 + i], '%d（%d年预测）' % (y, i + 1))
    sv(R(6), 'A', '预测数值'); sv(R(6), 'B', 20)
    for i in range(9):
        sv(R(6), COLS[2 + i], 120)
    sv(R(7), 'A', '当月/当年天数')
    sf(R(7), 'B', '=DAY(EOMONTH($B$%d,0))' % A(2))
    for i, d in enumerate(YDAYS):
        sv(R(7), COLS[2 + i], d)
    sv(R(8), 'A', '单日使用量')
    for col in COLS[1:]:
        sf(R(8), col, '=IF(%s%d=0,0,%s%d/%s%d)' % (col, A(7), col, A(6), col, A(7)))
    # R9 空行（预测输入与扣减过程分隔，同参考文档样式）
    sv(R(10), 'A', '期间末日')
    sf(R(10), 'B', '=EOMONTH($B$%d,0)' % A(2))
    for i, y in enumerate(YEARS):
        sv(R(10), COLS[2 + i], '=DATE(%d,12,31)' % y)
    sv(R(11), 'A', '最大可用天数')
    sf(R(11), 'B', '=DAY(EOMONTH($B$%d,0))-DAY($B$%d)' % (A(2), A(2)))
    for i in range(9):
        sf(R(11), COLS[2 + i], '=%s%d' % (COLS[2 + i], A(7)))

    sv(R(12), 'A', '可用期初'); sf(R(12), 'B', '=$B$%d' % A(3))
    sv(R(13), 'A', '可用使用数量')
    sv(R(14), 'A', '可用实际可用天数')
    sv(R(15), 'A', '可用期末')
    sv(R(16), 'A', '预期期初'); sf(R(16), 'B', '=$B$%d' % A(4))
    sv(R(17), 'A', '预期使用数量')
    sv(R(18), 'A', '预期实际可用天数')
    sv(R(19), 'A', '预期期末')
    for i, col in enumerate(COLS[1:]):
        prev = COLS[i]
        c8, c11 = '%s%d' % (col, A(8)), '%s%d' % (col, A(11))
        if i > 0:
            sf(R(12), col, '=%s%d' % (prev, A(15)))
            sf(R(16), col, '=%s%d' % (prev, A(19)))
        a12, a16 = '%s%d' % (col, A(12)), '%s%d' % (col, A(16))
        sf(R(13), col, '=IF(%s<=0,0,MIN(%s,%s*%s))' % (a12, a12, c8, c11))
        sf(R(14), col, '=IF(%s=0,0,IF(%s<=%s*%s,%s/%s,%s))' % (c8, a12, c8, c11, a12, c8, c11))
        sf(R(15), col, '=%s-%s%d' % (a12, col, A(13)))
        sf(R(17), col, '=IF(%s<=0,0,MIN(%s,%s*%s))' % (a16, a16, c8, c11))
        sf(R(18), col, '=IF(%s=0,0,IF(%s<=%s*%s,%s/%s,%s))' % (c8, a16, c8, c11, a16, c8, c11))
        sf(R(19), col, '=%s-%s%d' % (a16, col, A(17)))
    sv(R(20), 'A', '可用天数')
    sf(R(20), 'B', '=ROUND(SUM(B%d:L%d),2)' % (A(14), A(14)))
    sv(R(20), 'C', '可用月数'); sf(R(20), 'D', '=ROUND(B%d/30,2)' % A(20))
    sv(R(21), 'A', '预期库存天数')
    sf(R(21), 'B', '=ROUND(SUM(B%d:L%d),2)' % (A(18), A(18)))
    sv(R(21), 'C', '预期库存月数'); sf(R(21), 'D', '=ROUND(B%d/30,2)' % A(21))
    return b


rows1 = []
rows1 += case_block(1, '【案例一：当年用光】仓网 CJDC；计算日期 2026/12/04；当年12月常规预测 20，长周期1~9年预测均为 120；黄底=输入，蓝底=公式，绿底=结果', 10, 15)
rows1.append(blank())  # 空一行隔开两个案例
rows1 += case_block(23, '【案例二：跨多年用光】仓网 CJDC；计算日期 2026/12/04；当年12月常规预测 20，长周期1~9年预测均为 120；黄底=输入，蓝底=公式，绿底=结果', 200, 280)
rows1.append(blank())
r45 = blank(); sv(r45, 'A', '汇总对照'); sv(r45, 'B', '可用天数'); sv(r45, 'C', '可用月数')
sv(r45, 'D', '预期库存天数'); sv(r45, 'E', '预期库存月数')
rows1.append(r45)
r46 = blank(); sv(r46, 'A', '案例一（当年用光）')
sf(r46, 'B', '=B20'); sf(r46, 'C', '=D20'); sf(r46, 'D', '=B21'); sf(r46, 'E', '=D21')
rows1.append(r46)
r47 = blank(); sv(r47, 'A', '案例二（跨多年用光）')
sf(r47, 'B', '=B42'); sf(r47, 'C', '=D42'); sf(r47, 'D', '=B43'); sf(r47, 'E', '=D43')
rows1.append(r47)
assert len(rows1) == 47
LAST_ROW1, LAST_COL1 = 47, 'L'
