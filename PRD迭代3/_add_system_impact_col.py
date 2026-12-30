# -*- coding: utf-8 -*-
import subprocess, json, xml.etree.ElementTree as ET, html

BASE = r"D:/数策/捷豹路虎项目"
DOC = "Nne8dluccoGoQ7xpEEGcgbXgn3e"
LARK = r"C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/lark-cli.cmd"

IMPACT = {
    'P13': '是（审批不通过会卡死下游）',
    'P40': '是（自动任务/下单时点未定义）',
    'P44': '是（替代链无latest致全链路失效）',
}
NEW_COL = '是否影响系统运行'
WIDTHS = [38, 44, 68, 120, 175, 150, 58, 130, 165, 52]

def run_cli(args, timeout=300):
    p = subprocess.run([LARK] + args, shell=True, cwd=BASE, capture_output=True, text=True, encoding='utf-8', timeout=timeout)
    j = json.loads(p.stdout or '{}')
    if not j.get('ok'):
        raise RuntimeError(json.dumps(j, ensure_ascii=False)[:2000])
    return j

def fetch():
    j = run_cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--scope', 'full', '--doc-format', 'xml'])
    return j['data']['document']['content'], j['data']['document'].get('revision_id')

def cell_content(td):
    return [''.join(p.itertext()).strip() for p in td.findall('p')]

def build_table(tbl):
    hdr = cell_content(tbl.findall('.//thead/tr/th')[0]) if False else [''.join(c.itertext()).strip() for c in tbl.findall('.//thead/tr/th')]
    assert len(hdr) == 9 and hdr[6] == '是否SoW要求', hdr
    new_hdr = hdr[:7] + [NEW_COL] + hdr[7:]
    cols = ''.join(f'<col width="{w}"/>' for w in WIDTHS)
    thead = '<thead><tr>' + ''.join(f'<th background-color="light-gray" vertical-align="top"><p>{html.escape(h)}</p></th>' for h in new_hdr) + '</tr></thead>'
    rows_xml = ''
    for tr in tbl.findall('.//tbody/tr'):
        tds = tr.findall('td')
        vals = [cell_content(td) for td in tds]
        assert len(vals) == 9, vals
        pid = vals[0][0]
        new_vals = vals[:7] + [[IMPACT.get(pid, '否')]] + vals[7:]
        rows_xml += '<tr>' + ''.join('<td vertical-align="top">' + ''.join(f'<p>{html.escape(line)}</p>' for line in v if line) + '</td>' for v in new_vals) + '</tr>'
    return f'<table><colgroup>{cols}</colgroup>{thead}<tbody>{rows_xml}</tbody></table>'

def locate(xml, marker):
    root = ET.fromstring('<root>' + xml + '</root>')
    hits = [t for t in root.findall('table') if marker in ''.join(t.itertext()) and '是否SoW要求' in ''.join(t.itertext())]
    assert len(hits) == 1, (marker, len(hits))
    return hits[0]

for name, marker in [('2.2', 'P11'), ('2.3', 'P10')]:
    xml0, rev0 = fetch()
    root0 = ET.fromstring('<root>' + xml0 + '</root>')
    old_prefix = {'2.2': 'doxcn1wymMOHsCK6vu8YFguH74c', '2.3': 'doxcnrEzCXHpf7lIRIytfvMzyRe'}[name]
    already = [t for t in root0.findall('table') if marker in ''.join(t.itertext()) and NEW_COL in ''.join(t.itertext())]
    if already:
        print(name, 'new table already present at rev', rev0, '-> skipping insert')
        old_id = old_prefix
    else:
        t0 = locate(xml0, marker)
        old_id = t0.attrib['id']
        new_xml = build_table(t0)
        out = BASE + f'/PRD迭代3/_rc_{name}_impact.xml'
        open(out, 'w', encoding='utf-8').write(new_xml)
        run_cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after',
                 '--block-id', old_id, '--doc-format', 'xml', '--content', '@./PRD迭代3/_rc_' + name + '_impact.xml'])
    xml1, rev1 = fetch()
    root1 = ET.fromstring('<root>' + xml1 + '</root>')
    ids = [t.attrib['id'] for t in root1.findall('table')]
    assert old_id in ids and len(already) + (0 if already else 1) == 1
    assert any(NEW_COL in ''.join(t.itertext()) and marker in ''.join(t.itertext()) for t in root1.findall('table'))
    print(name, 'before rev', rev0, 'now rev', rev1, '-> deleting old', old_id)
    run_cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
             '--start-block-id', old_id, '--end-block-id', old_id])

xml2, rev2 = fetch()
open(BASE + r'/PRD迭代3/_receipt_plan_v7_final.xml', 'w', encoding='utf-8').write(xml2)
print('DONE final rev:', rev2)
