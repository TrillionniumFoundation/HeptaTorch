async function replayMain3777Saved6GuardCorrection(ready, readBlobRawString, U) {
"use strict";
const checks=[], need=(v,label)=>{checks.push({check:label,passed:!!v});if(!v)throw Error("main3777 Saved6 guard replay: "+label);};
const id=raw=>U.identity(raw), same=(a,b)=>JSON.stringify(a)===JSON.stringify(b), cache=new Map(), records=new Map();
need(ready.schema==="heptatorch.main3777.saved6-source-guard.ready.v1","exact ready schema");
need(ready.qualification==="HOLD_PENDING_FRESH_ACTUAL_MATRIX_ACCEPTANCE"&&ready.actual_failed_run===50480135755,"actual failed run and runtime boundary");
async function get(pin,label){
 need(pin&&/^[0-9a-f]{40}$/.test(pin.blob)&&Number.isSafeInteger(pin.bytes)&&/^[0-9a-f]{64}$/.test(pin.sha256),"complete immutable input pin "+label);
 if(cache.has(pin.blob)){const raw=cache.get(pin.blob);need(same(id(raw),{bytes:pin.bytes,sha256:pin.sha256}),"duplicate complete identity "+label);return raw;}
 const raw=await readBlobRawString(pin.blob);
 need(typeof raw==="string"&&same(id(raw),{bytes:pin.bytes,sha256:pin.sha256}),"whole remote bytes "+label);
 cache.set(pin.blob,raw);records.set(pin.blob,{blob:pin.blob,bytes:pin.bytes,sha256:pin.sha256});return raw;
}
const fixedRaw=await get(ready.fixed_inputs,"fixed input map"), F=JSON.parse(fixedRaw);
need(F.actual_head==="aa017bbcc4f50a214055da59a7fd0f4043ecb6c2"&&F.current_application_namespace==="tests/main3777_saved6_native22_v1","exact current source and failed head");
const input={complete_fixed_inputs_raw:fixedRaw,complete_current_files:{},complete_original_files:{},complete_official:{},complete_workflow:null};
for(const [dest,pins]of [[input.complete_current_files,F.whole_current_files],[input.complete_original_files,F.whole_original_files],[input.complete_official,F.whole_official]]){
 for(const [name,pin]of Object.entries(pins))dest[name]=await get(pin,name);
}
input.complete_workflow=await get(F.whole_workflow,"whole original workflow");
const identityRaw=await get(F.identity,"complete identity source");
need(typeof new Function(identityRaw)().identity==="function","identity factory interface");
const originalBuilder=await get(ready.original_builder,"complete prior unexecuted builder");
const ledgerRaw=await get(ready.builder_edits,"complete preexecution builder edits"), ledger=JSON.parse(ledgerRaw);
let forward=originalBuilder;
for(const [i,e]of ledger.complete_edits.entries()){
 need(same(id(forward),e.original),"builder complete source before "+i);
 need(forward.split(e.before).length===2,"one complete builder edit "+i);
 forward=forward.replace(e.before,e.after);
 need(same(id(forward),e.current),"builder complete source after "+i);
}
const builderRaw=await get(ready.builder,"final complete source builder");
need(forward===builderRaw,"entire preexecution builder forward");
let backward=builderRaw;
for(const [i,e]of [...ledger.complete_edits].reverse().entries()){
 need(backward.split(e.after).length===2,"one complete builder inverse "+i);
 backward=backward.replace(e.after,e.before);
}
need(backward===originalBuilder,"entire preexecution builder inverse");
const unknownRaw=await get(ready.prior_execution_unknown,"prior execution unknown");
need(JSON.parse(unknownRaw).status==="PRIOR_HOSTED_SOURCE_ASSEMBLY_RESULT_UNKNOWN_AFTER_RUNTIME_REPLACEMENT","prior unknown not rewritten as execution success");
await get(ready.exploratory_reader_failure,"original narrow reader failure");
const assemble=new Function(builderRaw)(), report=assemble(input,U), completeResultRaw=JSON.stringify(report,null,2)+"\n";
need(report.status==="PASS_SOURCE_ONLY_EXACT_GUARD_AND_LINEAGE_CORRECTION"&&report.check_count===685,"actual source reconstruction and complete original685 checks");
const expected=await get(ready.complete_result,"complete author result");
need(completeResultRaw===expected,"whole source assembly result byte-identical");
need(Object.keys(report.complete_files).length===4&&ready.production_files.length===4,"exact four production outputs");
for(const row of ready.production_files){
 need(Object.hasOwn(report.complete_files,row.path),"every complete produced path "+row.path);
 const actual=report.complete_files[row.path], remote=await get(row,row.path);
 need(actual===remote,"whole generated file equals readback "+row.path);
}
const byPath=new Map(ready.production_files.map(row=>[row.path,row]));
need(byPath.size===4,"unique production paths");
need(ready.publication_preconditions.length===4,"all four publication before-images");
for(const row of ready.publication_preconditions){
 const before=row.path===F.whole_workflow.path?input.complete_workflow:input.complete_current_files[row.path.slice(F.current_application_namespace.length+1)];
 need(typeof before==="string"&&same(id(before),{bytes:row.bytes,sha256:row.sha256}),"exact complete current publication precondition "+row.path);
}
return{
 schema:"heptatorch.main3777.saved6-source-guard.fresh-replay.v1",
 status:"PASS_SOURCE_ONLY_COMPLETE_RECONSTRUCTION",
 source_check_count:report.check_count,
 replay_check_count:checks.length,
 checks,
 complete_result_identity:id(completeResultRaw),
 complete_received_unique_inputs:[...records.values()].sort((a,b)=>a.blob.localeCompare(b.blob)),
 complete_production_files:ready.production_files,
 original_failure:{run:F.actual_run_id,job:F.actual_job_id,head:F.actual_head,preserved:true},
 source_scope:report.unchanged_scope,
 no_archived_application_code_executed:true,
 Python_executed:false,VM_executed:false,native_executed:false,Torch_executed:false,refs_written:false,
 qualification:"HOLD_PENDING_FRESH_ACTUAL_MATRIX_ACCEPTANCE"
};
}
return replayMain3777Saved6GuardCorrection;
