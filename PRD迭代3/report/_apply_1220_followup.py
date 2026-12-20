# -*- coding: utf-8 -*-
"""2026-12-20 追加需求：
1) 3.3.2 库存深度改用「预期库存可用月数」(3.3.1.2)；
2) 3.3.2.4 标签说明改为表格并列出全部标签枚举；3.3.2.1~3.3.3.2 判断逻辑统一表格化；
3) 3.4 字段32 预计最快到货日期：不区分采购组织，统一取 open PO；
4) 3.3.3 库存预警：活动期间不判定库存过量（不输出高库存预警），同步实例表公式。
"""
import json, subprocess, sys, re, html

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Ipehd5LAUo6s6Rx8q0wceDIDn2c'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
TOKEN = 'AQxos6Hd9hQhYvtJfuscuorSnyc'; SHEET = 'XSOyHe'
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
    print(' ', cmd, kw.get('block_id') or (kw.get('start_block_id', '') + '..' + kw.get('end_block_id', '')), '->', ok)
    if not ok:
        print('   ERR', str(d)[:600])
    return ok


def link(label, sheet):
    return '<a href="%s?sheet=%s"><span text-color="rgb(100,37,208)">%s</span></a>' % (WIKI, sheet, html.escape(label))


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


def replace_ol_by_table(marker, next_marker, headers, rows, widths, expect=None):
    """把该小节「判断逻辑」下的 ol 列表整段替换为表格。"""
    c = fetch()
    seg = section(c, marker, next_marker)
    ol = re.search(r'<ol>.*?</ol>', seg, re.S)
    if not ol and '<table' in seg:
        print('  [%s] SKIP ol->table (already applied)' % marker)
        return
    assert ol, 'ol not found in ' + marker
    oltext = ol.group(0)
    if expect:
        assert expect in oltext, 'expect text missing in ' + marker
    lids = re.findall(r'<li id="([^"]+)"[^>]*seq-marker=', oltext)
    assert len(lids) >= 2, (marker, lids)
    print('  [%s] replace ol li range %s..%s (%d items)' % (marker, lids[0][:8], lids[-1][:8], len(lids)))
    ok = update('block_replace', table(headers, rows, widths),
                start_block_id=lids[0], end_block_id=lids[-1])
    assert ok, 'replace failed ' + marker
    c2 = fetch()
    seg2 = section(c2, marker, next_marker)
    assert '<table' in seg2 and '<ol>' not in seg2, 'post-check failed ' + marker
    print('    post-check OK, tr=%d' % (seg2.count('<tr>') - 1))


def replace_para(marker, next_marker, old_frag, new_content, occurrence=0, new_frag=None):
    c = fetch()
    seg = section(c, marker, next_marker)
    ps = [m for m in re.finditer(r'<p id="([^"]+)"[^>]*>(.*?)</p>', seg, re.S)
          if old_frag in html.unescape(re.sub('<[^>]+>', '', m.group(2)))]
    check = new_frag or old_frag
    c2 = fetch()
    seg2 = section(c2, marker, next_marker)
    txt2 = html.unescape(re.sub('<[^>]+>', '', seg2))
    if check in txt2 and (new_frag or check != old_frag):
        print('  [%s] SKIP para (already applied): %s' % (marker, check[:24]))
        return
    assert len(ps) > occurrence, (marker, old_frag, len(ps))
    pid = ps[occurrence].group(1)
    print('  [%s] replace para %s (old=%s)' % (marker, pid[:10], old_frag[:24]))
    assert update('block_replace', new_content, block_id=pid)
    c2 = fetch()
    seg2 = section(c2, marker, next_marker)
    txt = html.unescape(re.sub('<[^>]+>', '', seg2))
    assert check in txt, 'post-check failed ' + check[:30]


print('=== [A] 3.3.2 库存深度口径 ===')
replace_para('3.3.2', '3.3.2.1', '库存深度用「预期库存月数」',
             '<p>本模块输出「是否呆滞」「是否部分呆滞」「库存标签」「标签说明」四个字段。'
             '其中「过去 N 个月无需求」指配件在 ' + link('替代后历史销量表', '2gVfdJ') +
             ' 对应 N 个月时间窗内无销量记录（需求数量合计为 0）；库存深度用「预期库存可用月数」（见 3.3.1.2）表示。</p>',
             new_frag='库存深度用「预期库存可用月数」')

print('=== [B] 判断逻辑表格化 ===')
H3 = ['序号', '判断逻辑', '输出值']
W3 = [60, 660, 180]

# 3.3.2.1 呆滞判断
replace_ol_by_table('3.3.2.1', '3.3.2.2', H3, [
    ['1', esc('取 ') + link('替代后历史销量表', '2gVfdJ') + esc('.过去36个月需求（按最新替代件号汇总近 36 个月 final_order_qty）'), '—'],
    ['2', esc('过去36个月需求 ＝ 0'), esc('是')],
    ['3', esc('过去36个月需求 > 0'), esc('否')],
], W3, expect='过去36个月需求')

# 3.3.2.2 部分呆滞判断
replace_ol_by_table('3.3.2.2', '3.3.2.3', H3, [
    ['1', esc('取 ') + link('替代后历史销量表', '2gVfdJ') + esc('.过去12个月需求、过去36个月需求'), '—'],
    ['2', esc('过去12个月需求 ＝ 0 且 过去36个月需求 > 0'), esc('是')],
    ['3', esc('其余'), esc('否')],
], W3, expect='过去12个月需求')

# 3.3.2.3 库存标签
replace_ol_by_table('3.3.2.3', '3.3.2.4', H3, [
    ['1', esc('取 3.3.2.1 是否呆滞、3.3.2.2 是否部分呆滞'), '—'],
    ['2', esc('是否呆滞 ＝ 是'), esc('呆滞')],
    ['3', esc('是否呆滞 ＝ 否 且 是否部分呆滞 ＝ 是'), esc('部分呆滞')],
    ['4', esc('其余'), esc('正常')],
], W3, expect='是否呆滞 ＝ 是')

# 3.3.2.4 标签说明：列全枚举
replace_ol_by_table('3.3.2.4', '3.3.3', ['序号', '判断逻辑', '标签'], [
    ['1', esc('替代后历史销量表.过去12个月需求 ＝ 0'), esc('过去12个月无需求')],
    ['2', esc('替代后历史销量表.过去36个月需求 ＝ 0'), esc('过去36个月无需求')],
    ['3', esc('过去12个月需求 > 0 且 3.3.1.2 预期库存可用月数 > 36'), esc('库存深度超过36个月')],
    ['4', esc('其余'), esc('正常')],
], W3, expect='过去12个月无需求')

print('=== [C] 3.3.3 活动期不过量 ===')
replace_para('3.3.3', '3.3.3.1', '本模块输出预期库存预警',
             '<p>本模块输出预期库存预警、可用预警两个字段；风控线取 ' + link('STO 建储结果', '0HWzeU') +
             '（有人工调整取调整后字段），销量活跃度取 ' + link('指标宽表', 'b5B2g9') +
             '.过去3个月均值。活动期间的库存属于活动备货，不判定库存过量：即使库存数量超过最高风控线也不输出高库存预警（库存过量数量记 0，见 3.4）；低库存预警与其他规则照常判断。</p>',
             new_frag='活动期间的库存属于活动备货')

# 3.3.3.1 预期库存预警
replace_ol_by_table('3.3.3.1', '3.3.3.2', H3, [
    ['1', esc('取 ') + link('指标宽表', 'b5B2g9') + esc('.过去3个月均值；取 ') + link('STO 建储结果', '0HWzeU') + esc('.最低风控线、最高风控线（有人工调整取调整后字段）；预期库存数量取 3.4 计算输出'), '—'],
    ['2', esc('当 过去3个月均值 > 2 或 ＝ 0 且 是否有活动 ＝ 是 → 活动备货不判过量：不输出高库存预警；库存数量 < 最低风控线 → 低库存预警，其余 → 预期库存正常'), esc('低库存预警 / 预期库存正常')],
    ['3', esc('当 过去3个月均值 > 2 或 ＝ 0 且 是否有活动 ＝ 否：预期库存数量 < 最低风控线'), esc('低库存预警')],
    ['4', esc('同上：预期库存数量 > 最高风控线'), esc('高库存预警')],
    ['5', esc('同上：最低风控线 ≤ 预期库存数量 ≤ 最高风控线'), esc('预期库存正常')],
    ['6', esc('当 0 < 过去3个月均值 ≤ 2'), esc('低销量低库存')],
    ['7', esc('筛选项「预期库存预警」按本字段取值过滤'), '—'],
], W3, expect='最高风控线')

# 3.3.3.2 可用预警
replace_ol_by_table('3.3.3.2', '3.3.4', H3, [
    ['1', esc('取 ') + link('管道库存表', '6JkGeU') + esc('.available_qty 作为可用库存数量；取 ') + link('指标宽表', 'b5B2g9') + esc('.过去3个月均值；取 ') + link('STO 建储结果', '0HWzeU') + esc('.最低风控线、最高风控线（有人工调整取调整后字段）'), '—'],
    ['2', esc('当 过去3个月均值 > 2 或 ＝ 0 且 是否有活动 ＝ 是 → 活动备货不判过量：不输出高库存预警；可用库存数量 < 最低风控线 → 低库存预警，其余 → 预期库存正常'), esc('低库存预警 / 预期库存正常')],
    ['3', esc('当 过去3个月均值 > 2 或 ＝ 0 且 是否有活动 ＝ 否：可用库存数量 < 最低风控线'), esc('低库存预警')],
    ['4', esc('同上：可用库存数量 > 最高风控线'), esc('高库存预警')],
    ['5', esc('同上：最低风控线 ≤ 可用库存数量 ≤ 最高风控线'), esc('预期库存正常')],
    ['6', esc('当 0 < 过去3个月均值 ≤ 2'), esc('低销量低库存')],
    ['7', esc('筛选项「可用预警」按本字段取值过滤'), '—'],
], W3, expect='available_qty')

# 3.3.3 计算实例补充说明
replace_para('3.3.3', '3.4', '计算实例',
             '<p><b>计算实例</b>（预期库存 100、可用库存 50，过去 3 个月均值 10，最低风控线 150、最高风控线 200）：'
             '均值 10 > 2 且无活动，进入风控线比较，预期库存 100 < 150 → 低库存预警；可用库存 50 < 150 → 低库存预警。'
             '若处于活动期，即使库存 250 > 最高风控线 200，也不输出高库存预警（预期库存正常），库存过量数量记 0。</p>',
             new_frag='若处于活动期')

print('=== [D] 3.4 字段32 统一 Open PO ===')
c = fetch()
seg = section(c, '3.4', '3.5')
m = re.search(r'<tr><td vertical-align="top"><p id="[^"]+">32</p></td>.*?</tr>', seg, re.S)
assert m and 'CJLR/JLRC' in m.group(0), 'field32 row not found'
lm = re.search(r'<p id="([^"]+)"[^>]*>CJLR/JLRC 取首次 Open PO 到货日期；JLR 取首次 STO 到货日期</p>', m.group(0))
assert lm, 'field32 logic p not found'
newlogic = '<p>取 ' + link('open PO', '7sXtZr') + '.delivery_date（交货日期）最早的值作为配件首次到货日期；不区分采购组织，统一按 open PO 取数</p>'
assert update('block_replace', newlogic, block_id=lm.group(1))
c2 = fetch()
seg2 = section(c2, '3.4', '3.5')
assert 'CJLR/JLRC' not in seg2 and 'STO 到货日期' not in seg2
print('  post-check OK')

print('=== [E] 实例表 XSOyHe 预警公式加活动判断 ===')
d = cli(['sheets', '+cells-get', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'A1:BM6', '--include', 'value,formula', '--max-chars', '0', '--as', 'user'])
assert d.get('ok'), str(d)[:400]
cells = d['data']['ranges'][0]['cells']
hdr = [x.get('value', '') for x in cells[1]]
for name in ['是否有活动', '预期库存预警', '可用预警']:
    assert name in hdr, name
ci_act = hdr.index('是否有活动'); ci_an = hdr.index('预期库存预警'); ci_ao = hdr.index('可用预警')
def cname(i):
    s = ''
    while i >= 0:
        s = chr(65 + i % 26) + s; i = i // 26 - 1
    return s
C_ACT, C_AN, C_AO = cname(ci_act), cname(ci_an), cname(ci_ao)
print('  cols ACT=%s AN=%s AO=%s' % (C_ACT, C_AN, C_AO))
assert ci_ao == ci_an + 1, 'AN/AO not adjacent'
payload = []
for ri in range(2, 6):
    r = ri + 1
    old_an = cells[ri][ci_an].get('formula', '')
    old_ao = cells[ri][ci_ao].get('formula', '')
    assert 'O%d>V%d,"高库存预警"' % (r, r) in old_an, old_an
    assert 'L%d>V%d,"高库存预警"' % (r, r) in old_ao, old_ao
    new_an = old_an.replace('O%d>V%d,"高库存预警"' % (r, r),
                            'AND(O%d>V%d,%s%d="否"),"高库存预警"' % (r, r, C_ACT, r))
    new_ao = old_ao.replace('L%d>V%d,"高库存预警"' % (r, r),
                            'AND(L%d>V%d,%s%d="否"),"高库存预警"' % (r, r, C_ACT, r))
    assert new_an != old_an and new_ao != old_ao
    payload.append([{'formula': new_an}, {'formula': new_ao}])
rng = '%s3:%s6' % (C_AN, C_AO)
d2 = cli(['sheets', '+cells-set', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
          '--range', rng, '--cells', '-', '--as', 'user'], stdin=json.dumps(payload, ensure_ascii=False))
print('  cells-set', rng, '->', d2.get('ok')); assert d2.get('ok'), str(d2)[:400]
for sh, rg in [(SHEET, 'A1:BM6'), ('OZFxzG', 'A1:J28')]:
    v = cli(['sheets', '+formula-verify', '--spreadsheet-token', TOKEN, '--sheet-id', sh, '--range', rg, '--as', 'user'])
    print('  verify', sh, 'errors=', v.get('data', {}).get('total_errors'))
    assert v.get('ok') and v.get('data', {}).get('total_errors') == 0

print('=== [F] 终检 ===')
c3 = fetch()
open('_followup_after.xml', 'w', encoding='utf-8').write(c3)
txt = html.unescape(re.sub('<[^>]+>', '', c3))
for kw, want in [('库存深度用「预期库存月数」', 0), ('CJLR/JLRC', 0), ('STO 到货日期', 0),
                 ('活动备货不判过量', 2), ('预期库存可用月数', None), ('库存深度超过36个月', None)]:
    got = txt.count(kw)
    print('  KW', kw, '=', got, '(expect', want, ')')
    if want is not None:
        assert got == want, (kw, got, want)
markers = re.findall(r'seq-marker="([0-9]+(?:\.[0-9]+)*)"', c3)
print('  markers', markers[:6], '...', markers[-5:], 'total', len(markers))
print('DONE')
