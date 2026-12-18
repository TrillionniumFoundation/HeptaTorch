function reviewRetained3215RelayProducer(packet, originalContractRaw, identity) {
"use strict";
const need=(ok,reason)=>{if(!ok)throw Error("retained3215 producer peer: "+reason);};
const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
const same=(a,b,why)=>need(JSON.stringify(canon(a))===JSON.stringify(canon(b)),why);
const files=Object.fromEntries(packet.complete_files.map(row=>{same(identity(row.content),row.identity,"complete candidate file "+row.path);return [row.path,row.content];}));
const ns="tools/rankn_retain3215_reports_relay_v1",receive=files[ns+"/receive.py"];
const contract=JSON.parse(files[ns+"/source-contract.json"]),construction=JSON.parse(files[ns+"/source-construction.json"]),lock=JSON.parse(files[ns+"/source-lock.json"]);
same(identity(originalContractRaw),{bytes:1431437,sha256:"c01b90b3f675d208a30639c45552c455fc5c3c024cb5f49c566d70cc123034fe"},"fixed actual original native contract");
const native=JSON.parse(originalContractRaw),actual=JSON.parse(files[ns+"/actual-success.json"]);
need(actual.run===50256496535&&actual.job===155004256024&&actual.head==="e735690da0ecac9e6862a0dbcd24f84a8d427803","one original successful run identity");
same(contract.expected_phase_reports,actual.complete_phase_report_pins,"all eight whole reports independently recorded in actual log");
need(contract.expected_phase_report_bytes===14932880&&contract.expected_phase_reports.reduce((n,r)=>n+r.identity.bytes,0)===14932880,"entire original principal report byte count");
const pins={};
for(const[path,pin]of Object.entries(native.base_inputs))pins["base/"+path]=pin;
for(const[path,pin]of Object.entries(native.local_inputs))pins["current/tools/current_runtime/rankn_retain3215_native_v1/"+path]=pin;
for(const[path,pin]of Object.entries(native.repository_inputs))pins["current/"+path]=pin;
pins["current/tools/current_runtime/rankn_retain3215_native_v1/contract.json"]=identity(originalContractRaw);
pins["current/.github/workflows/hia-rankn-retain3215-native.yml"]=identity(actual.complete_fixed_sources[".github/workflows/hia-rankn-retain3215-native.yml"]);
same(pins,contract.source_pins,"every original source pin derived from the actual full contract");
need(Object.keys(pins).length===248,"all248 source inputs");
const cases=native.cases.map(row=>({name:row.complete_plan.name,public_frames:row.complete_plan.public_frames,source_entry_attempts:row.complete_plan.source_entry_attempts,source_owner_phases:row.complete_plan.source_owner_phases,source_report:row.identity,source_report_path:row.path}));
same(cases,contract.cases,"all six original complete case profiles");
same(native.initialization,contract.initialization,"whole original empty initialization provenance");
same(native.planned_population,contract.planned_population,"all original finite counts");
same(native.candidate,contract.source,"exact3215 source");
const prefix="actual/hia-rankn-retain3215-native/",triples=["runner.json","runner.stdout","runner.stderr"];
const selected=contract.expected_phase_reports.map(r=>r.member);
selected.push(prefix+"run.json",prefix+"admission/decoder-controls.json");
selected.push(...triples.map(n=>prefix+"admission/processes/original-partition/"+n));
selected.push(prefix+"cold/a/native/build.json",prefix+"cold/b/native/build.json");
for(const phase of ["a-partition","a-native","b-partition","b-native"])selected.push(...triples.map(n=>prefix+"cold/processes/"+phase+"/"+n));
for(const phase of ["source","toolchain","linker32","linker16","cold","runtime","replay","custody"])selected.push(...triples.map(n=>prefix+"processes/"+phase+"/"+n));
for(const side of ["a","b"])for(let ordinal=0;ordinal<6;ordinal++){const at=prefix+"runtime/cases/"+side+"/"+String(ordinal).padStart(2,"0")+"/";selected.push(at+"result.json",at+"transport/transport.json",...["stdin","stdout","stderr"].map(n=>at+"transport/"+n+".complete.bin"));}
for(let i=0;i<6;i++)selected.push(prefix+"runtime/source-predictions/"+String(i).padStart(2,"0")+".json");
same(selected,contract.required_members,"every required original member in its precise order");
need(selected.length===117&&new Set(selected).size===117,"exact117 complete selected files");
const zipper=["bundle/SHA256SUMS","bundle/manifest.json","bundle/native-evidence.tar","complete-archive-readback.json","result.json",...["archive","readback"].flatMap(p=>triples.map(n=>"processes/"+p+"/"+n))];
same(zipper,contract.zip_members,"exact source-derived original ZIP member population");
const newProofs=["complete-ZIP-readback.json","complete-TAR-readback.json","complete-official-custody.json","complete-original-report-bindings.json","source-admission/source-proof.json",...["before","after"].flatMap(t=>["run","jobs","artifacts"].map(k=>"official/"+t+"/"+k+".json"))];
need(117+10+newProofs.length+1===139&&newProofs.length===11,"full139-stream accounting including inventory");
const all={...files,...packet.complete_original_helpers};
for(const[path,pin]of Object.entries(lock.files)){need(typeof all[path]==="string","whole locked source "+path);same(identity(all[path]),pin,"source lock pin "+path);}
need(Object.keys(lock.files).length===7,"all seven self-contained receiving inputs");
const assembled=construction.complete_header+construction.complete_bootstrap_order.map(r=>r.complete_source+"\n").join("")+construction.complete_new_literal;
need(assembled===receive,"whole receiver generated from complete source bytes");
function pyfn(raw,name){const at=raw.indexOf("def "+name+"(");need(at>=0,"original complete Python helper "+name);let end=raw.indexOf("\ndef ",at+1);if(end<0)end=raw.length;return raw.slice(at,end).replace(/\n+$/,"\n");}
const helperPins={};
const originalP=packet.complete_original_helpers["tools/current_f32_small_reduce_failure_recovery_v1/receive.py"];
for(const[name,row]of Object.entries(construction.copied_original_definitions)){need(pyfn(originalP,name)===pyfn(receive,name)&&pyfn(receive,name)===row.complete_source,"entire copied original helper "+name);same(identity(row.complete_source),row.identity,"complete helper identity");helperPins[name]=row.identity;}
const wc=packet.complete_workflow_construction,edit=wc.complete_whole_edit,old=wc.original_workflow,now=wc.derived_workflow;
same(identity(old),edit.before_whole,"whole original workflow");same(identity(now),edit.after_whole,"whole receiving workflow");
need(now===files[".github/workflows/hia-rankn-retain3215-reports-relay.yml"],"whole workflow endpoint");
need(old.split(edit.before).length===2&&now.split(edit.after).length===2&&old.indexOf(edit.before)===edit.start&&now.indexOf(edit.after)===edit.start,"unique whole workflow edit");
need(old.replace(edit.before,edit.after)===now&&old.slice(0,edit.start)+edit.after+old.slice(edit.start+edit.before.length)===now,"global and coordinate whole forwards");
need(now.replace(edit.after,edit.before)===old&&now.slice(0,edit.start)+edit.before+now.slice(edit.start+edit.after.length)===old,"global and coordinate whole inverses");
const wf=JSON.parse(now),steps=wf.jobs.relay.steps,gate=steps[1].run,match=/\npins = (\{[\s\S]*?\n\})\nroot=/.exec(gate);
need(match,"entire workflow source pin dictionary");
const wfPins=JSON.parse(match[1]);same(wfPins,{...lock.files,[ns+"/source-lock.json"]:identity(files[ns+"/source-lock.json"])},"all eight workflow pins");
need(wf.jobs.relay["timeout-minutes"]===30&&steps.length===6&&!wf.jobs.relay.env,"original thirty-minute six-step workflow");
same(wf.permissions,{contents:"read",actions:"read"},"original read-only permissions");
const sparse=steps[0].with["sparse-checkout"].split("\n");need(Object.keys(wfPins).every(p=>sparse.some(s=>s===p||p.startsWith(s+"/"))),"all fixed sources checked out");
for(const step of [steps[1],steps[2]])need(step.run.includes("--source-lock-sha256 "+identity(files[ns+"/source-lock.json"]).sha256),"exact source lock in each actual CLI");
need(steps[3].if==="always()"&&steps[4].if==="always() && steps.evidence.outcome == 'failure'"&&steps[5].if==="always()","original failure-preserving upload/finalization");
same(contract.limits,{maximum_encoded_characters:16777216,chunk_characters:16384,maximum_member_bytes:16777216,maximum_manifest_bytes:16777216,maximum_selected_original_bytes:67108864,maximum_total_export_bytes:100663296,maximum_new_proof_bytes:16777216,maximum_complete_log_bytes:33554432},"entire explicit bounded read-only transport limits");
return {schema:"heptatorch.retained3215.producer-source-interface.independent-peer.v1",status:"PASS_SOURCE_INTERFACES_ACTUAL_ARCHIVE_RECEIPT_PENDING",candidate_files:packet.complete_files.map(r=>({path:r.path,...identity(r.content)})),native_contract:identity(originalContractRaw),complete_source_pins:248,complete_source_pin_groups:{base:215,local:17,repository:14,contract_and_workflow:2},complete_original_cases:cases,whole_required_original_members:selected,expected_source_derived_ZIP_members:zipper,complete_new_proof_names:newProofs,total_expected_export_streams:139,complete_original_report_bytes:14932880,unchanged_copied_helpers:helperPins,receiver_whole_literal_reconstruction:true,workflow_whole_forward_and_both_inverses:true,source_lock_pins:7,workflow_pins:8,workflow_steps:6,workflow_minutes:30,transport_limits:contract.limits,Python_executed:false,archive_downloaded:false,native_reexecuted:false,original_replay_reexecuted:false,host_final_receiver_reviewed:false,qualification:"SOURCE_ONLY"};
}
