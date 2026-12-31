# -*- coding: utf-8 -*-
"""测试：改写带 c2 评论的 3.2 首段，传 reference-map，验证评论是否保留"""
import json, subprocess, io, re
BASE = r'D:/数策/捷豹路虎项目/PRD迭代3/report'
DOC = 'Xj16wVHDxiRk6Kk3lRBcuH7Un1c'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
RUNJS = r'C:/Users/Windows/.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/scripts/run.js'


def cli(a):
    r = subprocess.run([NODE, RUNJS] + a, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', cwd=BASE)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'ok': False, 'raw': r.stdout[:500], 'err': r.stderr[:300]}


BID = 'doxcn0XtR8ze8QaQvWDnSBYqb2c'
href = 'https://rv5ng7gbiu.feishu.cn/wiki/KhRtweL2viSQu3kvHzRcdnL8n1b?sheet=6JkGeU'
content = (
    '<p><span comment-refs="c2">报表零件范围以 </span>'
    '<a href="%s"><span comment-refs="c2" text-color="rgb(100,37,208)">预期库存表</span></a>'
    '<span comment-refs="c2">.material_code（配件号） 为全集，全部进入报表、不再过滤；'
    '对符合下列特征的配件打标签，标签作为输出字段并可在查询条件中筛选。</span></p>'
) % href

d = cli(['docs', '+update', '--doc', DOC, '--command', 'block_replace',
         '--doc-format', 'xml', '--content', content, '--block-id', BID,
         '--reference-map', '@_wiki_refmap.json', '--as', 'user'])
print('UPDATE', json.dumps(d, ensure_ascii=False)[:400])

doc = cli(['docs', '+fetch', '--doc', DOC, '--detail', 'with-ids', '--doc-format', 'xml', '--as', 'user'])
c = doc['data']['document']['content']
io.open('_wiki_test_after.xml', 'w', encoding='utf-8').write(c)
rm = doc['data']['document'].get('reference_map', {})
print('REV', doc['data']['document'].get('revision_id'))
print('COMMENT IDS', list(rm.get('comments', {}).keys()))
for k, v in rm.get('comments', {}).items():
    print(' ', k, 'block=', re.search(r'block-id="([^"]+)"', v.get('data', '')).group(1)
          if re.search(r'block-id="([^"]+)"', v.get('data', '')) else '?')
i = c.find(BID)
print('SEG', c[i:i + 420])
