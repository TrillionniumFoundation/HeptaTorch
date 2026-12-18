async function reviewAffinity3434GateReportHost(subject,identity) {
"use strict";
const checks=[],ns="tools/affinity3434_application_reports_gate_host_v1";
function canonical(v){if(Array.isArray(v))return "["+v.map(canonical).join(",")+"]";if(v&&typeof v==="object")return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";return JSON.stringify(v);}
function equal(a,b){return canonical(a)===canonical(b);}
function require(value,label,facts=null){if(!value)throw Error("gate host source review: "+label);checks.push({label,status:"PASS",facts});}
const files=subject.complete_files,inputs=subject.complete_sources,source=files[ns+"/receive.js"],loaderRaw=files[ns+"/load.js"],lineage=JSON.parse(files[ns+"/source-provenance.json"]),manifest=JSON.parse(files[ns+"/dependencies.json"]);
require(subject.schema==="heptatorch.affinity3434.application-gate.host-subject.v1","subject source-only schema");
require(equal(identity(source),lineage.complete_new_factory),"entire candidate factory identity");
require(equal(identity(loaderRaw),manifest.loader_complete_source),"entire default loader identity");
require(equal(lineage.complete_final_factory,source),"whole final source retained");
require(manifest.fixed_receiving_run===50394965219&&manifest.fixed_receiving_head==="7e2ef959889d50360537aec4c8d26d58417471f3","actual queued run identity fixed; no completion invented");
const discovery=JSON.parse(lineage.complete_receiving_run_discovery_raw),actual=discovery.workflow_runs;
require(equal(identity(lineage.complete_receiving_run_discovery_raw),{bytes:lineage.receiving_run_discovery.bytes,sha256:lineage.receiving_run_discovery.sha256})&&discovery.total_count===1&&actual.length===1,"entire prior official receiving run discovery");
require(actual[0].id===50394965219&&actual[0].head_sha===manifest.fixed_receiving_head&&actual[0].workflow_id===459778601&&actual[0].event==="push"&&actual[0].head_branch==="hia/continuation-20261215","complete discovered fixed run origin");
const match=source.match(/const PINS=(\{[\s\S]*?\});\nfor \(const v/);
require(Boolean(match),"literal complete source pin dictionary");
const pins=JSON.parse(match[1]);
require(Object.keys(pins).length===22&&equal(Object.keys(inputs).sort(),Object.keys(pins).sort()),"all and only22 complete fixed producer and codec sources");
for(const[name,want]of Object.entries(pins))require(typeof inputs[name]==="string"&&equal(identity(inputs[name]),want),"whole source pin:"+name,want);
require(lineage.complete_factory_segments.map(x=>x.complete_source).join("")===source,"every candidate source byte reconstructed from complete segments");
require(equal(identity(lineage.complete_original_host),lineage.original_host_identity),"whole unmodified original donor host retained");
const helpers=lineage.complete_factory_segments.filter(x=>x.kind==="unchanged_complete_donor_function");
require(helpers.length===16&&new Set(helpers.map(x=>x.name)).size===16&&lineage.unchanged_complete_donor_function_count===16,"exact16 whole donor helpers");
for(const h of helpers){
 require(lineage.complete_original_host.slice(h.original_offset,h.original_offset+h.complete_source.length)===h.complete_source&&lineage.complete_original_host.split(h.complete_source).length===2,"complete original donor body:"+h.name,identity(h.complete_source));
 require(source.split(h.complete_source).length===2,"complete unchanged candidate donor body:"+h.name);
}
let text=lineage.complete_initial_draft;
require(equal(identity(text),lineage.initial_draft_identity)&&lineage.complete_revision_ledger.length===6,"entire preserved initial draft and six explicit edits");
for(let i=0;i<lineage.complete_revision_ledger.length;i++){
 const e=lineage.complete_revision_ledger[i],before=text;
 require(equal(identity(before),e.whole_before)&&before.split(e.before).length===2&&before.indexOf(e.before)===e.offset,"whole revision input:"+i);
 text=before.slice(0,e.offset)+e.after+before.slice(e.offset+e.before.length);
 require(equal(identity(text),e.whole_after)&&text.split(e.after).length===2&&text.replace(e.after,e.before)===before&&text.slice(0,e.offset)+e.before+text.slice(e.offset+e.after.length)===before,"whole revision forward and both inverses:"+i);
}
require(text===source,"whole revision final bytes");
let reverse=source;
for(const e of [...lineage.complete_revision_ledger].reverse())reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);
require(reverse===lineage.complete_initial_draft,"complete composed inverse returns entire original draft");
const factory=new Function("return ("+source+");")(),host=factory(identity),admitted=host.admitSources(inputs);
require(admitted.status==="PASS_COMPLETE_FIXED_GATE_REPORT_HOST_SOURCES_ONLY"&&admitted.complete_input_count===22&&admitted.original_archive_received===false,"actual complete source admission only",admitted);
for(const [label,change]of [
 ["missing full original source",x=>{delete x["tools/affinity3434_application_reports_gate_v1/original_join.py"];}],
 ["changed whole producer source",x=>{x["tools/affinity3434_application_reports_gate_v1/receive.py"]+="\n";}],
 ["extra unbound input",x=>{x["unbound-receipt.json"]="{}\n";}]
]){
 const changed={...inputs};change(changed);let error=null;try{factory(identity).admitSources(changed);}catch(e){error=String(e);}
 require(error!==null,"source refusal:"+label,{error,actual_archive_received:false});
}
const code={...inputs,...files},loads=[];
const load=new Function("return ("+loaderRaw+");")();
const loaded=await load(async row=>{loads.push({path:row.path,blob:row.blob});return code[row.path];});
require(loaded.receipt.complete_file_count===24&&loaded.receipt.complete_reads===48&&loads.length===48,"actual local whole-source loader48reads");
require(equal(loaded.receipt.complete_files,manifest.complete_inputs)&&equal(loaded.receipt.source_admission,admitted),"default loader admits exact same whole producer inputs");
require(equal(loads.slice(0,24),loads.slice(24))&&equal(loads.slice(0,24),manifest.complete_inputs.map(x=>({path:x.path,blob:x.blob}))),"two whole fixed read passes in source order");
require(loaded.receipt.actual_receive_invoked===false&&loaded.receipt.original_archive_received===false&&loaded.receipt.caller_profile_override_accepted===false,"loader source-only receipt scope");
const originalJoin=inputs["tools/affinity3434_application_reports_gate_v1/original_join.py"];
require(originalJoin===lineage.complete_original_join_documents["join.py"],"entire original join implementation independently retained");
const oldNamespace="tools/current_runtime/legacy_f32_leaf202_affinity_native3434_v1";
require(lineage.complete_original_join_source_interfaces[oldNamespace+"/contract.json"]===inputs["tools/affinity3434_application_reports_gate_v1/original_gate_contract.json"],"entire original gate contract interface");
const contract=JSON.parse(inputs["tools/affinity3434_application_reports_gate_v1/source-contract.json"]),workflow=JSON.parse(inputs[contract.current_workflow]),receive=inputs["tools/affinity3434_application_reports_gate_v1/receive.py"];
require(contract.run_id===50383691952&&contract.artifact_id===17268435533&&contract.zip.bytes===171068066&&contract.zip.sha256==="4f85307bcaa75b3722192a2c96b724115c400542bcf7daaed1ea2d98422861b7","whole original finalized artifact selection");
require(workflow.jobs.receive.steps.length===5&&workflow.jobs.receive["timeout-minutes"]===30&&equal(workflow.permissions,{contents:"read",actions:"read"}),"published isolated receiver unchanged");
const statusList=["PASS_COMPLETE_GATE_REPORT_RECEIVER_SOURCE_PINS","PASS_COMPLETE_FIXED_GATE_REPORT_RECEIVER_SOURCE_ONLY","PASS_COMPLETE_FINALIZED_GATE_ARTIFACT_REPORT_BYTES_ONLY","COMPLETE_GATE_REPORT_RECEIVER_UPLOAD_FINALIZED"];
for(const status of statusList)require(source.includes(status)&&(receive.includes(status)||JSON.stringify(workflow).includes(status)),"complete source-bound stdout status:"+status);
for(const role of["complete-export-inventory-before-values","complete-fixed-gate-original-or-receiver-proof"])require(source.includes(role)&&receive.includes(role),"exact complete stream role:"+role);
for(const k of["maximum_original_file_count","maximum_tar_bytes","maximum_selected_file_count","maximum_member_bytes","maximum_selected_original_bytes","maximum_total_export_bytes","maximum_new_proof_bytes","maximum_encoded_characters"])require(source.includes("c.limits."+k),"unchanged actual producer whole-byte ceiling:"+k,{value:contract.limits[k]});
for(const role of Object.keys(contract.profile_spec)){
 const spec=contract.profile_spec[role],p=lineage.complete_original_join_source_interfaces[spec.namespace+"/qualify.py"],b=lineage.complete_original_join_source_interfaces[spec.namespace+"/cold_binding.py"],a=lineage.complete_original_join_source_interfaces[spec.namespace+"/run.py"];
 require(typeof p==="string"&&p.includes(spec.qualification_schema)&&p.includes(spec.actual_status)&&p.includes(spec.bounded_status),"whole original qualifier success contract:"+role,identity(p));
 require(typeof b==="string"&&b.includes(spec.binding_schema)&&b.includes("complete_original_registry")&&b.includes("complete_phase_reports")&&b.includes("application_source_custody"),"whole original binding interface:"+role,identity(b));
 require(typeof a==="string"&&a.includes(spec.application_schema)&&a.includes("actual_qualification")&&a.includes("source_custody"),"whole original application interface:"+role,identity(a));
}
for(const s of [
 "rows.length-population.rows.length===4","all five exact inventory record fields",
 "every original compact summary value","row.complete_qualification_report","whole unchanged gate phase also equals its later archive payload",
 "all original final custody records","only an original failed JSON input copy may retain a parse failure",
 "whole_original_ZIP_received_by_host:false","all_unselected_archive_payloads_received_by_host:false",
 "final_all_application_certification:\"UNKNOWN\"","original_qualifiers_reexecuted:false","original_join_reexecuted:false"
])require(source.includes(s),"explicit complete receipt boundary:"+s);
const result={schema:"heptatorch.affinity3434.application-gate.host-source-review.v1",status:"PASS_COMPLETE_HOST_SOURCE_PROVENANCE_AND_ADMISSION_ONLY",complete_factory:identity(source),complete_loader:identity(loaderRaw),complete_source_input_count:22,complete_unchanged_donor_functions:16,whole_source_edits:6,complete_local_loader_reads:48,source_admission_refusals:3,checks,complete_check_count:checks.length,actual_complete_source_admission:admitted,actual_local_loader_receipt:loaded.receipt,original_generic_codec_controls_reexecuted:false,synthetic_actual_report_created:false,actual_receive_invoked:false,actual_archive_received:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
return result;
}
