# -*- coding: utf-8 -*-
"""替代链功能调整：设计稿 replaceDef 新增替代时间、替代是否超过一年列与查询条件"""
from pathlib import Path

P = Path(r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html')
s = P.read_text(encoding='utf-8-sig', newline='')
orig = s
E = '\r\n'


def once(old, new, tag):
    global s
    assert s.count(old) == 1, (tag, s.count(old))
    s = s.replace(old, new, 1)
    print('OK:', tag)


# 1) 模拟数据：为每段替代关系生成 Supersession.Valid From
old = """    segs.push({ from, to, condition_type: cond, condition_label: cond==='ZSSA'?'已激活':'未激活' });"""
new = """    /* Supersession.Valid From（替换关系.生效日期）：演示数据覆盖超过一年与未超过一年 */
    const validFrom = rnd()<0.6
      ? (rint(2021,2025) + '-' + pad2(rint(1,12)) + '-' + pad2(rint(1,28)))
      : ('2026-' + pad2(rint(1,10)) + '-' + pad2(rint(1,28)));
    segs.push({ from, to, condition_type: cond, condition_label: cond==='ZSSA'?'已激活':'未激活', valid_from: validFrom });"""
# 行尾为 CRLF
old = old.replace('\n', E)
new = new.replace('\n', E)
once(old, new, 'makeChainSegments valid_from')

# 2) 判断逻辑：当前时间 − 替代时间 > 1 年 → 是，否则 → 否
old = """function partHasValidContract(code){
  const list = contractByPart[code] || [];
  return list.some(c=> c.date_of_document <= CONTRACT_TODAY && (!c.valid_to || c.valid_to >= CONTRACT_TODAY));
}""".replace('\n', E)
new = old + E + """/* 替代是否超过一年：当前时间（设计稿演示基准日 CONTRACT_TODAY） − 替代时间 > 1 年 → 是，否则 → 否 */
function isReplaceOverOneYear(validFrom){
  if(!validFrom) return '否';
  const [y,m,d] = validFrom.split('-').map(Number);
  const anniversary = new Date(y, m-1, d); anniversary.setFullYear(y + 1);
  const [ty,tm,td] = CONTRACT_TODAY.split('-').map(Number);
  return anniversary < new Date(ty, tm-1, td) ? '是' : '否';
}""".replace('\n', E)
once(old, new, 'isReplaceOverOneYear')

# 3) 行数据补齐两字段
old = """      const purchasable = partHasValidContract(latest) ? latest : '';
      seq++;""".replace('\n', E)
new = """      const purchasable = partHasValidContract(latest) ? latest : '';
      const validFrom = segments[Math.min(ni, segments.length - 1)].valid_from;
      seq++;""".replace('\n', E)
once(old, new, 'row validFrom')

old = """        new_material_code: latest,
        material_chain_segments: segments,""".replace('\n', E)
new = """        new_material_code: latest,
        valid_from: validFrom,
        is_over_one_year: isReplaceOverOneYear(validFrom),
        material_chain_segments: segments,""".replace('\n', E)
once(old, new, 'replaceData fields')

# 4) replaceDef：列定义与查询条件
old = """  isExtension:false, detailTitle:'替代链', idField:'material_code', scrollX:1480, noExport:true,""".replace('\n', E)
new = """  isExtension:false, detailTitle:'替代链', idField:'material_code', scrollX:1760, noExport:true,""".replace('\n', E)
once(old, new, 'replaceDef scrollX')

old = """    {title:'最新配件号', key:'new_material_code', dataIndex:'new_material_code', width:145, sorter:(a,b)=>a.new_material_code.localeCompare(b.new_material_code)},
    {title:'物料替代链', key:'material_chain', dataIndex:'material_chain_segments', width:560, render:'chain'},""".replace('\n', E)
new = """    {title:'最新配件号', key:'new_material_code', dataIndex:'new_material_code', width:145, sorter:(a,b)=>a.new_material_code.localeCompare(b.new_material_code)},
    {title:'替代时间', key:'valid_from', dataIndex:'valid_from', width:130, sorter:(a,b)=>String(a.valid_from).localeCompare(String(b.valid_from))},
    {title:'替代是否超过一年', key:'is_over_one_year', dataIndex:'is_over_one_year', width:150, render:'tag', colorMap:{'是':'orange','否':'default'}, sorter:(a,b)=>String(a.is_over_one_year).localeCompare(String(b.is_over_one_year))},
    {title:'物料替代链', key:'material_chain', dataIndex:'material_chain_segments', width:560, render:'chain'},""".replace('\n', E)
once(old, new, 'replaceDef columns')

old = """    {key:'newcode', label:'最新配件号', type:'input', field:'new_material_code', placeholder:'最新配件号'},
  ],
  detailExtra:""".replace('\n', E)
new = """    {key:'newcode', label:'最新配件号', type:'input', field:'new_material_code', placeholder:'最新配件号'},
    {key:'overyear', label:'替代是否超过一年', type:'select', field:'is_over_one_year', options:[{value:'是',label:'是'},{value:'否',label:'否'}]},
  ],
  detailExtra:""".replace('\n', E)
once(old, new, 'replaceDef filters')

assert s != orig
P.write_text(s, encoding='utf-8-sig', newline='')
print('WRITTEN', len(orig), '->', len(s))
