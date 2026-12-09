# -*- coding: utf-8 -*-
"""生成 CSPP 全量权限项清单 Excel（页面级 + 操作级，3 角色勾选列）。标准库实现。"""
import zipfile, os, json, datetime
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROLES = ['库存控制高级经理', '计划经理', '计划员']
OUT = os.path.join(ROOT, '项目产出', 'CSPP权限项清单_3角色勾选.xlsx')

S1_HEAD = ['序号', '一级模块', '上级菜单', '页面', '权限项', '权限类型', '权限编码'] + ROLES
S2_HEAD = ['序号', '一级模块', '上级菜单', '页面', '权限项数', '权限项清单']
S3_HEAD = ['项目', '说明']


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def col(n):
    s = ''
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def cell(ref, val, st, numeric=False):
    if numeric:
        return '<c r="%s" s="%d"><v>%s</v></c>' % (ref, st, val)
    return '<c r="%s" s="%d" t="inlineStr"><is><t xml:space="preserve">%s</t></is></c>' % (ref, st, esc(val))


def sheet_xml(headers, rows, widths, center_cols=(), tick_cols=(), num_cols=()):
    ncol = len(headers)
    out = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
           '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
           '<dimension ref="A1:%s%d"/>' % (col(ncol), len(rows) + 1),
           '<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>',
           '<sheetFormatPr defaultRowHeight="15"/>',
           '<cols>' + ''.join('<col min="%d" max="%d" width="%s" customWidth="1"/>' % (i + 1, i + 1, w) for i, w in enumerate(widths)) + '</cols>',
           '<sheetData>']
    out.append('<row r="1" ht="30" customHeight="1">' + ''.join(cell('%s1' % col(j + 1), h, 1) for j, h in enumerate(headers)) + '</row>')
    for i, row in enumerate(rows):
        rn = i + 2
        cs = []
        for j, v in enumerate(row):
            st = 2 if i % 2 == 0 else 3
            if (j + 1) in center_cols:
                st = 5 if (j + 1) not in tick_cols else 4
            cs.append(cell('%s%d' % (col(j + 1), rn), v, st, numeric=(j + 1) in num_cols))
        out.append('<row r="%d" ht="20" customHeight="1">%s</row>' % (rn, ''.join(cs)))
    out.append('</sheetData><autoFilter ref="A1:%s%d"/></worksheet>' % (col(ncol), len(rows) + 1))
    return ''.join(out)


data = json.load(open(os.path.join(ROOT, 'wbd', '_perm_rows.json'), encoding='utf-8'))
rows_src, pages_src = data['rows'], data['pages']

s1 = []
for i, r in enumerate(rows_src, 1):
    s1.append([i, r['module'], r['chain'], r['page'], r['perm'], r['ptype'], r['code'], '√', '√', '√'])

s2 = []
for i, p in enumerate(pages_src, 1):
    s2.append([i, p['module'], p['chain'], p['page'], p['count'], p['perms']])

s3 = [
    ['数据来源', 'CSPP UAT 环境「管理中心 → 角色与权限 → 角色管理 → 资源访问权限」权限树（管理员账号，2026-12-09 导出）'],
    ['抓取口径', '以权限树节点为基准：一级模块 / 上级菜单（多层菜单逐级拼接）/ 页面 / 页面下的页面访问与操作按钮、服务动作'],
    ['权限类型', '页面访问＝菜单/页面本身；操作-按钮＝界面按钮类动作（VIEW_ACTION）；操作-服务＝后端服务类动作（SERVER_ACTION）'],
    ['权限编码', '取自系统 action 编码；页面级为菜单编码（MenuuiMenu…），按钮级为 uiView… / uiServer… / 具体服务名'],
    ['同名权限项', '同一页面存在两个同名按钮时（如「新增」「新增1」），按系统实际配置分别列出，编码可区分'],
    ['未挂载菜单行', '上级菜单标注「（未挂载菜单）」的行，为系统内已配置动作但未挂载到左侧菜单的页面'],
    ['勾选列', '三列角色全部按「√」预置，可直接作为角色授权清单使用；按实际授权差异删改对应单元格即可'],
    ['未覆盖内容', '字段权限、数据权限（行级）不在本清单范围，属「字段权限」「数据权限」两个页签单独配置'],
    ['统计数据', '权限项合计 %d 行，覆盖页面 %d 个、一级模块 %d 个' % (len(s1), len(s2), len(set(r['module'] for r in rows_src)))],
]

sheets = [
    ('权限项清单', sheet_xml(S1_HEAD, s1, [6, 14, 40, 22, 22, 11, 42, 12, 10, 8], center_cols=(1, 6, 8, 9, 10), tick_cols=(8, 9, 10), num_cols=(1,))),
    ('页面权限汇总', sheet_xml(S2_HEAD, s2, [6, 14, 44, 24, 10, 70], center_cols=(1, 5), num_cols=(1, 5))),
    ('口径说明', sheet_xml(S3_HEAD, s3, [14, 110], center_cols=())),
]

content_types = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
                 '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
                 '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
                 '<Default Extension="xml" ContentType="application/xml"/>',
                 '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
                 '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>']
for i in range(len(sheets)):
    content_types.append('<Override PartName="/xl/worksheets/sheet%d.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' % (i + 1))
content_types.append('</Types>')

rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>'''

wb = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
      '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>']
for i, (name, _) in enumerate(sheets):
    wb.append('<sheet name="%s" sheetId="%d" r:id="rId%d"/>' % (name, i + 1, i + 1))
wb.append('</sheets></workbook>')

wbrels = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
          '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
for i in range(len(sheets)):
    wbrels.append('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet%d.xml"/>' % (i + 1, i + 1))
wbrels.append('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>' % (len(sheets) + 1))
wbrels.append('</Relationships>')

styles = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<fonts count="3">
<font><sz val="11"/><name val="微软雅黑"/></font>
<font><b/><color rgb="FFFFFFFF"/><sz val="11"/><name val="微软雅黑"/></font>
<font><b/><sz val="11"/><name val="微软雅黑"/></font>
</fonts>
<fills count="5">
<fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FF4472C4"/><bgColor indexed="64"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFF7F9FC"/><bgColor indexed="64"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFE2F0D9"/><bgColor indexed="64"/></patternFill></fill>
</fills>
<borders count="2"><border><left/><right/><top/><bottom/><diagonal/></border>
<border><left style="thin"><color rgb="FF9BB0CC"/></left><right style="thin"><color rgb="FF9BB0CC"/></right><top style="thin"><color rgb="FF9BB0CC"/></top><bottom style="thin"><color rgb="FF9BB0CC"/></bottom><diagonal/></border></borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="6">
<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
<xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>
<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>
<xf numFmtId="0" fontId="0" fillId="3" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>
<xf numFmtId="0" fontId="2" fillId="4" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>'''

with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', ''.join(content_types))
    z.writestr('_rels/.rels', rels)
    z.writestr('xl/workbook.xml', ''.join(wb))
    z.writestr('xl/_rels/workbook.xml.rels', ''.join(wbrels))
    for i, (_, xml) in enumerate(sheets):
        z.writestr('xl/worksheets/sheet%d.xml' % (i + 1), xml)
    z.writestr('xl/styles.xml', styles)

with zipfile.ZipFile(OUT) as z:
    for n in z.namelist():
        if n.endswith('.xml') or n.endswith('.rels'):
            ET.fromstring(z.read(n))
print('saved', OUT, os.path.getsize(OUT), 'rows', len(s1), 'pages', len(s2))
