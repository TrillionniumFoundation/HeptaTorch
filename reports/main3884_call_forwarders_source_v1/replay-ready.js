async function replayMain3884CallForwarderSourceReady(ready,readBlobRawString,U){
"use strict";
const seen=[],N=(v,m)=>{if(!v)throw Error(m);};
async function get(p){const raw=await readBlobRawString(p);N(typeof raw==="string","whole raw Git text");const q=U.identity(raw);N(q.bytes===p.bytes&&q.sha256===p.sha256,"complete input "+p.blob);seen.push({blob:p.blob,bytes:q.bytes,sha256:q.sha256});return raw;}
N(ready.schema==="heptatorch.main3884-call-forwarders.source-ready.v1"&&ready.native_executed===false,"exact source-only ready");
const I=JSON.parse(await get(ready.dependencies.interface_input)),program=await get(ready.dependencies.interface_program),expected=await get(ready.dependencies.interface_result);
const result=new Function("return ("+program+");")()(I,U),raw=JSON.stringify(result,null,2)+"\n";
N(raw===expected,"entire finite source interface report reproduced");
const parentFacts=await get(ready.dependencies.parent_facts),model=await get(ready.dependencies.model),pathProgram=await get(ready.dependencies.path_program),pathExpected=await get(ready.dependencies.path_result);
const paths=new Function("return ("+pathProgram+");")()(parentFacts,model,U);
N(JSON.stringify(paths,null,2)+"\n"===pathExpected,"complete source call path analysis reproduced");
const production=JSON.parse(await get(ready.production_roster)),emission=JSON.parse(await get(ready.dependencies.complete_emission)),replay=JSON.parse(await get(ready.dependencies.emission_replay));
N(production.files.length===92&&production.complete_files===92&&production.complete_bytes===45124591,"whole production population");
N(emission.files.length===74&&emission.source.bytes===ready.source.bytes&&emission.source.sha256===ready.source.sha256&&replay.status==="PASS_COMPLETE_SOURCE_EMISSION"&&replay.expected_complete_result_equal===true,"complete actual emission receipt");
const by=new Map(production.files.map(r=>[r.path,r]));
for(const row of I.complete_source_file_roster){const actual=by.get(ready.source_namespace+"/"+row.path);N(actual&&actual.blob===row.blob&&actual.bytes===row.bytes&&actual.sha256===row.sha256,"entire source roster binding "+row.path);}
for(const [name,path] of [["preflight/input-pins.json",ready.preflight_namespace+"/input-pins.json"],["preflight/verify.py",ready.preflight_namespace+"/verify.py"],["workflow",ready.workflow_path]]){const id=U.identity(I.complete_files[name]),r=by.get(path);N(r&&r.bytes===id.bytes&&r.sha256===id.sha256,"complete source gate file "+path);}
return{schema:"heptatorch.main3884-call-forwarders.source-ready-replay.v1",status:"PASS_SOURCE_READY_REPLAY",source:ready.source,complete_inputs_received:seen,source_interface_checks:result.checks,complete_source_interface_result:U.identity(raw),complete_source_path_result:U.identity(pathExpected),source_path_function_nodes:{before:paths.original_longest_source_function_path,after:paths.candidate_longest_source_function_path,maximum_added_forwarders:paths.maximum_new_forwarders_on_any_path},production_files:92,original_actual_emission_output_files:74,original_complete_emitter_replayed_by_this_loader:false,production_file_payloads_retrieved_by_this_loader:false,all_complete_production_payloads_bound_to_prior_whole_readback:true,actual_source_preflight_pending:true,actual_ELF_stack_behavior_performance_pending:true,Python_executed:false,HIA_executed:false,native_executed:false,refs_written:false,qualification:"HOLD"};
}
