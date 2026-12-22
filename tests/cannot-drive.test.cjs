const assert=require('node:assert/strict');
const cd=require('../前端设计稿/cannot-drive.js');
let checks=0;function test(name,fn){fn();checks++;console.log('PASS '+name);}

const M=(code,base,drive='否',source='系统更新')=>({material_code:code,base,cannot_drive:drive,cannot_drive_source:source});
const S=(from,to,type='ZSSA')=>({from,to,condition_type:type});
const C=(code,...segs)=>({material_code:code,material_chain_segments:segs});

test('默认常量与来源口径',()=>{assert.equal(cd.SOURCE_SYSTEM,'系统更新');assert.equal(cd.SOURCE_MANUAL,'手工配置');assert.equal(cd.YES,'是');assert.equal(cd.ACTIVE,'ZSSA');});

test('规则①同 base 值传播且不修改入参',()=>{
  const mats=[M('A','B1','是','手工配置'),M('B','B1'),M('C','B2')];
  const before=JSON.stringify(mats);
  const r=cd.recompute(mats,[]);
  assert.equal(r.updated.length,1);assert.equal(r.updated[0].material_code,'B');assert.equal(r.updated[0].via,'base');assert.equal(r.updated[0].seed,'A');
  assert.equal(JSON.stringify(mats),before,'入参不被修改');
  assert.equal(r.seeds.includes('B'),true,'新增配件成为下一轮种子');
});

test('规则②仅激活段 ZSSA 传播，未激活段不传播',()=>{
  const mats=[M('A','B1','是','手工配置'),M('B','B2'),M('C','B3')];
  const active=cd.recompute(mats,[C('A',S('A','B','ZSSA'))]);
  assert.equal(active.updated.length,1);assert.equal(active.updated[0].material_code,'B');assert.equal(active.updated[0].via,'chain');
  const inactive=cd.recompute(mats,[C('A',S('A','B','ZSSS'))]);
  assert.equal(inactive.updated.length,0,'未激活替代链不传播');
  assert.equal(inactive.rounds,0);
});

test('迭代至收敛：base 传播后再经激活链继续传播',()=>{
  const mats=[M('A','B1','是','手工配置'),M('B','B1'),M('C','B2'),M('D','B3')];
  // 第一轮 B 由 base 命中 A；第二轮 C 由激活链命中 B；第三轮 D 由激活链命中 C
  const chains=[C('B',S('B','C')),C('C',S('C','D'))];
  const r=cd.recompute(mats,chains);
  assert.equal(r.updated.length,3);
  assert.deepEqual(r.updated.map(x=>x.material_code),['B','C','D']);
  assert.equal(r.updated[0].via,'base');assert.equal(r.updated[1].via,'chain');assert.equal(r.updated[2].via,'chain');
  assert(r.rounds>=1,'至少执行一轮判断');
});

test('手工配置标签不被系统更新覆盖',()=>{
  const mats=[M('A','B1','是','手工配置'),M('B','B1','否','手工配置'),M('C','B1','否','系统更新')];
  const r=cd.recompute(mats,[]);
  assert.equal(r.updated.length,1);assert.equal(r.updated[0].material_code,'C');
  assert.equal(r.seeds.includes('B'),false);
});

test('已是“是”的配件不重复计入更新',()=>{
  const mats=[M('A','B1','是','手工配置'),M('B','B1','是','系统更新')];
  const r=cd.recompute(mats,[]);
  assert.equal(r.updated.length,0);assert.equal(r.rounds,0);
});

test('激活连通分量合并多条链的重复段',()=>{
  const rows=[C('A',S('A','B'),S('B','C')),C('B',S('A','B'),S('B','C'))];
  const {comp,count}=cd.activeComponents(rows);
  assert.equal(count,1);assert.equal(comp.get('A'),comp.get('B'));assert.equal(comp.get('B'),comp.get('C'));
  const mats=[M('A','B1','是','手工配置'),M('B','B2'),M('C','B3')];
  const r=cd.recompute(mats,rows);
  assert.deepEqual(r.updated.map(x=>x.material_code),['B','C']);
});

test('无种子时不产生任何更新',()=>{
  const mats=[M('A','B1'),M('B','B1')];
  const r=cd.recompute(mats,[C('A',S('A','B'))]);
  assert.equal(r.updated.length,0);assert.deepEqual(r.seeds,[]);
});

test('空输入与缺字段容错',()=>{
  assert.equal(cd.recompute([],[]).updated.length,0);
  const r=cd.recompute([M('A','','是','手工配置'),M('B','')],[]);
  assert.equal(r.updated.length,0,'空 base 不参与同值匹配');
});

console.log(checks+' meaningful checks passed');
