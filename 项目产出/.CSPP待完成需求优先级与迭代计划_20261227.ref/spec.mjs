import { readFileSync } from "node:fs";

const DATA = "D:/数策/捷豹路虎项目/.sheet-materials/20261227_182338/plan_data.json";
const d = JSON.parse(readFileSync(DATA, "utf8"));
const periodOf = Object.fromEntries(d.iterations.map(x => [x.id, `${x.start} ~ ${x.end}`]));

const styles = {
  title: { bold: true, size: 14, color: "#1F3864", fill: "#D9E2F3", align: "center", valign: "center" },
  th: { bold: true, fill: "#4472C4", color: "#FFFFFF", align: "center", valign: "center", border: "thin" },
  td: { align: "left", valign: "center", wrap: true, border: "thin" },
  ctr: { align: "center", valign: "center", border: "thin" },
  num: { align: "right", valign: "center", border: "thin" },
  pct: { align: "center", valign: "center", format: "0%", border: "thin" },
  date: { align: "center", valign: "center", format: "yyyy-mm-dd", border: "thin" },
  total: { bold: true, fill: "#D9E2F3", color: "#1F3864", align: "center", valign: "center", border: "thin" },
  totalNum: { bold: true, fill: "#D9E2F3", color: "#1F3864", align: "right", valign: "center", border: "thin" },
  totalPct: { bold: true, fill: "#D9E2F3", color: "#1F3864", align: "center", valign: "center", format: "0%", border: "thin" }
};

// ============ Sheet 1: 迭代总览 ============
const ovHeader = ["迭代", "开始日期", "结束日期", "阶段目标", "计划项数", "刘时超(人日)", "刘杨(人日)", "合计人日", "负荷率", "里程碑与说明"];
const ovRows = [
  [{ v: "CSPP 待完成需求迭代计划总览（2026/12/28 起，2周一迭代，出需求2人）", style: "title" }],
  ovHeader.map(h => ({ v: h, style: "th" }))
];
d.iterations.forEach((it, i) => {
  const r = 3 + i;
  ovRows.push([
    { v: it.id, style: "ctr" },
    { d: it.start, style: "date" },
    { d: it.end, style: "date" },
    { v: it.goal, style: "td" },
    { f: `=COUNTIF(需求计划!H:H,A${r})`, style: "ctr" },
    { f: `=SUMIFS(需求计划!K:K,需求计划!H:H,A${r},需求计划!J:J,"刘时超")+SUMIFS(需求计划!K:K,需求计划!H:H,A${r},需求计划!J:J,"刘时超、刘杨")/2`, style: "num" },
    { f: `=SUMIFS(需求计划!K:K,需求计划!H:H,A${r},需求计划!J:J,"刘杨")+SUMIFS(需求计划!K:K,需求计划!H:H,A${r},需求计划!J:J,"刘时超、刘杨")/2`, style: "num" },
    { f: `=F${r}+G${r}`, style: "num" },
    { f: `=IF(OR(H${r}="",H${r}=0),"",H${r}/20)`, style: "pct" },
    { v: `${it.milestone}；${it.note}`, style: "td" }
  ]);
});
ovRows.push([
  { v: "合计", style: "total" },
  { v: null, style: "total" },
  { v: null, style: "total" },
  { v: "迭代9–18，共10个迭代（待决策池P46不计入）", style: "total" },
  { f: "=SUM(E3:E12)", style: "total" },
  { f: "=SUM(F3:F12)", style: "totalNum" },
  { f: "=SUM(G3:G12)", style: "totalNum" },
  { f: "=SUM(H3:H12)", style: "totalNum" },
  { f: `=IF(OR(H13="",H13=0),"",H13/200)`, style: "totalPct" },
  { v: "容量口径：2人×10工作日/迭代=20人日；每迭代负荷率建议≤80%，迭代9–10报表冲刺允许90%", style: "total" }
]);

// ============ Sheet 2: 需求计划 ============
const plHeader = ["编号", "优先级", "类别", "需求/事项名称", "需求要点", "来源", "合并说明", "归属迭代", "迭代周期", "负责人", "预计人日", "交付物/验收标准", "依赖与备注"];
const plRows = [plHeader.map(h => ({ v: h, style: "th" }))];
d.rows.forEach(r => {
  plRows.push([
    { v: r.id, style: "ctr" },
    { v: r.pri, style: "ctr" },
    { v: r.cat, style: "ctr" },
    { v: r.name, style: "td" },
    { v: r.summary, style: "td" },
    { v: r.source, style: "td" },
    { v: r.merge, style: "td" },
    { v: r.iter, style: "ctr" },
    { v: periodOf[r.iter] || "—", style: "ctr" },
    { v: r.owner, style: "ctr" },
    { v: r.days, style: "num" },
    { v: r.deliverable, style: "td" },
    { v: r.note, style: "td" }
  ]);
});
const lastPl = plRows.length;

// ============ Sheet 3: 口径与合并说明 ============
const ntHeader = ["类别", "项目", "说明", "影响/处理"];
const ntRows = [
  [{ v: "口径、合并与排期说明", style: "title" }],
  ntHeader.map(h => ({ v: h, style: "th" })),
  ...d.notes.map(n => [
    { v: n[0], style: "ctr" },
    { v: n[1], style: "ctr" },
    { v: n[2], style: "td" },
    { v: n[3], style: "td" }
  ])
];

export default {
  sheets: [
    {
      name: "迭代总览",
      styles,
      rows: ovRows,
      merges: ["A1:J1"],
      freeze: { rows: 2, cols: 1 },
      filter: "A2:J12",
      columns: { A: 11, B: 13, C: 13, D: 40, E: 10, F: 13, G: 13, H: 11, I: 10, J: 58 },
      conditionalFormats: [
        { range: "I3:I12", op: ">=", value: 0.9, style: { fill: "#FCE4D6", color: "#C55A11", bold: true } }
      ]
    },
    {
      name: "需求计划",
      styles,
      rows: plRows,
      freeze: { rows: 1, cols: 4 },
      filter: `A1:M${lastPl}`,
      columns: { A: 8, B: 9, C: 14, D: 30, E: 46, F: 30, G: 40, H: 11, I: 20, J: 14, K: 10, L: 28, M: 38 },
      validations: [
        { range: `B2:B${lastPl}`, list: ["P0", "P1", "P2", "P3", "待决策"] },
        { range: `H2:H${lastPl}`, list: [...d.iterations.map(x => x.id), "待决策池"] },
        { range: `J2:J${lastPl}`, list: ["刘时超", "刘杨", "刘时超、刘杨", "待定"] }
      ],
      conditionalFormats: [
        { range: `B2:B${lastPl}`, op: "==", value: "P0", style: { fill: "#D9E2F3", color: "#2F5597", bold: true } },
        { range: `B2:B${lastPl}`, op: "==", value: "P1", style: { fill: "#FCE4D6", color: "#C55A11", bold: true } },
        { range: `H2:H${lastPl}`, op: "==", value: "迭代9", style: { fill: "#EDF2FB", color: "#2F5597", bold: true } },
        { range: `H2:H${lastPl}`, op: "==", value: "迭代10", style: { fill: "#EDF2FB", color: "#2F5597", bold: true } }
      ]
    },
    {
      name: "口径与合并说明",
      styles,
      rows: ntRows,
      merges: ["A1:D1"],
      freeze: { rows: 2, cols: 1 },
      filter: `A2:D${ntRows.length}`,
      columns: { A: 14, B: 18, C: 64, D: 56 }
    }
  ]
};
