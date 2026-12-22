/* 无法行驶标签系统更新算法（原型演示）：配件扩展属性页面使用。
   数据仅保存在当前浏览器，不连接原系统。
   规则：以「已有无法行驶=是」的配件为种子，反复执行两条传播规则直到无新增：
     规则① base 值相同 → 新配件标记为无法行驶（来源=系统更新）
     规则② 处于同一条「激活」替代链（段 condition_type=ZSSA）→ 新配件标记为无法行驶（来源=系统更新）
   约束：无法行驶取值方式为「手工配置」的配件不接受系统更新（人工值优先）；
         「系统更新」配件允许手工修正标签，修正值同样作为后续传播种子。 */
(function(root){
'use strict';
const SOURCE_SYSTEM='系统更新', SOURCE_MANUAL='手工配置';
const YES='是', NO='否', ACTIVE='ZSSA';

// 从替代链行收集激活边（无向），返回 Map<code, Set<code>>；每行携带完整 segments，需去重。
function activeAdjacency(chainRows){
  const adj=new Map();
  const add=(a,b)=>{if(!a||!b||a===b)return;if(!adj.has(a))adj.set(a,new Set());if(!adj.has(b))adj.set(b,new Set());adj.get(a).add(b);adj.get(b).add(a);};
  (chainRows||[]).forEach(row=>{
    (row&&row.material_chain_segments||[]).forEach(s=>{ if(s&&s.condition_type===ACTIVE) add(s.from,s.to); });
  });
  return adj;
}

// 求激活链连通分量：返回 Map<code, componentId>，同一连通分量的配件视为「同一条激活替代链」。
function activeComponents(chainRows){
  const adj=activeAdjacency(chainRows), comp=new Map(); let cid=0;
  for(const node of adj.keys()){
    if(comp.has(node))continue;
    const stack=[node], members=[]; comp.set(node,cid);
    while(stack.length){const cur=stack.pop();members.push(cur);for(const nb of adj.get(cur)||[]){if(!comp.has(nb)){comp.set(nb,cid);stack.push(nb);}}}
    cid++;
  }
  return {comp,count:cid};
}

/* 计算系统更新结果（不修改入参）。
   materials: [{material_code, base, cannot_drive, cannot_drive_source}]
   chainRows : [{material_code, material_chain_segments:[{from,to,condition_type}]}]
   返回 { updated:[{material_code, base, via, seed}], rounds, seeds };
     updated 为本次「新增」标记（原值非「是」且非手工配置），via 取 'base' | 'chain' | 'base+chain'。 */
function recompute(materials,chainRows){
  const list=(materials||[]).filter(m=>m&&m.material_code);
  const {comp}=activeComponents(chainRows);
  const codeSet=new Set(list.map(m=>m.material_code));
  // 种子：已有无法行驶=是的配件（任意来源，均作为传播起点）
  const seeds=new Set(list.filter(m=>m.cannot_drive===YES).map(m=>m.material_code));
  const baseOf=new Map(); list.forEach(m=>{ if(m.base!=null&&m.base!=='')baseOf.set(m.material_code,String(m.base)); });
  const drive=new Map(); list.forEach(m=>drive.set(m.material_code,m.cannot_drive));
  const updated=new Map(); let rounds=0;

  while(true){
    rounds++;
    const newly=[];
    for(const m of list){
      const code=m.material_code;
      if(drive.get(code)===YES)continue;                       // 已是无法行驶
      if(m.cannot_drive_source===SOURCE_MANUAL)continue;        // 手工配置不接受系统更新
      const base=baseOf.get(code);
      const seedCodes=[...seeds];
      const byBase=seedCodes.some(sc=>base!=null&&baseOf.get(sc)===base);
      const byChain=seedCodes.some(sc=>comp.has(code)&&comp.has(sc)&&comp.get(code)===comp.get(sc));
      if(!byBase&&!byChain)continue;
      drive.set(code,YES);
      const seed=seedCodes.find(sc=>byBase&&baseOf.get(sc)===base)||seedCodes.find(sc=>byChain&&comp.has(sc)&&comp.has(code)&&comp.get(sc)===comp.get(code))||'';
      const via=byBase&&byChain?'base+chain':(byBase?'base':'chain');
      const rec={material_code:code,base:base==null?'':base,via,seed};
      newly.push(rec); updated.set(code,rec); seeds.add(code);
    }
    if(!newly.length){rounds--;break;}
    if(rounds>1000)break; // 防御性上限：配件量远小于此
  }
  return {updated:[...updated.values()],rounds:Math.max(rounds,0),seeds:[...seeds]};
}

const api={SOURCE_SYSTEM,SOURCE_MANUAL,YES,NO,ACTIVE,activeAdjacency,activeComponents,recompute};
if(typeof module!=='undefined'&&module.exports)module.exports=api;
if(root)root.CSPPCannotDrive=api;
})(typeof window!=='undefined'?window:(typeof globalThis!=='undefined'?globalThis:null));
