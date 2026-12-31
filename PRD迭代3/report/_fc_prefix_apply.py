# -*- coding: utf-8 -*-
"""只做「分仓」前缀 + 报表名「分仓级」前缀的定点替换（设计稿）"""
from pathlib import Path

P = Path(r'D:\数策\捷豹路虎项目\前端设计稿\JLR_主数据前端设计稿.html')
raw = P.read_bytes()
s = raw.decode('utf-8-sig')

REPL = [
    ('报表 · 库存短缺与过量预警', '报表 · 分仓级库存短缺与过量预警', 3),
    ('>库存短缺与过量预警</span>', '>分仓级库存短缺与过量预警</span>', 1),
    ("title:'库存短缺与过量预警'", "title:'分仓级库存短缺与过量预警'", 1),
    ("record.tag==='呆滞'?'sa-tag-dull':(record.tag==='过剩'?'sa-tag-part':'sa-tag-normal')",
     "record.tag==='分仓呆滞'?'sa-tag-dull':(record.tag==='分仓过剩'?'sa-tag-part':'sa-tag-normal')", 2),
    ('"tag": "呆滞"', '"tag": "分仓呆滞"', 1),
    ('"tag": "过剩"', '"tag": "分仓过剩"', 3),
    ("const saTagOptions = [{value:'正常',label:'正常'},{value:'呆滞',label:'呆滞'},{value:'过剩',label:'过剩'}];",
     "const saTagOptions = [{value:'正常',label:'正常'},{value:'分仓呆滞',label:'分仓呆滞'},{value:'分仓过剩',label:'分仓过剩'}];", 1),
    ("dull: uniq(r=>r.tag==='呆滞')", "dull: uniq(r=>r.tag==='分仓呆滞')", 1),
    ("part: uniq(r=>r.tag==='过剩')", "part: uniq(r=>r.tag==='分仓过剩')", 1),
    ('56 列库存短缺与过量预警明细', '56 列分仓级库存短缺与过量预警明细', 1),
]

for old, new, want in REPL:
    got = s.count(old)
    assert got == want, f'count mismatch: {got} != {want}: {old[:80]}'
    s = s.replace(old, new)

# 校验其余「呆滞/过剩」仅出现在字段名/说明/其他模块
out = s.encode('utf-8-sig')
assert out.count(b'\r\n') == raw.count(b'\r\n')
assert out.count(b'\n') == raw.count(b'\n')
P.write_bytes(out)
print('OK design updated, bytes', len(raw), '->', len(out))
