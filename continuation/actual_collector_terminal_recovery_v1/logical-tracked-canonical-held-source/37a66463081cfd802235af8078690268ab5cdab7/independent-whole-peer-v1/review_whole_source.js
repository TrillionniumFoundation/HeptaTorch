"use strict";
function reviewCanonicalHeldWholeOriginal(H,parse,raw,X){
 const checks={},need=(v,s)=>{if(!v)throw Error("canonical-whole-SOURCE: "+s);checks[s]=(checks[s]||0)+1;};
 const can=v=>Array.isArray(v)?v.map(can):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,can(v[k])])):v;
 const equal=(a,b)=>JSON.stringify(can(a))===JSON.stringify(can(b));
 const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const keys=(v,ns)=>v&&typeof v==="object"&&!Array.isArray(v)&&equal(Object.keys(v).sort(),ns.slice().sort());
 const integer=v=>typeof v==="number"?Number.isSafeInteger(v):keys(v,["__exact_decimal_integer__"])&&/^-?(0|[1-9][0-9]*)$/.test(v.__exact_decimal_integer__);
 need(equal(H.identity(raw),X.original_identity)&&X.original_identity.blob_sha==="c2857c8acb36876f66a1fec7978823ece9bc4d58"&&X.original_identity.bytes===1578694&&X.original_identity.sha256==="8ac6e92724520f755b683613237410992050641523a580cf1fb9728779181a6a","fixed complete original report three identities");
 const exact=parse(raw),r=exact.value,F=X.fixture,W=X.wrapper,component=X.component,g=parse(X.gate_raw).value;
 need(raw.endsWith("\n")&&exact.raw_preserved===true,"complete raw JSON EOF and original LF");
 need(r.schema===W.expected_report.schema&&r.status===W.expected_report.status&&r.error===null,"exact successful current SOURCE schema status no error");
 need(r.composition_is_HELD===true&&r.actual_CPython===true&&r.actual_file_IO===true,"actual full SOURCE remains HELD");
 for(const k of ["native_admission_granted","actual_native","actual_Torch","actual_HIA_compiler","actual_Runtime_or_Tensor_Owner_operations","numerical_comparators_executed","old_qualification_transferred","full_PyTorch_qualification","actual_original322_method_controls_reexecuted","complete_Runtime_constructor_executed"])need(r[k]===false,"current refusal scope "+k);
 need(r.exact_complete_Runtime_constructor_AST_guard_executed===true&&r.current_complete_original_finite_helpers_and_plans_preserved===true,"full AST guard execution distinct from full Runtime construction");
 const root="/home/runner/work/HeptaTorch/HeptaTorch",scope="/home/runner/work/_temp/hia-logical-canonical-held-51464788138-1/";
 need(r.repository===root&&r.cwd===root&&g.repository===root&&g.cwd===root,"exact original source repository cwd");
 need(equal(r.fixture,X.fixture_pin)&&equal(W.fixture,X.fixture_pin),"current exact original fixture pin");
 const fields=["st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"];
 function custody(fact,pin,path){
  need(keys(fact,["path","identity","physical"])&&fact.path===path&&equal(fact.identity,id(pin)),"complete source physical fact path and identity");
  need(keys(fact.physical,fields)&&Object.values(fact.physical).every(integer),"all original physical fields retain integer types and exact large values");
  need(fact.physical.st_nlink===1&&Number.isSafeInteger(fact.physical.st_mode)&&(fact.physical.st_mode&0o170000)===0o100000&&fact.physical.st_size===pin.bytes,"regular single-link bounded source physical identity");
 }
 custody(r.fixture_custody,X.fixture_pin,root+"/"+X.fixture_pin.path);
 const registry=new Map(F.files.map(p=>[p.path,p]));
 need(F.files.length===854&&registry.size===854&&F.files.reduce((s,p)=>s+p.bytes,0)===106895388,"all854 fixed original and candidate inputs");
 need(equal(W.files.slice(0,854),F.files)&&W.files.length===858,"whole wrapper retained854 input prefix");
 need(keys(r.complete_inputs_before,[...registry.keys()])&&keys(r.complete_inputs_after,[...registry.keys()])&&equal(r.complete_inputs_before,r.complete_inputs_after),"complete854 before after physical custody equal");
 need(r.complete_fixed_file_count===854&&r.complete_source_bytes===106895388,"complete854 original report counts and bytes");
 for(const p of F.files)custody(r.complete_inputs_before[p.path],p,root+"/"+p.path);
 const python=F.files.filter(p=>p.path.endsWith(".py"));
 need(python.length===322&&equal(r.whole_program_compilation,python)&&r.complete_fixed_Python_file_count===322,"all322 complete Python compilation pins in original order");
 const groups=[["held_native_entry_controls",X.controls.held],["negative_binding_controls",X.controls.binding],["original_finite_binding_controls",X.controls.finite],["exact_empty_binary_boundary_controls",X.controls.empty]];
 need(r.executed_guard_and_rejection_controls===34,"all34 guard and boundary controls");
 for(const [field,expected]of groups){
  const rows=r[field];need(Array.isArray(rows)&&equal(rows.map(x=>x.name),expected.map(x=>x.name))&&rows.every(x=>x.status==="PASS"),"exact ordered controls "+field);
  for(let i=0;i<expected.length;i++){
   const x=rows[i],e=expected[i];
   if(e.pin)need(keys(x,["name","status","pin"])&&equal(x.pin,e.pin),"exact original empty binary positive");
   else need(x.error_type===e.error_type&&typeof x.complete_error==="string"&&x.complete_error.includes(e.fragment)&&typeof x.complete_traceback==="string"&&x.complete_traceback.startsWith("Traceback (most recent call last):\n")&&x.complete_traceback.endsWith(e.error_type+": "+x.complete_error+"\n"),"intended complete refusal and traceback "+e.name);
  }
 }
 const guards=r.held_native_entry_controls;
 for(let i=0;i<6;i++)need(guards[i].execution_mode==="whole imported program and complete guarded callable","whole imported guarded callable "+i);
 need(equal(guards[7].supplied_builtin_names,["RuntimeError"]),"full stage script guards before imports");
 const indices=[6,13,14,15,16,17];
 need(X.ast_definitions.length===6,"all6 complete AST guard source spans");
 for(let i=0;i<indices.length;i++){
  const e=X.ast_definitions[i],fact=guards[indices[i]].definition;
  need(equal(H.identity(e.raw),e.complete_definition)&&e.raw.split("\n").slice(1).find(x=>x.trim())?.trim().startsWith("raise RuntimeError("),"complete expected AST guard has first refusal");
  need(equal(fact,{program:e.program.path,complete_definition:e.complete_definition,execution_mode:"exact full AST function body; not whole Runtime construction"}),"whole exact AST guard definition "+e.role+"."+e.name);
 }
 const binary=F.files.filter(p=>p.path.startsWith(W.original_binary_prefix));
 need(binary.length===23&&binary.reduce((s,p)=>s+p.bytes,0)===131192&&equal(binary.filter(p=>p.bytes===0),[W.original_empty_binary]),"all23 original binary inputs and unique empty exception");
 need(equal(r.complete_original_binary_inputs,binary.map(pin=>({pin,fact:r.complete_inputs_after[pin.path]}))),"each binary original complete custody matches main registry");
 const proof=r.complete_source_relation_proof;
 need(proof.source_verifier_status==="PASS_COMPLETE_HELD_NATIVE_COMPOSITION_SOURCE","complete current source verifier result");
 for(const[k,v]of Object.entries(component))need(equal(proof[k],v),"complete retained current component field "+k);
 need(proof.complete_runtime_declarations===216&&proof.complete_runtime_qualified_names===215&&proof.unchanged_runtime_declarations===214&&equal(proof.changed_runtime_declarations,[{name:"Runtime.__init__",occurrence:0,decorators:[]},{name:"Runtime._load",occurrence:0,decorators:[]}]),"all216 occurrence identities preserve214 unchanged declarations");
 need(equal(proof.preserved_duplicate_accessor_declarations,g.preserved_duplicate_accessor_declarations)&&proof.preserved_duplicate_accessor_declarations.length===2,"both complete accessor proofs match original whole gate");
 const accessorIDs=[{blob_sha:"c86c077f7be387a55a17b874cc5d75ed6122a5c6",bytes:158,sha256:"638a1d11a5c272ed9e9f03916f9fa9e4891523253a9ce7eceb19b3d7198fa674"},{blob_sha:"6925efa8498f6cdc84c478ee43b9aed1758356ae",bytes:200,sha256:"4e49ffa9dc4c993373cc8970110d74691e3d967236b7ffca194b637afce65f2c"}];
 for(const [i,a]of proof.preserved_duplicate_accessor_declarations.entries())need(equal(a.declaration,{name:"Tensor.grad",occurrence:i,decorators:[i===0?"property":"grad.setter"]})&&a.whole_original_accessor_unchanged===true&&a.complete_source_before===a.complete_source_after&&equal(H.identity(a.complete_source_before),accessorIDs[i])&&equal(a.complete_before,accessorIDs[i])&&equal(a.complete_after,accessorIDs[i]),"complete original accessor bytes "+i);
 const original=proof.original_complete_logical_source_verification;
 need(original.status==="PASS_COMPLETE_SOURCE_RELATIONS_NATIVE_HELD"&&equal(original.composition,component.original_logical_source_component)&&equal(original.runtime,component.original_logical_source_Runtime)&&original.original_trial_and_byte_equality_unchanged===true,"whole original logical tracked source relation remains bound");
 const helpers=F.original_finite_text_inputs.filter(x=>!x.role.startsWith("plan:")&&!x.role.startsWith("fixture:")).map(x=>x.pin);
 need(helpers.length===7&&equal(proof.complete_original_finite_programs,helpers),"all7 original finite helper pins exact");
 need(equal(proof.complete_original_finite_plans,X.finite_plans)&&X.finite_plans.length===8&&X.finite_plans.reduce((s,p)=>s+p.paired,0)===840&&X.finite_plans.reduce((s,p)=>s+p.reference,0)===1680&&X.finite_plans.reduce((s,p)=>s+p.cold,0)===840&&X.finite_plans.every(p=>p.child_seconds===600),"all8 original finite plans exact counts and deadlines");
 need(equal(r.original_complete_finite_counts,component.finite_counts)&&equal(r.original_complete_native_source_predictions,component.native_counts)&&equal(r.whole_public_refusal_owner_scope,component.whole_public_refusal_owner_scope),"finite numerical predictions and complete Owner refusal scope preserved without execution");
 const h=proof.complete_historical123_original_report_verification,hm=X.historical_manifest;
 const ids=Object.fromEntries(hm.reports.map(x=>[x.role,x.identity]));
 need(equal(h.manifest,W.historical123_manifest)&&h.source_run===51446512745&&h.source_job===158976921256&&h.source_head==="3223a65c25a477a7e7369b398bdb614fba6d974b"&&equal(h.complete_original_identities,ids)&&equal(ids,W.historical123_original_identities)&&h.complete_parts===11&&h.complete_bytes===4162100,"historical exact original reports identity and scope");
 need(h.original_raw_not_JSON_reserialized===true&&h.CPython_arbitrary_precision_JSON_integers===true&&equal(h.original_main_controls,{methods:322,composition:18,report_boundary:7,tuple_fields:684})&&h.original_main_inputs===679&&h.original_main_Python===270&&equal(h.original_tracked_classifier,{total:277,positive:97,fallback:180})&&h.original_tracked_inputs===144&&h.original_tracked_Python===23&&h.current_common_SOURCE_gate_granted===false&&h.current_native_qualification_granted===false,"historical method and tracked controls do not transfer qualification");
 need(equal(r.current_required_actual_evidence,F.required_actual_evidence)&&equal(r.common_SOURCE_attempt,F.common_SOURCE_attempt)&&F.admitted_composition===null&&F.native_execution_enabled===false,"all missing current evidence remains explicit");
 need(g.source_run==="51464788138"&&g.source_attempt==="1"&&g.source_head==="37a66463081cfd802235af8078690268ab5cdab7"&&g.status==="PASS_ACTUAL_COMPLETE_CANONICAL_HELD_SOURCE_WORKFLOW"&&g.full_source_report_read_and_retained===true&&g.all854_complete_physical_custody_rechecked===true,"same-job original whole gate full SOURCE report and custody");
 custody(g.complete_original_report,X.original_identity,scope+"source-report.json");
 need(equal(g.complete_original_report.identity,H.identity(raw))&&g.original_source_controls===34&&g.current_common_SOURCE_or_native_gate_granted===false&&g.final_canonical_admission_SOURCE_requires_distinct_successor===true,"whole report joins visible gate without canonical admission");
 const index=parse(X.original_index_raw_JSON).value;
 need(equal(index.fact,g.complete_original_report)&&index.partial_payload_emitted===false&&index.complete_local_file_retained===true,"original INDEX full exact fact joins whole readback");
 return{schema:"heptatorch.canonical-held.actual-whole-source-independent-review.v1",status:"PASS_WHOLE_ORIGINAL_HELD_SOURCE34_WITH_EXACT854_CUSTODY_NATIVE_STILL_HELD",original_report:H.identity(raw),checks,check_instances:Object.values(checks).reduce((a,b)=>a+b,0),check_labels:Object.keys(checks).length,complete_input_records:854,complete_input_declared_bytes:106895388,complete_Python_compilation_records:322,actual_guard_and_rejection_controls:34,control_groups:groups.map(([key,x])=>({key,count:x.length,names:x.map(y=>y.name)})),complete_AST_guards:X.ast_definitions.map(x=>({program:x.program,path:x.program.path,name:x.name,complete_definition:x.complete_definition})),complete_binary_inputs:23,complete_binary_bytes:131192,complete_original_finite_plans:X.finite_plans,original_runtime_occurrences:216,original_unique_qualified_names:215,unchanged_occurrences:214,raw_unsafe_integer_lexemes:exact.unsafe_integer_lexemes,raw_integer_lexeme_count:exact.unsafe_integer_lexemes.length,full_original_raw_preserved:true,original_raw_JSON_reserialized:false,actual_current_SOURCE_execution:true,actual_original322_methods_reexecuted:false,actual_native:false,actual_Torch:false,actual_HIA_compiler:false,native_admission_granted:false,current_canonical_admission_SOURCE:false,full_PyTorch_qualification:false};
}
