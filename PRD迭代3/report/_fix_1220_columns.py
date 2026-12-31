# -*- coding: utf-8 -*-
"""修复误写入 H3:I6 的预警公式：恢复二级分类/仓库原值，并把公式写入正确的 AN3:AO6。"""
import json, subprocess

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
TOKEN = 'AQxos6Hd9hQhYvtJfuscuorSnyc'; SHEET = 'XSOyHe'


def cli(a, stdin=None):
    r = subprocess.run([NODE, RUNJS] + a, input=stdin, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:500], 'err': r.stderr[:300]}


def setcells(rng, data):
    d = cli(['sheets', '+cells-set', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
             '--range', rng, '--cells', '-', '--as', 'user'], stdin=json.dumps(data, ensure_ascii=False))
    print('  set', rng, '->', d.get('ok'), '' if d.get('ok') else str(d)[:300])
    assert d.get('ok')
    return d


# 1) 恢复 H3:I6 原值（二级分类 / 仓库）
restore = [
    [{'value': '摩擦片'}, {'value': 'CJV1'}],
    [{'value': '减振器'}, {'value': 'CJV2'}],
    [{'value': '内饰'},   {'value': 'CJV2'}],
    [{'value': '滤清器'}, {'value': 'CJV3'}],
]
setcells('H3:I6', restore)

# 2) 写正确公式到 AN3:AO6（活动列 AM）
payload = [
    [
        {'formula': '=IF(OR(Z3>2,Z3=0),IFS(O3<W3,"低库存预警",AND(O3>V3,AM3="否"),"高库存预警",1,"预期库存正常"),"低销量低库存")'},
        {'formula': '=IF(OR(Z3>2,Z3=0),IFS(L3<W3,"低库存预警",AND(L3>V3,AM3="否"),"高库存预警",1,"预期库存正常"),"低销量低库存")'},
    ],
    [
        {'formula': '=IF(OR(Z4>2,Z4=0),IFS(O4<W4,"低库存预警",AND(O4>V4,AM4="否"),"高库存预警",1,"预期库存正常"),"低销量低库存")'},
        {'formula': '=IF(OR(Z4>2,Z4=0),IFS(L4<W4,"低库存预警",AND(L4>V4,AM4="否"),"高库存预警",1,"预期库存正常"),"低销量低库存")'},
    ],
    [
        {'formula': '=IF(OR(Z5>2,Z5=0),IFS(O5<W5,"低库存预警",AND(O5>V5,AM5="否"),"高库存预警",1,"预期库存正常"),"低销量低库存")'},
        {'formula': '=IF(OR(Z5>2,Z5=0),IFS(L5<W5,"低库存预警",AND(L5>V5,AM5="否"),"高库存预警",1,"预期库存正常"),"低销量低库存")'},
    ],
    [
        {'formula': '=IF(OR(Z6>2,Z6=0),IFS(O6<W6,"低库存预警",AND(O6>V6,AM6="否"),"高库存预警",1,"预期库存正常"),"低销量低库存")'},
        {'formula': '=IF(OR(Z6>2,Z6=0),IFS(L6<W6,"低库存预警",AND(L6>V6,AM6="否"),"高库存预警",1,"预期库存正常"),"低销量低库存")'},
    ],
]
setcells('AN3:AO6', payload)

# 3) 恢复 H3:I6 单元格样式为黄底输入（若被写入公式改变）
styles = [{'range': '%s%d' % (col, r), 'background_color': '#FFF2CC', 'font_size': 10, 'vertical_alignment': 'middle'}
          for r in range(3, 7) for col in ('H', 'I')]
styles += [{'range': '%s%d' % (col, r), 'background_color': '#D9E2F3', 'font_size': 10, 'vertical_alignment': 'middle'}
           for r in range(3, 7) for col in ('AN', 'AO')]
d = cli(['sheets', '+styles-put', '--spreadsheet-token', TOKEN,
         '--styles', json.dumps({'styles': [{'name': SHEET, 'cell_styles': styles}]}, ensure_ascii=False), '--as', 'user'])
print('  styles ->', d.get('ok'))

# 4) 校验
d = cli(['sheets', '+cells-get', '--spreadsheet-token', TOKEN, '--sheet-id', SHEET,
         '--range', 'A1:BM6', '--include', 'value,formula', '--max-chars', '0', '--as', 'user'])
cells = d['data']['ranges'][0]['cells']
hdr = [x.get('value', '') for x in cells[1]]
for name, want in [('二级分类', ['摩擦片', '减振器', '内饰', '滤清器']), ('仓库', ['CJV1', 'CJV2', 'CJV2', 'CJV3'])]:
    idx = hdr.index(name)
    got = [cells[r][idx].get('value') for r in range(2, 6)]
    print('  ', name, got, 'OK' if got == want else 'MISMATCH')
    assert got == want
ci_act = hdr.index('是否有活动'); ci_an = hdr.index('预期库存预警'); ci_ao = hdr.index('可用预警')
for r in range(2, 6):
    print('  row%d act=%s AN=%s f=%s' % (r + 1, cells[r][ci_act].get('value'),
          cells[r][ci_an].get('value'), str(cells[r][ci_an].get('formula'))[:130]))
    assert 'AM%d="否"' % (r + 1) in cells[r][ci_an].get('formula', '')
    assert 'AM%d="否"' % (r + 1) in cells[r][ci_ao].get('formula', '')
for sh, rg in [(SHEET, 'A1:BM6'), ('OZFxzG', 'A1:J28')]:
    v = cli(['sheets', '+formula-verify', '--spreadsheet-token', TOKEN, '--sheet-id', sh, '--range', rg, '--as', 'user'])
    print('  verify', sh, 'errors=', v.get('data', {}).get('total_errors'))
    assert v.get('ok') and v.get('data', {}).get('total_errors') == 0
print('DONE')
