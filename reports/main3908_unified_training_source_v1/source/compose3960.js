"use strict";
function createUnifiedTrainingSource(U,T) {
function need(v,m){if(!v)throw Error(m);}
function same(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256;}
function encode(v){return JSON.stringify(v,null,2)+"\n";}
function model(P,records,R,typed,ledger){
const checks=[],check=(v,m)=>{need(v,m);checks.push(m);},M={},S={},old={},units=[];
check(records.length===64,"complete original64 units");
for(const q of records){check(same(U.identity(q.raw),q.pin),"whole original "+q.name);const p=T.parse(q.raw),h=q.name==="rng03"?"tensor_rng_frozen03":q.name==="owners"?"tensor_generator_owners01":q.name;check(p.name===h,"exact original header "+q.name);p.program_header=p.name;p.name=q.name;
const f=P.unit_roster.find(x=>x.name===q.name);check(f&&p.rows.length===f.signatures&&p.blocks===f.blocks&&p.instructions===f.instructions,"whole original counts "+q.name);const ds=p.rows.filter(x=>!x.external);check(JSON.stringify(ds.map(x=>x.name))===JSON.stringify(f.complete_defined_function_order)&&JSON.stringify(p.exports)===JSON.stringify(f.exports),"whole original order "+q.name);
for(const r of ds){const d={...r,source_unit:q.name,body_source:"parent"};if(q.name==="rng03"||q.name==="owners")S[r.name]=d;else{check(!M[r.name],"unique original "+r.name);M[r.name]=d;old[r.name]=d;}}units.push(p);}
const parent=T.graph(units);check(parent.all_calls===43937&&parent.external_calls===32758&&parent.complete_core_definitions.length===3940,"whole original graph");
const u=ledger.units[0],q=records.find(x=>x.name===u.name);check(q.raw===u.complete_before&&typed===u.complete_after,"typed unit exact parent and after");
let body=ledger.body_derivation.before;for(const e of ledger.body_derivation.edits){check(body.split(e.before).length===2,"typed unique forward "+e.label);body=body.replace(e.before,e.after);}check(body===ledger.body_derivation.after,"typed whole forward");for(const e of [...ledger.body_derivation.edits].reverse()){check(body.split(e.after).length===2,"typed unique inverse "+e.label);body=body.replace(e.after,e.before);}check(body===ledger.body_derivation.before,"typed whole inverse");
check(q.raw.split(body).length===2&&q.raw.replace(body,ledger.body_derivation.after)===typed,"typed entire unit inverse");
const tp=T.parse(typed),tr=tp.rows.find(r=>r.name==="optimizer_state60202_command"&&!r.external);check(tr&&JSON.stringify(tr.ABI)===JSON.stringify(M[tr.name].ABI),"typed unchanged ABI");M[tr.name]={...tr,source_unit:q.name,body_source:"typed"};
for(const c of R.complete_changes){const r=M[c.name],raw=records.find(x=>x.name===r.source_unit).raw;check(raw.slice(r.offset,r.end)===c.before&&same(U.identity(c.before),c.before_identity)&&same(U.identity(c.after),c.after_identity),"complete semantic before/after "+c.name);const p=T.parse("hia-asm.v1 hepta.hia.program.v8 one\n"+c.after,false);check(p.rows.length===1&&p.rows[0].name===c.name&&JSON.stringify(p.rows[0].ABI)===JSON.stringify(r.ABI),"existing complete ABI "+c.name);M[c.name]={...p.rows[0],source_unit:r.source_unit,body_source:"component"};}
for(const n of R.complete_new_functions){check(!M[n.name]&&same(U.identity(n.body),n.identity),"new whole function "+n.name);const p=T.parse("hia-asm.v1 hepta.hia.program.v8 one\n"+n.body,false);check(p.rows.length===1&&p.rows[0].name===n.name,"new exact header "+n.name);M[n.name]={...p.rows[0],source_unit:null,body_source:"component"};}
check(R.complete_changes.length===24&&R.complete_new_functions.length===20&&Object.keys(M).length===3960,"all semantic population");
const order=[...P.whole_current_aggregate_definition_order,...R.complete_new_functions.map(x=>x.name)];check(new Set(order).size===3960&&order.every(n=>M[n]),"whole aggregate order");
return{schema:"heptatorch.unified-f64.semantic-model.v1",status:"PASS_COMPLETE_SOURCE_MODEL",model:M,support:S,complete_parent_model:old,aggregate_order:order,complete_parent_units:units,checks,check_count:checks.length,actual_CPython:false,actual_native:false,actual_Torch:false};
}
function place(D,unitOrder) {
const M=D.model,S=D.support,H={...S,...M},K=Object.keys(M),idx=Object.fromEntries(unitOrder.map((n,i)=>[n,i])),seen=new Set(),active=new Set(),top=[];
function visit(n){if(seen.has(n))return;if(!M[n]){need(S[n],"known support callee "+n);return;}need(!active.has(n),"acyclic complete functions "+n);active.add(n);for(const c of [...new Set(M[n].calls)].sort())visit(c);active.delete(n);seen.add(n);top.push(n);}D.aggregate_order.forEach(visit);need(top.length===3960,"complete deterministic DFS");
const A=Object.fromEntries(K.map(n=>[n,M[n].source_unit?idx[M[n].source_unit]:0]));for(const n of top)for(const c of M[n].calls)if(M[c]&&A[c]>A[n])A[n]=A[c];
function stats(N){const Q=new Set(N),I=new Set();let b=0,w=0,z=110,c=0,e=0;for(const n of N){const f=M[n];b+=f.blocks;w+=f.instructions;z+=f.identity.bytes+n.length+1;c+=f.calls.length;for(const t of f.calls)if(!Q.has(t)){e++;I.add(t);}}for(const n of I){need(H[n],"whole imported header "+n);z+=H[n].header.replace(/entry\([^)]*\)\n$/,"external()\n").length;}return{functions:N.length,signatures:N.length+I.size,blocks:b,instructions:w,source_upper:z,all_calls:c,external_calls:e,valid:N.length>0&&N.length<=256&&N.length+I.size<=256&&b<=2560&&w<=8192&&z<=1048576};}
const oldOrder=unitOrder.flatMap(u=>D.complete_parent_units.find(x=>x.name===u).rows.filter(r=>!r.external).map(r=>r.name));oldOrder.push(...K.filter(n=>!oldOrder.includes(n)));
const maps=[top,oldOrder,[...K].sort()].map(a=>Object.fromEntries(a.map((n,i)=>[n,i]))),moves=[],rounds=[];
function localTopo(N,P){const Q=new Set(N),R=new Map(),B=new Map();for(const n of N){const C=[...new Set(M[n].calls)].filter(c=>Q.has(c));R.set(n,C.length);for(const c of C){if(!B.has(c))B.set(c,[]);B.get(c).push(n);}}const F=N.filter(n=>!R.get(n)),out=[];while(F.length){F.sort((a,b)=>P[a]-P[b]||(a<b?-1:1));const n=F.shift();out.push(n);for(const p of B.get(n)||[]){R.set(p,R.get(p)-1);if(!R.get(p))F.push(p);}}need(out.length===N.length,"local complete function DAG");return out;}
for(let round=0;round<8;round++){let count=0;for(let i=0;i<unitOrder.length-1;i++){const a=K.filter(n=>A[n]===i),b=K.filter(n=>A[n]===i+1),before=[stats(a),stats(b)],base=before.reduce((s,x)=>s+x.external_calls,0),N=[...a,...b];let best=null;
for(let v=0;v<maps.length;v++){const t=localTopo(N,maps[v]);for(let cut=1;cut<t.length;cut++){const x=stats(t.slice(0,cut)),y=stats(t.slice(cut));if(!x.valid||!y.valid)continue;const cost=x.external_calls+y.external_calls,moved=t.reduce((s,n,j)=>s+(A[n]!==(j<cut?i:i+1)),0);if(!best||cost<best.cost||(cost===best.cost&&moved<best.moved))best={cost,moved,variant:v,cut,order:t,after:[x,y]};}}
if(best&&(before.some(x=>!x.valid)||best.cost<base)){const edits=[];best.order.forEach((n,j)=>{const target=j<best.cut?i:i+1;if(A[n]!==target){edits.push({name:n,from:A[n],to:target});A[n]=target;}});moves.push({round,left:unitOrder[i],right:unitOrder[i+1],before,cost_before:base,cost_after:best.cost,variant:best.variant,cut:best.cut,complete_changes:edits,after:best.after});count++;}}
const g=unitOrder.map((_,i)=>stats(K.filter(n=>A[n]===i)));rounds.push({round,accepted_pairs:count,core_external:g.reduce((s,x)=>s+x.external_calls,0),invalid:g.map((x,i)=>x.valid?null:i).filter(x=>x!==null)});if(!count)break;}
for(const[n,f]of Object.entries(M))for(const c of f.calls)if(M[c])need(A[c]<=A[n],"complete ordered module edge "+n+"/"+c);
const groups=unitOrder.map((u,i)=>({name:u,definitions:K.filter(n=>A[n]===i),...stats(K.filter(n=>A[n]===i))}));need(groups.every(x=>x.valid),"all original compiler/resource caps");
return{schema:"heptatorch.unified-f64.whole-function-placement.v1",status:"PASS_PLACEMENT_SOURCE_ONLY",placements:A,unit_order:unitOrder,groups,complete_accepted_pair_moves:moves,rounds,complete_original_DFS:top,
limits:{functions:256,signatures:256,blocks:2560,instructions:8192,source_bytes:1048576},old65function_3600instruction_heuristic_modified_in_original:false,new_strategy_uses_original_compiler_caps:true,all_function_bodies_changed_by_placement:0,actual_native:false};
}
function access(D,records,R,typed,ledger){
const by=Object.fromEntries(records.map(x=>[x.name,x])),changed=Object.fromEntries(R.complete_changes.map(x=>[x.name,x])),newly=Object.fromEntries(R.complete_new_functions.map(x=>[x.name,x]));
function current(n){const r=D.model[n];need(r,"known whole core function "+n);let b;if(r.body_source==="component")b=changed[n]?changed[n].after:newly[n].body;else if(r.body_source==="typed")b=typed.slice(r.offset,r.end);else b=by[r.source_unit].raw.slice(r.offset,r.end);need(same(U.identity(b),r.identity),"whole selected body "+n);return b;}
function before(n){if(changed[n])return changed[n].before;if(n==="optimizer_state60202_command")return ledger.body_derivation.before;return current(n);}
return{by,current,before};}
function unit(D,L,records,R,typed,ledger,name){
const B=access(D,records,R,typed,ledger),q=B.by[name],old=D.complete_parent_units.find(x=>x.name===name);need(q&&old,"complete original unit "+name);
if(name==="rng03"||name==="owners")return{name,raw:q.raw,identity:U.identity(q.raw),whole_unchanged:true,support_private_bodies_preserved:true,complete_inverse:true};
const g=L.groups.find(x=>x.name===name),members=new Set(g.definitions),oldNames=new Set(old.rows.filter(x=>!x.external).map(x=>x.name));
const order=[...old.rows.filter(x=>!x.external&&members.has(x.name)).map(x=>x.name),...D.aggregate_order.filter(n=>members.has(n)&&!oldNames.has(n))],exports=[...old.exports.filter(n=>members.has(n)),...D.aggregate_order.filter(n=>members.has(n)&&!oldNames.has(n))];
need(order.length===members.size&&new Set(order).size===order.length&&exports.length===order.length,"complete original and incoming order "+name);
const headers={...D.support,...D.model},available=new Set(D.complete_parent_units.flatMap(p=>p.exports).concat(R.complete_new_functions.map(x=>x.name))),imports=[...new Set(order.flatMap(n=>D.model[n].calls).filter(n=>!members.has(n)))].sort();
need(imports.every(n=>available.has(n)),"complete exported provider "+name);
const prefix=q.raw.slice(0,q.raw.indexOf("\n")+1),raw=prefix+"exports("+exports.join(",")+")\n"+imports.map(n=>headers[n].header.replace(/entry\([^)]*\)\n$/,"external()\n")).join("")+order.map(B.current).join(""),parsed=T.parse(raw);
need(parsed.name===name&&parsed.rows.filter(x=>!x.external).length===g.functions&&parsed.rows.length===g.signatures&&parsed.blocks===g.blocks&&parsed.instructions===g.instructions&&parsed.external_calls===g.external_calls&&raw.length<=g.source_upper,"actual whole-unit equals bounded plan "+name);
const definitions=old.rows.filter(x=>!x.external).map(x=>x.name),envelope={prefix:q.raw.slice(0,old.first_body_offset),definitions},restored=envelope.prefix+definitions.map(B.before).join("");
need(restored===q.raw,"complete original unit inverse "+name);
return{name,raw,identity:U.identity(raw),whole_unchanged:raw===q.raw,complete_inverse:true,original_identity:U.identity(q.raw),original_envelope:envelope,definition_order:order,exports,imports,actual_functions:g.functions,actual_signatures:parsed.rows.length,actual_blocks:parsed.blocks,actual_instructions:parsed.instructions,actual_calls:parsed.calls,actual_external_calls:parsed.external_calls};
}
function aggregate(D,records,R,typed,ledger,parentPrefix,P){
const B=access(D,records,R,typed,ledger);need(/^hia-asm\.v1 hepta\.hia\.program\.v8 heptatorch_runtime\n$/.test(parentPrefix),"complete aggregate prefix");
const old=parentPrefix+P.whole_current_aggregate_definition_order.map(B.before).join("");need(same(U.identity(old),P.source),"whole parent aggregate reconstructed");
const raw=parentPrefix+D.aggregate_order.map(B.current).join(""),parsed=T.parse(raw,false);need(parsed.rows.length===3960&&parsed.calls===44405-105,"complete current aggregate population and calls");
return{raw,identity:U.identity(raw),original_identity:U.identity(old),core_functions:parsed.rows.length,core_blocks:parsed.blocks,core_instructions:parsed.instructions,core_calls:parsed.calls,complete_parent_inverse:true,all_3960_bodies_exact:true};
}
return{model,place,unit,aggregate};
}
