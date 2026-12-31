# -*- coding: utf-8 -*-
"""Xj16 V3：设计稿 stock-alert 分仓页同步 3 新字段（替代时间/替代是否超过一年/替代链条展示）"""
import hashlib, json, subprocess, re

P = r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
EXTRACT = r'D:/数策/捷豹路虎项目/_app_extract.js'

raw = open(P, 'rb').read()
BARE = raw.count(b'\n') - raw.count(b'\r\n')
s = open(P, 'r', encoding='utf-8', newline='').read()
print('BEFORE', len(raw), 'CRLF', raw.count(b'\r\n'), 'LF', raw.count(b'\n'), 'BARE', BARE, hashlib.sha256(raw).hexdigest()[:12])


def sub(old, new, tag, count=1):
    global s
    old = old.replace('\r\n', '\n').replace('\n', '\r\n')
    new = new.replace('\r\n', '\n').replace('\n', '\r\n')
    n = s.count(old)
    assert n == count, (tag, 'expected', count, 'got', n)
    s = s.replace(old, new)
    print('OK  ', tag)


# 1) saColumns：最新替代件号后插入 3 列（顺序同用户 3.4）
sub('{"title": "最新替代件号", "dataIndex": "latest", "width": 122},',
    '{"title": "最新替代件号", "dataIndex": "latest", "width": 122}, '
    '{"title": "替代时间", "dataIndex": "validFrom", "width": 110}, '
    '{"title": "替代是否超过一年", "dataIndex": "overOneYear", "width": 125}, '
    '{"title": "替代链条展示", "dataIndex": "chain", "key": "saChain", "width": 560},',
    'saColumns 增 3 列')
sub(':scroll="{x:6585}"', ':scroll="{x:7380}"', 'sa 表格 scrollX 6585->7380')

# 2) 筛选区：在「是否一次买断」后增「替代是否超过一年」下拉
sub('                  <div class="f-item"><span class="f-label">标签说明</span><a-select v-model:value="saFilters.tagNote" placeholder="全部" style="width:220px" allow-clear :options="saTagNoteOptions"/></div>',
    '                  <div class="f-item"><span class="f-label">标签说明</span><a-select v-model:value="saFilters.tagNote" placeholder="全部" style="width:220px" allow-clear :options="saTagNoteOptions"/></div>\r\n'
    '                  <div class="f-item"><span class="f-label">替代是否超过一年</span><a-select v-model:value="saFilters.overOneYear" placeholder="全部" style="width:130px" allow-clear :options="naOverOptions"/></div>',
    'sa 筛选新增替代是否超过一年')

# 3) bodyCell：新增 saChain 胶囊链渲染分支，复用 .chain-* 与 SVG 箭头
CHAIN_TPL = '''                  <template v-if="column.key==='saChain'">
                    <div v-if="saChainSegs(record).length" class="chain-wrap">
                      <template v-for="(seg,idx) in saChainSegs(record)" :key="'sa-seg-'+idx">
                        <span v-if="idx===0" class="chain-node" :class="{off: !seg.active}">{{ seg.from }}</span>
                        <span class="chain-arrow">
                          <svg width="26" height="10" viewBox="0 0 26 10">
                            <line x1="0" y1="5" x2="19" y2="5" stroke-width="1.5"
                              :stroke="seg.active ? '#52c41a' : '#bfbfbf'"
                              :stroke-dasharray="seg.active ? 'none' : '3 2'"/>
                            <polyline points="19,1.5 24.5,5 19,8.5" fill="none" stroke-width="1.5"
                              stroke-linecap="round" stroke-linejoin="round"
                              :stroke="seg.active ? '#52c41a' : '#bfbfbf'"/>
                          </svg>
                        </span>
                        <span class="chain-node" :class="{off: !seg.active}">{{ seg.to }}</span>
                      </template>
                    </div>
                    <span v-else class="chain-empty">—</span>
                  </template>
'''
sub('                  <template v-if="column.key===\'warn\'">',
    CHAIN_TPL + '                  <template v-else-if="column.key===\'warn\'">',
    'sa bodyCell 胶囊链分支')

# 4) saRows 演示数据追加 4 字段并同步 3.3.2.4 标签说明
m = re.search(r'(    const saRows = )(\[.*?\]);', s, re.S)
assert m, 'saRows 未找到'
rows = json.loads(m.group(2))
assert len(rows) == 10
DEMO = {
    's4': ('2024/03/02', '是', 'LR011123 → LR011124 → LR011125', [1], '被替代，替代超过1年'),
    's5': ('2026/09/01', '否', 'LR095742 → LR095743', [], '被替代，替代未超过1年'),
    's9': ('2024/03/02', '是', 'LR011123 → LR011124', [], '需求下降'),
}
for r in rows:
    vf, oy, chain, off, note = DEMO.get(r['rk'], ('', '', '', [], r['tagNote']))
    r['validFrom'] = vf
    r['overOneYear'] = oy
    r['chain'] = chain
    r['chainOff'] = off
    r['tagNote'] = note.replace('\r\n', '\n')
sub(m.group(0), m.group(1) + json.dumps(rows, ensure_ascii=False) + ';', 'saRows 追加 3 字段与标签')

# 5) 标签说明选项对齐 3.3.2.4
sub("    const saTagNoteOptions = [{value:'正常',label:'正常'},{value:'过去36个月无需求',label:'过去36个月无需求'},{value:'被替代,过去36个月无需求',label:'被替代,过去36个月无需求'},{value:'需求下降',label:'需求下降'},{value:'最小采购量限制',label:'最小采购量限制'},{value:'被替代,过去36个月有需求',label:'被替代,过去36个月有需求'},{value:'过去36个月有需求',label:'过去36个月有需求'}];",
    "    const saTagNoteOptions = [{value:'被替代，替代超过1年',label:'被替代，替代超过1年'},{value:'被替代，替代未超过1年',label:'被替代，替代未超过1年'},{value:'未被替代',label:'未被替代'},{value:'需求下降',label:'需求下降'},{value:'最小采购量限制',label:'最小采购量限制'},{value:'正常',label:'正常'}];",
    'saTagNoteOptions 对齐 3.3.2.4')

# 6) filters / viewRows / reset / export
sub('isAtb:undefined});\r\n    function saSplitParts',
    'isAtb:undefined,overOneYear:undefined});\r\n    function saSplitParts',
    'saFilters 增 overOneYear')
sub('        if(saFilters.tagNote && r.tagNote!==saFilters.tagNote) return false;\r\n        return true;',
    '        if(saFilters.tagNote && r.tagNote!==saFilters.tagNote) return false;\r\n'
    '        if(saFilters.overOneYear && r.overOneYear!==saFilters.overOneYear) return false;\r\n'
    '        return true;',
    'saViewRows 增替代是否超过一年筛选')
sub('saFilters.tagNote=undefined; saFilters.isNew36=undefined; saFilters.isAtb=undefined; msg(\'筛选条件已重置\'',
    'saFilters.tagNote=undefined; saFilters.isNew36=undefined; saFilters.isAtb=undefined; saFilters.overOneYear=undefined; msg(\'筛选条件已重置\'',
    'saReset 增 overOneYear')
sub("' 行、56 列分仓级库存短缺与过量预警明细（设计稿示意）'",
    "' 行、59 列分仓级库存短缺与过量预警明细（设计稿示意）'",
    'saExport 56->59 列')

# 7) 单点解析函数 chainSegs：naChainSegs 与 saChainSegs 共用
sub('''    function naChainSegs(rec){
      const parts = String(rec.f8||'').split(/\\s*→\\s*/).map(x=>x.trim()).filter(Boolean);
      const off = rec.chainOff || [];
      const segs = [];
      for(let i=0;i<parts.length-1;i++) segs.push({from:parts[i], to:parts[i+1], active:!off.includes(i)});
      return segs;
    }''',
    '''    function chainSegs(text, off){
      const parts = String(text||'').split(/\\s*→\\s*/).map(x=>x.trim()).filter(Boolean);
      const segs = [];
      for(let i=0;i<parts.length-1;i++) segs.push({from:parts[i], to:parts[i+1], active:!(off||[]).includes(i)});
      return segs;
    }
    function naChainSegs(rec){ return chainSegs(rec.f8, rec.chainOff); }
    function saChainSegs(rec){ return chainSegs(rec.chain, rec.chainOff); }''',
    'chainSegs 单点定义 + saChainSegs')
sub('saFilters, saViewRows, saStat, saQuery, saReset, saExport,',
    'saFilters, saViewRows, saStat, saQuery, saReset, saExport, saChainSegs,',
    'setup return 暴露 saChainSegs')

out = s.encode('utf-8')
assert out.count(b'\n') - out.count(b'\r\n') == BARE, 'CRLF 破坏'
open(P, 'wb').write(out)
print('AFTER ', len(out), 'CRLF', out.count(b'\r\n'), 'LF', out.count(b'\n'), hashlib.sha256(out).hexdigest()[:12])

scripts = re.findall(r'<script>(.*?)</script>', out.decode('utf-8'), re.S)
open(EXTRACT, 'w', encoding='utf-8', newline='\n').write('\n'.join(scripts))
r = subprocess.run([NODE, '--check', EXTRACT], capture_output=True, text=True, encoding='utf-8', errors='replace')
print('NODE --CHECK', r.returncode, r.stderr[:400])
assert r.returncode == 0
