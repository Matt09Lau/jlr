#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""预计划 / All Time Buy 详情弹窗：汇总值 < 20 稀疏件原始预测值保留小数，生成计划时逐年取整为整数。"""
import io, os, sys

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

# 1) fcPlanOrig 保留小数 + 稀疏件演示序列与取整工具
PATCHES.append((
"""function fcPlanOrig(src, toIdx){
  const s = (src && (src._orig || src.calcOrig)) || src || {};
  const o = {};
  fcLongKeys.forEach(function(k,i){
    o[k] = (toIdx !== undefined && i > toIdx) ? 0 : Math.max(0, Math.round(Number(s[k])||0));
  });
  return o;
}
""",
"""function fcPlanOrig(src, toIdx){
  const s = (src && (src._orig || src.calcOrig)) || src || {};
  const o = {};
  fcLongKeys.forEach(function(k,i){
    // 汇总值 < 20 的稀疏件未执行圆整：原始预测值保留 2 位小数，不强制取整
    o[k] = (toIdx !== undefined && i > toIdx) ? 0 : Math.max(0, Math.round((Number(s[k])||0)*100)/100);
  });
  return o;
}
// 稀疏件（汇总值 < 20）演示序列：不执行圆整，原始预测值保留小数；生成计划时逐年向上取整为整数
const FC_SPARSE_DEC = [
  [1.20, 0.80, 1.50, 0.60, 2.40, 1.30, 0.40, 0.70, 0.50, 0.30], // 合计 9.70 < 20
  [2.30, 1.60, 1.10, 0.90, 0.70, 0.50, 0.40, 0.30, 0.20, 0.10], // 合计 8.10 < 20
  [0.60, 0.90, 1.40, 1.80, 1.20, 0.70, 0.50, 0.30, 0.20, 0.10], // 合计 7.70 < 20
];
function fcSparseSeries(idx){ return (FC_SPARSE_DEC[idx % FC_SPARSE_DEC.length] || []).slice(); }
function fcSparsePlanBase(dec){ return dec.map(function(v){ return Math.ceil(Number(v)||0); }); }
function fcSeriesObj(arr){ const o = {}; fcLongKeys.forEach(function(k,i){ o[k] = Number(arr[i]) || 0; }); return o; }
""", 1, "fcPlanOrig"))

# 2) buildFcPrePlan：3 条稀疏件小数案例
PATCHES.append((
"""  for(let i=0;i<12;i++){
    const src = fcLongData[i % fcLongData.length];
    const raw = {}; fcLongKeys.forEach(k=> raw[k] = Math.max(0, Math.round(Number(src[k])||0)));
    const life = fcLongKeys.reduce((a,k)=> a+raw[k],0);
""",
"""  for(let i=0;i<12;i++){
    const src = fcLongData[i % fcLongData.length];
    const sparseIdx = [0, 3, 7].indexOf(i);
    let raw, calcOrig, calcRaw;
    if(sparseIdx >= 0){
      // 汇总值 < 20 的稀疏件：原始/调整后预测值保留小数，生成计划时逐年向上取整
      const dec = fcSparseSeries(sparseIdx);
      calcOrig = fcSeriesObj(dec);
      calcRaw = fcSeriesObj(dec);
      raw = fcSeriesObj(fcSparsePlanBase(dec));
    } else {
      raw = {}; fcLongKeys.forEach(k=> raw[k] = Math.max(0, Math.round(Number(src[k])||0)));
      calcOrig = fcPlanOrig(src);
      calcRaw = raw;
    }
    const life = fcLongKeys.reduce((a,k)=> a+raw[k],0);
""", 1, "buildFcPrePlan-head"))

PATCHES.append((
"      calcOrig: fcPlanOrig(src), calcRaw:raw, calcStep:c.step,",
"      calcOrig: calcOrig, calcRaw:calcRaw, calcPlanBase:raw, calcSparse:sparseIdx>=0, calcStep:c.step,",
1, "buildFcPrePlan-push"))

# 3) buildPoAtb：3 条稀疏件小数案例，列表与计划值仍为整数
PATCHES.append((
"""    const toIdx = poAtbBuyoutToIdx(eopYear);
    // 全生命周期累计需求＝买断区间内的预测需求合计（区间外年份不计入）
    let life = 0;
    for(let k=0;k<=toIdx;k++) life += Number(src['y'+(k+1)]) || 0;
    life = Math.round(life);
""",
"""    const toIdx = poAtbBuyoutToIdx(eopYear);
    const sparseIdx = [0, 4, 9].indexOf(i);
    const dec = sparseIdx >= 0 ? fcSparseSeries(sparseIdx) : null;
    const intBase = dec ? fcSparsePlanBase(dec) : fcLongKeys.map(function(k){ return Math.max(0, Math.round(Number(src[k])||0)); });
    // 全生命周期累计需求＝买断区间内的预测需求合计（区间外年份不计入；小数按生成计划取整后计）
    let life = 0;
    for(let k=0;k<=toIdx;k++) life += Number(intBase[k]) || 0;
    life = Math.round(life);
""", 1, "buildPoAtb-head"))

PATCHES.append((
"""      // 列表「第 X 年预测值」＝一次买断预测原始值，逐年均有值（买断区间外的年份同样展示）
      const fv = Math.max(0, Math.round(Number(src[k])||0));
""",
"""      // 列表「第 X 年预测值」＝生成计划取整后的整数预测值，逐年均有值（买断区间外的年份同样展示）
      const fv = Math.max(0, Number(intBase[ki]) || 0);
""", 1, "buildPoAtb-fv"))

PATCHES.append((
"      toIdx:toIdx, calcOrig: fcPlanOrig(src, toIdx), calcRaw:raw, calcStep:step, calcAlloc:alloc, calcFinal:final,",
"      toIdx:toIdx, calcOrig: fcPlanOrig(dec ? fcSeriesObj(dec) : src, toIdx), calcRaw: dec ? fcPlanOrig(fcSeriesObj(dec), toIdx) : raw, calcPlanBase:raw, calcSparse:!!dec, calcStep:step, calcAlloc:alloc, calcFinal:final,",
1, "buildPoAtb-push"))

# 4) 生成预计划：源含小数时保留原始小数，计划基准取整数
PATCHES.append((
"""        const raw = {}; fcLongKeys.forEach(k=> raw[k] = Math.max(0, Math.round(Number(r[k])||0)));
        const total = fcLongKeys.reduce((a,k)=> a+raw[k],0);
""",
"""        const orig = fcPlanOrig(r);
        const dec = fcLongKeys.some(k=> !Number.isInteger(Number(orig[k])||0));
        const raw = {}; fcLongKeys.forEach(k=> raw[k] = Math.max(0, Math.round(Number(orig[k])||0)));
        const total = fcLongKeys.reduce((a,k)=> a+raw[k],0);
""", 1, "fcPreGenerate-raw"))

PATCHES.append((
"          calcOrig: fcPlanOrig(r), calcRaw:raw, calcStep:c.step,",
"          calcOrig: orig, calcRaw: dec ? orig : raw, calcPlanBase:raw, calcSparse:dec, calcStep:c.step,",
1, "fcPreGenerate-push"))

# 5) 预计划详情表：新增「生成计划取整」行
PATCHES.append((
"""      const rows = [
        line('原始预测值', r.calcOrig || r.calcRaw),
        line('调整后预测值', r.calcRaw),
        line('扣减库存后', r.calcStep),
      ];
""",
"""      const rows = [
        line('原始预测值', r.calcOrig || r.calcRaw),
        line('调整后预测值', r.calcRaw),
        line('生成计划取整', r.calcPlanBase || r.calcRaw),
        line('扣减库存后', r.calcStep),
      ];
""", 1, "preDetailRows"))

# 6) ATB 详情表：新增「生成计划取整」行
PATCHES.append((
"""      return [
        line('原始预测值', r.calcOrig || r.calcRaw),
        line('调整后预测值', r.calcRaw),
        line('扣减库存后', r.calcStep),
        line('取整差额分摊', r.calcAlloc),
        line('All Time Buy 各年计划值', r.calcFinal),
      ];
""",
"""      return [
        line('原始预测值', r.calcOrig || r.calcRaw),
        line('调整后预测值', r.calcRaw),
        line('生成计划取整', r.calcPlanBase || r.calcRaw),
        line('扣减库存后', r.calcStep),
        line('取整差额分摊', r.calcAlloc),
        line('All Time Buy 各年计划值', r.calcFinal),
      ];
""", 1, "atbDetailRows"))

# 7) 预计划 EOP 模式：整数计划基准与小数原始/调整后预测值分离
PATCHES.append((
"""        const raw = {}; fcLongKeys.forEach(function(k){ raw[k] = Math.max(0, Math.round(Number((r.calcRaw||{})[k])||0)); });
        const c = fcPreCalc(raw, r.expected_stock, r.moq, toIdx);
        let life = 0; fcLongKeys.forEach(function(k,i){ if(i<=toIdx) life += raw[k]; });
        return Object.assign({}, r, {
          toIdx:toIdx, eop_year:r.eop_year, buyout_interval:poAtbBuyoutInterval(r.eop_year),
          life_demand:life, deducted_qty:c.deducted_qty, plan_qty:c.plan_qty, diff_qty:c.diff_qty,
          calc_strategy:c.calc_strategy, calcOrig: fcPlanOrig(r, toIdx), calcRaw:raw, calcStep:c.step,
        }, c.final);
""",
"""        const base = r.calcPlanBase || r.calcRaw || {};
        const raw = {}; fcLongKeys.forEach(function(k,i){ raw[k] = i<=toIdx ? Math.max(0, Math.round(Number(base[k])||0)) : 0; });
        const c = fcPreCalc(raw, r.expected_stock, r.moq, toIdx);
        let life = 0; fcLongKeys.forEach(function(k,i){ if(i<=toIdx) life += raw[k]; });
        const adj = {}; fcLongKeys.forEach(function(k,i){ adj[k] = i<=toIdx ? (Number((r.calcRaw||{})[k])||0) : 0; });
        return Object.assign({}, r, {
          toIdx:toIdx, eop_year:r.eop_year, buyout_interval:poAtbBuyoutInterval(r.eop_year),
          life_demand:life, deducted_qty:c.deducted_qty, plan_qty:c.plan_qty, diff_qty:c.diff_qty,
          calc_strategy:c.calc_strategy, calcOrig: fcPlanOrig(r, toIdx), calcRaw:adj, calcPlanBase:raw, calcStep:c.step,
        }, c.final);
""", 1, "prePlanRows-eop"))

# 8) 两个详情弹窗增加稀疏件口径提示
PATCHES.append((
"""        </a-descriptions>
        <a-table :columns="preDetailCols" :data-source="preDetailRows" row-key="label" size="small" :pagination="false" bordered>
""",
"""        </a-descriptions>
        <a-alert v-if="preDetailRow.calcSparse" type="info" show-icon style="margin-bottom:10px;"
          message="汇总值小于 20 的稀疏件未执行圆整：原始预测值保留小数；生成计划时逐年向上取整为整数后再扣减库存、分摊差额。" />
        <a-table :columns="preDetailCols" :data-source="preDetailRows" row-key="label" size="small" :pagination="false" bordered>
""", 1, "preDetail-alert"))

PATCHES.append((
"""        </a-descriptions>
        <a-table :columns="atbDetailCols" :data-source="atbDetailRows" row-key="label" size="small" :pagination="false" bordered>
""",
"""        </a-descriptions>
        <a-alert v-if="atbDetailRow.calcSparse" type="info" show-icon style="margin-bottom:10px;"
          message="汇总值小于 20 的稀疏件未执行圆整：原始预测值保留小数；生成计划时逐年向上取整为整数后再扣减库存、按 MOQ 取整并分摊差额。" />
        <a-table :columns="atbDetailCols" :data-source="atbDetailRows" row-key="label" size="small" :pagination="false" bordered>
""", 1, "atbDetail-alert"))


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
