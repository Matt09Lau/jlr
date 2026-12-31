# -*- coding: utf-8 -*-
"""按用户手改 3.4 基线重建全网级 PRD 的 3.4 计算输出表"""
import json, subprocess, re, html, sys

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
DOC = 'Se5pdO3HNomE5Axg54TciU3un6f'
WD = r'D:/数策/捷豹路虎项目/PRD迭代3/report'

# (字段名, 取值逻辑, 示例值) —— 按用户整理后的字段顺序，删除线字段已移除，红字新增字段已编号
ROWS = [
    ('数据日期', '本次计算日期', '2026/12/04'),
    ('仓库', '仓网维度，取值 CJDC / GB09 / CN00；本行库存、销量等均取该仓网下全部仓库之和', 'CJDC'),
    ('采购组织', '配件主数据.采购组织', 'CJLR'),
    ('配件号', '管道库存表.material_code', 'LR062541'),
    ('通用件号', '@@CITE@@', 'W712632S300'),
    ('BASE', '配件主数据.base', '(W712632'),
    ('配件名称', '配件主数据.配件名称', '密封环'),
    ('最新替代件号', '替换关系（替代链）.最新替代件号', 'LR062541'),
    ('车型', '配件主数据.车型代码', 'L550'),
    ('停产时间', '配件主数据.eop_date', '—'),
    ('有效carparc', '车型保有量按配件适用车型年款统计有效保有量；有效保有量定义：最近进场日期在一年内的为有效', '1280'),
    ('过去3个月月均销量', '近 3 个月全网销量合计 ÷ 3（保留 2 位小数）；全网销量按本仓网内全部仓库求和，按配件实际销量统计，不汇总到最新替代件，无数据记 0', '10.00'),
    ('过去6个月月均销量', '近 6 个月全网销量合计 ÷ 6（保留 2 位小数）；全网销量口径同「过去3个月月均销量」', '9.00'),
    ('过去12个月月均销量', '近 12 个月全网销量合计 ÷ 12（保留 2 位小数）；全网销量口径同「过去3个月月均销量」', '8.00'),
    ('过去1年加权月均销量', '0.5 × 本报表.过去3个月月均销量 ＋ 0.3 × 本报表.过去6个月月均销量 ＋ 0.2 × 本报表.过去12个月月均销量（保留 2 位小数）', '9.30'),
    ('过去10年需求', '近 120 个月全网销量合计；全网销量口径同「过去3个月月均销量」', '1200'),
    ('未来10年总需求', '长周期预测结果.人工调整总预测量，无人工调整取 .总预测量，无数据记 0', '800'),
    ('过去12个月需求', '近 12 个月全网销量合计；全网销量口径同「过去3个月月均销量」', '120'),
    ('过去36个月需求', '近 36 个月全网销量合计；全网销量口径同「过去3个月月均销量」', '300'),
    ('全网open_po数量', 'Σ仓网内全部仓库 管道库存表.open_po_qty（本行「仓库」对应仓网下全部仓库之和）', '40'),
    ('全网可用库存数量', 'Σ仓网内全部仓库 管道库存表.available_qty', '200'),
    ('全网库间在途数量', 'Σ仓网内全部仓库 管道库存表.ship_qty', '50'),
    ('全网缺货数量', 'Σ仓网内全部仓库 管道库存表.bo_qty', '10'),
    ('全网预期库存数量', '本报表.全网open_po数量 ＋ 本报表.全网可用库存数量 ＋ 本报表.全网库间在途数量 − 本报表.全网缺货数量（等于 Σ仓网内全部仓库 管道库存表.pipeline_qty）', '280'),
    ('预期库存月数', '见 3.3 库存深度（预测扣减）：起扣库存＝本报表.全网预期库存数量，按本仓网未来 12 个月预测逐月扣减；12 个月预测合计＝0 记 -1；保留 2 位小数', '24.43'),
    ('预期库存天数', '见 3.3 库存深度（预测扣减）：起扣库存＝本报表.全网预期库存数量；12 个月预测合计＝0 记 -1；保留 2 位小数', '733.01'),
    ('可用月数', '见 3.3 库存深度（预测扣减）：起扣库存＝本报表.全网可用库存数量；12 个月预测合计＝0 记 -1；保留 2 位小数', '14.43'),
    ('可用天数', '见 3.3 库存深度（预测扣减）：起扣库存＝本报表.全网可用库存数量；12 个月预测合计＝0 记 -1；保留 2 位小数', '433.01'),
    ('预计最快到货日期', '本仓网内 open_po.delivery_date（交货日期）最早的值【待确认：仓网汇总口径】', '2026/12/20'),
    ('预计最快到货数量', '本仓网内 open_po.最早到货行的 still_to_be_delivered_qty', '40'),
    ('最新件目标库存', '按最新替代件取 PO 建储结果【待确认：来源表与仓网汇总口径】', '300'),
    ('最新件订购点', '按最新替代件取 PO 建储结果【待确认：来源表与仓网汇总口径】', '200'),
    ('最新件最高风控线', '按最新替代件取 PO 建储结果【待确认：来源表与仓网汇总口径】', '600'),
    ('最新件最低风控线', '按最新替代件取 PO 建储结果【待确认：来源表与仓网汇总口径】', '100'),
    ('是否有活动', '配件主数据.是否活动件', '否'),
    ('36个月内新件', '本报表.预计最快到货日期距计算日期 ＜ 36 个月 → 是，否则 → 否', '是'),
    ('是否一次买断', '配件主数据.is_all_time_buy（是否一次买断）＝ 是 → 是，否则 → 否', '否'),
    ('MOQ', '供应商物料表.min_order_qty', '50'),
    ('是否呆滞', '本报表.过去36个月需求 ＝ 0 且 本报表.36个月内新件 ＝ 否 → 是；其余（过去36个月需求 ＞ 0，或 36个月内新件 ＝ 是）→ 否', '否'),
    ('呆滞数量', 'IF(本报表.是否呆滞 ＝ 是, 本报表.全网可用库存数量, 0)', '0'),
    ('是否过剩', '本报表.过去12个月需求 ＞ 0 且 本报表.可用月数 ＞ 12 且 本报表.是否一次买断 ＝ 否 且 本报表.是否有活动 ＝ 否 → 是；其余情形 → 否', '是'),
    ('过剩数量', 'IF(本报表.是否过剩 ＝ 是, MAX(本报表.全网可用库存数量 − 本报表.过去12个月需求, 0), 0)', '80'),
    ('库存标签', '本报表.是否呆滞 ＝ 是 → 呆滞；本报表.是否呆滞 ＝ 否 且 本报表.是否过剩 ＝ 是 → 过剩；其余 → 正常', '过剩'),
    ('标签说明', '按以下顺序命中后即停止（被替代＝本报表.最新替代件号 非空 且 ≠ 本报表.配件号；前12个月需求＝近第 13~24 个月全网销量合计）：①本报表.库存标签＝呆滞 且 被替代 → 被替代,过去36个月无需求；②本报表.库存标签＝呆滞 且 未被替代 → 过去36个月无需求；③本报表.库存标签＝过剩 且 本报表.过去36个月需求 ＞ 0 且 被替代 → 被替代,过去36个月有需求；④本报表.库存标签＝过剩 且 本报表.过去12个月需求 ≤ 前12个月需求 × 50%（前12个月需求 ＞ 0）→ 需求下降；⑤本报表.库存标签＝过剩 且 MOQ ＞ 本报表.全网可用库存数量 → 最小采购量限制；⑥本报表.库存标签＝过剩 且 本报表.过去36个月需求 ＞ 0 且 未被替代 → 过去36个月有需求；⑦本报表.库存标签＝正常 → 正常', '过去36个月有需求'),
    ('预期库存预警', '本报表.全网预期库存数量 ＜ 本报表.最新件订购点 → 低库存预警；＞ 本报表.最新件目标库存 → 高库存预警；本报表.最新件最低风控线 ≤ 本报表.全网预期库存数量 ≤ 本报表.最新件最高风控线 → 预期库存正常', '预期库存正常'),
    ('可用预警', '本报表.全网可用库存数量 ＜ 本报表.最新件订购点 → 低库存预警；＞ 本报表.最新件目标库存 → 高库存预警；本报表.最新件最低风控线 ≤ 本报表.全网可用库存数量 ≤ 本报表.最新件最高风控线 → 预期库存正常', '预期库存正常'),
    ('入库单价（Cost）', '手工录入【待确认：维护入口】', '0.45'),
    ('Total Obs Value', '本报表.入库单价（Cost） × 本报表.呆滞数量【待确认】', '0.00'),
]

CITE = ('<span text-color="rgb(216,57,49)">参考：</span>'
        '<cite doc-id="ChFtwoo7ailydekGStKcNw3tnQf" file-type="wiki" title="迭代 6：P0优化需求" type="doc"></cite>'
        '<span text-color="rgb(216,57,49)">里的通用件</span>')


def esc(x):
    return html.escape(x, quote=True)


def build_table():
    out = ['<table>', '<colgroup>',
           '<col width="70"/>', '<col width="180"/>', '<col width="560"/>', '<col width="120"/>',
           '</colgroup>', '<tbody>', '<tr>']
    for h in ['序号', '字段名', '取值逻辑', '示例值']:
        out.append('<td><p><b>%s</b></p></td>' % h)
    out.append('</tr>')
    for i, (name, logic, sample) in enumerate(ROWS, 1):
        out.append('<tr>')
        out.append('<td><p>%d</p></td>' % i)
        out.append('<td><p>%s</p></td>' % esc(name))
        body = CITE if logic == '@@CITE@@' else esc(logic)
        out.append('<td><p>%s</p></td>' % body)
        out.append('<td><p>%s</p></td>' % esc(sample))
        out.append('</tr>')
    out.append('</tbody></table>')
    return ''.join(out)


def cli(a):
    r = subprocess.run([NODE, RUNJS] + a, capture_output=True,
                       text=True, encoding='utf-8', errors='replace', cwd=WD)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:300]}


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids',
             '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), d
    return d['data']['document']


if __name__ == '__main__':
    xml = build_table()
    open('_net_34_new.xml', 'w', encoding='utf-8').write(xml)
    print('BUILT fields=', len(ROWS), 'bytes=', len(xml))
    if len(sys.argv) > 1 and sys.argv[1] == 'build':
        sys.exit(0)
    doc = fetch()
    c = doc['content']
    m = re.search(r'<h2 id="([^"]+)"[^>]*seq-marker="3.4"', c)
    assert m, '3.4 heading not found'
    h34 = m.group(1)
    old = re.search(r'<table id="(doxcnuKPpvZGJ3QN5IE3CD61DHJ)">', c)
    assert old, 'old 3.4 table not found'
    old_id = old.group(1)
    print('H34', h34, 'OLD_TABLE', old_id)
    d = cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after',
             '--doc-format', 'xml', '--content', xml, '--block-id', h34, '--as', 'user'])
    print('INSERT', d.get('ok'), (d.get('data') or {}).get('result'), str(d)[:400] if not d.get('ok') else '')
    assert d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success'), d
    doc2 = fetch()
    c2 = doc2['content']
    i = c2.find('seq-marker="3.4"')
    j = c2.find('seq-marker="3.5"')
    sec = c2[i:j]
    tabs = re.findall(r'<table id="([^"]+)">', sec)
    print('TABLES_IN_34', tabs)
    assert len(tabs) == 2 and old_id in tabs, tabs
    new_id = [t for t in tabs if t != old_id][0]
    d = cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
             '--block-id', old_id, '--as', 'user'])
    print('DELETE_OLD', d.get('ok'), (d.get('data') or {}).get('result'), str(d)[:400] if not d.get('ok') else '')
    assert d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success'), d
    doc3 = fetch()
    i3 = doc3['content'].find('seq-marker="3.4"')
    j3 = doc3['content'].find('seq-marker="3.5"')
    print('FINAL_34', re.findall(r'<table id="([^"]+)">', doc3['content'][i3:j3]), 'REV', doc3.get('revision_id'))
