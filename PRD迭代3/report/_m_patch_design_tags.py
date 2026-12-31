# -*- coding: utf-8 -*-
"""设计稿按最新 7 行标签同步：选项、筛选逻辑、示例行标签自洽，并补 2 行新增标签案例。"""
import io, json

P = r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html'
b = open(P, 'rb').read()
assert b[:3] == b'\xef\xbb\xbf'
c = b[3:].decode('utf-8')

# 1) saTagNoteOptions = 3.3.2.4 7 个字段取值
old_opt_start = c.find('    const saTagNoteOptions = ')
assert old_opt_start > 0
old_opt_end = c.find(';\r\n', old_opt_start) + 2
NEW_OPT = ("    const saTagNoteOptions = ["
           "{value:'正常',label:'正常'},"
           "{value:'过去36个月无需求',label:'过去36个月无需求'},"
           "{value:'被替代,过去36个月无需求',label:'被替代,过去36个月无需求'},"
           "{value:'需求下降',label:'需求下降'},"
           "{value:'最小采购量限制',label:'最小采购量限制'},"
           "{value:'被替代,过去36个月有需求',label:'被替代,过去36个月有需求'},"
           "{value:'过去36个月有需求',label:'过去36个月有需求'}];\r\n")
c = c[:old_opt_start] + NEW_OPT + c[old_opt_end:]
print('saTagNoteOptions updated')

# 2) saViewRows 的标签说明筛选改为精确匹配（取消「被替代」前缀模糊项）
OLD_FILTER = ("        if(saFilters.tagNote){ if(saFilters.tagNote==='被替代'){ "
              "if(!String(r.tagNote||'').startsWith('被替代,')) return false; } "
              "else if(r.tagNote!==saFilters.tagNote) return false; }\r\n")
NEW_FILTER = "        if(saFilters.tagNote && r.tagNote!==saFilters.tagNote) return false;\r\n"
assert c.count(OLD_FILTER) == 1, c.count(OLD_FILTER)
c = c.replace(OLD_FILTER, NEW_FILTER)
print('saViewRows tagNote filter updated')

# 3) saRows：s3/s7 的 tag=正常 → tagNote 严格设为「正常」
i = c.find('    const saRows = ')
j = c.find('];', i) + 2
arr = c[i:j]
rows = json.loads(arr[arr.find('['):arr.rfind(']') + 1])
for r in rows:
    if r['tag'] == '正常':
        r['tagNote'] = '正常'
assert len(rows) == 8

# 4) 补 2 行新增标签案例（与 3.3.2.4 案例表 / 3.5 XSOyHe R8/R9 一致）
def make_row(rk, wh, code, name, latest, veh, cat1, cat2, abc, openPo, avail, inTransit, bo,
             p3, p6, p12, latestW, fastDate, fastQty, d12, d36, tgt, op, maxL, minL,
             act, atb, tagNote, wv):
    expStock = openPo + avail + inTransit - bo
    weightedAvg = round(0.5 * p3 + 0.3 * p6 + 0.2 * p12, 2)
    expM = round(expStock / weightedAvg, 2)
    availM = round(avail / weightedAvg, 2)
    isDull = '是' if (d36 == 0 and '否' == '否') else '否'
    dullQty = avail if isDull == '是' else 0
    isExcess = '是' if (d12 > 0 and availM > 12 and act == '否' and atb == '否') else '否'
    excessQty = max(avail - d12, 0) if isExcess == '是' else 0
    tag = '呆滞' if isDull == '是' else ('过剩' if isExcess == '是' else '正常')
    def warn(v):
        return '低库存预警' if v < op else ('高库存预警' if v > tgt else '预期库存正常')
    d = {'rk': rk, 'date': '2026/12/04', 'org': 'CJLR', 'wh': wh, 'code': code, 'name': name,
         'latest': latest, 'veh': veh, 'cat1': cat1, 'cat2': cat2, 'abc': abc,
         'openPo': openPo, 'avail': avail, 'inTransit': inTransit, 'bo': bo, 'expStock': expStock,
         'avg3': p3, 'avg6': p6, 'avg12': p12, 'weightedAvg': weightedAvg, 'latestWeighted': latestW,
         'expMonths': expM, 'expDays': round(expM * 30, 2),
         'availMonths': availM, 'availDays': round(availM * 30, 2),
         'fastDate': fastDate, 'fastQty': fastQty, 'd12': d12, 'd36': d36,
         'target': tgt, 'orderPoint': op, 'maxLine': maxL, 'minLine': minL, 'adjReason': '',
         'activity_flag': act, 'isNew36': '否', 'isAtb': atb,
         'isDull': isDull, 'dullQty': dullQty, 'isExcess': isExcess, 'excessQty': excessQty,
         'tag': tag, 'tagNote': tagNote, 'warn': warn(expStock), 'availWarn': warn(avail)}
    for k in range(1, 13):
        d['w%d' % k] = wv
    return d

rows.append(make_row('s9', 'CJV1', 'LR011123', '机油滤清器总成', 'LR011124', 'L462', '发动机', '滤清器', 'A',
                     40, 600, 30, 20, 10, 10, 10, 10, '2026/12/12', 80, 120, 440, 220, 150, 400, 120,
                     '否', '否', '需求下降', 10))
rows.append(make_row('s10', 'CJV2', 'LR098763', '雨刮片总成', 'LR098763', 'L551', '车身', '雨刮', 'B',
                     0, 200, 0, 0, 8, 8, 8, 8, '2026/12/10', 0, 96, 266, 140, 90, 250, 70,
                     '否', '否', '最小采购量限制', 8))

# 按原键序输出，保证 JS 对象结构一致
keys = list(rows[0].keys())
out_rows = [{k: r.get(k) for k in keys} for r in rows]
ROWS_JS = '[' + ', '.join(json.dumps(d, ensure_ascii=False) for d in out_rows) + ']'
c = c[:i] + '    const saRows = ' + ROWS_JS + ';' + c[j:]
print('saRows updated to', len(rows), 'rows')

open(P, 'wb').write(b'\xef\xbb\xbf' + c.encode('utf-8'))
for kw in ['需求下降', '最小采购量限制', '过去12个月无需求', '库存深度超过12个月', '被替代,正常', '29970']:
    print('  ', kw, c.count(kw))
print('DONE')
