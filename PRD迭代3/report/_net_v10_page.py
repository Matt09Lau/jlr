# -*- coding: utf-8 -*-
"""V10 全网页：3 仓网 tab + 3.4 的 59 字段 + 新标签说明/建议行动/查询条件"""
import json, re
from pathlib import Path

BASE = Path(r'D:/数策/捷豹路虎项目/PRD迭代3/report')
HTML = Path(r'D:/数策/捷豹路虎项目/前端设计稿/JLR_主数据前端设计稿.html')

# 1) 从 PRD 3.4 提取 59 字段（SSOT）
c = (BASE / '_net_v10_final.xml').read_text(encoding='utf-8')
i = c.find('<table id="doxcn2Bbr9BXKmYqxOtyq68poch"')
seg = c[i:c.find('</table>', i) + 8]
FIELDS = [re.sub(r'<[^>]+>', '', re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)[1]).strip()
          for tr in re.findall(r'<tr>(.*?)</tr>', seg, re.S)[1:]]
assert len(FIELDS) == 59 and FIELDS[1] == '仓网', (len(FIELDS), FIELDS[:5])
K = {h: 'f%d' % n for n, h in enumerate(FIELDS)}

ANNUAL = [118, 125, 120, 132, 115, 128, 121, 119, 112, 110]

# 2) 9 行演示数据，3 个仓网 tab 各 3 个不同配件
SPECS = [
    # CJLR 仓网
    dict(net='CJLR', part='LR062541', latest='LR062541', name='密封环', veh='L550', common='W712632S300',
         chain='LR015276 → LR072618 → LR062541', valid='2024-03-02', over='是',
         s3=10.0, s6=9.0, s12=8.0, q36=150, annual=ANNUAL, fut=800,
         bo=40, av=460, ship=50, boqty=10, tag='过剩', note='未被替代',
         act='取消订单管控、PO review、采购计划复盘', warn='高库存预警', availWarn='高库存预警',
         dull='否', excess='是', dullQty=0, excessQty=310, price=0.45),
    dict(net='CJLR', part='LR071494', latest='LR071494', name='车身密封贴片', veh='L538', common='5H2219G437CA',
         chain='LR071494', valid='', over='',
         s3=0.0, s6=0.0, s12=0.0, q36=0, annual=[0]*10, fut=0,
         bo=0, av=100, ship=10, boqty=0, tag='呆滞', note='未被替代',
         act='促销、内售、报废', warn='低库存预警', availWarn='低库存预警',
         dull='是', excess='否', dullQty=100, excessQty=0, price=0.27, depth=-1),
    dict(net='CJLR', part='LR093317', latest='LR098763', name='空调滤清器', veh='X760', common='9B3317C254AB',
         chain='LR093317 → LR098763', valid='2025-09-10', over='否',
         s3=6.0, s6=5.0, s12=4.0, q36=180, annual=[45,50,42,55,40,52,48,46,51,51], fut=300,
         bo=10, av=320, ship=20, boqty=0, tag='过剩', note='需求下降',
         act='取消订单管控、PO review、采购计划复盘', warn='高库存预警', availWarn='高库存预警',
         dull='否', excess='是', dullQty=0, excessQty=140, price=0.18,
         expM=42.50, expD=1275.0, avM=38.87, avD=1166.1),
    # JLR 仓网
    dict(net='JLR', part='LR018842', latest='LR018842', name='前减振器', veh='L462', common='8H2291D437AA',
         chain='LR018842', valid='2023-11-08', over='是',
         s3=12.0, s6=11.0, s12=10.0, q36=260, annual=[95,100,90,105,88,102,96,94,91,89], fut=600,
         bo=25, av=120, ship=15, boqty=5, tag='正常', note='正常', act='无',
         warn='预期库存正常', availWarn='预期库存正常', dull='否', excess='否', dullQty=0, excessQty=0,
         price=0.62, expM=8.42, expD=252.6, avM=6.53, avD=195.9),
    dict(net='JLR', part='LR028470', latest='LR028470', name='空气滤清器滤芯', veh='L550', common='8H2291D437AB',
         chain='LR028470', valid='', over='',
         s3=4.0, s6=4.0, s12=4.0, q36=140, annual=[40,42,41,38,40,39,41,40,38,40], fut=400,
         bo=8, av=30, ship=5, boqty=0, tag='过剩', note='最小采购量限制',
         act='取消订单管控、PO review、采购计划复盘', warn='高库存预警', availWarn='低库存预警',
         dull='否', excess='是', dullQty=0, excessQty=0, price=0.21, moq=50),
    dict(net='JLR', part='LR014376', latest='LR086644', name='发电机传动带', veh='X760', common='9B3317C254AC',
         chain='LR014376 → LR086644', valid='2023-06-15', over='是',
         s3=0.0, s6=0.5, s12=1.0, q36=0, annual=[10,8,6,4,2,0,0,0,0,0], fut=0,
         bo=0, av=80, ship=0, boqty=0, tag='呆滞', note='被替代，替代超过1年',
         act='促销、内售、报废', warn='高库存预警', availWarn='高库存预警',
         dull='是', excess='否', dullQty=80, excessQty=0, price=0.15, depth=-1),
    # JLRC 仓网
    dict(net='JLRC', part='LR011123', latest='LR011123', name='机油滤清器总成', veh='L551', common='7H2291D437AA',
         chain='LR011123', valid='', over='',
         s3=15.0, s6=14.0, s12=13.0, q36=450, annual=[140,145,138,150,142,148,139,141,137,135], fut=1000,
         bo=20, av=180, ship=12, boqty=3, tag='正常', note='正常', act='无',
         warn='预期库存正常', availWarn='预期库存正常', dull='否', excess='否', dullQty=0, excessQty=0,
         price=0.33, expM=12.10, expD=363.0, avM=11.06, avD=331.8),
    dict(net='JLRC', part='LR031664', latest='LR061638', name='后制动摩擦片', veh='L663', common='5H2219G437CB',
         chain='LR031664 → LR061638', valid='2026-03-20', over='否',
         s3=7.0, s6=6.5, s12=6.0, q36=200, annual=[60,62,58,65,61,59,63,60,57,58], fut=500,
         bo=12, av=240, ship=8, boqty=2, tag='过剩', note='被替代，替代未超过1年',
         act='取消订单管控、PO review、采购计划复盘', warn='高库存预警', availWarn='高库存预警',
         dull='否', excess='是', dullQty=0, excessQty=40, price=0.52),
    dict(net='JLRC', part='LR050812', latest='LR050812', name='前大灯总成（右）', veh='X260L', common='8H2291D437CD',
         chain='LR050812', valid='2022-05-12', over='是',
         s3=0.0, s6=0.0, s12=0.0, q36=0, annual=[5,3,2,0,0,0,0,0,0,0], fut=0,
         bo=0, av=60, ship=0, boqty=0, tag='呆滞', note='被替代，替代超过1年',
         act='促销、内售、报废', warn='高库存预警', availWarn='高库存预警',
         dull='是', excess='否', dullQty=60, excessQty=0, price=1.20, depth=-1),
]


def build_row(sp, seq):
    wmad = round(0.5 * sp['s3'] + 0.3 * sp['s6'] + 0.2 * sp['s12'], 2)
    exp = sp['bo'] + sp['av'] + sp['ship'] - sp['boqty']
    d = {
        '数据日期': '2026/07/04', '仓网': sp['net'], '采购组织': 'CJLR' if sp['net'] == 'CJLR' else 'JLR',
        '配件号': sp['part'], '通用件号': sp['common'], '配件名称': sp['name'],
        '替代时间': sp['valid'], '替代是否超过一年': sp['over'], '替代链条展示': sp['chain'],
        '最新替代件号': sp['latest'], '车型': sp['veh'], '停产时间': '—', '有效保有量': 1280,
        '过去3个月月均销量': sp['s3'], '过去6个月月均销量': sp['s6'], '过去12个月月均销量': sp['s12'],
        '过去1年加权月均销量': wmad,
        '未来10年总需求': sp['fut'], '过去36个月需求': sp['q36'],
        '全网未交订单数量': sp['bo'], '全网可用库存数量': sp['av'],
        '全网库间在途数量': sp['ship'], '全网缺货数量': sp['boqty'], '全网预期库存数量': exp,
        '预计最快到货日期': '2026/07/20' if sp['bo'] else '', '预计最快到货数量': sp['bo'],
        '最新件目标库存': 300, '最新件订购点': 200, '最新件最高风控线': 600, '最新件最低风控线': 100,
        '是否有活动': '否', '36个月内新件': '是' if sp['bo'] else '否', '是否一次买断': '否',
        '最小订购量': sp.get('moq', 50),
        '是否呆滞': sp['dull'], '呆滞数量': sp['dullQty'],
        '是否过剩': sp['excess'], '过剩数量': sp['excessQty'],
        '库存标签': sp['tag'], '标签说明': sp['note'], '建议行动': sp['act'],
        '预期库存预警': sp['warn'], '可用预警': sp['availWarn'],
        '入库单价': sp['price'], '呆滞库存金额': round(sp['price'] * sp['dullQty'], 2),
    }
    for n, v in enumerate(sp['annual'], 1):
        d['过去第%d年需求' % n] = v
    if 'depth' in sp:
        d['预期库存月数'] = d['预期库存天数'] = d['可用月数'] = d['可用天数'] = -1
    elif 'expM' in sp:
        d['预期库存月数'], d['预期库存天数'] = sp['expM'], sp['expD']
        d['可用月数'], d['可用天数'] = sp['avM'], sp['avD']
    else:
        # 配件号≠最新替代件号：分仓过去一年加权MAD计算；一致：沿用预测口径示例值
        if sp['part'] != sp['latest']:
            day = wmad / 30 if wmad else 0
            d['可用天数'] = round(sp['av'] / day, 2) if day else -1
            d['可用月数'] = round(d['可用天数'] / 30, 2) if day else -1
            d['预期库存天数'] = round(exp / day, 2) if day else -1
            d['预期库存月数'] = round(d['预期库存天数'] / 30, 2) if day else -1
        else:
            d['预期库存月数'], d['预期库存天数'] = 48.12, 1443.59
            d['可用月数'], d['可用天数'] = 40.01, 1200.25
    return {'rk': 'n%d' % seq, **{K[h]: d.get(h, '') for h in FIELDS}}


NA_ROWS = [build_row(sp, n) for n, sp in enumerate(SPECS, 1)]

# 列宽
WIDTH = {
    '数据日期': 105, '仓网': 84, '采购组织': 88, '配件号': 122, '通用件号': 124, '配件名称': 155,
    '替代时间': 110, '替代是否超过一年': 125, '替代链条展示': 220, '最新替代件号': 122,
    '车型': 78, '停产时间': 90, '有效保有量': 100,
    '过去1年加权月均销量': 125, '库存标签': 100, '标签说明': 185, '建议行动': 210,
    '预期库存预警': 118, '可用预警': 118, '入库单价': 90, '呆滞库存金额': 112,
}
NA_COLS = []
for h in FIELDS:
    col = {'title': h, 'dataIndex': K[h], 'width': WIDTH.get(h, 116)}
    if h in ('数据日期', '仓网', '采购组织', '配件号'):
        col['fixed'] = 'left'
    if not isinstance(NA_ROWS[0][K[h]], str):
        col['align'] = 'right'
    if h == '库存标签':
        col['key'] = 'naTag'
    elif h == '预期库存预警':
        col['key'] = 'naWarn'
    elif h == '可用预警':
        col['key'] = 'naAvailWarn'
    NA_COLS.append(col)
NA_COLS.append({'title': '操作', 'key': 'naOp', 'width': 100, 'fixed': 'right'})
SCROLL_X = sum(x['width'] for x in NA_COLS)

TAG_NOTE_OPTIONS = ['被替代，替代超过1年', '被替代，替代未超过1年', '未被替代', '需求下降',
                    '最小采购量限制', '正常', 'X540未量产']

src = HTML.read_text(encoding='utf-8-sig', newline='')
E = '\r\n'

# 3) 替换 JS 段
js_start = src.find('/* ================= 报表 · 全网级库存短缺与过量预警')
js_end = src.find('/* =================', js_start + 10)
assert js_start > 0 and js_end > js_start
js_old = src[js_start:js_end]

js_new = '/* ================= 报表 · 全网级库存短缺与过量预警（59 列，3 仓网 tab：CJLR / JLR / JLRC） ================= */' + E
js_new += '    const naNetworks = [\'CJLR\',\'JLR\',\'JLRC\'];' + E
js_new += '    const naNetTab = ref(\'CJLR\');' + E
js_new += '    const naRows = ' + json.dumps(NA_ROWS, ensure_ascii=False, separators=(',', ':')) + ';' + E
js_new += '    const naColumns = ' + json.dumps(NA_COLS, ensure_ascii=False, separators=(',', ':')) + ';' + E
js_new += '    const naWhOptions = [\'CJDC\',\'GB09\',\'CN00\'].map(v=>({value:v,label:v}));' + E
js_new += '    const naTagOptions = [{value:\'正常\',label:\'正常\'},{value:\'呆滞\',label:\'呆滞\'},{value:\'过剩\',label:\'过剩\'}];' + E
js_new += '    const naTagNoteOptions = ' + json.dumps([{'value': v, 'label': v} for v in TAG_NOTE_OPTIONS], ensure_ascii=False) + ';' + E
js_new += '    const naOverOptions = [{value:\'是\',label:\'是\'},{value:\'否\',label:\'否\'}];' + E
js_new += """    const naFilters = reactive({org:undefined,part:'',latest:'',veh:undefined,wh:undefined,warn:undefined,availWarn:undefined,tag:undefined,tagNote:undefined,isDull:undefined,dullMin:undefined,isExcess:undefined,excessMin:undefined,activity:undefined,isNew36:undefined,isAtb:undefined,over:undefined});
    function naSplitParts(t){ return String(t||'').split(/[\\n,，;；\\t]+/).map(s=>s.trim()).filter(Boolean); }
    const naPartCount = computed(()=>naSplitParts(naFilters.part).length);
    const naLatestCount = computed(()=>naSplitParts(naFilters.latest).length);
    const naViewRows = computed(()=>{
      const parts=naSplitParts(naFilters.part);
      const latestParts=naSplitParts(naFilters.latest);
      return naRows.filter(r=>{
        if(r.f1!==naNetTab.value) return false;
        if(naFilters.org && r.f2!==naFilters.org) return false;
        if(naFilters.veh && r.f10!==naFilters.veh) return false;
        if(naFilters.wh && naWhMap[naNetTab.value]!==naFilters.wh) return false;
        if(naFilters.warn && r.f55!==naFilters.warn) return false;
        if(naFilters.availWarn && r.f56!==naFilters.availWarn) return false;
        if(naFilters.tag && r.f52!==naFilters.tag) return false;
        if(naFilters.tagNote && r.f53!==naFilters.tagNote) return false;
        if(naFilters.isDull!==undefined && naFilters.isDull!==null && naFilters.isDull!=='' && r.f48!==naFilters.isDull) return false;
        if(naFilters.isExcess!==undefined && naFilters.isExcess!==null && naFilters.isExcess!=='' && r.f50!==naFilters.isExcess) return false;
        if(naFilters.activity!==undefined && naFilters.activity!==null && naFilters.activity!=='' && r.f44!==naFilters.activity) return false;
        if(naFilters.isNew36!==undefined && naFilters.isNew36!==null && naFilters.isNew36!=='' && r.f45!==naFilters.isNew36) return false;
        if(naFilters.isAtb!==undefined && naFilters.isAtb!==null && naFilters.isAtb!=='' && r.f46!==naFilters.isAtb) return false;
        if(naFilters.over!==undefined && naFilters.over!==null && naFilters.over!=='' && r.f7!==naFilters.over) return false;
        if(naFilters.dullMin!==undefined && naFilters.dullMin!==null && naFilters.dullMin!=='' && Number(r.f49)<Number(naFilters.dullMin)) return false;
        if(naFilters.excessMin!==undefined && naFilters.excessMin!==null && naFilters.excessMin!=='' && Number(r.f51)<Number(naFilters.excessMin)) return false;
        if(parts.length && !parts.includes(r.f3)) return false;
        if(latestParts.length && !latestParts.includes(r.f9)) return false;
        return true;
      });
    });
    const naWhMap = {CJLR:'CJDC',JLR:'GB09',JLRC:'CN00'};
    function naQuery(){ msg('查询完成，命中 '+naViewRows.value.length+' 行（设计稿示意）','success'); }
    function naReset(){ naFilters.org=undefined; naFilters.part=''; naFilters.latest=''; naFilters.veh=undefined; naFilters.wh=undefined; naFilters.warn=undefined; naFilters.availWarn=undefined; naFilters.tag=undefined; naFilters.tagNote=undefined; naFilters.isDull=undefined; naFilters.dullMin=undefined; naFilters.isExcess=undefined; naFilters.excessMin=undefined; naFilters.activity=undefined; naFilters.isNew36=undefined; naFilters.isAtb=undefined; naFilters.over=undefined; msg('筛选条件已重置','success'); }
    function naExport(){ msg('已导出 '+naNetTab.value+' 仓网 '+naViewRows.value.length+' 行、59 列全网级库存短缺与过量预警明细（设计稿示意）','success'); }
    watch(naNetTab, ()=>{ naPage.current = 1; naFilters.wh = undefined; });
    const naPage = reactive({current:1,size:15});

    const naTrendOpen = ref(false);
    const naTrendRow = ref(null);
    let naTrendChart = null;
    function naTrendYears(){ return Array.from({length:10},(_,i)=>String(2016+i)); }
    function naTrendData(rec){ return naTrendYears().map((y,i)=>Number(rec['f'+(17+i)]||0)); }
    function naTrendTotal(rec){ return naTrendData(rec).reduce((a,b)=>a+b,0); }
    function naTrendOption(rec){
      return {
        color:['#3A7CA5'],
        tooltip:{ trigger:'axis', valueFormatter:v=> v==null ? '-' : v },
        grid:{ left:56, right:24, top:28, bottom:44 },
        xAxis:{ type:'category', data:naTrendYears(), boundaryGap:false, axisLabel:{ fontSize:11, color:'#595959' }, axisLine:{ lineStyle:{ color:'#d9d9d9' } } },
        yAxis:{ type:'value', name:'需求', nameTextStyle:{ fontSize:11, color:'#595959' }, splitLine:{ lineStyle:{ color:'#eef1f5' } }, axisLabel:{ fontSize:11, color:'#595959' } },
        series:[{ type:'line', smooth:false, symbol:'circle', symbolSize:7, data:naTrendData(rec), lineStyle:{ width:2.5, color:'#3A7CA5' }, itemStyle:{ color:'#E08347' }, areaStyle:{ color:'rgba(58,124,165,0.08)' } }]
      };
    }
    function naInitTrendChart(tries){
      if(!naTrendOpen.value || !naTrendRow.value) return;
      const el = document.getElementById('naTrendChart');
      if(!el || el.clientWidth<=0){ if((tries||0)<15) setTimeout(()=>naInitTrendChart((tries||0)+1),60); return; }
      try{ if(naTrendChart) naTrendChart.dispose(); naTrendChart = echarts.init(el); naTrendChart.setOption(naTrendOption(naTrendRow.value)); }catch(e){}
    }
    function naOpenTrend(record){ naTrendRow.value = record; naTrendOpen.value = true; setTimeout(()=>naInitTrendChart(0),140); }
    watch(naTrendOpen, v=>{ if(!v && naTrendChart){ try{ naTrendChart.dispose(); }catch(e){} naTrendChart = null; } });


""".replace('\n', E)
src = src[:js_start] + js_new + src[js_end:]
print('JS replaced', len(js_old), '->', len(js_new), 'scrollX', SCROLL_X)

# 4) 替换模板段
t_start = src.find('          <template v-else-if="activeMenu===\'net-stock-alert\'">')
t_end = src.find('          <!-- ============ 需求预测 / 参考零件需求预测', t_start)
assert t_start > 0 and t_end > t_start
tpl = f"""          <template v-else-if="activeMenu==='net-stock-alert'">
            <div class="toolbar-row">
              <span class="svc-page-title">全网级库存短缺与过量预警</span>
              <div style="margin-left:auto">
                <a-button type="primary" @click="naExport">⬇ 导出</a-button>
              </div>
            </div>

            <a-tabs v-model:activeKey="naNetTab" type="card" style="margin-bottom:12px;">
              <a-tab-pane v-for="n in naNetworks" :key="n" :tab="n + ' 仓网'"/>
            </a-tabs>

            <section class="card">
              <div class="filter-row">
                <div class="filter-items" style="gap:10px 16px">
                  <div class="f-item"><span class="f-label">采购组织</span><a-select v-model:value="naFilters.org" placeholder="全部" style="width:100px" allow-clear :options="saOrgOptions"/></div>
                  <div class="f-item"><span class="f-label">配件号</span><a-textarea v-model:value="naFilters.part" placeholder="批量：换行 / 逗号 / 分号 / Tab" :auto-size="{{ minRows:1, maxRows:1 }}" style="width:222px"/><span v-if="naPartCount" class="rpt-mini" style="margin-left:0">已录入 {{{{ naPartCount }}}}</span></div>
                  <div class="f-item"><span class="f-label">最新替代件号</span><a-textarea v-model:value="naFilters.latest" placeholder="批量：换行 / 逗号 / 分号 / Tab" :auto-size="{{ minRows:1, maxRows:1 }}" style="width:222px"/><span v-if="naLatestCount" class="rpt-mini" style="margin-left:0">已录入 {{{{ naLatestCount }}}}</span></div>
                  <div class="f-item"><span class="f-label">车型</span><a-select v-model:value="naFilters.veh" placeholder="全部" style="width:96px" allow-clear :options="saVehOptions"/></div>
                  <div class="f-item"><span class="f-label">仓库</span><a-select v-model:value="naFilters.wh" placeholder="全部" style="width:96px" allow-clear :options="naWhOptions"/></div>
                  <div class="f-item"><span class="f-label">预期库存预警</span><a-select v-model:value="naFilters.warn" placeholder="全部" style="width:134px" allow-clear :options="saWarnOptions"/></div>
                  <div class="f-item"><span class="f-label">可用预警</span><a-select v-model:value="naFilters.availWarn" placeholder="全部" style="width:134px" allow-clear :options="saWarnOptions"/></div>
                  <div class="f-item"><span class="f-label">库存标签</span><a-select v-model:value="naFilters.tag" placeholder="全部" style="width:100px" allow-clear :options="naTagOptions"/></div>
                  <div class="f-item"><span class="f-label">标签说明</span><a-select v-model:value="naFilters.tagNote" placeholder="全部" style="width:220px" allow-clear :options="naTagNoteOptions"/></div>
                  <div class="f-item"><span class="f-label">是否呆滞</span><a-select v-model:value="naFilters.isDull" placeholder="全部" style="width:88px" allow-clear :options="saActivityOptions"/></div>
                  <div class="f-item"><span class="f-label">呆滞数量 ≥</span><a-input-number v-model:value="naFilters.dullMin" :min="0" :precision="0" placeholder="不限" style="width:92px"/></div>
                  <div class="f-item"><span class="f-label">是否过剩</span><a-select v-model:value="naFilters.isExcess" placeholder="全部" style="width:88px" allow-clear :options="saActivityOptions"/></div>
                  <div class="f-item"><span class="f-label">过剩数量 ≥</span><a-input-number v-model:value="naFilters.excessMin" :min="0" :precision="0" placeholder="不限" style="width:92px"/></div>
                  <div class="f-item"><span class="f-label">是否有活动</span><a-select v-model:value="naFilters.activity" placeholder="全部" style="width:88px" allow-clear :options="saActivityOptions"/></div>
                  <div class="f-item"><span class="f-label">36个月内新件</span><a-select v-model:value="naFilters.isNew36" placeholder="全部" style="width:112px" allow-clear :options="saActivityOptions"/></div>
                  <div class="f-item"><span class="f-label">是否一次买断</span><a-select v-model:value="naFilters.isAtb" placeholder="全部" style="width:112px" allow-clear :options="saActivityOptions"/></div>
                  <div class="f-item"><span class="f-label">替代是否超过一年</span><a-select v-model:value="naFilters.over" placeholder="全部" style="width:128px" allow-clear :options="naOverOptions"/></div>
                </div>
                <div class="filter-actions">
                  <a-button type="primary" @click="naQuery">查询</a-button>
                  <a-button @click="naReset">重置</a-button>
                  <span class="act" title="全屏" @click="toggleFull">⛶</span>
                </div>
              </div>
            </section>

            <section class="card">
              <a-table size="small" bordered :columns="naColumns" :data-source="naViewRows" :pagination="naPage" row-key="rk" :scroll="{{x:{SCROLL_X}}}">
                <template #bodyCell="{{column,record}}">
                  <template v-if="column.key==='naWarn'">
                    <span :class="record.f55==='高库存预警'?'sa-warn-high':(record.f55==='低库存预警'?'sa-warn-low':'sa-warn-normal')">{{{{ record.f55 }}}}</span>
                  </template>
                  <template v-else-if="column.key==='naAvailWarn'">
                    <span :class="record.f56==='高库存预警'?'sa-warn-high':(record.f56==='低库存预警'?'sa-warn-low':'sa-warn-normal')">{{{{ record.f56 }}}}</span>
                  </template>
                  <template v-else-if="column.key==='naTag'">
                    <span :class="record.f52==='呆滞'?'sa-tag-dull':(record.f52==='过剩'?'sa-tag-part':'sa-tag-normal')">{{{{ record.f52 }}}}</span>
                  </template>
                  <template v-else-if="column.key==='naOp'">
                    <span class="link-btn" @click="naOpenTrend(record)">查看趋势图</span>
                  </template>
                </template>
              </a-table>
            </section>

            <a-modal v-model:open="naTrendOpen" title="查看趋势图·全网级库存短缺与过量预警" :width="720" :footer="null" centered destroy-on-close>
              <template v-if="naTrendRow">
                <a-descriptions bordered size="small" :column="2" style="margin-bottom:16px;">
                  <a-descriptions-item label="配件号">{{{{ naTrendRow.f3 }}}}</a-descriptions-item>
                  <a-descriptions-item label="配件名称">{{{{ naTrendRow.f5 }}}}</a-descriptions-item>
                  <a-descriptions-item label="仓库">{{{{ naTrendRow.f1 }}}}</a-descriptions-item>
                  <a-descriptions-item label="过去10年需求合计">{{{{ naTrendTotal(naTrendRow) }}}}</a-descriptions-item>
                </a-descriptions>
              </template>
              <div id="naTrendChart" class="rpt-chart" style="height:320px;"></div>
              <div class="jlrs-modal-footer"><a-button type="primary" @click="naTrendOpen=false">关闭</a-button></div>
            </a-modal>
          </template>""".replace('\n', E)
src = src[:t_start] + tpl + E * 2 + src[t_end:]
print('TPL replaced')

# 5) setup return 暴露新增常量
old_ret = 'naRows, naColumns, naWhOptions, naTagOptions, naTagNoteOptions, naPartCount, naLatestCount,'
assert src.count(old_ret) == 1
src = src.replace(old_ret, old_ret + ' naNetworks, naNetTab, naPage, naOverOptions,', 1)
print('RETURN updated')

# 6) 更新注释列数
src = src.replace('全网级库存短缺与过量预警（48 列，仓网 CJDC / GB09 / CN00）',
                  '全网级库存短缺与过量预警（59 列，3 仓网 tab）')

HTML.write_text(src, encoding='utf-8-sig', newline='')
print('WRITTEN', len(src))
