# -*- coding: utf-8 -*-
"""基于飞书在线表《上线准备材料》缓存数据，生成指定日期的进展汇总（md + 邮件 HTML）。

飞书表 token KgzqsZVLth5EGRt8VxFcZrNSnVf，各子表缓存落盘于 素材/feishu_*.json，
由 lark-cli `sheets +csv-get --sheet-id <id> --range <range>` 拉取。
口径：
- 已完成 = 完成情况列「完成/已完成」（严格按状态，UAT 签字空/扫描报告状态空均按待办）
- 待办   = 明细项 - 已完成 - 不适用
- 今日完成 = 完成情况=完成 且 完成时间=指定日期
- ITGC、G4 由利明提供，不纳入统计；安全基线不适用项不计入待办

用法：python3 生成上线材料进展_飞书.py 2026-11-27
"""
import sys, os, re, csv, json, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
MAT = os.path.normpath(os.path.join(HERE, '..', '素材'))
OUT = os.path.normpath(os.path.join(HERE, '..', '..', '项目产出'))


def rows_of(tag):
    d = json.load(open(os.path.join(MAT, 'feishu_' + tag + '.json'), encoding='utf-8'))['data']
    parts = re.split(r'(?m)^\[row=(\d+)\]\s?', d['annotated_csv'])
    out = {}
    for i in range(1, len(parts), 2):
        n = int(parts[i]); txt = parts[i + 1]
        if txt.endswith('\n'): txt = txt[:-1]
        out[n] = next(csv.reader([txt]))
    return out


def pdate(v):
    if not v: return None
    m = re.match(r'(\d{4})[-/](\d{1,2})[-/](\d{1,2})', str(v).strip())
    return datetime.date(*map(int, m.groups())) if m else None


def summ(rows, si, di, a, b, today):
    done = na = todo = tdone = 0
    dates = []
    for n in range(a, b + 1):
        r = rows.get(n, [])
        s = (r[si].strip() if si < len(r) else '')
        t = pdate(r[di] if di < len(r) else None)
        if s in ('完成', '已完成'):
            done += 1
        elif s == '不适用':
            na += 1
        else:
            todo += 1
        if t == today and s in ('完成', '已完成'):
            tdone += 1
        if t: dates.append(t)
    return dict(total=b - a + 1, done=done, na=na, todo=todo,
                tdone=tdone, maxd=max(dates) if dates else None)


def fmt(d): return d.strftime('%m/%d') if d else ''


def build(today):
    bs, ar = rows_of('bs'), rows_of('arch')
    cr, tr, ua = rows_of('crf'), rows_of('trn'), rows_of('uat')
    s_bs = summ(bs, 4, 7, 2, 64, today)
    s_ar = summ(ar, 2, 3, 2, 4, today)
    s_cr = summ(cr, 4, 6, 2, 5, today)
    s_tr = summ(tr, 4, 3, 2, 7, today)
    s_ua = summ(ua, 2, 3, 2, 6, today)  # 验收签字列「已完成」计完成，完成时间取签字列
    fixed = [('代码扫描报告（Sora）', 1, '11/26'),
             ('漏扫报告', 1, '11/26'),
             ('渗透测试报告', 1, '上线时')]
    rows = [('安全基线材料', s_bs, fmt(s_bs['maxd'])),
            ('技术架构文档', s_ar, fmt(s_ar['maxd'])),
            ('Change Request Form', s_cr, fmt(s_cr['maxd'])),
            ('培训材料&培训计划', s_tr, fmt(s_tr['maxd'])),
            ('UAT测试验收签字', s_ua, '12/04')]
    rows += [(n, dict(total=c, done=0, na=0, todo=c, tdone=0, maxd=None), d) for n, c, d in fixed]
    tot = dict(total=sum(r[1]['total'] for r in rows),
               done=sum(r[1]['done'] for r in rows),
               tdone=sum(r[1]['tdone'] for r in rows),
               todo=sum(r[1]['todo'] for r in rows))
    maxd = max([r[1]['maxd'] for r in rows if r[1]['maxd']], default=None)
    return rows, tot, maxd, s_bs['na']


def gen_md(rows, tot, maxd, na, label):
    L = ['## 上线前准备材料进展（截至 %s）' % label, '',
         '共 8 类材料、%d 项明细任务：累计完成 %d 项，今日完成 %d 项，剩余待办 %d 项；最晚预计 %s。'
         % (tot['total'], tot['done'], tot['tdone'], tot['todo'], fmt(maxd)), '',
         '| 材料 | 明细项 | 已完成 | 今日完成 | 待办 | 预计完成 |',
         '| --- | ---: | ---: | ---: | ---: | --- |']
    for n, s, d in rows:
        L.append('| %s | %d | %d | %d | %d | %s |' % (n, s['total'], s['done'], s['tdone'], s['todo'], d))
    L.append('| **合计** | **%d** | **%d** | **%d** | **%d** | 最晚 %s |'
             % (tot['total'], tot['done'], tot['tdone'], tot['todo'], fmt(maxd)))
    L += ['', '注：ITGC、G4 由利明负责提供，未纳入上表统计；安全基线另有 %d 项不适用、未计入待办（%d+%d+%d=%d）；'
          '今日完成按「完成情况=完成 且 完成时间=%s」统计；数据取自飞书《上线准备材料》表（完成情况列）最新状态。'
          % (na, tot['done'], tot['todo'], na, tot['total'], label)]
    return '\n'.join(L) + '\n'


def gen_html(rows, tot, maxd, na, label):
    B = 'border:1px solid #9bb0cc;padding:5px 10px;'
    C = B + 'text-align:center;'
    L = ['<!DOCTYPE html>', '<html lang="zh-CN">', '<head>', '<meta charset="UTF-8">',
         '<title>上线前准备材料进展</title>', '</head>',
         '<body style="margin:0;padding:0;background:#ffffff;">',
         '<div style="font-family:\'Microsoft YaHei\',\'微软雅黑\',Arial,sans-serif;font-size:10.5pt;color:#222222;line-height:1.5;">', '',
         '<p style="margin:0 0 8px 0;font-weight:bold;font-size:11pt;">上线前准备材料进展（截至 %s）</p>' % label, '',
         '<p style="margin:0 0 10px 0;">共 8 类材料、%d 项明细任务：累计完成 %d 项，今日完成 %d 项，剩余待办 %d 项；最晚预计 %s。</p>'
         % (tot['total'], tot['done'], tot['tdone'], tot['todo'], fmt(maxd)), '',
         '<table border="1" cellspacing="0" cellpadding="0" style="border-collapse:collapse;border:1px solid #9bb0cc;font-family:\'Microsoft YaHei\',\'微软雅黑\',Arial,sans-serif;font-size:10pt;">',
         '  <thead>', '    <tr style="background:#4472c4;color:#ffffff;">']
    for h, al in [('材料', 'left'), ('明细项', 'center'), ('已完成', 'center'), ('今日完成', 'center'), ('待办', 'center'), ('预计完成', 'center')]:
        L.append('      <th style="%sfont-weight:bold;text-align:%s;">%s</th>' % (B, al, h))
    L += ['    </tr>', '  </thead>', '  <tbody>']
    for i, (n, s, d) in enumerate(rows):
        bg = ' style="background:#f7f9fc;"' if i % 2 else ''
        L.append('    <tr%s>' % bg)
        L.append('      <td style="%stext-align:left;">%s</td>' % (B, n.replace('&', '&amp;')))
        for v in (s['total'], s['done'], s['tdone'], s['todo'], d):
            L.append('      <td style="%s">%s</td>' % (C, v))
        L.append('    </tr>')
    L += ['    <tr style="background:#fff2cc;font-weight:bold;">']
    L.append('      <td style="%sfont-weight:bold;">合计</td>' % B)
    for v in (tot['total'], tot['done'], tot['tdone'], tot['todo'], '最晚 ' + fmt(maxd)):
        L.append('      <td style="%sfont-weight:bold;">%s</td>' % (C, v))
    L += ['    </tr>', '  </tbody>', '</table>', '',
          '<p style="margin:8px 0 0 0;font-size:9pt;color:#666666;">注：ITGC、G4 由利明负责提供，未纳入上表统计；'
          '安全基线另有 %d 项不适用、未计入待办（%d+%d+%d=%d）；今日完成按「完成情况=完成 且 完成时间=%s」统计；'
          '数据取自飞书《上线准备材料》表（完成情况列）最新状态。</p>' % (na, tot['done'], tot['todo'], na, tot['total'], label),
          '', '</div>', '</body>', '</html>']
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    today = datetime.date(*map(int, sys.argv[1].split('-'))) if len(sys.argv) > 1 else datetime.date.today()
    rows, tot, maxd, na = build(today)
    tag = today.strftime('%Y%m%d'); label = today.strftime('%m/%d')
    p1 = os.path.join(OUT, '上线前准备材料_进展汇总_%s.md' % tag)
    p2 = os.path.join(OUT, '上线前准备材料进展_Outlook版_%s.html' % tag)
    open(p1, 'w', encoding='utf-8').write(gen_md(rows, tot, maxd, na, label))
    open(p2, 'w', encoding='utf-8').write(gen_html(rows, tot, maxd, na, label))
    print('生成:', p1, '|', p2)
    print('合计:', tot, '最晚:', fmt(maxd))
