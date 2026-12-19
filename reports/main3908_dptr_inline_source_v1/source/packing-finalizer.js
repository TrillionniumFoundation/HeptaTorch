async function finalize3908DptrInlinePacking(input,U,readBlob,onFile){
"use strict";
const checks=[],N=(v,m)=>{checks.push({name:m,pass:!!v});if(!v)throw Error(m);},lex=(a,b)=>a<b?-1:a>b?1:0,stable=x=>Array.isArray(x)?x.map(stable):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort(lex).map(k=>[k,stable(x[k])])):x,json=x=>JSON.stringify(stable(x),null,2)+"\n",same=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b)),id=p=>({bytes:p.bytes,sha256:p.sha256}),readbacks=[],files=[];
async function get(p,label){const blob=p.blob||p.blob_sha,raw=await readBlob(blob);N(typeof raw==="string"&&same(U.identity(raw),id(p)),"complete fixed input "+label);readbacks.push({label,blob,...id(p)});return raw;}
async function save(path,raw,kind){const p=await onFile({path,raw,identity:U.identity(raw),kind});N(p&&p.whole_readback===true&&same(id(p),U.identity(raw)),"whole output readback "+path);const row={path,...p,kind};files.push(row);return row;}
const P=JSON.parse(await get(input.plan,"lowered complete plan")),M=JSON.parse(await get(input.model,"lowered complete model")),F=JSON.parse(await get(input.facts,"complete lowered facts")),I=JSON.parse(await get(input.index,"exact recovered source index")),parserRaw=await get(input.parser,"unchanged scoped parser");
N(same(P.source,F.source)&&same(F.source,M.candidate_source)&&same(I.source,P.source)&&F.core.length===3908&&P.unit_roster.length===64,"exact complete3908 source and64units");
N(P.source.bytes===13712857&&P.source.sha256==="75f59c2b1e25f6a59802d71a00292200017e5e38eeea010337cf74fae5740a38"&&P.predicted_external_call_sites===31671,"fixed independently lowered source");
const S=new Function(parserRaw+"\nreturn createScopedSupportReview;")()(U.identity),core=new Map(F.core.map(f=>[f.name,f])),external=new Set(F.support.find(s=>s.name==="rng03").exports),done=new Set(),active=new Set(),order=[];
function visit(name){if(external.has(name))return;N(core.has(name)&&!active.has(name),"complete source acyclic target "+name);if(done.has(name))return;active.add(name);for(const called of core.get(name).calls.map(x=>x[0]).sort(lex))visit(called);active.delete(name);done.add(name);order.push(name);}
for(const f of F.core)visit(f.name);
N(order.length===3908&&same(order,P.whole_original_topological_function_order)&&same(order,P.complete_grouping.whole_original_topological_function_order),"unchanged original Python DFS semantics");
const positions=new Map(order.map((n,i)=>[n,i])),groups=P.complete_grouping.complete_groups,newGroups=groups.map(g=>[...g].sort((a,b)=>positions.get(a)-positions.get(b))),changed=[];
groups.forEach((g,i)=>{N(g.length===newGroups[i].length&&same([...g].sort(lex),[...newGroups[i]].sort(lex)),"whole same group membership "+i);if(!same(g,newGroups[i]))changed.push(i);});
N(same(changed,[26]),"only group26 has a new complete dependency ordering");
const ordinal=27,oldRow=P.unit_roster[ordinal],oldStorage=P.unit_storage_receipts[ordinal],oldOrder=groups[26],newOrder=newGroups[26],raw=await get(oldStorage,"complete lowered unit26"),q=S.parse(raw,true);
N(oldRow.name==="main_callforward_3908_v1_26"&&same(Object.keys(q.definitions),oldOrder)&&same(q.exports,oldOrder)&&same(oldRow.complete_defined_function_order,oldOrder)&&same(oldRow.exports,oldOrder),"all original unit26 order interfaces");
const differing=oldOrder.map((n,i)=>n===newOrder[i]?null:i).filter(i=>i!==null);
N(same(differing,[3,4])&&oldOrder[3]==="main3692dag_ranknf32dag_mark_parent"&&oldOrder[4]==="main3884calls_getw_26"&&newOrder[3]===oldOrder[4]&&newOrder[4]===oldOrder[3],"exact two-function source ordering correction");
const suffix=oldOrder.map(n=>q.definitions[n]).join(""),prefix=raw.slice(0,raw.length-suffix.length),beforeExport="exports("+oldOrder.join(",")+")\n",afterExport="exports("+newOrder.join(",")+")\n";
N(raw===prefix+suffix&&prefix.split(beforeExport).length===2,"complete unit prefix and whole body partition");
const current=prefix.replace(beforeExport,afterExport)+newOrder.map(n=>q.definitions[n]).join(""),parsed=S.parse(current,true);
N(same(parsed.imports,q.imports)&&same(parsed.exports,newOrder)&&same(Object.keys(parsed.definitions),newOrder),"complete exact imports and corrected definition/export order");
for(const name of oldOrder)N(parsed.definitions[name]===q.definitions[name]&&same(U.identity(q.definitions[name]),core.get(name).body),"every complete lowered body preserved "+name);
const inverse=current.slice(0,current.length-suffix.length).replace(afterExport,beforeExport)+oldOrder.map(n=>parsed.definitions[n]).join("");
N(inverse===raw&&current.length===raw.length&&same(parsed.signatures,q.signatures)&&parsed.blocks===q.blocks&&parsed.instructions===q.instructions,"entire unit inverse, ABI and all costs unchanged");
const unit=await save(oldRow.path,current,"topologically-ordered-core-unit"),adjustment={schema:"heptatorch.main3908.dptr-inline.packing-order-correction.v1",status:"PASS_SOURCE_ONLY",source:P.source,scope:"Only whole function order and the same export-list order in existing unit26; source aggregate, complete bodies, group membership, imports and all limits unchanged.",original_partition_predicate_preserved:"names == sorted(names, key=positions.__getitem__)",original_unit:oldStorage,candidate_unit:unit,complete_before:raw,complete_after:current,complete_old_order:oldOrder,complete_new_order:newOrder,changed_positions:differing,complete_per_function_identities:oldOrder.map(n=>({name:n,source:U.identity(q.definitions[n]),ABI:q.signatures[n]})),whole_inverse_identity:U.identity(inverse),all_body_bytes_preserved:true,all_ABIs_preserved:true,all_imports_preserved:true,all_source_costs_preserved:true,actual_Python_executed:false,actual_native_executed:false};
const adjustmentFile=await save("packing-order-correction.json",json(adjustment),"complete-packing-correction");
P.complete_grouping.complete_groups=newGroups;
P.unit_roster[ordinal]={...oldRow,source:id(unit),complete_defined_function_order:newOrder,exports:newOrder};
P.unit_storage_receipts[ordinal]={...oldStorage,blob_sha:unit.blob,bytes:unit.bytes,sha256:unit.sha256,whole_readback:true};
P.manifest.units[ordinal]={...P.manifest.units[ordinal],sha256:unit.sha256};P.manifest_raw=json(P.manifest);P.manifest_identity=U.identity(P.manifest_raw);
P.complete_packing_order_adjustment={unit:oldRow.name,changed_group_membership:false,complete_report:adjustmentFile,old_order:oldOrder,new_order:newOrder};
const manifest=await save("manifest.json",P.manifest_raw,"manifest"),plan=await save("complete-plan.json",json(P),"complete-plan");
const binding=M.complete_unit_bindings.find(x=>x.unit===oldRow.name);N(binding&&same(id(binding.current),id(oldStorage)),"complete prior expression-lowering binding");
binding.expression_lowering_result=binding.current;binding.current={blob:unit.blob,...id(unit),whole_readback:true};binding.complete_packing_adjustment=adjustmentFile;
M.complete_packing_order_adjustment={complete_report:adjustmentFile,source_aggregate_unchanged:true,all_function_bodies_unchanged:true,all_group_memberships_unchanged:true,original_Python_order_predicate_preserved:true};
const model=await save("model.json",json(M),"complete-model");
const index={...I,manifest,complete_plan:plan,complete_model:model,complete_packing_adjustment:adjustmentFile};
const indexFile=await save("source-index.json",json(index),"source-index");
return {schema:"heptatorch.main3908.dptr-inline.final-source-packing.v1",status:"PASS_SOURCE_ONLY",source:P.source,parent:P.parent_source,complete_fixed_inputs:input,complete_received_inputs:readbacks,complete_outputs:files,complete_source_index:indexFile,complete_64_unit_storage:P.unit_storage_receipts,complete_checks:checks,summary:{core_functions:3908,scoped_functions:3936,objects:64,source_calls:43583,external_calls:31671,strict_cap:32768,strict_margin:1096,changed_original_bodies:642,inline_sites:1061,packing_order_only_units:1,all_parent_unchanged_unit_bytes_preserved:41},actual_Python_executed:false,actual_native_executed:false,qualification:"HOLD"};
}