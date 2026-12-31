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

wds = []
d = datetime.date(2027, 1, 4)
while d <= datetime.date(2027, 1, 20):
    if d.weekday() < 5:
        wds.append(d)
    d += datetime.timedelta(days=1)
assert len(wds) == 13

# (理解, 调研, SRS, 客户确认) in working days; P09 compressed 9->6 to fit 龙哥 1/20
dur = {
    'P01': (2, 2, 1, 2),  # 7
    'P02': (2, 1, 1, 1),  # 5
    'P03': (2, 2, 2, 1),  # 7
    'P04': (1, 2, 1, 1),  # 5
    'P05': (1, 1, 1, 1),  # 4
    'P06': (2, 2, 2, 2),  # 8
    'P07': (1, 1, 1, 1),  # 4
    'P08': (1, 1, 1, 1),  # 4
    'P09': (1, 2, 2, 1),  # 6 (原 9)
}
orig_total = {'P01':7,'P02':5,'P03':7,'P04':5,'P05':4,'P06':8,'P07':4,'P08':4,'P09':9}

# 龙哥 P03 -> P09; others rebalanced: 3 people x 13 days
plan = {
    '龙哥':   [('P03', 0), ('P09', 7)],
    '刘杨':   [('P06', 0), ('P04', 8)],
    '刘时超': [('P01', 0), ('P05', 7)],
    '新增BA': [('P02', 0), ('P07', 5), ('P08', 9)],
}

def fmt_range(i, n):
    a, b = wds[i], wds[i + n - 1]
    return f'{a.month}/{a.day}' if a == b else f'{a.month}/{a.day}–{b.month}/{b.day}'

sched = {}
for owner, items in plan.items():
    prev_ba_end = -1
    for tid, start in items:
        a, b, c, e = dur[tid]
        i0, i1, i2, i3, i4 = start, start+a, start+a+b, start+a+b+c, start+a+b+c+e
        assert i4 <= len(wds), (owner, tid, i4)
        for _, x, y in [('理解',i0,i1),('调研',i1,i2),('SRS',i2,i3)]:
            assert x >= prev_ba_end, (owner, tid, x, prev_ba_end)
            prev_ba_end = y
        sched[tid] = {
            'owner': owner, 'start': i0, 'end': i4-1, 'total': sum(dur[tid]),
            'stages': [('需求理解',i0,i1),('需求调研',i1,i2),('SRS',i2,i3),('客户确认',i3,i4)],
            'lines': [f'需求理解 {fmt_range(i0,a)}', f'需求调研 {fmt_range(i1,b)}',
                      f'SRS {fmt_range(i2,c)}', f'客户确认 {fmt_range(i3,e)}'],
        }

assert set(sched) == set(orig)
for owner, items in plan.items():
    print(owner, '->', ', '.join(t for t,_ in items), 'finish', wds[sched[items[-1][0]]['end']])
print('\n=== 加资源后重排计划 v2 ===')
for tid in sorted(sched):
    s = sched[tid]
    assert s['end'] <= 12
    print(tid, ' | '.join(s['lines']), '|', s['total'], '天 (原', orig_total[tid], ') |', s['owner'])
print('ALL FINISH:', wds[max(s['end'] for s in sched.values())])

conf = {i: [] for i in range(len(wds))}
for tid, s in sched.items():
    for nm, a, b in s['stages']:
        if nm == '客户确认':
            for i in range(a,b): conf[i].append(tid)
print('客户确认并发:', {str(wds[i]): v for i, v in conf.items() if v})

# ---------- section 3 XML ----------
widths = [36, 150, 210, 160, 56, 76, 60, 206]
cols = ''.join(f'<col width="{w}"/>' for w in widths)
header = [''.join(c.itertext()).strip() for c in orig_tbl.findall('.//thead/tr/th')]
thead = '<thead><tr>' + ''.join(f'<th background-color="rgba(245,246,247,0.9)" vertical-align="top"><p>{html.escape(h)}</p></th>' for h in header) + '</tr></thead>'
def td_cell(lines):
    return '<td vertical-align="top">' + ''.join(f'<p>{html.escape(x)}</p>' for x in lines) + '</td>'
rows_xml = ''
for tid in sorted(sched):
    o, s = orig[tid], sched[tid]
    owner = '新增BA（待定）' if s['owner'] == '新增BA' else s['owner']
    vals = [[o[0][0]], o[1], o[2], s['lines'], [f"{s['total']} 天"], [owner], o[6], o[7]]
    rows_xml += '<tr>' + ''.join(td_cell(v) for v in vals) + '</tr>'

sec3_xml = f'''<p>资源：在原 2 名 BA（刘时超、刘杨）基础上增加 <b>龙哥 + 1 名 BA（共 2 人）</b>，合计 4 人并行；范围、阶段口径同「1. 原计划」（P01–P09 共 9 张报表），<b>全部客户确认于 2027-01-20（周三）完成</b>。分工：龙哥 P03、P09；刘杨 P06、P04；刘时超 P01、P05；新增BA P02、P07、P08。</p>
<table><colgroup>{cols}</colgroup>{thead}<tbody>{rows_xml}</tbody></table>
<p>说明：P03、P06、P01 等 8 张报表总天数与原计划一致；<b>P09 驾驶舱压缩为 6 天</b>（理解 1 天 + 调研 2 天 + SRS 2 天 + 客户确认 1 天），因龙哥串行负责 P03 与 P09，需复用前面报表已确认的三大 KPI 口径才能在 1/20 收口。1/12、1/20 客户确认集中，须按「2. 跟客户的周计划」错峰预约；课题表、UAT 项不在本次 9 张报表范围内。</p>'''
open(BASE + r'\PRD迭代3\_rc_sec3_reschedule_v2.xml', 'w', encoding='utf-8').write(sec3_xml)

# ---------- first-week concise client weekly plan (1/4 - 1/8) ----------
rows = [['时间','','内容','安排','CJLR 参加角色','友车参加人员','完成情况','备注']]
week = [
    ('1月4日','上午','需求范围共识','4个BA到场；友车孙总与客户确认目前需求范围是否OK','决策人/业务负责人','孙总、刘时超、刘杨、龙哥、新增BA（待定）','','确认范围基线'),
    ('1月4日','下午','P01/P02/P03/P06 需求理解','4人分工研读材料、列口径问题','各报表业务接口人','刘时超、刘杨、龙哥、新增BA（待定）','',''),
    ('1月5日','上午','P01/P02/P03/P06 需求理解','业务访谈，对齐范围与口径','各报表业务接口人','刘时超、刘杨、龙哥、新增BA（待定）','',''),
    ('1月5日','下午','P01/P02/P03/P06 需求调研','数据/系统字段与口径核对','业务与IT数据接口人','刘时超、刘杨、龙哥、新增BA（待定）','',''),
    ('1月6日','上午','P01/P03/P06 调研；P02 调研收口','数据样例核对、字段确认','业务与IT数据接口人','刘时超、刘杨、龙哥、新增BA（待定）','',''),
    ('1月6日','下午','P02 SRS；P01/P03/P06 调研收口','新增BA出P02 SRS；其余收口口径','业务与IT数据接口人','刘时超、刘杨、龙哥、新增BA（待定）','',''),
    ('1月7日','上午','P02 SRS复核；P01/P03/P06 SRS','内部复核；其余撰写SRS','无需客户参加（内部SRS）','刘时超、刘杨、龙哥、新增BA（待定）','',''),
    ('1月7日','下午','P01/P03/P06 SRS','SRS定稿并提交预审','无需客户参加（内部SRS）','刘时超、刘杨、龙哥、新增BA（待定）','',''),
    ('1月8日','上午','P02 客户确认；P01/P03/P06 SRS收尾','新增BA对客户确认P02；其余收尾','订单满足率业务负责人（SRS签字）','刘时超、刘杨、龙哥、新增BA（待定）','','客户确认需预约'),
    ('1月8日','下午','P02 反馈回收；P01/P03/P06 预审提交','回收确认意见，提交SRS预审','订单履行/缺件/国产化业务接口人','刘时超、刘杨、龙哥、新增BA（待定）','',''),
]
rows.extend([list(x) for x in week])
with open(BASE + r'\PRD迭代3\_weekly_client_plan_v2.csv', 'w', encoding='utf-8-sig', newline='') as f:
    csv.writer(f).writerows(rows)
print('\nWeekly v2 rows:', len(rows))
