# -*- coding: utf-8 -*-
import subprocess, json, xml.etree.ElementTree as ET, html

BASE = r"D:/数策/捷豹路虎项目"
DOC = "Nne8dluccoGoQ7xpEEGcgbXgn3e"
LARK = r"C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/lark-cli.cmd"

def run_cli(args, timeout=300):
    p = subprocess.run([LARK] + args, shell=True, cwd=BASE, capture_output=True, text=True, encoding='utf-8', timeout=timeout)
    j = json.loads(p.stdout or '{}')
    if not j.get('ok'):
        raise RuntimeError(json.dumps(j, ensure_ascii=False)[:2000])
    return j

def fetch():
    j = run_cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--scope', 'full', '--doc-format', 'xml'])
    return j['data']['document']['content'], j['data']['document'].get('revision_id')

xml0, rev0 = fetch()
print("before rev:", rev0)
root = ET.fromstring('<root>' + xml0 + '</root>')

# locate chapter 3 table
tbls = root.findall('table')
ch3_tbl = None
for t in tbls:
    txt = ''.join(t.itertext())
    if '需求确认排期' in txt and 'P01' in txt and 'P09' in txt:
        ch3_tbl = t
assert ch3_tbl is not None
old_tbl_id = ch3_tbl.attrib['id']

rows = ch3_tbl.findall('.//tbody/tr')
assert len(rows) == 9, len(rows)
orig = {}
for tr in rows:
    tds = tr.findall('td')
    vals = [''.join(td.itertext()).strip() for td in tds]
    assert len(vals) == 8, vals
    orig[vals[0]] = vals

# new 4-stage schedule: 理解 / 调研 / SRS / 客户确认 (date strings), total days
# P01-P08 original 3-stage lines preserved verbatim; only 客户确认 appended
plan = {
    'P01': (['需求理解 1/4', '需求调研 1/5', 'SRS 1/6–1/7', '客户确认 1/8、1/11'], 6),
    'P02': (['需求理解 1/4', '需求调研 1/5', 'SRS 1/6', '客户确认 1/7'], 4),
    'P03': (['需求理解 1/7–1/8', '需求调研 1/11', 'SRS 1/12', '客户确认 1/13–1/14'], 6),
    'P04': (['需求理解 1/8', '需求调研 1/11', 'SRS 1/12', '客户确认 1/13'], 4),
    'P05': (['需求理解 1/13–1/14', '需求调研 1/15', 'SRS 1/18–1/19', '客户确认 1/20–1/21'], 7),
    'P06': (['需求理解 1/13–1/14', '需求调研 1/15', 'SRS 1/18–1/19', '客户确认 1/20–1/21'], 7),
    'P07': (['需求理解 1/20', '需求调研 1/21', 'SRS 1/22', '客户确认 1/25'], 4),
    'P08': (['需求理解 1/20', '需求调研 1/21', 'SRS 1/22', '客户确认 1/25'], 4),
    'P09': (['需求理解 1/25–1/26', '需求调研 1/27', 'SRS 1/28', '客户确认 1/29'], 5),
}
# verify first 3 lines of P01-P08 match live verbatim
for tid in sorted(plan):
    if tid == 'P09':
        continue
    live3 = [x for x in orig[tid][3].split('\n') if x.strip()]
    # xml itertext concatenates paragraphs without separator; compare by <p> list instead
for tr, tid in zip(rows, [f'P{i:02d}' for i in range(1, 10)]):
    tds = tr.findall('td')
    assert ''.join(tds[0].itertext()).strip() == tid
    if tid != 'P09':
        live_ps = [''.join(p.itertext()).strip() for p in tds[3].findall('p') if ''.join(p.itertext()).strip()]
        assert live_ps == plan[tid][0][:3], (tid, live_ps, plan[tid][0][:3])

# build new table preserving columns 1,2,3,6,7,8 verbatim from live
col_widths = [36, 108, 210, 146, 56, 64, 60, 206]
cols = ''.join(f'<col width="{w}"/>' for w in col_widths)
header = [''.join(th.itertext()).strip() for th in ch3_tbl.findall('.//thead/tr/th')]
assert header[3] == '需求确认排期' and header[4] == '总天数'
thead = '<thead><tr>' + ''.join(f'<th background-color="light-gray" vertical-align="top"><p>{html.escape(h)}</p></th>' for h in header) + '</tr></thead>'

def td_cell(lines):
    return '<td vertical-align="top">' + ''.join(f'<p>{html.escape(x)}</p>' for x in lines) + '</td>'

rows_xml = ''
for tid in sorted(plan.keys()):
    o = orig[tid]
    lines, total = plan[tid]
    vals = [[o[0]], [o[1]], [o[2]], lines, [f"{total} 天"], [o[5]], [o[6]], [o[7]]]
    rows_xml += '<tr>' + ''.join(td_cell(v) for v in vals) + '</tr>'

new_tbl = f'<table><colgroup>{cols}</colgroup>{thead}<tbody>{rows_xml}</tbody></table>'
open(BASE + r'/PRD迭代3/_rc_ch3_srs_confirm.xml', 'w', encoding='utf-8').write(new_tbl)

# insert new table after old table, then delete old table
run_cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after',
         '--block-id', old_tbl_id, '--doc-format', 'xml', '--content', '@./PRD迭代3/_rc_ch3_srs_confirm.xml'])
xml1, rev1 = fetch()
r1 = ET.fromstring('<root>' + xml1 + '</root>')
tbl_ids = [t.attrib['id'] for t in r1.findall('table') if '需求确认排期' in ''.join(t.itertext()) and 'P01' in ''.join(t.itertext())]
print("tables after insert:", tbl_ids, "rev:", rev1)
assert len(tbl_ids) == 2
run_cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
         '--start-block-id', tbl_ids[0], '--end-block-id', tbl_ids[0]])
xml2, rev2 = fetch()
open(BASE + r'/PRD迭代3/_receipt_plan_v6_ch3.xml', 'w', encoding='utf-8').write(xml2)
print("DONE table rev:", rev2)
