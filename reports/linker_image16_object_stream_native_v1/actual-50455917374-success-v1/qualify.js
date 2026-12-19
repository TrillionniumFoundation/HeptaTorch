function deriveActualStreamedGateQualification(input,semantic,identity,deriveBuilder,recovery,editWhole){
"use strict";
if(semantic.status!=="PASS_COMPLETE_ACTUAL_FINITE_STREAMED_LINKER_NATIVE_EVIDENCE"||semantic.checks!==10417
 ||semantic.complete_original_report_count!==101||semantic.actual_behavior_children.total!==53
 ||semantic.current_main3727_or3777_native_qualified!==false)throw Error("full actual finite semantic qualification required");
const run=JSON.parse(input.evidence.run.raw),jobs=JSON.parse(input.evidence.jobs.raw),
 source=JSON.parse(input.evidence.source.raw),comparison=JSON.parse(input.evidence.comparison.raw),
 behavior=JSON.parse(input.evidence.behavior.raw),ns="tools/current_runtime/main3777_streamed_linker_native_v1";
const keys=["run","jobs","artifacts","source","comparison","behavior","whole_log","complete_transport_receipt"];
const actualInputs=[],evidence={},objects={};
function bind(item,path,name){
 if(!item||typeof item.raw!=="string"||!/^[0-9a-f]{40}$/.test(item.origin.blob_sha))throw Error("whole actual input "+name);
 const pin=identity(item.raw);if(pin.bytes!==item.origin.bytes||pin.sha256!==item.origin.sha256)throw Error("whole immutable original pin "+name);
 actualInputs.push({name,qualified_path:path,original_report_path:item.origin.path||null,blob_sha:item.origin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});return {path,...pin};
}
if(run.id!==50455917374||run.workflow_id!==460078825||run.run_attempt!==1
 ||run.head_sha!=="6fe9c58becbc23c47ffcf5c085bc89b1b7512f70"||run.status!=="completed"||run.conclusion!=="success"
 ||jobs.jobs.length!==1||jobs.jobs[0].id!==155684330402||jobs.jobs[0].conclusion!=="success")throw Error("full actual official tuple");
if(JSON.stringify(comparison.candidate_native)!==JSON.stringify(semantic.qualified_native)
 ||behavior.status!=="PASS_FINITE_COMPILER_AUTHORED_OBJECT_STREAMED_NATIVE_GATE")throw Error("same fully reviewed actual native");
for(const name of keys)evidence[name]=bind(input.evidence[name],ns+"/historical-qualification/"+name+(name==="whole_log"?".log":".json"),name);
for(const name of Object.keys(behavior.objects).sort()){
 objects[name]=bind(input.object_reports[name],ns+"/historical-qualification/objects/"+name+".json",name);
 if(objects[name].bytes!==behavior.objects[name].complete_report.bytes||objects[name].sha256!==behavior.objects[name].complete_report.sha256)throw Error("original object bytes "+name);
}
const q={schema:"heptatorch.main3777.fixed-actual-streamed-linker-qualification.v1",
 run_id:run.id,workflow_id:run.workflow_id,job_id:jobs.jobs[0].id,job_key:source.producer_environment.GITHUB_JOB,
 attempt:run.run_attempt,head_sha:run.head_sha,native:comparison.candidate_native,evidence,object_reports:objects,
 original_qualification_profile:"Finite fixed-compiler linker capacity and whole-ELF equivalence",
 original_main3777_application_executed:false,original_artifact_payload_downloaded_by_activation:false,
 original_report_bytes_preserved:true,original_physical_records_rewritten:false};
const builder=deriveBuilder(recovery,q,identity,editWhole);
if(builder.complete_derivation.edits.length!==8||builder.native_executed_by_generation!==false
 ||builder.complete_derivation.whole_global_inverse_equal!==true||builder.complete_derivation.whole_coordinate_inverse_equal!==true)throw Error("complete actual-bound builder inverse");
return {schema:"heptatorch.streamed-linker.actual-qualification-and-derived-builder.v1",
 complete_qualification:q,complete_26_historical_inputs:actualInputs,complete_builder:builder,
 actual_native:comparison.candidate_native,derived_builder_source:builder.recorded_builder,
 main3777_native_executed:false,workflow_generated:false,refs_modified:false};
}
