# -*- coding: utf-8 -*-
"""Se5pd V10：三仓网 tab、3.3.1 两种库存深度、销量原始口径、标签说明逻辑、3.4 完善、评审意见"""
import json, subprocess
from html import escape as E

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Se5pdO3HNomE5Axg54TciU3un6f'


def cli(args):
    r = subprocess.run([NODE, RUNJS] + [str(a) for a in args], capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:300]}


def check(d, tag, soft=False):
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print(('OK   ' if ok else 'FAIL ') + tag + ('' if ok else ' | ' + str(d.get('error') or d.get('data', {}).get('warnings'))[:220]))
    if soft:
        return ok
    assert ok, (tag, d)
    return True


def rep(bid, content, tag):
    return check(cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace', '--doc-format', 'xml',
                      '--content', content, '--block-id', bid, '--as', 'user']), tag)


def ins_after(bid, content, tag, soft=False):
    return check(cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after', '--doc-format', 'xml',
                      '--content', content, '--block-id', bid, '--as', 'user']), tag, soft)


def dele(bid, tag):
    return check(cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
                      '--block-id', bid, '--as', 'user']), tag)


def link(sid, label):
    return ('<a href="https://rv5ng7gbiu.feishu.cn/wiki/KhRtweL2viSQu3kvHzRcdnL8n1b?sheet=%s">'
            '<span text-color="rgb(100,37,208)">%s</span></a>') % (sid, E(label))


def fetch(path):
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--scope', 'full', '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), d
    xml = d['data']['document']['content']
    open(path, 'w', encoding='utf-8').write(xml)
    print('FETCH rev', d['data']['document']['revision_id'], '->', path)
    return xml


# ============ 阶段 1：不破坏其他块 ID 的定点替换 ============

# 1) 2 报表基础信息
rep('doxcnO6t4RTN42rnl7JHdt8fmcg', '<p>一行一配件 × 仓网（CJLR / JLR / JLRC）× 数据日期；页面按 3 个仓网分 tab 展示</p>', '2. 数据粒度')
rep('doxcnq1A7TlXW9bWW0lpbtcGpPu', '<p>仓网范围</p>', '2. 仓库范围→仓网范围')
rep('doxcnB7M6NyYnGxK9f9WuMvVaMd',
    '<p>分 3 个仓网 tab：CJLR 仓网（中心仓 CJDC，区域仓 CJV0~CJV3）、JLR 仓网（中心仓 GB09，区域仓 CN00~CN03）、JLRC 仓网（中心仓 CN00，区域仓 CN01~CN03）；每个 tab 展示对应配件与仓网下全部仓库之和，跨仓网不共享库存</p>',
    '2. 仓网范围')

# 2) 3.2 报表取值范围
rep('doxcnoUlsFhVznEuSt0jnpagqFw',
    '<p>配件全集取 预期库存表.配件号；按仓网（CJLR / JLR / JLRC）分别汇总为 1 行，页面以 3 个仓网 tab 分别展示对应配件，不再按仓网内单个仓库拆分。</p>',
    '3.2 配件全集与 tab')
rep('doxcnPFYOuNCwBL1ej3PZkW6cNg',
    '<p>仓网取值 CJLR、JLR、JLRC 共 3 个，参考调拨计划汇总的 3 个仓网 tab；本报表所称「全网」均指对应仓网内的全部仓库，库存与销量均取该仓网下全部仓库之和，跨仓网不共享库存。仓库编码以 仓库主数据.仓库编码 为准。销量与过去N年需求取 ' +
    link('2gVfdJ', '替代后历史销量表') + '.订单数量（order_qty，汇总原始销量），按配件号精确匹配当前配件，不按最新替代件号归并、不使用处理后订单数量。</p>',
    '3.2 仓网与销量口径')

# 3) 3.3.1 引言与标题
rep('doxcnFO3ad25GxC8NJLk5eXqWBd',
    '<p>本模块计算输出 4 个指标：可用天数、可用月数、预期库存天数、预期库存月数；月数 ＝ 天数 ÷ 30。按配件号与最新替代件号是否一致分两种计算方式：一致走 3.3.1.1（预测数据计算），不一致走 3.3.1.2（分仓过去一年加权MAD计算）。原因是预测数据仅基于最新配件号预测，旧配件号无对应预测。</p>',
    '3.3.1 两分支引言')
rep('doxcn3lXKSJs3Q89YDMjTZDQsOh',
    '<p>可用天数与可用月数以本报表.全网可用库存数量为起扣库存，预期库存天数与预期库存月数以本报表.全网预期库存数量为起扣库存。</p>',
    '3.3.1 起扣库存')
rep('doxcncD5QEEieQCXdw1ZOzQaK9d',
    '<h4 seq="auto" seq-level="auto" seq-marker="3.3.1.1">配件号与最新配件号一致（预测数据计算）</h4>',
    '3.3.1.1 标题')
dele('doxcnU4whiHWWbtHMA9jM213Juf', '3.3.1 删除原 计算实例 h4（归入 3.3.1.1）')

# 4) 3.3.2.4 标签说明判断逻辑
TAG_REPS = [
    ('doxcnHGmPIDpSfKAKFv7jMyCGMd', '<p>库存标签 = 呆滞 且 被替代 且 替代是否超过一年 = 是；被替代＝' + link('5XYzoH', '替换关系') + '.最新替代件号 非空 且 ≠ 配件号</p>', '标签1 呆滞/被替代超1年'),
    ('F13VdmiqmoofUBxNwM0cIPAunOg', '<p>库存标签 = 呆滞 且 被替代 且 替代是否超过一年 = 否</p>', '标签1 呆滞/被替代未超1年'),
    ('doxcnAnhMfI56aIzOQNJf1H4AWb', '<p>库存标签 = 呆滞 且 未被替代（最新替代件号为空或 ＝ 配件号）</p>', '标签2 呆滞/未被替代'),
    ('doxcnvKSGbsNpH1KZjq0lxCvRxd', '<p>库存标签 = 过剩 且 过去36个月需求 ＞ 0 且 被替代 且 替代是否超过一年 = 是</p>', '标签3 过剩/被替代超1年'),
    ('LSg3dPgJXoNRNexIl0qcC5GcnFh', '<p>库存标签 = 过剩 且 过去36个月需求 ＞ 0 且 被替代 且 替代是否超过一年 = 否</p>', '标签3 过剩/被替代未超1年'),
    ('doxcn95a7zgX9duZ1w9KiaP3YHb', '<p>库存标签 = 过剩 且 近12个月需求较前12个月需求下降 ≥ 50%；</p>', '标签4 需求下降逻辑1'),
    ('doxcnvED1x83pfklIIbcn4H6kGf', '<p>（近第 13~24 个月需求 − 近12个月需求）÷ 近第 13~24 个月需求 ≥ 50%；近第 13~24 个月需求 ＝ 0 时不命中（销量口径同「过去3个月月均销量」）</p>', '标签4 需求下降逻辑2'),
    ('doxcngaXZo4Rph1GhMCLrvojRvc', '<p>库存标签 = 过剩 且 过去36个月需求 ＞ 0 且 未被替代（最新替代件号为空或 ＝ 配件号）</p>', '标签6 过剩/未被替代'),
]
dele('doxcn8laRrtZMCduEYin5w5ea3b', '标签1 删除重复被替代说明段')
for bid, content, tag in TAG_REPS:
    rep(bid, content, tag)

# 5) 3.4 输出字段总数说明
rep('doxcn8xNi0S7rbvUC5MDxCKLBtg',
    '<p>输出字段共 59 个。过去10年需求＝过去第1年需求～过去第10年需求之和，按该零件在仓网下的原始销量统计，列表中逐年展示并通过「查看趋势图」按钮查看折线图；页面按 CJLR / JLR / JLRC 三个仓网 tab 分别展示对应配件。</p>',
    '3.4 字段总数说明')

# 6) 3.5 计算实例说明
rep('doxcnU0v91af1K8vfzq3lKbm9oe',
    '<p>以 3 个具体场景展示本报表最终字段（CJLR 仓网）：LR062541（案例二，跨多年用光，过剩，可用天数 1200.25、预期库存天数 1443.59、过剩数量 310）、LR071494（呆滞，预测合计为 0，库存深度四项记 -1）、LR062541（案例一，当年用光，报表扩展信息手工库存标签「X540未量产」作为标签说明输出）；列序与上方计算输出表一致，公式格由内嵌表计算。</p>',
    '3.5 计算实例说明')

# 7) 4.1 展示
rep('doxcn6LxRgxXICxgyVUPOBpUVib',
    '<p>页面参考调拨计划汇总，顶部按 CJLR 仓网、JLR 仓网、JLRC 仓网分 3 个 tab，每个 tab 下仅展示该仓网对应的配件；列表按 3.4 计算输出表的 59 个字段顺序展示，数据粒度为一行一配件 × 仓网 × 数据日期；库存深度区分「配件号＝最新替代件号」与「配件号≠最新替代件号」两种计算方式；过去10年需求拆为「过去第1年需求」~「过去第10年需求」10 列逐年展示。每行操作列提供「查看趋势图」按钮，点击弹窗以折线图展示该配件过去10年年度需求趋势（按年份升序）。</p>',
    '4.1 展示')

# 8) 6.1 评审意见 5 条细化 + 补销量口径
REVIEWS = [
    ('AaZxdwwVioCwmOxPElUcQfwWnMb', '<li>分成 3 个 tab 页签：参考调拨计划汇总，按 CJLR 仓网、JLR 仓网、JLRC 仓网分 3 个 tab，每个 tab 下仅展示该仓网对应的配件与仓库，跨仓网不共享库存。</li>', '评审1 三tab'),
    ('IQobd9PRGorVvzxaUjXcHhD9nGb', '<li>增加替代链相关字段：列表新增「替代时间」（Supersession.Valid From / 替换关系.生效日期）、「替代是否超过一年」（当前时间 − 替代时间 ＞ 365 天 → 是 / 否）与「替代链条展示」，查询区新增「替代是否超过一年」下拉筛选。</li>', '评审2 替代链字段'),
    ('NQ85dTlq8oT2muxlDlpcYUCun5c', '<li>库存深度计算逻辑拆成 2 块：配件号与最新配件号一致时沿用预测数据计算；不一致时用分仓过去一年加权MAD计算（预测数据仅基于最新配件号预测）。3.3.1 仅设 3.3.1.1、3.3.1.2 两个子节分别计算。</li>', '评审3 库存深度2块'),
    ('R0LZdempyo7cf6xYiVncWa86nJb', '<li>标签说明的标签调整：按「被替代，替代超过1年 / 被替代，替代未超过1年 / 未被替代 / 需求下降 / 最小采购量限制 / 正常」，结合「替代是否超过一年」「需求下降」「最小订购量」等字段完善逐行判断逻辑。</li>', '评审4 标签说明'),
    ('EUHsd3GChoXGrdxyXBTcGjaWn5g', '<li>增加建议行动字段：与库存标签对应，呆滞 → 促销、内售、报废；过剩 → 取消订单管控、PO review、采购计划复盘；正常 → 无；过去N年需求也不使用替代链处理后的销量，按该零件在仓网下的原始销量统计。</li>', '评审5 建议行动+销量口径'),
]
for bid, content, tag in REVIEWS:
    rep(bid, content, tag)

# ============ 阶段 2：结构性插入（3.3.1.2 与 3.4 新表） ============

# 9) 3.3.1.2 分仓过去一年加权MAD计算
SEC312 = (
    '<h4 seq="auto" seq-level="auto" seq-marker="3.3.1.2">配件号与最新配件号不一致（分仓过去一年加权MAD计算）</h4>'
    '<p>预测数据仅基于最新配件号预测，配件号 ≠ 最新替代件号时不使用预测数据；以该配件在仓网下各分仓的过去一年加权MAD（月均需求）作为日均消耗计算库存深度。</p>'
    '<p>计算公式：</p>'
    '<ol>'
    '<li>分仓销量：按该配件在仓网下各分仓的原始销量（' + link('2gVfdJ', '替代后历史销量表') + '.订单数量 order_qty，按配件号精确匹配、按仓库编码过滤该仓网下全部仓库）分别计算近 3 / 6 / 12 个月月均销量，并汇总到该仓网。</li>'
    '<li>分仓过去一年加权MAD ＝ 0.5 × 过去3个月月均销量 ＋ 0.3 × 过去6个月月均销量 ＋ 0.2 × 过去12个月月均销量（保留 2 位小数），即本报表.过去1年加权月均销量。</li>'
    '<li>单日使用量 ＝ 加权MAD ÷ 30。</li>'
    '<li>预期库存月数 ＝ 本报表.全网预期库存数量 ÷ 加权MAD；可用月数 ＝ 本报表.全网可用库存数量 ÷ 加权MAD，保留 2 位小数；加权MAD ＝ 0 或空时四项均记 -1。</li>'
    '<li>预期库存天数 ＝ 预期库存月数 × 30；可用天数 ＝ 可用月数 × 30（按未取整月数计算，保留 2 位小数）；月数 ＝ -1 时天数记 -1。</li>'
    '</ol>'
    '<p>计算实例：以旧配件 LR071494、CJLR 仓网为例，过去3/6/12个月月均销量分别为 10.00、10.00、10.00，加权MAD ＝ 0.5×10.00 ＋ 0.3×10.00 ＋ 0.2×10.00 ＝ 10.00，单日使用量 ＝ 10.00 ÷ 30 ＝ 0.333333；全网可用库存 100、全网预期库存 110 → 可用月数 10.00 / 可用天数 300.00、预期库存月数 11.00 / 预期库存天数 330.00。</p>'
)
if not ins_after('doxcnfMAPH2Gd5bjxPQ01KVgt7d', SEC312, '3.3.1.2 插入', soft=True):
    # 若含 <ol> 报 1002，降级为 <p> 逐条
    SEC312_P = SEC312.replace('<ol>', '').replace('</ol>', '') \
        .replace('<li>', '<p>').replace('</li>', '</p>')
    ins_after('doxcnfMAPH2Gd5bjxPQ01KVgt7d', SEC312_P, '3.3.1.2 插入（p 降级）')

# 10) 3.4 表替换：插新 59 行表 -> 删旧表
OLD34 = 'doxcnAfsHuEXeamlCIMH0Ua20db'
NEW34 = open('_net_v10_table34.xml', encoding='utf-8').read()
ins_after(OLD34, '<p>TBL34PAD</p>' + NEW34, '3.4 插入 59 字段表')
xml = fetch('_net_v10_mid.xml')
import re
m = re.search(r'<p id="([^"]+)">TBL34PAD</p>', xml)
assert m, 'TBL34PAD not found'
dele(m.group(1), '3.4 删辅助段')
dele(OLD34, '3.4 删旧 59 行表')

# ============ 阶段 3：4.2 查询表重建 ============
xml = fetch('_net_v10_mid2.xml')
OLDQ = 'doxcnSy2hp8ccz7y2nxYLZOD9Mf'
i = xml.find('<table id="' + OLDQ + '"')
seg = xml[i:xml.find('</table>', i) + 8]
qrows = []
for tr in re.findall(r'<tr>(.*?)</tr>', seg, re.S)[1:]:
    tds = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
    qrows.append(['<br/>'.join(x.strip() for x in re.findall(r'<p[^>]*>(.*?)</p>', td, re.S) if x.strip()) for td in tds])
idxq = {r[0]: k for k, r in enumerate(qrows)}
assert '仓库' in idxq and '标签说明' in idxq
qrows[idxq['仓库']][1] = '下拉，单选，可清空'
qrows[idxq['仓库']][2] = '全部 / CJDC / GB09 / CN00（按当前仓网 tab 内仓库）'
qrows[idxq['标签说明']][2] = ('与库存标签联动；全部 / 被替代，替代超过1年 / 被替代，替代未超过1年 / 未被替代 / '
                          '需求下降 / 最小采购量限制 / 正常 / 报表扩展信息手工库存标签已维护值')
# 在「是否一次买断」后插入「替代是否超过一年」
newq = ['替代是否超过一年', '下拉，单选，可清空', '全部 / 是 / 否']
qrows.insert(idxq['是否一次买断'] + 1, newq)
qxml = '<table>' + '<tr>' + ''.join('<td><p><b>%s</b></p></td>' % E(h) for h in ['查询条件', '控件类型', '选项 / 说明']) + '</tr>'
for r in qrows:
    qxml += '<tr>' + ''.join('<td><p>%s</p></td>' % v for v in r) + '</tr>'
qxml += '</table>'
ins_after(OLDQ, '<p>Q34PAD</p>' + qxml, '4.2 插入新查询表')
xml = fetch('_net_v10_mid3.xml')
m = re.search(r'<p id="([^"]+)">Q34PAD</p>', xml)
assert m, 'Q34PAD not found'
dele(m.group(1), '4.2 删辅助段')
dele(OLDQ, '4.2 删旧查询表')

c = fetch('_net_v10_final.xml')
print('DONE')
