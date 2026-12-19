function reviewMainSaved6Core(input,built,U) {
"use strict";
let checks=0;
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function need(ok,label){checks++;if(!ok)throw Error(label);}
const memo=new Map();function identity(raw){if(!memo.has(raw))memo.set(raw,U.identity(raw));return memo.get(raw);}
need(equal(U.identity(input.scoped_parser),{bytes:31169,sha256:"8dcfe6a65b38c264a4eeb652400b9114bdc2586ea053f3a27c26466c2644ae05"}),"complete original scoped reviewer");
const S=new Function(input.scoped_parser+"\nreturn createScopedSupportReview;")()(identity);
const original=S.parse(input.main_source),aggregate=S.parse(built.source),rng=S.parse(input.rng,true),owner=S.parse(input.Owner,true);
need(original.functions===3727&&aggregate.functions===3777&&rng.functions===18&&owner.functions===10,"complete source definition counts");
need(Object.keys(owner.imports).length===21,"exact Owner import population");
need(equal(identity(built.source),built.report.source)&&equal(identity(input.Owner),built.report.Owner)&&equal(identity(input.rng),built.report.rng),"complete actual source/Owner/RNG identities");
const modules={aggregate,rng03:rng},providers={};
for(const n of rng.exports)if(!Object.hasOwn(aggregate.definitions,n))providers[n]="rng03";
const dag=S.dag(modules,providers);need(dag===3795,"entire scoped call graph complete and acyclic");
const changed=new Set(built.report.complete8_replacement_ledger.map(x=>x.name)),affected=new Set([...changed,...built.report.complete50_added_functions.map(x=>x.name)]);
need(changed.size===8&&affected.size===58,"exact affected population");
const N="[A-Za-z_][A-Za-z_0-9]*";
function control(body,signature,label){
 const types=S.signatureTypes(body),blocks=new Map();let current=null,entry=null,assignments=0;
 for(const line of body.split("\n")){
  if(line.startsWith("fn ")){const m=/ entry\(([^)]*)\)$/.exec(line);need(Boolean(m),label+" entry");entry=m[1];continue;}
  if(line.startsWith("block ")){const m=/^block ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\)$/.exec(line);need(Boolean(m)&&!blocks.has(m[1])&&(!current||current.term!==null),label+" exact block");current={args:m[2]?m[2].split(",").map(x=>x.split(":")[1]):[],term:null};blocks.set(m[1],current);continue;}
  if(line==="end"){need(current&&current.term!==null,label+" final terminator");continue;}
  if(line==="")continue;
  need(current&&current.term===null&&line.startsWith("  "),label+" no instruction after terminator");
  if(line.includes(" = ")){assignments++;continue;}
  need(/^  (branch |jump |ret\()/.test(line),label+" recognized terminator");current.term=line;
 }
 need(blocks.has(entry)&&equal(blocks.get(entry).args,signature[0]),label+" entry ABI");
 let edges=0,maxArgs=0;
 function args(raw){const names=raw?raw.split(","):[];need(names.every(n=>Object.hasOwn(types,n)),label+" declared branch/return values");return names.map(n=>types[n]);}
 function edge(to,raw){need(blocks.has(to)&&equal(args(raw),blocks.get(to).args),label+" exact edge ABI "+to);edges++;}
 for(const b of blocks.values()){
  maxArgs=Math.max(maxArgs,b.args.length);const line=b.term;need(typeof line==="string",label+" one terminator per block");
  if(line.startsWith("  branch ")){const m=new RegExp("^  branch ("+N+") ("+N+")\\(([^)]*)\\) ("+N+")\\(([^)]*)\\)$").exec(line);need(Boolean(m)&&types[m[1]]==="bool",label+" boolean branch");edge(m[2],m[3]);edge(m[4],m[5]);}
  else if(line.startsWith("  jump ")){const m=new RegExp("^  jump ("+N+")\\(([^)]*)\\)$").exec(line);need(Boolean(m),label+" complete jump");edge(m[1],m[2]);}
  else {const m=/^  ret\(([^)]*)\)$/.exec(line);need(Boolean(m)&&equal(args(m[1]),signature[1]),label+" exact return ABI");}
 }
 const values=Object.keys(types).length;need(blocks.size<=256&&maxArgs<=16&&values<=2047,label+" unchanged block/argument/typed-value bounds");
 return {blocks:blocks.size,assignments,terminators:blocks.size,edges,max_block_arguments:maxArgs,distinct_typed_values:values};
}
const functionMetrics=[],affectedReviews=[],supportReviews=[];
const totals={call_sites:0,blocks:0,assignments:0,terminators:0,edges:0,max_blocks:0,max_block_arguments:0,max_distinct_typed_values:0};
for(const [name,body]of Object.entries(aggregate.definitions)){
 const start=checks,detail=S.node("aggregate",name,modules,providers),cfg=control(body,aggregate.signatures[name],name);
 totals.call_sites+=detail.complete_direct_call_instructions.length;
 for(const key of ["blocks","assignments","terminators","edges"])totals[key]+=cfg[key];
 totals.max_blocks=Math.max(totals.max_blocks,cfg.blocks);totals.max_block_arguments=Math.max(totals.max_block_arguments,cfg.max_block_arguments);totals.max_distinct_typed_values=Math.max(totals.max_distinct_typed_values,cfg.distinct_typed_values);
 functionMetrics.push({name,identity:identity(body),call_sites:detail.complete_direct_call_instructions.length,...cfg,explicit_control_checks:checks-start,complete_original_scoped_ABI_reader_passed:true});
 if(affected.has(name))affectedReviews.push({...detail,control:cfg});
}
for(const name of Object.keys(rng.definitions)){const detail=S.node("rng03",name,modules,providers);supportReviews.push({...detail,control:control(detail.complete_body,rng.signatures[name],"rng03::"+name)});}
const ownerImports=[],ownerCalls=[],ownerControl=[];
for(const [name,signature]of Object.entries(owner.imports)){
 const where=S.resolve("aggregate",name,modules,providers),actual=modules[where[0]].signatures[where[1]];
 need(equal(actual,signature),"actual merged Owner import ABI "+name);
 ownerImports.push({name,provider:where.join("::"),signature,complete_callee_body:identity(modules[where[0]].definitions[where[1]])});
}
for(const [name,body]of Object.entries(owner.definitions)){
 const types=S.signatureTypes(body);ownerControl.push({name,...control(body,owner.signatures[name],"Owner::"+name)});
 for(const [index,line]of body.split("\n").entries())if(line.includes(" = call(")){
  const m=/^  ([A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]*(?:,[A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]*)*) = call\(([^)]*)\) \{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}$/.exec(line);
  need(Boolean(m)&&Object.hasOwn(owner.signatures,m[3]),"complete declared Owner call "+name);
  const a=m[2]?m[2].split(","):[],signature=owner.signatures[m[3]];
  need(a.every(n=>Object.hasOwn(types,n))&&equal(a.map(n=>types[n]),signature[0])&&equal(m[1].split(",").map(n=>n.split(":")[1]),signature[1]),"Owner exact actual argument/result ABI "+name+" -> "+m[3]);
  ownerCalls.push({function:name,line:index+1,instruction:line,callee:m[3],signature,provider:Object.hasOwn(owner.definitions,m[3])?"Owner::"+m[3]:ownerImports.find(x=>x.name===m[3]).provider});
 }
}
const preservation=[];
for(const [name,body]of Object.entries(original.definitions)){
 need(Object.hasOwn(aggregate.definitions,name)&&equal(original.signatures[name],aggregate.signatures[name]),"all original main ABIs "+name);
 if(!changed.has(name))need(aggregate.definitions[name]===body,"unchanged full main body "+name);
 preservation.push({name,ABI_unchanged:true,body_unchanged:!changed.has(name)});
}
need(built.report.all348_main_added_bodies_unchanged===true&&built.report.whole_global_inverse===true&&built.report.whole_coordinate_inverse===true,"whole source invariants");
const semantic=[];function gate(ok,label){need(ok,label);semantic.push({label,pass:true});}
function body(name){need(Object.hasOwn(aggregate.definitions,name),"whole semantic body "+name);return aggregate.definitions[name];}
function calls(name,target){return aggregate.calls[name].includes(target);}
const scope=built.scope_mapping;
gate(built.report.complete_exclusion63_mapping.length===63&&built.report.complete_exclusion63_mapping.filter(x=>x.cloned).length===19,"63 exact original-domain providers:44 reused and19 isolated");
gate(calls("retainedfreed57_v1_select",scope.ranknf32dag_extended),"retained error7 requires original extended exclusion");
gate(calls(scope.ranknf32dag_extended,scope.ranknf32dag_previous_node)&&calls(scope.ranknf32dag_extended,scope.ranknf32dag_graph),"entire original previous-node exclusion and graph order preserved");
for(const n of ["saved6prefix_v1_select","saved6prefix_v1_execute"])gate(calls(n,scope.ranknf32dag_graph),"strict original graph used by "+n);
gate(calls("saved6prefix_v1_probe",scope.ranknf32dag_node_local)&&calls("saved6prefix_v1_probe",scope.ranknf32dag_mark_parent),"probe uses isolated original node and mark predicates");
gate(body(scope.ranknmmad3128_leaf)===original.definitions.owned_rankn_adam_previous_ranknmmad3128_leaf,"original no-owned leaf alias retained");
for(const n of ["ranknmmad3128_basic","ranknmmad3128_geometry"])gate(body(scope[n]).includes('"value":312'),"original owned312 zero gate retained in "+n);
gate(body("saved6prefix_v1_request")===input.helpers.saved6prefix_v1_request,"entire wire request predicate unchanged");
for(const n of ["saved6prefix_v1_select","saved6prefix_v1_execute"])gate(calls(n,"ranknmmad3128_seed"),"original explicit seed guard in "+n);
const check=built.current_mapping.ranknf32dag_check;
for(const n of ["saved6prefix_v1_probe","saved6prefix_v1_run"])gate(calls(n,check)&&body(n).includes('"value":6'),"actual original Saved6 witness/check in "+n);
for(const n of ["ranknf64partial_clear","hold_release","finish_command"])gate(calls("saved6prefix_v1_execute",n),"original prepared work cleanup "+n);
gate(body("saved6prefix_v1_prepare").split('"function":"retainedfreed57_v1_audit"').length===3,"complete pre- and post-preparation audit");
gate(calls("saved6prefix_v1_prepare","saved6prefix_v1_probe")&&body("saved6prefix_v1_prepare").includes('block clear_alias(')&&body("saved6prefix_v1_prepare").includes('"value":80'),"Hold alias clear and stale-witness recheck before final audit");
for(const [n,c]of [
 ["ranknshared147_query_lookup","ranknmmad3128_plain"],["rankngraph147_query_lookup","ranknshared147_query_lookup"],["rankngraph147_query_lookup","ranknmmad3128_plain"],["rankngraph147_query_lookup","stridedchain2414_incoming_valid"],
 ["owner69_f32_strided_view","rng_strided_view"],["ranknf32fill3394_candidate","f64ranknfill3219_candidate"],
 ["ranknf32dag_public_matmul","matmul"],["ranknlegacy202_query_lookup","rankn_previous_public_node"],["ranknlegacy202_query_lookup","u1524_rankn_leaf_descriptor_valid"],
 ["rankn_i64_unary_tensor","rankn_bool_bitwise_not_previous_unary_tensor"]
])gate(calls(n,c),"complete old guard/fallback remains "+n+" -> "+c);
gate(calls("ranknmmad3128_query_lookup","main3722retain_any")&&calls("ranknmmad3128_query_lookup","ranknlegacy202_query_lookup"),"main202 normal-retained/owned first path preserved before new legacy fallback");
gate(body("backward_command")===original.definitions.backward_command,"complete main ordinary backward dispatch unchanged");
for(const n of ["runtime_default_scalar_dtype_set","runtime_default_scalar_dtype_command"])gate(body(n)===original.definitions[n],"default scalar command unchanged "+n);
gate(body("mainsaved6_previous_command_argument").replace(/^fn mainsaved6_previous_command_argument\(/,"fn command_argument(")===original.definitions.command_argument,"complete main public argument fallback alias");
gate(body("rankn_bool_bitwise_not_previous_unary_tensor").replace(/^fn rankn_bool_bitwise_not_previous_unary_tensor\(/,"fn rankn_i64_unary_tensor(")===original.definitions.rankn_i64_unary_tensor,"complete main I64 fallback alias");
const closures=["retainedfreed57_v1_prepare","saved6prefix_v1_prepare"].map(root=>({root,complete_scoped_members:S.closure([["aggregate",root]],modules,providers)}));
need(affectedReviews.length===58&&supportReviews.length===18,"all modified and support function reviews included");
return {schema:"heptatorch.main3727-saved6.complete-source-review.v1",status:"PASS_COMPLETE_SOURCE_ABI_CFG_CALL_AND_PRESERVATION_ONLY",
 source:identity(built.source),Owner:identity(input.Owner),rng:identity(input.rng),original_scoped_reviewer:U.identity(input.scoped_parser),
 counts:{explicit_checks:checks,aggregate_functions:aggregate.functions,support_functions:rng.functions,Owner_functions:owner.functions,Owner_imports:21,scoped_call_DAG_nodes:dag,...totals},
 complete_function_metrics:functionMetrics,complete58_modified_function_reviews:affectedReviews,complete18_support_function_reviews:supportReviews,
 complete21_Owner_import_bindings:ownerImports,complete_Owner_actual_call_instructions:ownerCalls,complete_Owner_control_metrics:ownerControl,
 complete3727_main_preservation:preservation,complete_semantic_source_gates:semantic,complete_preparation_closures:closures,
 boundaries:{source_only:true,VM_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,native_qualified:false,qualification:"HOLD",
 selected_domain:"The complete original strict family0 F32 matmul domain; extra main owned/loss/unary domains gain no new error-commit qualification.",
 intrinsic_proof:"Changed/new whole instructions derive from complete byte-bound originals; all actual call/CFG/return types are checked. This reader does not replace original compiler intrinsic validation or SSA dominance checks.",
 memory_proof:"Normal-return cleanup and selected commit guards are preserved in source; no new execution or trap-finally guarantee.",
 future_required:"Exact partition, original compiler/linker, complete public Owner trajectories and fixed Torch comparison on the combined source."}};
}
return reviewMainSaved6Core;