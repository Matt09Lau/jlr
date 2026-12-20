# -*- coding: utf-8 -*-
"""2026-12-20 修正判断逻辑表：
- 移出所有「取数/筛选项说明」行（输出值 = —），改为段落文字；
- 将「低库存预警 / 预期库存正常」这类一行多值拆成单行单值；
- 3.3.2.4 本就合规，保持不变。
"""
import json, subprocess, re, html

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Ipehd5LAUo6s6Rx8q0wceDIDn2c'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
WIKI = 'https://rv5ng7gbiu.feishu.cn/wiki/KhRtweL2viSQu3kvHzRcdnL8n1b'


def cli(a, stdin=None):
    r = subprocess.run([NODE, RUNJS] + a, input=stdin, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:500], 'err': r.stderr[:300]}


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), str(d)[:500]
    return d['data']['document']['content']


def update(cmd, content=None, **kw):
    a = ['docs', '+update', '--doc', DOC, '--command', cmd, '--doc-format', 'xml', '--as', 'user']
    if content is not None:
        a += ['--content', content]
    for k, v in kw.items():
        a += ['--' + k.replace('_', '-'), str(v)]
    d = cli(a)
    ok = d.get('ok') and d.get('data', {}).get('result') in ('success', 'partial_success')
    print('  update', kw.get('block_id'), '->', ok)
    if not ok:
        print('  ERR', str(d)[:600])
    return ok


def link(label, sheet):
    return '<a href="%s?sheet=%s"><span text-color="rgb(100,37,208)">%s</span></a>' % (
        WIKI, sheet, html.escape(label))


def esc(s):
    return html.escape(str(s), quote=False)


def table(headers, rows, widths=(60, 660, 180)):
    out = ['<table><colgroup>']
    for w in widths:
        out.append('<col width="%d"/>' % w)
    out.append('</colgroup><thead><tr>')
    for h in headers:
        out.append('<th vertical-align="top"><p><b>%s</b></p></th>' % esc(h))
    out.append('</tr></thead><tbody>')
    for r in rows:
        out.append('<tr>')
        for cc in r:
            out.append('<td vertical-align="top"><p>%s</p></td>' % cc)
        out.append('</tr>')
    out.append('</tbody></table>')
    return ''.join(out)


def section(c, marker, next_marker):
    i = c.find('seq-marker="%s"' % marker)
    assert i >= 0, 'marker not found: ' + marker
    j = c.find('seq-marker="%s"' % next_marker)
    assert j > i, 'next marker not found: ' + next_marker
    return c[i:j]


def replace_para(pid, new_content, expect_old=None):
    c = fetch()
    m = re.search(r'<p id="%s"[^>]*>(.*?)</p>' % re.escape(pid), c, re.S)
    assert m, 'para not found ' + pid
    old = html.unescape(re.sub('<[^>]+>', '', m.group(1)))
    if expect_old and expect_old not in old:
        print('  SKIP para %s (already applied)' % pid[:10])
        return
    print('  REPLACE para %s' % pid[:10])
    assert update('block_replace', new_content, block_id=pid)


def replace_table(marker, next_marker, headers, rows, expect_num=None):
    c = fetch()
    seg = section(c, marker, next_marker)
    tm = re.search(r'<table id="([^"]+)"', seg)
    assert tm, 'table not found in ' + marker
    tid = tm.group(1)
    content = table(headers, rows)
    print('  REPLACE table %s in %s (%d rows)' % (tid[:10], marker, len(rows)))
    assert update('block_replace', content, block_id=tid)
    c2 = fetch()
    seg2 = section(c2, marker, next_marker)
    tm2 = re.search(r'<table[^>]*>.*?</table>', seg2, re.S)
    assert tm2, 'post-check: table missing ' + marker
    tb = tm2.group(0)
    assert '—' not in tb, 'post-check: dash output left in ' + marker
    assert '/' not in html.unescape(re.sub('<[^>]+>', '', tb)), 'post-check: multi-value left in ' + marker
    if expect_num:
        assert tb.count('<tr>') == expect_num + 1, 'post-check row count ' + marker
    print('    post-check OK: rows=%d' % (tb.count('<tr>') - 1))


# ---------------- 3.3.2 ----------------
print('=== 3.3.2 ===')
# 公共口径段落：把「取过去 N 个月需求」的计算逻辑放在表格外
replace_para(
    'doxcnB6wChKxyqOOGwVDgbAdyob',
    '<p>本模块输出「是否呆滞」「是否部分呆滞」「库存标签」「标签说明」四个字段。'
    '其中「过去 N 个月需求」按最新替代件号汇总 ' + link('替代后历史销量表', '2gVfdJ') +
    ' 近 N 个月 final_order_qty；「过去 N 个月无需求」指该合计为 0；库存深度用「预期库存可用月数」（见 3.3.1.2）表示。</p>',
    expect_old='库存深度用',
)

replace_table('3.3.2.1', '3.3.2.2', ['序号', '判断逻辑', '输出值'], [
    ['1', '过去36个月需求 ＝ 0', '是'],
    ['2', '过去36个月需求 ' + esc('>') + ' 0', '否'],
], expect_num=2)

replace_table('3.3.2.2', '3.3.2.3', ['序号', '判断逻辑', '输出值'], [
    ['1', '过去12个月需求 ＝ 0 且 过去36个月需求 ' + esc('>') + ' 0', '是'],
    ['2', '其余', '否'],
], expect_num=2)

# 库存标签：把「取上两字段结果」移到表格外的引言段落
replace_para(
    'doxcnHq8XsDt54U01QKvKDW88le',
    '<p>基于 3.3.2.1 是否呆滞、3.3.2.2 是否部分呆滞的结果判断，判断逻辑：</p>',
    expect_old='判断逻辑',
)

replace_table('3.3.2.3', '3.3.2.4', ['序号', '判断逻辑', '输出值'], [
    ['1', '是否呆滞 ＝ 是', '呆滞'],
    ['2', '是否呆滞 ＝ 否 且 是否部分呆滞 ＝ 是', '部分呆滞'],
    ['3', '其余', '正常'],
], expect_num=3)

# 3.3.2.4 标签说明无「—」、单行单值，保持不变

# ---------------- 3.3.3 ----------------
print('=== 3.3.3 ===')
# 公共口径段落：把两处「取数」逻辑放到表格外
replace_para(
    'doxcndEFLrrqFzKnNp61S6sRFRc',
    '<p>本模块输出预期库存预警、可用预警两个字段。预期库存预警的库存数量取 3.4 计算输出的预期库存数量，'
    '可用预警的库存数量取 ' + link('管道库存表', '6JkGeU') + '.available_qty；'
    '风控线取 ' + link('STO 建储结果', '0HWzeU') + '.最低风控线、最高风控线（有人工调整取调整后字段）；'
    '销量活跃度取 ' + link('指标宽表', 'b5B2g9') + '.过去3个月均值。'
    '活动期间的库存属于活动备货，不判定库存过量：即使库存数量超过最高风控线也不输出高库存预警'
    '（库存过量数量记 0，见 3.4）；低库存预警与其他规则照常判断。</p>',
    expect_old='本模块输出预期库存预警',
)

# 筛选项说明移到输出字段段落（表格外）
replace_para(
    'doxcnHs6h532u8BY3NjpDHVQwFh',
    '<p>输出字段：预期库存预警（高库存预警 / 低库存预警 / 预期库存正常 / 低销量低库存）；'
    '筛选项「预期库存预警」按本字段取值过滤。</p>',
    expect_old='输出字段：预期库存预警',
)
replace_para(
    'doxcn4a9c1PdziiGc9Q0SrXthIc',
    '<p>输出字段：可用预警（高库存预警 / 低库存预警 / 预期库存正常 / 低销量低库存）；'
    '筛选项「可用预警」按本字段取值过滤。</p>',
    expect_old='输出字段：可用预警',
)

GT = esc('>')
GE = esc('≥')
LE = esc('≤')
LT = esc('<')

# 3.3.3.1：活动期拆成两行，一行一个输出值；取数行与筛选项行移出
replace_table('3.3.3.1', '3.3.3.2', ['序号', '判断逻辑', '输出值'], [
    ['1', '过去3个月均值 ' + GT + ' 2 或 ＝ 0，且 是否有活动 ＝ 是，库存数量 ' + LT + ' 最低风控线', '低库存预警'],
    ['2', '过去3个月均值 ' + GT + ' 2 或 ＝ 0，且 是否有活动 ＝ 是，库存数量 ' + GE + ' 最低风控线（活动备货不判高库存预警）', '预期库存正常'],
    ['3', '过去3个月均值 ' + GT + ' 2 或 ＝ 0，且 是否有活动 ＝ 否，库存数量 ' + LT + ' 最低风控线', '低库存预警'],
    ['4', '同上（是否有活动 ＝ 否），库存数量 ' + GT + ' 最高风控线', '高库存预警'],
    ['5', '同上（是否有活动 ＝ 否），最低风控线 ' + LE + ' 库存数量 ' + LE + ' 最高风控线', '预期库存正常'],
    ['6', '0 ' + LT + ' 过去3个月均值 ' + LE + ' 2', '低销量低库存'],
], expect_num=6)

# 3.3.3.2 同理
replace_table('3.3.3.2', '3.3.4', ['序号', '判断逻辑', '输出值'], [
    ['1', '过去3个月均值 ' + GT + ' 2 或 ＝ 0，且 是否有活动 ＝ 是，可用库存数量 ' + LT + ' 最低风控线', '低库存预警'],
    ['2', '过去3个月均值 ' + GT + ' 2 或 ＝ 0，且 是否有活动 ＝ 是，可用库存数量 ' + GE + ' 最低风控线（活动备货不判高库存预警）', '预期库存正常'],
    ['3', '过去3个月均值 ' + GT + ' 2 或 ＝ 0，且 是否有活动 ＝ 否，可用库存数量 ' + LT + ' 最低风控线', '低库存预警'],
    ['4', '同上（是否有活动 ＝ 否），可用库存数量 ' + GT + ' 最高风控线', '高库存预警'],
    ['5', '同上（是否有活动 ＝ 否），最低风控线 ' + LE + ' 可用库存数量 ' + LE + ' 最高风控线', '预期库存正常'],
    ['6', '0 ' + LT + ' 过去3个月均值 ' + LE + ' 2', '低销量低库存'],
], expect_num=6)

print('\nDONE')
