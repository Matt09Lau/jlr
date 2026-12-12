# -*- coding: utf-8 -*-
"""迭代7 PRD：All Time Buy 示例停产年份 2021/2027 -> 2020（买断 2026~2029，4 年）。"""
import io, json, os, re, subprocess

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

def fetch(tag):
    j, out = run('docs +fetch --detail with-ids --scope full --doc-format xml --doc %s' % DOC)
    if not j.get('ok'):
        raise RuntimeError('fetch failed ' + out[:500])
    c = j['data']['document']['content']
    io.open(os.path.join(CWD, '_prd7_2020_%s.xml' % tag), 'w', encoding='utf-8').write(c)
    return c

def upd(bid, content, name, expect):
    if expect not in before:
        raise SystemExit('期望原文未找到: ' + name + ' :: ' + expect)
    fn = '_prd7_2020_%s.content.xml' % name
    io.open(os.path.join(CWD, fn), 'w', encoding='utf-8').write(content)
    j, out = run('docs +update --command block_replace --doc %s --block-id %s --content "@%s"' % (DOC, bid, fn))
    ok = j.get('ok')
    print(('OK  ' if ok else 'FAIL'), name, bid, '' if ok else out[:500])
    if not ok:
        raise SystemExit(1)

before = fetch('before')

# 买断年份表：2021 示例改为 2020
upd('ZHL6dcZB8oCsdCxAQeKcpfarnXb', '<p>2020</p>', 'tbl_eop', '<p id="ZHL6dcZB8oCsdCxAQeKcpfarnXb">2021</p>')
upd('doxcn9er7oAgNfT54RWwkQFo4kb', '<p>2029</p>', 'tbl_end', '<p id="doxcn9er7oAgNfT54RWwkQFo4kb">2030</p>')
upd('MTH3dpRgqovdWbxr7zVc4kHMnTe', '<p>2026~2029</p>', 'tbl_int', '<p id="MTH3dpRgqovdWbxr7zVc4kHMnTe">2026~2030</p>')
upd('NixqdvPGRoV88gxBFPWcusTdn8d', '<p>4</p>', 'tbl_years', '<p id="NixqdvPGRoV88gxBFPWcusTdn8d">5</p>')

# 计算实例说明
upd('doxcnFbY0UtNbf3MZte2qS9EEMg',
    '<p>案例 A 停产 2020（买断 2026～2029，4 年）、案例 B 停产 2026（买断 2026～2035，10 年）。只列买断区间内年份，合计由公式计算。</p>',
    'case', '案例 A 停产 2021')

# 三张配图换成 2020 示例的新截图
imgs = [
    ('doxcnTuLkSdQ7FxX7Rzc8VEaYmW', 'eop9b_atb_gen_full_20261212.png', 1900,
     '一次性买断预测页 · 生成 All Time Buy 计划（停产 2020 → 买断 2026～2029）', 'eop9_atb_gen_full_20261212.png', 'gen'),
    ('doxcnICrI1KnTQWvRfF2iwfHkQe', 'eop9b_atb_list_20261212.png', 2200,
     'All Time Buy 计划页 · 停产时间与买断区间（停产 2020 → 2026～2029）', 'eop9_atb_list_20261212.png', 'list'),
    ('doxcnehgGH25OBjec6TzNIWeXod', 'eop9b_atb_detail_20261212.png', 1180,
     'All Time Buy 计划页 · 计算详情（停产 2020，区间内逐年推算）', 'eop9_atb_detail_20261212.png', 'detail'),
]
for bid, fname, width, caption, old, short in imgs:
    if old not in before:
        raise SystemExit('旧图未找到: ' + old)
    upd(bid, '<img path="@./%s" width="%d" caption="%s"/>' % (fname, width, caption), 'img_' + short, old)

# 计算实例内嵌表格：案例 A 改为停产 2020 的四年口径
writes = [
    {'sheet_id': SHEET, 'range': 'A1', 'cells': [[{'value': '案例A · JX9A5K019AB｜停产 2020｜买断 2026~2029（4 年）｜差额 +11 轮询 4 年'}]]},
    {'sheet_id': SHEET, 'range': 'B2', 'cells': [[{'value': 'JX9A5K019AB'}]]},
    {'sheet_id': SHEET, 'range': 'D2', 'cells': [[{'value': 2020}]]},
    {'sheet_id': SHEET, 'range': 'F2', 'cells': [[{'value': '2026~2029'}]]},
    {'sheet_id': SHEET, 'range': 'H2', 'cells': [[{'value': 4}]]},
    {'sheet_id': SHEET, 'range': 'B3', 'cells': [[{'value': 585}]]},
    {'sheet_id': SHEET, 'range': 'D3', 'cells': [[{'value': 200}]]},
    {'sheet_id': SHEET, 'range': 'F3', 'cells': [[{'value': 25}]]},
    {'sheet_id': SHEET, 'range': 'H3', 'cells': [[{'value': 1799}]]},
    {'sheet_id': SHEET, 'range': 'B4', 'cells': [[{'value': 1214}]]},
    {'sheet_id': SHEET, 'range': 'D4', 'cells': [[{'value': 1225}]]},
    {'sheet_id': SHEET, 'range': 'F4', 'cells': [[{'value': 11}]]},
    {'sheet_id': SHEET, 'range': 'B5:F5', 'cells': [[{'value': v} for v in (2026, 2027, 2028, 2029, '合计')]]},
    {'sheet_id': SHEET, 'range': 'B6:F6', 'cells': [[{'value': v} for v in (856, 417, 324, 202, 1799)]]},
    {'sheet_id': SHEET, 'range': 'B7:F7', 'cells': [[{'value': v} for v in (271, 417, 324, 202, 1214)]]},
    {'sheet_id': SHEET, 'range': 'B8:F8', 'cells': [[{'value': v} for v in (3, 3, 3, 2, 11)]]},
    {'sheet_id': SHEET, 'range': 'B9:F9', 'cells': [[{'value': v} for v in (274, 420, 327, 204, 1225)]]},
    {'sheet_id': SHEET, 'range': 'G5:G9', 'cells': [[{'value': ''}], [{'value': ''}], [{'value': ''}], [{'value': ''}], [{'value': ''}]]},
    {'sheet_id': SHEET, 'range': 'A10', 'cells': [[{'value': '案例B · LR089221｜停产 2026｜买断 2026~2035（10 年）｜差额 +148 轮询'}]]},
    {'sheet_id': SHEET, 'range': 'B11', 'cells': [[{'value': 'LR089221'}]]},
]
io.open(os.path.join(CWD, '_prd7_2020_writes.json'), 'w', encoding='utf-8').write(
    json.dumps(writes, ensure_ascii=False))
j, out = run('sheets +cells-set --spreadsheet-token %s --sheet-id %s --writes "@_prd7_2020_writes.json"' % (SPREADSHEET, SHEET))
print(('OK  ' if j.get('ok') else 'FAIL'), 'sheet writes', '' if j.get('ok') else out[:600])
if not j.get('ok'):
    raise SystemExit(1)

after = fetch('after')
for bad in ['停产 2021', '2026~2030', 'eop9_atb_gen_full_20261212.png',
            'eop9_atb_list_20261212.png', 'eop9_atb_detail_20261212.png']:
    if bad in after:
        print('WARN 残留:', bad)
print('PRD_2020_DONE')
