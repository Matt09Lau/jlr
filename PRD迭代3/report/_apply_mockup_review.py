import re, io, json, shutil

P = r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html'
shutil.copyfile(P, P + '.bak_review1222')
raw = open(P, 'rb').read()
bom, body = raw[:3], raw[3:].decode('utf-8')
lines = body.split('\r\n')

# ---------- 1. saRows：用 PRD 新 59 字段映射 ----------
old_rows_line = next(i for i, l in enumerate(lines) if l.strip().startswith('const saRows = ['))
rows = json.loads(re.search(r'const saRows = (\[.*\]);\s*$', lines[old_rows_line]).group(1))
print('old rows', len(rows), 'keys', len(rows[0]))

week_vals = [12, 14, 10, 16, 13, 15, 11, 12, 12, 14, 10, 16]
new_rows = []
for r in rows:
    nr = {}
    for k, v in r.items():
        # 保留基础字段，稍后按新顺序重建
        nr[k] = v
    # 删除到货/库存字段 a1~a8/s1~s8
    for i in range(1, 9):
        nr.pop('a%d' % i, None); nr.pop('s%d' % i, None)
    # 改名：overQty -> excessQty；isPartDull -> isExcess
    nr['excessQty'] = nr.pop('overQty', 0)
    nr['isExcess'] = nr.pop('isPartDull', '否')
    nr['dullQty'] = 0 if nr.get('isDull') != '是' else nr.get('avail', 0)
    # 销量过程字段：沿用 avg3，6mad/12mad 用比例派生，加权 = 0.5/0.3/0.2
    a3 = nr.get('avg3', 0)
    a6 = round(a3 * 1.0, 2)
    a12 = round(a3 * 1.0, 2)
    nr['avg6'] = a6; nr['avg12'] = a12
    nr['weightedAvg'] = round(0.5*a3 + 0.3*a6 + 0.2*a12, 2)
    # 重算月数/天数（PRD 口径）
    exp = nr.get('expStock', 0); avail = nr.get('avail', 0); w = nr['weightedAvg'] or 999
    nr['expMonths'] = round(exp / w, 2) if w else 999
    nr['expDays'] = round(nr['expMonths'] * 30, 2)
    nr['availMonths'] = round(avail / w, 2) if w else 999
    nr['availDays'] = round(nr['availMonths'] * 30, 2)
    # 12 周预测
    for i, v in enumerate(week_vals):
        nr['w%d' % (i+1)] = v
    # 按新字段顺序重建 dict
    order = ['rk','date','org','code','name','latest','veh','cat1','cat2','wh','abc',
             'openPo','avail','inTransit','bo','expStock',
             'avg3','avg6','avg12','weightedAvg','expMonths','expDays','availMonths','availDays',
             'fastDate','fastQty','pipeDate','boDate',
             'd12','d36','fcNext','target','orderPoint','maxLine','minLine','fallback','adjReason',
             'activity_flag','isNew36','isAtb',
             'isDull','dullQty','isExcess','excessQty','tag','tagNote',
             'warn','availWarn'] + ['w%d' % (i+1) for i in range(12)]
    # 兼容旧字段名 hasActivity
    nr['activity_flag'] = nr.pop('hasActivity', '否') if 'hasActivity' in nr else nr.get('activity_flag', '否')
    ordered = {k: nr.get(k, '') for k in order}
    new_rows.append(ordered)

lines[old_rows_line] = '    const saRows = ' + json.dumps(new_rows, ensure_ascii=False, separators=(', ', ': ')) + ';'

# ---------- 2. saColumns：按 PRD 59 字段 ----------
def col(title, di, w, extra=''):
    return '{"title": "%s", "dataIndex": "%s", "width": %d%s}' % (title, di, w, extra)

cols = [
    col('数据日期','date',105,', "fixed": "left"'), col('销售组织','org',88,', "fixed": "left"'),
    col('配件号','code',122,', "key": "code", "fixed": "left"'),
    col('配件名称','name',160), col('最新替代件号','latest',122), col('车型','veh',78),
    col('一级分类','cat1',96), col('二级分类','cat2',94), col('仓库','wh',78), col('分仓ABC分类','abc',112),
    col('open_po数量','openPo',112,', "align": "right"'), col('可用库存数量','avail',118,', "align": "right"'),
    col('库间在途数量','inTransit',118,', "align": "right"'), col('缺货数量','bo',96,', "align": "right"'),
    col('预期库存数量','expStock',118,', "align": "right"'),
    col('过去3个月月均销量','avg3',128,', "align": "right"'), col('过去6个月月均销量','avg6',128,', "align": "right"'),
    col('过去12个月月均销量','avg12',132,', "align": "right"'), col('过去1年加权月均销量','weightedAvg',146,', "align": "right"'),
    col('预期库存月数','expMonths',118,', "align": "right"'), col('预期库存天数','expDays',118,', "align": "right"'),
    col('可用月数','availMonths',112,', "align": "right"'), col('可用天数','availDays',112,', "align": "right"'),
    col('预计最快到货日期','fastDate',132), col('预计最快到货数量','fastQty',126,', "align": "right"'),
    col('pipeline_bo_forecast_date','pipeDate',176,', "align": "right"'), col('bo_forecast_date','boDate',150,', "align": "right"'),
    col('过去12个月需求','d12',130,', "align": "right"'), col('过去36个月需求','d36',130,', "align": "right"'),
    col('预测数量（未来4周）','fcNext',168,', "align": "right"'),
    col('最新件目标库存','target',132,', "align": "right"'), col('订购点','orderPoint',92,', "align": "right"'),
    col('最高风控线','maxLine',108,', "align": "right"'), col('最低风控线','minLine',108,', "align": "right"'),
    col('兜底值','fallback',96,', "align": "right"'), col('调整原因','adjReason',110),
    col('是否有活动','activity_flag',96,', "align": "right"'), col('36个月内新件','isNew36',112,', "align": "right"'),
    col('是否一次买断','isAtb',112,', "align": "right"'),
    col('是否呆滞','isDull',88,', "align": "right"'), col('呆滞数量','dullQty',102,', "align": "right"'),
    col('是否过剩','isExcess',88,', "align": "right"'),
    col('过剩数量','excessQty',112,', "align": "right", "key": "over", "sorter": (a,b)=>a.excessQty-b.excessQty, "defaultSortOrder": "descend"'),
    col('库存标签','tag',102,', "key": "tag"'), col('标签说明','tagNote',176),
    col('预期库存预警','warn',126,', "align": "right"'), col('可用预警','availWarn',126,', "align": "right"'),
] + [col('未来第%d周预测' % (i+1), 'w%d' % (i+1), 116, ', "align": "right"') for i in range(12)]
assert len(cols) == 59, len(cols)
old_cols_line = next(i for i, l in enumerate(lines) if l.strip().startswith('const saColumns = ['))
lines[old_cols_line] = '    const saColumns = [' + ', '.join(cols) + '];'

# ---------- 3. 筛选区：部分呆滞->过剩；新增呆滞数量；库存过量数量->过剩数量 ----------
body2 = '\r\n'.join(lines)
body2 = body2.replace('<span class="f-label">是否部分呆滞</span><a-select v-model:value="saFilters.isPartDull"',
                      '<span class="f-label">是否过剩</span><a-select v-model:value="saFilters.isExcess"')
body2 = body2.replace('<span class="f-label">库存过量数量 ≥</span><a-input-number v-model:value="saFilters.overMin"',
                      '<span class="f-label">过剩数量 ≥</span><a-input-number v-model:value="saFilters.excessMin"')
# 新增呆滞数量筛选（在是否呆滞之后）
needle = '<div class="f-item"><span class="f-label">是否呆滞</span><a-select v-model:value="saFilters.isDull" placeholder="全部" style="width:88px" allow-clear :options="saActivityOptions"/></div>'
assert needle in body2
body2 = body2.replace(needle, needle + '\r\n                  <div class="f-item"><span class="f-label">呆滞数量 ≥</span><a-input-number v-model:value="saFilters.dullMin" :min="0" :precision="0" placeholder="不限" style="width:92px"/></div>')

# ---------- 4. setup 中筛选状态与查询逻辑 ----------
# 筛选默认值
body2 = re.sub(r'overMin:\s*\d+|overMin:\s*null|overMin:\s*""', 'excessMin: null, dullMin: null', body2)
body2 = body2.replace('overMin:', 'excessMin:')
body2 = body2.replace('excessMin: excessMin:', 'excessMin:')
body2 = body2.replace('isPartDull:', 'isExcess:')
body2 = body2.replace('saFilters.isPartDull', 'saFilters.isExcess')
body2 = body2.replace('saFilters.overMin', 'saFilters.excessMin')
# 查询逻辑中的引用（通用替换）
body2 = body2.replace('.isPartDull', '.isExcess').replace('.overMin', '.excessMin')
# 库存标签选项：部分呆滞 -> 过剩
body2 = body2.replace("'部分呆滞'", "'过剩'")
# return 列表补充新绑定
m = re.search(r'(const saFilters = reactive\(\{[^}]*\}\);)', body2, re.S)
print('saFilters block found', bool(m))
if m:
    print(m.group(1)[:600])

open(P, 'wb').write(bom + body2.encode('utf-8'))
print('WROTE', P, 'len', len(body2), 'cols', len(cols), 'rows', len(new_rows))
