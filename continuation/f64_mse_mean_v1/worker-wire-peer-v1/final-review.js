function createWorkerWirePeer(U,Git) {
function id(raw){return {blob_sha:Git(raw,U),...U.identity(raw)};}
function run(input,sources){
 const checks=[],raw={},reads=[];
 function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw Error(label);}
 for(const [role,pin]of Object.entries(input.sources)){
  need(typeof sources[role]==="string","whole source "+role);
  const got=id(sources[role]);need(got.blob_sha===pin.blob_sha&&got.bytes===pin.bytes&&got.sha256===pin.sha256,"identity "+role);
  raw[role]=sources[role];reads.push({role,pin,computed:got});
 }
 for(const row of input.exact_source_assertions){
  need(row.all.every(s=>raw[row.role].includes(s)),row.label);
 }
 const pop=JSON.parse(raw.fixed21_cases),selected=pop.cases.filter(c=>c.native_scope==="CURRENT_CONTIGUOUS_F64_MSE_CANDIDATE");
 need(pop.case_count===21&&pop.cases.length===21,"entire original21");
 need(selected.map(c=>c.ordinal).join(",")==="5,6,7,8,9,10,11,12,13,14,15,16,17,18,20","exact15 native");
 need(pop.cases.filter(c=>c.expected_outcome==="observe_saved_version_error").map(c=>c.ordinal).join(",")==="16,17,18","three Saved cases");
 const shared=JSON.parse(raw.shared_fixture);
 need(shared.case_count===1&&shared.cases.length===1&&shared.cases[0].steps.length===2,"one separate two-step shared case");
 need(shared.original_fixed21_population.blob_sha===input.sources.fixed21_cases.blob_sha,"unchanged original21 parent");
 const gap={no_case_failure_window:!raw.observer.includes("complete_native_failure_window"),no_error_opcodes:!raw.observer.includes("native_opcodes"),no_wire_failure_binder:!raw.wire.includes("bind_expected_native_error")};
 need(Object.values(gap).every(x=>!x),"corrected SOURCE refusal window/opcodes/original binder");
 const ledger=JSON.parse(raw.fix_ledger),inverse=[];
 need(ledger.complete_derivations.length===2,"exact two repaired production bodies");
 for(const row of ledger.complete_derivations){
  const roles=row.role==="native_observer"?["old_observer","observer"]:["old_wire","wire"];
  need(row.complete_before===raw[roles[0]]&&row.complete_after===raw[roles[1]],"complete before/after "+row.role);
  let forward=row.complete_before;
  for(const edit of row.edits){
   need(forward.slice(edit.offset,edit.offset+edit.before.length)===edit.before,"exact forward text/offset "+row.role+"/"+edit.ordinal);
   forward=forward.slice(0,edit.offset)+edit.after+forward.slice(edit.offset+edit.before.length);
  }
  need(forward===row.complete_after,"whole forward "+row.role);
  let reverse=forward;
  for(const edit of [...row.edits].reverse()){
   need(reverse.slice(edit.offset,edit.offset+edit.after.length)===edit.after,"exact reverse text/offset "+row.role+"/"+edit.ordinal);
   reverse=reverse.slice(0,edit.offset)+edit.before+reverse.slice(edit.offset+edit.after.length);
  }
  need(reverse===row.complete_before,"whole inverse "+row.role);
  inverse.push({role:row.role,edits:row.edits.length,before:id(reverse),after:id(forward),complete_equal:true});
 }
 need(inverse.reduce((a,x)=>a+x.edits,0)===7,"all seven changes only");
 const controls=[
  {label:"expected57",native_error:true,status:6,opcodes:[57]},
  {label:"wrong66",native_error:true,status:6,opcodes:[66]},
  {label:"wrong13",native_error:true,status:6,opcodes:[13]},
  {label:"wrong_status",native_error:true,status:5,opcodes:[57]},
  {label:"not_native_error",native_error:false,status:6,opcodes:[57]}
 ].map(x=>({...x,historical_classifies_saved:x.native_error&&x.status===6,current_classifies_saved:x.native_error&&x.status===6&&JSON.stringify(x.opcodes)==="[57]",strict57:x.native_error&&x.status===6&&JSON.stringify(x.opcodes)==="[57]"}));
 need(controls[0].strict57&&!controls[1].strict57&&!controls[2].strict57&&!controls[1].current_classifies_saved&&!controls[2].current_classifies_saved&&controls[1].historical_classifies_saved&&controls[2].historical_classifies_saved,"NON_NATIVE historical wrong-opcode cases now rejected");
 return {schema:"heptatorch.f64-mse.worker-wire-peer.v1",status:"PASS_FINITE_WORKER_WIRE_SOURCE_AFTER_SAVED_BINDING_FIX",scope:input.scope,
  actual_CPython:false,actual_native:false,actual_Torch:false,refs_written:false,
  complete_input_reads:reads,checks,source_checks:checks.length,complete_two_body_inverse:inverse,
  NON_NATIVE_models:{scope:"Only explicit classifier predicates, not original Owner/frame execution",complete_models:controls},
  findings:input.findings,manual_function_review:input.manual_function_review,
  complete_blocker_source:input.complete_blocker_source,
  limitations:["No public installation/activation qualification","No original graph/SSA or 135/126 population rerun","No Python compiler, native process, Torch or actual Owner","Partial locals in a failed fixed21 training row are not guaranteed; completed case rows and caller-retained shared progress are preserved"]};
}
return {run,identity:id};
}
