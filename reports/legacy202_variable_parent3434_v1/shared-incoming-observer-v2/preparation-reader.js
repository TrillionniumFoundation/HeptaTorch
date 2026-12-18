function reviewNormal99SharedIncomingObserverPreparation(input,identity){
"use strict";
const need=(v,m)=>{if(!v)throw Error("shared incoming observer preparation: "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),checks=[];
function check(v,label){need(v,label);checks.push({label,passed:true});}
check(eq(identity(input.complete_original_input_raw),{bytes:268011,sha256:"c7ef172894765dbc6a9fe008b685d08645c88e707d7ee1c97a5af8bcbf110882"}),"whole original failed input");
const old=JSON.parse(input.complete_original_input_raw),p=JSON.parse(input.complete_current_input_raw);
check(p.schema==="heptatorch.legacy202-variable-parent3434.normal99-execution-input.v2","isolated strict corrected namespace");
const records=[];
for(const [kind,key]of [["observer","complete_boundary_reader"],["runner","complete_runner"],["executor","complete_executor"]]){
 const d=input.derivations[kind];check(d.complete_original===old[key]&&eq(identity(d.complete_original),d.original),"whole original "+kind);
 let s=d.complete_original;
 for(const [i,e]of d.edits.entries()){
  check(eq(identity(s),e.original)&&s.slice(e.at,e.at+e.before.length)===e.before&&s.split(e.before).length===2,kind+" stage "+i+" exact source premise");
  const n=s.slice(0,e.at)+e.after+s.slice(e.at+e.before.length);
  check(eq(identity(n),e.current)&&n.split(e.after).length===2&&n.replace(e.after,e.before)===s&&n.slice(0,e.at)+e.before+n.slice(e.at+e.after.length)===s,kind+" stage "+i+" entire forward and both inverses");s=n;
 }
 check(s===d.complete_current&&s===p[key]&&eq(identity(s),d.current),"whole current "+kind);
 records.push({kind,original:d.original,current:d.current,edits:d.edits.length});
}
check(input.derivations.observer.edits.length===10&&input.derivations.runner.edits.length===5&&input.derivations.executor.edits.length===1,"exact16 whole-source edits");
check(input.derivations.observer.complete_original.includes(input.derivations.observer.complete_original_census_body)&&input.derivations.observer.complete_current.includes(input.derivations.observer.complete_original_census_body),"entire original all-table/all-descriptor census unchanged");
for(const [key,pin]of Object.entries(p.fixed_code_identities))check(typeof p[key]==="string"&&eq(identity(p[key]),pin),"complete frozen component "+key);
const allowed=new Set(["schema","status","complete_boundary_reader","complete_runner","complete_executor","fixed_code_identities","qualification"]);
check(Object.keys(old).length===Object.keys(p).length,"same complete execution input keys");
for(const key of Object.keys(old))if(!allowed.has(key))check(eq(p[key],old[key]),"unchanged complete original input field "+key);
for(const key of Object.keys(old.fixed_code_identities))if(!["complete_boundary_reader","complete_runner","complete_executor"].includes(key))check(eq(p.fixed_code_identities[key],old.fixed_code_identities[key]),"unchanged complete fixed source pin "+key);
check(p.complete_public_plan.events.length===99&&p.complete_public_plan.capture_boundaries.length===9,"original99 events and9 boundaries remain whole");
const built=eval("("+p.complete_plan_builder+")")(p.complete_fixture,identity);check(eq(built,p.complete_public_plan),"complete original public plan regeneration");
check(p.complete_original_session===old.complete_original_session&&p.complete_original_engine===old.complete_original_engine&&p.complete_instrumented_engine===old.complete_instrumented_engine,"all original entry retry budgets and HIA execution semantics unchanged");
check(p.complete_tensor_capture===old.complete_tensor_capture&&p.complete_original_byte_delta===old.complete_original_byte_delta&&p.complete_original_final_empty_Owner_reader===old.complete_original_final_empty_Owner_reader,"all original capture, byte delta and final empty Owner predicates unchanged");
check(input.complete_original25_replay_result.status==="PASS_READ_ONLY_OBSERVER_REPLAY_OF_ORIGINAL25_NO_HIA_RERUN"&&!input.complete_original25_replay_result.HIA_VM_invoked,"previous actual pure-data replay scope");
check(eq(identity(JSON.stringify(input.complete_original25_replay_result,null,2)+"\n"),{bytes:226129,sha256:"79b7282697750cd5701937c98898c2b0a1c0664f4a0791b6f95ec6ebea80096c"}),"complete original25 read-only replay result identity");
check(input.complete_original25_replay_result.original_execution_status==="FAIL_NORMAL_PUBLIC_CAT_STACK_VARIABLE_PARENT_SOURCE_CASE"&&!input.complete_original25_replay_result.entire_99_case_qualified,"original actual failure is preserved, full99 still unqualified");
const facts=input.complete_original_source_functions,sourceRecords=[];
check(Object.keys(facts).length===49,"complete49 selected original source functions, not whole transitive closure");
for(const [name,f]of Object.entries(facts)){
 check(eq(identity(f.body),f.identity)&&f.body.startsWith("fn "+name+"(")&&f.body.endsWith("\nend\n")&&f.body.split("\nfn ").length===1,"entire original selected source "+name);
 if(f.original_published_fact)check(f.original_published_fact.complete_body===f.body&&eq(f.original_published_fact.identity,f.identity),"whole already published source fact "+name);
 else check(f.source_unit&&typeof f.source_unit.blob==="string"&&Number.isSafeInteger(f.source_offset)&&f.source_offset>=0,"full fixed original unit locator and offset "+name);
 sourceRecords.push({name,...f.identity,source_unit:f.source_unit??null,source_offset:f.source_offset??null});
}
return{schema:"heptatorch.normal99.shared-incoming-observer-preparation-review.v1",status:"PASS_SOURCE_AND_EXISTING_DATA_BINDING_ONLY_FULL99_PENDING",checks,check_count:checks.length,complete_source_derivation_summary:records,complete49_original_source_identities:sourceRecords,current_input:identity(input.complete_current_input_raw),observer:p.fixed_code_identities.complete_boundary_reader,runner:p.fixed_code_identities.complete_runner,executor:p.fixed_code_identities.complete_executor,unchanged_source:p.complete_source_index.source,original25_replay:identity(JSON.stringify(input.complete_original25_replay_result,null,2)+"\n"),new_HIA_execution:false,Owner_mutation:false,original_failed_input_modified:false,original_failed_report_modified:false};
}