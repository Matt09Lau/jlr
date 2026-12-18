# -*- coding: utf-8 -*-
"""迭代7 PRD：移除 ATB 的 MPQ（配图、说明、内嵌计算实例表），数值按 MOQ 取整口径重算。"""
import io, json, os, subprocess

DOC = 'KezDd4cgLo1N3BxmGaCc5qvnnXe'
SPREADSHEET = 'UJWWsS8NZhzudotX5GYc30R6n0c'
SHEET = 'uXoXld'
LK = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/lark-cli.cmd'
CWD = os.path.dirname(os.path.abspath(__file__))

def run(args):
    p = subprocess.run('"%s" %s' % (LK, args), shell=True, cwd=CWD,
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    try:
        j = json.loads(p.stdout)
    except Exception:
        j = {}
    return j, (p.stdout or '') + (p.stderr or '')

def fetch(tag, fmt='xml'):
    j, out = run('docs +fetch --detail with-ids --scope full --doc-format %s --doc %s' % (fmt, DOC))
    if not j.get('ok'):
        raise RuntimeError('fetch failed ' + out[:500])
    c = j['data']['document']['content']
    io.open(os.path.join(CWD, '_prd7_no_mpq_%s.%s' % (tag, fmt)), 'w', encoding='utf-8').write(c)
    return c

def upd(bid, content, name, expect):
    if expect not in before:
        raise SystemExit('期望原文未找到: ' + name + ' :: ' + expect)
    fn = '_prd7_no_mpq_%s.content.xml' % name
    io.open(os.path.join(CWD, fn), 'w', encoding='utf-8').write(content)
    j, out = run('docs +update --command block_replace --doc %s --block-id %s --content "@%s"' % (DOC, bid, fn))
    ok = j.get('ok')
    print(('OK  ' if ok else 'FAIL'), name, bid, '' if ok else out[:500])
    if not ok:
        raise SystemExit(1)

before = fetch('before')

# 1) 三张图：列表（行值已按 MOQ 重算）、计算详情（无 MPQ）、评审区红框详情（无 MPQ）
imgs = [
    ('doxcnF9FYjKA2YwneOBepdNI0M3',
     '<img path="@./mpqfree_atb_list_20261218.png" width="4400" caption="All Time Buy 计划页 · 停产时间与买断区间（停产 2020 → 2026～2029）"/>',
     'img_list', 'FqDgbM7fLoWkZaxg60UcY1BPnPf'),
    ('doxcnmTzxFZpGVysA1AUnGpPqNc',
     '<img path="@./mpqfree_atb_detail_20261218.png" width="2360" caption="All Time Buy 计划页 · 计算详情（停产 2020，区间内逐年推算）"/>',
     'img_detail', 'MVGHbySPyoMfEmxHXtGcOEw3nUY'),
    ('AZrzd0iTLoMClAxhvr7cSdLqnze',
     '<img path="@./mpqfree_atb_detail_box_20261218.png" width="2480"/>',
     'img_box', 'Prasb3K0QoFa89xo6a0czmimnqd'),
]
for bid, content, name, old in imgs:
    upd(bid, content, name, old)

# 2) 内嵌计算实例表：删除 MPQ 两格，案例 A 按 MOQ 重算（N=1214，MOQ=200 → Q=1400，D=186）
writes = [
    {'sheet_id': SHEET, 'range': 'A1', 'cells': [[{'value': '案例A · JX9A5K019AB｜停产 2020｜买断 2026~2029（4 年）｜差额 +186 轮询 4 年'}]]},
    {'sheet_id': SHEET, 'range': 'E3:F3', 'cells': [[{'value': ''}, {'value': ''}]]},
    {'sheet_id': SHEET, 'range': 'D4', 'cells': [[{'value': 1400}]]},
    {'sheet_id': SHEET, 'range': 'F4', 'cells': [[{'value': 186}]]},
    {'sheet_id': SHEET, 'range': 'B8:E8', 'cells': [[{'value': v} for v in (47, 47, 46, 46, 186)]]},
    {'sheet_id': SHEET, 'range': 'B9:E9', 'cells': [[{'value': v} for v in (318, 464, 370, 248, 1400)]]},
    {'sheet_id': SHEET, 'range': 'E12:F12', 'cells': [[{'value': ''}, {'value': ''}]]},
]
io.open(os.path.join(CWD, '_prd7_no_mpq_writes.json'), 'w', encoding='utf-8').write(
    json.dumps(writes, ensure_ascii=False))
j, out = run('sheets +cells-set --spreadsheet-token %s --sheet-id %s --writes "@_prd7_no_mpq_writes.json"' % (SPREADSHEET, SHEET))
print(('OK  ' if j.get('ok') else 'FAIL'), 'sheet writes', '' if j.get('ok') else out[:600])
if not j.get('ok'):
    raise SystemExit(1)

# 3) 回读终检
after_md = fetch('after', 'markdown')
after_xml = fetch('after_xml')
for bad in ['MPQ', 'FqDgbM7fLoWkZaxg60UcY1BPnPf', 'MVGHbySPyoMfEmxHXtGcOEw3nUY',
            'Prasb3K0QoFa89xo6a0czmimnqd', 'mpq25', '差额 +11']:
    if bad in after_md or bad in after_xml:
        print('WARN 残留:', bad)
for good in ['mpqfree_atb_list_20261218.png', 'mpqfree_atb_detail_20261218.png',
             'mpqfree_atb_detail_box_20261218.png', '计划数量1400', '取整差额186']:
    print('CHECK', good, good in (after_md + after_xml))
j, _ = run('sheets +csv-get --spreadsheet-token %s --sheet-id %s' % (SPREADSHEET, SHEET))
csv = j.get('data', {}).get('annotated_csv', '')
print('SHEET_MPQ_COUNT', csv.count('MPQ'))
print(csv[:1400])
print('PRD_NO_MPQ_DONE')
