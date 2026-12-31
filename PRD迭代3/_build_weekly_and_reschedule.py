# -*- coding: utf-8 -*-
import datetime, csv, html, xml.etree.ElementTree as ET

BASE = r'D:/数策/捷豹路虎项目'
SRC = BASE + r'\PRD迭代3\_online_before_weekly.xml'

root = ET.fromstring('<root>' + open(SRC, encoding='utf-8').read() + '</root>')
orig_tbl = root.findall('table')[4]

def cell_lines(td):
    return [''.join(p.itertext()).strip() for p in td.findall('p') if ''.join(p.itertext()).strip()]

orig = {}
for tr in orig_tbl.findall('.//tbody/tr'):
    v = [cell_lines(td) for td in tr.findall('td')]
    orig[v[0][0]] = v

# working days 2027-01-04 .. 2027-01-20
wds = []
d = datetime.date(2027, 1, 4)
while d <= datetime.date(2027, 1, 20):
    if d.weekday() < 5:
        wds.append(d)
    d += datetime.timedelta(days=1)
assert len(wds) == 13, len(wds)
IDX = {d: i for i, d in enumerate(wds)}

# stage durations in working days matching 原计划 总天数
dur = {
    'P01': (2, 2, 1, 2),  # 7
    'P02': (2, 1, 1, 1),  # 5
    'P03': (2, 2, 2, 1),  # 7
    'P04': (1, 2, 1, 1),  # 5
    'P05': (1, 1, 1, 1),  # 4
    'P06': (2, 2, 2, 2),  # 8
    'P07': (1, 1, 1, 1),  # 4
    'P08': (1, 1, 1, 1),  # 4
    'P09': (2, 3, 2, 2),  # 9
}
total_days = {'P01':7,'P02':5,'P03':7,'P04':5,'P05':4,'P06':8,'P07':4,'P08':4,'P09':9}
for k, v in dur.items():
    assert sum(v) == total_days[k], (k, v)

# owner -> ordered list of (tid, start_idx)
plan = {
    '刘杨':   [('P01', 0), ('P05', 6), ('P08', 9)],
    '刘时超': [('P02', 0), ('P03', 5)],
    '龙哥':   [('P04', 0), ('P06', 5)],
    '新增BA': [('P07', 0), ('P09', 4)],
}

def fmt_range(i, n):
    a, b = wds[i], wds[i + n - 1]
    return f'{a.month}/{a.day}' if a == b else f'{a.month}/{a.day}–{b.month}/{b.day}'

sched = {}
for owner, items in plan.items():
    for tid, start in items:
        a, b, c, e = dur[tid]
        i0 = start
        i1 = i0 + a
        i2 = i1 + b
        i3 = i2 + c
        i4 = i3 + e
        assert i4 <= len(wds), (tid, i4)
        sched[tid] = {
            'owner': owner,
            'stages': [('需求理解', i0, i1), ('需求调研', i1, i2), ('SRS', i2, i3), ('客户确认', i3, i4)],
            'lines': [f'需求理解 {fmt_range(i0, a)}', f'需求调研 {fmt_range(i1, b)}',
                      f'SRS {fmt_range(i2, c)}', f'客户确认 {fmt_range(i3, e)}'],
            'start': i0, 'end': i4 - 1, 'total': total_days[tid],
        }

# verify per-owner BA phases non-overlap & sequencing
for owner, items in plan.items():
    prev_ba_end = -1
    for tid, st in items:
        s = sched[tid]
        for name, a, b in s['stages'][:3]:
            assert a >= prev_ba_end, (owner, tid, name, a, prev_ba_end)
            prev_ba_end = b
    # note intentional overlap: client confirm of previous vs BA phase of next
    for (tid1, _), (tid2, _) in zip(items, items[1:]):
        c = [x for x in sched[tid1]['stages'] if x[0]=='客户确认'][0]
        ba = [x for x in sched[tid2]['stages'] if x[0] in ('需求理解','需求调研','SRS')]
        ov = [(x[0], max(c[1],x[1]), min(c[2],x[2])) for x in ba if max(c[1],x[1]) < min(c[2],x[2])]
        if ov:
            print('  overlap(客户确认 || 下一报表BA):', owner, tid1, tid2, [(x[0], str(wds[x[1]])) for x in ov])
    print(owner, '->', ', '.join(t for t, _ in items), 'finish', wds[sched[items[-1][0]]['end']])

print('\n=== 加资源后重排计划 ===')
for tid in sorted(sched):
    s = sched[tid]
    print(tid, ' | '.join(s['lines']), '|', s['total'], '天 |', s['owner'])
print('ALL FINISH:', wds[max(s['end'] for s in sched.values())])

# client confirmation concurrency
conf = {i: [] for i in range(len(wds))}
for tid, s in sched.items():
    for name, a, b in s['stages']:
        if name == '客户确认':
            for i in range(a, b):
                conf[i].append(tid)
print('\n客户确认并发：')
for i, tids in conf.items():
    if tids:
        print(' ', wds[i], len(tids), ','.join(tids))

# ---------- Build section 3 XML ----------
widths = [36, 150, 210, 160, 56, 76, 60, 206]
cols = ''.join(f'<col width="{w}"/>' for w in widths)
header = [''.join(c.itertext()).strip() for c in orig_tbl.findall('.//thead/tr/th')]
assert header == ['编号','需求/事项','需求要点','需求确认排期','总天数','负责人','是否SoW要求','SoW对照说明'], header
thead = '<thead><tr>' + ''.join(f'<th background-color="rgba(245,246,247,0.9)" vertical-align="top"><p>{html.escape(h)}</p></th>' for h in header) + '</tr></thead>'

def td_cell(lines):
    return '<td vertical-align="top">' + ''.join(f'<p>{html.escape(x)}</p>' for x in lines) + '</td>'

rows_xml = ''
for tid in sorted(sched):
    o = orig[tid]
    s = sched[tid]
    owner = {'新增BA': '新增BA（待定）'}[s['owner']] if s['owner'] == '新增BA' else s['owner']
    vals = [[o[0][0]], o[1], o[2], s['lines'], [f"{s['total']} 天"], [owner], o[6], o[7]]
    rows_xml += '<tr>' + ''.join(td_cell(v) for v in vals) + '</tr>'

sec3_xml = f'''<p>资源：在原 2 名 BA（刘时超、刘杨）基础上增加 <b>龙哥 + 1 名 BA（共 2 人）</b>，合计 4 人并行；范围、阶段与总天数口径同「1. 原计划」（P01–P09 共 9 张报表），<b>全部客户确认于 2027-01-20（周三）完成</b>。</p>
<table><colgroup>{cols}</colgroup>{thead}<tbody>{rows_xml}</tbody></table>
<p>说明：客户确认属客户侧窗口，个别日期与本人下一张报表的需求理解并行（P01 确认 1/11–1/12 与 P05 理解 1/12、P05 确认 1/15 与 P08 理解 1/15）；P09 理解压缩为 2 天以复用前面报表已确认的指标口径。1/19–1/20 客户确认集中，须按「2. 跟客户的周计划」上下午错峰预约。</p>'''
open(BASE + r'\PRD迭代3\_rc_sec3_reschedule.xml', 'w', encoding='utf-8').write(sec3_xml)

# ---------- Build weekly half-day plan CSV for embedded sheet ----------
def short_name(o):
    return '新增BA（待定）' if o == '新增BA' else o

TITLE = {'P01':'end-to-end订单满足时效','P02':'订单满足率达成','P03':'丢失满足率原因分析',
         'P04':'采购计划执行复盘','P05':'库龄分析','P06':'国产零件宽表',
         'P07':'经销商异常需求分析','P08':'库存周转','P09':'驾驶舱'}

role_map = {
    'P01': '供应链计划/订单履行业务接口人、IT 数据接口人',
    'P02': '供应链计划/订单履行业务接口人、IT 数据接口人',
    'P03': '缺件分析业务接口人、IT 数据接口人',
    'P04': '采购计划/库存控制业务接口人、IT 数据接口人',
    'P05': '库存控制业务接口人、IT 数据接口人',
    'P06': '国产化/配件主数据业务接口人、IT 数据接口人',
    'P07': '经销商需求/销售运营业务接口人、IT 数据接口人',
    'P08': '库存控制/财务口径业务接口人、IT 数据接口人',
    'P09': '供应链计划负责人、IT/BI 接口人',
}
confirm_roles = {
    'P01': '供应链计划/订单履行负责人（SRS 签字）',
    'P02': '供应链计划/订单履行负责人（SRS 签字）',
    'P03': '缺件分析业务负责人（SRS 签字）',
    'P04': '采购计划/库存控制负责人（SRS 签字）',
    'P05': '库存控制负责人（SRS 签字）',
    'P06': '国产化/配件主数据负责人（SRS 签字）',
    'P07': '经销商需求业务负责人（SRS 签字）',
    'P08': '库存控制/财务口径负责人（SRS 签字）',
    'P09': '供应链计划负责人、IT/BI 负责人（SRS 签字）',
}
SUB = {
    '需求理解': ('材料研读与口径初审', '业务访谈与范围对齐'),
    '需求调研': ('数据/系统调研', '数据样例核对与字段确认'),
    'SRS':      ('SRS 撰写', '内部复核并提交客户预审'),
}

# 客户确认错峰：同一天有多场时按半天分配，单场固定上午
conf_half = {}
for i in range(len(wds)):
    confs = sorted({tid for tid, s in sched.items() for nm, a, b in s['stages'] if nm == '客户确认' and a <= i < b})
    if not confs:
        continue
    n_am = (len(confs) + 1) // 2
    for k, tid in enumerate(confs):
        conf_half[(i, tid)] = 0 if k < n_am else 1

rows = [['时间','','内容','安排','CJLR 参加角色','友车参加人员','完成情况','备注']]
for i, day in enumerate(wds):
    for half in (0, 1):
        tasks = []
        for tid in sorted(sched):
            for stage, a, b in sched[tid]['stages']:
                if a <= i < b:
                    if stage == '客户确认' and conf_half[(i, tid)] != half:
                        continue
                    tasks.append((tid, stage, i - a + 1, b - a, sched[tid]['owner']))
        tids = sorted(set(t[0] for t in tasks))
        content = '、'.join(f'{t} {TITLE[t]}' for t in tids)
        arr = []
        for tid, stage, dno, span, owner in tasks:
            tag = '客户确认' if stage == '客户确认' else f'{stage}（{SUB[stage][half]}）'
            arr.append(f'{short_name(owner)}：{tid} {tag}' + (f' 第{dno}/{span}天' if stage == '客户确认' or span > 1 else ''))
        arrangement = '；'.join(arr)
        if i == 0 and half == 0:
            arrangement = '3个BA同时到场；' + arrangement
        confs = [t[0] for t in tasks if t[1] == '客户确认']
        if confs:
            roles = '；'.join(dict.fromkeys(confirm_roles[t] for t in confs))
        else:
            client_tasks = [t[0] for t in tasks if t[1] in ('需求理解', '需求调研')]
            roles = '；'.join(dict.fromkeys(role_map[t] for t in client_tasks)) if client_tasks else '无需客户参加（内部 SRS 撰写）'
        people = '、'.join(dict.fromkeys(short_name(t[4]) for t in tasks))
        notes = []
        if confs:
            notes.append('客户确认窗口，需提前预约')
        elif any(t[1] in ('需求理解','需求调研') for t in tasks):
            notes.append('需客户业务与数据接口人到场')
        if i >= 11:
            notes.append('1/19–1/20 确认集中，按上下午错峰')
        if i == 0 and half == 0:
            notes.append('启动会：确认 4 人并行调研排班与客户出席名单')
        if i == 12 and half == 1:
            notes.append('全部 9 张报表需求确认收尾、偏差登记与签字归档')
        rows.append([f'{day.month}月{day.day}日', '上午' if half == 0 else '下午',
                     content, arrangement, roles, people, '', '；'.join(notes)])

with open(BASE + r'\PRD迭代3\_weekly_client_plan.csv', 'w', encoding='utf-8-sig', newline='') as f:
    csv.writer(f).writerows(rows)
print('\nWeekly CSV rows:', len(rows), '(1 header +', len(rows)-1, 'half-day slots)')
