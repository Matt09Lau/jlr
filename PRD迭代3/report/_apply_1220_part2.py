# -*- coding: utf-8 -*-
"""续跑：字段32 统一 Open PO + 实例表预警公式加活动判断 + 终检。"""
import json, subprocess, re, html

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
    print(' ', cmd, kw.get('block_id', ''), '->', ok)
    if not ok:
        print('   ERR', str(d)[:500])
    return ok


def link(label, sheet):
    return '<a href="%s?sheet=%s"><span text-color="rgb(100,37,208)">%s</span></a>' % (WIKI, sheet, html.escape(label))


def section(c, m, n):
    i = c.find('seq-marker="%s"' % m); j = c.find('seq-marker="%s"' % n)
    assert i >= 0 and j > i, (m, n)
    return c[i:j]


print('=== [D] 3.4 字段32 统一 Open PO ===')
c = fetch()
seg = section(c, '3.4', '3.5')
if 'CJLR/JLRC' in seg:
    m = re.search(r'<tr><td vertical-align="top"><p id="[^"]+">32</p></td>.*?</tr>', seg, re.S)
    assert m, 'field32 row not found'
    lm = re.search(r'<p id="([^"]+)"[^>]*>CJLR/JLRC 取首次 Open PO 到货日期；JLR 取首次 STO 到货日期</p>', m.group(0))
    assert lm, 'field32 logic p not found'
    newlogic = '<p>取 ' + link('open PO', '7sXtZr') + '.delivery_date（交货日期）最早的值作为配件首次到货日期；不区分采购组织，统一按 open PO 取数</p>'
    assert update('block_replace', newlogic, block_id=lm.group(1))
else:
    print('  already applied, skip')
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
ci_act = hdr.index('是否有活动'); ci_an = hdr.index('预期库存预警'); ci_ao = hdr.index('可用预警')
assert ci_ao == ci_an + 1
C_ACT = chr(65 + ci_act)
print('  cols ACT=%s AN=%s AO=%s' % (C_ACT, chr(65 + ci_an), chr(65 + ci_ao)))
payload = []
for ri in range(2, 6):
    r = ri + 1
    old_an = cells[ri][ci_an].get('formula', '')
    old_ao = cells[ri][ci_ao].get('formula', '')
    print('  row%d before AN=%s' % (r, old_an[:120]))
    if '%s%d="否"' % (C_ACT, r) in old_an and '%s%d="否"' % (C_ACT, r) in old_ao:
        print('  row%d already applied, skip' % r)
        new_an, new_ao = old_an, old_ao
    else:
        assert 'O%d>V%d,"高库存预警"' % (r, r) in old_an, old_an
        assert 'L%d>V%d,"高库存预警"' % (r, r) in old_ao, old_ao
        new_an = old_an.replace('O%d>V%d,"高库存预警"' % (r, r),
                                'AND(O%d>V%d,%s%d="否"),"高库存预警"' % (r, r, C_ACT, r))
        new_ao = old_ao.replace('L%d>V%d,"高库存预警"' % (r, r),
                                'AND(L%d>V%d,%s%d="否"),"高库存预警"' % (r, r, C_ACT, r))
    payload.append([{'formula': new_an}, {'formula': new_ao}])
rng = '%s3:%s6' % (chr(65 + ci_an), chr(65 + ci_ao))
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
                 ('活动备货不判过量', 2), ('预期库存可用月数', None), ('库存深度超过36个月', None),
                 ('若处于活动期', 1)]:
    got = txt.count(kw)
    print('  KW', kw, '=', got, '(expect', want, ')')
    if want is not None:
        assert got == want, (kw, got, want)
markers = re.findall(r'seq-marker="([0-9]+(?:\.[0-9]+)*)"', c3)
print('  markers', markers[:6], '...', markers[-5:], 'total', len(markers))
print('DONE')
