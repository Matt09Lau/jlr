# -*- coding: utf-8 -*-
"""2026-12-20 追加优化（第2轮）：
1) 判定表统一记法：本报表.XXX 表示当前报表计算值/输出字段；表名.字段 为来源表字段；
   3.3.2.1~3.3.2.4 全部加「本报表.」前缀；
2) 3.3.3 两个预警判断表改为多列（序号 / 本报表.过去3个月均值 / 是否有活动 / 库存数量判定 / 输出值），
   去掉重复的「过去3个月均值 > 2 或 ＝ 0」「同上」等冗余表达；
3) 3.4 字段 33/34 补充天数小数的取整方案（ROUNDDOWN 整天），并同步 27~30 示例值为实例表新值；
4) 3.3.3 引导段「管道库存表」统一为「预期库存表」。
"""
import json, subprocess, re, html, sys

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
    print(' ', cmd, kw.get('block_id') or 'k', '->', ok)
    if not ok:
        print('   ERR', str(d)[:600])
    return ok


def link(label, sheet):
    return '<a href="%s?sheet=%s"><span text-color="rgb(100,37,208)">%s</span></a>' % (
        WIKI, sheet, html.escape(label))


def esc(s):
    return html.escape(str(s), quote=False)


def table(headers, rows, widths):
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


def replace_table(marker, next_marker, headers, rows, widths, first_header):
    c = fetch()
    seg = section(c, marker, next_marker)
    tm = re.search(r'<table id="([^"]+)"[^>]*>.*?</table>', seg, re.S)
    assert tm, 'table not found ' + marker
    content = table(headers, rows, widths)
    tb_txt = html.unescape(re.sub('<[^>]+>', '', tm.group(0)))
    ths = [html.unescape(re.sub('<[^>]+>', '', x)).strip() for x in re.findall(r'<th[^>]*>.*?</th>', tm.group(0), re.S)]
    if ths == headers and '本报表.' in tb_txt:
        print('  SKIP table %s (already applied)' % marker)
        return
    print('  REPLACE table %s in %s (%d cols x %d rows)' % (tm.group(1)[:10], marker, len(headers), len(rows)))
    assert update('block_replace', content, block_id=tm.group(1))
    c2 = fetch()
    seg2 = section(c2, marker, next_marker)
    tm2 = re.search(r'<table[^>]*>.*?</table>', seg2, re.S)
    assert tm2
    ths2 = [html.unescape(re.sub('<[^>]+>', '', x)).strip() for x in re.findall(r'<th[^>]*>.*?</th>', tm2.group(0), re.S)]
    assert ths2 == headers, (marker, ths2)
    txt2 = html.unescape(re.sub('<[^>]+>', '', tm2.group(0)))
    assert '—' not in txt2, 'post-check dash in ' + marker
    print('    post-check OK')


def replace_para_by_old(section_markers, old_frag, new_content, use_id=None, check_new=None):
    """在指定章节内按旧文本片段找 p 并替换；若旧片段不存在且新片段存在则跳过。"""
    a, b = section_markers
    c = fetch()
    seg = section(c, a, b)
    txt = html.unescape(re.sub('<[^>]+>', '', seg))
    if old_frag not in txt:
        if check_new and check_new in txt:
            print('  SKIP para (already applied): %s' % old_frag[:20])
            return
        if use_id is None:
            print('  SKIP para (old not found): %s' % old_frag[:20])
            return
    if use_id:
        pid = use_id
        # verify para exists
        assert re.search(r'<p id="%s"' % re.escape(pid), c), 'pid not found ' + pid
    else:
        ps = [m for m in re.finditer(r'<p id="([^"]+)"[^>]*>(.*?)</p>', seg, re.S)
              if old_frag in html.unescape(re.sub('<[^>]+>', '', m.group(2)))]
        assert ps, 'para not found: ' + old_frag[:30]
        pid = ps[0].group(1)
    print('  REPLACE para %s (%s)' % (pid[:10], old_frag[:16]))
    assert update('block_replace', new_content, block_id=pid)


def replace_cell_p(pid, new_text_p):
    """替换表格单元格内段落（按 p id 直接替换），支持 3.4 取值逻辑/示例值。"""
    c = fetch()
    assert re.search(r'<p id="%s"' % re.escape(pid), c), 'cell p not found ' + pid
    print('  REPLACE cell p %s' % pid[:10])
    assert update('block_replace', new_text_p, block_id=pid)


print('=== 1) 3.3.2 引言 + 4张表 ===')
replace_para_by_old(
    ('3.3.2', '3.3.3'), '库存深度用「预期库存可用月数」',
    '<p>本模块输出「是否呆滞」「是否部分呆滞」「库存标签」「标签说明」四个字段。'
    '其中「过去 N 个月需求」按最新替代件号汇总 ' + link('替代后历史销量表', '2gVfdJ') +
    ' 近 N 个月 final_order_qty；「过去 N 个月无需求」指该合计为 0；'
    '库存深度用「预期库存可用月数」（见 3.3.1.2）表示。'
    '记法说明：判断逻辑表中前缀「本报表.」为当前报表计算值或输出字段（口径见 3.4 字段表或对应 3.3 小节），'
    '前缀「表名.」为来源表原始字段。</p>',
    check_new='记法说明：判断逻辑表中前缀「本报表.」',
)

replace_table('3.3.2.1', '3.3.2.2', ['序号', '判断逻辑', '输出值'], [
    ['1', '本报表.过去36个月需求 ＝ 0', '是'],
    ['2', '本报表.过去36个月需求 ' + esc('>') + ' 0', '否'],
], (60, 660, 180), '序号')

replace_table('3.3.2.2', '3.3.2.3', ['序号', '判断逻辑', '输出值'], [
    ['1', '本报表.过去12个月需求 ＝ 0 且 本报表.过去36个月需求 ' + esc('>') + ' 0', '是'],
    ['2', '其余', '否'],
], (60, 660, 180), '序号')

replace_para_by_old(
    ('3.3.2.3', '3.3.2.4'), '基于 3.3.2.1 是否呆滞',
    '<p>基于 3.3.2.1 是否呆滞、3.3.2.2 是否部分呆滞的结果判断，判断逻辑：</p>',
    check_new='基于 3.3.2.1 是否呆滞、3.3.2.2 是否部分呆滞的结果判断',
)

replace_table('3.3.2.3', '3.3.2.4', ['序号', '判断逻辑', '输出值'], [
    ['1', '本报表.是否呆滞 ＝ 是', '呆滞'],
    ['2', '本报表.是否呆滞 ＝ 否 且 本报表.是否部分呆滞 ＝ 是', '部分呆滞'],
    ['3', '其余', '正常'],
], (60, 660, 180), '序号')

replace_table('3.3.2.4', '3.3.3', ['序号', '判断逻辑', '标签'], [
    ['1', '本报表.过去12个月需求 ＝ 0', '过去12个月无需求'],
    ['2', '本报表.过去36个月需求 ＝ 0', '过去36个月无需求'],
    ['3', '本报表.过去12个月需求 ' + esc('>') + ' 0 且 本报表.预期库存可用月数 ' + esc('>') + ' 36', '库存深度超过36个月'],
    ['4', '其余', '正常'],
], (60, 660, 180), '序号')

print('=== 2) 3.3.3 引言 + 2张表（多列去重） ===')
replace_para_by_old(
    ('3.3.3', '3.3.4'), '管道库存表.available_qty',
    '<p>本模块输出预期库存预警、可用预警两个字段。预期库存预警的库存数量取 3.4 计算输出的预期库存数量，'
    '可用预警的库存数量取 ' + link('预期库存表', '6JkGeU') + '.available_qty；'
    '风控线取 ' + link('STO 建储结果', '0HWzeU') + '.最低风控线、最高风控线（有人工调整取调整后字段）；'
    '销量活跃度取 ' + link('指标宽表', 'b5B2g9') + '.过去3个月均值。'
    '活动期间的库存属于活动备货，不判定库存过量：即使库存数量超过最高风控线也不输出高库存预警'
    '（库存过量数量记 0，见 3.4）；低库存预警与其他规则照常判断。'
    '记法说明：判断逻辑表中前缀「本报表.」为当前报表计算值或输出字段（口径见 3.4 字段表），'
    '前缀「表名.」为来源表原始字段。</p>',
    check_new='记法说明：判断逻辑表中前缀「本报表.」',
)

LT, GT, GE, LE = esc('<'), esc('>'), esc('≥'), esc('≤')

replace_table('3.3.3.1', '3.3.3.2',
    ['序号', '本报表.过去3个月均值', '是否有活动', '库存数量判定（本报表.预期库存数量）', '输出值'], [
    ['1', GT + ' 2 或 ＝ 0', '任意', LT + ' 本报表.最低风控线', '低库存预警'],
    ['2', GT + ' 2 或 ＝ 0', '是', GE + ' 本报表.最低风控线（活动备货不判高库存预警）', '预期库存正常'],
    ['3', GT + ' 2 或 ＝ 0', '否', GT + ' 本报表.最高风控线', '高库存预警'],
    ['4', GT + ' 2 或 ＝ 0', '否', '本报表.最低风控线 ' + LE + ' 本报表.预期库存数量 ' + LE + ' 本报表.最高风控线', '预期库存正常'],
    ['5', GT + ' 0 且 ' + LE + ' 2', '任意', '任意', '低销量低库存'],
], (60, 170, 95, 330, 130), '序号')

replace_table('3.3.3.2', '3.3.4',
    ['序号', '本报表.过去3个月均值', '是否有活动', '库存数量判定（本报表.可用库存数量）', '输出值'], [
    ['1', GT + ' 2 或 ＝ 0', '任意', LT + ' 本报表.最低风控线', '低库存预警'],
    ['2', GT + ' 2 或 ＝ 0', '是', GE + ' 本报表.最低风控线（活动备货不判高库存预警）', '预期库存正常'],
    ['3', GT + ' 2 或 ＝ 0', '否', GT + ' 本报表.最高风控线', '高库存预警'],
    ['4', GT + ' 2 或 ＝ 0', '否', '本报表.最低风控线 ' + LE + ' 本报表.可用库存数量 ' + LE + ' 本报表.最高风控线', '预期库存正常'],
    ['5', GT + ' 0 且 ' + LE + ' 2', '任意', '任意', '低销量低库存'],
], (60, 170, 95, 330, 130), '序号')

print('=== 3) 3.4 字段33/34 取值逻辑 + 27~30 示例值 ===')
replace_para_by_old(
    ('3.4', '3.5'), '数据日期 ＋ 预期库存天数',
    '<p>数据日期 ＋ ROUNDDOWN(预期库存天数, 0)：预期库存天数保留 2 位小数，小数部分舍去、'
    '向下取整为整天（例：2026/12/04 ＋ 244.29 天 → 2027/08/05）</p>',
    use_id='doxcnxTM7K45VEski65lwgGrRfh', check_new='ROUNDDOWN(预期库存天数, 0)',
)
replace_para_by_old(
    ('3.4', '3.5'), '数据日期 ＋ 可用天数',
    '<p>数据日期 ＋ ROUNDDOWN(可用天数, 0)：可用天数保留 2 位小数，小数部分舍去、'
    '向下取整为整天（例：2026/12/04 ＋ 162.86 天 → 2027/05/15）</p>',
    use_id='doxcngWNVHnxZR5cqg1yx68BEXe', check_new='ROUNDDOWN(可用天数, 0)',
)
for pid, val in [
    ('doxcn28fozHENGlfiHNsIscuaFf', '1.81'),
    ('doxcntxfPYFBEIt60j2bIkgDhsg', '54.25'),
    ('doxcnvcybmpzu0KkhKwomQPLQBf', '0.89'),
    ('doxcnmaq2Yrev5Zx9g2QzYYmLxy', '26.62'),
]:
    replace_cell_p(pid, '<p>' + val + '</p>')

print('\nDONE')
