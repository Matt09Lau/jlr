#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""稀疏件详情口径修正：原始预测值可含小数，调整后预测值必须为整数（圆整后/人工调整后）。"""
import io, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FILES = [
    (os.path.join(ROOT, ".workbuddy", "vendor", "template.html"), "\n"),
    (os.path.join(ROOT, "前端设计稿", "JLR_主数据前端设计稿.html"), "\r\n"),
]

def rep(src, old, new, cnt=1, label=""):
    n = src.count(old)
    if n != cnt:
        raise AssertionError(f"{label}: 期望 {cnt} 处锚点，实际 {n} 处 -> {old[:110]!r}")
    return src.replace(old, new)

PATCHES = []

# 1) fcPlanOrig / 序列注释
PATCHES.append((
"""// 稀疏件（汇总值 < 20）演示序列：不执行圆整，原始预测值保留小数；生成计划时逐年向上取整为整数""",
"""// 稀疏件（汇总值 < 20）演示序列：原始预测值保留小数；调整后预测值为圆整后（或人工调整后）的整数""",
1, "sparse-comment"))

# 2) buildFcPrePlan：稀疏件「调整后预测值」＝圆整后的整数，与计划基准一致
PATCHES.append((
"""      // 汇总值 < 20 的稀疏件：原始/调整后预测值保留小数，生成计划时逐年向上取整
      const dec = fcSparseSeries(sparseIdx);
      calcOrig = fcSeriesObj(dec);
      calcRaw = fcSeriesObj(dec);
      raw = fcSeriesObj(fcSparsePlanBase(dec));""",
"""      // 汇总值 < 20 的稀疏件：原始预测值保留小数；调整后预测值为圆整后的整数
      const dec = fcSparseSeries(sparseIdx);
      calcOrig = fcSeriesObj(dec);
      raw = fcSeriesObj(fcSparsePlanBase(dec));
      calcRaw = raw;""",
1, "buildFcPrePlan-sparse"))

# 3) buildPoAtb：稀疏件「调整后预测值」＝圆整后的整数（区间外为 0）
PATCHES.append((
"      toIdx:toIdx, calcOrig: fcPlanOrig(dec ? fcSeriesObj(dec) : src, toIdx), calcRaw: dec ? fcPlanOrig(fcSeriesObj(dec), toIdx) : raw, calcPlanBase:raw, calcSparse:!!dec, calcStep:step, calcAlloc:alloc, calcFinal:final,",
"      toIdx:toIdx, calcOrig: fcPlanOrig(dec ? fcSeriesObj(dec) : src, toIdx), calcRaw: dec ? fcPlanOrig(fcSeriesObj(fcSparsePlanBase(dec)), toIdx) : raw, calcPlanBase:raw, calcSparse:!!dec, calcStep:step, calcAlloc:alloc, calcFinal:final,",
1, "buildPoAtb-calcRaw"))

# 4) 生成预计划：调整后预测值一律为整数（圆整后或人工调整后）
PATCHES.append((
"          calcOrig: orig, calcRaw: dec ? orig : raw, calcPlanBase:raw, calcSparse:dec, calcStep:c.step,",
"          calcOrig: orig, calcRaw: raw, calcPlanBase:raw, calcSparse:dec, calcStep:c.step,",
1, "fcPreGenerate-calcRaw"))

# 5) 预计划详情表：去掉「生成计划取整」行（调整后预测值即圆整后整数）
PATCHES.append((
"""      const rows = [
        line('原始预测值', r.calcOrig || r.calcRaw),
        line('调整后预测值', r.calcRaw),
        line('生成计划取整', r.calcPlanBase || r.calcRaw),
        line('扣减库存后', r.calcStep),
      ];""",
"""      const rows = [
        line('原始预测值', r.calcOrig || r.calcRaw),
        line('调整后预测值', r.calcRaw),
        line('扣减库存后', r.calcStep),
      ];""",
1, "preDetailRows"))

# 6) ATB 详情表：同上
PATCHES.append((
"""      return [
        line('原始预测值', r.calcOrig || r.calcRaw),
        line('调整后预测值', r.calcRaw),
        line('生成计划取整', r.calcPlanBase || r.calcRaw),
        line('扣减库存后', r.calcStep),
        line('取整差额分摊', r.calcAlloc),
        line('All Time Buy 各年计划值', r.calcFinal),
      ];""",
"""      return [
        line('原始预测值', r.calcOrig || r.calcRaw),
        line('调整后预测值', r.calcRaw),
        line('扣减库存后', r.calcStep),
        line('取整差额分摊', r.calcAlloc),
        line('All Time Buy 各年计划值', r.calcFinal),
      ];""",
1, "atbDetailRows"))

# 7) 预计划 EOP 模式：调整后预测值取整数计划基准
PATCHES.append((
"        const adj = {}; fcLongKeys.forEach(function(k,i){ adj[k] = i<=toIdx ? (Number((r.calcRaw||{})[k])||0) : 0; });",
"        const adj = {}; fcLongKeys.forEach(function(k,i){ adj[k] = i<=toIdx ? Math.max(0, Math.round(Number(base[k])||0)) : 0; });",
1, "prePlanRows-eop-adj"))

# 8) 稀疏件提示文案：明确调整后预测值为整数
PATCHES.append((
'          message="汇总值小于 20 的稀疏件未执行圆整：原始预测值保留小数；生成计划时逐年向上取整为整数后再扣减库存、分摊差额。" />',
'          message="汇总值小于 20 的稀疏件未执行圆整：原始预测值保留小数；调整后预测值为圆整后（或人工调整后）的整数，后续扣减库存、分摊差额均基于该整数计算。" />',
1, "preDetail-alert"))
PATCHES.append((
'          message="汇总值小于 20 的稀疏件未执行圆整：原始预测值保留小数；生成计划时逐年向上取整为整数后再扣减库存、按 MOQ 取整并分摊差额。" />',
'          message="汇总值小于 20 的稀疏件未执行圆整：原始预测值保留小数；调整后预测值为圆整后（或人工调整后）的整数，后续扣减库存、按 MOQ 取整并分摊差额均基于该整数计算。" />',
1, "atbDetail-alert"))


def main():
    for path, eol in FILES:
        raw = open(path, "r", encoding="utf-8", newline="").read()
        src = raw.replace("\r\n", "\n")
        for old, new, cnt, label in PATCHES:
            src = rep(src, old, new, cnt, label)
        out = src.replace("\n", eol)
        with io.open(path, "w", encoding="utf-8", newline="") as f:
            f.write(out)
        print("patched", os.path.relpath(path, ROOT), "eol=", repr(eol), "lines=", out.count("\n"))

if __name__ == "__main__":
    main()
