# -*- coding: utf-8 -*-
"""迭代8 2.4 预计划功能优化：整体精简重写。
- 2.4.1 保留登记字段表 + 精简规则 + 登记弹窗图
- 2.4.2 去掉 2 张配图，只讲按钮常亮可点 + 点击时范围逻辑
- 2.4.3 精简为 2 条 + 1 张图
- 2.4.4 去掉 20 项拦截清单表，只保留「取不到 MOQ 按 1、预测未圆整按批量圆整规则」
"""
import json, subprocess, html, re, io, sys

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'LLMadLKAIodFwtxcUhBc3iw3nnc'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'


def cli(a):
    r = subprocess.run([NODE, RUNJS] + a, capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:300]}


def fetch():
    d = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'])
    assert d.get('ok'), str(d)[:400]
    return d['data']['document']


def update(cmd, content, block_id=None, start_block_id=None, end_block_id=None):
    a = ['docs', '+update', '--doc', DOC, '--command', cmd, '--doc-format', 'xml', '--content', content, '--as', 'user']
    if block_id:
        a += ['--block-id', block_id]
    if start_block_id:
        a += ['--start-block-id', start_block_id]
    if end_block_id:
        a += ['--end-block-id', end_block_id]
    d = cli(a)
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print('  ', cmd, (block_id or start_block_id or '')[:14], '->', ok, '' if ok else str(d)[:300])
    return ok


def esc(s):
    return html.escape(str(s), quote=False)


def img(name, caption, width=1500):
    return '<img path="@./%s" width="%d" caption="%s"/>' % (name, width, html.escape(caption, quote=True))


def ol(items):
    return '<ol>' + ''.join('<li>%s</li>' % esc(x) for x in items) + '</ol>'


def table(headers, rows, widths):
    out = ['<table><colgroup>']
    for w in widths:
        out.append('<col width="%d"/>' % w)
    out.append('</colgroup><thead><tr>')
    for h in headers:
        out.append('<th vertical-align="top"><p><b>%s</b></p></th>' % esc(h))
    out.append('</tr></thead><tbody>')
    for r in rows:
        out.append('<tr>')
        for cell in r:
            out.append('<td vertical-align="top"><p>%s</p></td>' % esc(cell))
        out.append('</tr>')
    out.append('</tbody></table>')
    return ''.join(out)


parts = []

# 2.4.1
parts.append('<h3 seq="auto" seq-level="auto">登记日期与登记原因</h3>')
parts.append('<p>预计划新增人工登记信息，支持列表登记与按登记日期查询。</p>')
parts.append(img('iter8_preplan_reg_20261220.png',
                 '图 2.4-1　预计划 · 登记弹窗（登记日期默认当天可修改，登记原因最多 20 字）'))
parts.append(table(['序号', '字段', '字段说明', '录入 / 查询方式', '备注'], [
    ['1', '登记日期', '预计划的人工登记日期', '操作列「登记」弹窗选择日期，必填；查询区按日期范围（开始 ~ 结束）过滤', '默认当天、可修改；列表展示；按闭区间过滤'],
    ['2', '登记原因', '本次登记的原因说明', '同一弹窗文本录入，选填，最多 20 个字', '超出 20 字不可继续输入；列表展示；不参与查询'],
], [50, 80, 150, 320, 220]))
parts.append(ol([
    '操作列新增「登记」：弹窗只读展示配件号、配件名称，维护登记日期与登记原因，保存后回写当前行；重复登记覆盖原值；仅作人工留痕，不改变预计划数量与计算。',
    '查询区新增「登记日期」范围：只选开始按 ≥ 开始日期、只选结束按 ≤ 结束日期，均选按闭区间；未登记记录不命中任何日期范围。',
]))

# 2.4.2
parts.append('<h3 seq="auto" seq-level="auto">批量圆整范围调整</h3>')
parts.append(ol([
    '「批量圆整」按钮常亮可点击，无需先勾选零件；当前查询条件下无数据时置灰并提示「当前查询条件下无可圆整零件」。',
    '点击时配件范围：有勾选 → 仅圆整当前勾选的零件；无勾选 → 圆整当前页签（待审批 / 已审批）+ 当前查询条件下的全部零件，不受分页与当前页影响。',
    '弹窗展示本次范围与数量（已选 N 个 / 当前查询条件下共 M 个）；圆整策略、调整原因与有效期、仅对含小数配件圆整等校验沿用现有规则，执行后回写圆整结果并提示成功数量。',
]))

# 2.4.3
parts.append('<h3 seq="auto" seq-level="auto">新增「采购组织」查询条件</h3>')
parts.append(ol([
    '长周期预测报表（待审批 / 已审批）与预计划查询区新增「采购组织」下拉：单选、可清空、默认全部，选项取配件主数据.采购组织去重值（如 CJLR、JLRC）。',
    '与其他查询条件、页签条件按 AND 组合；对列表、导出及未勾选零件时的批量圆整范围同步生效。',
]))
parts.append(img('iter8_preplan_fclong_20261220.png',
                 '图 2.4-2　长周期预测报表 · 查询区新增「采购组织」筛选（选项取配件主数据去重值 CJLR / JLRC）'))

# 2.4.4
parts.append('<h3 seq="auto" seq-level="auto">生成预计划无视拦截条件</h3>')
parts.append('<p>生成预计划不再校验原采购计划拦截条件：除「仅已审批配件可生成」外均直接生成；无法生成只可能是取不到 MOQ，按 MOQ＝1 计算即可。</p>')
parts.append(img('iter8_preplan_gen_modal_20261220.png',
                 '图 2.4-3　生成预计划弹窗 · 不再罗列拦截条件，取不到 MOQ 按 1、预测未圆整按批量圆整规则'))
parts.append(ol([
    '生成范围不变：仅「已审批」页签且审批通过的配件可生成；「生成预计划」需勾选配件，「全量生成预计划」无需勾选。',
    'MOQ 兜底：按既有逻辑取 MOQ，取不到（为空或 ≤0）时按 MOQ＝1 计算，计划数量＝ROUNDUP(扣减后合计, 0)。',
    '预测未圆整：预测值未圆整（含小数）时，默认按批量圆整规则圆整后再参与计算。',
    '其他原拦截条件（采购组织、计划日、库存充足、无计划员、无合同、多供应商、联合 / 成套凑单、一次买断、直供、活动件、手工单等）均不拦截，按既有预计划公式直接计算；缺失数据按既有规则兜底（如预期库存按 0）。',
    '留痕：命中 MOQ 兜底或预测自动圆整的配件，在预计划「计算策略」/ 计算详情标注说明（如「MOQ 未维护，按 1 处理」「预测未圆整，按批量圆整规则取整」）。',
]))

content = ''.join(parts)
print('new content len', len(content))

doc = fetch()
c = doc['content']
print('REV', doc.get('revision_id'))
root = __import__('xml.etree.ElementTree', fromlist=['ElementTree']).fromstring('<root>' + c + '</root>')
children = list(root)
h2_idx = None
for idx, el in enumerate(children):
    t = ''.join(el.itertext()).strip()
    if el.tag == 'h2' and t == '预计划功能优化':
        h2_idx = idx
        break
assert h2_idx is not None, 'h2 not found'
H2_ID = children[h2_idx].get('id')
tail = children[h2_idx + 1:]
print('tail blocks after h2:', len(tail), [(e.tag, e.get('id', '')[:12]) for e in tail[:6]])
if tail:
    first_id = tail[0].get('id'); last_id = tail[-1].get('id')
    if tail[0].tag == 'h3' and ''.join(tail[0].itertext()).strip() in ('登记日期与登记原因', '新增登记日期与登记原因'):
        ok = update('block_delete', '', start_block_id=first_id, end_block_id=last_id)
        assert ok, 'delete old 2.4 body failed'
    else:
        print('unexpected tail start, abort'); sys.exit(1)

ok = update('block_insert_after', content, block_id=H2_ID)
assert ok, 'insert failed'

doc2 = fetch()
c2 = doc2['content']
io.open('_i8_24_after.xml', 'w', encoding='utf-8').write(c2)
print('REV_AFTER', doc2.get('revision_id'))
plain = html.unescape(re.sub('<[^>]+>', ' ', c2))
i = c2.find('seq-marker="2.4"')
seg = c2[i:]
pseg = html.unescape(re.sub('<[^>]+>', '', seg))
print('checks:')
for kw in ['拦截条件与处理方案', '命中拦截条件', '兜底方案', '20 项', '第 1～14 项']:
    print('  removed?', kw, kw not in pseg)
for kw in ['登记日期与登记原因', '批量圆整范围调整', '新增「采购组织」查询条件', '生成预计划无视拦截条件',
           '按 MOQ＝1 计算即可', '按批量圆整规则圆整', '按钮常亮可点击', '图 2.4-1', '图 2.4-2', '图 2.4-3']:
    print('  has?', kw, kw in pseg or kw in seg)
print('h3:', re.findall(r'seq-marker="(2\.4\.\d+)"', c2))
print('img names in 2.4 seg:', re.findall(r'name="(iter8_preplan_[^"]+)"', seg))
print('tables in 2.4:', seg.count('<table'), 'ol:', seg.count('<ol>'))
