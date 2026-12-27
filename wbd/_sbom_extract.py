# -*- coding: utf-8 -*-
"""从 Excel 另存后的 SBOM 源表提取展开后的 22 字段明细（TSV），供 spec.mjs 读取。"""
import os
import openpyxl

SRC = r"D:\数策\捷豹路虎项目\wbd\_sbom_src.xlsx"
MAT_DIR = r"D:\数策\捷豹路虎项目\.sheet-materials\20261227_123250"
OUT = os.path.join(MAT_DIR, "sbom_rows.tsv")
os.makedirs(MAT_DIR, exist_ok=True)

wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
sh = wb["Service BoM Working"]

VEHICLES = ["550", "551", "260", "540", "760"]
VIN_COL = {"550": 24, "551": 26, "260": 28, "760": 30, "540": 32}
MY_COLS = ["15MY", "17MY", "18MY", "19MY", "20MY", "21MY", "22MY",
           "23MY", "24MY", "25MY", "26MY", "27MY"]

# 第3行/第6行解析：列号(1-based) -> [(车型, 年款列表)]
COL_MAP = {
    39: [("760", [21]), ("260", [21])],                       # AM: 760/260 21MY
    40: [("260", [21])],                                      # AN: 260 21MY
    41: [("260", [21])],                                      # AO: 260 21MY
    42: [("760", [21]), ("260", [21])],                       # AP: 760/260 21MY
    43: [("760", [21]), ("260", [21])],                       # AQ: 760/260 21MY
    44: [("760", [21]), ("260", [21])],                       # AR: 760/260 21MY
    45: [("550", [19]), ("540", [18])],                       # AS: 55019RC/540 18MY
    46: [("551", [20]), ("550", [21])],                       # AT: 551 20MY/550 21MY
    47: [("550", [22]), ("551", [21]), ("540", [21])],        # AU: 550 22MY/551/540 21MY
    48: [("540", [21])],                                      # AV: 540 21MY
    49: [("550", [21]), ("551", [21])],                       # AW: L550 21MY /551 21
    50: [("551", [22]), ("540", [23])],                       # AX: 551 22MY/540 23MY
    51: [("540", [23])],                                      # AY: X540 23MY
    52: [("551", [22])],                                      # AZ: 551 22MY
    53: [("550", [23, 24, 25]), ("551", [23, 24, 25, 26]),
         ("540", [24])],                                      # BA: D8(第6行) + 540 24MY
    54: [("550", [23, 24, 25]), ("551", [23, 24, 25, 26])],   # BB: D8 23MY上
    55: [("550", [23, 24, 25])],                              # BC: 550 23MY + 第6行
    56: [("760", [23, 24, 25]), ("260", [23, 24, 25])],       # BD: D7(第6行)
    57: [("760", [23, 24, 25]), ("260", [23, 24, 25])],       # BE: D7A JV 23MY上
}


def clean(v):
    if v is None:
        return ""
    s = str(v).replace("\r", " ").replace("\n", " ").replace("\t", " ").strip()
    return "" if s.lower() == "none" else s


rows = list(sh.iter_rows(min_row=8, max_row=688, min_col=1, max_col=57, values_only=True))
assert len(rows) == 681, len(rows)

out_lines = []
stats = {"by_vehicle": {}, "by_mat": {"28": 0, "02": 0}, "multi_parent": 0}
for row in rows:
    def cell(col):
        return clean(row[col - 1])

    eng = cell(2)
    c_val = cell(3)
    d_val = cell(4)
    desc = cell(5)
    desc_cn = cell(6)
    cls = cell(9)
    parent_raw = cell(11)
    parent = parent_raw.split("/")[0].strip()
    if "/" in parent_raw:
        stats["multi_parent"] += 1
    plant = cell(20)
    base_val = cell(37)
    mats = []
    if c_val:
        mats.append(("28" + c_val, "28"))
    if d_val:
        mats.append(("02" + d_val, "02"))

    for veh in VEHICLES:
        hit = False
        my_set = set()
        for c in range(39, 58):
            if clean(row[c - 1]) != "Y":
                continue
            for v_name, years in COL_MAP[c]:
                if v_name != veh:
                    continue
                hit = True
                for yy in years:
                    my_set.add("%dMY" % yy)
        if not hit:
            continue
        vin = cell(VIN_COL[veh])
        for mat, prefix in mats:
            cells = [veh, eng, mat, desc, desc_cn, cls, parent, vin]
            for my in MY_COLS:
                if my == "22MY":
                    cells.append("")
                else:
                    cells.append("Y" if my in my_set else "")
            cells += [plant, base_val]
            out_lines.append("\t".join(cells))
            stats["by_vehicle"][veh] = stats["by_vehicle"].get(veh, 0) + 1
            stats["by_mat"][prefix] += 1

with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(out_lines) + "\n")

print("rows:", len(out_lines), "| cols:", 22)
print("by_vehicle:", stats["by_vehicle"])
print("by_mat:", stats["by_mat"], "| multi_parent_src_rows:", stats["multi_parent"])
print("out:", OUT)
