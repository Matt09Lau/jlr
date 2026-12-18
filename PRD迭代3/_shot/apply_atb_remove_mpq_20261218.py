# -*- coding: utf-8 -*-
"""ATB 去除 MPQ：列表列、计算详情参数区、计算入参与取整口径改为仅 MOQ。"""
import io, os

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PATHS = [
    os.path.join(BASE, '.workbuddy', 'vendor', 'template.html'),
    os.path.join(BASE, '前端设计稿', 'JLR_主数据前端设计稿.html'),
]

REPLACEMENTS = [
    # 1) 新增 ATB 专用 MOQ 取整函数（保留 BB / 参考零件原 polPackQty 不动）
    (
        "function polPackQty(net, mpq, moq){\n"
        "  const n = Math.max(0, Number(net) || 0);\n"
        "  const m = Number(mpq) || 1, o = Number(moq) || 1;\n"
        "  const pack = Math.ceil(n / m) * m;\n"
        "  return pack < o ? o : pack;\n"
        "}\n",
        "function polPackQty(net, mpq, moq){\n"
        "  const n = Math.max(0, Number(net) || 0);\n"
        "  const m = Number(mpq) || 1, o = Number(moq) || 1;\n"
        "  const pack = Math.ceil(n / m) * m;\n"
        "  return pack < o ? o : pack;\n"
        "}\n"
        "// ATB 按 PRD 口径只用 MOQ 取整：Q = ROUNDUP(N / MOQ, 0) × MOQ\n"
        "function polAtbQty(net, moq){\n"
        "  const n = Math.max(0, Number(net) || 0);\n"
        "  const o = Number(moq) || 1;\n"
        "  return Math.ceil(n / o) * o;\n"
        "}\n",
    ),
    # 2) ATB 计算注释与入参
    (
        "    // 计算过程：买断区间内逐年扣库存 → 汇总按 MOQ/MPQ 取整 → 差额摊回各年，保证逐年计划值之和＝汇总计划数量",
        "    // 计算过程：买断区间内逐年扣库存 → 汇总按 MOQ 取整 → 差额摊回各年，保证逐年计划值之和＝汇总计划数量",
    ),
    (
        "    const mpq = [10,20,25,50,100][i % 5];\n"
        "    const moq = [50,100,200,300][i % 4];\n"
        "    const plan = polPackQty(net, mpq, moq);",
        "    const moq = [50,100,200,300][i % 4];\n"
        "    const plan = polAtbQty(net, moq);",
    ),
    (
        "      expected_stock:stock, life_demand:life, net_demand:net, mpq, moq,",
        "      expected_stock:stock, life_demand:life, net_demand:net, moq,",
    ),
    # 3) 计算详情参数区去掉 MPQ
    (
        '          <a-descriptions-item label="MPQ">{{ atbDetailRow.mpq }}</a-descriptions-item>\n',
        '',
    ),
    # 4) ATB 列表去掉 MPQ 列（用「停产标记」列锁定 ATB 配置，避免误删 BB / 参考零件）
    (
        "          { title:'MPQ', key:'mpq', dataIndex:'mpq', width:80 },\n"
        "          { title:'停产标记', key:'eop_flag', dataIndex:'eop_flag', width:96 },",
        "          { title:'停产标记', key:'eop_flag', dataIndex:'eop_flag', width:96 },",
    ),
]

for path in PATHS:
    s = io.open(path, encoding='utf-8', newline='').read()
    for old, new in REPLACEMENTS:
        n = s.count(old)
        if n != 1:
            raise SystemExit(f'{os.path.basename(path)} 锚点命中 {n} 次: {old[:70]!r}')
        s = s.replace(old, new)
    io.open(path, 'w', encoding='utf-8', newline='').write(s)
    b = open(path, 'rb').read()
    if b.count(b'\r\n'):
        b = b.replace(b'\r\n', b'\n')
        open(path, 'wb').write(b)
    print('OK', os.path.basename(path))
print('ATB_REMOVE_MPQ_DONE')
