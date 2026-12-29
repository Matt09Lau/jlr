# -*- coding: utf-8 -*-
"""基于 rev523 用户基线重建 3.4 计算输出表（59 字段，序号连续，补齐新字段与口径）"""
import re
from html import escape as E

SRC = r'D:/数策/捷豹路虎项目/PRD迭代3/report/_se5_v10_now.xml'
OUT = r'D:/数策/捷豹路虎项目/PRD迭代3/report/_net_v10_table34.xml'
TBL = 'doxcnAfsHuEXeamlCIMH0Ua20db'
RED = 'rgb(216,57,49)'


def link(sid, label):
    return ('<a href="https://rv5ng7gbiu.feishu.cn/wiki/KhRtweL2viSQu3kvHzRcdnL8n1b?sheet=%s">'
            '<span text-color="rgb(100,37,208)">%s</span></a>') % (sid, E(label))


def red(t):
    return '<span text-color="%s">%s</span>' % (RED, E(t))


c = open(SRC, encoding='utf-8').read()
i = c.find('<table id="' + TBL + '"')
seg = c[i:c.find('</table>', i) + 8]
trs = re.findall(r'<tr>(.*?)</tr>', seg, re.S)
assert len(trs) == 60, len(trs)

rows = []
for k, tr in enumerate(trs):
    tds = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
    def inner(td):
        ps = re.findall(r'<p[^>]*>(.*?)</p>', td, re.S)
        return '<br/>'.join(x.strip() for x in ps if x.strip())
    if k == 0:
        rows.append(['序号', '字段名', '取值逻辑', '示例值'])
    else:
        assert len(tds) == 4, (k, len(tds))
        rows.append([inner(t) for t in tds])

# 按字段名精确定位（防串行）
def txt(x):
    return re.sub(r'<[^>]+>', '', x).strip()

idx = {txt(r[1]): k for k, r in enumerate(rows) if k > 0}
for name in ['仓库', '替代时间', '替代是否超过一年', '替代链条展示', '过去3个月月均销量',
             '过去第1年需求', '过去第10年需求', '过去36个月需求', '预期库存月数', '预期库存天数',
             '可用月数', '可用天数', '标签说明', '建议行动']:
    assert name in idx, name

# 1) 仓库 -> 仓网（3 个仓网 tab）
k = idx['仓库']
rows[k][1] = '仓网'
rows[k][2] = '仓网维度，取值 CJLR / JLR / JLRC（对应中心仓 CJDC / GB09 / CN00，跨仓网不共享库存）；本行库存、销量等均取该仓网下全部仓库之和'
rows[k][3] = 'CJLR'

# 2) 替代链 3 字段补齐
k = idx['替代时间']
rows[k][2] = link('5XYzoH', '替换关系') + '.生效日期（Supersession.Valid From）；无对应替代关系记录时为空'
rows[k][3] = '2024-03-02'
k = idx['替代是否超过一年']
rows[k][2] = '当前时间 − 替代时间 ＞ 365 天 → 是，否则 → 否'
rows[k][3] = '是'
k = idx['替代链条展示']
rows[k][2] = link('5XYzoH', '替换关系') + '：按该配件所在完整替代链展示（配件号 → … → 最新替代件号），并标示已激活 / 未激活状态'
rows[k][3] = 'LR015276 → LR072618 → LR013995'

# 3) 销量口径：用该零件在仓网下的原始销量 order_qty，不用替代链处理销量
k = idx['过去3个月月均销量']
rows[k][2] = ('近 3 个月该零件在当前仓网下全部仓库销量之和 ÷ 3（保留 2 位小数）；'
              '销量取' + link('2gVfdJ', '替代后历史销量表') + '.订单数量（order_qty，汇总原始销量），'
              '按配件号精确匹配当前配件、按仓库编码过滤该仓网下全部仓库、按订单日期取区间，不按最新替代件号归并；无数据记 0')
for name in ['过去6个月月均销量', '过去12个月月均销量', '过去1年加权月均销量', '过去36个月需求']:
    pass  # 这些行已写「销量口径同「过去3个月月均销量」」，自动继承
for n in range(1, 11):
    name = '过去第%d年需求' % n
    k = idx[name]
    yr = 2026 - n
    rows[k][2] = ('「过去第%d年」为计算日期所在年份的前 %d 个完整自然年（本例 %d 年）；'
                  '该自然年该零件在当前仓网下全部仓库原始销量之和；按' % (n, n, yr)
                  + link('2gVfdJ', '替代后历史销量表')
                  + '.订单数量（order_qty，汇总原始销量）汇总，按配件号精确匹配当前配件、按仓库编码过滤该仓网下全部仓库、按订单日期取该自然年，不按最新替代件号归并；销量口径同「过去3个月月均销量」，无数据记 0')

# 4) 库存深度两种分支
depth = {
    '预期库存月数': '见 3.3.1 库存深度：起扣库存＝本报表.全网预期库存数量；配件号＝最新替代件号走 3.3.1.1（预测数据计算），配件号≠最新替代件号走 3.3.1.2（分仓过去一年加权MAD计算）；预测合计＝0 或加权MAD＝0 记 -1；保留 2 位小数',
    '预期库存天数': '见 3.3.1 库存深度：起扣库存＝本报表.全网预期库存数量；两种分支与 -1 口径同「预期库存月数」；天数 ＝ 月数 × 30（按未取整月数计算），保留 2 位小数',
    '可用月数': '见 3.3.1 库存深度：起扣库存＝本报表.全网可用库存数量；两种分支与 -1 口径同「预期库存月数」；保留 2 位小数',
    '可用天数': '见 3.3.1 库存深度：起扣库存＝本报表.全网可用库存数量；两种分支与 -1 口径同「预期库存月数」；天数 ＝ 月数 × 30（按未取整月数计算），保留 2 位小数',
}
for name, logic in depth.items():
    rows[idx[name]][2] = logic

# 5) 标签说明示例值与建议行动
rows[idx['标签说明']][3] = '未被替代'
k = idx['建议行动']
rows[k][2] = '与库存标签对应：呆滞 → 促销、内售、报废；过剩 → 取消订单管控、PO review、采购计划复盘；正常 → 无'
rows[k][3] = '取消订单管控、PO review、采购计划复盘'

# 6) 重排序号 1..N，3 个替代链字段保持用户标红
for n, r in enumerate(rows[1:], 1):
    r[0] = str(n)
    if r[1] in ('替代时间', '替代是否超过一年', '替代链条展示'):
        r[1] = red(r[1])
        if not r[2].startswith('<span') and not r[2].startswith('<a '):
            r[2] = red(r[2])
        else:
            # 紫色链接与红字并存时，仅示例值/逻辑尾部说明标红；保持链接不改色
            pass

tr_xml = ['<tr>' + ''.join('<td vertical-align="top"><p><b>%s</b></p></td>' % E(h) for h in rows[0]) + '</tr>']
for r in rows[1:]:
    tr_xml.append('<tr>' + ''.join('<td vertical-align="top"><p>%s</p></td>' % v for v in r) + '</tr>')
xml = '<table>' + ''.join(tr_xml) + '</table>'
open(OUT, 'w', encoding='utf-8').write(xml)
print('ROWS', len(rows) - 1, 'XML_LEN', len(xml))
for n, r in enumerate(rows[1:], 1):
    print(n, re.sub(r'<[^>]+>', '', r[1]), '|', re.sub(r'<[^>]+>', '', r[2])[:70], '|', re.sub(r'<[^>]+>', '', r[3])[:50])
