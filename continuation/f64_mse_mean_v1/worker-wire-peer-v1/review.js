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
 need(Object.values(gap).every(Boolean),"original SOURCE refusal binding gap");
 const controls=[
  {label:"expected57",native_error:true,status:6,opcodes:[57]},
  {label:"wrong66",native_error:true,status:6,opcodes:[66]},
  {label:"wrong13",native_error:true,status:6,opcodes:[13]},
  {label:"wrong_status",native_error:true,status:5,opcodes:[57]},
  {label:"not_native_error",native_error:false,status:6,opcodes:[57]}
 ].map(x=>({...x,current_classifies_saved:x.native_error&&x.status===6,strict57:x.native_error&&x.status===6&&JSON.stringify(x.opcodes)==="[57]"}));
 need(controls[0].strict57&&!controls[1].strict57&&!controls[2].strict57&&controls[1].current_classifies_saved&&controls[2].current_classifies_saved,"NON_NATIVE wrong-opcode classifier counterexample");
 return {schema:"heptatorch.f64-mse.worker-wire-peer.v1",status:"BLOCKED_SAVED_REFUSAL_FRAME_LINKAGE",scope:input.scope,
  actual_CPython:false,actual_native:false,actual_Torch:false,refs_written:false,
  complete_input_reads:reads,checks,source_checks:checks.length,
  NON_NATIVE_models:{scope:"Only explicit classifier predicates, not original Owner/frame execution",complete_models:controls},
  findings:input.findings,manual_function_review:input.manual_function_review,
  complete_blocker_source:input.complete_blocker_source,
  limitations:["No public installation/activation qualification","No original graph/SSA or 135/126 population rerun","No Python compiler, native process, Torch or actual Owner","Partial locals in a failed fixed21 training row are not guaranteed; completed case rows and caller-retained shared progress are preserved"]};
}
return {run,identity:id};
}
