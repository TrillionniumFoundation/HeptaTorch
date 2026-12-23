function buildF64MeanADQualificationSource(I,B,H){
 const checks=[],need=(x,m)=>{checks.push({check:m,passed:!!x});if(!x)throw Error(m);},id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),enc=x=>JSON.stringify(x,null,2)+"\n",same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const raw=p=>{const t=B[p.blob_sha];need(typeof t==="string"&&same(H.identity(t),id(p)),"whole fixed source "+p.path);return t;};
 const S=JSON.parse(raw(I.base_source)),C=JSON.parse(raw(I.component)),manifest=JSON.parse(raw(S.complete_plan_manifest)),planRaw=manifest.complete_ordered_parts.map(p=>raw(p)).join("");
 need(same(H.identity(planRaw),id(S.complete_plan_identity)),"whole current seven-part plan");const plan=JSON.parse(planRaw);
 function parse(t){const header=t.match(/^hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_][A-Za-z_0-9]*\n/);need(!!header,"full unit header");let at=header[0].length;const ex=/^exports\(([^\n]*)\)\n/.exec(t.slice(at));need(!!ex,"whole exports");at+=ex[0].length;const exports=ex[1].split(","),defs={},names=[],imports=[],external={},signatures={};while(at<t.length){const h=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\([A-Za-z_][A-Za-z_0-9]*\))\n/.exec(t.slice(at));need(!!h,"whole function envelope");const n=h[1];need(!(n in signatures),"unique full signature");const params=h[2]?h[2].split(",").map(x=>x.split(":")[1]):[],results=h[3]?h[3].split(","):[],effects=h[4]?h[4].split(",").sort():[];signatures[n]=[params,results,effects];need(params.length<=16&&results.length<=3,"original function ABI limits");if(h[5]==="external()"){imports.push(n);external[n]=h[0];at+=h[0].length;}else{const end=t.indexOf("\nend\n",at+h[0].length);need(end>=0,"complete function end");defs[n]=t.slice(at,end+5);names.push(n);at=end+5;}}

 const blocks=(t.match(/^block /gm)||[]).length,instructions=(t.match(/ = /g)||[]).length;need(H.utf8(t).length<=1048576&&Object.keys(signatures).length<=256&&blocks<=2560&&instructions<=8192,"all original whole unit limits");for(const body of Object.values(defs)){const bc=(body.match(/^block /gm)||[]).length;need(bc>0&&bc<=256,"original per-function blocks");}
 return {header:header[0],exports,defs,names,imports,external,signatures,blocks,instructions};}
  function shape(s){
    const h=/^fn ([^(]+)\(([^)]*)\) -> \(([^)]*)\) effects\([^)]*\) entry\(([^)]+)\)/.exec(s),bs=[...s.matchAll(/^block ([^(]+)\(([^)]*)\)/gm)];
    need(!!h&&bs.length>0,"function header and blocks");
    const blockMap=new Map(),defs=new Set();
    for(const m of bs){need(!blockMap.has(m[1]),"unique block "+h[1]+"/"+m[1]);blockMap.set(m[1],m[2]);for(const p of m[2].split(",").filter(Boolean)){const n=p.split(":")[0];need(!defs.has(n),"unique parameter "+h[1]+"/"+n);defs.add(n);}}
    need(blockMap.get(h[4])===h[2],"exact header-entry parameters "+h[1]);
    for(const m of s.matchAll(/^\s{2}([A-Za-z0-9_]+):[A-Za-z0-9_]+ =/gm)){need(!defs.has(m[1]),"unique SSA "+h[1]+"/"+m[1]);defs.add(m[1]);}
    for(const line of s.split("\n")){const m=/^\s{2}(?:jump |branch [^ ]+ )(.+)$/.exec(line);if(!m)continue;for(const t of m[1].matchAll(/([^ ()]+)\(([^)]*)\)/g)){need(blockMap.has(t[1]),"defined target "+h[1]+"/"+t[1]);const actual=t[2]?t[2].split(","):[],expected=blockMap.get(t[1])?blockMap.get(t[1]).split(","):[];need(actual.length===expected.length&&actual.length<=16,"exact edge arity "+h[1]+"/"+t[1]);for(const a of actual)need(defs.has(a),"defined edge value "+h[1]+"/"+a);}}
    return {blocks:bs.length,SSA:defs.size};
  }

 const P=JSON.parse(raw(I.parent_construction)),PC=JSON.parse(raw(I.parent_component)),U=JSON.parse(raw(I.complete_unit_inputs)),F=JSON.parse(raw(I.function_component));
 need(P.main.core_functions===4011&&P.main.native_definitions===4039&&P.main.objects===64&&P.complete_unit_inverses.length===64,"exact complete current4011 parent");
 need(same(C.parent_4011_component,I.parent_component)&&same(C.parent_4011_source_return,I.parent_construction)&&same(F.parent_component,I.parent_component)&&same(F.current_4011_source_return,I.parent_construction),"new component and function delta bind the exact current parent");
 need(PC.changed_functions.length===7&&PC.added_functions.length===6&&F.changed_functions.length===6&&F.source_checks.exact_literal_edits===8,"exact current4011 and six-function delta populations");
 for(const prior of PC.changed_functions){const next=C.changed_functions.find(x=>x.name===prior.name),delta=F.changed_functions.find(x=>x.name===prior.name);need(!!next&&same(next.before,prior.before),"original cumulative before function preserved "+prior.name);need(delta?delta.before.source===prior.after.source&&next.after.source===delta.after.source:same(next.after,prior.after),"exact retained parent body or reviewed mean successor "+prior.name);}
 need(same(C.added_functions.slice(0,6),PC.added_functions),"all six original helpers preserved verbatim");
 need(same(C.candidate_units,I.candidate_units)&&U.complete_units.length===64&&same(U.component,I.component),"complete reviewed unit inputs bind this component");
 const calls=body=>{const targets=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(m=>m[1]);need(targets.length===body.split(" = call(").length-1,"all actual call sites parsed");return targets;};
 const changes=new Map(I.candidate_units.map(r=>[r.name,r])),records=[],oldRecords=[],globalBefore={},globalAfter={};let allCalls=0,externalCalls=0,nativeDefinitions=0,signatures=0;
 for(const p of S.complete_units){const before=raw(p),q=changes.get(p.name),current=q?raw(q.after):before;if(q)need(q.before.blob_sha===p.blob_sha&&q.before.bytes===p.bytes&&q.before.sha256===p.sha256,"candidate old unit exactly matches corrected SOURCE");const a=parse(before),b=parse(current);oldRecords.push({pin:p,raw:before,parsed:a});records.push({pin:q?{...q.after,name:p.name}:p,raw:current,parsed:b});nativeDefinitions+=b.names.length;signatures+=Object.keys(b.signatures).length;for(const n of b.names){const cs=calls(b.defs[n]);for(const x of cs)need(x in b.signatures,"every actual callee declared");allCalls+=cs.length;externalCalls+=cs.filter(x=>b.imports.includes(x)).length;}if(!["rng03","owners"].includes(p.name)){for(const n of a.names){need(!(n in globalBefore),"unique original core function");globalBefore[n]=a.defs[n];}for(const n of b.names){need(!(n in globalAfter),"unique candidate core function");globalAfter[n]=b.defs[n];}}}

 need(Object.keys(globalBefore).length===4005&&Object.keys(globalAfter).length===4012&&records.length===64,"complete original 4005 and composed 4012 runtime populations");
 for(let j=0;j<records.length;j++){
 const r=records[j],u=U.complete_units.find(x=>x.name===r.pin.name),p=P.complete_unit_inverses.find(x=>x.name===r.pin.name);
 need(!!u&&!!p&&same(id(u.candidate),id(r.pin))&&same(id(u.parent),id(p.after)),"every exact parent and candidate unit pin joined");
 need(u.changed_from_4011===["main_callforward_3908_v1_49","main_callforward_3908_v1_53","main_callforward_3908_v1_58"].includes(r.pin.name),"only three current parent units change");
 if(!u.changed_from_4011)need(same(id(r.pin),id(p.after))&&r.raw===raw(p.after),"whole current parent unit retained");
 }
 const replacementNames=C.changed_functions.map(e=>e.name),addedNames=C.added_functions.map(e=>e.name);
 need(same(replacementNames,["f64ad_accumulate","f64ad_retained_sum","f64permview_plain_v1","f64mixed3128_linear_step","f64clonejoin_previous_backward","sd_permute_tensor","softmin_protocol_previous_command","f64ad_node_valid","f64ad_chain_check","typedclone2711_previous_tensor_row_release","f64ad_backward"])&&same(addedNames,["f64permute_axes_valid_v1","f64permute_grad_alias_v1","f64permute_seed_v1","f64permute_pullback_v1","f64permute_accumulate_v1","f64mean_noad_reduce_v1","f64mean_ad_reduce_v1"])&&C.moves.length===0&&I.candidate_units.length===7&&same(I.candidate_units.map(r=>r.name),["main_callforward_3908_v1_32","main_callforward_3908_v1_41","main_callforward_3908_v1_42","main_callforward_3908_v1_49","main_callforward_3908_v1_54","main_callforward_3908_v1_58","main_callforward_3908_v1_53"]),"exact cumulative eleven replacements and seven helpers; no moves");
 for(const e of C.changed_functions)need(globalBefore[e.name]===e.before.source&&globalAfter[e.name]===e.after.source,"whole reviewed function replacement "+e.name);
 for(const e of C.added_functions)need(!(e.name in globalBefore)&&globalAfter[e.name]===e.raw,"whole reviewed additional function "+e.name);
 for(const n of Object.keys(globalBefore))if(!replacementNames.includes(n))need(globalBefore[n]===globalAfter[n],"whole unchanged core body "+n);
 const newMeanStructure=[];
 let checkedMeanEdits=0;
 for(const change of F.changed_functions){
  need(same(H.identity(change.before.source),id(change.before))&&same(H.identity(change.after.source),id(change.after)),"complete current function delta identities "+change.name);
  let current=change.before.source;
  for(const edit of change.literal_edits){need(current.slice(edit.offset,edit.offset+edit.before.length)===edit.before,"mean delta exact forward "+change.name);current=current.slice(0,edit.offset)+edit.after+current.slice(edit.offset+edit.before.length);checkedMeanEdits++;}
  need(current===change.after.source&&current===globalAfter[change.name],"actual new function is complete reviewed forward "+change.name);
  for(const edit of [...change.literal_edits].reverse()){need(current.slice(edit.offset,edit.offset+edit.after.length)===edit.after,"mean delta exact inverse "+change.name);current=current.slice(0,edit.offset)+edit.before+current.slice(edit.offset+edit.after.length);}
  need(current===change.before.source,"whole mean function inverse "+change.name);
  newMeanStructure.push({name:change.name,before:shape(change.before.source),after:shape(change.after.source)});
 }
 need(checkedMeanEdits===8&&F.added_helper.source===globalAfter.f64mean_ad_reduce_v1&&same(H.identity(F.added_helper.source),id(F.added_helper)),"exact eight edits and one whole mean helper");
 newMeanStructure.push({name:"f64mean_ad_reduce_v1",after:shape(F.added_helper.source)});
 const providers={},ordinal=Object.fromEntries(records.map((r,i)=>[r.pin.name,i])),functionEdges={};
 for(const r of records){for(const n of r.parsed.exports){need(!(n in providers)&&n in r.parsed.defs,"unique exported provider");providers[n]={unit:r.pin.name,ABI:r.parsed.signatures[n]};}}
 const metrics=[],inverses=[];
 for(let index=0;index<records.length;index++){const r=records[index],old=oldRecords[index],p=r.parsed,q=old.parsed;
 for(const n of p.imports){const pr=providers[n];need(!!pr&&same(pr.ABI,p.signatures[n])&&ordinal[pr.unit]<index,"every external has exact earlier provider ABI");}
 for(const n of p.names)functionEdges[r.pin.name+":"+n]=calls(p.defs[n]).map(t=>r.pin.name+":"+(t in p.defs?t:"@"+providers[t].unit+":"+t));
 if(!["rng03","owners"].includes(r.pin.name)){const additions=C.added_functions.filter(a=>a.unit===r.pin.name).map(a=>a.name),outgoing=C.moves.filter(m=>m.from_unit===r.pin.name).map(m=>m.name),incoming=C.moves.filter(m=>m.to_unit===r.pin.name).map(m=>m.name),roots=q.names.filter(n=>!outgoing.includes(n)).concat(additions,incoming),local=new Set(roots),active=new Set(),done=new Set(),order=[];function visit(n){if(done.has(n))return;need(!active.has(n),"strict acyclic local DFS");active.add(n);for(const t of calls(p.defs[n]))if(local.has(t))visit(t);active.delete(n);done.add(n);order.push(n);}for(const n of roots)visit(n);
 const imports=[...new Set(roots.flatMap(n=>calls(p.defs[n])).filter(n=>!local.has(n)))].sort(),exports=q.exports.filter(n=>!outgoing.includes(n)).concat(additions,incoming);
 if(changes.has(r.pin.name))need(same(order,p.names)&&same(imports,p.imports)&&same(exports,p.exports),"strict complete local DFS, sorted imports and original-plus-added exports "+r.pin.name);else need(r.raw===old.raw,"whole unmodified historically validated unit "+r.pin.name);
 let reproduced=q.header+"exports("+exports.join(",")+")\n"+imports.map(n=>p.external[n]).join("")+order.map(n=>p.defs[n]).join("");if(changes.has(r.pin.name))need(reproduced===r.raw,"whole candidate unit reconstruction");
 const restoredDefs={...p.defs};for(const e of C.changed_functions)if(e.unit===r.pin.name)restoredDefs[e.name]=e.before.source;for(const e of C.added_functions)if(e.unit===r.pin.name)delete restoredDefs[e.name];
 const restored=q.header+"exports("+q.exports.join(",")+")\n"+q.imports.map(n=>q.external[n]).join("")+q.names.map(n=>restoredDefs[n]).join("");need(restored===old.raw,"whole source unit inverse to corrected current SOURCE");
 inverses.push({name:r.pin.name,before:old.pin,after:r.pin,restored:H.identity(restored),whole_inverse:true});}
 metrics.push({name:r.pin.name,pin:r.pin,definitions:p.names.length,signatures:Object.keys(p.signatures).length,imports:p.imports.length,exports:p.exports.length,blocks:p.blocks,instructions:p.instructions});}
 const visiting=new Set(),finished=new Set(),order=[];function globalVisit(k){if(finished.has(k))return;need(!visiting.has(k),"whole scoped call graph acyclic");visiting.add(k);for(let v of functionEdges[k]){if(v.includes(":@"))v=v.slice(v.indexOf(":@")+2);need(v in functionEdges,"complete scoped callee resolution");globalVisit(v);}visiting.delete(k);finished.add(k);order.push(k);}for(const k of Object.keys(functionEdges))globalVisit(k);
 need(allCalls===45404&&externalCalls===31835&&externalCalls<32768&&nativeDefinitions===4040&&Object.keys(providers).length===4023,"complete candidate graph and original strict external-call limit");

 const baseOrder=plan.whole_current_aggregate_definition_order,header=S.complete_aggregate_reconstruction_descriptor.fixed_header;
 need(Array.isArray(baseOrder)&&baseOrder.length===4005&&new Set(baseOrder).size===4005,"whole base aggregate definition order");
 const baseAggregate=header+baseOrder.map(n=>globalBefore[n]).join("");need(same(H.identity(baseAggregate),id(S.complete_source_identity)),"complete reconstructed corrected base aggregate");
 const aggregateOrder=baseOrder.concat(addedNames),aggregate=header+aggregateOrder.map(n=>globalAfter[n]).join(""),aggregateIdentity=H.identity(aggregate);
 const parentDefs={...globalAfter};
 for(const change of F.changed_functions)parentDefs[change.name]=change.before.source;
 delete parentDefs.f64mean_ad_reduce_v1;
 const parentAggregate=header+baseOrder.concat(PC.added_functions.map(x=>x.name)).map(n=>parentDefs[n]).join("");
 need(same(H.identity(parentAggregate),id(P.candidate_source)),"whole candidate inverse to exact current4011 parent aggregate");
 const restored={...globalAfter};for(const e of C.changed_functions)restored[e.name]=e.before.source;for(const e of C.added_functions)delete restored[e.name];need(header+baseOrder.map(n=>restored[n]).join("")===baseAggregate,"whole candidate aggregate inverse to exact current SOURCE");
 const joint=raw(I.owner_probe),jp=parse(joint),baseOwner=records.at(-1);
 need(baseOwner.pin.name==="owners"&&baseOwner.raw===oldRecords.at(-1).raw&&records[0].raw===oldRecords[0].raw,"whole original Owner and rng support unchanged");
 let jointCalls=0,jointExternal=0;for(const n of jp.names){const cs=calls(jp.defs[n]);jointCalls+=cs.length;jointExternal+=cs.filter(x=>jp.imports.includes(x)).length;}
 let ownerCalls=0,ownerExternal=0;for(const n of baseOwner.parsed.names){const cs=calls(baseOwner.parsed.defs[n]);ownerCalls+=cs.length;ownerExternal+=cs.filter(x=>baseOwner.parsed.imports.includes(x)).length;}
 need(allCalls-ownerCalls+jointCalls===45412&&externalCalls-ownerExternal+jointExternal===31842&&31842<32768,"complete qualification probe actual call budgets");
 const probeEdges={};
 for(const [key,edges]of Object.entries(functionEdges))if(!key.startsWith("owners:"))probeEdges[key]=edges.map(v=>v.includes(":@")?v.slice(v.indexOf(":@")+2):v);
 for(const imported of jp.imports){const pr=providers[imported];need(!!pr&&pr.unit!=="owners"&&ordinal[pr.unit]<records.length-1&&same(pr.ABI,jp.signatures[imported]),"whole probe exact earlier provider ABI");}
 for(const name of jp.names)probeEdges["owners:"+name]=calls(jp.defs[name]).map(target=>{need(target in jp.signatures,"whole probe declared callee");return target in jp.defs?"owners:"+target:providers[target].unit+":"+target;});
 const probeActive=new Set(),probeDone=new Set();
 function probeVisit(key){if(probeDone.has(key))return;need(key in probeEdges&&!probeActive.has(key),"whole probe scoped graph resolved and acyclic");probeActive.add(key);for(const target of probeEdges[key])probeVisit(target);probeActive.delete(key);probeDone.add(key);}
 for(const key of Object.keys(probeEdges))probeVisit(key);
 need(probeDone.size===nativeDefinitions-baseOwner.parsed.names.length+jp.names.length,"whole probe scoped definition population");
 for(const name of ["rng03","owners"]){const r=records.find(r=>r.pin.name===name);inverses.push({name,before:r.pin,after:r.pin,restored:H.identity(r.raw),whole_inverse:true});}
 const runtimeRecord={path:"runtime.hepta",sha256:aggregateIdentity.sha256,functions:4012,blocks:(aggregate.match(/^block /gm)||[]).length,instructions:(aggregate.match(/ = /g)||[]).length};
 const candidateManifest={schema:"heptatorch.complete-runtime-source.v1",name:"f64-mean-ad-native-fixture-v1",runtime:runtimeRecord,units:records.map(r=>({name:r.pin.name,path:"units/"+r.pin.name+".hepta",sha256:r.pin.sha256}))};
 return {schema:"heptatorch.f64.mean-ad.corrected-source-native-fixture-construction.v1",base_SOURCE:I.base_source,base_SOURCE_snapshot:I.base_SOURCE_snapshot,component:I.component,parent_construction:I.parent_construction,parent_component:I.parent_component,complete_unit_inputs:I.complete_unit_inputs,function_component:I.function_component,complete_new_mean_function_structure:newMeanStructure,new_mean_literal_edits_checked:checkedMeanEdits,complete_probe_earlier_provider_ABIs:true,complete_probe_scoped_acyclic_graph_nodes:probeDone.size,current_parent_source:H.identity(parentAggregate),unchanged_current_parent_units:61,whole_current_parent_aggregate_inverse:true,checked:checks.length,source_only:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,base_source:H.identity(baseAggregate),candidate_source:aggregateIdentity,main:{core_functions:4012,native_definitions:nativeDefinitions,global_exports:Object.keys(providers).length,all_calls:allCalls,external_calls:externalCalls,objects:64},probe:{all_calls:45412,external_calls:31842,owner_probe:I.owner_probe},complete_unit_metrics:metrics,complete_unit_inverses:inverses,original_function_bodies_changed:replacementNames,original_function_bodies_unchanged:3994,added_functions:addedNames,complete_fixed_moves:C.moves,complete_changed_unit_DFS_and_sorted_imports:true,complete_all_unit_earlier_provider_ABIs:true,unmodified_units_retain_original_checker_validation:true,complete_scoped_acyclic_graph_nodes:order.length,aggregate_reconstruction:{fixed_header:header,base_plan:S.complete_plan_manifest,base_order_field:"whole_current_aggregate_definition_order",appended_functions:addedNames,whole_original_aggregate_inverse:true},manifest:candidateManifest};
}
