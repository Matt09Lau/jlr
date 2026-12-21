# -*- coding: utf-8 -*-
"""迭代8 2.3.2.2 生成预计划无视拦截条件：
- 引言精简
- 替换旧配图为单行提示、无拦截/兜底列的新截图
- 5 条规则改写：不做拦截校验直接生成、未圆整自动圆整、找不到可采购件采购当前件、找不到MOQ按1、不留痕
"""
import json, subprocess, io, re, html

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'LLMadLKAIodFwtxcUhBc3iw3nnc'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'


def cli(a):
    r = subprocess.run([NODE, RUNJS] + a, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:600], 'err': r.stderr[:300]}


def rep(content, bid):
    d = cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace',
             '--doc-format', 'xml', '--content', content, '--block-id', bid, '--as', 'user'])
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print('  ', bid[:14], '->', ok, '' if ok else str(d)[:300])
    assert ok
    return d


def esc(s):
    return html.escape(s, quote=False)


doc = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'])
c = doc['data']['document']['content']
io.open('_i8_2322_before.xml', 'w', encoding='utf-8').write(c)
print('BEFORE REV', doc['data']['document'].get('revision_id'))

# 定位 2.3.2.2 区块，取各块 ID
i = c.find('seq-marker="2.3.2.2"')
j = c.find('seq-marker="2.4"')
seg = c[i:j]
p_id = re.search(r'<p id="([^"]+)"[^>]*>生成预计划不再校验', seg).group(1)
img_id = re.search(r'<img id="([^"]+)"[^>]*name="iter8_preplan_gen_modal', seg).group(1)
li_ids = re.findall(r'<li id="([^"]+)"', seg)
print('p', p_id, 'img', img_id, 'li', li_ids)
assert len(li_ids) == 5, len(li_ids)

# 1) 引言
rep('<p>%s</p>' % esc('生成预计划无需进行拦截校验，直接生成计划：未圆整的由系统自动圆整，找不到可采购件的采购当前件，找不到 MOQ 的默认按 1 计算，其他拦截条件直接跳过。'), p_id)

# 2) 配图（同时更新 caption）
cap = '图 2.4-3　生成预计划弹窗 · 顶部一行提示、无拦截条件与兜底方案列，直接生成'
rep('<img path="@./iter8_preplan_gen_modal_20261220.png" width="1500" caption="%s"/>' % html.escape(cap, quote=True), img_id)

# 3) 规则
items = [
    '生成范围不变：仅「已审批」页签且审批通过的配件可生成；「生成预计划」需勾选配件，「全量生成预计划」无需勾选。',
    '无需拦截校验：直接生成计划，其余原采购计划拦截条件（采购组织、计划日、库存充足、无计划员、无合同、多供应商、联合 / 成套凑单、一次买断、直供、活动件、手工单等）一律跳过。',
    '未圆整：预测值未圆整（含小数）时，由系统自动按批量圆整规则圆整后参与计算。',
    '找不到可采购件：直接采购当前件；找不到 MOQ（为空或 ≤0）：默认按 MOQ＝1 计算。',
    '不做留痕：预计划不是需要真实执行的计划，按上述规则直接生成即可，不在「计算策略」/ 计算详情中标注兜底说明。',
]
for it, bid in zip(items, li_ids):
    rep('<li>%s</li>' % esc(it), bid)

# 终检
doc2 = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'])
c2 = doc2['data']['document']['content']
io.open('_i8_2322_after.xml', 'w', encoding='utf-8').write(c2)
print('AFTER REV', doc2['data']['document'].get('revision_id'))
i2 = c2.find('seq-marker="2.3.2.2"')
j2 = c2.find('seq-marker="2.4"')
seg2 = c2[i2:j2]
t = html.unescape(re.sub('<[^>]+>', '', seg2))
print('--- 2.3.2.2 text ---')
print(t)
print('--- img tags ---')
for m in re.finditer(r'<img[^>]*>', seg2):
    print(m.group(0)[:320])
print('--- checks ---')
for kw in ['拦截条件与处理方案', '命中拦截条件', '兜底方案', '留痕：命中', '兜底说明']:
    print('  removed?', kw, kw not in t)
for kw in ['无需拦截校验', '未圆整的由系统自动圆整', '找不到可采购件的采购当前件', '找不到 MOQ 的默认按 1', '其他拦截条件直接跳过', '不做留痕']:
    print('  has?', kw, kw in t)
