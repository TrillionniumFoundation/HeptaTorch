function replayMain3908Original48SameJobReady(ready,readBlobRaw,U){return(async()=>{
"use strict";
const checks=[],received=[];
const need=(ok,why)=>{if(!ok)throw Error(why);checks.push(why);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
async function get(pin,role){const raw=await readBlobRaw(pin.blob);need(typeof raw==="string"&&same(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),"whole immutable "+role);received.push({role,blob:pin.blob,bytes:pin.bytes,sha256:pin.sha256});return raw;}
need(ready.schema==="heptatorch.main3908.original48.same-job-window-ready.v1"&&ready.native_contract.sha256==="311c6082e025d74f4678661954ead455a9c98e0f997ed1b78b2328ee6f1ca206","exact successor ready and unchanged native contract");
const input=JSON.parse(await get(ready.assembly_input,"entire assembly input")),program=await get(ready.assembly_program,"entire source generator");
const output=new Function("return ("+program+");")()(input,U),raw=JSON.stringify(output,null,2)+"\n";
need(raw===await get(ready.assembly_result,"entire original source result")&&output.check_count===268,"entire268 source result replay byte-identical");
const roster=JSON.parse(await get(ready.production_roster,"all six production files"));
need(roster.count===6&&roster.files.length===6&&new Set(roster.files.map(x=>x.path)).size===6,"complete unique six-file population");
for(const row of roster.files){const source=await get(row,"production/"+row.path);need(source===output.complete_files[row.path]&&same(U.identity(source),output.complete_file_identities[row.path]),"complete production output unchanged "+row.path);}
const w=JSON.stringify(output.complete_workflow_derivation,null,2)+"\n";
need(w===await get(ready.workflow_derivation,"complete workflow before/after and native inverse"),"whole workflow ledger exactly reconstructed");
const before=JSON.parse(await get(ready.beforeimages,"complete publication beforeimages"));
need(before.files.length===6&&before.files.filter(x=>x.before===null).length===5,"five new paths and one whole original workflow replacement");
for(const row of before.files){
 need(Object.hasOwn(output.complete_files,row.path)&&same(row.after,output.complete_file_identities[row.path]),"complete after identity "+row.path);
 if(row.before!==null)need(row.path===ready.workflow_path&&same(row.before,U.identity(input.complete_native_workflow)),"complete unchanged native workflow beforeimage");
}
const contract=JSON.parse(output.complete_files[ready.namespace+"/contract.json"]);
need(same(contract.original_limits,{raw_part_bytes:900000,raw_stream_bytes:1048576,global_encoded_characters:4194304,chunk_characters:16384,whole_file_bytes:16777216,whole_selected_bytes:67108864}),"all six original numeric export limits preserved");
need(contract.original_global_limit_changed===false&&contract.original_native_archive_changed===false&&contract.runtime_qualification_inherited===false,"old failure and native qualification boundaries unchanged");
need(contract.expected_behavior_populations.both_images.cases===96&&contract.expected_behavior_populations.both_images.frames===75968,"all original behavior populations preserved");
const nativeWF=await get(ready.original_native_workflow,"original exact corrected native workflow"),appWF=await get(ready.original_parent_workflow,"entire original application workflow"),archive=await get(ready.original_native_archive,"unchanged original archive");
need(nativeWF===input.complete_native_workflow&&appWF===input.complete_parent_workflow&&archive===input.complete_original_archive,"all three entire beforeimage sources byte-identical");
const helper=await get(ready.complete_window_helper,"complete explicit helper source");
need(helper===input.complete_window_helper,"exact full helper inserted once");
return{schema:"heptatorch.main3908.original48.same-job-window-fresh-source-replay.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",complete_source_result:U.identity(raw),author_source_checks:268,replay_checks:checks.length,checks,complete_received_inputs:received,complete_production:roster.files,whole_workflow:output.complete_file_identities[ready.workflow_path],unchanged_behavior_core_publication:ready.core_publication,unchanged_behavior_files:54,unchanged_native_contract:ready.native_contract,actual_CPython_controls_executed:false,expected_CPython_controls:32,actual_archive_exported:false,actual_native_executed:false,actual_behavior_executed:false,complete_host_report_receipt:false,original_global4MiB_failure_reclassified:false,performance_measured:false};
})();}