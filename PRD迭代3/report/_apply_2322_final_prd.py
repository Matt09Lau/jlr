# -*- coding: utf-8 -*-
"""迭代8 2.3.2.2 PRD 最终更新：
- 正文改为：同时生成 10 年全周期预计划与按 EOP 年份的预计划；无需拦截校验，直接生成
- 生成范围同批量圆整：有勾选→勾选，无勾选→当前页签+查询条件下全部已审批零件
- 精简为 3 条规则，替换弹窗配图为新文案截图
"""
import json, subprocess, io, re, html, shutil

BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'LLMadLKAIodFwtxcUhBc3iw3nnc'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'
SHOT_SRC = r'D:/数策/捷豹路虎项目/PRD迭代3/_shot/iter8_preplan_gen_modal_20261221.png'
SHOT_NAME = 'iter8_preplan_gen_modal_20261221.png'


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


def delete(start, end):
    d = cli(['docs', '+update', '--doc', DOC, '--command', 'block_delete',
             '--doc-format', 'xml', '--content', '',
             '--start-block-id', start, '--end-block-id', end, '--as', 'user'])
    ok = d.get('ok') and (d.get('data') or {}).get('result') in ('success', 'partial_success')
    print('   delete', start[:10], end[:10], '->', ok, '' if ok else str(d)[:300])
    assert ok


def esc(s):
    return html.escape(s, quote=False)


shutil.copyfile(SHOT_SRC, BASE + '/' + SHOT_NAME)

doc = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'])
c = doc['data']['document']['content']
io.open('_i8_2322_final_before.xml', 'w', encoding='utf-8').write(c)
print('BEFORE REV', doc['data']['document'].get('revision_id'))

i = c.find('seq-marker="2.3.2.2"')
j = c.find('seq-marker="2.4"')
seg = c[i:j]
p_id = re.search(r'<p id="([^"]+)"[^>]*>生成预计划无需进行拦截校验', seg).group(1)
img_id = re.search(r'<img id="([^"]+)"[^>]*name="iter8_preplan_gen_modal', seg).group(1)
li_ids = re.findall(r'<li id="([^"]+)"', seg)
print('p', p_id, 'img', img_id, 'li count', len(li_ids))
assert len(li_ids) == 5, len(li_ids)

# 1) 引言
rep('<p>%s</p>' % esc('生成预计划将同时生成 10 年全周期预计划与按 EOP 年份的预计划，无需拦截校验，直接生成。'), p_id)

# 2) 配图
cap = '生成预计划弹窗 · 同时生成 10 年全周期与按 EOP 年份预计划，无需拦截直接生成'
rep('<img path="@./%s" width="1500" caption="%s"/>' % (SHOT_NAME, html.escape(cap, quote=True)), img_id)

# 3) 规则：精简为 3 条
items = [
    '生成范围：「生成预计划」按钮常亮可点击，无需先勾选零件；有勾选 → 仅生成当前勾选的已审批零件；无勾选 → 生成当前页签（已审批）+ 当前查询条件下的全部已审批零件，不受分页与当前页影响。当前查询条件下无数据时置灰，并提示「当前查询条件下无可生成预计划的零件」。',
    '预计划内容：同时生成 10 年全周期预计划与按 EOP 年份的预计划（按 EOP 年份仅采买至停产年 + 9 的买断区间）。',
    '生成规则：无需拦截校验，直接生成计划；未圆整的预测值由系统自动按批量圆整规则圆整，找不到可采购件按当前件采购，找不到 MOQ 默认按 1 计算，其余拦截条件跳过，不做留痕（预计划不进入审批与执行）。',
]
for it, bid in zip(items, li_ids[:3]):
    rep('<li>%s</li>' % esc(it), bid)
delete(li_ids[3], li_ids[4])

# 终检
doc2 = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'])
c2 = doc2['data']['document']['content']
io.open('_i8_2322_final_after.xml', 'w', encoding='utf-8').write(c2)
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
for kw in ['全量生成预计划', '需勾选配件', '拦截条件与处理方案', '命中拦截条件', '兜底方案', '留痕：命中']:
    print('  removed?', kw, kw not in t)
for kw in ['同时生成 10 年全周期预计划与按 EOP 年份的预计划', '无需拦截校验，直接生成', '有勾选', '无勾选', '当前查询条件下的全部已审批零件', '批量圆整规则']:
    print('  has?', kw, kw in t)
