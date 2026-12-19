function reviewMain3722WholeSource(subject,identity,P){
"use strict";
let checks=0;const need=(ok,label)=>{checks++;if(!ok)throw Error("root main3722: "+label);};
const same=(a,b)=>P.eq(a,b);
const {source,main,parts,index,composition,draft}=subject;
need(same(identity(source),index.source),"complete received source identity");
need(same(identity(main),composition.parents.main),"complete actual fixed main identity");
need(same(composition.source,index.source)&&composition.functions===3722&&index.functions===3722,"exact composed target population");
need(composition.qualification==="HOLD"&&index.qualification==="HOLD","source-only qualification retained");
let offset=0;for(let i=0;i<index.parts.length;i++){const p=index.parts[i],raw=parts[i];need(p.ordinal===i&&p.offset===offset&&same(identity(raw),{bytes:p.bytes,sha256:p.sha256}),"complete ordinal part "+i);offset+=p.bytes;}
need(parts.join("")===source&&offset===index.source.bytes,"all complete parts concatenate without separators");
const old=P.strictSource(main),now=P.strictSource(source);
need(old.functions===3692&&now.functions===3722,"complete original source envelopes parsed");
const replacements=new Map(draft.replacements.map(r=>[r.name,r])),additions=new Map(draft.additions.map(r=>[r.name,r]));
need(replacements.size===2&&additions.size===30&&draft.replacements.length===2&&draft.additions.length===30,"complete final draft census");
need(same(composition.replaced,[...replacements.keys()])&&same(composition.added,[...additions.keys()]),"complete draft and composition names");
let unchanged=0;
for(const name of old.order){
 if(replacements.has(name)){const r=replacements.get(name);need(r.before===old.definitions[name]&&r.after===now.definitions[name],"complete replaced draft body "+name);need(same(old.signatures[name],now.signatures[name]),"unchanged public full ABI "+name);}
 else{need(now.definitions[name]===old.definitions[name],"whole unchanged main body "+name);unchanged++;}
}
for(const [name,row]of additions){need(!Object.hasOwn(old.definitions,name)&&now.definitions[name]===row.body,"whole added draft body "+name);P.originalFunctionChecks(name,row.body);need(same(identity(row.body),row.identity),"added full body pin "+name);}
for(const [name]of replacements)P.originalFunctionChecks(name,now.definitions[name]);
need(unchanged===3690&&composition.unchanged_main_functions===unchanged,"all original main functions accounted");
need(same(now.order,[...old.order,...additions.keys()]),"entire final original definition order");
need(composition.complete_derivation.length===32,"complete whole-source derivation ledger");
let forward=main;
const wholeSteps=[];
for(let i=0;i<composition.complete_derivation.length;i++){
 const e=composition.complete_derivation[i],before=forward;
 need(e.kind===(i<2?"replace":"append"),"explicit whole operation kind "+i);
 need(e.original.bytes===before.length&&e.offset_in_stage>=0,"stage original byte count "+i);
 need(before.slice(e.offset_in_stage,e.offset_in_stage+e.before.length)===e.before,"exact original interval "+i);
 if(e.kind==="replace"){const d=replacements.get(e.name);need(d&&d.before===e.before&&d.after===e.after&&P.count(before,e.before)===1,"unique entire replaced function "+i);}
 else{const d=additions.get(e.name);need(d&&e.before===""&&d.body===e.after&&e.offset_in_stage===before.length&&!before.includes(e.after),"exact end append "+i);}
 forward=before.slice(0,e.offset_in_stage)+e.after+before.slice(e.offset_in_stage+e.before.length);
 need(forward.length===e.derived.bytes,"stage derived exact byte count "+i);
 need(forward.slice(0,e.offset_in_stage)+e.before+forward.slice(e.offset_in_stage+e.after.length)===before,"whole coordinate single-stage inverse "+i);
 need(P.count(forward,e.after)===1&&forward.replace(e.after,e.before)===before,"whole global single-stage inverse "+i);
 if(i)need(same(composition.complete_derivation[i-1].derived,e.original),"full published stage pin chain "+i);
 wholeSteps.push({ordinal:i,kind:e.kind,name:e.name,offset:e.offset_in_stage,old_bytes:e.before.length,new_bytes:e.after.length,coordinate_inverse_equal:true,global_inverse_equal:true});
}
need(forward===source,"complete forward composition equal entire received candidate");
let reverse=source;
for(let i=composition.complete_derivation.length-1;i>=0;i--){const e=composition.complete_derivation[i];need(reverse.slice(e.offset_in_stage,e.offset_in_stage+e.after.length)===e.after,"reverse complete interval "+i);reverse=reverse.slice(0,e.offset_in_stage)+e.before+reverse.slice(e.offset_in_stage+e.after.length);}
need(reverse===main,"entire inverse restores exact complete fixed main");
const graph=P.callGraph(old.definitions,now.definitions);
need(same(graph,composition.whole_call_ABI_and_DAG),"fresh complete source call graph equals frozen report");
need(graph.whole_call_sites===41385&&graph.unique_internal_edges===19735&&graph.acyclic&&graph.functions===3722,"all actual calls and functions included");
let globalCallCensus=0;for(const n of now.order)globalCallCensus+=P.count(now.definitions[n]," = call(");
need(globalCallCensus===graph.whole_call_sites,"strict parser call census and complete arity checker agree");
const reverseCalls=new Map(old.order.map(n=>[n,[]]));
for(const [name,targets]of Object.entries(old.calls))for(const target of targets)if(reverseCalls.has(target))reverseCalls.get(target).push(name);
const changedNames=[...replacements.keys()],callers=new Set(),work=[...changedNames];
for(let i=0;i<work.length;i++)for(const caller of reverseCalls.get(work[i]))if(!callers.has(caller)){callers.add(caller);work.push(caller);}
const completeCallers=old.order.filter(n=>callers.has(n));
need(same(completeCallers,composition.complete_original_transitive_callers)&&completeCallers.length===138,"independent actual fixed-main complete transitive callers");
for(const [name,pin]of Object.entries(draft.complete_protected_current_main_bodies)){need(now.definitions[name]===old.definitions[name],"protected exact main body "+name);}
const alias=now.definitions.main3692compat_previous_backward_command;
need(alias===old.definitions.backward_command.replace(/^fn backward_command\(/,"fn main3692compat_previous_backward_command("),"entire original fallback aliased with only declaration rename");
need(now.definitions.gradient_assign.endsWith(draft.retained_assignment_tail.complete_tail),"whole retained assignment tail preserved");
need(!source.includes("fn retainedfreed57_v1_prepare(")&&index.latest_retained_layer_included===false,"latest retained Owner layer explicitly excluded");
return{schema:"heptatorch.main3722.root-complete-source-reception.v1",status:"PASS_ROOT_COMPLETE_SOURCE_RECEPTION",checks,
 source:identity(source),parents:composition.parents,functions:now.functions,blocks:now.blocks,instructions:now.instructions,
 complete_parts_received:index.parts.length,all_complete_parts_verified:true,
 unchanged_main_functions:unchanged,replaced:[...replacements.keys()],added:[...additions.keys()],
 complete_whole_source_derivation_replayed:true,complete_global_single_stage_inverses:true,
 complete_coordinate_single_stage_inverses:true,complete_final_inverse_restores_main:true,complete_steps:wholeSteps,
 published_intermediate_SHA256_chain_bound:true,each_intermediate_full_source_SHA256_recomputed_by_root:false,
 complete_call_graph:graph,complete_transitive_callers:composition.complete_original_transitive_callers,
 original_fallback_whole_body_preserved:true,gradient_assignment_whole_old_tail_preserved:true,
 all_full_function_bodies_bound_to_previously_reviewed_draft:true,
 latest_retained_layer_included:false,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,
 full_PyTorch_rewrite_complete:false,qualification:"HOLD"};
}
