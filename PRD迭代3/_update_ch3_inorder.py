# -*- coding: utf-8 -*-
import subprocess, json, xml.etree.ElementTree as ET, html, datetime

BASE = r"D:/数策/捷豹路虎项目"
DOC = "Nne8dluccoGoQ7xpEEGcgbXgn3e"
LARK_CMD = r"C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/lark-cli.cmd"

def run_cli(args, timeout=240):
    p = subprocess.run([LARK_CMD] + args, shell=True, cwd=BASE, capture_output=True, text=True, encoding='utf-8', timeout=timeout)
    j = json.loads(p.stdout or '{}')
    if not j.get('ok'):
        raise RuntimeError(json.dumps(j, ensure_ascii=False)[:2000])
    return j

def fetch_doc():
    j = run_cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--scope', 'full', '--doc-format', 'xml'])
    return j['data']['document']['content'], j['data']['document'].get('revision_id')

def flat_blocks(xml_str):
    root = ET.fromstring('<root>' + xml_str + '</root>')
    out = []
    for ch in root:
        if ch.tag in ('ul', 'ol'):
            for li in ch:
                out.append({'tag': 'li', 'id': li.attrib['id'], 'text': ''.join(li.itertext()).strip()})
        else:
            out.append({'tag': ch.tag, 'id': ch.attrib.get('id', ''), 'text': ''.join(ch.itertext()).strip()})
    return out

xml0, rev0 = fetch_doc()
print("before rev:", rev0)
root = ET.fromstring('<root>' + xml0 + '</root>')
ch2_t2 = ch3_tbl = None
in_ch3 = False
ch3_h2_text = '三、1 月底收料计划'
for ch in root:
    t = ''.join(ch.itertext()).strip()
    if ch.tag == 'h2' and t.startswith('三、'):
        in_ch3 = True
        ch3_h2_text = t
    elif ch.tag == 'h2':
        in_ch3 = False
    if ch.tag == 'table' and not in_ch3 and ch2_t2 is None and 'P01' in t and '需求要点' in t:
        ch2_t2 = ch
    if ch.tag == 'table' and in_ch3:
        ch3_tbl = ch

points = {}
for tr in ch2_t2.findall('.//tbody/tr'):
    tds = [''.join(td.itertext()).strip() for td in tr.findall('td')]
    points[tds[0]] = tds[4]
meta = {}
for tr in ch3_tbl.findall('.//tbody/tr'):
    tds = [''.join(td.itertext()).strip() for td in tr.findall('td')]
    meta[tds[0]] = {'name': tds[1], 'owner': tds[4], 'sow': tds[5], 'note': tds[6]}

# Strict per-owner in-list-order (top-to-bottom): 刘杨 P01->P04->P06->P07; 刘时超 P02->P03->P05->P08
# durations (理解, 调研, SRS)
dur = {
    'P01': (1, 1, 2),  # 4
    'P02': (1, 1, 1),  # 3
    'P03': (2, 1, 1),  # 4
    'P04': (1, 1, 1),  # 3
    'P05': (2, 1, 2),  # 5
    'P06': (2, 1, 2),  # 5
    'P07': (1, 1, 1),  # 3
    'P08': (1, 1, 1),  # 3
}
wds = []
d = datetime.date(2027, 1, 4)
while d <= datetime.date(2027, 2, 28):
    if d.weekday() < 5:
        wds.append(d)
    d += datetime.timedelta(days=1)

def fmt(d1, d2=None):
    if d2 is None or d1 == d2:
        return f"{d1.month}/{d1.day}"
    return f"{d1.month}/{d1.day}–{d2.month}/{d2.day}"

def schedule_owner(tids):
    idx = 0
    res = {}
    for tid in tids:
        a, b, c = dur[tid]
        def take(i, n):
            days = []
            j = i
            while len(days) < n:
                day = wds[j]
                if days and day.weekday() < days[-1].weekday():
                    raise ValueError(f"phase crosses weekend for {tid}: {days} {day}")
                days.append(day)
                j += 1
            return days, j
        d1, i1 = take(idx, a)
        d2, i2 = take(i1, b)
        d3, i3 = take(i2, c)
        res[tid] = (d1, d2, d3)
        idx = i3
    return res

owners_plan = {}
owners_plan.update(schedule_owner(['P01', 'P04', 'P06', 'P07']))
owners_plan.update(schedule_owner(['P02', 'P03', 'P05', 'P08']))

# P09 both together from max next-available day
next_ly = max(owners_plan[k][2][-1] for k in ('P01','P04','P06','P07'))
next_lsc = max(owners_plan[k][2][-1] for k in ('P02','P03','P05','P08'))
start_i = wds.index(max(next_ly, next_lsc)) + 1
d1 = [wds[start_i]]; d2 = [wds[start_i+1]]; d3 = [wds[start_i+2], wds[start_i+3]]
owners_plan['P09'] = (d1, d2, d3)

# verify per-owner order & no overlap
for own, tids in (('刘杨', ['P01','P04','P06','P07']), ('刘时超', ['P02','P03','P05','P08'])):
    prev_end = None
    for tid in tids:
        dd = owners_plan[tid]
        st = dd[0][0]
        assert prev_end is None or st > prev_end, (own, tid, st, prev_end)
        prev_end = dd[2][-1]
        print(own, tid, [x.strftime('%m-%d') for x in dd[0]], [x.strftime('%m-%d') for x in dd[1]], [x.strftime('%m-%d') for x in dd[2]])

# XML
widths = [36, 108, 210, 138, 56, 64, 60, 206]
cols = ''.join(f'<col width="{w}"/>' for w in widths)
ths = ['编号', '需求/事项', '需求要点', '需求确认排期', '总天数', '负责人', '是否SoW要求', 'SoW对照说明']
thead = '<thead><tr>' + ''.join(f'<th background-color="light-gray" vertical-align="top"><p>{t}</p></th>' for t in ths) + '</tr></thead>'

rows_xml = ''
for tid in sorted(meta.keys()):
    m = meta[tid]
    d1, d2, d3 = owners_plan[tid]
    tot = len(d1) + len(d2) + len(d3)
    sched = [f"需求理解 {fmt(d1[0], d1[-1])}", f"需求调研 {fmt(d2[0], d2[-1])}", f"SRS {fmt(d3[0], d3[-1])}"]
    vals = [[tid], [m['name']], [points[tid]], sched, [f"{tot} 天"], [m['owner']], [m['sow']], [m['note']]]
    tds = ''.join('<td vertical-align="top">' + ''.join(f'<p>{html.escape(x)}</p>' for x in v) + '</td>' for v in vals)
    rows_xml += f'<tr>{tds}</tr>'

last_end = max(v[2][-1] for v in owners_plan.values())
starts = [owners_plan[tid][0][0] for tid in sorted(meta.keys())]
assert all(starts[i] <= starts[i+1] for i in range(len(starts)-1)), starts
print("row start dates monotonic OK:", [x.strftime('%m-%d') for x in starts])
new_xml = f'''<h2>{html.escape(ch3_h2_text)}</h2>
<ul><li><b>范围</b>（仅需求确认与 SRS 输出，不含开发/测试）：P01–P09 共 9 张报表，自 <b>2027-01-04（周一）</b>起按列表顺序推进，<b>2027-{last_end.month}-{last_end.day:02d} 前全部完成</b>（1/29 留作评审机动缓冲）。</li><li><b>排期口径</b>：每张报表按「需求理解 1–2 天 → 需求核对调研 1 天 → SRS 文档输出 1–2 天」计 <b>3–5 个工作日</b>，按复杂度分配（P05、P06 取 5 天；P01、P03、P09 取 4 天；P02、P04、P07、P08 取 3 天）。<b>刘杨按 P01→P04→P06→P07、刘时超按 P02→P03→P05→P08 依次串行</b>，两人并行推进，P09 驾驶舱由两人共同收尾；日期均为 2027 年工作日。</li></ul>
<table><colgroup>{cols}</colgroup>{thead}<tbody>{rows_xml}</tbody></table>
<ul><li><b>交付物与双语要求</b>：SoW 规定所有交付文档采用中英文（All deliverables shall be in both simplified Chinese and English），归档收料前需确认是否按双语提交。</li><li><b>评审人待确认</b>：源表未指定业务方评审签字人，执行前需与 JLRC Project Owner 对齐（P09 驾驶舱建议安排在最后，可复用前面报表已确认的指标口径）。</li></ul>
'''
open(BASE + r'/PRD迭代3/_rc_ch3_inorder.xml', 'w', encoding='utf-8').write(new_xml)

F0 = flat_blocks(xml0)
s0 = next(i for i, b in enumerate(F0) if b['tag'] == 'h2' and b['text'].startswith('三、'))
anchor_last = F0[-1]['id']
assert s0 < len(F0) - 1
run_cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after',
         '--block-id', anchor_last, '--doc-format', 'xml', '--content', '@./PRD迭代3/_rc_ch3_inorder.xml'], timeout=300)

xml1, rev1 = fetch_doc()
F1 = flat_blocks(xml1)
hits = [i for i, b in enumerate(F1) if b['tag'] == 'h2' and b['text'].startswith('三、')]
assert len(hits) == 2, hits
run_cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
         '--start-block-id', F1[hits[0]]['id'], '--end-block-id', F1[hits[1] - 1]['id']])

xml2, rev2 = fetch_doc()
open(BASE + r'/PRD迭代3/_receipt_plan_v5_ch3.xml', 'w', encoding='utf-8').write(xml2)
print("DONE. final rev:", rev2)
