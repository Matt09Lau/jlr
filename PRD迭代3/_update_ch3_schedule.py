# -*- coding: utf-8 -*-
import subprocess, json, xml.etree.ElementTree as ET
import html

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

# Pull live data from ch2 (需求要点) and current ch3 (负责人/SoW/说明), preserve verbatim
xml0, rev0 = fetch_doc()
print("before rev:", rev0)
root = ET.fromstring('<root>' + xml0 + '</root>')
ch2_t2 = None
ch3_tbl = None
in_ch3 = False
for ch in root:
    t = ''.join(ch.itertext()).strip()
    if ch.tag == 'h2' and t.startswith('三、'):
        in_ch3 = True
    if ch.tag == 'h2' and t.startswith('二、'):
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

# schedule: (理解, 调研, SRS, 复杂度说明)
sched = {
    'P01': ('1/14', '1/15', '1/18–1/19'),
    'P02': ('1/11', '1/12', '1/13'),
    'P03': ('1/4–1/5', '1/6', '1/7–1/8'),
    'P04': ('1/4', '1/5', '1/6'),
    'P05': ('1/14', '1/15', '1/18–1/19'),  # placeholder, fixed below
    'P06': ('1/7–1/8', '1/11', '1/12–1/13'),
    'P07': ('1/20', '1/21', '1/22'),
    'P08': ('1/20', '1/21', '1/22'),
    'P09': ('1/25', '1/26', '1/27–1/28'),
}
# Recompute exact non-overlap per owner (working days) programmatically to be safe
import datetime
holiday_free = []
d = datetime.date(2027, 1, 4)
while d <= datetime.date(2027, 1, 29):
    if d.weekday() < 5:
        holiday_free.append(d)
    d += datetime.timedelta(days=1)

# owner calendars
tasks = [
    ('P04', '刘杨', 1, 1, 1),
    ('P06', '刘杨', 2, 1, 2),
    ('P01', '刘杨', 1, 1, 2),
    ('P07', '刘杨', 1, 1, 1),
    ('P03', '刘时超', 2, 1, 2),
    ('P02', '刘时超', 1, 1, 1),
    ('P05', '刘时超', 1, 1, 2),
    ('P08', '刘时超', 1, 1, 1),
]
busy = {'刘杨': set(), '刘时超': set()}
plan = {}

def fmt(d1, d2=None):
    if d2 is None or d1 == d2:
        return f"{d1.month}/{d1.day}"
    return f"{d1.month}/{d1.day}–{d2.month}/{d2.day}"

for tid, owner, a, b, c in tasks:
    # pick earliest contiguous working window fitting phases without weekend break inside a phase
    for i in range(len(holiday_free)):
        w = holiday_free[i:i + a + b + c]
        if len(w) < a + b + c:
            continue
        if any((w[k+1] - w[k]).days > 1 for k in range(len(w)-1)):
            # allow weekend between phases, handle phases separately below
            pass
        # compute phases sequentially skipping weekends (and other tasks of owner)
        cur = holiday_free[0]
        # find start index i such that all phase chunks don't cross weekend
        def add_phase(start_idx, n):
            days = []
            idx = start_idx
            while len(days) < n:
                day = holiday_free[idx]
                if day in busy[owner]:
                    break
                # ensure same week (no weekend crossing within a phase)
                if days and day.weekday() < days[-1].weekday():
                    break
                days.append(day)
                idx += 1
            return days, idx if len(days) == n else None
        d1, n1 = add_phase(i, a)
        if n1 is None:
            continue
        # next available index for owner after d1
        j = holiday_free.index(d1[-1]) + 1
        while j < len(holiday_free) and holiday_free[j] in busy[owner]:
            j += 1
        d2, n2 = add_phase(j, b)
        if n2 is None:
            continue
        k = holiday_free.index(d2[-1]) + 1
        while k < len(holiday_free) and holiday_free[k] in busy[owner]:
            k += 1
        d3, n3 = add_phase(k, c)
        if n3 is None:
            continue
        for day in d1 + d2 + d3:
            busy[owner].add(day)
        plan[tid] = (fmt(d1[0], d1[-1]),
                     fmt(d2[0]), fmt(d3[0], d3[-1]),
                     d1[-1], d2[-1], d3[-1])
        break

# P09 shared: first day both free
both_free = [d for d in holiday_free if d not in busy['刘杨'] and d not in busy['刘时超']]
start_d = both_free[0]
# find consecutive working days for 理解1 + 调研1 + SRS2 with no weekend inside SRS
s_idx = holiday_free.index(start_d)
d1 = [holiday_free[s_idx]]
d2 = [holiday_free[s_idx+1]]
d3 = [holiday_free[s_idx+2], holiday_free[s_idx+3]]
plan['P09'] = (fmt(d1[0]), fmt(d2[0]), fmt(d3[0], d3[1]), d1[-1], d2[-1], d3[-1])

# verify owner non-overlap including P09
for owner in ('刘杨', '刘时超'):
    days = set(busy[owner]) | set(d1 + d2 + d3)
    assert len(days) <= 20, (owner, len(days))
    print(owner, "busy days:", len(days), "sorted:", sorted(d.strftime('%m-%d') for d in days))
print("P09 finish:", d3[-1])

# build XML
widths = [40, 120, 240, 120, 62, 62, 236]
cols = ''.join(f'<col width="{w}"/>' for w in widths)
ths = ['编号', '需求/事项', '需求要点', '需求确认排期', '负责人', '是否SoW要求', 'SoW对照说明']
thead = '<thead><tr>' + ''.join(f'<th background-color="light-gray" vertical-align="top"><p>{t}</p></th>' for t in ths) + '</tr></thead>'

def cell_ps(lines):
    return ''.join(f'<p>{html.escape(x)}</p>' for x in lines)

rows_xml = ''
for tid in sorted(meta.keys()):
    m = meta[tid]
    s = plan[tid]
    sched_lines = [f"理解 {s[0]}", f"调研 {s[1]}", f"SRS {s[2]}"]
    vals = [[tid], [m['name']], [points[tid]], sched_lines, [m['owner']], [m['sow']], [m['note']]]
    tds = ''.join(f'<td vertical-align="top">{cell_ps(v)}</td>' for v in vals)
    rows_xml += f'<tr>{tds}</tr>'

new_xml = f'''<h2>三、1 月底收料计划</h2>
<ul><li><b>范围</b>（仅需求确认与 SRS 输出，不含开发/测试）：P01–P09 共 9 张报表，自 <b>2027-01-04（周一）</b>起按负责人并行推进，<b>2027-01-28 前全部完成</b>（1/29 留作评审机动缓冲）。</li><li><b>排期口径</b>：每张报表按「需求理解 1–2 天 → 需求核对调研 1 天 → SRS 文档输出 1–2 天」共 3–5 个工作日安排，工期随实际复杂度调整（P03、P06 超 100 字段取 5 天；P01、P05、P09 取 4 天；口径清晰的 P02、P04、P07、P08 取 3 天）。下表日期均为 2027 年工作日。</li></ul>
<table><colgroup>{cols}</colgroup>{thead}<tbody>{rows_xml}</tbody></table>
<ul><li><b>交付物与双语要求</b>：各报表确认完成后输出 SRS 文档；SoW 规定所有交付文档采用中英文（All deliverables shall be in both simplified Chinese and English），归档收料前需确认是否按双语提交。</li><li><b>评审人待确认</b>：源表未指定业务方评审签字人，执行前需与 JLRC Project Owner 对齐（P09 驾驶舱建议安排在最后，可复用前面报表已确认的指标口径）。</li></ul>
'''
open(BASE + r'/PRD迭代3/_rc_ch3_new.xml', 'w', encoding='utf-8').write(new_xml)
print(new_xml[:600])

# apply: insert after last block of doc, then delete old chapter 3
F0 = flat_blocks(xml0)
s0 = next(i for i, b in enumerate(F0) if b['tag'] == 'h2' and b['text'].startswith('三、'))
assert s0 < len(F0) - 1
anchor_last = F0[-1]['id']
run_cli(['docs', '+update', '--doc', DOC, '--command', 'block_insert_after',
         '--block-id', anchor_last, '--doc-format', 'xml', '--content', '@./PRD迭代3/_rc_ch3_new.xml'], timeout=300)

xml1, rev1 = fetch_doc()
F1 = flat_blocks(xml1)
hits = [i for i, b in enumerate(F1) if b['tag'] == 'h2' and b['text'].startswith('三、')]
print("headings after insert:", [F1[h]['text'] for h in hits], "rev:", rev1)
assert len(hits) == 2
i_old, i_new = hits[0], hits[1]
del_start, del_end = F1[i_old]['id'], F1[i_new - 1]['id']
run_cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
         '--start-block-id', del_start, '--end-block-id', del_end])

xml2, rev2 = fetch_doc()
open(BASE + r'/PRD迭代3/_receipt_plan_v4_ch3.xml', 'w', encoding='utf-8').write(xml2)
print("DONE. final rev:", rev2)
