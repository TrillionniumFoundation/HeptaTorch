function reviewCompleteRetained3215ReportsRelay(packet, identity) {
"use strict";
function need(v,m){if(!v)throw Error("complete retained3215 relay source review: "+m);}
function canon(v){if(Array.isArray(v))return "["+v.map(canon).join(",")+"]";if(v&&typeof v==="object")return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";return JSON.stringify(v);}
function eq(a,b){return canon(a)===canon(b);}
const ns="tools/rankn_retain3215_reports_relay_v1",hostns="tools/rankn_retain3215_reports_relay_host_v1";
const sources={};for(const f of packet.complete_files){need(typeof f.content==="string"&&!Object.hasOwn(sources,f.path),"one complete source "+f.path);need(eq(identity(f.content),f.identity),"whole file pin "+f.path);sources[f.path]=f.content;}
const helperPins={
 "tools/current_f32_small_reduce_failure_recovery_v1/receive.py":{bytes:70540,sha256:"090ecf3932305631fe95d73bca71017f346aa1581ec49e4222669c2f1f4ac0ab"},
 "tools/explicit2492_short32_failure_recovery_v1/recover.py":{bytes:51045,sha256:"b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"}
};
for(const[n,p]of Object.entries(helperPins)){need(eq(identity(packet.complete_original_helpers[n]),p),"all unchanged complete original helper source "+n);sources[n]=packet.complete_original_helpers[n];}
const c=JSON.parse(sources[ns+"/source-contract.json"]),lock=JSON.parse(sources[ns+"/source-lock.json"]),construction=JSON.parse(sources[ns+"/source-construction.json"]),actual=JSON.parse(sources[ns+"/actual-success.json"]),workflow=JSON.parse(sources[c.current_workflow]);
const nativeRaw=packet.complete_native_contract_source;
need(typeof nativeRaw==="string"&&eq(identity(nativeRaw),{bytes:1431437,sha256:"c01b90b3f675d208a30639c45552c455fc5c3c024cb5f49c566d70cc123034fe"}),"complete original actual native contract received");
const native=JSON.parse(nativeRaw),sourcePins={};
for(const[n,p]of Object.entries(native.base_inputs))sourcePins["base/"+n]=p;
for(const[n,p]of Object.entries(native.local_inputs))sourcePins["current/tools/current_runtime/rankn_retain3215_native_v1/"+n]=p;
for(const[n,p]of Object.entries(native.repository_inputs))sourcePins["current/"+n]=p;
sourcePins["current/tools/current_runtime/rankn_retain3215_native_v1/contract.json"]=identity(nativeRaw);
sourcePins["current/.github/workflows/hia-rankn-retain3215-native.yml"]=identity(actual.complete_fixed_sources[".github/workflows/hia-rankn-retain3215-native.yml"]);
need(Object.keys(native.base_inputs).length===215&&Object.keys(native.local_inputs).length===17&&Object.keys(native.repository_inputs).length===14&&Object.keys(sourcePins).length===248&&eq(sourcePins,c.source_pins),"all 248 original source pins independently reconstructed");
need(eq(c.source,native.candidate)&&eq(c.planned_population,native.planned_population)&&eq(c.initialization,native.initialization),"one exact historical source, protocol initialization provenance and full population");
need(eq(c.cases,native.cases.map(x=>({name:x.complete_plan.name,public_frames:x.complete_plan.public_frames,source_entry_attempts:x.complete_plan.source_entry_attempts,source_owner_phases:x.complete_plan.source_owner_phases,source_report:x.identity,source_report_path:x.path}))),"all six complete case profiles reconstructed");
const main=actual.complete_phase_report_pins;
need(main.length===8&&eq(main,c.expected_phase_reports)&&main.reduce((n,x)=>n+x.identity.bytes,0)===14932880&&c.expected_phase_report_bytes===14932880,"all eight independent original stdout report pins");
const prefix="actual/hia-rankn-retain3215-native/",selected=main.map(x=>x.member);
selected.push(prefix+"run.json",prefix+"admission/decoder-controls.json");
for(const ext of["json","stdout","stderr"])selected.push(prefix+"admission/processes/original-partition/runner."+ext);
for(const side of["a","b"])selected.push(prefix+"cold/"+side+"/native/build.json");
for(const stage of["a-partition","a-native","b-partition","b-native"])for(const ext of["json","stdout","stderr"])selected.push(prefix+"cold/processes/"+stage+"/runner."+ext);
for(const stage of["source","toolchain","linker32","linker16","cold","runtime","replay","custody"])for(const ext of["json","stdout","stderr"])selected.push(prefix+"processes/"+stage+"/runner."+ext);
for(const side of["a","b"])for(let i=0;i<6;i++)for(const f of["result.json","transport/transport.json","transport/stdin.complete.bin","transport/stdout.complete.bin","transport/stderr.complete.bin"])selected.push(prefix+"runtime/cases/"+side+"/"+String(i).padStart(2,"0")+"/"+f);
for(let i=0;i<6;i++)selected.push(prefix+"runtime/source-predictions/"+String(i).padStart(2,"0")+".json");
need(selected.length===117&&new Set(selected).size===117&&eq(selected,c.required_members),"all and only117 complete selected original file paths in producer order");
const zipNames=["bundle/SHA256SUMS","bundle/manifest.json","bundle/native-evidence.tar","complete-archive-readback.json","result.json","processes/archive/runner.json","processes/archive/runner.stdout","processes/archive/runner.stderr","processes/readback/runner.json","processes/readback/runner.stdout","processes/readback/runner.stderr"];
need(eq(c.zip_members,zipNames)&&c.zip.bytes===95648683&&c.zip.sha256==="0196321afbce38197a6e95188683e7b9d4e5c6480920892afaf93350e5135ce1"&&c.tar.bytes===567633920&&c.tar.sha256==="e0ff640c34245ad5f13a2f91d13b96c28a027f082736cf09a0f6e9a1a6bb61dd"&&c.members===20896,"source-derived ZIP census and fixed actual ZIP/TAR identities");
need(eq(c.limits,{maximum_encoded_characters:16777216,chunk_characters:16384,maximum_member_bytes:16777216,maximum_manifest_bytes:16777216,maximum_selected_original_bytes:67108864,maximum_total_export_bytes:100663296,maximum_new_proof_bytes:16777216,maximum_complete_log_bytes:33554432}),"all exact bounded original report transport capacities");
need(c.expected_steps.length===19&&eq(c.expected_steps.map(x=>x.number),[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,28,29,30,31])&&c.expected_steps.every(x=>x.status==="completed"&&x.conclusion==="success"),"all actual original noncontiguous terminal steps");
need(actual.inline_report_binary_streams===0&&actual.all8_phase_whole_report_payloads_received===false&&actual.artifact_ZIP_bytes_received===false,"no prior actual inner payload claim");
function definition(raw,name){const re=new RegExp("^(?:def|class) "+name+"(?:\\(|:)","m"),m=re.exec(raw);need(m,"full original definition "+name);const tail=raw.slice(m.index),next=/\n(?:def |class )/.exec(tail);return(next?tail.slice(0,next.index+1):tail).trimEnd()+"\n";}
let assembled=construction.complete_header;
const copied=[];
for(const row of construction.complete_bootstrap_order){
 const original=definition(sources["tools/current_f32_small_reduce_failure_recovery_v1/receive.py"],row.name);
 need(original===row.complete_source&&original===construction.copied_original_definitions[row.name].complete_source,"entire unchanged copied helper "+row.name);
 need(eq(identity(original),construction.copied_original_definitions[row.name].identity),"entire copied helper pin");
 assembled+=original+"\n";copied.push({name:row.name,identity:identity(original)});
}
assembled+=construction.complete_new_literal;
need(eq(copied.map(x=>x.name),["need","identity","read_stable"])&&assembled===sources[ns+"/receive.py"],"every byte of the new producer reconstructs from whole fixed helpers and new literal");
need(eq(construction.complete_original_module_pins,helperPins),"complete unchanged imported module identities");
for(const[n,p]of Object.entries(lock.files))need(typeof sources[n]==="string"&&eq(identity(sources[n]),p),"all complete source lock inputs "+n);
const witness=packet.complete_workflow_construction,before=witness.original_workflow,after=witness.derived_workflow,e=witness.complete_whole_edit;
need(eq(identity(before),e.before_whole)&&eq(identity(after),e.after_whole)&&after===sources[c.current_workflow],"whole original/derived workflow identities");
need(before.split(e.before).length===2&&after.split(e.after).length===2,"unique full workflow edit and inverse");
need(before.replace(e.before,e.after)===after&&before.slice(0,e.start)+e.after+before.slice(e.start+e.before.length)===after,"entire global and coordinate workflow forward transform");
need(after.replace(e.after,e.before)===before&&after.slice(0,e.start)+e.before+after.slice(e.start+e.after.length)===before,"entire global and coordinate workflow inverse");
const wfPins=Object.fromEntries([...Object.entries(lock.files),[ns+"/source-lock.json",identity(sources[ns+"/source-lock.json"])]].sort(([a],[b])=>a<b?-1:1));
need(eq(wfPins,witness.complete_pin_dictionary)&&workflow.jobs.relay.steps[1].run===witness.source_gate_prefix+JSON.stringify(wfPins,null,2)+witness.source_gate_suffix,"whole literal workflow pin program");
const old=JSON.parse(before),steps=workflow.jobs.relay.steps;
need(steps.length===old.jobs.relay.steps.length&&steps.length===6&&workflow.jobs.relay["timeout-minutes"]===old.jobs.relay["timeout-minutes"]&&workflow.jobs.relay["timeout-minutes"]===30&&eq(workflow.permissions,old.permissions)&&eq(workflow.permissions,{contents:"read",actions:"read"}),"whole original read-only permissions and unchanged finite budget");
need(steps[0].uses===old.jobs.relay.steps[0].uses&&steps[3].uses===steps[4].uses&&steps[3].uses===old.jobs.relay.steps[3].uses,"fixed original checkout and upload action revisions");
need(steps[0].with["persist-credentials"]===false&&steps[0].with["sparse-checkout-cone-mode"]===false&&eq(steps[0].with["sparse-checkout"].split("\n"),[ns,c.current_workflow,...Object.keys(helperPins)]),"all full executable inputs physically checked out");
for(const index of[3,4])need(steps[index].if===old.jobs.relay.steps[index].if&&steps[index].with["compression-level"]===6&&steps[index].with["retention-days"]===30&&steps[index].with["include-hidden-files"]===true&&steps[index].with["if-no-files-found"]==="error","whole archive upload and preserved retry behavior");
const tokenExpression="$"+"{{ github.token }}";
need(steps[2].env.GITHUB_TOKEN===tokenExpression&&steps[5].env.GITHUB_TOKEN===tokenExpression&&steps[1].run.includes("--check-only")&&!steps[2].run.includes("--check-only"),"bounded separate check-only and authenticated receiving execution");
const py=sources[ns+"/receive.py"];
for(const needle of['P.receiver_controls() if controls else None','R.download(contract, token, zip_path)','P.whole_zip(zip_raw, contract["zip_members"]','whole = R.parse_tar(tar, manifest, members, visitor)','records = R.binary_chunks(row["member"], row["raw"], row["role"])','len(expected) == 21','before == after','len(streams) == 139','len(streams) == 138','len(selected) == 117'])need(py.includes(needle),"complete precise interface invocation "+needle);
need(py.indexOf('encoded <= contract["limits"]["maximum_encoded_characters"]')<py.indexOf("for record in chunks:\n        emit(record)"),"all whole encoded capacities checked before any chunk emission");
need(!py.includes("P.source_proof(")&&!py.includes("R.source_proof(")&&!py.includes("subprocess")&&!py.includes("os.system")&&!py.includes("extractall("),"no historical source gate/native/replay process or unsafe archive extraction invoked");
const transport=packet.complete_native_transport_witness;need(eq(identity(transport),native.local_inputs["transport.py"])&&transport.includes("REQUEST_MAGIC=b'HTOWNR01'")&&transport.includes("RESPONSE_MAGIC=b'HTOWNS01'"),"complete actual native wire magic source, not guessed framing");
const hostInputs=packet.complete_host_inputs;
for(const[n,text]of Object.entries(hostInputs))need(typeof text==="string","complete host input "+n);
const hostRaw=sources[hostns+"/receive.js"],host=new Function("return ("+hostRaw+");")()(identity),control=host.controls(hostInputs);
need(control.positive_count===2&&control.rejection_count===13&&control.actual_original_report_positive_received===false&&control.Python_executed===false,"actual complete host source and generic refusal replay only");
need(eq(control,packet.complete_host_control_report),"full reproduced hosted control output equals frozen report");
return{
 schema:"heptatorch.rankn-retain3215.reports-relay.complete-source-review.v1",
 status:"PASS_COMPLETE_RELAY_SOURCE_AND_HOST_REFUSAL_REVIEW_ONLY",
 complete_new_files:packet.complete_files.map(f=>({path:f.path,identity:f.identity})),
 complete_original_helper_sources:helperPins,complete_copied_bootstrap_helpers:copied,
 original_native_contract:identity(nativeRaw),complete_fixed_original_source_pins:sourcePins,
 complete_selected_original_members:selected,source_derived_original_ZIP_members:zipNames,
 complete_actual_main_report_pins:main,main_report_bytes:14932880,
 original_native_population:c.planned_population,
 complete_workflow_forward_and_global_and_coordinate_inverse:true,
 complete_six_step_workflow:true,whole_workflow:identity(after),unchanged_thirty_minute_budget:true,
 complete_139_stream_plan:true,original_12_field_16KiB_codec_unchanged:true,
 aggregate_encoded_capacity:16777216,whole_host_controls:control,
 original_artifact_received_during_review:false,Python_executed:false,
 original_compiler_reexecuted:false,native_reexecuted:false,
 original_pure_replay_reexecuted:false,Torch_reexecuted:false,public_qualification:"HOLD"
};
}