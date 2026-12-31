# -*- coding: utf-8 -*-
"""Se5pd V13：net-stock-alert「替代链条展示」复用替代链页面胶囊链样式"""
import hashlib, subprocess, re

P = r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html'
NODE = r'C:/Users/Windows/.workbuddy/binaries/node/versions/22.23.4-6/node.exe'
EXTRACT = r'D:/数策/捷豹路虎项目/_app_extract.js'

raw = open(P, 'rb').read()
print('BEFORE', len(raw), 'CRLF', raw.count(b'\r\n'), 'LF', raw.count(b'\n'), hashlib.sha256(raw).hexdigest()[:12])
s = raw.decode('utf-8')

BARE = raw.count(b'\n') - raw.count(b'\r\n')

def sub(old, new, tag, count=1):
    global s
    n = s.count(old)
    assert n == count, (tag, 'expected', count, 'got', n)
    new = new.replace('\r\n', '\n').replace('\n', '\r\n')
    s = s.replace(old, new)

# 1) 模板：在 naWarn 与 naAvailWarn 之间插入胶囊链渲染（复用 .chain-* 样式与 SVG 箭头）
CHAIN_TPL = '''                  <template v-else-if="column.key==='naChain'">
                    <div v-if="naChainSegs(record).length" class="chain-wrap">
                      <template v-for="(seg,idx) in naChainSegs(record)" :key="'na-seg-'+idx">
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
sub('                  <template v-else-if="column.key===\'naAvailWarn\'">',
    CHAIN_TPL + '                  <template v-else-if="column.key===\'naAvailWarn\'">',
    '模板 naChain 分支')

# 2) 列定义与 scrollX
sub('{"title":"替代链条展示","dataIndex":"f8","width":220}',
    '{"title":"替代链条展示","dataIndex":"f8","key":"naChain","width":560}',
    'naColumns f8 key/width')
sub(':scroll="{x:7089}"', ':scroll="{x:7429}"', 'scrollX 7089->7429')

# 3) setup：段解析函数 + 演示数据灰虚线标记（不改变 f8 文本口径）
sub('    const naWhMap = {CJLR:\'CJDC\',JLR:\'GB09\',JLRC:\'CN00\'};',
    '''    function naChainSegs(rec){
      const parts = String(rec.f8||'').split(/\\s*→\\s*/).map(x=>x.trim()).filter(Boolean);
      const off = rec.chainOff || [];
      const segs = [];
      for(let i=0;i<parts.length-1;i++) segs.push({from:parts[i], to:parts[i+1], active:!off.includes(i)});
      return segs;
    }
    naRows.forEach(r=>{ if(r.rk==='n3' || r.rk==='n6') r.chainOff=[0]; });
    const naWhMap = {CJLR:'CJDC',JLR:'GB09',JLRC:'CN00'};''',
    'naChainSegs 函数与 chainOff 示意')
sub('naFilters, naViewRows, naQuery, naReset, naExport, naTrendOpen, naTrendRow, naOpenTrend, naTrendTotal,',
    'naFilters, naViewRows, naQuery, naReset, naExport, naTrendOpen, naTrendRow, naOpenTrend, naTrendTotal, naChainSegs,',
    'setup return 暴露 naChainSegs')

out = s.encode('utf-8')
assert out.count(b'\n') - out.count(b'\r\n') == BARE, 'CRLF 破坏'
open(P, 'wb').write(out)
print('AFTER ', len(out), 'CRLF', out.count(b'\r\n'), 'LF', out.count(b'\n'), hashlib.sha256(out).hexdigest()[:12])

# node --check 内联 JS
scripts = re.findall(r'<script>(.*?)</script>', out.decode('utf-8'), re.S)
open(EXTRACT, 'w', encoding='utf-8', newline='\n').write('\n'.join(scripts))
r = subprocess.run([NODE, '--check', EXTRACT], capture_output=True, text=True, encoding='utf-8', errors='replace')
print('NODE --CHECK', r.returncode, r.stderr[:400])
assert r.returncode == 0
