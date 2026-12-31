# -*- coding: utf-8 -*-
"""设计稿：库存预警页新增「36个月内新件」「是否一次买断」两列 + 两个查询条件下拉。
   - 列插在「可用预警」之后、「未来第1周预测」之前（与 PRD 3.4 顺序一致）
   - saRows 每行补 isNew36 / isAtb 值
   - saFilters 增字段 + 模板加两个下拉 + 查询逻辑 + 重置
   - 保持 UTF-8 BOM + CRLF
"""
import io, re

P = r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html'
b = open(P, 'rb').read()
assert b[:3] == b'\xef\xbb\xbf', 'BOM missing'
crlf = b.count(b'\r\n')
s = b[3:].decode('utf-8')
lines = s.split('\r\n')
orig_len = len(lines)


def find_line(pred, desc):
    hits = [i for i, l in enumerate(lines) if pred(l)]
    assert len(hits) == 1, (desc, hits)
    return hits[0]


# ===== 1) saColumns: 在「可用预警」列后插入两列 =====
i_col = find_line(lambda l: l.strip().startswith('const saColumns'), 'saColumns')
line = lines[i_col]
needle = '{"title": "未来第1周预测", "dataIndex": "w1"'
assert needle in line, '未来第1周预测 col not found'
add_cols = ('{"title": "36个月内新件", "dataIndex": "isNew36", "width": 130}, '
            '{"title": "是否一次买断", "dataIndex": "isAtb", "width": 128}, ')
line = line.replace(needle, add_cols + needle)
lines[i_col] = line
print('1) saColumns +2 cols')

# ===== 2) saRows: 每行在 "tagNote": "..." 后补两字段 =====
i_row = find_line(lambda l: l.strip().startswith('const saRows'), 'saRows')
line = lines[i_row]
# 每行 tagNote 后按内容决定 新件/买断 示例值
demo = [
    ('正常', '否', '否'),
    ('正常', '否', '否'),
    ('过去12个月无需求', '否', '否'),
    ('正常', '是', '否'),
    ('过去12个月无需求', '否', '是'),
    ('正常', '否', '否'),
    ('正常', '是', '否'),
    ('正常', '否', '是'),
]
cut = 0
for tag, nw, atb in demo:
    pat = '"tagNote": "%s"' % tag
    k = line.find(pat, cut)
    assert k >= 0, ('tagNote not found', tag)
    end = k + len(pat)
    line = line[:end] + ', "isNew36": "%s", "isAtb": "%s"' % (nw, atb) + line[end:]
    cut = end + 60
lines[i_row] = line
print('2) saRows +2 fields x', len(demo), 'rows')

# ===== 3) saFilters 增字段 =====
i_f = find_line(lambda l: l.strip().startswith('const saFilters = reactive'), 'saFilters')
line = lines[i_f]
old = 'overMin:undefined});'
assert old in line
line = line.replace(old, 'overMin:undefined,isNew36:undefined,isAtb:undefined});')
lines[i_f] = line
print('3) saFilters +2 keys')

# ===== 4) 模板筛选区：在「是否有活动」后加两个下拉 =====
i_tpl = find_line(lambda l: '<span class="f-label">是否有活动</span>' in l and 'saFilters.activity' in l, 'filter tpl')
indent = re.match(r'\s*', lines[i_tpl]).group(0)
new_items = [
    indent + '<div class="f-item"><span class="f-label">36个月内新件</span><a-select v-model:value="saFilters.isNew36" placeholder="全部" style="width:112px" allow-clear :options="saActivityOptions"/></div>',
    indent + '<div class="f-item"><span class="f-label">是否一次买断</span><a-select v-model:value="saFilters.isAtb" placeholder="全部" style="width:112px" allow-clear :options="saActivityOptions"/></div>',
]
lines[i_tpl + 1:i_tpl + 1] = new_items
print('4) template +2 selects')

# ===== 5) 查询逻辑：加两个过滤条件 =====
i_q = find_line(lambda l: 'saFilters.overMin!==undefined' in l and 'r.overQty' in l, 'query logic')
line = lines[i_q]
anchor = "if(saFilters.overMin!==undefined && saFilters.overMin!==null && saFilters.overMin!=='' && Number(r.overQty)<Number(saFilters.overMin)) return false;"
assert anchor in line
add = (anchor
       + " if(saFilters.isNew36!==undefined && saFilters.isNew36!==null && saFilters.isNew36!=='' && r.isNew36!==saFilters.isNew36) return false;"
       + " if(saFilters.isAtb!==undefined && saFilters.isAtb!==null && saFilters.isAtb!=='' && r.isAtb!==saFilters.isAtb) return false;")
lines[i_q] = line.replace(anchor, add)
print('5) query logic +2 filters')

# ===== 6) 重置逻辑 =====
i_r = find_line(lambda l: l.strip().startswith('function saReset()'), 'saReset')
line = lines[i_r]
old = 'saFilters.overMin=undefined;'
assert old in line, line[:300]
line = line.replace(old, old + 'saFilters.isNew36=undefined;saFilters.isAtb=undefined;')
lines[i_r] = line
print('6) saReset +2 keys')

# ===== 写回 =====
out = b'\xef\xbb\xbf' + '\r\n'.join(lines).encode('utf-8')
open(P, 'wb').write(out)
print('WRITTEN BOM', out[:3], 'lines', len(lines), '(was', orig_len, ')', 'crlf', out.count(b'\r\n'), '(was', crlf, ')')

# ===== 校验 =====
s2 = out[3:].decode('utf-8')
for kw in ['"title": "36个月内新件"', '"title": "是否一次买断"',
           '"isNew36"', '"isAtb"', 'saFilters.isNew36', 'saFilters.isAtb']:
    print('  verify', kw, s2.count(kw))
cols = re.findall(r'\{"title":\s*"([^"]+)",\s*"dataIndex":\s*"([^"]+)"',
                  [l for l in s2.split('\r\n') if l.strip().startswith('const saColumns')][0])
print('  saColumns count', len(cols))
names = [t for t, _ in cols]
k = names.index('未来第1周预测')
print('  around w1', names[k-3:k+1])
assert names[k-2:k] == ['36个月内新件', '是否一次买断']
assert len(cols) == 67
print('MOCKUP DONE')
