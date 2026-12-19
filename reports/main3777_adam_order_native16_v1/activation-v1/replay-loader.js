async function replayAdamNative16Activation(ready,readBlobRawString,U){
"use strict";
const rows=[],cache=new Map(),checks=[];
function need(ok,s){if(!ok)throw Error("Adam activation replay: "+s);checks.push(s);}
function pid(p){return{bytes:p.bytes,sha256:p.sha256};}
function same(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256;}
async function get(p,role){const blob=p.blob_sha||p.blob;need(/^[a-f0-9]{40}$/.test(blob),"complete blob "+role);let raw=cache.get(blob);if(raw===undefined){raw=await readBlobRawString(blob);need(typeof raw==="string","complete raw text "+role);cache.set(blob,raw);}need(same(U.identity(raw),p),"whole identity "+role);rows.push({role,blob_sha:blob,...pid(p)});return raw;}
need(ready.schema==="heptatorch.adam-native16.actual-source-activation-ready.v1","exact ready schema");
const I=JSON.parse(await get(ready.input,"complete activation input")),program=await get(ready.generator,"complete generator");
for(const row of ready.original_mutable_files)need(await get(row,"published corrected original "+row.path)===I.complete_original_files[row.path],"all corrected original bytes "+row.path);
for(const [role,p]of Object.entries(I.proof_pins))need(await get(p,"published actual proof "+role)===I.complete_proofs[role],"complete actual proof input "+role);
need(await get(ready.original_source_workflow,"complete actual source preflight workflow")===I.complete_actual_source_workflow,"original actual source workflow bytes");
for(const[role,p]of Object.entries(I.source_peer_pins))need(await get(p,"complete final independent peer "+role)===I.complete_source_peer_receipts[role],"complete final peer input "+role);
const run=new Function(program+"\nreturn activateAdamNative16FromActualSource;")(),out=run(I,U);
const resultRaw=JSON.stringify(out.report,null,2)+"\n";
need(resultRaw===await get(ready.result,"complete expected activation review"),"complete417 activation report byte equal");
need(out.report.checks===417&&out.report.complete_edit_ledger.length===14,"entire source population");
for(const row of ready.changed_production_files)need(await get(row,"complete active production "+row.path)===out.complete_files[row.path],"whole current production "+row.path);
need(ready.changed_production_files.length===5&&Object.keys(out.complete_files).length===5,"exact5 production deltas");
return{schema:"heptatorch.adam-native16.actual-source-activation-replay.v1",status:"PASS_COMPLETE_SOURCE_ACTIVATION_REPLAY_ONLY",source_checks:out.report.checks,edit_transactions:14,changed_files:5,unchanged_files:37,actual_source_publication:I.actual_source_publication,corrected_disabled_publication:I.corrected_publication,complete_activation_report:U.identity(resultRaw),complete_production_files:ready.changed_production_files,complete_input_readbacks:rows,unique_complete_blobs:cache.size,unique_input_bytes:Array.from(cache.values()).reduce((n,s)=>n+U.identity(s).bytes,0),checks:checks.length,complete_checks:checks,Python_executed:false,native_executed:false,Torch_executed:false,refs_written:false,workflow_dispatched:false,actual_runtime_image:null,qualification:"HOLD_NEW_NATIVE_AND_ADAM16_ACTUAL_EXECUTION"};
}