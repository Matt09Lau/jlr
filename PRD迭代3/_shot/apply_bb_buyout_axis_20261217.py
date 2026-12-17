# -*- coding: utf-8 -*-
"""Bridge Buy 买断周期改从计划当年(2026, fcBuyoutYears)起算，与 ATB 一致；
预计划弹窗两条提示合并为一条。同步双设计稿文件（保持 LF）。"""
import io

PATHS = [
    r'D:/数策/捷豹路虎项目/.workbuddy/vendor/template.html',
    r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html',
]

REPL = [
    # 1) BB 末年：fcLongFctYears -> fcBuyoutYears
    (
        'const fcBridgeYear = computed(()=> fcLongFctYears[Math.min(fcBridgeYearsN.value - 1, fcLongFctYears.length - 1)]);',
        'const fcBridgeYear = computed(()=> fcBuyoutYears[Math.min(fcBridgeYearsN.value - 1, fcBuyoutYears.length - 1)]);',
    ),
    # 2) BB 买断周期首年：2027 -> 2026
    (
        "const fcBridgeYearRange = computed(()=> fcLongFctYears[0] + ' ~ ' + fcBridgeYear.value);",
        "const fcBridgeYearRange = computed(()=> fcBuyoutYears[0] + ' ~ ' + fcBridgeYear.value);",
    ),
    # 3) BB 展示年份轴
    (
        '// 展示范围：从首年（2027）到买断年数对应的末年（含），之后年份不展示',
        '// 展示范围：从计划当年（2026）到买断年数对应的末年（含），与 All Time Buy 买断轴一致',
    ),
    (
        'const fcBridgeActiveYears = computed(()=> fcLongFctYears.slice(0, fcBridgeYearsN.value));',
        'const fcBridgeActiveYears = computed(()=> fcBuyoutYears.slice(0, fcBridgeYearsN.value));',
    ),
    # 4) BB 列 dataIndex 与高亮（买断轴）
    (
        "title:y, dataIndex:'y'+(fcLongFctYears.indexOf(y)+1), width:76, align:'right',",
        "title:y, dataIndex:'y'+(fcBuyoutYears.indexOf(y)+1), width:76, align:'right',",
    ),
    # 5) BB 明细行取数 key（两处）
    (
        "          const k = 'y' + (fcLongFctYears.indexOf(y) + 1);",
        "          const k = 'y' + (fcBuyoutYears.indexOf(y) + 1);",
    ),
    (
        "        const k = 'y' + (fcLongFctYears.indexOf(y) + 1);",
        "        const k = 'y' + (fcBuyoutYears.indexOf(y) + 1);",
    ),
    # 6) BB 买断年数下拉长度用买断轴
    (
        ':options="Array.from({length:fcLongFctYears.length},(_,k)=>k+1).map(n=>({value:n,label:n+\' 年\'}))"/>',
        ':options="Array.from({length:fcBuyoutYears.length},(_,k)=>k+1).map(n=>({value:n,label:n+\' 年\'}))"/>',
    ),
    # 7) 预计划两条提示合并为一条 info
    (
        ':message="fcPreDesc + \'。下方按配件维度逐年展示 10 年预测值，末列为 10 年预测合计；预计划仅用于供应商数据同步，不实际生成采购 / 调拨计划，不进入审批与执行流程。\'"/>\n'
        '                <a-alert type="warning" show-icon style="margin-bottom:12px;"\n'
        '                  message="生成时将同时产出两份预计划：① 按 10 年全周期生成的预计划；② 按 EOP 年份买断生成的预计划（买断区间为计划生成当年 ~ 停产年+9）。"/>',
        ':message="fcPreDesc + \'。生成时将同时产出两份预计划：① 按 10 年全周期生成的预计划；② 按 EOP 年份买断生成的预计划（买断区间为计划生成当年 ~ 停产年+9）。下方按配件维度逐年展示 10 年预测值，末列为 10 年预测合计；预计划仅用于供应商数据同步，不实际生成采购 / 调拨计划，不进入审批与执行流程。\'"/>',
    ),
]

for path in PATHS:
    s = io.open(path, encoding='utf-8', newline='').read()
    for i, (old, new) in enumerate(REPL, 1):
        cnt = s.count(old)
        if cnt != 1:
            raise SystemExit(f'[ABORT] {path} 替换#{i} 命中 {cnt} 次，预期 1 次:\n{old[:160]}')
        s = s.replace(old, new)
    io.open(path, 'w', encoding='utf-8', newline='\n').write(s)
    b = open(path, 'rb').read()
    print(f'[OK] {path} CRLF={b.count(bytes([13,10]))} LF={b.count(bytes([10]))}')
print('DONE')
