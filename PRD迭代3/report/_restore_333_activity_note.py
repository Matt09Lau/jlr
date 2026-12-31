# -*- coding: utf-8 -*-
"""2026-12-20 3.3.3 库存预警：
- 精简模块首段（去掉重复记法说明与冗长活动描述）；
- 3.3.3.1 / 3.3.3.2 判断表恢复为 4 列（去掉「是否有活动」列），只保留条件与单一输出值；
- 活动逻辑移到表格下方「补充说明」。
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
    print('  update', cmd, kw.get('block_id', '')[:12], '->', ok)
    if not ok:
        print('  ERR', str(d)[:600])
    return ok


def link(label, sheet):
    return '<a href="%s?sheet=%s"><span text-color="rgb(100,37,208)">%s</span></a>' % (
        WIKI, sheet, html.escape(label))


def esc(s):
    return html.escape(str(s), quote=False)


GT = esc('>')
GE = esc('≥')
LE = esc('≤')
LT = esc('<')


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


def replace_table(marker, next_marker, headers, rows, widths, expect_num):
    c = fetch()
    seg = section(c, marker, next_marker)
    tm = re.search(r'<table id="([^"]+)"', seg)
    assert tm, 'table not found in ' + marker
    tid = tm.group(1)
    content = table(headers, rows, widths)
    print('  REPLACE table %s in %s' % (tid[:12], marker))
    assert update('block_replace', content, block_id=tid)
    c2 = fetch()
    seg2 = section(c2, marker, next_marker)
    tm2 = re.search(r'<table id="([^"]+)"[^>]*>.*?</table>', seg2, re.S)
    assert tm2, 'post-check: table missing ' + marker
    tb = tm2.group(0)
    txt = html.unescape(re.sub('<[^>]+>', '', tb))
    assert '是否有活动' not in tb, 'post-check: activity col still in ' + marker
    assert '—' not in tb and '/' not in txt, 'post-check: bad output in ' + marker
    assert tb.count('<tr>') == expect_num + 1, 'post-check row count'
    print('    OK rows=%d cols=%d table_id=%s' % (tb.count('<tr>') - 1,
          tb.count('<th'), tm2.group(1)[:12]))
    return tm2.group(1)


def insert_note_after_table(marker, next_marker, table_id, note_text):
    c = fetch()
    seg = section(c, marker, next_marker)
    assert '补充说明：处于活动期' not in html.unescape(re.sub('<[^>]+>', '', seg)), \
        'note already in ' + marker
    print('  INSERT note after table %s' % table_id[:12])
    assert update('block_insert_after', '<p>%s</p>' % note_text, block_id=table_id)


HEADERS = ['序号', '本报表.过去3个月均值', '库存数量判定（%s）', '输出值']
WIDTHS = (60, 170, 330, 130)


def rows_for(qty):
    return [
        ['1', GT + ' 2 或 ＝ 0', LT + ' 本报表.最低风控线', '低库存预警'],
        ['2', GT + ' 2 或 ＝ 0', GT + ' 本报表.最高风控线', '高库存预警'],
        ['3', GT + ' 2 或 ＝ 0',
         '本报表.最低风控线 ' + LE + ' 本报表.%s ' % qty + LE + ' 本报表.最高风控线', '预期库存正常'],
        ['4', GT + ' 0 且 ' + LE + ' 2', '任意', '低销量低库存'],
    ]


print('=== [1] 精简 3.3.3 模块首段 ===')
c = fetch()
intro_id = 'doxcn6wrNqUDSEP7abPb2fdrZUc'
m = re.search(r'<p id="%s"[^>]*>(.*?)</p>' % intro_id, c, re.S)
assert m, 'intro not found'
old_txt = html.unescape(re.sub('<[^>]+>', '', m.group(1)))
new_intro = (
    '<p>本模块输出预期库存预警、可用预警两个字段。库存数量分别取本报表.预期库存数量（见 3.4）与 '
    + link('预期库存表', '6JkGeU') + '.available_qty；风控线取 '
    + link('STO 建储结果', '0HWzeU') + '（有人工调整取调整后字段）；销量活跃度取 '
    + link('指标宽表', 'b5B2g9') + '.过去3个月均值。</p>'
)
if old_txt.startswith('本模块输出预期库存预警、可用预警两个字段。库存数量分别取'):
    print('  SKIP intro (already applied)')
else:
    print('  old len', len(old_txt))
    assert update('block_replace', new_intro, block_id=intro_id)

print('\n=== [2] 3.3.3.1 预期库存预警 ===')
tid1 = replace_table('3.3.3.1', '3.3.3.2', [h % '本报表.预期库存数量' if '%s' in h else h for h in HEADERS],
                     rows_for('预期库存数量'), WIDTHS, 4)
note1 = ('<b>补充说明</b>：处于活动期时，即使库存数量超过最高风控线也不判定高库存预警，'
         '输出「预期库存正常」，库存过量数量记 0（见 3.4）；低于最低风控线仍输出「低库存预警」。')
insert_note_after_table('3.3.3.1', '3.3.3.2', tid1, note1)

print('\n=== [3] 3.3.3.2 可用预警 ===')
tid2 = replace_table('3.3.3.2', '3.3.4', [h % '本报表.可用库存数量' if '%s' in h else h for h in HEADERS],
                     rows_for('可用库存数量'), WIDTHS, 4)
note2 = ('<b>补充说明</b>：处于活动期时，即使可用库存数量超过最高风控线也不判定高库存预警，'
         '输出「预期库存正常」；低于最低风控线仍输出「低库存预警」。')
insert_note_after_table('3.3.3.2', '3.3.4', tid2, note2)

print('\n=== [4] 终检 ===')
c = fetch()
seg = section(c, '3.3.3', '3.3.4')
print('  补充说明 count:', seg.count('补充说明'))
for tr in []:
    pass
print('  是否有活动 in tables:', seg.count('是否有活动'))
txt = html.unescape(re.sub('<[^>]+>', '', seg))
print('  活动备货:', txt.count('活动备货'), ' 活动期:', txt.count('活动期'))
print('  markers:', re.findall(r'seq-marker="([0-9.]+)"', c)[-12:])
print('\n--- 3.3.3 最终文本 ---')
print(txt[:2200])
