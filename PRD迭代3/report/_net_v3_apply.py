# -*- coding: utf-8 -*-
"""V3 定点改稿：全中文字段、预期库存表/PO建储结果、36个月过剩、手工标签与入库单价、双预测源10年窗口。"""
import json, re, subprocess, sys
sys.path.insert(0, r'D:/数策/捷豹路虎项目/PRD迭代3/report')
from _net_v3_content import (CALC_FORMULA_OL, INTRO_33, INTRO_332, INTRO_36,
                             ext_fields_section, link, output_table_xml)

NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Se5pdO3HNomE5Axg54TciU3un6f'


def cli(args, stdin=None):
    r = subprocess.run([NODE, RUNJS] + [str(a) for a in args], input=stdin, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:300]}


def check(d, tag):
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print(('OK   ' if ok else 'FAIL ') + tag + ' | ' + str(d.get('error') or str(d)[:180]))
    assert ok, (tag, d)


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--scope', 'full', '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), d
    return d['data']['document']['content']


def rep(bid, content, tag):
    check(cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace', '--doc-format', 'xml',
               '--content', content, '--block-id', bid, '--as', 'user']), tag)


def ins_after(bid, content, tag):
    check(cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after', '--doc-format', 'xml',
               '--content', content, '--block-id', bid, '--as', 'user']), tag)


def delete(bid, tag):
    check(cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
               '--block-id', bid, '--as', 'user']), tag)


def delete_range(b1, b2, tag):
    check(cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
               '--start-block-id', b1, '--end-block-id', b2, '--as', 'user']), tag)


def li(text):
    return '<li>' + text + '</li>'


# 1) 报表基础信息中交叉引用
rep('doxcniwFrodLrPlwkT3SsAqOaTg', '<p>见 3.5 计算输出</p>', 'base info 3.5 ref')

# 2) 3.1 计算输入：预期库存表 / PO建储结果 / 采购订单
rep('doxcnZOb1plQuwqL3TfliwMUC7c', li(link('预期库存表')), '3.1 预期库存表')
rep('doxcnEklJKrsHoD2XfQEr31gj3e', li(link('PO建储结果')), '3.1 PO建储结果')
rep('doxcnuIAzjtWdWOh7QTvNXiKOFc', li(link('采购订单')), '3.1 采购订单')

# 3) 3.2 全部中文化 + 新增 3.2.1 报表扩展信息新增字段
rep('doxcnV42cC0DIbn1hdsbRirwFuc',
    '<p>配件全集取 ' + link('预期库存表') + '.配件号 去重后的全部配件；同一配件按仓网（CJDC / GB09 / CN00）分别汇总为 1 行，不再按仓网内单个仓库拆分。</p>',
    '3.2 配件全集')
rep('doxcnd29vg1FXxitw0X3eyPznOf',
    '<p>仓库范围为仓网维度，取值 CJDC、GB09、CN00 共 3 个；本报表所称「全网」均指对应仓网内的全部仓库，库存取该仓网下全部仓库库存之和。仓库编码以 ' + link('仓库主数据') + '.仓库编码 为准。</p>',
    '3.2 仓库范围')
rep('doxcnvuRjqrvAeIkpf2MKFYfLxe',
    '<p>销量统一按本仓网的全网销量计算：取 ' + link('替代后历史销量表') + ' 中配件级的全网销量；若仅有仓库级明细，则按配件号对本仓网内全部仓库求和。销量按配件实际销量统计，不汇总到最新替代件。</p>',
    '3.2 销量口径')
ins_after('doxcnZTkZiTiIPECbwvOgxDPSMc', ext_fields_section(), '3.2.1 报表扩展信息新增字段')

# 4) 3.3 库存深度：10 年窗口（当年＋未来 9 年）
rep('doxcn3zusiFM8Z0QpPKLA9pL3Dg', '<p>' + INTRO_33 + '</p>', '3.3 intro')
delete_range('doxcnMoUhK6MfIBhXFWggwLHJBb', 'doxcnBXmTBjDPFHLPx7s0lLxCYf', 'delete old 3.3.1 ol')
ins_after('doxcn3j7RM3YQ9BnmOZ8H4FYz6J', CALC_FORMULA_OL, '3.3.1 new ol')
rep('doxcnqqIXnvmEJWOYT0f5doKM8e', '<p>' + INTRO_332 + '</p>', '3.3.2 intro')

# 5) 3.4.1 过剩改用过去36个月需求（插新表 + 删旧表）
c = fetch()
m = re.search(r'<h3 id="([^"]+)"[^>]*seq-marker="3\.4\.1">呆滞与过剩判定</h3>', c)
assert m, '3.4.1 heading not found'
t1 = ('<table><colgroup><col width="150"/><col width="680"/><col width="130"/></colgroup><tbody><tr>'
      '<td><p><b>字段</b></p></td><td><p><b>判断条件</b></p></td><td><p><b>说明</b></p></td></tr>'
      '<tr><td><p>是否呆滞</p></td><td><p>本报表.过去36个月需求 ＝ 0 且 本报表.36个月内新件 ＝ 否 → 是；其余（过去36个月需求 ＞ 0，或 36个月内新件 ＝ 是）→ 否</p></td><td><p>呆滞判定</p></td></tr>'
      '<tr><td><p>呆滞数量</p></td><td><p>IF(本报表.是否呆滞 ＝ 是, 本报表.全网可用库存数量, 0)</p></td><td><p>呆滞库存数量</p></td></tr>'
      '<tr><td><p>是否过剩</p></td><td><p>本报表.过去36个月需求 ＞ 0 且 本报表.可用月数 ＞ 12 且 本报表.是否一次买断 ＝ 否 且 本报表.是否有活动 ＝ 否 → 是；其余情形 → 否</p></td><td><p>过剩判定</p></td></tr>'
      '<tr><td><p>过剩数量</p></td><td><p>IF(本报表.是否过剩 ＝ 是, MAX(本报表.全网可用库存数量 − 本报表.过去36个月需求, 0), 0)</p></td><td><p>过剩库存数量</p></td></tr>'
      '</tbody></table>')
ins_after(m.group(1), t1, 'insert 3.4.1 table')
delete('doxcnRFSWpwqEB3W3I1qRtZrD6f', 'delete old 3.4.1 table')

# 6) 3.4.2 手工标签优先 + 最小订购量 + note
c = fetch()
m = re.search(r'<h3 id="([^"]+)"[^>]*seq-marker="3\.4\.2">库存标签与标签说明</h3>', c)
assert m
manual = ('<p>' + link('报表扩展信息') + '.手工库存标签有值时，本报表.库存标签直接取该值（如「X540未量产」），'
          '标签说明记「手工维护」，不再执行下方系统判断；无值时按下方 7 行顺序命中。</p>')
ins_after(m.group(1), manual, '3.4.2 manual override')
rep('doxcnFrxajJZWMmyfEuOms0cpMg', '<p>本报表.最小订购量 ＞ 本报表.全网可用库存数量</p>', '3.4.2 MOQ->最小订购量')
rep('doxcni21JHxdNay35975rminJwb',
    '<p>系统判断按序号顺序命中后即停止；前12个月需求＝近第 13~24 个月全网销量合计，全网销量口径同 3.2 报表取值范围。</p>',
    '3.4.2 note')

# 7) 3.5 输出表重建（48 个全中文字段）
c = fetch()
m = re.search(r'<h2 id="([^"]+)"[^>]*seq-marker="3\.5">计算输出</h2>', c)
assert m, '3.5 heading not found'
ins_after(m.group(1), output_table_xml(), 'insert new 3.5 output table')
delete('doxcn8GHdK1kF9JT5uEPdeEpx2f', 'delete old 3.5 output table')

# 8) 3.6 计算实例引导语
rep('doxcnrkEVCqzPsemlBpVKbbjhyb', '<p>' + INTRO_36 + '</p>', '3.6 intro')

c = fetch()
open('_net_v3_after.xml', 'w', encoding='utf-8').write(c)
p = re.sub(r'><', '>\n<', c)
open('_net_v3_after_pretty.xml', 'w', encoding='utf-8').write(p)
print('=== SUMMARY ===')
print('rev')
for i, l in enumerate(p.split('\n'), 1):
    if re.search(r'<(h[1-4]|title|table|sheet)\b', l):
        print(i, re.sub(r'<[^>]+>', '', l).strip()[:90], '|', l.strip()[:90])
print('LINKS', c.count('?sheet='), '| 待确认', c.count('【待确认'))
for kw in ['管道库存表', 'STO 建储结果', 'open_po', 'carparc', 'Total Obs Value', '入库单价（Cost）', 'MOQ', 'BASE']:
    print('OLD', kw, c.count(kw))
